// Duello 1 contro 1 a Campo San Polo (GTVenice): stanza, rete, regole e schermo. Il gioco vero (movimento, armi, avatar) resta in gtvenice.js,
// che si collega con `DU.collega(api)`. Si carica SOLO per il duello (app.js → `duelloMenu` / link ?modo=gtv&duello=CODICE): Storia e Battle Royale non lo vedono.
//
// Rete: canale dal vivo di app.js (Supabase Realtime, `rtJoin`/`rtSend`), un solo tipo di messaggio «p» con tutto dentro (posizione, vita, colpi non
// ancora confermati, conferme, e da chi ha creato la partita anche fase, tempo e punteggio): se uno si perde, il successivo lo sostituisce.
// Chi spara decide il colpo e lo numera; resta in ogni messaggio finché l'altro non lo conferma, quindi non si perde e non conta due volte.
export const F = { lat: 45.4375297, lng: 12.3299146 };          // centro del campo (metri: x est, y nord)
export const R0 = 78, RMIN = 5;                                 // confine e raggio finale della Bora (m)
export const PARTENZE = [{ x: -3, y: 63 }, { x: -6, y: -60 }];  // calle a nord e salizada a sud: 124 m, percorso uguale fino al centro, case in mezzo
const KY = 111320, KX = 111320 * Math.cos(F.lat * Math.PI / 180);
export const ARMI_DU = ["pistola", "pompa", "fucile", "pugno"];
const MAXD = [52, 185, 50, 20], RATE = [6.75, .7, 5.5, 1], DMAX = [170, 38, 170, 5];   // danno massimo di un colpo (testa), cadenza e distanza: numeri di `ARMI`, i messaggi fuori da qui si ignorano
const DPS = [1, 2, 3, 5, 8, 12];                                // Bora: gli stessi valori della Battle Royale (`BR_DPS`)
export const T_ROUND = 120e3, T_BORA = 60e3, T_CONTA = 3000, T_FINE = 4200, T_ASSENTE = 2500, T_RIENTRO = 15000, VITTORIE = 3;
const HZ = 100, FERMO = 500, SUBITO = 70;                       // ms tra un messaggio e l'altro: in movimento, da fermo, il minimo quando c'è un colpo
const NOMI_FASE = { ATTESA: 0, CONTA: 1, GIOCO: 2, FINE_ROUND: 3, FINE: 4 };
const { ATTESA, CONTA, GIOCO, FINE_ROUND, FINE } = NOMI_FASE;
const ALFA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";                 // senza I L O 0 1, che si confondono
const $ = s => document.querySelector(s), ora = () => performance.now(), num = v => typeof v === "number" && isFinite(v);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), esc = s => String(s).replace(/[&<>"']/g, c => "&#" + c.charCodeAt(0) + ";");
const angD = (a, b) => ((b - a + 540) % 360) - 180;
const caso = (n, al) => { const L = al || ALFA, out = [], b = new Uint8Array(1); while (out.length < n){ crypto.getRandomValues(b); if (b[0] < 256 - 256 % L.length) out.push(L[b[0] % L.length]); } return out.join(""); };   // senza preferenze per qualche lettera
const pulisciNome = s => String(s || "").replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, 14);
const pulisciCod = s => String(s || "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 12);

export const DU = {
  on: false, code: "", host: false, id: "", ses: 0, nome: "", ph: ATTESA, fermo: true, hp: 100, rid: 0, round: 0, sh: 0, sg: 0, left: 0, pz: 0,
  rd: false, ld: false, G: null, rtt: null, op: null, esito: null, R: R0, st: { tx: 0, rx: 0, by: 0, t0: 0, scarti: 0 }, KX, KY, F, R0,
  // sparati: contatore dei colpi sparati (l'altro li vede e li sente); coda: colpi andati a segno non ancora confermati [n, rid, danno × 10, arma, testa, ora]
  spari: 0, armaS: 0, nHit: 0, coda: [], ultimo: 0
};
const ch = () => "duello-" + DU.code;
const nuovoAvv = (id, ses) => ({ id, ses, nm: "", n: 0, last: ora(), rd: false, ld: false, hp: 100, R: 0, bg: 0, buf: [], off: null, jit: 0, del: 200, sh: null, vinto: false, hb: 0, colpi: {}, mio: 0 });

/* ---------- rete ---------- */
function canale(){ try{ return RT.topics.get("realtime:" + ch()); }catch(e){ return null; } }
const collegato = () => { const t = canale(); return !!(t && t.ok && RT.open && RT.ws && RT.ws.readyState === 1); };
function manda(ev, p){ if (!collegato() || RT.ws.bufferedAmount > 16000) return false; rtSend(ch(), ev, p); DU.st.tx++; return true; }
let tx = 0, seq = 0, sporco = false, statoTx = null, hbT = 0, kickT = 0;
function pacchetto(now){
  const o = DU.op, p = { i: DU.id, o: DU.ses, n: ++seq, t: Math.round(now), f: (DU.rd ? 1 : 0) | (DU.ld ? 2 : 0) | (document.hidden ? 4 : 0) | (DU.esito && DU.esito.mio ? 8 : 0) };
  if (o && o.tRx) p.e = [o.tRx, Math.round(now - o.last)];                       // eco dell'ora dell'altro: misura il ritardo di rete
  if (DU.ph === ATTESA || DU.ph === FINE || seq % 20 === 1){ p.nm = DU.nome; if (DU.hb) p.hb = DU.hb; }
  if (DU.ph !== ATTESA){ p.R = DU.rid; p.l = Math.round(DU.hp * 10); p.k = DU.ultimo; const s = DU.G && DU.G.stato(); if (s){ p.s = s; statoTx = s; } if (DU.coda.length) p.h = DU.coda.slice(0, 12); }
  if (DU.host) p.a = o && !o.via ? o.id : 0, p.g = [DU.ph, DU.round, DU.rid, Math.round(DU.left), DU.sh, DU.sg, DU.pz ? 1 : 0, DU.vinc || 0];
  return p; }
// si manda solo se serve: 10 al secondo in movimento, 2 da fermi, subito (70 ms) per un colpo a segno, la vita o un cambio di fase
function invio(now){
  const d = now - tx; if (d < SUBITO) return; let ogni = 1000;
  if (DU.ph !== ATTESA && DU.ph !== FINE){ ogni = FERMO; const s = DU.G && DU.G.stato(); if (s){ const a = statoTx; let m = !a; if (a) for (let i = 0; i < s.length; i++) if (Math.abs(s[i] - a[i]) > (i < 3 ? 2 : i < 6 ? 3 : 0)){ m = true; break; } if (m) ogni = HZ; } if (DU.coda.length) ogni = Math.min(ogni, 150); }
  if (sporco) ogni = SUBITO; if (d < ogni) return;
  const p = pacchetto(now); if (manda("p", p)){ tx = now; sporco = false; DU.st.by += JSON.stringify(p).length; } }

function ricevi(d, ev){
  if (!DU.on || !d || typeof d !== "object" || typeof d.i !== "string" || d.i.length > 12 || d.i === DU.id) return; const now = ora(); DU.st.rx++;
  if (ev === "via"){ if (DU.op && d.i === DU.op.id) uscito("uscito"); return; }
  if (ev !== "p" || !num(d.n) || !num(d.t) || !num(d.f) || !num(d.o)) return;
  const daHost = Array.isArray(d.g); if (daHost === DU.host) return;                // chi ha creato ascolta l'ospite e viceversa
  if (daHost && d.a && d.a !== DU.id){ if (DU.ph === ATTESA){ if (d.g[0] !== ATTESA || now - (DU.pienoT = DU.pienoT || now) > 9500) piena(); else lobby(); } return; }   // in sala si aspetta un po': chi c'era prima può essere uscito (es. link riaperto in un'altra scheda)
  let o = DU.op;
  if (o && o.id !== d.i){
    // posto già preso: libero solo se l'altro non si sente da un po' e non si sta giocando
    if (DU.ph !== ATTESA && DU.ph !== FINE || now - o.last < 8000){ return; }   // il terzo lo capisce dal campo `a` (chi è ammesso) e vede «Partita piena»
    o = null; }
  if (o && o.ses !== d.o){ if (d.o < o.ses) return; if (DU.ph !== ATTESA && DU.ph !== FINE){ uscito("uscito"); }   // ha ricaricato la pagina a partita iniziata: ha perso la partita
    o = null; }
  if (!o){ DU.pienoT = 0; o = DU.op = nuovoAvv(d.i, d.o); if (!DU.host){ DU.rid = 0; if (DU.esito) DU.esito.rid = 0; if (DU.ph !== FINE) DU.ph = ATTESA; } vibra(30); sporco = true; }
  if (d.n <= o.n) return; o.n = d.n;
  const buco = now - o.last; o.last = now; o.tRx = d.t;
  if (d.nm !== undefined) o.nm = pulisciNome(d.nm) || "Avversario"; if (num(d.hb)) o.hb = d.hb;
  o.rd = !!(d.f & 1); o.ld = !!(d.f & 2); if (d.f & 4){ if (!o.bg) o.bg = now; } else o.bg = 0;
  if (Array.isArray(d.e) && num(d.e[0]) && num(d.e[1])){ const r = now - d.e[0] - d.e[1]; if (r >= 0 && r < 5000) DU.rtt = DU.rtt === null ? r : DU.rtt + (r - DU.rtt) * .15; }
  if ((d.f & 8) && DU.ph !== ATTESA && DU.ph !== FINE && buco < 1e9){ fine(false, "Hai perso la connessione per più di 15 secondi"); }
  if (daHost && d.a === DU.id) segui(d.g, now);
  if (DU.ph === ATTESA) return lobby();
  if (num(d.R) && d.R === DU.rid){
    if (o.R !== d.R){ o.R = d.R; o.buf = []; o.hp = 100; o.sh = null; }
    if (num(d.l)) o.hp = Math.min(o.hp, clamp(d.l / 10, 0, 100));                    // nel round la vita può solo scendere
    if (Array.isArray(d.s)) posizione(o, d.s, d.t, now);
  }
  if (num(d.k)) DU.coda = DU.coda.filter(h => h[0] > d.k);                           // colpi confermati
  if (Array.isArray(d.h)) for (const h of d.h.slice(0, 12)) colpoSubito(o, h, now);
}
/* posizione dell'avversario: [x, z cm; y cm; direzione, visuale, mira × 10; bit; arma; velocità dm/s; spari]. I valori impossibili si scartano. */
function posizione(o, s, t, now){
  if (s.length < 10 || !s.every(num)) return void DU.st.scarti++;
  const q = { t, x: s[0] / 100, y: s[1] / 100, h: s[2] / 100, d: s[3] / 10, w: s[4] / 10, a: clamp(s[5] / 10, -40, 25), b: s[6] | 0, arma: clamp(s[7] | 0, 0, 3), sh: s[9] | 0 }, L = o.buf[o.buf.length - 1];
  if (Math.hypot(q.x, q.y) > R0 + 4 || q.h < -4 || q.h > 80) return void DU.st.scarti++;
  if (L){ if (t <= L.t) return; const dt = (t - L.t) / 1000; if (Math.hypot(q.x - L.x, q.y - L.y) > 14 * dt + 1.5 || q.h - L.h > 9 * dt + 1.5) return void DU.st.scarti++;
    if (t - L.t > 1.7 * HZ && Math.hypot(q.x - L.x, q.y - L.y) < .25 * HZ / 100 * 4 && L.fermo) o.buf.push({ ...L, t: t - HZ });   // era fermo e riparte: il movimento comincia adesso, non dal vecchio messaggio (niente scivolate)
    q.fermo = Math.hypot(q.x - L.x, q.y - L.y) < .03; } else q.fermo = true;
  o.buf.push(q); if (o.buf.length > 40) o.buf.splice(0, o.buf.length - 40);
  // orologio dell'altro: lo scarto più piccolo degli ultimi secondi = messaggio più veloce; quanto variano gli altri decide il ritardo di riproduzione
  const k = now - t; if (o.off === null){ o.off = k; o.offT = now; } o.off = Math.min(k, o.off + (now - o.offT) * .004); o.offT = now;
  const j = k - o.off; o.jit = j > o.jit ? o.jit + (j - o.jit) * .5 : o.jit + (j - o.jit) * .03;
}
/* dove disegnare l'avversario adesso: un po' indietro nel tempo, in mezzo a due posizioni ricevute; se manca il messaggio dopo, prosegue al massimo 0,2 s */
DU.vista = function(now, dt){
  const o = DU.op; if (!o || !o.buf.length) return null; const B = o.buf;
  const vuole = clamp(HZ + 35 + o.jit * 1.15, 140, 420); o.del += clamp(vuole - o.del, -40 * dt, 160 * dt);
  const t = now - o.off - o.del; while (B.length > 2 && B[1].t <= t) B.shift();
  const a = B[0], b = B[1]; let r;
  if (!b || t <= a.t){ r = { ...a }; const p = o.prec; if (!b && t > a.t && p && !a.fermo && a.t > p.t){ const u = Math.min(200, t - a.t) / (a.t - p.t); r.x += (a.x - p.x) * u; r.y += (a.y - p.y) * u; if (!(a.b & 1)) r.h = a.h; } }
  else { const u = clamp((t - a.t) / (b.t - a.t), 0, 1), m = (p, q) => p + (q - p) * u, g = (p, q) => p + angD(p, q) * u;
    r = { x: m(a.x, b.x), y: m(a.y, b.y), h: m(a.h, b.h), d: g(a.d, b.d), w: g(a.w, b.w), a: m(a.a, b.a), b: u > .5 ? b.b : a.b, arma: u > .5 ? b.arma : a.arma, sh: u > .5 ? b.sh : a.sh }; o.prec = a; }
  // correzione morbida quando si torna da una previsione sbagliata (mai uno scatto)
  if (o.dis && o.disR === o.R){ const e = Math.hypot(r.x - o.dis.x, r.y - o.dis.y), mx = 11 * dt; if (e > mx && e < 6){ const f = Math.max(mx / e, Math.min(1, dt * 9)); r.x = o.dis.x + (r.x - o.dis.x) * f; r.y = o.dis.y + (r.y - o.dis.y) * f; } }
  const v = o.dis && o.disR === o.R ? Math.hypot(r.x - o.dis.x, r.y - o.dis.y) / Math.max(dt, .004) : 0; o.v = (o.v || 0) + (Math.min(v, 14) - (o.v || 0)) * Math.min(1, dt * 12); r.v = o.v < .12 ? 0 : o.v;
  o.dis = r; o.disR = o.R; return r; };

/* ---------- colpi ---------- */
// ho colpito l'avversario (deciso da questo telefono): numero, danno; la vita la toglie lui e risponde
DU.colpisci = function(arma, danno, testa){ if (DU.fermo || !DU.op) return false; const w = Math.max(0, ARMI_DU.indexOf(arma)), d = clamp(Math.round(danno), 0, MAXD[w]); if (!d) return false;
  DU.coda.push([++DU.nHit, DU.rid, d * 10, w, testa ? 1 : 0, Math.round(ora())]); if (DU.coda.length > 60) DU.coda.shift(); sporco = true; DU.vistaT = ora(); const v = vitaAvv(); vite(); return v <= 0; };
const vitaAvv = () => { const o = DU.op; if (!o) return 100; let v = o.hp; for (const h of DU.coda) if (h[1] === DU.rid) v -= h[2] / 10; return Math.max(0, v); };
DU.sparato = function(arma){ DU.spari = (DU.spari + 1) % 100000; };
function colpoSubito(o, h, now){
  if (!Array.isArray(h) || h.length < 6 || !h.every(num)) return; const [n, rid, d10, w, testa, t] = h; if (n <= DU.ultimo || n > DU.ultimo + 200) return; DU.ultimo = n; sporco = true;   // già contato, o confermato adesso
  if (rid !== DU.rid || DU.ph !== GIOCO || DU.hp <= 0 || o.R !== rid) return;
  const d = d10 / 10, L = o.colpi[w], m = DU.G && DU.G.dove(), q = o.buf[o.buf.length - 1];
  if (!MAXD[w] || !(d > 0) || d > MAXD[w] + .01 || (L !== undefined && t - L < 1000 / RATE[w] * .8) || (m && q && Math.hypot(m.x - q.x, m.y - q.y) > DMAX[w] + 6)) return void DU.st.scarti++;
  o.colpi[w] = t; danneggia(d, q); }
function danneggia(d, da){ if (DU.hp <= 0) return; DU.hp = Math.max(0, DU.hp - d); sporco = true; if (DU.hp < .5) DU.hp = 0; if (DU.G) DU.G.ferito(d, da, DU.hp <= 0); vite(); }

/* ---------- partita: comanda chi l'ha creata ---------- */
const lati = () => { const s = (DU.rid + (DU.host ? 0 : 1)) & 1; return PARTENZE[s]; };   // un lato a testa, si scambia a ogni round
function preparaRound(){ DU.hp = 100; DU.coda = []; DU.tempo = false; DU.resT = 0; DU.vinc = 0; DU.R = R0; DU.vistaT = -1e9; if (DU.op){ DU.op.hp = 100; DU.op.buf = []; DU.op.colpi = {}; DU.op.sh = null; DU.op.dis = null; } statoTx = null; sporco = true;
  if (DU.G) DU.G.round(lati(), DU.rid); vite(); }
function nuovoRound(){ DU.rid++; DU.ph = CONTA; DU.left = T_CONTA; preparaRound(); schermo(); }
function inizia(){ DU.round = 1; DU.sh = DU.sg = 0; DU.esito = null; DU.pz = 0; DU.rd = false; nuovoRound(); }
function chiudi(v){ DU.vinc = v; if (v === 1) DU.sh++; else if (v === 2) DU.sg++; DU.ph = FINE_ROUND; DU.left = T_FINE; sporco = true; schermo(); }   // v: 1 = chi ha creato, 2 = ospite, 3 = pari (si rigioca)
function segui(g, now){   // l'ospite segue
  if (g.length < 8 || !g.every(num)) return; const [ph, round, rid, left, sh, sg, pz, vinc] = g, rit = (DU.rtt || 80) / 2;
  if (ph === ATTESA){ if (DU.ph !== ATTESA && DU.ph !== FINE) fine(true, "L'altro giocatore ha lasciato la partita", true); return; }
  if (DU.ph === FINE && DU.esito && rid <= (DU.esito.rid || 0)) return;               // già finita (abbandono): aspetto la rivincita
  if (rid < DU.rid && DU.ph !== FINE) return;
  if (rid !== DU.rid || (DU.ph === ATTESA || (DU.ph === FINE && ph !== FINE))){ if (ph === FINE && DU.ph === ATTESA) return; DU.rid = rid; DU.round = round; DU.sh = sh; DU.sg = sg; DU.esito = null; DU.rd = false; DU.ph = Math.min(ph, GIOCO); DU.left = left - rit; preparaRound(); schermo(); }
  DU.pzH = pz; DU.round = round;
  if (ph > DU.ph){ DU.sh = sh; DU.sg = sg; DU.vinc = vinc; DU.left = left - rit; if (ph === FINE) fine(sg > sh, "", false); else { DU.ph = ph; schermo(); } }
  else if (ph === DU.ph && Math.abs(DU.left - (left - rit)) > 250) DU.left = left - rit;
}
function fine(vinto, perche, mio){ if (DU.ph === FINE) return; DU.ph = FINE; DU.pz = 0; DU.rd = false; DU.esito = { vinto, perche, mio: !!mio, rid: DU.rid }; sporco = true; schermo(); }
function uscito(){ const o = DU.op; if (!o) return; const nm = o.nm || "L'avversario"; if (DU.ph !== ATTESA && DU.ph !== FINE) fine(true, nm + " ha lasciato la partita", true); o.via = true; o.rd = false; if (DU.ph === ATTESA) DU.op = null; else o.last = -1e9; schermo(); lobby(); }

let tPrec = 0, nascosto = 0;
function passo(now){
  const dt = Math.min(500, tPrec ? now - tPrec : 0); tPrec = now; if (!DU.on || !DU.code || document.hidden) return; const o = DU.op;
  // chi manca? prima si guarda se la linea caduta è la mia (il server risponde al battito) o quella dell'altro
  const inG = DU.ph === CONTA || DU.ph === GIOCO || DU.ph === FINE_ROUND, zitto = o ? (o.bg ? now - Math.min(o.bg, o.last) : now - o.last) : 0, manca = inG && o && (o.bg || zitto > T_ASSENTE);
  if ((manca || Date.now() - (RT.seen || 0) > 2500 || !collegato()) && now - hbT > 2000){ hbT = now; try{ if (RT.open) RT.ws.send(JSON.stringify({ topic: "phoenix", event: "heartbeat", payload: {}, ref: String(++RT.ref) })); }catch(e){} }
  const muto = Date.now() - (RT.seen || 0) > 5000; if (muto && now - kickT > 8000){ kickT = now; rtKick(); }
  if (manca){ if (!DU.pz) DU.pz = 1; DU.mancaMia = !collegato() || muto; DU.resta = Math.max(0, T_RIENTRO - zitto);
    if (zitto > T_RIENTRO){ if (DU.mancaMia) fine(false, "Hai perso la connessione per più di 15 secondi"); else fine(true, (o.nm || "L'avversario") + " non è rientrato in 15 secondi", true); } }
  else if (DU.pz === 1 && inG){ DU.pz = 2; DU.ripT = now + 2000; DU.mancaMia = false; sporco = true; }          // rientrato: 2 secondi e si riparte
  if (DU.pz === 2 && now > DU.ripT){ DU.pz = 0; sporco = true; }
  const blocca = DU.pz || (!DU.host && DU.pzH);
  if (inG && !blocca && DU.ph !== FINE){ DU.left -= dt;
    if (DU.ph === CONTA && DU.left <= 0){ DU.ph = GIOCO; DU.left += T_ROUND; sporco = true; vibra(60); schermo(); }
    if (DU.ph === GIOCO){ if (DU.left <= 0){ DU.left = 0; DU.tempo = DU.tempo || now; }
      const el = T_ROUND - DU.left; DU.R = el < T_BORA ? R0 : R0 + (RMIN - R0) * Math.min(1, (el - T_BORA) / (T_ROUND - T_BORA));
      const m = DU.G && DU.G.dove(); DU.fuori = !!(m && el > T_BORA && Math.hypot(m.x, m.y) > DU.R && DU.hp > 0);
      if (DU.fuori && !DU.tempo && o && o.hp > 0) danneggiaBora(DPS[Math.min(5, Math.floor((el - T_BORA) / 12000))] * dt / 1000); }
    else DU.fuori = false; }
  if (DU.host){
    if ((DU.ph === ATTESA || DU.ph === FINE) && DU.rd && DU.ld && o && o.rd && o.ld && !o.bg && zitto < 3000) inizia();
    if (DU.ph === GIOCO && !blocca && o){
      const ko = DU.hp <= 0, koA = o.R === DU.rid && o.hp <= 0;
      if ((ko || koA || DU.tempo) && !DU.resT) DU.resT = now;                                  // si aspetta che arrivino i colpi già partiti: se cadono insieme si rigioca
      const sospeso = o.hp > 0 && vitaAvv() <= 0 && now - (DU.resT || now) < 2500;                       // un mio colpo che lo abbatte non è ancora confermato: si aspetta la risposta
      if (DU.resT && !sospeso && now - DU.resT > clamp((DU.rtt || 100) * 1.3 + 300, 380, 1100)){
        if (ko || koA) chiudi(ko && koA ? 3 : koA ? 1 : 2);
        else { const a = Math.round(DU.hp), b = Math.round(o.hp); chiudi(a === b ? 3 : a > b ? 1 : 2); } } }
    else if (DU.ph === FINE_ROUND && !blocca && DU.left <= 0){
      if (DU.sh >= VITTORIE || DU.sg >= VITTORIE) fine(DU.sh > DU.sg, ""); else { if (DU.vinc !== 3) DU.round++; nuovoRound(); } } }
  if ((DU.ph === ATTESA || DU.ph === FINE) && o && !o.via && zitto > 20000){ if (DU.ph === ATTESA){ DU.op = null; lobby(); } else { o.via = true; schermo(); } }
  if (o && o.via && now - o.last < 2000) { o.via = false; schermo(); }
  DU.fermo = !(DU.ph === GIOCO && !blocca && DU.hp > 0 && !DU.tempo);
  invio(now); if (now - (DU.hudT || 0) > 120){ DU.hudT = now; hud(now); } }
function danneggiaBora(d){ DU.hp = Math.max(0, DU.hp - d); if (DU.hp <= 0 && DU.G) DU.G.ferito(0, null, true); if (Math.round(DU.hp) !== DU.hpM){ DU.hpM = Math.round(DU.hp); vite(); sporco = sporco || DU.hp <= 0; } }
DU.tick = passo; setInterval(() => { if (DU.on) passo(ora()); }, 200);   // anche in sala d'attesa e quando il gioco non disegna

document.addEventListener("visibilitychange", () => { if (!DU.on || !DU.code) return; const now = ora();
  if (document.hidden){ nascosto = now; tx = 0; manda("p", pacchetto(now)); return; }
  const via = now - nascosto; tPrec = 0; if (DU.op && DU.ph !== ATTESA && DU.ph !== FINE && via > T_RIENTRO) fine(false, "Sei rimasto fuori dal gioco per più di 15 secondi");
  if (DU.op) DU.op.last = Math.max(DU.op.last, now - 1);            // il conto dei 15 secondi dell'altro riparte da adesso, non da quando sono uscito io
  if (DU.ph !== ATTESA && DU.ph !== FINE && !DU.pz) DU.pz = 1; if (via > 3000 && Date.now() - (RT.seen || 0) > 3000){ kickT = now; rtKick(); } sporco = true; });
addEventListener("pagehide", () => { if (!DU.on || !DU.code) return; if (DU.ph === ATTESA) manda("via", { i: DU.id }); else manda("p", Object.assign(pacchetto(ora()), { f: 4 })); });

/* ---------- schermo: menu, sala d'attesa, partita, risultato ---------- */
const CSS = `
#du,#duHud,#duFine,#duPz{font:15px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#fff;-webkit-tap-highlight-color:transparent;box-sizing:border-box}
#du *,#duHud *,#duFine *{box-sizing:border-box}
#du{position:fixed;inset:0;z-index:2147483100;display:none;align-items:center;justify-content:center;padding:16px;background:var(--gb) center/cover;color:var(--gt);font-family:"Exo2V","Exo 2",system-ui,sans-serif;overflow:auto}
#du.on{display:flex}
#du .b{width:min(440px,100%);margin:auto;background:var(--gb);border:1px solid var(--gl);border-radius:20px;padding:18px 18px 16px;display:flex;flex-direction:column;gap:11px}
#du h2{margin:0;font:700 25px/1.05 "Exo2V","Exo 2",system-ui;letter-spacing:-.01em}
#du p{margin:0;color:var(--gm);font-size:14px}
#du input{width:100%;height:46px;border-radius:12px;border:1.5px solid var(--gl);background:var(--gc);color:var(--gt);font:700 17px/1 "Exo2V","Exo 2",system-ui;padding:0 13px;outline:none;user-select:text;-webkit-user-select:text}
#du input:focus{border-color:var(--ga)}
#duCodI{letter-spacing:.14em;text-transform:uppercase}
#du button,#duFine button{border:1px solid var(--gl);border-radius:14px;min-height:46px;padding:0 18px;font:600 15px/1.1 "Exo2V","Exo 2",system-ui;letter-spacing:.02em;cursor:pointer;background:var(--gc);color:var(--gt)}
#du button.k,#duFine button.k{background:var(--gp);color:var(--gq);border-color:var(--gp)}
#du button.w{background:#14a05a;color:#fff}
#du button:disabled,#duFine button:disabled{opacity:.45}
#du button.t{background:none;min-height:34px;color:var(--gm);font-weight:700;text-decoration:underline}
#du .tr{display:flex;flex-direction:column;gap:9px} #du .r{display:flex;gap:9px} #du .r>*{flex:1}
#duCod{font:700 25px/1 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.13em;background:var(--gc);border-radius:12px;padding:12px;text-align:center;user-select:text;-webkit-user-select:text}
@media (orientation:landscape) and (max-height:480px){#du{padding:8px 16px} #du .b{width:min(620px,100%);gap:8px;padding:12px 18px 8px} #du .tr{flex-direction:row} #du .tr>.r{flex:1.25} #du .tr>#duCod{flex:1;font-size:21px;padding:12px 6px}}
#du .g{display:grid;grid-template-columns:1fr 1fr;gap:9px}
#du .g div{background:var(--gc);border-radius:12px;padding:10px 12px;min-width:0}
#du .g b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:16px}
#du .g small{color:var(--gm)} #du .g .ok small{color:#14a05a}
#duHud{position:fixed;inset:0;z-index:7;pointer-events:none;display:none}
#duHud.on{display:block}
#duTop{position:absolute;top:calc(9px + env(safe-area-inset-top,0px));left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:10px;height:36px;padding:0 13px;border-radius:18px;background:rgba(5,7,6,.68);white-space:nowrap;font-weight:800;font-size:14px}
#duTop span{max-width:104px;overflow:hidden;text-overflow:ellipsis} #duTop .ne{color:#ff7b7b}
#duTop i{font-style:normal;display:inline-flex;gap:3px} #duTop i u{width:9px;height:9px;border-radius:50%;border:2px solid #fff} #duTop i u.p{background:#fff} #duTop .ne u{border-color:#ff7b7b} #duTop .ne u.p{background:#ff5252}
#duT{font:900 18px/1 ui-monospace,Menlo,Consolas,monospace;min-width:46px;text-align:center} #duT.f{color:#ffd54a}
#duMs{position:absolute;top:calc(50px + env(safe-area-inset-top,0px));left:50%;transform:translateX(-50%);font:700 11px/1 system-ui;opacity:.8;text-shadow:0 1px 3px #000} #duMs.x{color:#ff8a8a;opacity:1}
#duB{position:absolute;top:calc(66px + env(safe-area-inset-top,0px));left:50%;transform:translateX(-50%);font:800 12px/1 system-ui;padding:5px 10px;border-radius:99px;background:rgba(5,7,6,.62);color:#cfe3f3;white-space:nowrap;display:none} #duB.on{display:block} #duB.out{background:#c81e1e;color:#fff}
.duV{position:absolute;height:13px;border-radius:4px;background:rgba(5,7,6,.6);border:1px solid rgba(255,255,255,.4);overflow:hidden} .duV s{display:block;height:100%;width:100%;background:#12A361;transition:width .15s}
#duIo{left:50%;transform:translateX(-50%);bottom:calc(84px + env(safe-area-inset-bottom,0px));width:210px;height:17px} #duIo em{position:absolute;inset:0;text-align:center;font:900 12px/15px system-ui;text-shadow:0 1px 2px #000}
#duLui{left:50%;transform:translateX(-50%);top:32%;width:130px;opacity:0;transition:opacity .3s} #duLui.on{opacity:1} #duLui s{background:#ff4d4d}
#duG{position:absolute;left:50%;top:31%;transform:translate(-50%,-50%);font:italic 900 74px/1 "Arial Black",Impact,system-ui;text-shadow:0 4px 18px rgba(0,0,0,.7);text-align:center;width:90%} #duG small{display:block;font:800 17px/1.3 system-ui;margin-top:8px}
#duX{position:absolute;pointer-events:auto;top:calc(9px + env(safe-area-inset-top,0px));right:calc(12px + env(safe-area-inset-right,0px));height:36px;padding:0 13px;border-radius:18px;border:0;background:rgba(5,7,6,.6);color:#fff;font:800 13px/1 system-ui} #duX.s{background:#c81e1e}
#duNb{position:fixed;inset:0;pointer-events:none;opacity:0;transition:opacity .6s;background:radial-gradient(ellipse at center,rgba(180,195,210,.2),rgba(150,168,186,.7) 70%,rgba(120,140,160,.88))} #duNb.on{opacity:1}
#duFine{position:fixed;inset:0;z-index:2147483050;display:none;align-items:center;justify-content:center;background:rgba(5,7,6,.72);padding:16px} #duFine.on{display:flex}
#duFine .b{text-align:center;display:flex;flex-direction:column;gap:9px;min-width:min(330px,100%)} #duFine h2{margin:0;font:italic 900 46px/1 "Arial Black",Impact,system-ui} #duFine h2.v{color:#ffd866} #duFine .p{font:900 31px/1 ui-monospace,Menlo,monospace} #duFine p{margin:0;color:#ddd3ca}
#duFine .r{display:flex;gap:10px;justify-content:center;margin-top:6px} #duFine .r button{min-width:138px}`;
let BOX = null;
function disegna(){ if (BOX) return; const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
  // sta fuori da <body>: il gioco nasconde i figli di body che non sono suoi
  BOX = document.createElement("div"); BOX.id = "duBox"; BOX.innerHTML = `<div id="du"><div class="b"></div></div><div id="duHud"><div id="duNb"></div><div id="duTop"><span id="duN1"></span><i id="duP1"></i><b id="duT">2:00</b><i id="duP2" class="ne"></i><span id="duN2" class="ne"></span></div><div id="duMs"></div><div id="duB"></div>
    <div id="duLui" class="duV"><s></s></div><div id="duIo" class="duV"><s></s><em>100</em></div><div id="duG"></div><button id="duX">Esci</button></div><div id="duFine"><div class="b"></div></div>`;
  document.documentElement.appendChild(BOX);
  let sic = 0; $("#duX").onclick = () => { if (ora() - sic < 3000) return esci(); sic = ora(); const b = $("#duX"); b.textContent = "Sicuro? Perdi la partita"; b.classList.add("s"); setTimeout(() => { b.textContent = "Esci"; b.classList.remove("s"); }, 3000); }; }
const vibra = n => { try{ navigator.vibrate && navigator.vibrate(n); }catch(e){} };
const riquadro = h => { disegna(); $("#du").classList.add("on"); $("#du .b").innerHTML = h; };
const nomeSalvato = () => { try{ const p = JSON.parse(localStorage.getItem("ln_profile") || "null"); if (p && p.clickname) return pulisciNome(p.clickname); return pulisciNome(JSON.parse(localStorage.getItem("ln_du_nome") || '""')); }catch(e){ return ""; } };
const haAccount = () => { try{ const p = JSON.parse(localStorage.getItem("ln_profile") || "null"); return !!(p && p.clickname); }catch(e){ return false; } };
const salvaNome = n => { DU.nome = n; if (!haAccount()) try{ localStorage.setItem("ln_du_nome", JSON.stringify(n)); }catch(e){} };
const campoNome = () => haAccount() ? `<p>Giochi come <b>${esc(nomeSalvato())}</b></p>` : `<input id="duNome" maxlength="14" autocomplete="off" placeholder="Il tuo nome" value="${esc(nomeSalvato())}">`;
function leggiNome(){ const i = $("#duNome"), n = i ? pulisciNome(i.value) : nomeSalvato(); if (!n){ i.focus(); i.placeholder = "Scrivi il tuo nome"; return null; } salvaNome(n); return n; }

/* menu del duello: `avanti` fa partire il caricamento del gioco, `indietro` torna al menu */
let AVANTI = null;
export function menu(avanti, indietro){ AVANTI = avanti; DU.op = null;
  riquadro(`<h2>Duello 1 contro 1</h2><p>Campo San Polo. Vince chi arriva per primo a 3 round.</p>${campoNome()}
    <button class="k" id="duCrea">Crea partita</button><div class="r"><input id="duCodI" maxlength="14" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Codice"><button id="duEntra">Entra con codice</button></div><p id="duErr" style="color:#ff9b9b;display:none"></p><button class="t" id="duInd">Indietro</button>`);
  $("#duCrea").onclick = () => { if (leggiNome()) entra(caso(8), true); };
  $("#duEntra").onclick = () => { const c = pulisciCod($("#duCodI").value); if (c.length !== 8){ const e = $("#duErr"); e.style.display = ""; e.textContent = "Il codice ha 8 lettere e numeri."; return; } if (leggiNome()) entra(c, false); };
  $("#duInd").onclick = () => { $("#du").classList.remove("on"); indietro(); }; }
/* aperto da un link: senza nome lo si chiede, poi si entra */
export function daLink(cod, avanti){ AVANTI = avanti; const c = pulisciCod(cod); let mio = false; try{ mio = sessionStorage.getItem("ln_du_host") === c; }catch(e){}
  if (nomeSalvato()){ DU.nome = nomeSalvato(); return entra(c, mio); }
  riquadro(`<h2>Ti hanno sfidato</h2><p>Duello 1 contro 1 a Campo San Polo.</p>${campoNome()}<button class="k" id="duVai">Entra</button>`); $("#duVai").onclick = () => { if (leggiNome()) entra(c, mio); }; }
export function entra(cod, host){ DU.on = true; DU.code = cod; DU.host = host; DU.nome = DU.nome || nomeSalvato(); DU.st.t0 = Date.now(); DU.ses = Date.now();
  try{ const k = "ln_du_id_" + cod; DU.id = sessionStorage.getItem(k) || caso(6); sessionStorage.setItem(k, DU.id); if (host) sessionStorage.setItem("ln_du_host", cod); }catch(e){ DU.id = caso(6); }
  try{ history.replaceState(null, "", "?" + new URLSearchParams([...new URLSearchParams(location.search)].filter(([k]) => !/^(modo|duello|br)$/.test(k)).concat([["modo", "gtv"], ["duello", cod]]))); }catch(e){}
  try{ RT.seen = Date.now(); rtJoin(ch(), ricevi); }catch(e){ console.warn("duello", e); }
  lobby(true); if (AVANTI){ const f = AVANTI; AVANTI = null; f(); } }
const link = () => new URL("./?modo=gtv&duello=" + DU.code, location.href).href;
function piena(){ DU.on = false; try{ rtLeave(ch()); }catch(e){} riquadro(`<h2>Partita piena</h2><p>Ci sono già due giocatori. Chiedi un altro codice o crea una partita tua.</p><button class="k" id="duAltra">Torna al menu</button>`); $("#duAltra").onclick = () => { location.href = "./?modo=gtv"; }; }
let LK = "";
function lobby(nuova){ if (!DU.on || DU.ph !== ATTESA) return; disegna(); if (nuova) LK = "";
  if (!$("#duSala")){ riquadro(`<div id="duSala" style="display:contents"><h2>Duello · Campo San Polo</h2>${DU.host ? `<div class="tr"><div id="duCod">${DU.code}</div><div class="r"><button class="w" id="duWa">Manda su WhatsApp</button><button id="duCp">Copia link</button></div></div>` : `<p>Partita <b>${DU.code}</b></p>`}
      <div class="g" id="duGg"></div><p id="duSt"></p><button class="k" id="duOk">Pronto</button><button class="t" id="duVia">Esci</button></div>`);
    if (DU.host){ $("#duWa").onclick = () => { open("https://wa.me/?text=" + encodeURIComponent("Ti sfido a un duello 1 contro 1 a Campo San Polo su GTVenice. Entra qui: " + link()), "_blank"); };
      $("#duCp").onclick = async () => { try{ await navigator.clipboard.writeText(link()); $("#duCp").textContent = "Copiato"; }catch(e){ prompt("Copia il link", link()); } }; }
    $("#duOk").onclick = () => { DU.rd = !DU.rd; sporco = true; if (DU.G) DU.G.tocco(); try{ gtvLand(); }catch(e){} lobby(); }; $("#duVia").onclick = esci; }
  const o = DU.op, riga = (n, ld, rd, io) => `<div class="${rd && ld ? "ok" : ""}"><b>${esc(n)}</b><small>${!ld ? "sta caricando…" : rd ? "pronto" : io ? "tocca Pronto" : "non ancora pronto"}</small></div>`;
  const h = riga(DU.nome, DU.ld, DU.rd, 1) + (o ? riga(o.nm || "…", o.ld, o.rd) : `<div><b>…</b><small>${DU.host ? "aspetto l'avversario" : "cerco chi ha creato la partita"}</small></div>`);
  const s = !collegato() ? "Mi collego…" : DU.pienoT && !o ? "C'è già un altro giocatore: controllo se si libera il posto…" : !o ? (DU.host ? "Manda il link o il codice al tuo avversario." : "Se non risponde, controlla il codice o chiedi un link nuovo.") : DU.hb && o.hb && DU.hb !== o.hb ? "Le vostre mappe non sono uguali: ricaricate tutti e due la pagina." : DU.rd && !DU.ld ? "Finisco di caricare, poi si parte." : "Si parte quando siete pronti tutti e due.";
  const k = h + s + DU.rd; if (k === LK) return; LK = k; $("#duGg").innerHTML = h; $("#duSt").textContent = s; const b = $("#duOk"); b.textContent = DU.rd ? "Pronto ✓ · annulla" : "Pronto"; }
setInterval(() => { if (DU.on && DU.ph === ATTESA && DU.code) lobby(); }, 700);
export function esci(){ manda("via", { i: DU.id }); DU.on = false; setTimeout(() => { try{ rtLeave(ch()); }catch(e){} location.href = "./?modo=gtv"; }, 250); }

function vite(){ if (!BOX) return; const v = Math.ceil(DU.hp), s = $("#duIo s"); s.style.width = v + "%"; s.style.background = v > 60 ? "#12A361" : v > 25 ? "#f0a800" : "#ff4d4d"; $("#duIo em").textContent = v; $("#duLui s").style.width = vitaAvv() + "%"; }
const pallini = n => Array.from({ length: VITTORIE }, (_, i) => `<u class="${i < n ? "p" : ""}"></u>`).join("");
function schermo(){ disegna(); const inG = DU.ph !== ATTESA; $("#du").classList.toggle("on", !inG); $("#duHud").classList.toggle("on", inG && DU.ph !== FINE); $("#duFine").classList.toggle("on", DU.ph === FINE); document.documentElement.classList.toggle("duGioca", inG);
  if (!inG){ LK = ""; lobby(); return; } const mio = DU.host ? DU.sh : DU.sg, suo = DU.host ? DU.sg : DU.sh;
  $("#duN1").textContent = DU.nome; $("#duN2").textContent = (DU.op && DU.op.nm) || "Avversario"; $("#duP1").innerHTML = pallini(mio); $("#duP2").innerHTML = pallini(suo);
  if (DU.ph === FINE){ const E = DU.esito, o = DU.op, via = !o || o.via; $("#duFine .b").innerHTML = `<h2 class="${E.vinto ? "v" : ""}">${E.vinto ? "Hai vinto" : "Hai perso"}</h2><div class="p">${mio} – ${suo}</div><p>${esc(DU.nome)} contro ${esc((o && o.nm) || "avversario")}</p>${E.perche ? `<p>${esc(E.perche)}</p>` : ""}<p id="duRv"></p><div class="r"><button class="k" id="duRi">Rivincita</button><button id="duEs">Esci</button></div>`;
    $("#duRi").onclick = () => { DU.rd = !DU.rd; sporco = true; schermo(); }; $("#duEs").onclick = esci; $("#duRi").disabled = via; $("#duRi").textContent = DU.rd ? "Aspetto l'altro…" : "Rivincita"; DU.rvK = null; } }
function hud(now){ if (DU.ph === ATTESA) return; const o = DU.op;
  if (DU.ph === FINE){ const k = !o || o.via ? "L'altro giocatore non c'è più." : o.rd ? (o.nm + " vuole la rivincita") : DU.rd ? "Serve anche il sì di " + o.nm + "." : ""; if (k !== DU.rvK){ DU.rvK = k; const e = $("#duRv"); if (e) e.textContent = k; const b = $("#duRi"); if (b) b.disabled = !o || !!o.via; } return; }
  const s = Math.ceil(DU.left / 1000), T = $("#duT"); T.textContent = DU.ph === GIOCO ? Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") : DU.ph === CONTA ? "2:00" : "–"; T.classList.toggle("f", DU.ph === GIOCO && s <= 60);
  const ms = $("#duMs"); ms.textContent = DU.rtt === null ? "" : Math.round(DU.rtt) + " ms"; ms.classList.toggle("x", DU.rtt > 250);
  const B = $("#duB"), el = T_ROUND - DU.left; B.className = DU.ph !== GIOCO ? "" : DU.fuori ? "on out" : el > T_BORA - 10000 ? "on" : ""; B.textContent = DU.fuori ? "Sei nella Bora: vai verso il centro" : el > T_BORA ? "La Bora si stringe" : "Tra poco arriva la Bora"; $("#duNb").classList.toggle("on", !!DU.fuori);
  $("#duLui").classList.toggle("on", now - (DU.vistaT || -1e9) < 2500);
  const mio = DU.host ? 1 : 2; let g = "", p = "";
  if (DU.pz === 1 || (DU.pzH && !DU.host && !DU.pz)){ g = "Pausa"; p = DU.mancaMia ? "Connessione persa, provo a rientrare" : (o ? o.nm : "L'altro") + " ha perso la connessione"; if (DU.pz === 1) p += " · " + Math.ceil((DU.resta ?? T_RIENTRO) / 1000) + " s"; }
  else if (DU.pz === 2){ g = "Si riparte"; }
  else if (DU.ph === CONTA){ g = String(Math.max(1, s)); p = "Round " + DU.round; }
  else if (DU.ph === GIOCO){ if (DU.tempo) g = "Tempo"; else if (T_ROUND - DU.left < 700) g = "Via"; }
  else if (DU.ph === FINE_ROUND){ g = DU.vinc === 3 ? "Pari" : DU.vinc === mio ? "Round tuo" : "Round perso"; p = DU.vinc === 3 ? "Si rigioca" : (DU.host ? DU.sh : DU.sg) + " – " + (DU.host ? DU.sg : DU.sh); }
  const k = g + "|" + p; if (k !== DU.gK){ DU.gK = k; $("#duG").innerHTML = g ? esc(g) + (p ? `<small>${esc(p)}</small>` : "") : ""; } }
/* il gioco si collega: G = { stato(), dove(), round(partenza, rid), ferito(danno, da, morto), tocco() } */
DU.collega = G => { DU.G = G; }; DU.caricato = hb => { DU.ld = true; DU.hb = hb || 0; sporco = true; lobby(); };
DU.lati = lati; DU.schermo = schermo; DU.FASI = NOMI_FASE;
