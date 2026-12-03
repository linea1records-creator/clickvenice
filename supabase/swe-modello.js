// clickVenice · modello delle acque basse (shallow water 2D) per la laguna, griglia sfalsata, passo esplicito con attrito semi-implicito
function sweInit(P){
  // P: W,H,z (profondità sotto lo zero, NaN = terra),inlets [{x,y,r}], dx
  const { W, H, z, inlets, dx } = P, N = W * H, has = new Uint8Array(N);
  for (let i = 0; i < N; i++) if (z[i] === z[i]) has[i] = 1;
  const D = new Uint8Array(N), bn = new Int8Array(N).fill(-1);
  inlets.forEach((b, k) => { let n = 0;
    const mark = (cx, cy, r) => { for (let y = Math.max(0, cy - 3 * r); y <= Math.min(H - 1, cy + 3 * r); y++) for (let x = Math.max(0, cx - 3 * r); x <= Math.min(W - 1, cx + 3 * r); x++){
      const i = y * W + x; if (!has[i]) continue; const d2 = (x - cx) ** 2 + (y - cy) ** 2;
      if (x > cx + 1 && Math.abs(y - cy) <= r * 1.5 && d2 < (r * 3) ** 2 && d2 > r * r) has[i] = 0;
      else if (d2 <= r * r){ D[i] = 1; bn[i] = k; n++; } } };
    mark(b.x, b.y, b.r);
    if (!n){ let best = -1, bd = 1e9; for (let y = Math.max(0, b.y - 25); y <= Math.min(H - 1, b.y + 25); y++) for (let x = Math.max(0, b.x - 25); x <= Math.min(W - 1, b.x + 25); x++){ const i = y * W + x; if (!has[i]) continue; const d = (x - b.x) ** 2 + (y - b.y) ** 2; if (d < bd){ bd = d; best = i; } }
      if (best >= 0) mark(best % W, (best / W) | 0, b.r); } });
  const keep = new Uint8Array(N), st = []; for (let i = 0; i < N; i++) if (D[i] && has[i]){ keep[i] = 1; st.push(i); }
  while (st.length){ const i = st.pop(), x = i % W; for (const j of [i - 1, i + 1, i - W, i + W]){ if (j < 0 || j >= N || keep[j] || !has[j]) continue; if ((j === i - 1 && x === 0) || (j === i + 1 && x === W - 1)) continue; keep[j] = 1; if (!D[j]) st.push(j); } }
  const b = new Float32Array(N); for (let i = 0; i < N; i++) b[i] = keep[i] ? -z[i] : 50;
  const cells = [], fx = [], fy = [];
  for (let i = 0; i < N; i++){ if (!keep[i]) continue; if (!D[i]) cells.push(i); const x = i % W;
    if (x < W - 1 && keep[i + 1]) fx.push(i); if (i + W < N && keep[i + W]) fy.push(i); }
  return { W, H, N, dx, keep, D, bn, b, C: Int32Array.from(cells), FX: Int32Array.from(fx), FY: Int32Array.from(fy),
    eta: new Float32Array(N), U: new Float32Array(N), V: new Float32Array(N), qx: new Float32Array(N), qy: new Float32Array(N), t: 0 };
}
// S: stato; sea(k, t) livello del mare (m) alla bocca k; wind(t) → { tx, ty } funzioni dello stress del vento (N/m², est e SUD) per cella
function sweRun(S, t0, t1, sea, windAt, opt){
  const { W, dx, b, C, FX, FY, eta, U, V, qx, qy, D, bn, keep } = S, g = 9.81, n2 = (opt.n || 0.022) ** 2, nu = 5, hd = 0.04, rho = 1025;
  const dt = opt.dt || 8, inv = 1 / dx, DL = S.DL || (S.DL = Int32Array.from([...Array(S.N).keys()].filter(i => D[i] && keep[i])));
  let tx = null, ty = null, tw = -Infinity;
  for (let t = t0; t < t1; t += dt * 1000){
    if (t - tw >= 600e3){ const w = windAt(t); tx = w.tx; ty = w.ty; tw = t; }
    // livello alle bocche
    for (let k = 0; k < DL.length; k++){ const i = DL[k]; eta[i] = Math.max(b[i], sea(bn[i], t)); }
    // velocità sulle facce est
    for (let k = 0; k < FX.length; k++){ const i = FX[k], j = i + 1, ei = eta[i], ej = eta[j], bf = b[i] > b[j] ? b[i] : b[j], Hf = (ei > ej ? ei : ej) - bf;
      if (Hf < hd){ U[i] = 0; continue; }
      const u = U[i], vv = 0.25 * (V[i] + V[j] + (i - W >= 0 ? V[i - W] + V[j - W] : 0));
      const ue = keep[j + 1] && j + 1 < S.N ? U[j] : u, uw = keep[i - 1] ? U[i - 1] : u, un = i - W >= 0 && keep[i - W] && keep[j - W] ? U[i - W] : u, us = i + W < S.N && keep[i + W] && keep[j + W] ? U[i + W] : u;
      const adv = (u > 0 ? u * (u - uw) : u * (ue - u)) * inv + (vv > 0 ? vv * (u - un) : vv * (us - u)) * inv;
      const vis = nu * (ue + uw + un + us - 4 * u) * inv * inv;
      const sp = Math.sqrt(u * u + vv * vv), fr = g * n2 * sp / Math.pow(Hf, 4 / 3);
      let un2 = (u + dt * (-g * (ej - ei) * inv - adv + vis + 0.5 * (tx[i] + tx[j]) / (rho * Hf))) / (1 + dt * fr);
      if (un2 > 4) un2 = 4; else if (un2 < -4) un2 = -4;
      const Hup = (un2 > 0 ? ei : ej) - bf; U[i] = Hup < hd ? 0 : un2; }
    // velocità sulle facce sud (positivo verso sud)
    for (let k = 0; k < FY.length; k++){ const i = FY[k], j = i + W, ei = eta[i], ej = eta[j], bf = b[i] > b[j] ? b[i] : b[j], Hf = (ei > ej ? ei : ej) - bf;
      if (Hf < hd){ V[i] = 0; continue; }
      const v = V[i], uu = 0.25 * (U[i] + U[j] + (keep[i - 1] ? U[i - 1] : 0) + (keep[j - 1] ? U[j - 1] : 0));
      const vs = j + W < S.N && keep[j + W] ? V[j] : v, vn = i - W >= 0 && keep[i - W] ? V[i - W] : v, ve = keep[i + 1] && keep[j + 1] ? V[i + 1] : v, vw = keep[i - 1] && keep[j - 1] ? V[i - 1] : v;
      const adv = (v > 0 ? v * (v - vn) : v * (vs - v)) * inv + (uu > 0 ? uu * (v - vw) : uu * (ve - v)) * inv;
      const vis = nu * (vs + vn + ve + vw - 4 * v) * inv * inv;
      const sp = Math.sqrt(v * v + uu * uu), fr = g * n2 * sp / Math.pow(Hf, 4 / 3);
      let vn2 = (v + dt * (-g * (ej - ei) * inv - adv + vis + 0.5 * (ty[i] + ty[j]) / (rho * Hf))) / (1 + dt * fr);
      if (vn2 > 4) vn2 = 4; else if (vn2 < -4) vn2 = -4;
      const Hup = (vn2 > 0 ? ei : ej) - bf; V[i] = Hup < hd ? 0 : vn2; }
    // portate con la profondità a monte e continuità
    for (let k = 0; k < FX.length; k++){ const i = FX[k], u = U[i]; if (!u){ qx[i] = 0; continue; } const bf = b[i] > b[i + 1] ? b[i] : b[i + 1]; qx[i] = u * ((u > 0 ? eta[i] : eta[i + 1]) - bf); }
    for (let k = 0; k < FY.length; k++){ const i = FY[k], v = V[i]; if (!v){ qy[i] = 0; continue; } const bf = b[i] > b[i + W] ? b[i] : b[i + W]; qy[i] = v * ((v > 0 ? eta[i] : eta[i + W]) - bf); }
    const f = dt * inv;
    for (let k = 0; k < C.length; k++){ const i = C[k]; let e = eta[i] - f * (qx[i] - qx[i - 1] + qy[i] - qy[i - W]); if (e < b[i]) e = b[i]; eta[i] = e; }
  }
  S.t = t1;
}
// fotografia delle velocità al centro delle celle (m/s, est e nord) e del livello
function sweFrame(S){
  const { W, N, U, V, keep, eta, b } = S, u = new Float32Array(N), v = new Float32Array(N), h = new Float32Array(N);
  for (let i = 0; i < N; i++){ if (!keep[i]) continue; const hh = eta[i] - b[i]; h[i] = hh; if (hh < 0.05) continue;
    u[i] = 0.5 * (U[i] + (keep[i - 1] ? U[i - 1] : 0)); v[i] = -0.5 * (V[i] + (i - W >= 0 && keep[i - W] ? V[i - W] : 0)); }
  return { u, v, h };
}
if (typeof module !== "undefined") module.exports = { sweInit, sweRun, sweFrame };
