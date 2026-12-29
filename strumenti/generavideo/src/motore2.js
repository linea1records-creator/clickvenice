/* ---------- filmati e foto dell'utente ---------- */

function caricaMedia(blob, nome){ return new Promise((ok, no) => { const url = URL.createObjectURL(blob), v = /^video\//.test(blob.type) || /\.(mp4|mov|webm|m4v)$/i.test(nome || ""); if (!v){ const i = new Image(); i.onload = () => ok({ nome, blob, video: false, el: i, w: i.naturalWidth, h: i.naturalHeight, url }); i.onerror = no; i.src = url; return; }
  const e = document.createElement("video"); e.muted = true; e.playsInline = true; e.setAttribute("playsinline", ""); e.preload = "auto"; e.loop = true; e.onloadeddata = () => ok({ nome, blob, video: true, el: e, w: e.videoWidth, h: e.videoHeight, dur: e.duration, url }); e.onerror = no; e.src = url; e.load(); }); }
function vaiA(e, t){ return new Promise(ok => { if (Math.abs(e.currentTime - t) < .004) return ok(); let fatto = false; const f = () => { if (!fatto){ fatto = true; e.removeEventListener("seeked", f); ok(); } }; e.addEventListener("seeked", f); setTimeout(f, 700); e.currentTime = t; }); }
function inqAl(V, t){ let i = 0; while (i < V.shots.length - 1 && t >= V.shots[i + 1].t0) i++; return V.shots[i]; }
function filmatiDi(V){ return V.shots.map(s => s.media).filter(x => x && x.video && x.el); }

/* ---------- esportazione ---------- */
const dorme = ms => new Promise(r => setTimeout(r, ms));
async function primoCodec(w, h, fps, br){ if (!window.VideoEncoder || !window.VideoFrame) return null; const T = [["avc1.640028", "avc"], ["avc1.4d0028", "avc"], ["avc1.420028", "avc"], ["avc1.42e02a", "avc"], ["vp09.00.40.08", "vp9"]];
  for (const [codec, k] of T){ const c = { codec, width: w, height: h, framerate: fps, bitrate: br }; if (k === "avc") c.avc = { format: "avc" }; try{ const r = await VideoEncoder.isConfigSupported(c); if (r && r.supported) return { c, k }; }catch(e){} } return null; }
