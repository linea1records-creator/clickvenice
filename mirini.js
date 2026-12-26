// Mirini delle armi (richiesta di Pietro, 26/12/2026: tipi come negli sparatutto moderni). Forme e reticoli originali, nessun marchio.
// Qui solo elenco, modelli 3D e reticoli; montaggio, raccolta e mira stanno in gtvenice.js (`MIR`).
/* w = armi, z = ingrandimento (fisso), ot = finestra vera in 3D (1×), altrimenti cannocchiale a schermo. Cecchino: Z = zoom minimo e massimo, asc = velocità ad alzare il cannocchiale, resp = quanto resta del respiro */
export const MIRINI = {
  punto: { n: "Punto rosso", w: ["pistola", "mitra", "fucile", "pompa"], z: 1.25, ot: 1 },
  delta: { n: "Reflex verde", w: ["pistola", "mitra", "fucile"], z: 1.3, ot: 1 },
  olo: { n: "Olografico", w: ["mitra", "fucile", "pompa"], z: 1.4, ot: 1 },
  tre: { n: "Prismatico 3×", w: ["mitra", "fucile"], z: 3 },
  quattro: { n: "Assalto 4×", w: ["fucile", "mitra"], z: 4 },
  rapido: { n: "Rapido 3×", w: ["cecchino"], Z: [1.5, 3], asc: 13, resp: .6 },
  stabile: { n: "Stabile 6×", w: ["cecchino"], Z: [1.5, 6], asc: 6, resp: .35 },
  notte: { n: "Notturno 6×", w: ["cecchino"], Z: [1.5, 6], asc: 7, resp: 1 } };
/* attacco sull'arma: altezza della slitta, quanto sta sopra l'asse del mirino, posizione lungo la canna (canna verso −z) */
export const ATTACCO = { pistola: [.1, .024, .0], fucile: [.118, .056, -.1], mitra: [.115, .04, -.1], pompa: [.077, .04, -.08] };

/* modello: origine al centro della lente, si guarda verso −z; `h` = distanza dalla slitta */
export function mirinoModel(T, k, h = .04){
  const G = new T.Group(), nero = new T.MeshPhongMaterial({ color: 0x1b1d20, specular: 0x5a5e63, shininess: 40 }), opaco = new T.MeshPhongMaterial({ color: 0x0c0d0e, shininess: 8, side: T.DoubleSide }), sabbia = new T.MeshPhongMaterial({ color: 0x6a5d45, specular: 0x2a2620, shininess: 18 });
  const vetro = c => new T.MeshPhongMaterial({ color: c, transparent: true, opacity: .13, specular: 0xffffff, shininess: 120, side: T.DoubleSide, depthWrite: false });
  const box = (w, a, d, m, x, y, z) => { const o = new T.Mesh(new T.BoxGeometry(w, a, d), m); o.position.set(x, y, z); G.add(o); return o; };
  const tubo = (r, s, l, m, z = 0, r2 = r) => { const p = [[r, -l / 2], [r + s, -l / 2], [r2 + s, l / 2], [r2, l / 2], [r, -l / 2]].map(q => new T.Vector2(q[0], q[1])), o = new T.Mesh(new T.LatheGeometry(p, 36).rotateX(Math.PI / 2), m); o.position.z = z; G.add(o); return o; };
  const lente = (r, c, z) => { const o = new T.Mesh(new T.CircleGeometry(r, 32), vetro(c)); o.position.z = z; G.add(o); };
  const vite = (x, y, z, r = .006, l = .008) => { const o = new T.Mesh(new T.CylinderGeometry(r, r, l, 14).rotateZ(Math.PI / 2), nero); o.position.set(x, y, z); G.add(o); };
  const base = (w, d, sotto) => { const a = h - sotto; if (a > .002) box(w, a, d, nero, 0, -sotto - a / 2, 0); box(w + .008, .006, d + .006, nero, 0, -h + .003, 0); };
  if (k === "punto"){ const r = h < .03 ? .014 : .019; tubo(r, .0028, .05, nero); lente(r, 0xff5a40, -.018); base(.018, .034, r); vite(r + .006, .002, 0); const o = new T.Mesh(new T.CylinderGeometry(.006, .006, .008, 14), nero); o.position.y = r + .006; G.add(o); }
  else if (k === "delta"){ const w = h < .03 ? .015 : .019, a = h < .03 ? .013 : .016; box(.003, a * 2, .01, sabbia, -w, 0, 0); box(.003, a * 2, .01, sabbia, w, 0, 0); box(w * 2 + .003, .003, .012, sabbia, 0, a, 0); box(w * 2 + .003, .004, .04, sabbia, 0, -a, .012); const q = new T.Mesh(new T.PlaneGeometry(w * 2, a * 2), vetro(0x5dff9a)); G.add(q); base(w * 1.5, .036, a); }
  else if (k === "olo"){ box(.0035, .046, .042, nero, -.0245, 0, 0); box(.0035, .046, .042, nero, .0245, 0, 0); box(.0525, .0035, .05, nero, 0, .0235, 0); box(.0525, .012, .075, nero, 0, -.026, .008); const q = new T.Mesh(new T.PlaneGeometry(.046, .043), vetro(0x7ab8ff)); q.position.z = -.012; G.add(q); vite(.028, -.026, .03, .004, .006); base(.03, .06, .03); }
  else { const lungo = k === "quattro", r = .017; tubo(r, .003, lungo ? .11 : .07, lungo ? sabbia : nero, 0); tubo(r + .001, .005, .016, opaco, lungo ? .058 : .038); tubo(r + (lungo ? .006 : .003), .003, .03, lungo ? sabbia : nero, lungo ? -.066 : -.044, r); lente(r, 0x3c7bb0, lungo ? -.07 : -.048); lente(r, 0x20364a, lungo ? .055 : .036); vite(r + .007, 0, -.004, .008, .01); const o = new T.Mesh(new T.CylinderGeometry(.008, .008, .01, 16), nero); o.position.set(0, r + .007, -.004); G.add(o); base(.022, lungo ? .07 : .045, r); }
  return G; }

