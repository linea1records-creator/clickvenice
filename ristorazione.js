/* ================= SAN MARCO RISTORAZIONE (dentro ClickBusiness) =================
   Accesso con l'account clickVenice; il ruolo e le funzioni di ognuno li decide il server (`smr_profili`, `smr_funzioni` in sql/ristorazione.sql).
   Nuova funzione = nome in `smr_funzioni` + voce in `FUNZ` qui sotto. Usa `api`, `store`, `esc`, `haptic`, `toast` di app.js.
   Quello che si scrive va prima in coda sul telefono (`ln_smr_coda`) e poi al server: senza rete non si perde niente. */
(function(){
  const RUOLI = { admin: "Amministratore", segreteria: "Segreteria" };
  const FUNZ = { quantita: ["Quantità clienti", "Da scrivere e aggiornare ogni giorno", '<path d="M8 4h8M9 2.8h6v3H9zM8 4.3H5.5v17h13v-17H16M8.5 11h7M8.5 15h7"/>', () => apriGiorno(oggi())],
    giro: ["Giro di oggi", "Le tappe del turno sulla mappa", '<path d="M3 15.5h18l-2.2 4.5H5.2zM12 15V4l6 7h-6"/>', () => GIRO.apri()] };
  const ERR = { credenziali: "Nome utente o PIN sbagliati.", troppi_tentativi: "Troppi tentativi: riprova tra 15 minuti.", senza_profilo: "Questo account non ha un profilo San Marco Ristorazione.",
    doppio: "Questo nome c'è già.", ultima: "Deve restare almeno una voce.", dati: "Dato non valido." };
  const I = { x: '<path d="M6 6l12 12M18 6L6 18"/>', su: '<path d="M15 5l-7 7 7 7"/>', giu: '<path d="M9 5l7 7-7 7"/>' };
  const ic = p => `<svg viewBox="0 0 24 24" aria-hidden="true">${p}</svg>`;
  const CSS = `
#smr{--f:#f4f7f9;--b:#fff;--k:#edf2f5;--t:#12304a;--m:#566c80;--l:#dde5eb;--a:#087f94;--ro:#c42f2a;position:fixed;inset:0;z-index:3500;display:flex;flex-direction:column;background:var(--f);color:var(--t);font-family:"Exo2V",system-ui,sans-serif;font-size:16px}
body.night #smr{--f:#081420;--b:#0f2030;--k:#1a2f44;--t:#eaf2f7;--m:#93a9bb;--l:#1c3143;--a:#38cbdc;--ro:#ff8a7e;color-scheme:dark}
#smr *{box-sizing:border-box} #smr :is(button,input){font:inherit;color:inherit} #smr button{border:0;background:none;cursor:pointer;touch-action:manipulation}
#smr :is(button,input):focus-visible{outline:2px solid var(--a);outline-offset:1px}
#smr svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#smr header{display:flex;align-items:center;gap:6px;padding:calc(env(safe-area-inset-top) + 8px) 10px 8px} #smr header button{display:grid;place-items:center;flex:none;width:44px;height:44px;color:var(--m)}
#smr header div{flex:1;min-width:0} #smr h2{margin:0;font-size:20px;font-weight:700;color:var(--t);line-height:1.2} #smr header small{color:var(--m);font-size:14px}
#smr main{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:6px 16px calc(env(safe-area-inset-bottom) + 24px)} #smr main>*{max-width:760px;margin-inline:auto}
#smr .log{max-width:380px;padding-top:7vh} #smr .log h3{margin:0 0 4px;font-size:26px;font-weight:700;line-height:1.15;color:var(--t)} #smr p{margin:0 0 18px;color:var(--m);line-height:1.45}
#smr label{display:block;margin:0 0 14px;font-size:14.5px;color:var(--m)} #smr label input{display:block;margin-top:5px}
#smr input{width:100%;min-height:48px;padding:0 13px;border:1px solid var(--l);border-radius:11px;background:var(--b);color:var(--t);font-size:17px;outline-offset:0}
#smr .go{display:block;width:100%;min-height:50px;padding:10px 16px;border-radius:12px;background:var(--a);color:var(--b);font-weight:600} #smr .go:disabled{opacity:.55} #smr .go.g{border:1px solid var(--l);background:none;color:var(--a)}
#smr .er{min-height:22px;margin:0 0 10px;color:var(--ro);font-size:15px}
#smr .fz{display:flex;align-items:center;gap:14px;width:100%;min-height:76px;margin-bottom:10px;padding:14px 16px;border:1px solid var(--l);border-radius:16px;background:var(--b);text-align:left} #smr .fz>svg{flex:none;width:30px;height:30px;color:var(--a)} #smr .fz b{display:block;font-size:18px;font-weight:600} #smr .fz small{color:var(--m);font-size:14.5px}
#smr .gg{display:flex;align-items:center;gap:6px;margin-bottom:12px} #smr .gg button{display:grid;place-items:center;flex:none;width:48px;height:48px;border:1px solid var(--l);border-radius:12px;background:var(--b)} #smr .gg label{position:relative;flex:1;margin:0;min-height:48px;display:grid;place-items:center;text-align:center;border:1px solid var(--l);border-radius:12px;background:var(--b);color:var(--t);font-size:17px;font-weight:600} #smr .gg label input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer} #smr .gg label:focus-within{outline:2px solid var(--a)}
#smr .st{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 12px;margin-bottom:10px;font-size:15px;color:var(--m)} #smr .st b{color:var(--t);font-weight:600} #smr .st .ko{color:var(--ro)}
#smr .az{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px} #smr .az button{flex:1 1 150px;min-height:44px;padding:8px 12px;border:1px solid var(--l);border-radius:11px;background:var(--b);color:var(--a);font-size:15px;font-weight:600}
#smr .li{border:1px solid var(--l);border-radius:16px;background:var(--b);overflow:hidden} #smr .cl{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:11px 14px;border-top:1px solid var(--l)} #smr .cl:first-child{border-top:0} #smr .cl.hid{display:none}
#smr .nm{flex:1 1 130px;min-width:0} #smr .nm b{display:block;font-weight:600;overflow-wrap:anywhere} #smr .nm button{min-height:32px;padding:0;color:var(--m);font-size:14px;text-align:left;overflow-wrap:anywhere} #smr .nm button.on{color:var(--a)}
#smr .qs{display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-end} #smr .qs label{width:88px;margin:0;font-size:12.5px;text-align:center;overflow:hidden;text-overflow:ellipsis;white-space:nowrap} #smr .qs input{margin-top:3px;padding:0 6px;background:var(--f);text-align:center;font-size:20px;font-weight:600;font-variant-numeric:tabular-nums} #smr .qs input.ok{border-color:var(--a)} #smr .qs input::placeholder{color:var(--m);opacity:.55;font-weight:400} #smr .qs input.bad{border-color:var(--ro)}
#smr .nt{flex-basis:100%}
#smr footer{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:center;gap:4px 22px;padding:10px 16px calc(env(safe-area-inset-bottom) + 10px);border-top:1px solid var(--l);background:var(--b);color:var(--m);font-size:15px} #smr footer b{margin-left:5px;color:var(--t);font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}
#smr h4{margin:20px 0 8px;font-size:17px;font-weight:600;color:var(--t)} #smr .ri{display:flex;gap:8px;align-items:center;padding:8px 10px;border-top:1px solid var(--l)} #smr .ri:first-child{border-top:0} #smr .ri input{flex:1;min-width:0;border-color:transparent;background:none} #smr .ri input:focus{border-color:var(--l);background:var(--f)} #smr .ri button{flex:none;min-height:44px;padding:0 10px;color:var(--ro);font-size:15px} #smr .ri.nu input{border-color:var(--l);background:var(--f)} #smr .ri.nu button{color:var(--a);font-weight:600}`;

  let S = store.get("ln_smr", null);          // { token, nome, ruolo, funzioni }
  let coda = store.get("ln_smr_coda", {});    // "giorno|cliente|voce" o "giorno|cliente|nota" → { x: valore, n: numero d'ordine, u: chi }
  let D = null, G = "", box = null, pag = "", cerca = "", nSeq = Date.now(), inviando = false, tInvia = 0, tGiro = 0, stato = "", rete = true, nCar = 0;

  const oggi = () => new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Rome" });
  const piu = (g, n) => { const d = new Date(g + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
  const dire = (g, corto) => { const k = g === oggi() ? "Oggi" : g === piu(oggi(), 1) ? "Domani" : g === piu(oggi(), -1) ? "Ieri" : ""; const d = new Date(g + "T12:00:00Z").toLocaleDateString("it-IT", { weekday: corto ? "short" : "long", day: "numeric", month: corto ? "short" : "long", timeZone: "UTC" }); return k && !corto ? k + ", " + d : d; };
  const num = n => Number(n).toLocaleString("it-IT", { maximumFractionDigits: 2 });
  const q$ = s => box && box.querySelector(s);
  const chiama = (fn, b) => api("rpc/" + fn, { method: "POST", ret: true, body: b });
  const mia = r => S && r.u === S.nome;
  const inCoda = () => Object.values(coda).filter(mia).length;
  const salvaCoda = () => store.set("ln_smr_coda", coda);

  function telaio(titolo, sotto, indietro){
    box.innerHTML = `<header>${indietro ? `<button id="smI" aria-label="Indietro">${ic(I.su)}</button>` : ""}<div style="${indietro ? "" : "padding-left:8px"}"><h2>${titolo}</h2>${sotto ? `<small>${sotto}</small>` : ""}</div><button id="smX" aria-label="Chiudi">${ic(I.x)}</button></header><main></main>`;
    q$("#smX").onclick = chiudi; if (indietro) q$("#smI").onclick = () => { haptic(); indietro(); };
    return q$("main");
  }
  function apri(){
    if (!document.getElementById("smrCss")){ const s = document.createElement("style"); s.id = "smrCss"; s.textContent = CSS; document.head.appendChild(s); }
    if (!box){ box = document.createElement("div"); box.id = "smr"; box.setAttribute("role", "dialog"); box.setAttribute("aria-label", "San Marco Ristorazione"); document.body.appendChild(box); }
    clearInterval(tGiro); tGiro = setInterval(giro, 20000);
    if (S) { home(); verifica(); } else login();
  }
  function chiudi(){ haptic(); invia(); clearInterval(tGiro); if (box) box.remove(); box = null; pag = ""; D = null; }
  function fuori(msg){ S = null; D = null; store.set("ln_smr", null); if (box) login(msg); }
  // il ruolo può essere cambiato o tolto: si ricontrolla a ogni apertura
  async function verifica(){ const t = S.token; try{ const j = await chiama("smr_io", { p_token: t }); if (!S || S.token !== t) return;
    if (!j || !j.ok) return fuori("Accesso scaduto o profilo tolto: entra di nuovo."); const cambia = JSON.stringify(j.funzioni) !== JSON.stringify(S.funzioni) || j.ruolo !== S.ruolo;
    S = { token: t, nome: j.nome, ruolo: j.ruolo, funzioni: j.funzioni }; store.set("ln_smr", S); if (cambia && pag === "home") home(); invia(); }catch(e){} }

  function login(msg){
    pag = "login"; const m = telaio("ClickBusiness", "", null), io = typeof PROFILE !== "undefined" && PROFILE && PROFILE.clickname || "";
    m.innerHTML = `<form class="log"><h3>San Marco Ristorazione</h3><p>Entra col tuo account clickVenice.</p>
      <label>Nome utente<input id="smU" autocomplete="username" autocapitalize="none" autocorrect="off" spellcheck="false" maxlength="20" value="${esc(io)}"></label>
      <label>PIN<input id="smP" type="password" inputmode="numeric" autocomplete="current-password" maxlength="72"></label>
      <div class="er" role="alert">${msg ? esc(msg) : ""}</div><button class="go">Entra</button></form>`;
    q$("form").onsubmit = async e => { e.preventDefault(); const u = q$("#smU").value.trim(), p = q$("#smP").value, er = q$(".er"), b = q$(".go");
      if (!u || !p){ er.textContent = "Scrivi nome utente e PIN."; return; }
      b.disabled = true; b.textContent = "Accesso…"; er.textContent = ""; let j = null, giu = false;
      try{ j = await chiama("smr_login", { p_clickname: u, p_password: p }); }catch(x){ giu = true; }
      if (!box || pag !== "login") return;
      if (!j || !j.ok){ b.disabled = false; b.textContent = "Entra"; er.textContent = giu ? "Non riesco a collegarmi: controlla la connessione." : ERR[j && j.errore] || "Qualcosa è andato storto, riprova."; q$("#smP").value = ""; return; }
      S = { token: j.token, nome: j.nome, ruolo: j.ruolo, funzioni: j.funzioni }; store.set("ln_smr", S); haptic(); home(); invia(); };
  }
  function home(){
    pag = "home"; D = null; const m = telaio("San Marco Ristorazione", `${esc(S.nome)} · ${RUOLI[S.ruolo] || esc(S.ruolo)}`, null), F = (S.funzioni || []).filter(f => FUNZ[f]);
    if (S.ruolo === "admin" && window.GIRO && !F.includes("giro")) F.unshift("giro");   // prova solo sul telefono dell'admin: quando passa al server va in smr_funzioni
    m.innerHTML = `<div style="padding-top:8px">${F.map(f => `<button class="fz" data-f="${f}">${ic(FUNZ[f][2])}<span><b>${FUNZ[f][0]}</b><small>${FUNZ[f][1]}</small></span></button>`).join("") || "<p>Per il tuo profilo non ci sono ancora funzioni.</p>"}
      <button class="go g" id="smE" style="margin-top:14px">Esci dall'account</button></div>`;
    m.querySelectorAll("[data-f]").forEach(b => b.onclick = () => { haptic(); FUNZ[b.dataset.f][3](); });
    q$("#smE").onclick = async () => { haptic(); await invia(); if (inCoda() && !confirm("Ci sono quantità non ancora inviate. Restano su questo dispositivo e partono quando rientri. Esci lo stesso?")) return; fuori(); };
  }

  /* ---------- quantità del giorno ---------- */
  const chiave = (c, v) => G + "|" + c + "|" + v;
  const attesa = k => coda[k] && mia(coda[k]) ? coda[k] : null;
  const val = (c, v) => { const k = attesa(chiave(c, v)); return k ? k.x : D.Q[c + "|" + v] == null ? null : D.Q[c + "|" + v]; };
  const nota = c => { const k = attesa(chiave(c, "nota")); return k ? k.x : D.N[c] || ""; };
  const fatto = c => D.voci.some(v => val(c.id, v.id) != null);
  function leggi(j){ const Q = {}, P = {}, N = {}; let ult = null; j.q.forEach(r => { Q[r.c + "|" + r.v] = r.q; if (!ult || r.at > ult.at) ult = r; }); j.pq.forEach(r => P[r.c + "|" + r.v] = r.q); j.note.forEach(r => N[r.c] = r.t); return { voci: j.voci, clienti: j.clienti, prec: j.prec, Q, P, N, ult }; }
  async function apriGiorno(g, zitto){
    const n = ++nCar; if (!zitto){ invia(); G = g; D = null; pag = "giorno"; cerca = ""; disegna(); }
    let j = null; try{ j = await chiama("smr_giorno", { p_token: S.token, p_giorno: g }); rete = true; }catch(e){ rete = false; }
    if (n !== nCar || !box || pag !== "giorno" || G !== g) return;
    if (j && j.errore === "non_autorizzato") return fuori("Accesso scaduto o profilo tolto: entra di nuovo.");
    if (!j || !j.ok){ if (!zitto){ q$("#smC").innerHTML = `<p>Non riesco a leggere le quantità: controlla la connessione.</p><button class="go">Riprova</button>`; q$("#smC .go").onclick = () => apriGiorno(g); } else riga(); return; }
    // mentre si scrive non si ridisegna: il campo perderebbe il cursore
    const f = document.activeElement; if (zitto && box.contains(f) && /INPUT/.test(f.tagName)) return;
    const y = q$("main").scrollTop; D = leggi(j); elenco(); if (zitto) q$("main").scrollTop = y;
  }
  function disegna(){
    const m = telaio("Quantità clienti", "", home);
    m.innerHTML = `<div class="gg"><button id="smA" aria-label="Giorno prima">${ic(I.su)}</button><label><span>${dire(G)}</span><input type="date" id="smD" value="${G}" aria-label="Scegli il giorno"></label><button id="smB" aria-label="Giorno dopo">${ic(I.giu)}</button></div><div id="smC"><p>Leggo le quantità…</p></div>`;
    q$("#smA").onclick = () => { haptic(); apriGiorno(piu(G, -1)); }; q$("#smB").onclick = () => { haptic(); apriGiorno(piu(G, 1)); };
    q$("#smD").onclick = e => { try{ e.target.showPicker(); }catch(x){} }; q$("#smD").onchange = e => { if (e.target.value) apriGiorno(e.target.value); };
  }
  function elenco(){
    const C = D.clienti, V = D.voci, el = (S.funzioni || []).includes("elenchi"), piuv = V.length > 1;
    const vuoti = D.prec ? C.filter(c => c.on && !fatto(c) && V.some(v => v.on && D.P[c.id + "|" + v.id] != null)).length : 0;
    const f0 = q$("footer"); if (f0) f0.remove();
    if (!C.length){ q$("#smC").innerHTML = `<p>Non c'è ancora nessun cliente. Aggiungili una volta sola: li ritrovi ogni giorno, con la quantità da scrivere.</p>${el ? `<button class="go">Aggiungi i clienti</button>` : ""}`; if (el) q$("#smC .go").onclick = () => { haptic(); elenchi(); }; return; }
    q$("#smC").innerHTML = `<div class="st" aria-live="polite"></div>
      <div class="az">${vuoti ? `<button id="smCp">Copia i vuoti da ${dire(D.prec, 1)}</button>` : ""}${el ? `<button id="smEl">Clienti e voci</button>` : ""}</div>
      ${C.length > 8 ? `<label style="margin-bottom:10px"><input id="smS" type="search" placeholder="Cerca un cliente" aria-label="Cerca un cliente" value="${esc(cerca)}" style="margin:0"></label>` : ""}
      <div class="li">${C.map(c => { const t = nota(c.id); return `<div class="cl" data-c="${c.id}"><div class="nm"><b>${esc(c.n)}</b><button class="${t ? "on" : ""}" data-n>${t ? esc(t) : "Aggiungi nota"}</button></div>
        <div class="qs">${V.map(v => { const x = val(c.id, v.id), p = D.P[c.id + "|" + v.id]; return `<label>${piuv ? esc(v.n) : ""}<input data-v="${v.id}" inputmode="decimal" autocomplete="off" maxlength="10" enterkeyhint="next" aria-label="${esc(v.n)}, ${esc(c.n)}" class="${x != null ? "ok" : ""}" value="${x != null ? num(x).replace(/\./g, "") : ""}" placeholder="${p != null ? num(p) : "–"}"></label>`; }).join("")}</div></div>`; }).join("")}</div>
      ${D.prec ? `<p style="margin-top:12px;font-size:14.5px">I numeri in grigio sono quelli di ${dire(D.prec)}: solo un promemoria, non contano finché non li scrivi o li copi.</p>` : ""}`;
    const f = document.createElement("footer"); box.appendChild(f); riga(); filtra();
    if (vuoti) q$("#smCp").onclick = copia; if (el) q$("#smEl").onclick = () => { haptic(); elenchi(); };
    if (q$("#smS")) q$("#smS").oninput = e => { cerca = e.target.value; filtra(); };
    const li = q$(".li");
    li.oninput = e => { const i = e.target; if (!i.dataset.v) return; const s = i.value.trim().replace(",", "."), ok = s === "" || /^\d{1,6}(\.\d{0,2})?$/.test(s); i.classList.toggle("bad", !ok); if (!ok) return;
      const x = s === "" ? null : Number(s); i.classList.toggle("ok", x != null); metti(i.closest(".cl").dataset.c, i.dataset.v, x); };
    li.addEventListener("focusin", e => { if (e.target.dataset.v) e.target.select(); });
    li.onkeydown = e => { if (e.key !== "Enter") return; if (e.target.dataset.v){ e.preventDefault(); const L = [...li.querySelectorAll(".cl:not(.hid) [data-v]")], k = L[L.indexOf(e.target) + 1]; if (k) k.focus(); else e.target.blur(); } };
    li.addEventListener("focusout", e => { if (e.target.classList.contains("bad")){ const i = e.target, x = val(i.closest(".cl").dataset.c, i.dataset.v); i.value = x == null ? "" : num(x).replace(/\./g, ""); i.classList.remove("bad"); i.classList.toggle("ok", x != null); toast("Scrivi solo un numero, per esempio 25"); } });
    li.onclick = e => { const b = e.target.closest("[data-n]"); if (b) scriviNota(b); };
  }
  function filtra(){ const k = cerca.trim().toLowerCase(); D.clienti.forEach(c => { const r = q$(`.cl[data-c="${c.id}"]`); if (r) r.classList.toggle("hid", !!k && !c.n.toLowerCase().includes(k)); }); }
  function scriviNota(b){ const r = b.closest(".cl"), c = r.dataset.c; if (r.querySelector(".nt")) return; const i = document.createElement("input"); i.className = "nt"; i.maxLength = 300; i.value = nota(c); i.placeholder = "Nota per questo giorno"; i.setAttribute("aria-label", "Nota"); r.appendChild(i); i.focus();
    i.oninput = () => metti(c, "nota", i.value); i.onkeydown = e => { if (e.key === "Enter") i.blur(); };
    i.onblur = () => { const t = i.value.trim(); b.textContent = t || "Aggiungi nota"; b.className = t ? "on" : ""; i.remove(); }; }
  function copia(){ haptic(); let n = 0; D.clienti.filter(c => c.on && !fatto(c)).forEach(c => { let s = 0; D.voci.filter(v => v.on).forEach(v => { const p = D.P[c.id + "|" + v.id]; if (p != null){ metti(c.id, v.id, p); s = 1; } }); n += s; }); elenco(); toast(n === 1 ? "Copiato 1 cliente: controlla la quantità" : `Copiati ${n} clienti: controlla le quantità`); }
  // riga di stato e totali
  function riga(){
    if (!D || pag !== "giorno") return; const s = q$(".st"), f = q$("footer"); if (!s || !f) return; const n = D.clienti.filter(fatto).length, a = inCoda();
    s.innerHTML = `<span><b>${n} di ${D.clienti.length}</b> clienti scritti</span>` + (a ? (rete ? "<span>Salvo…</span>" : `<span class="ko">Senza rete: ${a} da inviare</span>`) : stato ? `<span>${stato}</span>` : D.ult ? `<span>Ultima modifica ${new Date(D.ult.at).toLocaleString("it-IT", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "Europe/Rome" })} · ${esc(D.ult.da)}</span>` : "");
    f.innerHTML = D.voci.map(v => `<span>${D.voci.length > 1 ? esc(v.n) : "Totale " + esc(v.n)}<b>${num(D.clienti.reduce((t, c) => t + Number(val(c.id, v.id) || 0), 0))}</b></span>`).join("");
  }

  /* ---------- coda verso il server ---------- */
  function metti(c, v, x){ coda[chiave(c, v)] = { x, n: ++nSeq, u: S.nome }; salvaCoda(); riga(); clearTimeout(tInvia); tInvia = setTimeout(invia, 700); }
  async function invia(){
    clearTimeout(tInvia); if (inviando || !S) return; const L = Object.entries(coda).filter(([, r]) => mia(r)).slice(0, 500); if (!L.length) return;
    inviando = true; let j = null; const tok = S.token;
    try{ j = await chiama("smr_salva", { p_token: tok, p_righe: L.map(([k, r]) => { const [g, c, v] = k.split("|"); return v === "nota" ? { g, c, nota: r.x } : { g, c, v, q: r.x }; }) }); rete = true; }catch(e){ rete = false; }
    inviando = false;
    if (j && j.ok){
      L.forEach(([k, r]) => { const [g, c, v] = k.split("|"); if (D && g === G){ if (v === "nota") D.N[c] = r.x; else D.Q[c + "|" + v] = r.x; } if (coda[k] && coda[k].n === r.n) delete coda[k]; });   // cambiato nel frattempo = resta in coda
      salvaCoda(); stato = "Salvato alle " + new Date().toLocaleTimeString("it-IT", { hour: "2-digit", minute: "2-digit" }); riga(); if (inCoda()) invia(); }
    else { riga(); if (j && j.errore === "non_autorizzato") fuori("Accesso scaduto o profilo tolto: entra di nuovo."); else if (j) toast("Non salvato: " + (ERR[j.errore] || "riprova")); }
  }
  // ogni 20 s: rimanda quello che manca e legge le modifiche degli altri
  function giro(){ if (!box || document.hidden || !S) return; if (inCoda()) invia(); else if (pag === "giorno" && D) apriGiorno(G, true); }
  addEventListener("online", () => invia());
  document.addEventListener("visibilitychange", () => { if (document.hidden) invia(); else giro(); });

  /* ---------- clienti e voci ---------- */
  async function elenchi(){
    invia(); pag = "elenchi"; const f = q$("footer"); if (f) f.remove(); const m = telaio("Clienti e voci", "", () => apriGiorno(G));
    const blocco = (tipo, tit, L, ph) => `<h4>${tit}</h4><div class="li" data-t="${tipo}">${L.map(x => `<div class="ri" data-id="${x.id}"><input value="${esc(x.n)}" maxlength="${tipo === "voce" ? 40 : 80}" aria-label="Nome"><button>Togli</button></div>`).join("")}<form class="ri nu"><input maxlength="${tipo === "voce" ? 40 : 80}" placeholder="${ph}" aria-label="${ph}"><button>Aggiungi</button></form></div>`;
    const pinta = () => { m.innerHTML = `<div>${blocco("cliente", "Clienti", D.clienti.filter(c => c.on), "Nuovo cliente")}${blocco("voce", "Voci da contare", D.voci.filter(v => v.on), "Nuova voce, per esempio Colazioni")}
        <p style="margin-top:14px;font-size:14.5px">Per cambiare un nome toccalo e riscrivilo. Togliendo un cliente o una voce, i giorni già scritti restano.</p></div>`;
      m.querySelectorAll(".li").forEach(li => { const tipo = li.dataset.t, L = tipo === "cliente" ? D.clienti : D.voci;
        li.querySelector("form").onsubmit = async e => { e.preventDefault(); const i = e.target.querySelector("input"), n = i.value.trim(); if (!n) return i.focus(); if (await manda(tipo, null, n, true)){ const k = m.querySelector(`[data-t="${tipo}"] form input`); if (k) k.focus(); } };
        li.querySelectorAll("[data-id]").forEach(r => { const x = L.find(o => o.id === Number(r.dataset.id)), i = r.querySelector("input");
          i.onkeydown = e => { if (e.key === "Enter") i.blur(); };
          i.onchange = async () => { const n = i.value.trim(); if (!n || !(await manda(tipo, x.id, n, true, true))) i.value = x.n; else x.n = n; };
          r.querySelector("button").onclick = () => { if (confirm(`Togliere «${x.n}» dall'elenco? I giorni già scritti restano.`)) manda(tipo, x.id, x.n, false); }; }); }); };
    const manda = async (tipo, id, n, on, fermo) => { let j = null; try{ j = await chiama("smr_elenco_set", { p_token: S.token, p_tipo: tipo, p_id: id, p_nome: n, p_attivo: on }); }catch(e){}
      if (!j || !j.ok){ if (j && j.errore === "non_autorizzato") fuori("Accesso scaduto o profilo tolto: entra di nuovo."); else toast(j ? ERR[j.errore] || "Non salvato, riprova." : "Non salvato: controlla la connessione."); return false; }
      haptic(); if (!fermo) await rileggi(); return true; };
    const rileggi = async () => { try{ const j = await chiama("smr_giorno", { p_token: S.token, p_giorno: G }); if (pag !== "elenchi" || !box || !j.ok) return; const y = m.scrollTop; D = leggi(j); pinta(); m.scrollTop = y; }catch(e){ toast("Salvato, ma non riesco a rileggere l'elenco."); } };
    pinta();
  }
  window.SMR = { apri };
})();
