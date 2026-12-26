// Bottazzo di gomma (richiesta di Pietro, 26/12/2026): sotto i 30 km/h le barche rimbalzano sulle rive invece di piantarsi.
// Corpo rigido nel piano: velocità lungo la prua (v), di lato verso dritta (vs), rotazione (wz, gradi al secondo, + = prua verso dritta).
// L'urto è un impulso nel punto toccato: lontano dal centro la barca gira, vicino al centro torna indietro. Gomma = rimbalzo `E`, attrito `MU`.
export const VMAX = 30 / 3.6, E = .5, MU = .22, D = Math.PI / 180;
/* giro dello scafo: [lungo la prua / L, di lato / mezza larghezza] */
export const GIRO = [[.5, 0], [.44, .42], [.44, -.42], [.33, .8], [.33, -.8], [.14, 1], [.14, -1], [-.16, 1], [-.16, -1], [-.5, .92], [-.5, -.92]];
export const mezza = la => la > .14 ? Math.max(0, 1 - Math.pow((la - .14) / .36, 1.6)) : 1;   // larghezza della prua che si stringe
export const assi = h => { const s = Math.sin(h * D), c = Math.cos(h * D); return { fe: s, fn: c, se: c, sn: -s }; };   // prua e dritta in [est, nord]
/* impulso su `o` nel punto r (dal centro, metri est/nord) con normale n (verso l'acqua). `gir` = virata del timone (gradi/s), `a`/`ra` = altra barca e suo punto, `mr` = peso di o / peso di a. Torna la velocità contro il muro (0 = nessun urto) */
export function urto(o, r, n, gir = 0, a = null, ra = null, mr = 0){
  const A = assi(o.h), I = (o.L * o.L + o.Bw * o.Bw) / 12 * 1.2, w = -((o.wz || 0) + gir) * D, ue = A.fe * o.v + A.se * (o.vs || 0), un = A.fn * o.v + A.sn * (o.vs || 0);
  let ve = ue - w * r[1], vn = un + w * r[0], B = null, Ia = 1, be = 0, bn = 0, bw = 0;
  if (a){ B = assi(a.h); Ia = (a.L * a.L + a.Bw * a.Bw) / 12 * 1.2; bw = -(a.wz || 0) * D; be = B.fe * a.v + B.se * (a.vs || 0); bn = B.fn * a.v + B.sn * (a.vs || 0); ve -= be - bw * ra[1]; vn -= bn + bw * ra[0]; }
  const c = ve * n[0] + vn * n[1]; if (c >= -1e-3) return 0;
  const K = d => { const x = r[0] * d[1] - r[1] * d[0]; let k = 1 + x * x / I; if (a){ const y = ra[0] * d[1] - ra[1] * d[0]; k += mr * (1 + y * y / Ia); } return k; };
  const e = -c < .45 ? 0 : E, t = [-n[1], n[0]], j = -(1 + e) * c / K(n), f = MU * j, jt = Math.max(-f, Math.min(f, -(ve * t[0] + vn * t[1]) / K(t))), je = n[0] * j + t[0] * jt, jn = n[1] * j + t[1] * jt;
  const e2 = ue + je, n2 = un + jn; o.v = e2 * A.fe + n2 * A.fn; o.vs = e2 * A.se + n2 * A.sn; o.wz = Math.max(-120, Math.min(120, (o.wz || 0) - (r[0] * jn - r[1] * je) / I / D));
  if (a){ const e3 = be - je * mr, n3 = bn - jn * mr; a.v = e3 * B.fe + n3 * B.fn; a.vs = e3 * B.se + n3 * B.sn; a.wz = Math.max(-120, Math.min(120, (a.wz || 0) + (ra[0] * jn - ra[1] * je) * mr / Ia / D)); }
  return -c; }
/* rotazione e scarroccio dopo l'urto: la barca gira ma continua ad andare dov'era diretta, l'acqua frena il fianco più della prua */
export function gira(o, dt){ const w = o.wz || 0; if (!w && !o.vs) return false; const g = w * dt, c = Math.cos(g * D), s = Math.sin(g * D), v = o.v, q = o.vs || 0; o.h = (o.h + g + 360) % 360; o.v = v * c + q * s; o.vs = (q * c - v * s) * Math.exp(-1.7 * dt); o.wz = w * Math.exp(-1.15 * dt);
  if (Math.abs(o.vs) < .02) o.vs = 0; if (Math.abs(o.wz) < .4) o.wz = 0; return true; }
