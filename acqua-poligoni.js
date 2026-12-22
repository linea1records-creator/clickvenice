/* Terra e acqua di GTVenice dai poligoni veri (usato da gtvenice.js e dal lavoratore acqua-worker.js).
   vecClip(polys, greens, M): anelli in metri locali → acqua W, terra L (riquadro ±M meno l'acqua, meno i prati) e prati Gn, MultiPolygon.
   Ritaglio veloce al riquadro anello per anello (Sutherland-Hodgman su un rettangolo), poi polygon-clipping (MIT) per unione e differenza. */
import polygonClipping from "./vendor/polygon-clipping.js";
export function vecClip(polys, greens, M){
  const PC = polygonClipping, box = [[[-M, -M], [M, -M], [M, M], [-M, M], [-M, -M]]];
  const clipR = r => { let pts = r; for (const [ax, sg] of [[0, 1], [0, -1], [1, 1], [1, -1]]){ const out = [], n = pts.length, lim = M * sg; if (!n) break;
      const inside = q => sg > 0 ? q[ax] <= lim : q[ax] >= lim;
      for (let i = 0; i < n; i++){ const P0 = pts[i], P1 = pts[(i + 1) % n], i0 = inside(P0), i1 = inside(P1);
        if (i0) out.push(P0); if (i0 !== i1){ const t = (lim - P0[ax]) / (P1[ax] - P0[ax]), q = [P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t]; q[ax] = lim; out.push(q); } }
      pts = out; }
    if (pts.length < 3) return null; pts.push(pts[0].slice()); return pts; };
  const clipP = p => { const o = clipR(p[0].slice(0, -1)); if (!o) return null; const R = [o]; for (const h of p.slice(1)){ const c = clipR(h.slice(0, -1)); if (c) R.push(c); } return R; };
  const cl = []; for (const p of polys){ const r = clipP(p); if (r) cl.push(r); }
  const W = cl.length ? PC.union(...cl) : []; let L = W.length ? PC.difference(box, W) : [box], Gn = [];
  const gp = (greens || []).map(clipP).filter(Boolean);
  if (gp.length && L.length){ const GU = PC.union(...gp); Gn = PC.intersection(L, GU); if (Gn.length) L = PC.difference(L, GU); }
  return { W, L, Gn };
}