const c1 = n => n.toFixed(1);
/* reticolo a schermo: SVG centrato nel punto mirato (cx, cy). H = altezza dello schermo */
export function reticolo(k, W, H, cx, cy){
  const R = Math.min(W, H) * .43, u = H / 390, alone = (c, r) => `filter="drop-shadow(0 0 ${c1(r * u)}px ${c})"`; let h = "";
  const ln = (x1, y1, x2, y2, w, c) => `<line x1="${c1(x1)}" y1="${c1(y1)}" x2="${c1(x2)}" y2="${c1(y2)}" stroke="${c}" stroke-width="${c1(w)}" stroke-linecap="butt"/>`;
  if (k === "punto") return `<circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(2.6 * u)}" fill="#ff2a1f" ${alone("#ff3b30", 3)}/>`;
  if (k === "delta") return `<path d="M${c1(cx)} ${c1(cy)}l${c1(8 * u)} ${c1(14 * u)}h${c1(-16 * u)}z" fill="none" stroke="#35ff86" stroke-width="${c1(1.9 * u)}" stroke-linejoin="round" ${alone("#20e070", 2.5)}/><circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(1.3 * u)}" fill="#c9ffde"/>`;
  if (k === "olo"){ const r = 21 * u; h = `<g ${alone("#ff3b30", 2)}><circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(r)}" fill="none" stroke="#ff3a2c" stroke-width="${c1(1.5 * u)}"/><circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(1.6 * u)}" fill="#ff3a2c"/>`; for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) h += ln(cx + x * r, cy + y * r, cx + x * (r + 5 * u), cy + y * (r + 5 * u), 1.8 * u, "#ff3a2c"); return h + "</g>"; }
  // cannocchiali: attorno resta scuro ma non nero, bordo spesso di gomma
  h = `<defs><radialGradient id="mrV" cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(R)}" gradientUnits="userSpaceOnUse"><stop offset=".8" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".7"/></radialGradient></defs><path fill="#050607" fill-opacity=".86" fill-rule="evenodd" d="M0 0H${W}V${H}H0Z M${c1(cx - R)} ${c1(cy)}a${c1(R)} ${c1(R)} 0 1 0 ${c1(2 * R)} 0a${c1(R)} ${c1(R)} 0 1 0 ${c1(-2 * R)} 0Z"/><circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(R)}" fill="url(#mrV)"/><circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(R + 7 * u)}" fill="none" stroke="#111315" stroke-width="${c1(15 * u)}"/><circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(R + 14 * u)}" fill="none" stroke="#3a3e42" stroke-width="${c1(1.5 * u)}"/>`;
  if (k === "tre"){ // punta di freccia, ferro di cavallo e tacche
    const r = 34 * u; h += `<g fill="none" stroke="#ff3226" ${alone("#ff3226", 1.6)}><path d="M${c1(cx - 9 * u)} ${c1(cy + 10 * u)}L${c1(cx)} ${c1(cy)}L${c1(cx + 9 * u)} ${c1(cy + 10 * u)}" stroke-width="${c1(3 * u)}"/><path d="M${c1(cx - r * .77)} ${c1(cy + r * .64)}A${c1(r)} ${c1(r)} 0 1 1 ${c1(cx + r * .77)} ${c1(cy + r * .64)}" stroke-width="${c1(2.2 * u)}"/></g>`; h += ln(cx, cy + 20 * u, cx, cy + 62 * u, 1.4 * u, "#0a0a0a"); for (let i = 0; i < 3; i++) h += ln(cx - (9 - i * 2.4) * u, cy + (32 + i * 15) * u, cx + (9 - i * 2.4) * u, cy + (32 + i * 15) * u, 1.4 * u, "#0a0a0a"); return h; }
  // 4×: croce sottile, pali spessi ai lati, centro acceso e scala sotto
  h += ln(cx - R, cy, cx - 62 * u, cy, 4.5 * u, "#0a0a0a") + ln(cx + 62 * u, cy, cx + R, cy, 4.5 * u, "#0a0a0a") + ln(cx, cy + 92 * u, cx, cy + R, 4.5 * u, "#0a0a0a") + ln(cx - 62 * u, cy, cx - 10 * u, cy, 1.4 * u, "#0a0a0a") + ln(cx + 10 * u, cy, cx + 62 * u, cy, 1.4 * u, "#0a0a0a") + ln(cx, cy + 10 * u, cx, cy + 92 * u, 1.4 * u, "#0a0a0a");
  for (let i = 1; i < 5; i++) h += ln(cx - (13 - i * 2) * u, cy + i * 18 * u, cx + (13 - i * 2) * u, cy + i * 18 * u, 1.4 * u, "#0a0a0a");
  return h + `<g ${alone("#ff3226", 2)}>` + ln(cx - 7 * u, cy, cx + 7 * u, cy, 1.8 * u, "#ff3226") + ln(cx, cy - 7 * u, cx, cy + 7 * u, 1.8 * u, "#ff3226") + "</g>"; }
