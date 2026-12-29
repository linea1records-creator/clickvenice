// Mezzi ACTV nel gioco (richiesta di Pietro, 28/12/2026): vaporetti solo in Canal Grande, bacino di San Marco e canale della Giudecca,
// battelli e motonavi in laguna. Rotte già calcolate in gtvenice/rotte-actv.json (strumenti/mezzi/rotte.py): giri chiusi con le soste ai pontili,
// posizione dall'ora vera, così Online tutti li vedono nello stesso punto. Modelli gtvenice/{vaporetto,battello,motonave}.glb (strumenti/mezzi/).
import * as THREE from "./vendor/three.module.min.js";
import { GLTFLoader } from "./vendor/GLTFLoader.js";

export const MIS = { vaporetto: { L: 23.2, B: 4.48, hp: 300, wk: .45 }, battello: { L: 21.5, B: 3.9, hp: 250, wk: .5 }, motonave: { L: 30.2, B: 5.8, hp: 500, wk: .8 } };
const VER = 1, M = {}, NOTTE = new THREE.Color(0xffc777), GIORNO = new THREE.Color(0);
const ang = d => ((d + 180) % 360 + 360) % 360 - 180;

// flotta: un oggetto per mezzo, sfalsati lungo il giro
export async function flotta(K){
  const r = await fetch("gtvenice/rotte-actv.json?v=" + VER); if (!r.ok) throw new Error("rotte " + r.status); const J = await r.json(), out = [];
  for (const R of J.r){
    const n = R.p.length / 4, la = new Float64Array(n), lo = new Float64Array(n), h = new Float32Array(n), t = new Float64Array(n), a = [0, 0, 0, 0];
    for (let i = 0; i < n; i++){ for (let c = 0; c < 4; c++) a[c] += R.p[i * 4 + c]; la[i] = a[0] / J.k[0]; lo[i] = a[1] / J.k[1]; h[i] = a[2] / J.k[2]; t[i] = a[3] / J.k[3]; }
    const P = { la, lo, h, t, n, T: t[n - 1], f: R.f }, m = MIS[R.m];
    for (let j = 0; j < R.q; j++) out.push({ atv: R.m, linea: R.n, R: P, off: P.T * j / R.q, i: 0, L: m.L * K, Bw: m.B * K, hp: m.hp, wk: m.wk, lat: 0, lng: 0, h: 0, v: 0, ph: j * 1.7 + out.length, cor: null, apre: 0 });
  }
  return out;
}
// dove si trova adesso: posizione, rotta, velocità; `sosta` = fermata vicina nel tempo (pontile e lato)
export function posa(F, now){
  const P = F.R, t = (now / 1000 + F.off) % P.T; let i = F.i; if (!(P.t[i] <= t)) i = 0;
  if (P.t[Math.min(P.n - 1, i + 1)] < t){ let a = i, b = P.n - 1; while (b - a > 1){ const c = a + b >> 1; if (P.t[c] <= t) a = c; else b = c; } i = a; }
  F.i = i = Math.min(i, P.n - 2); const dt = P.t[i + 1] - P.t[i], u = dt > 0 ? (t - P.t[i]) / dt : 0, dy = P.la[i + 1] - P.la[i], dx = P.lo[i + 1] - P.lo[i];
  F.lat = P.la[i] + dy * u; F.lng = P.lo[i] + dx * u; F.h = ((P.h[i] + (P.h[i + 1] - P.h[i]) * u) % 360 + 360) % 360;
  F.v = dt > 0 ? Math.hypot(dy * 111320, dx * 111320 * Math.cos(F.lat * Math.PI / 180)) / dt : 0;
  let s = null, sd = 26; for (const f of P.f){ let d = Math.abs(t - f[0]); d = Math.min(d, P.T - d); if (d < sd){ sd = d; s = f; } } F.sosta = s; F.sd = sd; F.lato = 0;
}
/* accosto al pontile vero: la rotta conosce solo il punto della fermata, il pontone della mappa può essere girato o spostato (anche a mano da tropss).
   Avvicinandosi il mezzo scivola di lato finché il fianco sta a 35 cm dal pontone e parallelo. `pont(id)` = { lat, lng, b (rotta dell'asse) } oppure null */