async function audioCodec(){ if (!window.AudioEncoder || !window.AudioData) return null; for (const [codec, k] of [["mp4a.40.2", "aac"], ["opus", "opus"]]){ const c = { codec, sampleRate: k === "opus" ? 48000 : SR, numberOfChannels: 2, bitrate: 160000 }; try{ const r = await AudioEncoder.isConfigSupported(c); if (r && r.supported) return { c, k }; }catch(e){} } return null; }
async function a48(buf){ const o = new OAC(2, Math.ceil(buf.duration * 48000), 48000), s = o.createBufferSource(); s.buffer = buf; s.connect(o.destination); s.start(); return rendi(o); }
const STOP = { si: false };
async function esporta(V, opz, avanza){
  STOP.si = false; await schermiDi(V); const F = FORMATI[V.formato], k = opz.qualita === "720" ? 2 / 3 : 1, w = Math.round(F.w * k / 2) * 2, h = Math.round(F.h * k / 2) * 2, fps = 30, N = Math.round(V.dur * fps), br = k === 1 ? 9e6 : 5e6;
  const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d", { alpha: false }), X = {}, FIL = filmatiDi(V); let buf = await suoniDi(V, opz.file); let blocco = null; try{ blocco = await navigator.wakeLock.request("screen"); }catch(e){}
  try{
    const vc = opz.forza === "diretta" ? null : await primoCodec(w, h, fps, br), au = buf && vc ? await audioCodec() : null;
    // AAC mancante ma H.264 presente (iPhone con iOS 16-18): meglio la registrazione dal vivo, che dà un MP4 completo di musica
    const veloce = vc && (!buf || (au && (au.k === "aac" || vc.k !== "avc")) || !window.MediaRecorder);
    if (veloce) return { blob: await conWebCodecs(), w, h, modo: "veloce" };
    return { blob: await dalVivo(), w, h, modo: "dal vivo" };
    async function conWebCodecs(){
      const suona = buf && au; if (suona && au.k === "opus") buf = await a48(buf); let err = null; const M = new Mp4Muxer.Muxer({ target: new Mp4Muxer.ArrayBufferTarget(), fastStart: "in-memory", video: { codec: vc.k, width: w, height: h, frameRate: fps }, audio: suona ? { codec: au.k, numberOfChannels: 2, sampleRate: au.c.sampleRate } : undefined });
      const E = new VideoEncoder({ output: (x, m) => M.addVideoChunk(x, m), error: e => err = e }); E.configure(vc.c);
      if (suona){ const A = new AudioEncoder({ output: (x, m) => M.addAudioChunk(x, m), error: e => err = e }); A.configure(au.c); const L = buf.getChannelData(0), R = buf.numberOfChannels > 1 ? buf.getChannelData(1) : L, sr = au.c.sampleRate, B = sr; for (let i = 0; i < L.length; i += B){ const n = Math.min(B, L.length - i), d = new Float32Array(n * 2); d.set(L.subarray(i, i + n), 0); d.set(R.subarray(i, i + n), n); const a = new AudioData({ format: "f32-planar", sampleRate: sr, numberOfFrames: n, numberOfChannels: 2, timestamp: Math.round(i / sr * 1e6), data: d }); A.encode(a); a.close(); } await A.flush(); A.close(); }
      let ult = performance.now(); FIL.forEach(m => m.el.pause());
      for (let i = 0; i < N; i++){ if (STOP.si){ E.close(); throw new Error("fermato"); } if (err) throw err; const t = i / fps, S = inqAl(V, t), m = S.media; if (m && m.video && t < V.fine + .6) await vaiA(m.el, m.dur ? (t - S.t0) % Math.max(.1, m.dur - .05) : 0);
        fotogramma(g, w, h, t, V, X); const f = new VideoFrame(c, { timestamp: Math.round(i * 1e6 / fps), duration: Math.round(1e6 / fps) }); E.encode(f, { keyFrame: i % 60 === 0 }); f.close(); let giri = 0; while (E.encodeQueueSize > 5 && !err && giri++ < 4000) await dorme(3); if (performance.now() - ult > 60){ ult = performance.now(); avanza((i + 1) / N); await dorme(0); } }
      await E.flush(); E.close(); if (err) throw err; M.finalize(); return new Blob([M.target.buffer], { type: "video/mp4" }); }
    async function dalVivo(){
      if (!window.MediaRecorder || !c.captureStream) throw new Error("Questo browser non crea video: aggiorna il telefono oppure usa Chrome o Safari recente"); const mt = ["video/mp4;codecs=avc1.42E01F,mp4a.40.2", "video/mp4", "video/webm;codecs=vp9,opus", "video/webm"].find(x => { try{ return MediaRecorder.isTypeSupported(x); }catch(e){ return false; } });
      fotogramma(g, w, h, 0, V, X); const st = c.captureStream(fps), ac = audioVivo(); let src = null; if (buf){ const d = ac.createMediaStreamDestination(); src = ac.createBufferSource(); src.buffer = buf; src.connect(d); d.stream.getAudioTracks().forEach(x => st.addTrack(x)); if (ac.state !== "running") await ac.resume().catch(() => {}); }
      const R = new MediaRecorder(st, Object.assign({ videoBitsPerSecond: br }, mt ? { mimeType: mt } : {})), pz = []; R.ondataavailable = e => { if (e.data && e.data.size) pz.push(e.data); }; const chiuso = new Promise((ok, no) => { R.onstop = ok; R.onerror = e => no(e.error || new Error("registrazione interrotta")); });
      FIL.forEach(m => { m.el.currentTime = 0; m.el.pause(); }); let cur = null; R.start(500); if (src) src.start(); const t0 = performance.now();
      await new Promise((ok, no) => { let nas = false; const giro = () => { if (STOP.si) return no(new Error("fermato")); if (document.hidden) nas = true; const t = (performance.now() - t0) / 1000; if (nas) return no(new Error("Lo schermo si è spento o hai cambiato app: rifallo tenendo aperta questa schermata")); if (t >= V.dur) return ok(); const S = inqAl(V, t); if (S !== cur){ cur = S; FIL.forEach(m => m !== S.media && m.el.pause()); if (S.media && S.media.video){ S.media.el.currentTime = 0; S.media.el.play().catch(() => {}); } } fotogramma(g, w, h, t, V, X); avanza(t / V.dur); requestAnimationFrame(giro); }; giro(); }).finally(() => { try{ if (src) src.stop(); }catch(e){} FIL.forEach(m => m.el.pause()); if (R.state !== "inactive") R.stop(); });
      await chiuso; st.getTracks().forEach(x => x.stop()); return new Blob(pz, { type: (R.mimeType || mt || "video/mp4").split(";")[0] }); }
  } finally { try{ blocco && blocco.release(); }catch(e){} } }

/* ---------- archivio sul telefono ---------- */
let DB = null; function db(){ return DB || (DB = new Promise((ok, no) => { const r = indexedDB.open("generavideo", 1); r.onupgradeneeded = () => { r.result.createObjectStore("video", { keyPath: "id" }); r.result.createObjectStore("cose"); }; r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); })); }
async function dbFa(st, modo, f){ const d = await db(); return new Promise((ok, no) => { const t = d.transaction(st, modo), q = f(t.objectStore(st)); t.oncomplete = () => ok(q && q.result); t.onerror = t.onabort = () => no(t.error || new Error("memoria piena")); }); }

