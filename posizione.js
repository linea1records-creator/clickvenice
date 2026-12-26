/* «La tua posizione» (richiesta di Pietro): la Storia con il personaggio che sta dove sei tu davvero. Qui: permesso, lettura e pulizia del GPS, ricerca del cammino.
   Il movimento sta in gtvenice.js (`POSG`, `pos*`). La posizione vera non esce mai dal telefono: niente registro, scatola nera, salvataggi né Online. */
export const POS = { on: false, f: null, err: "", modo: "auto", w: null, B: [11.96, 45.13, 12.79, 45.67] };   // f = ultima posizione pulita; B = laguna (la mappa finisce lì)
const m2 = (a, b) => { const y = (a.lat - b.lat) * 111320, x = (a.lng - b.lng) * 111320 * Math.cos(a.lat * Math.PI / 180); return Math.hypot(x, y); };
let n = 0, vista = null;
function leggi(g){ const c = g.coords, t = Date.now(), F = POS.f, v = c.speed >= 0 && c.speed !== null ? c.speed : null, q = { lat: c.latitude, lng: c.longitude, acc: Math.round(c.accuracy || 50), v, t, n: ++n };
  POS.err = ""; if (!isFinite(q.lat) || !isFinite(q.lng)) return;
  if (F && q.acc > 60 && q.acc > F.acc * 2 && t - F.t < 15000) return;   // un salto impreciso tra letture buone non conta
  if (F){ const d = m2(F, q); if (v === null && vista) q.v = m2(vista, q) / Math.max(.5, (t - vista.t) / 1000);
    if (d < Math.max(3, Math.min(10, q.acc * .4)) && (q.v || 0) < .6){ vista = q; F.acc = q.acc; F.t = t; F.v = q.v; F.n = n; return; }   // fermi: il GPS balla di qualche metro, il personaggio no
    if (d < 40 && (q.v || 0) < 2.5){ q.lat = F.lat + (q.lat - F.lat) * .65; q.lng = F.lng + (q.lng - F.lng) * .65; } }
  vista = q; POS.f = q; }
const dentro = q => q.lng > POS.B[0] && q.lng < POS.B[2] && q.lat > POS.B[1] && q.lat < POS.B[3];
export function ferma(){ if (POS.w !== null) navigator.geolocation.clearWatch(POS.w); POS.w = null; }
function parte(ok, ko){ ferma(); POS.w = navigator.geolocation.watchPosition(g => { leggi(g); if (ok) ok(); }, e => { POS.err = e.code === 1 ? "no" : "cerco"; if (ko) ko(e); }, { enableHighAccuracy: true, maximumAge: 0, timeout: 20000 }); }
// dal menu: chiede la posizione e fa partire il gioco solo quando c'è
export function entra(via, avviso, stato){
  if (!navigator.geolocation) return avviso("Questo telefono non dà la posizione");
  stato("Cerco la tua posizione…"); let fatto = false; const fine = t => { if (fatto) return; fatto = true; clearTimeout(tm); if (t){ ferma(); stato(null); avviso(t); } else { POS.on = true; via(); } };
  const tm = setTimeout(() => fine("Non trovo la tua posizione: riprova all'aperto"), 45000);
  parte(() => { if (!fatto && POS.f) dentro(POS.f) ? fine() : fine("Sei fuori dalla laguna: questa modalità funziona a Venezia e dintorni"); }, e => { if (e.code === 1) fine("Posizione non permessa: attivala nelle impostazioni del telefono"); });
  document.addEventListener("visibilitychange", () => { if (!document.hidden && POS.on) parte(); });   // tornando nell'app certi telefoni non ricominciano da soli
}
/* Cammino su una griglia di 1 m: `libera(i, j)` dice se ci si sta; torna i punti [i, j] fino alla meta o, se non ci si arriva, fino al punto raggiungibile più vicino a `m`. */
export function cammino(libera, a, b, m, max = 3000){
  const K = (i, j) => (i + 5000) * 10007 + j + 5000, A = new Map(), H = [], h = (i, j) => Math.hypot(i - b[0], j - b[1]);
  const metti = x => { let k = H.push(x) - 1; while (k){ const p = (k - 1) >> 1; if (H[p].f <= x.f) break; H[k] = H[p]; k = p; } H[k] = x; };
  const togli = () => { const r = H[0], x = H.pop(); if (H.length){ let k = 0; for (;;){ let c = 2 * k + 1; if (c >= H.length) break; if (c + 1 < H.length && H[c + 1].f < H[c].f) c++; if (H[c].f >= x.f) break; H[k] = H[c]; k = c; } H[k] = x; } return r; };
  const s = { i: a[0], j: a[1], g: 0, f: h(a[0], a[1]), p: null, ch: false }; A.set(K(s.i, s.j), s); metti(s); let best = s, bd = 1e9, c = 0;
  while (H.length && c++ < max){ const q = togli(); if (q.ch) continue; q.ch = true; const d = Math.hypot(q.i - m[0], q.j - m[1]); if (d < bd){ bd = d; best = q; } if (q.i === b[0] && q.j === b[1]){ best = q; bd = 0; break; }
    for (let x = -1; x < 2; x++) for (let y = -1; y < 2; y++){ if (!x && !y) continue; const i = q.i + x, j = q.j + y; if (!libera(i, j) || (x && y && (!libera(q.i + x, q.j) || !libera(q.i, q.j + y)))) continue;
      const g = q.g + (x && y ? 1.414 : 1), k = K(i, j), o = A.get(k); if (o && (o.ch || o.g <= g)) continue; const w = { i, j, g, f: g + h(i, j), p: q, ch: false }; if (o) o.ch = true; A.set(k, w); metti(w); } }
  const P = []; for (let q = best; q; q = q.p) P.push([q.i, q.j]); P.reverse(); return { P, d: bd, ok: best.i === b[0] && best.j === b[1] }; }
