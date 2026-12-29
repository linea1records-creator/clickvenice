// Modalità Online di GTVenice: la Storia di sempre in una partita a squadre (sala, fasi e tempesta in partita.js). Qui: rete dei giocatori e regole dei colpi;
// disegno e danni stanno in gtvenice.js (blocco `ONG`), che si collega con `ON.collega(api)`. Si carica SOLO scegliendo «Online» (app.js → `onlineVia`).
//
// Rete in due strati, perché il piano gratuito di Supabase dà 2 milioni di messaggi dal vivo al mese per tutto il progetto:
// 1. elenco dei giocatori della partita (RPC `gtv_partita_batti`, ogni 4-12 s): chi c'è, dove, chi è vivo e quali avversari del gioco sono caduti;
// 2. canale della squadra (`gtvsq-<codice>`, sempre) e canali a quadrati di 700 m (`gtvon<partita>-<x>-<y>`), aperti solo con un avversario vero entro 500 m: posizione, colpi e conferme
//    in un solo messaggio «p». Ogni avversario guidato dal gioco è mosso dal telefono che l'ha fatto comparire (`q` nel messaggio); gli altri lo disegnano e mandano i colpi a lui.
// Il server conta i messaggi (`gtv_online_uso`): a 1,4 milioni nel mese i canali restano chiusi fino al mese dopo, così amici, tris e duello continuano.
import { PT, apri } from "./partita.js?v=4";
export const W = ["pistola", "pompa", "fucile", "mitra", "cecchino", "razzi", "coltello", "pugno", "veicolo"];   // veicolo = investito o speronato
const MAXD = [58, 256, 54, 49, 303, 130, 20, 20, 100], MAXB = [200, 200, 200, 200, 200, 300, 0, 0, 200], RATE = [6.75, .7, 5.5, 7, .75, .75, 1, 1, 1], DMAX = [170, 38, 170, 170, 1300, 400, 6, 6, 20];
export const BIT = { aria: 1, nuoto: 2, muro: 4, mira: 8, pugno: 16, barca: 32, auto: 64, ko: 128, skate: 256, protetto: 512, nave: 4096 };
const KY = 111320, KX = 78060, CEL = 700, O = { lat: 45.43, lng: 12.33 }, VIA = 7000;   // VIA = ms senza messaggi: il giocatore sparisce
const $ = s => document.querySelector(s), ora = () => performance.now(), num = v => typeof v === "number" && isFinite(v), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const angD = (a, b) => ((b - a + 540) % 360) - 180, ALFA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";
const caso = n => { const b = new Uint8Array(n); crypto.getRandomValues(b); return Array.from(b, x => ALFA[x % ALFA.length]).join(""); };
const pulisci = s => String(s || "").replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, 14);
export const dist = (a, b) => Math.hypot((a.lat - b.lat) * KY, (a.lng - b.lng) * KX);

export const ON = { on: false, id: "", nome: "", P: new Map(), lista: [], G: null, chiuso: false, pieno: false, rete: true, spari: 0, coda: [], nHit: 0, da: "", st: { tx: 0, rx: 0, scarti: 0 } };
let chiave = "", seq = 0, tx = 0, sporco = false, specT = 0, specK = "", conta = 0, batT = -1e9, batV = false, vicinoT = -1e9, hidden = false;
const CAN = new Set();

/* ---------- elenco dei giocatori ---------- */
function corpo(st){ const m = ON.G.dove(); return { p_m: PT.m, p_id: ON.id, p_chiave: chiave, p_nome: ON.nome, p_posto: PT.posto, p_lv: PT.lv, p_lat: m.lat, p_lng: m.lng, p_st: st, p_vivo: PT.vivo, p_n: 0, p_morti: PT.nuovi.slice(0, 40) }; }
async function batti(now){
  if (batV) return; batV = true; batT = now; const n = Math.min(1500, conta), c = corpo(ON.G.stato() ? 1 : 0), t0 = ora(); c.p_n = n;
  try{ const r = await api("rpc/gtv_partita_batti", { method: "POST", ret: true, body: c });
    if (r && Array.isArray(r.l)){ conta -= n; PT.nuovi.splice(0, c.p_morti.length); ON.rete = true; ON.err = 0; const c0 = ON.chiuso; ON.chiuso = !!r.chiuso; if (ON.chiuso && !c0) chiudiCanali();
      if (ora() - t0 < 1500 && r.ora) r.ora = +r.ora + (ora() - t0) / 2; else r.ora = 0; PT.server(r);
      ON.lista = r.l.filter(x => Array.isArray(x) && typeof x[0] === "string" && num(+x[2]) && num(+x[3]) && x[7]).map(x => ({ id: x[0], nm: pulisci(x[1]) || "Giocatore", lat: +x[2], lng: +x[3], st: +x[4] || 0, posto: +x[5] }));
      for (const g of ON.lista){ const o = ON.P.get(g.id); if (o) o.nm = g.nm; } } }
  catch(e){ ON.rete = false; }
  batV = false; }