/* centro dei cannocchiali da cecchino diversi dallo standard (sopra o al posto della croce a mil-dot); torna null per lo standard */
export function croceCecchino(k, cx, cy, R){
  const ln = (x1, y1, x2, y2, w, c) => `<line x1="${c1(x1)}" y1="${c1(y1)}" x2="${c1(x2)}" y2="${c1(y2)}" stroke="${c}" stroke-width="${w}"/>`, N = "#050505";
  if (k === "rapido"){ const c = "#ff3226", g = R * .1; return ln(cx - R, cy, cx - R * .34, cy, 7, N) + ln(cx + R * .34, cy, cx + R, cy, 7, N) + ln(cx, cy + R * .34, cx, cy + R, 7, N) + ln(cx - R * .34, cy, cx - g, cy, 1.6, N) + ln(cx + g, cy, cx + R * .34, cy, 1.6, N) + ln(cx, cy + g, cx, cy + R * .34, 1.6, N) + `<circle cx="${c1(cx)}" cy="${c1(cy)}" r="${c1(g)}" fill="none" stroke="${c}" stroke-width="1.8"/><circle cx="${c1(cx)}" cy="${c1(cy)}" r="2.2" fill="${c}"/>`; }
  if (k === "stabile" || k === "notte"){ const c = k === "notte" ? "#eaffea" : "#ff3226", n = k === "notte" ? "#eaffea" : N, p = R * .085; let h = ln(cx - R, cy, cx - 6, cy, 1.2, n) + ln(cx + 6, cy, cx + R, cy, 1.2, n) + ln(cx, cy - R, cx, cy - 6, 1.2, n) + ln(cx, cy + 6, cx, cy + R, 1.2, n);
    for (let i = 1; i <= 8; i++){ const l = i % 2 ? 4 : 8; h += ln(cx - i * p, cy - l, cx - i * p, cy + l, 1.2, n) + ln(cx + i * p, cy - l, cx + i * p, cy + l, 1.2, n) + ln(cx - l, cy + i * p, cx + l, cy + i * p, 1.2, n); if (k === "stabile" && i > 1) for (let j = 1; j < i; j++) h += `<circle cx="${c1(cx + j * p)}" cy="${c1(cy + i * p)}" r="1.1" fill="${N}"/><circle cx="${c1(cx - j * p)}" cy="${c1(cy + i * p)}" r="1.1" fill="${N}"/>`; }
    return h + ln(cx - 6, cy, cx + 6, cy, 1.8, c) + ln(cx, cy - 6, cx, cy + 6, 1.8, c); }
  return null; }
