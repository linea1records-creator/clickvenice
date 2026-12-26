/* Scatola nera (richiesta di Pietro): dice perché la pagina si è chiusa da sola.
   Ogni 3 s scrive sul telefono (`ln_scatola`) com'era la situazione; se la pagina si chiude normalmente segna `fine`. Alla riapertura, se `fine` manca,
   manda al registro (`gtv_log`) una riga «chiusura improvvisa» con l'ultima situazione. Manda subito anche gli errori del codice e la scheda grafica persa.
   Il gioco aggiunge i suoi dati con `SCAT.gioco` (posizione del personaggio, mai quella vera della persona) e i passi con `SCAT.passo`. */
/* Server: la beta (github.io) ha un Supabase suo, «Venice Game beta»; clickvenice.com resta su «LAGUNA NAV». Dipende dall'indirizzo, quindi i file si copiano così come sono.
   La prima volta sul server nuovo si esce dall'account (lì gli account partono vuoti): barche, soldi e impostazioni restano sul telefono e risalgono da soli registrandosi. */
window.CV_SB = location.hostname === "avicollipietro-coder.github.io"
  ? { u: "https://ngeylkeyjaeykwgcfiog.supabase.co", k: "sb_publishable_3uy-rL-wtop_6pyQiWEmcA_yfM-IuQx", beta: 1 }
  : { u: "https://lzqedhmiwywrgeypivbt.supabase.co", k: "sb_publishable_7Uw0Kr2j-eutseOfbuIjCw_fUdPwzwv" };