function nuovoId(){ ON.id = caso(10); chiave = caso(24); }

/* ---------- canali dal vivo ---------- */
const cella = p => [Math.floor((p.lng - O.lng) * KX / CEL), Math.floor((p.lat - O.lat) * KY / CEL)], nomeC = c => "gtvon" + PT.m + "-" + c[0] + "-" + c[1];
const pronto = n => { try{ const t = RT.topics.get("realtime:" + n); return !!(t && t.ok && RT.open && RT.ws && RT.ws.readyState === 1 && RT.ws.bufferedAmount < 16000); }catch(e){ return false; } };
function chiudiCanali(){ for (const n of CAN) try{ rtLeave(n); }catch(e){} CAN.clear(); }
function canali(m, now){
  let vic = false; for (const g of ON.lista) if (g.st && !PT.compagno(g.id) && dist(g, m) < 500) vic = true; for (const o of ON.P.values()) if (now - o.last < VIA && !PT.compagno(o.id)) vic = true;
  if (vic) vicinoT = now; if (ON.chiuso || now - vicinoT > 12000){ if (CAN.size) chiudiCanali(); return; }
  const vuole = new Set(); for (const [a, b] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [.7, .7], [-.7, .7], [.7, -.7], [-.7, -.7]]) vuole.add(nomeC(cella({ lat: m.lat + b * 320 / KY, lng: m.lng + a * 320 / KX })));
  for (const n of vuole) if (!CAN.has(n)){ CAN.add(n); rtJoin(n, ricevi); } for (const n of CAN) if (!vuole.has(n) && !vuole.has(n + "")){ CAN.delete(n); rtLeave(n); } }

const vicini = now => { let n = 0; for (const o of ON.P.values()) if (now - o.last < VIA) n++; return n; };
let statoTx = null, fuoriT = 0;
function invio(now, m){
  const s = ON.G.stato(); if (!CAN.size && !PT.squadra.size) return; const d = now - tx; if (d < 80) return;
  if (!s){ if (statoTx && d > 200){ statoTx = null; manda(m, { i: ON.id, n: ++seq, t: Math.round(now), z: 1 }); tx = now; } return; }   // entrato in una casa, sul traghetto…: gli altri non lo vedono più
  const N = vicini(now) + 1; let ogni = 1500, mosso = !statoTx; if (!mosso) for (let i = 0; i < s.length; i++) if (Math.abs(s[i] - statoTx[i]) > (i < 2 ? 3 : i < 6 ? 4 : i === 8 ? 2 : i > 10 ? 6 : 0)){ mosso = true; break; }
  const Q = N > 1 ? ON.G.gente(m) : []; if (Q.length) mosso = true;
  if (N < 2) ogni = 2000; else if (mosso){ let v = 1e9; for (const o of ON.P.values()) if (o.qui) v = Math.min(v, dist(o.qui, m)); ogni = Math.max(v < 150 ? 220 : v < 500 ? 400 : 1500, N * N * 25); }   // al massimo ~40 messaggi al secondo per zona, contando chi riceve
  if ((sporco || ON.coda.length) && ogni > 160) ogni = sporco ? 80 : 160; if (d < ogni) return;
  const p = { i: ON.id, n: ++seq, t: Math.round(now), s }; const sp = ON.G.barca(); if (sp && (sp.k !== specK || now - specT > 6000)){ specK = sp.k; specT = now; p.b = sp.d; }
  if (Q.length) p.q = Q; if (seq % 12 === 1) p.nm = ON.nome; if (ON.da && (s[6] & BIT.ko)) p.u = ON.da;
  if (ON.coda.length){ ON.coda = ON.coda.filter(h => now - h.t < 4000); p.h = ON.coda.slice(0, 10).map(h => h.m); }
  const k = {}; let nk = 0; for (const o of ON.P.values()) if (o.ult && now - o.ultT < 5000){ k[o.id] = o.ult; nk++; } if (nk) p.k = k;
  if (manda(m, p)){ statoTx = s; tx = now; sporco = false; } }
