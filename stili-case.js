/* STILI_CASE: 5 stili di casa veneziana per GTVenice (dalle foto di Pietro).
   Solo la libreria: non è ancora usata dalla mappa. Si prova con prova-stili-case.html.
   Ogni casa = 3 disegni: muri (facciata e fianchi disegnati su canvas), tetto in coppi (texture),
   dettagli in pietra/legno/mattoni fusi in una geometria con i colori nei vertici.
   Coordinate in metri: facciata sul piano z = 0 rivolta verso +z (verso l'acqua), x da -w/2 a +w/2,
   casa da z = 0 a z = -d, y = 0 piano della fondamenta, muro fino a 12 m (gronda), sotto fino a WL (acqua). */
import * as THREE from "./vendor/three.module.min.js";
import { mergeGeometries } from "./vendor/BufferGeometryUtils.js";

const PX = 48;                 // pixel per metro delle facciate
export const CASA_H = 12;      // altezza alla gronda
export const CASA_WL = -.5;    // pelo dell'acqua
const H = CASA_H, WL = CASA_WL, PITCH = 22 * Math.PI / 180;

function rng(seed){ let a = seed >>> 0 || 1; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function tone(hex, k, r){ const c = new THREE.Color(hex); if (r) k *= 1 + (r() - .5) * .14; c.r = Math.min(1, c.r * k); c.g = Math.min(1, c.g * k); c.b = Math.min(1, c.b * k); return "#" + c.getHexString(); }

/* ---------- disegno delle facciate (in metri, y verso l'alto) ---------- */
function painter(W, R, top = H, bot = WL, px = PX){
  const c = document.createElement("canvas");
  c.width = Math.ceil(W * px); c.height = Math.ceil((top - bot) * px);
  const x = c.getContext("2d");
  x.setTransform(px, 0, 0, -px, W / 2 * px, top * px);
  const L = -W / 2, Rr = W / 2;
  const D = { c, x, W, R, L, Rr };
  D.rect = (x0, y0, w, h, col) => { x.fillStyle = col; x.fillRect(x0, y0, w, h); };
  D.blob = (cx, cy, rx, ry) => { x.beginPath(); const n = 9, ph = R() * 6; for (let i = 0; i <= n; i++){ const t = i / n * Math.PI * 2, k = .7 + .3 * Math.sin(t * 3 + ph) + R() * .15; const px = cx + Math.cos(t) * rx * k, py = cy + Math.sin(t) * ry * k; i ? x.lineTo(px, py) : x.moveTo(px, py); } x.closePath(); };
  D.bricks = (x0, y0, x1, y1, base = "#a65a3e") => {
    x.save(); x.beginPath(); x.rect(x0, y0, x1 - x0, y1 - y0); x.clip();
    D.rect(x0, y0, x1 - x0, y1 - y0, "#bfae96");
    const bh = .072, bl = .25;
    for (let y = Math.floor(y0 / bh) * bh, row = 0; y < y1; y += bh, row++){
      const off = row % 2 ? bl / 2 : 0;
      for (let xx = Math.floor((x0 - off) / bl) * bl + off; xx < x1; xx += bl){ x.fillStyle = tone(base, 1, R); x.fillRect(xx + .012, y + .012, bl - .024, bh - .022); }
    }
    x.restore();
  };
  D.stone = (x0, y0, x1, y1, col = "#ddd6c8", bh = .45) => {
    D.rect(x0, y0, x1 - x0, y1 - y0, col);
    x.save(); x.beginPath(); x.rect(x0, y0, x1 - x0, y1 - y0); x.clip();
    for (let y = y0, row = 0; y < y1; y += bh, row++){
      for (let xx = x0 - (row % 2) * .45; xx < x1; xx += .9){ x.fillStyle = tone(col, 1, R); x.fillRect(xx + .01, y + .01, .88, bh - .02); }
      D.rect(x0, y, x1 - x0, .015, tone(col, .78));
    }
    x.restore();
  };
  D.algae = () => {
    const g = x.createLinearGradient(0, bot, 0, bot + .95); g.addColorStop(0, "rgba(38,52,32,.95)"); g.addColorStop(.55, "rgba(60,72,46,.6)"); g.addColorStop(1, "rgba(60,72,46,0)");
    x.fillStyle = g; x.fillRect(L, bot, W, .95);
  };
  // intonaco consumato: macchie, colature dall'alto, sporco in basso, buchi che lasciano vedere i mattoni
  D.plaster = (col, wear = .5, y0 = bot, y1 = top, dirt = true) => {
    D.rect(L, y0, W, y1 - y0, col);
    for (let i = 0; i < W * (y1 - y0) * 6; i++){ x.fillStyle = R() < .5 ? "rgba(255,250,240,.06)" : "rgba(60,40,30,.06)"; D.blob(L + R() * W, y0 + R() * (y1 - y0), .1 + R() * .5, .1 + R() * .4); x.fill(); }
    for (let i = 0; i < W * 1.6; i++){ const sx = L + R() * W, len = 1 + R() * 5 * (.4 + wear), sw = .08 + R() * .35;
      const g = x.createLinearGradient(0, y1, 0, y1 - len); g.addColorStop(0, `rgba(70,55,45,${.08 + wear * .1})`); g.addColorStop(1, "rgba(70,55,45,0)"); x.fillStyle = g; x.fillRect(sx, y1 - len, sw, len); }
    const g = x.createLinearGradient(0, 0, 0, 1.6); g.addColorStop(0, `rgba(55,60,45,${.25 + wear * .25})`); g.addColorStop(1, "rgba(55,60,45,0)"); if (dirt){ x.fillStyle = g; x.fillRect(L, Math.max(y0, -0.1), W, 1.7); }
    const n = Math.round(wear * W * 1.4);
    for (let i = 0; i < n; i++){
      const low = R() < .6, cx = L + R() * W, cy = low ? y0 + .2 + R() * 1.8 : y0 + R() * (y1 - y0), rx = .25 + R() * .8 * wear + .1, ry = .2 + R() * .5;
      x.save(); D.blob(cx, cy, rx, ry); x.clip(); D.bricks(cx - rx * 1.2, cy - ry * 1.2, cx + rx * 1.2, cy + ry * 1.2); x.restore();
      D.blob(cx, cy, rx, ry); x.lineWidth = .03; x.strokeStyle = tone(col, 1.08); x.stroke();
    }
  };
  D.plasterPatches = (col, n) => { for (let i = 0; i < n; i++){ x.fillStyle = col; x.globalAlpha = .75 + R() * .25; D.blob(L + R() * W, bot + R() * (top - bot), .3 + R() * 1.2, .2 + R() * .8); x.fill(); } x.globalAlpha = 1; };
  D.shape = (type, cx, y, w, h) => {
    const xl = cx - w / 2, xr = cx + w / 2; x.beginPath(); x.moveTo(xl, y);
    if (type === "arch"){ const ys = y + h - w / 2; x.lineTo(xl, ys); x.arc(cx, ys, w / 2, Math.PI, 0, true); }
    else if (type === "ogee"){ const ha = w * .8, ys = y + h - ha; x.lineTo(xl, ys); x.bezierCurveTo(xl, ys + ha * .55, cx, ys + ha * .45, cx, y + h); x.bezierCurveTo(cx, ys + ha * .45, xr, ys + ha * .55, xr, ys); }
    else x.lineTo(xl, y + h), x.lineTo(xr, y + h);
    x.lineTo(xr, y); x.closePath();
  };
  D.band = (y, h = .16, col = "#ece6da", dent = false) => {
    D.rect(L, y, W, h, col); D.rect(L, y, W, .025, tone(col, .7));
    if (dent) for (let xx = L; xx < Rr; xx += .12) D.rect(xx, y + h * .2, .06, h * .45, tone(col, .72));
  };
  D.pipe = (px, col = "#6b4a36") => { D.rect(px, 0, .09, top - .3, col); D.rect(px + .06, 0, .02, top - .3, "rgba(255,255,255,.18)"); for (let y = 1; y < top; y += 2.2) D.rect(px - .02, y, .13, .05, tone(col, .7)); };
  // finestra: tipo rect/arch/ogee, cornice, vetro, montanti, scuri aperti o chiusi, inferriata
  D.win = (o) => {
    const { cx, y, w, h, type = "rect", frame = "#eeeae2", fw = .12, shut = null, closed = false, grate = false, mull = "#4a3c30", dent = false, sill = true } = o;
    D.shape(type, cx, y - fw, w + fw * 2, h + fw * 2); x.fillStyle = frame; x.fill();
    if (dent){ x.save(); D.shape(type, cx, y - fw, w + fw * 2, h + fw * 2); x.lineWidth = .05; x.setLineDash([.05, .05]); x.strokeStyle = tone(frame, .72); x.stroke(); x.restore(); }
    if (sill) D.rect(cx - w / 2 - fw - .08, y - fw - .08, w + fw * 2 + .16, .1, tone(frame, .9));
    if (shut && !closed){ const sh = type === "rect" ? h : h - w / 2; for (const s of [-1, 1]){ const sx = cx + s * (w / 2 + fw) + (s < 0 ? -w / 2 : 0); D.rect(sx, y, w / 2, sh, shut); for (let yy = y + .1; yy < y + sh - .05; yy += .09) D.rect(sx + .05, yy, w / 2 - .1, .025, tone(shut, .72)); D.rect(sx, y, w / 2, .03, tone(shut, .6)); } }
    x.save(); D.shape(type, cx, y, w, h); x.clip();
    const g = x.createLinearGradient(cx - w / 2, y, cx + w / 2, y + h); g.addColorStop(0, "#1d2a33"); g.addColorStop(.55, "#3d5566"); g.addColorStop(1, "#24313a"); x.fillStyle = g; x.fillRect(cx - w, y, w * 2, h + 1);
    x.fillStyle = "rgba(230,240,245,.35)"; x.fillRect(cx - w / 2, y + h * .55, w * .5, h * .12);
    if (shut && closed){ x.fillStyle = shut; x.fillRect(cx - w, y, w * 2, h + 1); for (let yy = y + .1; yy < y + h; yy += .09) D.rect(cx - w / 2, yy, w, .025, tone(shut, .72)); D.rect(cx - .015, y, .03, h, tone(shut, .55)); }
    else { D.rect(cx - .025, y, .05, h, mull); D.rect(cx - w / 2, y + h * .62, w, .045, mull); }
    if (grate){ for (let xx = cx - w / 2 + .1; xx < cx + w / 2; xx += .14) D.rect(xx, y, .025, h, "#1a1a1a"); for (let yy = y + .15; yy < y + h; yy += .3) D.rect(cx - w / 2, yy, w, .025, "#1a1a1a"); }
    x.restore();
  };
  D.door = (o) => {
    const { cx, y = 0, w, h, type = "rect", col = "#3f6f5a", frame = "#e9e4da", fw = .16 } = o;
    D.shape(type, cx, y, w + fw * 2, h + fw); x.fillStyle = frame; x.fill();
    x.save(); D.shape(type, cx, y, w, h); x.clip(); D.rect(cx - w, y, w * 2, h + 1, col);
    for (let xx = cx - w / 2; xx < cx + w / 2; xx += .14) D.rect(xx, y, .02, h, tone(col, .7));
    D.rect(cx - .015, y, .03, h, tone(col, .5)); for (let yy = y + .4; yy < y + h; yy += .6) D.rect(cx - w / 2, yy, w, .04, tone(col, .8));
    const g = x.createLinearGradient(0, y, 0, y + .9); g.addColorStop(0, "rgba(30,40,25,.75)"); g.addColorStop(1, "rgba(30,40,25,0)"); x.fillStyle = g; x.fillRect(cx - w, y, w * 2, .9);
    x.restore();
  };
  D.cornice = (col = "#ece6da", corbels = true) => { D.rect(L, top - .35, W, .35, col); D.rect(L, top - .36, W, .03, tone(col, .7)); if (corbels) for (let xx = L + .2; xx < Rr; xx += .55) D.rect(xx, top - .6, .14, .26, tone(col, .85)); };
  return D;
}

// fianco generico: finestre semplici ogni ~3 m, niente porte
function sideFacade(D, o){
  const { L, W, R } = D;
  if (o.brick) { D.bricks(L, WL, -L, H, o.brick); D.plasterPatches(o.patch || "#d8b590", W * .6); }
  else D.plaster(o.col, o.wear);
  if (o.base) D.stone(L, WL, -L, o.base, "#ddd6c8");
  D.algae();
  const n = Math.max(1, Math.round(W / 3.2));
  for (const y of [.9, 3.7, 6.8, 9.7]) for (let i = 0; i < n; i++){
    const cx = L + (i + .5) * W / n + (R() - .5) * .4;
    if (y < 1) D.win({ cx, y, w: .7, h: .9, grate: true, frame: o.frame });
    else D.win({ cx, y, w: .75, h: y > 9 ? 1.2 : 1.4, type: o.side === "arch" && y < 7 ? "arch" : "rect", shut: o.shut, closed: R() < .3, frame: o.frame });
  }
  D.cornice(o.frame || "#ece6da", false);
}

/* ---------- i 5 stili ---------- */
export const STILI_CASE = {
  casaStretta: {
    nome: "Casa stretta", w: 5.5, d: 8, intonaco: "#c98d86",
    front(D){ const R = D.R;
      D.plaster("#c98d86", .95); D.algae();
      D.rect(-1.25, 2.72, 2.7, .3, "#6f7f74");
      D.win({ cx: -1.75, y: .75, w: .75, h: 1, grate: true, frame: "#d9d4cb" }); D.win({ cx: 1.85, y: .75, w: .75, h: 1, grate: true, frame: "#d9d4cb" });
      D.door({ cx: .1, w: 1.25, h: 2.4, col: "#3f7a63" });
      D.win({ cx: .1, y: 3.7, w: 1.05, h: 2.1, type: "arch", frame: "#f0ece4", fw: .14, mull: "#3d8a84" });
      D.win({ cx: -2.25, y: 4.0, w: .7, h: 1.35, shut: "#3d6e57", frame: "#efe9df" });
      for (const y of [6.9, 9.7]){ D.win({ cx: -1.4, y, w: .78, h: 1.35, shut: "#3d6e57", closed: R() < .4 }); D.win({ cx: 1.5, y, w: .78, h: 1.35, shut: "#3d6e57", closed: R() < .4 }); }
      D.pipe(-.95); D.cornice("#e6e0d6", true);
    },
    side(D){ sideFacade(D, { col: "#c48780", wear: .8, shut: "#3d6e57" }); },
    balconi: [{ x: .1, y: 3.65, w: 1.6, dep: .45 }],
    scalini: { x: .1, w: 1.9 },
  },
  palazzettoCanale: {
    nome: "Palazzetto sul canale", w: 10, d: 12, intonaco: "#e8b79a",
    front(D){
      D.plaster("#e8b79a", .3, 3); D.stone(D.L, WL, D.Rr, 3.05, "#e1dbcf"); D.algae();
      D.door({ cx: 0, w: 1.9, h: 2.75, type: "arch", col: "#5a3a2a", frame: "#f3f0ea", fw: .2 });
      for (const cx of [-3.2, 3.2]) D.win({ cx, y: .9, w: .8, h: 1.5, type: "arch", grate: true, frame: "#f3f0ea" });
      D.band(3.05, .22, "#f1ede5"); D.band(6.2, .18, "#f1ede5"); D.band(9.1, .16, "#f1ede5");
      for (const cx of [-3.6, -1.2, 1.2, 3.6]){
        D.win({ cx, y: 3.65, w: .95, h: 2.2, type: "arch", fw: .16, frame: "#f5f2ec", shut: "#8a3326" });
        D.win({ cx, y: 6.75, w: .9, h: 1.85, type: "arch", fw: .14, frame: "#f5f2ec", shut: "#8a3326", closed: cx === 1.2 });
        D.win({ cx, y: 9.65, w: .8, h: 1.3, fw: .12, frame: "#f5f2ec", shut: "#8a3326" });
      }
      D.cornice("#f1ede5", true);
    },
    side(D){ sideFacade(D, { col: "#e3b296", wear: .3, shut: "#8a3326", base: 3.05, side: "arch", frame: "#f3f0ea" }); },
    balconi: [{ x: 0, y: 3.6, w: 3.9, dep: .6 }, { x: -3.6, y: 3.6, w: 1.35 }, { x: 3.6, y: 3.6, w: 1.35 }, { x: -3.6, y: 6.7, w: 1.25 }, { x: 3.6, y: 6.7, w: 1.25 }],
  },
  mattoniGotico: {
    nome: "Mattoni gotico", w: 9, d: 11, intonaco: "#b8835d", brick: "#b8835d",
    front(D){
      D.bricks(D.L, WL, D.Rr, H, "#b8835d"); D.plasterPatches("#d8b590", 14); D.algae();
      for (const y of [3.0, 6.35, 9.35]) D.band(y, .15, "#ece6da", true);
      D.door({ cx: 0, w: 1.6, h: 2.4, col: "#4a3a2c" });
      for (const cx of [-2.9, 2.9]) D.win({ cx, y: .8, w: .8, h: 1.1, grate: true });
      for (const [y, hb, ho] of [[3.5, 2.4, 2.25], [6.8, 2.1, 2.0]]){
        D.rect(-1.55, y - .14, 3.1, hb + .28, "#eee8dc");                                  // bifora con colonnina
        for (const cx of [-.72, .72]) D.win({ cx, y, w: 1.2, h: hb, fw: 0, sill: false, shut: "#36574a", closed: true });
        D.rect(-.09, y, .18, hb, "#f3efe6");
        for (const cx of [-3.0, 3.0]) D.win({ cx, y: y + .1, w: 1.0, h: ho, type: "ogee", fw: .15, dent: true, frame: "#eee8dc", shut: "#36574a" });
      }
      for (const cx of [-3, -1, 1, 3]) D.win({ cx, y: 9.95, w: .6, h: .65, fw: .1 });
      D.cornice("#e8e1d4", false);
    },
    side(D){ sideFacade(D, { brick: "#b8835d", patch: "#d8b590", shut: "#36574a" }); },
    balconi: [{ x: 0, y: 3.5, w: 3.2, dep: .45 }, { x: -3, y: 3.6, w: 1.35, dep: .42 }, { x: 3, y: 3.6, w: 1.35, dep: .42 },
              { x: 0, y: 6.8, w: 3.2, dep: .45 }, { x: -3, y: 6.9, w: 1.35, dep: .42 }, { x: 3, y: 6.9, w: 1.35, dep: .42 }],
    colonne: [{ x: 0, y: 3.5, h: 2.4 }, { x: 0, y: 6.8, h: 2.1 }],
  },
  rioStretto: {
    nome: "Rio stretto", w: 7, d: 10, intonaco: "#df8a48",
    front(D){ const R = D.R;
      D.plaster("#df8a48", .55); D.plasterPatches("rgba(226,166,72,.6)", 6); D.bricks(D.L, WL, D.Rr, .9, "#a3573c"); D.algae();
      D.door({ cx: -2.2, w: 1.0, h: 2.2, col: "#5b4a38", frame: "#d9d2c4", fw: .12 });
      for (const cx of [.2, 2.2]) D.win({ cx, y: 1.0, w: .8, h: 1.1, grate: true, frame: "#d9d2c4" });
      for (const y of [3.7, 6.8, 9.7]) for (const cx of [-2.2, 0, 2.2]) D.win({ cx, y, w: .85, h: y > 9 ? 1.3 : 1.5, fw: .07, frame: "#e7dfd0", shut: "#3d6a4c", closed: R() < .35 });
      D.pipe(3.05); D.cornice("#d9cdb8", false);
    },
    side(D){ sideFacade(D, { col: "#d9853f", wear: .5, shut: "#3d6a4c" }); },
    balconi: [],
  },
  casaSemplice: {
    nome: "Casa semplice", w: 8, d: 10, intonaco: "#ebc45f",
    front(D){
      D.plaster("#ebc45f", .15, .75); D.stone(D.L, WL, D.Rr, .75, "#e3ddd0"); D.algae();
      D.door({ cx: 0, w: 1.3, h: 2.5, col: "#5b4636" });
      for (const cx of [-2.4, 2.4]) D.win({ cx, y: .95, w: .9, h: 1.3, grate: true, frame: "#f2eee6" });
      for (const y of [3.6, 6.7, 9.7]) for (const cx of [-2.4, 0, 2.4]) D.win({ cx, y, w: .9, h: y > 9 ? 1.3 : 1.65, fw: .13, frame: "#f4f1ea", shut: "#7a2f24" });
      D.band(3.15, .12, "#f1ede5"); D.cornice("#f1ede5", true);
    },
    side(D){ sideFacade(D, { col: "#e6be59", wear: .15, shut: "#7a2f24", base: .75, frame: "#f2eee6" }); },
    balconi: [{ x: 0, y: 3.55, w: 1.7 }, { x: -2.4, y: 6.65, w: 1.25 }, { x: 2.4, y: 6.65, w: 1.25 }],
  },
};

/* ---------- materiali condivisi ---------- */
const TEX = {};
function texOf(key, W, draw, seed){
  if (TEX[key]) return TEX[key];
  const D = painter(W, rng(seed)); draw(D);
  const t = new THREE.CanvasTexture(D.c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = THREE.RepeatWrapping;
  return TEX[key] = new THREE.MeshLambertMaterial({ map: t });
}
let ROOF = null;
function roofMat(){
  if (ROOF) return ROOF;
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"), R = rng(77);
  x.fillStyle = "#7d3b26"; x.fillRect(0, 0, 256, 256);
  const cw = 256 / 9, rh = 256 / 6;           // 1,6 m: 9 file di coppi, 6 corsi
  for (let r = 0; r < 6; r++) for (let i = 0; i < 9; i++){
    const x0 = i * cw, y0 = r * rh, col = tone("#b5583a", 1, R), g = x.createLinearGradient(x0, 0, x0 + cw, 0);
    g.addColorStop(0, tone(col, .62)); g.addColorStop(.45, tone(col, 1.12)); g.addColorStop(1, tone(col, .66));
    x.fillStyle = g; x.fillRect(x0 + 1, y0, cw - 2, rh + 3);
    x.fillStyle = "rgba(40,20,10,.35)"; x.fillRect(x0 + 1, y0 + rh - 3, cw - 2, 4);
    if (R() < .25){ x.fillStyle = "rgba(90,95,70,.25)"; x.fillRect(x0 + 3, y0 + R() * rh, cw - 6, 8); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  return ROOF = new THREE.MeshLambertMaterial({ map: t, side: THREE.DoubleSide });
}
const DET = new THREE.MeshLambertMaterial({ vertexColors: true });

/* ---------- pezzi 3D (fusi in una geometria a colori) ---------- */
let BAL = null;
function baluster(){ return BAL || (BAL = new THREE.LatheGeometry([[.001, 0], [.06, 0], [.06, .05], [.035, .09], [.07, .27], [.075, .34], [.04, .5], [.03, .54], [.055, .57], [.055, .62], [.001, .62]].map(p => new THREE.Vector2(p[0], p[1])), 6)); }

export function casaModel(nome, opt = {}){
  const S = STILI_CASE[nome]; if (!S) throw new Error("stile sconosciuto: " + nome);
  const W = S.w, Dd = S.d, seed = opt.seed || 1, altana = !!opt.altana, camino = opt.camino !== false;
  const G = new THREE.Group(); G.name = "casa:" + nome;
  // muri: davanti la facciata, ai lati e dietro il fianco
  const fM = texOf(nome + ":f" + seed, W, D => S.front(D), seed), sM = texOf(nome + ":s" + seed, Dd, D => S.side(D), seed + 9);
  const pos = [], uv = [], nor = [], idx = [], grp = [];
  const quad = (a, b, c, d, n, u0, u1, mat) => { const i = pos.length / 3; pos.push(...a, ...b, ...c, ...d); uv.push(u0, 0, u1, 0, u1, 1, u0, 1); for (let k = 0; k < 4; k++) nor.push(...n); grp.push([idx.length, 6, mat]); idx.push(i, i + 1, i + 2, i, i + 2, i + 3); };
  const x0 = -W / 2, x1 = W / 2;
  quad([x0, WL, 0], [x1, WL, 0], [x1, H, 0], [x0, H, 0], [0, 0, 1], 0, 1, 0);
  quad([x1, WL, 0], [x1, WL, -Dd], [x1, H, -Dd], [x1, H, 0], [1, 0, 0], 0, 1, 1);
  quad([x0, WL, -Dd], [x0, WL, 0], [x0, H, 0], [x0, H, -Dd], [-1, 0, 0], 0, 1, 1);
  quad([x1, WL, -Dd], [x0, WL, -Dd], [x0, H, -Dd], [x1, H, -Dd], [0, 0, -1], 0, W / Dd, 1);
  const wg = new THREE.BufferGeometry(); wg.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); wg.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); wg.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); wg.setIndex(idx);
  for (const [s, c, m] of grp) wg.addGroup(s, c, m);
  G.add(new THREE.Mesh(wg, [fM, sM]));
  // tetto a due falde (colmo parallelo alla facciata), sporgenza 35 cm davanti/dietro e 15 cm ai lati
  const hd = Dd / 2, tp = Math.tan(PITCH), rh = hd * tp, o = .35, ox = .15, yE = H - o * tp, yR = H + rh, sl = (hd + o) / Math.cos(PITCH);
  const rp = [], ru = [];
  const tri = (a, b, c, ua, ub, uc) => { rp.push(...a, ...b, ...c); ru.push(...ua, ...ub, ...uc); };
  for (const s of [1, -1]){ const zE = s > 0 ? o : -Dd - o, zR = -hd;
    const A = [x0 - ox, yE, zE], B = [x1 + ox, yE, zE], C = [x1 + ox, yR, zR], Dp = [x0 - ox, yR, zR];
    const ua = [(x0 - ox) / 1.6, 0], ub = [(x1 + ox) / 1.6, 0], uc = [(x1 + ox) / 1.6, sl / 1.6], ud = [(x0 - ox) / 1.6, sl / 1.6];
    if (s > 0){ tri(A, B, C, ua, ub, uc); tri(A, C, Dp, ua, uc, ud); } else { tri(B, A, Dp, ub, ua, ud); tri(B, Dp, C, ub, ud, uc); } }
  const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.Float32BufferAttribute(rp, 3)); rg.setAttribute("uv", new THREE.Float32BufferAttribute(ru, 2)); rg.computeVertexNormals();
  G.add(new THREE.Mesh(rg, roofMat()));
  // dettagli
  const parts = [], R = rng(seed + 31);
  const add = (g, col, jit = .06) => { g = g.index ? g.toNonIndexed() : g; if (g.attributes.uv) g.deleteAttribute("uv"); const c = new THREE.Color(col), n = g.attributes.position.count, a = new Float32Array(n * 3), k = 1 + (R() - .5) * jit; for (let i = 0; i < n; i++){ a[i * 3] = c.r * k; a[i * 3 + 1] = c.g * k; a[i * 3 + 2] = c.b * k; } g.setAttribute("color", new THREE.BufferAttribute(a, 3)); parts.push(g); };
  const box = (w, h, d, x, y, z, col, ry = 0) => { const g = new THREE.BoxGeometry(w, h, d); if (ry) g.rotateY(ry); add(g.translate(x, y, z), col); };
  const stone = "#ece7dc";
  // cornicione e frontoni dei fianchi
  box(W + .3, .22, .4, 0, H - .11, .1, stone); box(W + .3, .22, .4, 0, H - .11, -Dd - .1, stone);
  const gc = S.brick ? tone(S.brick, .95) : tone(S.intonaco, .95);
  for (const s of [1, -1]){ const g = new THREE.BufferGeometry(), X = s * W / 2, a = [X, H, 0], b = [X, H, -Dd], c = [X, yR, -hd];
    g.setAttribute("position", new THREE.Float32BufferAttribute(s > 0 ? [...a, ...b, ...c] : [...b, ...a, ...c], 3)); g.computeVertexNormals(); add(g, gc, 0); }
  // balconi in pietra con balaustri
  for (const b of S.balconi || []){
    const dep = b.dep || .5, bw = b.w, y = b.y;
    box(bw + .12, .14, dep + .04, b.x, y - .07, dep / 2, stone);
    for (const s of [-1, 1]) box(.14, .3, dep - .05, b.x + s * (bw / 2 - .1), y - .29, dep / 2 - .02, tone(stone, .9));
    box(bw, .07, .12, b.x, y + .035, dep - .08, stone);
    box(bw + .06, .08, .17, b.x, y + .66, dep - .08, stone);
    for (const s of [-1, 1]) box(.17, .08, dep - .05, b.x + s * (bw / 2 - .03), y + .66, dep / 2 - .02, stone), box(.12, .66, .12, b.x + s * (bw / 2 - .06), y + .33, dep - .08, stone);
    const n = Math.max(2, Math.floor((bw - .25) / .17));
    for (let i = 0; i < n; i++) add(baluster().clone().translate(b.x - (bw - .25) / 2 + (i + .5) * (bw - .25) / n, y + .02, dep - .08), stone, .03);
    for (const s of [-1, 1]) for (let zz = .15; zz < dep - .2; zz += .17) add(baluster().clone().translate(b.x + s * (bw / 2 - .06), y + .02, zz), stone, .03);
  }
  for (const c of S.colonne || []) add(new THREE.CylinderGeometry(.09, .1, c.h, 8).translate(c.x, c.y + c.h / 2, .08), stone, .02);
  // scalini d'acqua davanti alla porta
  if (S.scalini){ const { x, w } = S.scalini; box(w, .2, .55, x, -.04, .28, "#c9c6bc"); box(w, .2, .45, x, -.27, .78, "#a9aa98"); box(w, .2, .45, x, -.5, 1.2, "#7d8470"); }
  // camino veneziano (canna in mattoni + campana a tronco di cono rovescio) sulla falda dietro
  const roofY = z => H + (hd - Math.abs(z + hd)) * tp;
  if (camino){ const cx = W / 2 - Math.min(1.1, W * .2), cz = -Dd * .74, yb = roofY(cz) - .2, yt = yR + 1.1;
    box(.5, yt - yb, .5, cx, (yb + yt) / 2, cz, "#9a5136");
    add(new THREE.CylinderGeometry(.5, .27, .75, 10).translate(cx, yt + .37, cz), "#e9e2d6", .02);
    add(new THREE.CylinderGeometry(.55, .55, .08, 10).translate(cx, yt + .78, cz), "#d9d2c6", .02);
    add(new THREE.ConeGeometry(.3, .3, 8).translate(cx, yt + .97, cz), "#8f4a32", .02); }
  // altana: piano di legno su pilastri di mattoni, sopra il colmo
  if (altana){ const aw = Math.min(3, W - 1.4), ad = 2.4, ax = W > 6 ? -W / 2 + aw / 2 + .6 : 0, az = -hd, yp = yR + .9, wood = "#7b5a3d";
    for (const sx of [-1, 1]) for (const sz of [-1, 1]){ const px = ax + sx * (aw / 2 - .15), pz = az + sz * (ad / 2 - .15), yb = roofY(pz) - .1; box(.26, yp - yb, .26, px, (yb + yp) / 2, pz, "#a35b3c"); }
    box(aw, .12, ad, ax, yp + .06, az, wood);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(.08, 1, .08, ax + sx * (aw / 2 - .04), yp + .62, az + sz * (ad / 2 - .04), tone(wood, .85));
    for (const sz of [-1, 1]){ box(aw, .06, .08, ax, yp + 1.1, az + sz * (ad / 2 - .04), tone(wood, .85)); box(aw, .05, .06, ax, yp + .25, az + sz * (ad / 2 - .04), tone(wood, .85));
      for (let xx = -aw / 2 + .15; xx < aw / 2 - .1; xx += .13) box(.035, .85, .035, ax + xx, yp + .67, az + sz * (ad / 2 - .04), tone(wood, .9)); }
    for (const sx of [-1, 1]){ box(.08, .06, ad, ax + sx * (aw / 2 - .04), yp + 1.1, az, tone(wood, .85)); box(.06, .05, ad, ax + sx * (aw / 2 - .04), yp + .25, az, tone(wood, .85));
      for (let zz = -ad / 2 + .15; zz < ad / 2 - .1; zz += .13) box(.035, .85, .035, ax + sx * (aw / 2 - .04), yp + .67, az + zz, tone(wood, .9)); } }
  const dg = mergeGeometries(parts); parts.forEach(g => g.dispose());
  G.add(new THREE.Mesh(dg, DET));
  G.userData = { stile: nome, w: W, d: Dd, h: H };
  return G;
}

