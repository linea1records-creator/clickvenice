/* ================= GIRO DI OGGI (San Marco Ristorazione, dentro ClickBusiness) =================
   Prima versione (11.4): il turno sta solo su questo telefono (`ln_giro` = turno aperto, `ln_giri` = turni chiusi), niente server.
   Il riquadro `#giro` sta tra la mappa e la barra in basso; naviga con `startNav` di app.js (con `noRec`: i tragitti di lavoro non insegnano le rotte del pubblico).
   Arrivo = GPS entro ARR metri dalla tappa. Usa `store`, `esc`, `hav`, `haptic`, `toast`, `startNav`, `stopNav`, `lastPos` di app.js. */
(function(){
  if ((typeof CV_GTV !== "undefined" && CV_GTV) || /[?&]modo=gtv/.test(location.search)) return;   // nel gioco non serve
  const ARR = 100, VIA = 200, VIA_S = 20, ACC = 60, GPS_S = 20;   // metri per l'arrivo, metri e secondi per dire «sei ripartito», precisione minima, secondi di validità del GPS
  // luoghi, clienti, giri e orari NON stanno nel codice (il repo è pubblico): arrivano dal server (`smr_giri`) o da un file, copia in `ln_giro_dati`
  let DT = store.get("ln_giro_dati", null);
  const PL = n => (DT && DT.luoghi[n]) || {};
  function valido(d){ try{ const H = /^\d\d:\d\d$/, N = x => typeof x === "string" && x && x.length < 80; return d.tipo === "giri-clickbusiness" && Array.isArray(d.barche) && d.barche.every(N) && Object.keys(d.giri).length > 0
    && Object.values(d.luoghi).every(l => Array.isArray(l.clienti) && l.clienti.every(N) && (l.lat == null || (Math.abs(l.lat) <= 90 && Math.abs(l.lng) <= 180)))
    && Object.values(d.giri).every(g => N(g.nome) && g.tappe.length > 0 && g.tappe.every(t => H.test(t.t) && (!t.max || H.test(t.max)) && d.luoghi[t.n])); }catch(e){ return false; } }
  // motivo, cosa succede: «via» = la tappa si salta, «scusa» = il ritardo non è di chi guida fino al rientro alla base, «nota» = si segna e basta
  const PROB = [["Merce o polybox non pronti", "scusa"], ["Evento non ancora finito", "scusa"], ["Annullata dal cliente", "via"], ["Tappa non raggiungibile", "via"], ["Marea troppo bassa", "nota"], ["Barca ferma o guasta", "nota"], ["Altro problema", "nota"]];
  const I = { x: '<path d="M6 6l12 12M18 6L6 18"/>', su: '<path d="M15 5l-7 7 7 7"/>', li: '<path d="M4 6h1M4 12h1M4 18h1M9 6h11M9 12h11M9 18h11"/>', go: '<path d="M9 5l7 7-7 7"/>' };
  const ic = p => `<svg viewBox="0 0 24 24" aria-hidden="true">${p}</svg>`;
  const VAR = `--f:#f4f7f9;--b:#fff;--t:#12304a;--m:#566c80;--l:#dde5eb;--a:#087f94;--on:#fff;--ro:#c42f2a;font-family:"Exo2V",system-ui,sans-serif;font-size:16px;color:var(--t)`;
  const VARN = `--f:#081420;--b:#0f2030;--t:#eaf2f7;--m:#93a9bb;--l:#1c3143;--a:#38cbdc;--on:#081420;--ro:#ff8a7e;color-scheme:dark`;
  const CSS = `
:is(#giro,#giroF){${VAR}} body.night :is(#giro,#giroF){${VARN}}
:is(#giro,#giroF) *{box-sizing:border-box} :is(#giro,#giroF) :is(button,input,select){font:inherit;color:inherit} :is(#giro,#giroF) button{border:0;background:none;cursor:pointer;touch-action:manipulation}
:is(#giro,#giroF) :is(button,input,select):focus-visible{outline:2px solid var(--a);outline-offset:1px}
:is(#giro,#giroF) svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
:is(#giro,#giroF) .go{display:block;width:100%;min-height:54px;padding:10px 16px;border-radius:12px;background:var(--a);color:var(--on);font-size:18px;font-weight:650}
:is(#giro,#giroF) .se{min-height:48px;padding:8px 14px;border:1px solid var(--l);border-radius:12px;background:var(--b);color:var(--a);font-weight:600}
:is(#giro,#giroF) .pz{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:4px 12px;padding:7px 0;border-top:1px solid var(--l)} :is(#giro,#giroF) .pz:first-child{border-top:0}
:is(#giro,#giroF) .pz>span{overflow-wrap:anywhere} :is(#giro,#giroF) .pz>span small{display:block;color:var(--m);font-size:14px}
:is(#giro,#giroF) .st{display:flex;align-items:center;gap:2px} :is(#giro,#giroF) .st button{width:48px;height:48px;border:1px solid var(--l);border-radius:12px;background:var(--b);font-size:24px;line-height:1;color:var(--a)} :is(#giro,#giroF) .st b{min-width:42px;text-align:center;font-size:20px;font-variant-numeric:tabular-nums}
#giro{flex:0 0 auto;position:relative;z-index:39;max-height:56vh;overflow-y:auto;padding:12px 14px 32px;background:var(--b);border-top:1px solid var(--l)} #giro.hidden{display:none} #giro>*{max-width:640px;margin-inline:auto}
#giro .hd{display:flex;align-items:flex-start;gap:10px} #giro .hd>div{flex:1;min-width:0} #giro h2{margin:0;font-size:22px;font-weight:700;line-height:1.15;color:var(--t);overflow-wrap:anywhere} #giro .hd p{margin:3px 0 0;color:var(--m);line-height:1.35} #giro .hd p b{color:var(--t);font-weight:650} #giro .hd .ri{color:var(--ro);font-weight:650}
#giro .hd button{flex:none;display:grid;place-items:center;width:48px;height:48px;border:1px solid var(--l);border-radius:12px;color:var(--a)}
#giro .az{display:flex;gap:8px;margin-top:10px} #giro .az .se{flex:1 1 0} #giro .az .go{flex:2 1 0;width:auto} #giro .gav{margin:10px 0 0;padding:9px 12px;border-radius:10px;background:var(--f);line-height:1.35} #giro .ls{margin-top:8px}
body.giro :is(#navBar,#ospBtn){display:none!important} body.giro.nav :is(.speedwrap,.fabs,#inst,#miniW){bottom:12px}
#giroF{position:fixed;inset:0;z-index:3500;display:flex;flex-direction:column;background:var(--f)}
#giroF header{display:flex;align-items:center;gap:6px;padding:calc(env(safe-area-inset-top) + 8px) 10px 8px} #giroF header button{display:grid;place-items:center;flex:none;width:48px;height:48px;color:var(--m)} #giroF header h2{flex:1;margin:0;font-size:20px;font-weight:700;line-height:1.2;color:var(--t)}
#giroF main{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:6px 16px 24px} #giroF main>*{max-width:640px;margin-inline:auto} #giroF footer{padding:10px 16px calc(env(safe-area-inset-bottom) + 12px);border-top:1px solid var(--l);background:var(--b)} #giroF footer>*{max-width:640px;margin-inline:auto}
#giroF p{margin:0 0 14px;color:var(--m);line-height:1.45} #giroF h3{margin:22px 0 8px;font-size:17px;font-weight:650;color:var(--t)}
#giroF .li{border:1px solid var(--l);border-radius:16px;background:var(--b);overflow:hidden} #giroF .li>*{width:100%;border-top:1px solid var(--l)} #giroF .li>:first-child{border-top:0}
#giroF .rg{display:flex;align-items:center;gap:12px;min-height:60px;padding:9px 14px;text-align:left} #giroF .rg>span{flex:1;min-width:0;overflow-wrap:anywhere;font-weight:600} #giroF .rg small{display:block;color:var(--m);font-size:14.5px;font-weight:400;line-height:1.35} #giroF .rg small.ri{color:var(--ro)} #giroF .rg>svg{flex:none;color:var(--m)} #giroF .rg time{flex:none;width:46px;font-variant-numeric:tabular-nums;color:var(--m)}
#giroF .rg.qui{box-shadow:inset 0 0 0 2px var(--a);border-radius:14px} #giroF .rg input[type=checkbox]{flex:none;width:24px;height:24px;accent-color:var(--a)} #giroF .rg.no>span{color:var(--m);font-weight:400}
#giroF .tm{display:grid;grid-template-columns:1fr 1fr;gap:10px} #giroF label.c{display:block;color:var(--m);font-size:14.5px} #giroF label.c :is(input,select){display:block;width:100%;min-height:48px;margin-top:5px;padding:0 12px;border:1px solid var(--l);border-radius:11px;background:var(--b);color:var(--t);font-size:17px}
#giroF dl{display:grid;grid-template-columns:1fr auto;gap:8px 14px;margin:16px 0 0} #giroF dt{color:var(--m)} #giroF dd{margin:0;font-weight:650;text-align:right;font-variant-numeric:tabular-nums}`;

  let S = store.get("ln_giro", null), box = null, foglio = null, sig = "", via = 0, wl = null, visto = false, avviso = "";
  const salva = () => store.set("ln_giro", S);
  const giorno = t => new Date(t || Date.now()).toLocaleDateString("sv-SE", { timeZone: "Europe/Rome" });
  const ora = t => new Date(t).toLocaleTimeString("it-IT", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Rome" });
  const minuti = h => { const [a, b] = h.split(":").map(Number); return a * 60 + b; };
  const dataBella = g => new Date(g + "T12:00:00Z").toLocaleDateString("it-IT", { weekday: "long", day: "numeric", month: "long", timeZone: "UTC" });
  const cli = T => T.c || [];   // clienti copiati nel turno: cambiare il file non tocca i turni fatti
  const cur = () => S && S.T[S.i];
  const chiuso = T => !!(T.fatta || T.saltata);
  // minuti rispetto al programma: + = tardi, calcolati nel giorno del turno (vale anche dopo mezzanotte)
  const scarto = (T, t) => { const g = Math.round((Date.parse(giorno(t)) - Date.parse(S.g)) / 864e5); return g * 1440 + minuti(ora(t)) - minuti(T.t); };
  // ritardo scusato: merce non pronta o evento non finito, dal problema fino al rientro alla base
  function scusate(L){ let on = false; return L.map(T => { if (T.base && on) on = false; const r = on; if (T.pr && T.pr.some(x => (PROB.find(p => p[0] === x.m) || [])[1] === "scusa")) on = true; return r; }); }
  const parlaScarto = m => m > 3 ? `${m} min di ritardo` : m < -3 ? `${-m} min in anticipo` : "in orario";
  const pb = T => cli(T).reduce((s, c) => s + ((T.pb && T.pb[c]) || 0), 0);
  const gpsOra = () => { const p = lastPos; return p && Date.now() - p.t < GPS_S * 1000 && !(p.acc > ACC) ? p : null; };
  const lontano = (T, p) => p && T.lat != null ? hav(p.lat, p.lng, T.lat, T.lng) : null;
  const mappaVista = () => { const v = document.getElementById("v-map"); return v && !v.classList.contains("hidden") && !document.body.classList.contains("gm") && !document.body.classList.contains("picking"); };

  function stile(){ if (document.getElementById("giroCss")) return; const s = document.createElement("style"); s.id = "giroCss"; s.textContent = CSS; document.head.appendChild(s); }
  async function sveglio(on){ try{ if (on && !wl && !document.hidden && navigator.wakeLock){ wl = await navigator.wakeLock.request("screen"); wl.addEventListener("release", () => { wl = null; }); } else if (!on && wl){ wl.release(); wl = null; } }catch(e){} }

  /* ---------- riquadro sotto la mappa ---------- */
  function monta(){ stile(); if (!box){ box = document.createElement("section"); box.id = "giro"; box.setAttribute("aria-label", "Giro in corso"); const d = document.getElementById("dock"); d.parentNode.insertBefore(box, d); } }
  function vista(){
    const on = !!S && mappaVista(); document.body.classList.toggle("giro", on); if (box) box.classList.toggle("hidden", !on);
    if (on !== visto){ visto = on; misura(); } }
  function misura(){ if (typeof map !== "undefined" && map) requestAnimationFrame(() => { try{ map.resize(); }catch(e){} }); }
  const passo = (c, k, n) => `<div class="st"><button data-m="${esc(k)}" data-c="${esc(c)}" data-d="-1" aria-label="Uno in meno, ${esc(c)}">−</button><b>${n == null ? "–" : n}</b><button data-m="${esc(k)}" data-c="${esc(c)}" data-d="1" aria-label="Uno in più, ${esc(c)}">+</button></div>`;
  function previsto(T){
    if (NAV && !NAV.arrived && NAV.arrAt && NAV.giro === S.i){ const m = scarto(T, NAV.arrAt); return `Arrivi alle <b>${ora(NAV.arrAt)}</b>${T.ind ? "" : `, <span class="${m > 3 ? "ri" : ""}">${parlaScarto(m)}</span>${T.max && m > minuti(T.max) - minuti(T.t) ? `, <span class="ri">oltre il limite</span>` : ""}`}`; }
    return T.lat == null ? "Posizione da definire: questa tappa non ha la navigazione" : gpsOra() ? "Calcolo l'arrivo…" : "GPS non pronto: puoi segnare l'arrivo a mano"; }
  function disegna(){
    if (!S) return; monta(); const T = cur(), C = T ? cli(T) : []; let h;
    const testa = (t, p) => `<div class="hd"><div><h2>${t}</h2>${p}</div><button data-a="lista" aria-label="Tutte le tappe">${ic(I.li)}</button></div>`;
    if (!T) h = testa("Giro finito", "<p>Controlla gli orari e chiudi il turno.</p>") + `<div class="az"><button class="go" data-a="fine">Chiudi il turno</button></div>`;
    else if (!T.arr) h = testa(esc(T.n), `<p>Prevista alle <b>${T.t}</b>${T.ind ? " (indicativa)" : T.max ? `, al massimo <b>${T.max}</b>` : ""} · tappa ${S.i + 1} di ${S.T.length}</p><p id="giP">${previsto(T)}</p>${T.nota ? `<p>${esc(T.nota)}</p>` : ""}`)
      + `<div class="az"><button class="se" data-a="prob">Problema</button><button class="se" data-a="arr">Sono arrivato</button></div>`;
    else { const m = scarto(T, T.arr);
      h = testa(esc(T.n), `<p>Arrivato alle <b>${ora(T.arr)}</b>${T.ind ? "" : ", " + parlaScarto(m)}</p>${T.nota ? `<p>${esc(T.nota)}</p>` : ""}`)
        + (C.length ? `<div class="ls">${C.map(c => `<div class="pz"><span>${esc(c)}<small>Polybox consegnati</small></span>${passo(c, "pb", T.pb && T.pb[c])}</div>`).join("")}<div class="pz"><span>Vuoti ritirati</span>${passo("vuoti", "vuoti", T.vuoti)}</div></div>` : "")
        + (avviso ? `<p class="gav" role="status">${avviso}</p>` : "")
        + `<div class="az"><button class="se" data-a="prob">Problema</button><button class="go" data-a="fatta">${C.length ? "Consegna fatta" : S.i === S.T.length - 1 ? "Finito" : "Riparti"}</button></div>`; }
    if (T && T.pr && T.pr.length) h += `<p class="gav">Segnato: ${T.pr.map(x => esc(x.m)).join(", ")}</p>`;
    const s2 = h.replace(/<p id="giP">.*?<\/p>/, ""); if (s2 !== sig){ sig = s2; const y = box.scrollTop; box.innerHTML = h; box.scrollTop = y; misura(); } else { const e = document.getElementById("giP"); if (e && T){ const t = previsto(T); if (e.innerHTML !== t) e.innerHTML = t; } }
    vista();
  }
  document.addEventListener("click", e => {
    const b = e.target.closest("#giro button"); if (!b || !S) return; haptic(); const T = cur();
    if (b.dataset.m){ const d = Number(b.dataset.d), k = b.dataset.m; if (k === "vuoti") T.vuoti = Math.max(0, (T.vuoti || 0) + d); else { T.pb = T.pb || {}; T.pb[b.dataset.c] = Math.max(0, (T.pb[b.dataset.c] || 0) + d); }
      const c = b.dataset.c, dd = b.dataset.d; avviso = ""; if (via) via = Date.now();   // mentre conti, i 20 secondi ripartono: non si chiude a metà
      salva(); disegna(); const n = [...box.querySelectorAll("[data-m]")].find(x => x.dataset.c === c && x.dataset.d === dd); if (n) n.focus({ preventScroll: true }); return; }
    ({ lista, fine, prob: problema, arr: () => arrivo(false), fatta: () => fatta() })[b.dataset.a]();
  });

  /* ---------- tappe ---------- */
  function naviga(){
    const T = cur(); if (NAV) stopNav(); if (!T || T.arr || T.lat == null || typeof map === "undefined" || !map) return;
    startNav({ name: T.n, lat: T.lat, lng: T.lng }, { noRec: true }).catch(() => {}); if (NAV) NAV.giro = S.i;
  }
  function arrivo(gps){ const T = cur(); if (!T || T.arr) return; T.arr = Date.now(); T.gps = !!gps; via = 0; avviso = ""; salva(); if (NAV) stopNav(); if (gps) buzz([200, 100, 200]); disegna(); }
  function avanti(){ let i = S.T.findIndex((T, k) => k > S.i && !chiuso(T)); if (i < 0) i = S.T.findIndex(T => !chiuso(T)); S.i = i < 0 ? S.T.length : i; via = 0; avviso = ""; salva(); disegna(); naviga(); }
  function fatta(t){ const T = cur(); if (!T) return; T.fatta = t || Date.now(); avanti(); }
  function vai(i){ const T = S.T[i]; S.i = i; if (chiuso(T)){ T.fatta = T.saltata = null; } via = 0; avviso = ""; salva(); chiudiF(); disegna(); naviga(); }
  function batti(){   // ogni 2 secondi: arrivo e ripartenza col GPS
    if (!S) return; vista(); const T = cur(), p = gpsOra(); if (!T) return;
    const d = lontano(T, p);
    if (!T.arr){ if (d != null && d <= ARR) return arrivo(true); if (!NAV && T.lat != null && !batti.nav && p && mappaVista()){ batti.nav = 1; naviga(); } }
    else if (d != null){
      if (d <= VIA) via = 0; else if (T.gps || d > VIA){ via = via || Date.now();
        // ripartito: la tappa si chiude da sola solo se non manca niente
        if (T.gps && Date.now() - via >= VIA_S * 1000){ const manca = cli(T).filter(c => !(T.pb && T.pb[c] != null)); if (!manca.length) return fatta(via); avviso = `Ti stai allontanando. Mancano i polybox di ${manca.map(esc).join(", ")}: segnali o tocca «Consegna fatta».`; } } }
    disegna();
  }

  /* ---------- fogli a tutto schermo ---------- */
  function apriF(titolo, indietro){ stile(); if (!foglio){ foglio = document.createElement("div"); foglio.id = "giroF"; foglio.setAttribute("role", "dialog"); document.body.appendChild(foglio); } foglio.setAttribute("aria-label", titolo);
    foglio.innerHTML = `<header>${indietro ? `<button data-i aria-label="Indietro">${ic(I.su)}</button>` : ""}<h2 style="${indietro ? "" : "padding-left:8px"}">${titolo}</h2><button data-x aria-label="Chiudi">${ic(I.x)}</button></header><main></main><footer hidden></footer>`;
    foglio.querySelector("[data-x]").onclick = () => { haptic(); chiudiF(); }; if (indietro) foglio.querySelector("[data-i]").onclick = () => { haptic(); indietro(); }; return [foglio.querySelector("main"), foglio.querySelector("footer")]; }
  function chiudiF(){ nSc++; if (foglio) foglio.remove(); foglio = null; }
  function piede(f, h){ f.hidden = false; f.innerHTML = h; }

  function apri(){   // da ClickBusiness → San Marco Ristorazione
    if (window.CV_PAGE || typeof map === "undefined"){ try{ sessionStorage.setItem("ln_giro_apri", "1"); }catch(e){} location.href = "./"; return; }   // servizi.html e le altre pagine non hanno la mappa
    if (S){ allaMappa(); return; } scegli(); }
  function allaMappa(){ chiudiF(); setMode("nautica"); disegna(); setTimeout(() => { misura(); if (cur() && !cur().arr && !NAV) naviga(); }, 250); }
  function carica(h){   // sceglie il file coi giri dal telefono
    const i = document.createElement("input"); i.type = "file"; i.accept = ".json,application/json"; i.onchange = async () => { let d = null; try{ d = JSON.parse(await i.files[0].text()); }catch(e){} if (!valido(d)) return toast("Questo non è un file di giri valido"); DT = d; store.set("ln_giro_dati", d); haptic(); toast("Giri caricati"); h(); }; i.click(); }
  // i giri stanno sul server (`smr_giri`): si leggono a ogni apertura, sul telefono resta la copia per quando manca la rete
  let nSc = 0;
  async function dalServer(){ const a = store.get("ln_smr", null); if (!a || !a.token) return false; let j = null; try{ j = await api("rpc/smr_giri", { method: "POST", ret: true, body: { p_token: a.token } }); }catch(e){ return false; }
    if (!j || !j.ok || !valido(j.d)) return false; const nuovo = JSON.stringify(j.d) !== JSON.stringify(DT); DT = j.d; store.set("ln_giro_dati", DT); return nuovo; }
  async function scegli(letto){
    const n = ++nSc;
    if (letto !== true){ if (!DT){ const [m] = apriF("Giro di oggi"); m.innerHTML = "<p>Leggo i giri…</p>"; } const p = dalServer(), dopo = nuovo => { if (n === nSc && foglio && (DT ? nuovo : true) && !S) scegli(true); };
      if (!DT){ dopo(await p); return; } p.then(dopo); }
    if (!DT){ const [m, f] = apriF("Giro di oggi"); m.innerHTML = "<p>Non trovo i giri: controlla la connessione e riapri. Se hai il file dei giri puoi caricarlo a mano.</p>"; piede(f, `<button class="go">Carica il file dei giri</button>`); f.querySelector("button").onclick = () => carica(() => scegli(true)); return; }
    // «data» = giro di quel giorno (programma mandato); «sett» = giro normale, coi giorni della settimana in cui si fa
    const g0 = giorno(), wd = new Date(g0 + "T12:00:00Z").getUTCDay(), [m] = apriF("Giro di oggi"), K = Object.keys(DT.giri), oggi = K.filter(k => DT.giri[k].data === g0), norm = K.filter(k => !DT.giri[k].data), adatti = norm.filter(k => (DT.giri[k].sett || []).includes(wd));
    const R = DT.periodo, dentro = R && g0 >= R.da && g0 <= R.a, primi = oggi.length || dentro ? oggi : adatti, altri = norm.filter(k => !primi.includes(k)), H = store.get("ln_giri", []);
    const riga = k => { const g = DT.giri[k]; return `<button class="rg" data-g="${esc(k)}"><span>${esc(g.nome)}<small>${esc(g.barca)}${g.chi ? " · " + esc(g.chi) : ""} · dalle ${g.tappe[0].t} alle ${g.tappe[g.tappe.length - 1].t}</small></span>${ic(I.go)}</button>`; };
    m.innerHTML = `<p>${dataBella(giorno()).replace(/^./, c => c.toUpperCase())}. Scegli il giro: la mappa ti porta da una tappa all'altra.</p>
      ${primi.length ? `<div class="li">${primi.map(riga).join("")}</div>` : "<p>Oggi non c'è nessun giro in programma.</p>"}
      ${altri.length ? `<h3>${oggi.length || dentro ? "Giri normali" : "Altri giri"}</h3><div class="li">${altri.map(riga).join("")}</div>` : ""}
      <p style="margin-top:14px">Prova: turno e orari restano su questo telefono e non arrivano ancora all'ufficio.</p><button class="se" id="giC">Cambia il file dei giri</button>
      ${H.length ? `<h3>Turni fatti</h3><div class="li">${H.map((r, i) => `<button class="rg" data-h="${i}"><span>${dataBella(r.g)}<small>${esc(r.nome)} · ${ora(r.da)}-${ora(r.a)} · ${durata(r.a - r.da)}</small></span>${ic(I.go)}</button>`).join("")}</div>` : ""}`;
    m.querySelector("#giC").onclick = () => carica(() => scegli(true));
    m.querySelectorAll("[data-g]").forEach(b => b.onclick = () => { haptic(); prepara(b.dataset.g); }); m.querySelectorAll("[data-h]").forEach(b => b.onclick = () => { haptic(); nSc++; resoconto(H[b.dataset.h], () => scegli()); });
  }
  function prepara(k){
    nSc++;
    const g = DT.giri[k], wd = new Date(giorno() + "T12:00:00Z").getUTCDay(), [m, f] = apriF(esc(g.nome), () => scegli());
    const L = g.tappe.map(x => { const o = { ...x, ...((x.giorni || {})[wd] || {}) }; return { t: o.t, n: o.n, nota: String(o.nota || ""), ind: !!o.ind, max: o.max, si: !o.no }; });
    m.innerHTML = `<label class="c">Barca<select>${DT.barche.map(b => `<option${b === g.barca ? " selected" : ""}>${esc(b)}</option>`).join("")}</select></label><h3>Tappe di oggi</h3><p>Togli la spunta a quelle che oggi non fai.</p>
      <div class="li">${L.map((T, i) => `<label class="rg${T.si ? "" : " no"}"><input type="checkbox" data-t="${i}"${T.si ? " checked" : ""}><span>${esc(T.n)}${T.nota || T.max ? `<small>${[esc(T.nota), T.max && "Al massimo " + T.max].filter(Boolean).join(" · ")}</small>` : ""}</span><time>${T.t}</time></label>`).join("")}</div>`;
    m.querySelectorAll("[data-t]").forEach(c => c.onchange = () => { L[c.dataset.t].si = c.checked; c.closest(".rg").classList.toggle("no", !c.checked); });
    piede(f, `<button class="go">Inizia il turno</button>`);
    f.querySelector("button").onclick = () => { const T = L.filter(x => x.si).map(x => ({ t: x.t, n: x.n, nota: x.nota, ind: x.ind, max: x.max, base: x.n === DT.base, c: PL(x.n).clienti, lat: PL(x.n).lat, lng: PL(x.n).lng })); if (!T.length) return toast("Lascia almeno una tappa"); haptic();
      S = { g: giorno(), k, nome: g.nome, b: m.querySelector("select").value, da: Date.now(), i: 0, T }; salva(); sig = ""; batti.nav = 1; sveglio(true); if (watchId === null){ try{ askCompass(); }catch(e){} startGps(); } const smr = document.querySelector("#smr #smX"); allaMappa(); if (smr) smr.click(); };
  }
  function lista(){
    const [m, f] = apriF("Tutte le tappe"), sc = scusate(S.T);
    m.innerHTML = `<p>${esc(S.nome)} con ${esc(S.b)}, iniziato alle ${ora(S.da)}. Tocca una tappa per andarci o per riaprirla.</p><div class="li">${S.T.map((T, i) => `<button class="rg${i === S.i ? " qui" : ""}" data-t="${i}"><time>${T.t}</time><span>${esc(T.n)}${stato(T, sc[i])}</span></button>`).join("")}</div>`;
    m.querySelectorAll("[data-t]").forEach(b => b.onclick = () => { haptic(); const i = Number(b.dataset.t); if (i === S.i) return chiudiF(); if (chiuso(S.T[i]) && !confirm(`Riaprire ${S.T[i].n}? L'orario di arrivo e i polybox restano.`)) return; vai(i); });
    piede(f, `<button class="se" style="width:100%">Chiudi il turno</button>`); f.querySelector("button").onclick = () => { haptic(); fine(); };
  }
  function stato(T, sc){ const r = []; if (T.arr){ const m = scartoDi(T); r.push(`Arrivo ${ora(T.arr)}${T.ind ? "" : ", " + parlaScarto(m) + (m > 3 && sc ? " (non tuo)" : "")}`); } if (cli(T).length && T.pb) r.push(`${pb(T)} polybox`); if (T.vuoti) r.push(`${T.vuoti} vuoti`);
    return (T.saltata ? `<small class="ri">Saltata</small>` : "") + (r.length ? `<small>${r.join(" · ")}</small>` : "") + (T.pr && T.pr.length ? `<small class="ri">${T.pr.map(x => esc(x.m)).join(", ")}</small>` : ""); }
  let RG = null; const scartoDi = T => { const o = S; if (RG) S = RG; const m = scarto(T, T.arr); S = o; return m; };   // nel resoconto vale il giorno di quel turno
  function problema(){
    const T = cur(), [m] = apriF("Problema a " + esc(T.n)); m.innerHTML = `<div class="li">${PROB.map(([n, k], i) => `<button class="rg" data-p="${i}"><span>${n}<small>${k === "via" ? "Salta la tappa e passa alla prossima" : k === "scusa" ? "Il ritardo dopo non conta come tuo" : "Lo segno e resti su questa tappa"}</small></span></button>`).join("")}</div>`;
    m.querySelectorAll("[data-p]").forEach(b => b.onclick = () => { haptic(); const [n, k] = PROB[b.dataset.p]; T.pr = (T.pr || []).filter(x => x.m !== n).concat({ m: n, at: Date.now() }); salva(); chiudiF(); if (k === "via"){ T.saltata = Date.now(); avanti(); } else disegna(); });
  }
  const durata = ms => { const m = Math.max(0, Math.round(ms / 60000)); return `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, "0")} min`; };
  // sposta un orario tenendo il giorno: serve per correggere inizio e fine
  const conOra = (t, h) => t + (minuti(h) - minuti(ora(t))) * 60000;
  function fine(){
    const [m, f] = apriF("Chiudi il turno", () => { chiudiF(); }), man = S.T.filter(T => !chiuso(T)).length; let da = S.da, a = Date.now(); const a0 = a, da0 = da;
    m.innerHTML = `${man ? `<p>${man === 1 ? "Resta una tappa non fatta." : `Restano ${man} tappe non fatte.`} Se chiudi, il giro finisce qui.</p>` : ""}<div class="tm"><label class="c">Inizio<input type="time" id="giA" value="${ora(da)}"></label><label class="c">Fine<input type="time" id="giB" value="${ora(a)}"></label></div><dl><dt>Ore di turno</dt><dd id="giO"></dd></dl>`;
    const calc = () => { m.querySelector("#giO").textContent = a > da ? durata(a - da) : "Controlla gli orari"; }; calc();
    m.querySelector("#giA").onchange = e => { if (e.target.value) da = conOra(da0, e.target.value); calc(); }; m.querySelector("#giB").onchange = e => { if (e.target.value) a = conOra(a0, e.target.value); calc(); };
    piede(f, `<button class="go">Chiudi il turno</button>`);
    f.querySelector("button").onclick = () => { if (a <= da) return toast("La fine deve venire dopo l'inizio"); haptic(); const r = { ...S, da, a }; delete r.i; store.set("ln_giri", [r, ...store.get("ln_giri", [])].slice(0, 60)); if (NAV) stopNav(); S = null; store.set("ln_giro", null); sig = ""; avviso = ""; sveglio(false); vista(); resoconto(r); };
  }
  function testo(r){ RG = r; const sc = scusate(r.T); const s = [`${r.nome}, ${dataBella(r.g)}`, `Barca ${r.b}, turno ${ora(r.da)}-${ora(r.a)} (${durata(r.a - r.da)})`, ""].concat(r.T.map((T, i) => { const m = T.arr ? scartoDi(T) : 0;
      return `${T.t} ${T.n}: ` + (T.saltata ? "saltata" : T.arr ? `arrivo ${ora(T.arr)}` + (T.ind ? "" : `, ${parlaScarto(m)}${m > 3 && sc[i] ? " (scusato)" : ""}`) : "non fatta") + (T.pb ? `, polybox ${Object.entries(T.pb).map(([c, n]) => `${c} ${n}`).join(", ")}` : "") + (T.vuoti ? `, vuoti ${T.vuoti}` : "") + (T.pr && T.pr.length ? `. ${T.pr.map(x => x.m).join(", ")}` : ""); })).join("\n"); RG = null; return s; }
  function resoconto(r, indietro){
    const [m, f] = apriF("Turno di " + dataBella(r.g), indietro), sc = scusate(r.T); RG = r; const C = r.T.filter(T => T.arr && !T.saltata && !T.ind), ok = C.filter(T => { const i = r.T.indexOf(T); return scartoDi(T) <= 3 || sc[i]; }).length;
    m.innerHTML = `<p>${esc(r.nome)} con ${esc(r.b)}, dalle ${ora(r.da)} alle ${ora(r.a)}.</p><dl style="margin:0 0 18px"><dt>Ore di turno</dt><dd>${durata(r.a - r.da)}</dd><dt>Tappe in orario</dt><dd>${ok} di ${C.length}</dd><dt>Polybox consegnati</dt><dd>${r.T.reduce((s, T) => s + pb(T), 0)}</dd><dt>Vuoti ritirati</dt><dd>${r.T.reduce((s, T) => s + (T.vuoti || 0), 0)}</dd></dl>
      <div class="li">${r.T.map((T, i) => `<div class="rg"><time>${T.t}</time><span>${esc(T.n)}${stato(T, sc[i]) || "<small>Non fatta</small>"}</span></div>`).join("")}</div>`; RG = null;
    piede(f, `<button class="go">Invia il resoconto</button>`);
    f.querySelector("button").onclick = async () => { haptic(); const t = testo(r); try{ if (navigator.share) return await navigator.share({ text: t }); }catch(e){ if (e.name === "AbortError") return; } try{ await navigator.clipboard.writeText(t); toast("Resoconto copiato: incollalo dove vuoi"); }catch(e){ toast("Non riesco a copiarlo"); } };
  }

  /* ---------- avvio ---------- */
  window.GIRO = { apri, aperto: () => !!S };
  if (window.CV_PAGE) return;
  setInterval(batti, 2000);
  document.addEventListener("visibilitychange", () => { if (!document.hidden && S) sveglio(true); });
  const vm = document.getElementById("v-map"); if (vm) new MutationObserver(vista).observe(vm, { attributes: true, attributeFilter: ["class"] });
  if (S){ disegna(); sveglio(true); if (watchId === null) startGps(); }   // app riaperta a turno in corso: si riprende da dove eri
  else try{ if (sessionStorage.getItem("ln_giro_apri")){ sessionStorage.removeItem("ln_giro_apri"); scegli(); } }catch(e){}
})();
