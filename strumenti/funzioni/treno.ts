// treno: fermate di un treno (ViaggiaTreno) per il tabellone della Ferrovia
// GET ?n=9415[&o=MILANO CENTRALE]  →  { treno, origine, destinazione, ritardo, ultimo, fermate: [{ nome, arr, par, rit, bin, fatta, soppressa }] }
const H = { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json", "Cache-Control": "public, max-age=30" };
const VT = "http://www.viaggiatreno.it/infomobilita/resteasy/viaggiatreno/";
const UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36";
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: H });

async function vt(p: string){
  let r = await fetch(VT + p, { headers: { "User-Agent": UA }, signal: AbortSignal.timeout(12000) });
  if (!r.ok) r = await fetch((VT + p).replace("http:", "https:"), { headers: { "User-Agent": UA }, signal: AbortSignal.timeout(12000) });
  if (!r.ok) throw new Error("viaggiatreno " + r.status);
  return r.text();
}
const ora = (ms: unknown) => typeof ms === "number" && ms > 0
  ? new Intl.DateTimeFormat("it-IT", { timeZone: "Europe/Rome", hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(ms)) : "";
const norm = (s: string) => s.toUpperCase().replace(/[^A-Z0-9]/g, "");
function oggiRoma(){   // mezzanotte di oggi a Roma, in millisecondi
  const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Rome", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(new Date()).map(x => [x.type, x.value]));
  const guess = Date.UTC(+p.year, +p.month - 1, +p.day);
  const h = +new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Rome", hour: "2-digit", hour12: false }).format(new Date(guess));
  return guess - (h % 24) * 3600e3;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: { ...H, "Access-Control-Allow-Headers": "*" } });
  const q = new URL(req.url).searchParams, n = (q.get("n") || "").replace(/\D/g, ""), o = norm(q.get("o") || "");
  if (!n) return json({ errore: "numero" }, 400);
  try{
    // 1. chi è il treno: "9415 - MILANO CENTRALE - 06/12/26|9415-S01700-1796511600000"
    const righe = (await vt("cercaNumeroTrenoTrenoAutocomplete/" + n)).split("\n").map(x => x.trim()).filter(Boolean);
    if (!righe.length) return json({ errore: "non_trovato" }, 404);
    const scelta = (o && righe.find(r => norm(r.split("|")[0]).includes(o))) || righe[0];
    const [, cod] = scelta.split("|"), parti = (cod || "").split("-");
    const codOrig = parti[1], data = +(parti[2] || 0) || oggiRoma();
    if (!codOrig) return json({ errore: "non_trovato" }, 404);
    // 2. andamento con tutte le fermate
    const t = JSON.parse(await vt(`andamentoTreno/${codOrig}/${n}/${data}`) || "null");
    if (!t || !Array.isArray(t.fermate)) return json({ errore: "nessun_dato" }, 404);
    const fermate = t.fermate.map((f: any) => ({
      nome: f.stazione || "",
      arr: ora(f.arrivo_teorico || f.programmata), par: ora(f.partenza_teorica || f.programmata),
      arrEff: ora(f.arrivoReale), parEff: ora(f.partenzaReale),
      rit: typeof f.ritardo === "number" ? f.ritardo : 0,
      bin: String(f.binarioEffettivoPartenzaDescrizione || f.binarioEffettivoArrivoDescrizione || f.binarioProgrammatoPartenzaDescrizione || f.binarioProgrammatoArrivoDescrizione || "").trim(),
      fatta: f.actualFermataType === 1 || !!f.partenzaReale || !!f.arrivoReale,
      soppressa: f.actualFermataType === 3,
      venezia: f.id === "S02593",
    }));
    return json({
      treno: String(t.compNumeroTreno || ((t.categoria || "") + " " + n)).replace(/\s+/g, " ").trim(),
      origine: t.origine || "", destinazione: t.destinazione || "",
      ritardo: typeof t.ritardo === "number" ? t.ritardo : 0,
      ultimo: t.stazioneUltimoRilevamento && t.stazioneUltimoRilevamento !== "--" ? { st: t.stazioneUltimoRilevamento, ora: t.compOraUltimoRilevamento || ora(t.oraUltimoRilevamento) } : null,
      soppresso: t.provvedimento === 1, fermate,
    });
  }catch(e){ return json({ errore: String(e) }, 502); }
});
