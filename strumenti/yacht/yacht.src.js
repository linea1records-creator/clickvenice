/* Yacht «Serenissima»: dove si cammina a bordo (file generato da strumenti/yacht/ponti.py: non modificarlo a mano).
   Coordinate dello yacht in metri: x verso prua, z verso dritta, y dal pelo dell'acqua. Cinque ponti sovrapposti (dentro e fuori insieme), rampe (= scale), chiocciola ed eliporto.
   Funzioni senza three.js: `yFloor` il piano più alto sotto i piedi, `yBlocked` cosa ferma il corpo, `yWall` cosa ferma la telecamera, `yLevel` il ponte, `yDentro` se si è in una casa. */
export const YA = /*DATI*/;
const STEP = .45, BODY = 1.45, PR = .24;
const W = (P, x) => { const n = P.length - 1, a = P[0][0], b = P[n][0]; if (x < a || x > b) return -1; const t = (x - a) / (b - a) * n, i = Math.min(n - 1, Math.floor(t)), f = t - i; return P[i][1] * (1 - f) + P[i + 1][1] * f; };
const inB = (B, x, z, r = 0) => x > B[0] - r && x < B[1] + r && z > B[2] - r && z < B[3] + r;
/* chiocciola: angolo da 90° (verso dritta) a 400°, un giro per ponte; restituisce le quote dei gradini in quel punto */
function chi(x, z, f){ const C = YA.chi, dx = x - C.x, dz = z - C.z, d = Math.hypot(dx, dz); if (d > C.r1 || d < C.r0) return; let a = Math.atan2(dz, dx) * 180 / Math.PI; a = ((a - 90) % 360 + 360) % 360; if (a > 316 || (d > C.r && a > 26 && a < 286)) return; const t = Math.min(1, a / 306);
  for (let i = 0; i < 3; i++) f(C.y[i] + (C.y[i + 1] - C.y[i]) * Math.max(.02, t), i); }
export function yFloors(x, z){ const L = [];
  YA.ponti.forEach((P, i) => { for (const c of P.c){ const w = W(c.p, x); if (w < 0 || Math.abs(z) > w) continue; const B = YA.chi.buco; if (i > 0 && i < 4 && inB(B, x, z) && !inB(YA.chi.pian, x, z)) continue; L.push(c.y); } });
  for (const R of YA.rampe) if (x >= R[0] - .05 && x <= R[1] + .7 && Math.abs(z - R[2]) <= R[3]) L.push(R[4] + (R[5] - R[4]) * Math.max(0, Math.min(1, (x - R[0]) / (R[1] - R[0]))));
  const H = YA.pad; if (Math.hypot(x - H[0], z - H[1]) < H[2]) L.push(H[3]);
  chi(x, z, y => L.push(y)); return L; }
export function yFloor(x, z, Z){ let f = null; for (const y of yFloors(x, z)) if (y <= Z + STEP && (f === null || y > f)) f = y; return f; }
// guscio delle case (pareti esterne), con la porta larga in mezzo a poppa
function guscio(P, x, z, r){ const H = P.casa; if (!H) return false; const v = q => W(H.p, Math.max(H.a, Math.min(H.b, q))), az = Math.abs(z);
  if (x < H.a - r || x > H.b + r) return false; if (az > Math.max(v(x - r), v(x + r)) + r) return false;
  if (x > H.a + .16 + r && x < H.b - .16 - r && az < Math.min(v(x - r), v(x + r)) - .16 - r) return false;
  return !(Math.abs(x - H.a) < .9 && az < YA.porte.z - r * .5); }
