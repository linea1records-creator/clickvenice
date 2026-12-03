// Prezzi dei carburanti (open data del Ministero, aggiornati ogni mattina) per i distributori della laguna di Venezia.
// terra=true: distributore stradale sulle isole/rive della laguna, si scende a terra per fare rifornimento.
// Cache: al massimo 2 ore, e dopo le 8:30 (ora di Venezia) si riscarica sempre il file nuovo del Ministero.
import { createClient } from "jsr:@supabase/supabase-js@2";
const H = { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Cache-Control": "no-store" };
const BB = { s: 45.18, n: 45.56, w: 12.18, e: 12.62 };
const CAP_ACQUA = /\b(3012[1-5]|3013[0-5]|30141|30142)\s*$/;
const NAUT = /nautic|isola |sacca|darsena|fondamenta|fronte civico|scomenzera|rio /i;
const cap = (s: any) => ((s.ind || "").trim().match(/(\d{5})\s*$/) || [])[1] || "";
function classe(s: any){
  const centro = s.lat > 45.425 && s.lat < 45.462 && s.lng > 12.300 && s.lng < 12.370 && s.comune === "VENEZIA";
  if (CAP_ACQUA.test((s.ind || "").trim()) || NAUT.test(s.nome + " " + s.ind) || centro) return "acqua";
  const c = cap(s);
  if (s.comune === "VENEZIA" && c === "30126") return "terra";                 // Lido e Pellestrina
  if (s.comune === "CHIOGGIA" && s.lng > 12.25) return "terra";                  // Chioggia e Sottomarina, non la Romea
  if (s.comune === "CAVALLINO-TREPORTI") return "terra";
  return null;
}
async function* lines(url: string){
  const r = await fetch(url + (url.includes("?") ? "&" : "?") + "t=" + Date.now(), { headers: { "User-Agent": "clickvenice/1.0", "Cache-Control": "no-cache" } });
  if (!r.ok || !r.body) throw new Error("http " + r.status);
  const rd = r.body.pipeThrough(new TextDecoderStream("utf-8")).getReader(); let buf = "";
  for (;;){ const { value, done } = await rd.read(); if (done) break; buf += value; let i; while ((i = buf.indexOf("\n")) >= 0){ yield buf.slice(0, i).replace(/\r$/, ""); buf = buf.slice(i + 1); } }
  if (buf) yield buf;
}
const split = (l: string) => l.split(l.includes("|") ? "|" : ";");
async function build(){
  const st: Record<string, any> = {};
  let hdr: string[] | null = null;
  for await (const l of lines("https://www.mimit.gov.it/images/exportCSV/anagrafica_impianti_attivi.csv")){
    const c = split(l); if (!hdr){ if (c.length > 5 && /idImpianto/i.test(c[0])) hdr = c; continue; }
    const lat = parseFloat(c[8]), lng = parseFloat(c[9]); if (!(lat > BB.s && lat < BB.n && lng > BB.w && lng < BB.e)) continue;
    const s: any = { id: c[0], gestore: c[1], marca: c[2], tipo: c[3], nome: c[4], ind: c[5], comune: c[6], lat, lng, p: {} };
    const k = classe(s); if (!k) continue; if (k === "terra") s.terra = true; st[c[0]] = s;
  }
  hdr = null;
  for await (const l of lines("https://www.mimit.gov.it/images/exportCSV/prezzo_alle_8.csv")){
    const c = split(l); if (!hdr){ if (c.length > 3 && /idImpianto/i.test(c[0])) hdr = c; continue; }
    const s = st[c[0]]; if (!s) continue; const f = (c[1] || "").toLowerCase(), pr = parseFloat(c[2]), self = c[3] === "1";
    const k = /gasolio|diesel/.test(f) && !/riscald|agricol|blue|special|premium|plus|hvo/.test(f) ? "d" : /benzina|super/.test(f) && !/special|plus|premium|100|98/.test(f) ? "b" : /gasolio|diesel/.test(f) ? "d2" : /benzina/.test(f) ? "b2" : null;
    if (!k || !(pr > 0.3 && pr < 5)) continue; const key = k + (self ? "s" : "");
    if (!s.p[key] || pr < s.p[key]) s.p[key] = pr; s.dt = c[4];
  }
  return Object.values(st);
}
// ora di Venezia in minuti dalla mezzanotte e giorno, per sapere se il file delle 8 di oggi è già stato preso
const rome = (d: Date) => { const p = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Rome", hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }).formatToParts(d);
  const g = (k: string) => p.find(x => x.type === k)!.value; return { day: g("year") + g("month") + g("day"), min: +g("hour") * 60 + +g("minute") }; };
function isFresh(at: string){
  const t = new Date(at), now = new Date(); if (now.getTime() - t.getTime() > 2 * 3600e3) return false;
  const a = rome(t), n = rome(now), SOGLIA = 8 * 60 + 30;
  if (n.min >= SOGLIA && (a.day !== n.day || a.min < SOGLIA)) return false;   // dopo le 8:30 serve il file di oggi
  return true;
}
Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: H });
  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const { data } = await db.from("fuel_cache").select("data, at").eq("id", 1).maybeSingle();
  if (data && isFresh(data.at) && !new URL(req.url).searchParams.get("forza")) return new Response(JSON.stringify({ at: data.at, s: data.data }), { headers: H });
  try{ const s = await build(); if (!s.length) throw new Error("vuoto");
    await db.from("fuel_cache").upsert({ id: 1, data: s, at: new Date().toISOString() });
    return new Response(JSON.stringify({ at: new Date().toISOString(), s }), { headers: H }); }
  catch(e){ if (data) return new Response(JSON.stringify({ at: data.at, s: data.data, vecchi: true }), { headers: H });
    return new Response(JSON.stringify({ errore: String(e) }), { status: 502, headers: H }); }
});