export function accosta(F, pont){
  const s = F.sosta; if (!s) return; const c = pont(s[1]); if (!c) return;
  const w = Math.max(0, Math.min(1, (26 - F.sd) / 17)), e = w * w * (3 - 2 * w); if (e <= 0) return;
  const k = 111320, kx = k * Math.cos(c.lat * Math.PI / 180), b = Math.abs(ang(F.h - c.b)) > 90 ? c.b + 180 : c.b; if (Math.abs(ang(F.h - b)) > 40 && F.v < .3) return;
  const q = b * Math.PI / 180, dx = (F.lng - c.lng) * kx, dy = (F.lat - c.lat) * k, la = dx * Math.cos(q) - dy * Math.sin(q), sg = la >= 0 ? 1 : -1, vuoi = 2.7 + F.Bw / 2 + .35;
  const g = Math.max(-5, Math.min(5, (vuoi - Math.abs(la)))) * sg * e;
  F.lng += Math.cos(q) * g / kx; F.lat -= Math.sin(q) * g / k; F.h = (F.h + ang(b - F.h) * Math.min(1, e) + 360) % 360; F.lato = sg;   // pontile a sinistra se la barca sta alla sua destra
}
function carica(m, lucido){ const T = M[m] || (M[m] = {}); if (T.p) return T; if (T.err && performance.now() - T.err < 20000) return T;
  T.p = new GLTFLoader().loadAsync("gtvenice/" + m + ".glb?v=" + VER).then(gl => {
    const mats = {}, mat = o => { const n = o.name; if (mats[n]) return mats[n]; let x;
      if (n === "vetro") x = T.vetro = lucido(new THREE.MeshLambertMaterial({ color: 0x141d20, transparent: true, opacity: .62, depthWrite: false, side: THREE.DoubleSide }), .55);
      else if (n === "luce") x = new THREE.MeshBasicMaterial({ map: o.map });
      else if (n === "scritte") x = new THREE.MeshLambertMaterial({ map: o.map, alphaTest: .45, vertexColors: true });
      else { x = new THREE.MeshLambertMaterial({ map: o.map, vertexColors: true }); lucido(x, n === "metallo" ? .5 : .22); }
      if (o.map) o.map.anisotropy = 4; return mats[n] = x; };
    // l'opera viva si schiaccia al pelo dell'acqua: oltre il piano d'acqua del gioco (±100 m) si vedeva la carena rossa per aria
    gl.scene.traverse(o => { if (!o.isMesh) return; o.material = mat(o.material); if (/^(elica|timone)$/.test(o.name) || /^(elica|timone)$/.test(o.parent.name)) return; const g = o.geometry.attributes.position; if (g._pelo) return; g._pelo = 1; for (let i = 0; i < g.count; i++) if (g.getY(i) < -.06) g.setY(i, -.06); }); T.N = {}; gl.scene.children.forEach(o => { T.N[o.name] = o; }); T.ok = true;
  }).catch(e => { console.warn("mezzo ACTV", m, e); T.p = null; T.err = performance.now(); }); return T; }
/* disegno: da lontano il modello leggero, entro `vicino` metri quello pieno, entro 38 anche gli interni. Forme e materiali condivisi tra i mezzi dello stesso tipo */
export function vesti(F, d, dt, o){
  const T = carica(F.atv, o.lucido); if (!T.ok) return false; const N = T.N, G = F.g;
  if (!F.lon){ F.lon = N[F.atv + "_lontano"].clone(); F.lon.scale.setScalar(o.K); G.add(F.lon); }
  const vic = d < o.vicino + (F.isVic ? 6 : 0); F.isVic = vic;
  if (vic && !F.vic){ F.vic = new THREE.Group(); F.vic.scale.setScalar(o.K); F.p = {}; for (const n in N) if (n !== F.atv + "_lontano" && !n.startsWith("punto_")) F.vic.add(F.p[n] = N[n].clone()); G.add(F.vic); }
  F.lon.visible = !vic; if (F.vic) F.vic.visible = vic; if (!vic) return true;
  const p = F.p; p.interni.visible = p.elica.visible = p.timone.visible = d < 38; p.radar.rotation.y -= dt * 2.4; p.elica.rotation.x += dt * (F.v * 4 + .4);
  const gira = ang(F.h - (F.h0 ?? F.h)) / Math.max(.001, dt); F.h0 = F.h; F.tim = (F.tim || 0) + (Math.max(-30, Math.min(30, -gira * 4)) - (F.tim || 0)) * Math.min(1, dt * 2); p.timone.rotation.y = F.tim * Math.PI / 180;
  F.apre += ((F.v < .05 && F.sd < 9 ? 1 : 0) - F.apre) * Math.min(1, dt * 2.2); const sx = (F.lato || (F.sosta ? F.sosta[2] : 1)) > 0;   // si apre solo il cancelletto verso il pontile, scorrendo verso poppa
  for (const [c, q] of [[p.cancello_sx, sx], [p.cancello_dx, !sx]]){ if (c.x0 === undefined) c.x0 = c.position.x; c.position.x = c.x0 - (q ? F.apre * 1.42 : 0); }
  T.vetro.emissive.copy(o.notte ? NOTTE : GIORNO); T.vetro.emissiveIntensity = .55; return true;
}