if (window.CV_SB.beta) try{ if (localStorage.getItem("ln_server") !== "beta1"){ var p0 = localStorage.getItem("ln_profile"); if (p0) localStorage.setItem("ln_profile_vecchio", p0); ["ln_profile", "ln_sync_at", "ln_sync_who"].forEach(function(k){ localStorage.removeItem(k); }); localStorage.setItem("ln_server", "beta1"); } }catch(e){}
(function(){
  if (window.SCAT) return;
  var K = "ln_scatola", U = window.CV_SB.u + "/rest/v1/rpc/gtv_log_add", A = window.CV_SB.k;
  var t0 = Date.now(), ua = navigator.userAgent, q = location.search, mod = /[?&]modo=gtv/.test(q) ? (/[?&]br=1/.test(q) ? "battle" : /[?&]duello=/.test(q) ? "duello" : "gioco") : "naviga";
  var tel = /iPad/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? "iPad" : /iPhone/.test(ua) ? "iPhone" : /Android/.test(ua) ? "Android" : "computer";
  var os = (/(?:iPhone OS|CPU OS) (\d+[_.\d]*)/.exec(ua) || /Version\/(\d+[.\d]*)/.exec(ua) || /Android (\d+)/.exec(ua) || [])[1] || "";
  var ist = false; try{ ist = navigator.standalone === true || matchMedia("(display-mode: standalone),(display-mode: fullscreen)").matches; }catch(e){}
  var D = { s: t0.toString(36) + "-" + Math.random().toString(36).slice(2, 6), mod: mod, tel: tel, os: os.replace(/_/g, "."), app: ist ? 1 : 0, schermo: innerWidth + "x" + innerHeight + "@" + (devicePixelRatio || 1), ver: "", dal: t0, passi: [], err: [], fase: "apertura" };
  var prima = null; try{ prima = JSON.parse(localStorage.getItem(K) || "null"); }catch(e){}
  function manda(rows, keep){ try{ return fetch(U, { method: "POST", keepalive: !!keep, headers: { apikey: A, Authorization: "Bearer " + A, "Content-Type": "application/json" }, body: JSON.stringify({ p_sess: D.s, p_rows: rows }) }).catch(function(){}); }catch(e){} }
  function base(){ return { mod: D.mod, tel: D.tel, os: D.os, app: D.app, ver: D.ver, t: Math.round((Date.now() - D.dal) / 1000), fase: D.fase }; }
  function scrivi(){ D.ora = Date.now(); D.nas = document.hidden ? 1 : 0; if (S.gioco) try{ var g = S.gioco(); if (g){ D.g = g; D.fase = g.fase || D.fase; } }catch(e){ D.g = null; } try{ localStorage.setItem(K, JSON.stringify(D)); }catch(e){} }
  var visti = {}, n = 0;
  function errore(fn, msg, dove){ msg = String(msg || "?").slice(0, 300); dove = String(dove || "").replace(/https?:\/\/[^/]+/g, "").slice(0, 500); var k = fn + msg; if (visti[k] || n >= 25) return; visti[k] = 1; n++;
    D.err.push(D.passo_t() + "s " + msg.slice(0, 120)); if (D.err.length > 5) D.err.shift(); var i = base(); i.msg = msg; i.dove = dove; manda([{ fn: fn, ms: 0, info: i }], true); scrivi(); }
  D.passo_t = function(){ return Math.round((Date.now() - t0) / 1000); };
  var S = window.SCAT = { sess: D.s, gioco: null, D: D, errore: errore, scrivi: scrivi,
    passo: function(x){ x = String(x).slice(0, 60); var l = D.passi[D.passi.length - 1]; if (l && l.slice(l.indexOf(" ") + 1) === x) return; D.passi.push(D.passo_t() + "s " + x); if (D.passi.length > 14) D.passi.shift(); },
    classe: function(p){ if (p.nas) return "in sottofondo"; if (p.gl) return "scheda grafica persa"; if (p.fase !== "in gioco" && p.mod !== "naviga") return "durante il caricamento"; return "all'improvviso"; } };
  addEventListener("error", function(e){ if (!e.message && !e.error) return; if (/^Script error/.test(e.message || "")) return; errore("errore", e.message || e.error, (e.filename || "") + ":" + (e.lineno || 0) + " " + ((e.error && e.error.stack) || "")); });
  addEventListener("unhandledrejection", function(e){ var r = e.reason; if (r && (r.name === "AbortError" || /Failed to fetch|Load failed|NetworkError|play\(\)|not allowed by the user agent/i.test(r.message || r))) return; errore("errore", (r && r.message) || r, r && r.stack); });
  // l'evento non risale: si ascolta in cattura
  document.addEventListener("webglcontextlost", function(){ D.gl = 1; errore("scheda grafica persa", "il telefono ha tolto la scheda grafica alla pagina", JSON.stringify(D.g || {})); }, true);
  document.addEventListener("webglcontextrestored", function(){ D.gl = 0; scrivi(); }, true);
  addEventListener("pagehide", function(){ D.fine = 1; scrivi(); });
  addEventListener("pageshow", function(){ if (D.fine){ D.fine = 0; scrivi(); } });
  document.addEventListener("visibilitychange", scrivi);
  if (prima && !prima.fine && prima.ora && Date.now() - prima.ora < 3 * 864e5 && !(prima.nas && prima.mod === "naviga")){   // chiusa senza salutare
    var g = prima.g || {}, i = { tipo: S.classe(prima), mod: prima.mod, tel: prima.tel, os: prima.os, app: prima.app, ver: prima.ver, schermo: prima.schermo, t: Math.round((prima.ora - prima.dal) / 1000), riapre: Math.round((Date.now() - prima.ora) / 1000), fase: prima.fase, passi: prima.passi, err: prima.err, sess: prima.s, g: g };
    if (g.lat){ i.lat = g.lat; i.lng = g.lng; }
    manda([{ fn: "chiusura improvvisa", ms: Math.max(0, prima.ora - prima.dal), fps: g.fps == null ? null : g.fps, info: i }]); S.prima = i; }
  scrivi(); setInterval(scrivi, 3000);
  addEventListener("DOMContentLoaded", function(){ var s = document.querySelector('script[src*="app.js?v="]'); D.ver = s ? s.src.split("v=")[1] : ""; if (mod === "naviga") D.fase = "in uso"; scrivi(); });
})();