/* ---------- atlante per le case della mappa (GTVenice) ----------
   Un riquadro = un'arcata di 2,6 m per un piano di 3,2 m, disegnato con gli stessi pennelli delle facciate.
   Per ogni stile 11 riquadri: G piano terra con finestra a grata, D porta di terra, W porta d'acqua, F/F2 finestra con le
   persiane nei due colori dello stile, FC/FC2 persiane chiuse, B porta-finestra del balcone, T ultimo piano col cornicione,
   P muro liscio, PG muro liscio del piano terra. Il colore dell'intonaco si varia dopo, coi colori nei vertici. */
export const CASA_BAY = 2.6, CASA_FL = 3.2;
export const STILI_IDS = ["casaStretta", "palazzettoCanale", "mattoniGotico", "rioStretto", "casaSemplice"];
export const CELLE = ["G", "D", "W", "F", "F2", "FC", "FC2", "B", "T", "P", "PG"];
const CP = {
  casaStretta: { col: "#c98d86", wear: .7, frame: "#efe9df", shut: ["#3d6e57", "#4b8f88"], win: { w: .8, h: 1.4 }, bal: { type: "arch", w: 1.05, h: 2.25, mull: "#3d8a84" },
    door: { w: 1.2, h: 2.3, col: "#3f7a63" }, wdoor: { w: 1.25, h: 2.4, col: "#3f7a63" }, fascia: "#6f7f74", cornice: ["#e6e0d6", true], balW: 1.5, balD: .45 },
  palazzettoCanale: { col: "#e8b79a", wear: .3, stone: 3.2, frame: "#f5f2ec", fw: .16, shut: ["#8a3326", "#3f6650"], win: { type: "arch", w: .95, h: 2.0 }, top: { w: .8, h: 1.3 }, bal: { type: "arch", w: 1.0, h: 2.4 },
    gwin: { type: "arch", w: .8, h: 1.5 }, door: { type: "arch", w: 1.3, h: 2.5, col: "#5a3a2a" }, wdoor: { type: "arch", w: 1.9, h: 2.75, col: "#5a3a2a" }, band: ["#f1ede5", false], cornice: ["#f1ede5", true], balW: 1.5, balD: .55 },
  mattoniGotico: { brick: "#b8835d", patch: "#d8b590", frame: "#eee8dc", fw: .15, shut: ["#36574a", "#5b4a3a"], win: { type: "ogee", w: 1.0, h: 2.0, dent: true }, top: { w: .62, h: .7, y: 1.2 }, bifora: true,
    door: { w: 1.4, h: 2.4, col: "#4a3a2c" }, wdoor: { w: 1.6, h: 2.4, col: "#4a3a2c" }, band: ["#ece6da", true], cornice: ["#e8e1d4", false], balW: 2.3, balD: .45 },
  rioStretto: { col: "#df8a48", wear: .55, patch: "rgba(226,166,72,.6)", brickBase: .9, frame: "#e7dfd0", fw: .07, shut: ["#3d6a4c", "#6b4a32"], win: { w: .85, h: 1.5 }, bal: { w: .9, h: 2.2 },
    door: { w: 1.0, h: 2.2, col: "#5b4a38" }, wdoor: { w: 1.1, h: 2.3, col: "#5b4a38" }, cornice: ["#d9cdb8", false], noBal: true },
  casaSemplice: { col: "#ebc45f", wear: .15, stone: .75, frame: "#f4f1ea", fw: .13, shut: ["#7a2f24", "#4f6b52"], win: { w: .9, h: 1.65 }, bal: { w: .95, h: 2.3 },
    door: { w: 1.3, h: 2.5, col: "#5b4636" }, wdoor: { w: 1.3, h: 2.5, col: "#5b4636" }, band: ["#f1ede5", false], cornice: ["#f1ede5", true], balW: 1.5, balD: .5 },
};
// variante a mattoni a vista della casa semplice (le case gialle tutte uguali stancavano: richiesta di Pietro)
CP.casaSempliceMattoni = Object.assign({}, CP.casaSemplice, { brick: "#a95c3e", patch: "rgba(196,150,112,.35)", stone: .75 });
export const CASA_STILE = CP;
/* Colori veri degli intonaci veneziani, per stile: la casa ne prende uno dal suo seme (gtvenice.js, `CASA_PAL`).
   Giallo ocra, paglierino, bianco/avorio, rosso veneziano, rosa antico, arancio, grigio beige, terracotta, salmone. */
