/* Correzioni della mappa fatte da tropss (richiesta di Pietro; strumento in esplora.js). Qui solo i dati e le ricerche; chi disegna chiede a `COR`.
   Riga = { id, t, lat, lng, d }: t "ed" edificio (d = { a: m², r: pianta [lng, lat], h: altezza, via, pi: piani, st: stile, col, tet: "f"|"p", alt: 0|1, cam: 0 }),
   "ponte" ({ via, k: tipo, W, hk: altezza ×, dl: metri in più, de, dn, db }), "imb" ({ f: fermata, via, b: rotta, de, dn }), "rampa" e "neg" ({ via }), "zona" ({ z: zona 3D, via }).
   Tabella `correzioni`, RPC `correzioni_list` / `correzione_set` (solo tropss). Copia sul telefono `ln_correzioni`. */
(() => {
  const KX = 111320 * Math.cos(45.4375 * Math.PI / 180), KY = 111320;
  const area = r => { let A = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) A += (r[j][0] - r[0][0]) * (r[i][1] - r[0][1]) - (r[i][0] - r[0][0]) * (r[j][1] - r[0][1]); return Math.abs(A / 2) * KX * KY; };
  const pip = (r, x, y) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > y) !== (r[j][1] > y) && x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
  const bordo = (r, x, y) => { let b = 1e9; for (let i = 0, j = r.length - 1; i < r.length; j = i++){ const ax = (r[j][0] - x) * KX, ay = (r[j][1] - y) * KY, ex = (r[i][0] - r[j][0]) * KX, ey = (r[i][1] - r[j][1]) * KY, t = Math.max(0, Math.min(1, -(ax * ex + ay * ey) / (ex * ex + ey * ey || 1))); b = Math.min(b, Math.hypot(ax + ex * t, ay + ey * t)); } return b; };
  let L = [], E = [];
  const C = window.COR = { KX, KY, area, pip, bordo, v: 0,
    get L(){ return L; },
    metti(l){ L = l; E = L.filter(q => q.t === "ed"); C.v++; },
    // la correzione di un edificio: il punto salvato sta nella pianta e la grandezza è la stessa (piante sovrapposte = edifici diversi)
    ed(r){ if (!E.length) return null; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of r){ if (q[0] < x0) x0 = q[0]; if (q[0] > x1) x1 = q[0]; if (q[1] < y0) y0 = q[1]; if (q[1] > y1) y1 = q[1]; }
      for (const e of E){ if (e.lng < x0 || e.lng > x1 || e.lat < y0 || e.lat > y1 || !pip(r, e.lng, e.lat)) continue; const k = area(r) / (e.d.a || 1); if (k > .85 && k < 1.18) return e; } return null; },
    // la più vicina di un tipo entro R metri
    a(t, lat, lng, R){ let b = null, bd = R; for (const q of L) if (q.t === t){ const d = Math.hypot((q.lng - lng) * KX, (q.lat - lat) * KY); if (d < bd){ bd = d; b = q; } } return b; },
    imb: f => L.find(q => q.t === "imb" && q.d.f === f) || null,
    zona: z => L.some(q => q.t === "zona" && q.d.z === z && q.d.via),
    // punto dentro la pianta, lontano dai bordi e possibilmente fuori dalle altre piante sovrapposte
    punto(r, altre = []){ let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of r){ x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); } let best = null, bv = -1e9;
      for (let i = 1; i < 16; i++) for (let j = 1; j < 16; j++){ const x = x0 + (x1 - x0) * i / 16, y = y0 + (y1 - y0) * j / 16; if (!pip(r, x, y)) continue; const v = Math.min(3, bordo(r, x, y)) - 4 * altre.filter(o => pip(o, x, y)).length; if (v > bv){ bv = v; best = [x, y]; } } return best || r[0]; },
    da: j => j.map(q => ({ id: q[0], t: q[1], lat: q[2], lng: q[3], d: q[4] })) };
  try{ C.metti(JSON.parse(localStorage.getItem("ln_correzioni") || "[]")); }catch(e){ C.metti([]); }
})();