function manda(m, p){ let ok = false; for (const n of [PT.squadra.size ? PT.canale() : "", nomeC(cella(m))]) if (n && (CAN.has(n) || n === PT.canale()) && pronto(n)){ rtSend(n, "p", p); ON.st.tx++; conta++; ok = true; } return ok; }

function ricevi(d, ev){
  if (!ON.on || ev !== "p" || !d || typeof d !== "object" || typeof d.i !== "string" || !/^[A-Z0-9]{8,12}$/.test(d.i) || d.i === ON.id || !num(d.n) || !num(d.t)) return; const now = ora(); ON.st.rx++; conta++;
  let o = ON.P.get(d.i); if (!o){ if (ON.P.size >= 16) return; const g = ON.lista.find(x => x.id === d.i); o = { id: d.i, nm: g ? g.nm : "", n: 0, buf: [], off: null, offT: 0, jit: 0, del: 330, last: now, ult: 0, ultT: 0, colpi: {}, hp: 100, bits: 0, spec: null, sv: 0 }; ON.P.set(d.i, o); sporco = true; specT = 0; }
  if (d.n <= o.n) return; o.n = d.n; o.last = now; if (d.nm !== undefined || !o.nm) o.nm = pulisci(d.nm) || o.nm || "Giocatore";
  if (d.z){ o.buf = []; o.qui = null; return; }
  if (d.b && typeof d.b === "object") barca(o, d.b);
  if (Array.isArray(d.s)) posizione(o, d.s, d.t, now, d.u); if (Array.isArray(d.q) && ON.G) ON.G.genteDi(o, d.q.slice(0, 8), now);
  if (d.k && num(d.k[ON.id])) ON.coda = ON.coda.filter(h => h.a !== d.i || h.m[1] > d.k[ON.id]);
  if (Array.isArray(d.h)) for (const h of d.h.slice(0, 10)) colpo(o, h, now); }
