/* Contatore della memoria grafica (richiesta di Pietro), solo dentro GTVenice: conta i byte che mappa e gioco mettono sulla scheda grafica (geometrie, immagini, tele
   d'appoggio) avvolgendo le funzioni WebGL che riservano e liberano memoria. Il browser non dà nessun numero vero (Safari men che meno): quello della RAM totale
   (`memStima` in gtvenice.js: qui dentro + copie tenute dal processore) è quindi una stima. Va caricato prima che nasca la mappa. */
(function(){
  if (window.GMEM || !/[?&]modo=gtv/.test(location.search)) return;
  var M = window.GMEM = { b: 0, t: 0, r: 0, mb: function(){ return (M.b + M.t + M.r) / 1e6; } };
  function peso(f, t){ var c = f === 6403 || f === 6406 || f === 6409 || f === 36244 || f === 33321 ? 1 : f === 6410 || f === 33319 || f === 33323 ? 2 : 4; return t === 5126 ? c * 4 : t === 36193 || t === 5131 ? c * 2 : t === 33635 || t === 32819 || t === 32820 ? 2 : c; }
  function avvolgi(P){ if (!P || P.gmem) return; P.gmem = 1;
    function su(n, f){ var o = P[n]; if (!o) return; P[n] = function(){ var r = o.apply(this, arguments); try{ f.call(this, arguments); }catch(e){} return r; }; }
    function giu(n, k){ var o = P[n]; if (!o) return; P[n] = function(x){ if (x && x.gmb){ M[k] -= x.gmb; x.gmb = 0; x.gmm = 0; } return o.call(this, x); }; }
    var TX = function(gl, t){ return gl.getParameter(t === 3553 ? 32873 : t === 35866 ? 35869 : t === 32879 ? 32874 : 34068); };
    su("bufferData", function(a){ var x = this.getParameter(a[0] === 34962 ? 34964 : a[0] === 34963 ? 34965 : a[0] === 35345 ? 35368 : a[0] === 35051 ? 35053 : a[0] === 35052 ? 35055 : 34964); if (!x) return;
      var n = typeof a[1] === "number" ? a[1] : a[1] ? (a[4] ? a[4] * (a[1].BYTES_PER_ELEMENT || 1) : a[1].byteLength || 0) : 0; M.b += n - (x.gmb || 0); x.gmb = n; });
    giu("deleteBuffer", "b");
    // livello 0 = immagine intera (chi la rimette cancella il conto di prima); i ritagli mip si aggiungono in blocco con generateMipmap (un terzo in più)
    function tex(gl, a, w, h, d, f, ty){ var x = TX(gl, a[0] >= 34069 && a[0] <= 34074 ? 34067 : a[0]); if (!x) return; var n = w * h * (d || 1) * peso(f, ty);
      if (a[0] >= 34069 && a[0] <= 34074){ if (a[1]) return; x.gmf = x.gmf || {}; n = n - (x.gmf[a[0]] || 0); x.gmf[a[0]] = w * h * peso(f, ty); M.t += n; x.gmb = (x.gmb || 0) + n; return; }
      if (a[1]){ if (!x.gmm){ M.t += n; x.gmb = (x.gmb || 0) + n; } return; } M.t += n - (x.gmb || 0); x.gmb = n; x.gmm = 0; }
    su("texImage2D", function(a){ if (a.length < 9){ var s = a[5] || {}; tex(this, a, s.videoWidth || s.naturalWidth || s.width || 0, s.videoHeight || s.naturalHeight || s.height || 0, 1, a[3], a[4]); } else tex(this, a, a[3], a[4], 1, a[6], a[7]); });
    su("texImage3D", function(a){ tex(this, a, a[3], a[4], a[5], a[7], a[8]); });
    su("texStorage2D", function(a){ var t = TX(this, a[0]); if (!t) return; var n = a[3] * a[4] * (a[2] === 34842 ? 8 : a[2] === 34836 ? 16 : a[2] === 33321 ? 1 : a[2] === 33323 ? 2 : 4) * (a[1] > 1 ? 4 / 3 : 1) * (a[0] === 34067 ? 6 : 1); M.t += n - (t.gmb || 0); t.gmb = n; t.gmm = 1; });
    su("generateMipmap", function(a){ var t = TX(this, a[0]); if (!t || t.gmm || !t.gmb) return; var n = t.gmb / 3; M.t += n; t.gmb += n; t.gmm = 1; });
    giu("deleteTexture", "t");
    su("renderbufferStorage", function(a){ var x = this.getParameter(36007); if (!x) return; var n = a[2] * a[3] * 4; M.r += n - (x.gmb || 0); x.gmb = n; });
    su("renderbufferStorageMultisample", function(a){ var x = this.getParameter(36007); if (!x) return; var n = a[3] * a[4] * 4 * Math.max(1, a[1]); M.r += n - (x.gmb || 0); x.gmb = n; });
    giu("deleteRenderbuffer", "r"); }
  avvolgi(window.WebGLRenderingContext && WebGLRenderingContext.prototype); avvolgi(window.WebGL2RenderingContext && WebGL2RenderingContext.prototype);
})();
