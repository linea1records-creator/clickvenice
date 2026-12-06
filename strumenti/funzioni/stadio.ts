// stadio: stato dei biglietti delle prossime partite del Venezia in casa, letto dal sito ufficiale del Venezia FC
// GET ?vs=Monza,Roma,...  →  { partite: [{ vs, stato, prezzo, quando, info, compra }] }
// stato: "esaurito" | "quasi" | "vendita" | "annunciata" | "presto"
const H = { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json", "Cache-Control": "public, max-age=600" };
const BASE = "https://www.veneziafc.it", COMPRA = "https://veneziafc.vivaticket.it/";
const UA = "Mozilla/5.0 (compatible; clickVenice/1.0; +https://clickvenice.com)";
const CACHE = new Map<string, { t: number; d: unknown }>();

async function get(p: string){
  try{
    const r = await fetch(p.startsWith("http") ? p : BASE + p, { headers: { "User-Agent": UA, "Accept-Language": "it-IT,it" } });
    const t = await r.text();
    if (/_Incapsula_Resource/.test(t) && t.length < 3000) return { ok: false, t: "" };   // pagina protetta: niente dati
    return { ok: r.ok, t: r.ok ? t : "" };
  }catch(_e){ return { ok: false, t: "" }; }
}
const testo = (h: string) => h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<svg[\s\S]*?<\/svg>/g, " ").replace(/<[^>]+>/g, " ")
  .replace(/&nbsp;/g, " ").replace(/&euro;/g, "€").replace(/&#8364;/g, "€").replace(/\s+/g, " ");
const corpo = (h: string) => { const a = h.indexOf("<article"), m = h.indexOf("<main"); let s = a >= 0 ? h.slice(a) : m >= 0 ? h.slice(m) : h;
  const e = s.indexOf("</article>"); if (a >= 0 && e > 0) s = s.slice(0, e); return testo(s); };
const slug = (s: string) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9]/g, "");
const MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];

function quando(t: string){
  const m = t.match(/(?:luned|marted|mercoled|gioved|venerd|sabato|domenica)\S*\s+(\d{1,2})\s+(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)(?:\s+\d{4})?\s*,?\s*(?:alle\s+)?(?:ore\s+)?(\d{1,2})[:.](\d{2})/i);
  if (!m) return null;
  return { g: +m[1], m: MESI.indexOf(m[2].toLowerCase()) + 1, ora: m[3].padStart(2, "0") + ":" + m[4] };
}

async function partita(vs: string, links: string[], titoli: string){
  const s = slug(vs), out: Record<string, unknown> = { vs, compra: COMPRA };
  const news = links.filter(l => l.includes("/news/") && slug(l).includes("venezia" + s));
  const prev = news.find(l => /prevendita|vendita|biglietti/.test(l) && !/ospiti/.test(l)) || news.find(l => /prevendita|vendita|biglietti/.test(l));
  const [md, nw] = await Promise.all([get("/matchday/venezia" + s), prev ? get(prev) : Promise.resolve({ ok: false, t: "" })]);
  const mdT = md.ok ? corpo(md.t) : "", nwT = nw.ok ? corpo(nw.t) : "";
  const tit = titoli.split("\n").filter(x => slug(x).includes(s)).join(" ");
  const tutto = mdT + " " + nwT + " " + tit;
  if (/sold\s?-?\s?out|esaurit/i.test(tutto)) out.stato = /quasi esaurit|verso il sold|ultimi/i.test(tutto) ? "quasi" : "esaurito";
  else if (/ultimi (?:biglietti|posti|tagliandi)|pochi (?:biglietti|posti)|disponibilit[aà] limitata/i.test(tutto)) out.stato = "quasi";
  const euro = [...mdT.matchAll(/€\s?(\d{1,3})|(\d{1,3})(?:[,.]00)?\s?€/g)].map(m => +(m[1] || m[2])).filter(n => n >= 5 && n <= 400);
  if (euro.length >= 3) out.prezzo = Math.min(...euro);   // la pagina della partita ha il listino: biglietti in vendita
  if (!out.stato) out.stato = out.prezzo ? "vendita" : prev ? "annunciata" : "presto";
  const q = quando(nwT) || quando(mdT); if (q) out.quando = q;
  out.info = md.ok && out.prezzo ? BASE + "/matchday/venezia" + s : prev ? (prev.startsWith("http") ? prev : BASE + prev) : BASE + "/tickets/biglietteria";
  return out;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: { ...H, "Access-Control-Allow-Headers": "*" } });
  const vs = (new URL(req.url).searchParams.get("vs") || "").split(",").map(x => x.trim()).filter(x => /^[\p{L} .'-]{2,30}$/u.test(x)).slice(0, 6);
  if (!vs.length) return new Response(JSON.stringify({ partite: [] }), { headers: H });
  const k = vs.join(","), c = CACHE.get(k);
  if (c && Date.now() - c.t < 20 * 60e3) return new Response(JSON.stringify(c.d), { headers: H });
  const [home, idx] = await Promise.all([get("/"), get("/news/index")]);
  const html = home.t + idx.t;
  const links = [...new Set([...html.matchAll(/href="([^"]+)"/g)].map(m => m[1]))];
  const titoli = [...html.matchAll(/<(?:h[1-6]|a)[^>]*>([^<]{8,160})</g)].map(m => m[1].trim()).join("\n");
  const partite = await Promise.all(vs.map(v => partita(v, links, titoli)));
  const d = { partite, fonte: BASE, aggiornato: new Date().toISOString() };
  CACHE.set(k, { t: Date.now(), d });
  return new Response(JSON.stringify(d), { headers: H });
});