export const CASA_PAL = {
  casaSemplice: ["#e6c15f", "#ead7a6", "#ece6d8", "#b65c43", "#d9a08b", "#dfa15c", "#d6cdbb", "#c9785a", "#e8e0cc"],
  rioStretto: ["#df8a48", "#d9a85a", "#a94a38", "#dc9e86", "#e6c26a", "#e9e1d0", "#c66e4c", "#d2b48c"],
  casaStretta: ["#c98d86", "#b5543e", "#e1a98e", "#e6ddcc", "#d9ab63", "#cf8a6e", "#e3c99a"],
  palazzettoCanale: ["#e8b79a", "#efe9de", "#ddae9c", "#a94b3a", "#e9d29e", "#d8cfc0", "#c98a6c"],
};
export const CASA_NEUTRO = "#d8d8d8";
function cellDraw(D, p, k){
  const ground = k === "G" || k === "D" || k === "W" || k === "PG", fl = CASA_FL;
  if (p.brick){ D.bricks(D.L, 0, D.Rr, fl, p.brick); D.plasterPatches(p.patch, 2); }
  else { D.plaster(p.col, p.wear, 0, fl, ground); if (p.patch) D.plasterPatches(p.patch, 1); }
  if (ground && p.stone) D.stone(D.L, 0, D.Rr, Math.min(fl, p.stone), "#e1dbcf");
  if (ground && p.brickBase) D.bricks(D.L, 0, D.Rr, p.brickBase, "#a3573c");
  if (!ground && p.band) D.band(0, .15, p.band[0], p.band[1]);
  const fr = p.frame, fw = p.fw || .12, w = p.win;
  if (k === "G") D.win({ cx: 0, y: .85, w: (p.gwin || {}).w || .8, h: (p.gwin || {}).h || 1.1, type: (p.gwin || {}).type || "rect", grate: true, frame: fr, fw });
  if (k === "D" || k === "W"){ const d = k === "W" ? p.wdoor : p.door; if (p.fascia) D.rect(-1.3, 2.62, 2.6, .28, p.fascia);
    D.door({ cx: 0, w: d.w, h: d.h, type: d.type || "rect", col: d.col, frame: fr });
    if (k === "W"){ D.rect(-d.w / 2 - .25, 0, d.w + .5, .12, "#cfcabd"); const g = D.x.createLinearGradient(0, 0, 0, .7); g.addColorStop(0, "rgba(35,50,30,.85)"); g.addColorStop(1, "rgba(35,50,30,0)"); D.x.fillStyle = g; D.x.fillRect(-1.3, 0, 2.6, .7); } }
  if (k === "F" || k === "F2" || k === "FC" || k === "FC2"){ const s = p.shut[k === "F2" || k === "FC2" ? 1 : 0], cl = k === "FC" || k === "FC2";
    D.win({ cx: 0, y: (fl - w.h) / 2 + .05, w: w.w, h: w.h, type: w.type || "rect", frame: fr, fw, shut: s, closed: cl, dent: w.dent }); }
  if (k === "B"){
    if (p.bifora){ const y = .12, hb = 2.3; D.rect(-1.12, y - .1, 2.24, hb + .2, fr); for (const cx of [-.52, .52]) D.win({ cx, y, w: .9, h: hb, fw: 0, sill: false, shut: p.shut[0], closed: true }); D.rect(-.08, y, .16, hb, "#f3efe6"); }
    else { const b = p.bal; D.win({ cx: 0, y: .12, w: b.w, h: b.h, type: b.type || "rect", frame: fr, fw, shut: b.mull ? null : p.shut[0], mull: b.mull || "#4a3c30", sill: false }); } }
  if (k === "T"){ const t = p.top || w; D.win({ cx: 0, y: t.y || .55, w: t.w, h: t.h, type: "rect", frame: fr, fw: Math.min(fw, .12), shut: p.top ? null : p.shut[0] }); D.cornice(p.cornice[0], p.cornice[1]); }
}
let ATL = null;
/* L'intonaco si disegna grigio neutro (CASA_NEUTRO) e una seconda tela, la maschera, dice dove c'è intonaco: il gioco lo colora
   per ogni casa coi colori nei vertici (gtvenice.js), mentre cornici, persiane, pietra e mattoni restano del loro colore.
   La maschera viene dalla differenza tra due disegni identici con l'intonaco chiaro e scuro (le macchie e lo sporco restano). */