// la barca dell'altro: solo campi conosciuti, testi corti e numeri possibili
const TESTI = ["name", "bbCat", "bbBrand", "model", "engType", "engBrand", "engModel", "liftType", "propType"], COL = ["colorHull", "colorStripe", "colorDeck", "colorCop", "colorRub", "colorInt", "colorSport", "colorCasse", "colorBitte", "colorSeat", "colorCusc"];
export function specPulita(b){ const r = {}; for (const k of TESTI) if (typeof b[k] === "string") r[k] = b[k].replace(/[<>"'&]/g, " ").slice(0, 44); for (const k of COL) if (typeof b[k] === "string" && /^#[0-9a-f]{3,8}$|^acciaio$/i.test(b[k])) r[k] = b[k];
  if (num(+b.hp)) r.hp = clamp(+b.hp, 2, 700); if (num(+b.loa) && +b.loa) r.loa = clamp(+b.loa, 2.5, 16); if (num(+b.beam) && +b.beam) r.beam = clamp(+b.beam, 1, 5); if (b.gond) r.gond = true; if (typeof b.x3d === "string" && /^[0-9a-f-]{36}$/i.test(b.x3d)) r.x3d = b.x3d;
  if (b.parts && typeof b.parts === "object"){ r.parts = {}; for (const k of ["deck", "pl", "ws"]) if (typeof b.parts[k] === "boolean") r.parts[k] = b.parts[k]; } return r; }
function barca(o, b){ const s = specPulita(b), k = JSON.stringify(s); if (k !== o.specK){ o.specK = k; o.spec = s; } }
/* stato: [lat, lng × 1e7; altezza cm; direzione, visuale, mira × 10; bit; arma; velocità dm/s; spari; vita; beccheggio, rollio × 10; timone × 100; trim; galleggio cm; lift] */
function posizione(o, s, t, now, u){
  if (s.length < 11 || !s.every(num)) return void ON.st.scarti++; const L = o.buf[o.buf.length - 1];
  const q = { t, lat: s[0] / 1e7, lng: s[1] / 1e7, h: s[2] / 100, d: s[3] / 10, w: s[4] / 10, a: clamp(s[5] / 10, -90, 40), b: s[6] | 0, arma: clamp(s[7] | 0, 0, 7), v: s[8] / 10, sh: s[9] | 0, pi: clamp((s[11] || 0) / 10, -80, 80), ro: clamp((s[12] || 0) / 10, -180, 180), st: clamp((s[13] || 0) / 100, -1, 1), tr: clamp(s[14] || 0, 0, 10), bo: clamp((s[15] || 0) / 100, -4, 14), li: clamp(s[16] || 0, 0, 10) };
  if (q.lat < 45.1 || q.lat > 45.7 || q.lng < 11.9 || q.lng > 12.9 || q.h < -4 || q.h > 130) return void ON.st.scarti++;
  if (L){ if (t <= L.t) return; const dt = (t - L.t) / 1000; if (dist(q, L) > 95 * dt + 8 || (q.b ^ L.b) & 4192) o.buf = []; else if (dt > .6 && dist(q, L) > .3 && L.fermo) o.buf.push({ ...L, t: t - 250 }); q.fermo = dist(q, L) < .04; } else q.fermo = true;   // teletrasporto o salito/sceso: niente scivolata
  o.buf.push(q); if (o.buf.length > 24) o.buf.shift(); o.qui = q.b & BIT.nave && ON.G ? Object.assign({}, q, ON.G.nave(q)) : q; o.hp = clamp(s[10], 0, 100); const ko = !!(q.b & BIT.ko); if (ko && !o.ko && u === ON.id && ON.G) ON.G.steso(o.nm); o.ko = ko;
  const k = now - t; if (o.off === null || k < o.off - 3000){ o.off = k; o.offT = now; } o.off = Math.min(k, o.off + (now - o.offT) * .004); o.offT = now; const j = k - o.off; o.jit = j > o.jit ? o.jit + (j - o.jit) * .5 : o.jit + (j - o.jit) * .04; if (o.tP) o.passo = (o.passo || 250) + (clamp(t - o.tP, 80, 700) - (o.passo || 250)) * .2; o.tP = t; }
// dove disegnarlo adesso: un po' indietro nel tempo, tra due posizioni vere; se il messaggio tarda, prosegue al massimo 0,35 s
ON.vista = function(o, now, dt){
  const B = o.buf; if (!B.length || now - o.last > VIA) return null; const vuole = clamp((o.passo || 250) + 40 + o.jit * 1.1, 200, 900); o.del += clamp(vuole - o.del, -60 * dt, 220 * dt);
  const t = now - o.off - o.del; while (B.length > 2 && B[1].t <= t) B.shift(); const a = B[0], b = B[1]; let r;
  if (!b || t <= a.t){ r = { ...a }; if (!b && t > a.t && !a.fermo && Math.abs(a.v) > .3){ const s = Math.min(.35, (t - a.t) / 1000) * a.v, g = a.d * Math.PI / 180; r.lat += Math.cos(g) * s / KY; r.lng += Math.sin(g) * s / KX; } if (!b && t - a.t > 1200) r.v = 0; }
  else { const u = clamp((t - a.t) / (b.t - a.t), 0, 1), m = k => a[k] + (b[k] - a[k]) * u, g = k => a[k] + angD(a[k], b[k]) * u, c = u > .5 ? b : a; r = { lat: m("lat"), lng: m("lng"), h: m("h"), d: g("d"), w: g("w"), a: m("a"), v: m("v"), pi: m("pi"), ro: g("ro"), st: m("st"), tr: m("tr"), bo: m("bo"), li: m("li"), b: c.b, arma: c.arma, sh: c.sh }; }
  if (o.dis){ const e = dist(r, o.dis), mx = (Math.abs(r.v) * 1.3 + 4) * dt; if (e > mx && e < 12){ const f = Math.max(mx / e, Math.min(1, dt * 9)); r.lat = o.dis.lat + (r.lat - o.dis.lat) * f; r.lng = o.dis.lng + (r.lng - o.dis.lng) * f; } }   // correzione morbida, mai uno scatto
  o.dis = { lat: r.lat, lng: r.lng }; return r; };

/* ---------- colpi: decide chi spara, la vita la toglie chi viene colpito e risponde con la conferma ---------- */
// come: 0 corpo, 1 testa, 2 scafo della barca, 3 = l'ha sparato un avversario del gioco mosso da questo telefono. id che inizia con # = avversario del gioco mosso da un altro telefono
ON.colpisci = function(id, arma, danno, come){ if (!PT.guerra() || !PT.vivo || (come !== 3 && PT.compagno(id))) return false; const bot = id[0] === "#", o = ON.P.get(bot ? ON.G.padrone(+id.slice(1)) : id); if (bot && !o) return false; if (!o || (!bot && o.ko) || (!bot && o.qui && o.qui.b & BIT.protetto)) return false; let w = W.indexOf(arma); if (w < 0) w = 7; const d = clamp(Math.round(danno), 0, (come === 2 ? MAXB : MAXD)[w]); if (!d) return false;
  ON.coda.push({ a: o.id, t: ora(), m: [id, ++ON.nHit, d, w, come | 0, Math.round(ora())] }); if (ON.coda.length > 40) ON.coda.shift(); sporco = true; if (come === 2 || bot) return false;
  let v = o.hp; for (const h of ON.coda) if (h.a === id && h.m[4] !== 2) v -= h.m[2]; return v <= 0; };
function colpo(o, h, now){
  const B = Array.isArray(h) && typeof h[0] === "string" && h[0][0] === "#" ? +h[0].slice(1) : -1;
  if (!Array.isArray(h) || h.length < 6 || (h[0] !== ON.id && !(B >= 0 && ON.G.padrone(B) === ON.id)) || !h.slice(1).every(num)) return; const [, n, d, w, come, t] = h; if (n <= o.ult || n > o.ult + 5000) return; o.ult = n; o.ultT = now; sporco = true;
  const m = ON.G.dove(), kc = w + (come === 2 ? 10 : come === 3 ? 30 + n % 6 * 10 : 0), L = o.colpi[kc], q = o.qui; if (!(d > 0) || w < 0 || w > 8 || !PT.guerra() || (B < 0 && come !== 3 && PT.compagno(o.id)) || d > (come === 2 ? MAXB : MAXD)[w] || (L !== undefined && t - L < 1000 / RATE[w] * .75) || !q || dist(m, q) > DMAX[w] + 25) return void ON.st.scarti++;
  o.colpi[kc] = t; if (B >= 0) return void ON.G.gentePresa(B, d, o); if (ON.G.ferito(d, come, o) && come !== 3) ON.da = o.id; }

/* ---------- ciclo ---------- */
function passo(){ if (!ON.on || !ON.G || document.hidden || !PT.via || PT.locale) return; const now = ora(), m = ON.G.dove(); if (!m) return;
  let q = 12000; for (const g of ON.lista) q = Math.min(q, dist(g, m) < 1500 ? 4000 : 6000); if (PT.nuovi.length || PT.adesso() < 70) q = Math.min(q, 4000); if (now - batT > (ON.rete ? q : 9000)) batti(now);
  canali(m, now); for (const [id, o] of ON.P) if (now - o.last > 25000) ON.P.delete(id); invio(now, m);
  if (CAN.size && Date.now() - (RT.seen || 0) > 32000 && now - (ON.kT || 0) > 15000){ ON.kT = now; rtKick(); } }
ON.tick = passo; ON.presto = () => { batT = -1e9; }; setInterval(passo, 250);
function via(fuori){ if (!ON.on || !ON.G || !PT.via || PT.locale) return; if (fuori) PT.vivo = false; try{ fetch(CONFIG.SUPABASE_URL + "/rest/v1/rpc/gtv_partita_batti", { method: "POST", keepalive: true, headers: { apikey: CONFIG.SUPABASE_KEY, Authorization: "Bearer " + CONFIG.SUPABASE_KEY, "Content-Type": "application/json" }, body: JSON.stringify(corpo(0)) }).catch(() => {}); }catch(e){}
  try{ const m = ON.G.dove(); if (CAN.size) manda(m, { i: ON.id, n: ++seq, t: Math.round(ora()), z: 1 }); }catch(e){} }
document.addEventListener("visibilitychange", () => { if (!ON.on || !ON.G) return; if (document.hidden){ via(false); chiudiCanali(); } else { batT = -1e9; statoTx = null; } });
addEventListener("pagehide", () => via(true));   // chi chiude la pagina è fuori dalla partita
ON.collega = function(G){ ON.G = G; };

/* ---------- ingresso: la sala d'attesa della squadra (partita.js) ---------- */
ON.pt = PT; PT.riceviP = ricevi;
export function entra(vai, cod){ nuovoId(); ON.on = true; apri(ON.id, cod, vai); const w = setInterval(() => { ON.nome = PT.nome; if (PT.via) clearInterval(w); }, 300); }
