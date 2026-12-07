// acqua: dov'è l'acqua, tessera per tessera (z14, come la mappa), per il calcolo delle rotte.
// GET ?x=8754&y=5850  →  { x, y, s: 512, b: base64(gzip(bit 1 = acqua, righe dall'alto)) }
// GET ?info=1          →  dati di prova su una tessera
// Le tessere vengono dalla mappa OpenFreeMap (layer "water" di OpenMapTiles, dati OpenStreetMap): si disegnano una volta e si tengono in data_cache.
import { VectorTile } from "npm:@mapbox/vector-tile@2.0.3";
import Pbf from "npm:pbf@4.0.1";

const H = { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json", "Cache-Control": "public, max-age=86400" };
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
  if (req.method === "OPTIONS") return new Response("ok", { headers: { ...H, "Access-Control-Allow-Headers": "*" } });
  const q = new URL(req.url).searchParams, x = +(q.get("x") || 0), y = +(q.get("y") || 0);
  if (!(x > 8700 && x < 8800 && y > 5800 && y < 5900)) return new Response(JSON.stringify({ errore: "fuori zona" }), { status: 400, headers: H });   // solo la laguna di Venezia
  const key = `acqua14_${x}_${y}`;
  try{
    if (q.get("ascii")){ const t = await build(x, y), st = S / 64; let out = "";   // vista di prova: 64x64, # = acqua
      for (let r = 0; r < 64; r++){ for (let c = 0; c < 64; c++){ const n = (r * st + st / 2) * S + c * st + st / 2; out += t.bits[n >> 3] >> (n & 7) & 1 ? "~" : "#"; } out += "\n"; }
      return new Response(out, { headers: { ...H, "Content-Type": "text/plain" } }); }
    if (!q.get("nuovo")){
      const c = await (await fetch(`${URL0}/rest/v1/data_cache?key=eq.${key}&select=pack`, { headers: DB })).json();
      if (c && c[0] && c[0].pack && c[0].pack.b) return new Response(JSON.stringify({ x, y, s: S, b: c[0].pack.b }), { headers: H });
    }
    const t = await build(x, y);
    await fetch(`${URL0}/rest/v1/data_cache`, { method: "POST", headers: { ...DB, "content-type": "application/json", Prefer: "resolution=merge-duplicates" },
      body: JSON.stringify({ key, pack: { b: t.b, v: 1 }, updated_at: new Date().toISOString() }) });
    return new Response(JSON.stringify({ x, y, s: S, b: t.b, feats: t.feats }), { headers: H });
  }catch(e){ return new Response(JSON.stringify({ errore: String(e) }), { status: 502, headers: H }); }
});