export const ATL_IDS = [...STILI_IDS, "casaSempliceMattoni"];
export function caseAtlante(){
  if (ATL) return ATL;
  const px = 64, cw = Math.ceil(CASA_BAY * px), ch = Math.ceil(CASA_FL * px), cols = 8, n = ATL_IDS.length * CELLE.length, rows = Math.ceil(n / cols);
  const c = document.createElement("canvas"); c.width = cols * cw; c.height = rows * ch; const x = c.getContext("2d");
  const mc = document.createElement("canvas"); mc.width = c.width; mc.height = c.height; const mx = mc.getContext("2d"); mx.fillStyle = "#000"; mx.fillRect(0, 0, mc.width, mc.height);
  const NV = parseInt(CASA_NEUTRO.slice(1, 3), 16), DK = 0x20, idx = {}; let i = 0;
  ATL_IDS.forEach(s => { idx[s] = {}; const p0 = CP[s], plast = !p0.brick;
    const pN = plast ? Object.assign({}, p0, { col: CASA_NEUTRO, patch: p0.patch ? "rgba(236,236,236,.5)" : null }) : p0;
    CELLE.forEach(k => { const seed = 1000 + i * 7, D = painter(CASA_BAY, rng(seed), CASA_FL, 0, px); cellDraw(D, pN, k);
      const ox = (i % cols) * cw, oy = Math.floor(i / cols) * ch; x.drawImage(D.c, ox, oy, cw, ch);
      if (plast){ const D2 = painter(CASA_BAY, rng(seed), CASA_FL, 0, px); cellDraw(D2, Object.assign({}, pN, { col: "#202020" }), k);
        const W = D.c.width, Hh = D.c.height, a = D.x.getImageData(0, 0, W, Hh).data, b = D2.x.getImageData(0, 0, W, Hh).data, out = mx.createImageData(W, Hh), o = out.data;
        for (let j = 0; j < a.length; j += 4){ const m = Math.max(0, Math.min(255, Math.round((a[j] - b[j]) / (NV - DK) * 255))); o[j] = o[j + 1] = o[j + 2] = m; o[j + 3] = 255; }
        const t = document.createElement("canvas"); t.width = W; t.height = Hh; t.getContext("2d").putImageData(out, 0, 0); mx.drawImage(t, ox, oy, cw, ch); }
      idx[s][k] = i++; }); });
  return ATL = { canvas: c, mask: mc, idx, cols, rows, cw, ch };
}
export function coppiCanvas(){ return roofMat().map.image; }
