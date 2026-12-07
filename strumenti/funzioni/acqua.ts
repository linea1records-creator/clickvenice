// acqua: dov'è l'acqua, tessera per tessera (z14, come la mappa), per il calcolo delle rotte.
// GET ?x=8754&y=5850  →  { x, y, s: 512, b: base64(gzip(bit 1 = acqua, righe dall'alto)) }  (acqua delle carte, con le modifiche a mano)
// GET ?x=..&y=..&ascii=1 → vista di prova 64x64
// GET ?x=..&y=..&edit=1  → { w: acqua delle carte, k: celle tolte a mano, o: celle aggiunte a mano } (base64 gzip)
// POST { x, y, token, k, o } → salva le modifiche a mano (solo Trops). Alle rotte va (acqua | aggiunte) e non tolte.
// Le tessere vengono dalla mappa OpenFreeMap (layer "water" di OpenMapTiles, dati OpenStreetMap): si disegnano una volta e si tengono in data_cache.
import { VectorTile } from "npm:@mapbox/vector-tile@2.0.3";
import Pbf from "npm:pbf@4.0.1";

const H = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Content-Type": "application/json", "Cache-Control": "public, max-age=300" };
const S = 512, Z = 14;
const URL0 = Deno.env.get("SUPABASE_URL")!, KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const DB = { apikey: KEY, Authorization: "Bearer " + KEY };
let TILES: string | null = null;

async function tileUrl(){
  if (TILES) return TILES;
  const r = await fetch("https://tiles.openfreemap.org/planet"); const j = await r.json();
  TILES = j.tiles[0]; return TILES!;
}
const b64 = (u: Uint8Array) => { let s = ""; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s); };
async function gzip(u: Uint8Array){ const cs = new Blob([u]).stream().pipeThrough(new CompressionStream("gzip")); return new Uint8Array(await new Response(cs).arrayBuffer()); }

async function gunzip(b: string){ const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)); return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()); }
async function getPack(key: string){ const c = await (await fetch(`${URL0}/rest/v1/data_cache?key=eq.${key}&select=pack`, { headers: DB })).json(); return c && c[0] ? c[0].pack : null; }
async function putPack(key: string, pack: unknown){ await fetch(`${URL0}/rest/v1/data_cache`, { method: "POST", headers: { ...DB, "content-type": "application/json", Prefer: "resolution=merge-duplicates" },
  body: JSON.stringify({ key, pack, updated_at: new Date().toISOString() }) }); }
// acqua delle carte (dalla cache o costruita)
async function base(x: number, y: number){ const key = `acqua14_${x}_${y}`; const p = await getPack(key); if (p && p.b) return p.b;
  const t = await build(x, y); await putPack(key, { b: t.b, v: 1 }); return t.b; }
async function build(x: number, y: number){
  const url = (await tileUrl()).replace("{z}", String(Z)).replace("{x}", String(x)).replace("{y}", String(y));
  const r = await fetch(url); if (!r.ok) throw new Error("tessera " + r.status);
  const vt = new VectorTile(new Pbf(new Uint8Array(await r.arrayBuffer())));
  const bits = new Uint8Array(S * S / 8);
  const L = vt.layers["water"];
  let feats = 0;
  if (L){
    for (let i = 0; i < L.length; i++){
      const f = L.feature(i); if (f.type !== 3) continue; feats++;
      const rings = f.loadGeometry(), sc = S / f.extent;
      // riempimento a righe (pari/dispari su tutti gli anelli: i buchi sono isole)
      const edges: number[][] = [];
      for (const ring of rings) for (let k = 0; k < ring.length; k++){ const a = ring[k], b = ring[(k + 1) % ring.length];
        if (a.y !== b.y) edges.push([a.x * sc, a.y * sc, b.x * sc, b.y * sc]); }
      for (let row = 0; row < S; row++){ const yy = row + 0.5, xs: number[] = [];
        for (const e of edges){ if ((e[1] > yy) !== (e[3] > yy)) xs.push(e[0] + (yy - e[1]) * (e[2] - e[0]) / (e[3] - e[1])); }
        if (xs.length < 2) continue; xs.sort((p, q) => p - q);
        for (let k = 0; k + 1 < xs.length; k += 2){ const c0 = Math.max(0, Math.ceil(xs[k] - 0.5)), c1 = Math.min(S - 1, Math.floor(xs[k + 1] - 0.5));
          for (let c = c0; c <= c1; c++){ const n = row * S + c; bits[n >> 3] |= 1 << (n & 7); } } }
    }
  }
  return { b: b64(await gzip(bits)), feats, bits };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: H });
  const json = (o: unknown, st = 200) => new Response(JSON.stringify(o), { status: st, headers: H });
  const inZone = (x: number, y: number) => x > 8700 && x < 8800 && y > 5800 && y < 5900;
  try{
    if (req.method === "POST"){
      const b = await req.json(), x = +b.x, y = +b.y;
      if (!inZone(x, y) || typeof b.token !== "string") return json({ errore: "dati" }, 400);
      const pr = await (await fetch(`${URL0}/rest/v1/profiles?owner_token=eq.${encodeURIComponent(b.token)}&select=clickname`, { headers: DB })).json();
      if (!pr || !pr[0] || String(pr[0].clickname || "").toLowerCase() !== "tropss") return json({ errore: "solo Trops" }, 403);
      await putPack(`acquaedit14_${x}_${y}`, { k: String(b.k || ""), o: String(b.o || ""), t: Date.now() });
      return json({ ok: true });
    }
    const q = new URL(req.url).searchParams, x = +(q.get("x") || 0), y = +(q.get("y") || 0);
    if (!inZone(x, y)) return json({ errore: "fuori zona" }, 400);
    if (q.get("ascii")){ const t = await build(x, y), st = +(q.get("st") || 8), ox = +(q.get("ox") || 0), oy = +(q.get("oy") || 0), nn = +(q.get("n") || 64); let out = "";
      for (let r = 0; r < nn; r++){ for (let c = 0; c < nn; c++){ const yy = oy + r * st, xx = ox + c * st; if (yy >= S || xx >= S){ out += " "; continue; } const n = yy * S + xx; out += t.bits[n >> 3] >> (n & 7) & 1 ? "~" : "#"; } out += "\n"; }
      return new Response(out, { headers: { ...H, "Content-Type": "text/plain" } }); }
    const w = await base(x, y), ed = await getPack(`acquaedit14_${x}_${y}`);
    if (q.get("edit")) return new Response(JSON.stringify({ x, y, s: S, w, k: ed ? ed.k : "", o: ed ? ed.o : "" }), { headers: { ...H, "Cache-Control": "no-store" } });
    if (!ed || (!ed.k && !ed.o)) return json({ x, y, s: S, b: w });
    const W = await gunzip(w), K = ed.k ? await gunzip(ed.k) : null, O = ed.o ? await gunzip(ed.o) : null;
    for (let i = 0; i < W.length; i++) W[i] = (W[i] | (O ? O[i] : 0)) & ~(K ? K[i] : 0);
    return json({ x, y, s: S, b: b64(await gzip(W)), m: 1 });
  }catch(e){ return json({ errore: String(e) }, 502); }
});