export function yLevel(y){ let k = 0; YA.ponti.forEach((P, i) => { if (y > P.y - .6) k = i; }); return k; }
export function yDentro(x, z, y){ const i = yLevel(y), P = YA.ponti[i]; if (i === 0) return x > -38.45 && x < -2.5; const H = P.casa; return !!H && x > H.a && x < H.b && Math.abs(z) < W(H.p, x); }
export function yBlocked(x, z, Z, fl, heli){ const f = yFloor(x, z, Z); if (f === null || f < (fl ?? Z) - .75) return true;
  for (const P of YA.ponti){ if (Z < P.y - 1.6 || Z > P.y + 2.6) continue;
    if (Math.abs(Z - P.y) < 2 && Z > P.y - .5 && guscio(P, x, z, PR)) return true;
    for (const B of P.sol) if (B[5] > Z + STEP && B[4] < Z + BODY && inB(B, x, z, PR)) return true;
    for (const T of P.tondi || []) if (T[4] > Z + STEP && T[3] < Z + BODY && Math.hypot(x - T[0], z - T[1]) < T[2] + PR) return true; }
  for (const R of YA.rampe) if (x > R[0] - .1 && x < R[1] + .1 && Math.abs(z - R[2]) < R[3] + .3){ const h = R[4] + (R[5] - R[4]) * Math.max(0, Math.min(1, (x - R[0]) / (R[1] - R[0]))); if (h > Z + STEP && h - .3 < Z + BODY || (R[6] && h > Z + STEP && Z < R[5])) return true;
    if (Math.abs(z - R[2]) > R[3] - .02 && h > R[4] + .5 && h < R[5] - .35 && Math.abs(Z - h) < .5) return true; }   // corrimano: dalla scala non si esce di lato
  const H = YA.pad; if (Z < H[3] - STEP && Z > 6.9 && !(x < 22.1 && Math.abs(z) < .6)){ const d = Math.hypot(x - H[0], z - H[1]); if (d < 4.4) return true; }
  if (heli && Math.abs(Z - H[3]) < 1 && x > H[0] - 1.9 && x < H[0] + 2.9 && Math.abs(z) < 1.3) return true;
  // chiocciola: si entra solo dal gradino giusto, non attraverso il vetro
  const C = YA.chi, d = Math.hypot(x - C.x, z - C.z); if (d < C.r0 + .1 && Z < 13) return true;
  return false; }
// salto da un ponte all'altro: da (x, z, y) nella direzione a (radianti, 0 = prua). { x0, z0, y0, x, z, y, giu } oppure null. Mai fuori bordo, mai dentro pareti o mobili
const libero = (x, z, y, heli) => { const f = yFloor(x, z, y); if (f === null || Math.abs(f - y) > .1 || yBlocked(x, z, y, y, heli)) return false; let n = 0; for (let k = 0; k < 8; k++){ const c = Math.cos(k * Math.PI / 4), s = Math.sin(k * Math.PI / 4); if (!yBlocked(x + c * .1, z + s * .1, y, y, heli) && !yBlocked(x + c * .6, z + s * .6, y, y, heli)) n++; } return n > 1; };
export function yacSalto(x, z, y, a, heli){ const dx = Math.cos(a), dz = Math.sin(a), at = d => [x + dx * d, z + dz * d], P = YA.ponti.flatMap(p => p.c.map(c => c.y)).concat(YA.pad[3]), ponte = h => P.some(q => Math.abs(q - h) < .02), R = (X, Z, h) => ({ x0: x, z0: z, y0: y, x: X, z: Z, y: h, giu: h < y });
  for (let d = .3; d <= 1.9; d += .1){ const [X, Z] = at(d), u = yFloors(X, Z).filter(f => f > y + .9 && f < y + 3.5 && ponte(f)).sort((p, q) => p - q)[0]; if (u === undefined) continue;
    if (yFloors(x, z).some(f => f > y + .9 && f < u + 1.5)) break;   // sopra la testa c'è il soffitto
    for (const e of [.5, .8, 1.1, 1.5]){ const [A, B] = at(d + e); if (libero(A, B, u, heli)) return R(A, B, u); } break; }
  let bordo = false; for (let d = .2; d <= 3; d += .1){ const [X, Z] = at(d), f = yFloor(X, Z, y); if (!bordo && yBlocked(X, Z, y, y - 9, heli) && f !== null) return null;   // una parete davanti
    if (f === null || f < y - .75) bordo = true; else if (bordo) return null; if (bordo && f !== null && f > y - 3.6 && ponte(f) && libero(X, Z, f, heli)) return R(X, Z, f); }
  return null; }
// per la telecamera: pareti e mobili alti
export function yWall(x, z, y){ const P = YA.ponti[yLevel(y)]; if (guscio(P, x, z, .02)) return true; for (const B of P.sol) if (B[5] > y + 1.5 && B[4] < y + 1.5 && inB(B, x, z, .1)) return true; const C = P.c.find(c => c.dentro); return P.y < 1 && (Math.abs(z) > 6.4); }