/* ---------- regia: dal testo al video ---------- */
// prog: { fun: [n...], insieme, completo, tema, formato, musica, voce, sottotitoli, invito, link, seme }
const TESTI = {}, IMMAGINI = {}, MIE = [];   // testi e immagini cambiati dall'utente, funzioni scritte da lui
const TUTTE = () => TEMIV.concat(FUNZ, MIE), FX = n => TUTTE().find(f => f.n === n);
const testo = (k, base) => TESTI[k] != null && TESTI[k].trim() ? TESTI[k] : base;
const stima = s => Math.max(2.1, s.length / 14.2 + .35);
function battute(P){ CUR = P.comb || {}; const F = P.fun.map(FX).filter(Boolean), o = []; if (!F.length) return o; const m = F[0].m, mar = m === "g" ? "gioco" : "clickvenice"; if (F.length > 1){ o.push({ k: "intro" + m + F.length, txt: testo("intro" + m + F.length, introTxt(m, F.length)), f: null, tipo: "Inizio" }); }
  F.forEach((f, i) => { if (F.length === 1 || P.completo) o.push({ k: kH(f), txt: testo(kH(f), f.h), f, i, s: [f.s1], tipo: "Apertura" }); o.push({ k: kD(f), txt: testo(kD(f), f.d), f, i, s: F.length === 1 || P.completo || f.tema ? [f.s2] : [f.s1, f.s2], tipo: "Spiegazione" }); }); const kf = m === "g" ? "finegioco" : kF(P); o.push({ k: kf, txt: testo(kf, m === "g" ? FINE.gioco : FINI[P.fin || 0]), f: null, fin: 1, tipo: "Finale" }); return o; }
const stessa = (a, b) => a.sc === b.sc && JSON.stringify(a.a) === JSON.stringify(b.a);
function monta(P){ const L = battute(P), F = P.fun.map(FX).filter(Boolean), N = F.length, V = { marchio: F.length && F[0].m === "g" ? "gioco" : "clickvenice", tema: P.tema, formato: P.formato, beats: [], shots: [], voci: [], invito: P.invito, link: P.link, sottotitoli: P.sottotitoli, effetti: P.musica !== "no", seme: (P.seme || 0) * 31 + P.fun.reduce((a, n) => a * 7 + n, 3) % 9973, volMusica: P.volMusica }; let t = .3, tt0 = 0, pt = "";
  V.musica = P.musica === "auto" ? { b: ["laguna", "notte", "leggera", "citta"], c: ["leggera", "citta", "laguna", "notte"], l: ["citta", "leggera", "citta", "leggera"], g: ["corsa", "corsa", "corsa", "corsa"] }[N ? F[0].m : "b"][V.seme % 4] : P.musica;
  const ROT = Object.keys(MAPPA.rt).filter(k => k[0] !== "_"), vario = s => s.sc === "rotta" && !s.a.m && !s.a.r ? { sc: "rotta", a: Object.assign({ r: ROT[V.seme % ROT.length] }, s.a) } : s;
  const piu = (s0, a, z, k) => { const s = vario(s0); const im = IMMAGINI[k], q = im ? (im.media ? { sc: "filmato", a: { id: im.id }, media: im.media } : im) : s, u = V.shots[V.shots.length - 1]; if (u && stessa(u, q) && !u.media === !q.media) u.t1 = z; else V.shots.push({ sc: q.sc, a: q.a || {}, media: q.media || null, t0: a, t1: z }); };
  L.forEach(b => { const v = P.voce ? voceDi(b.txt) : null, vd = v ? v.d : stima(b.txt); if (b.fin){ V.fine = t + .05; V.voci.push({ t: V.fine + .55, v }); V.dur = V.fine + Math.max(3, .55 + vd + 1.1); return; } const d = vd + (v ? .38 : .25), tit = b.f ? b.f.t : introTit(F[0].m, N); if (tit !== pt){ tt0 = t; pt = tit; } const B = { txt: b.txt, t0: V.beats.length ? t : 0, v0: t, vd, d: d + (V.beats.length ? 0 : t), tit, tt0, cap: b.f && N > 1 ? (b.i + 1) + " di " + N : "" }; V.beats.push(B); V.voci.push({ t, v }); const z = t + d, a = B.t0;
    if (!b.f){ const c = { b: { sc: "app", a: { k: "impost" } }, c: { sc: "app", a: { k: "servizi" } }, l: { sc: "lavoro", a: {} }, g: { sc: "gioco", a: {} } }[F[0].m]; piu(c, a, z, b.k); } else if (b.s.length === 1 || stessa(b.s[0], b.s[1])) piu(b.s[0], a, z, b.k); else { const mt = mix(a, z, .36); piu(b.s[0], a, mt, kH(b.f)); piu(b.s[1], mt, z, b.k); } t = z; });
  if (!V.shots.length) return null; V.shots[V.shots.length - 1].t1 = V.fine + .4; V.beats[V.beats.length - 1].d += .6; if (N === 1 && F[0].tema){ const c = F[0].v; V.usa = [F[0].n, "" + c[0] + c[1] + (P.fin || 0)]; } V.nome = N === 1 ? F[0].t + (V.usa ? " " + (F[0].v[0] * 48 + F[0].v[1] * 8 + (P.fin || 0) + 1) : "") : introTit(F[0].m, N) + " " + P.fun.join("-"); return V; }
const introTit = (m, n) => m === "g" ? "The Venice Game" : `${QUANTI[n]} cose ${ { b: "per chi va in barca", c: "per Venezia", l: "per lavorare" }[m] }`;
