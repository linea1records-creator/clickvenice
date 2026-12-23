// GTVenice (clickvenice.com/gtvenice): il personaggio cammina e corre sulla mappa di clickVenice
// con la telecamera alle spalle e i comandi stile GTA (levetta a sinistra, visuale a destra, Corri e Salta).
// Personaggio: gtvenice/avatar.glb (three.js dentro la mappa MapLibre come livello personalizzato).
import * as THREE from "./vendor/three.module.min.js";
import { GLTFLoader } from "./vendor/GLTFLoader.js";
import { mergeGeometries, mergeVertices } from "./vendor/BufferGeometryUtils.js";
import { MeshoptSimplifier } from "./vendor/meshopt_simplifier.js";
import { vecClip } from "./acqua-poligoni.js?v=1";
import { caseAtlante, coppiCanvas, CASA_STILE, CASA_BAY, CASA_FL, CASA_PAL, CASA_NEUTRO } from "./stili-case.js?v=3";
import { PS, personeLoad, personaMake, personaPose } from "./persone.js?v=4";

const $ = s => document.querySelector(s);
const STYLE_VECTOR = "https://tiles.openfreemap.org/styles/liberty";
const STYLE_RASTER = { version: 8, sources: { osm: { type: "raster", tileSize: 256, maxzoom: 19, attribution: "© OpenStreetMap",
  tiles: ["https://a.tile.openstreetmap.org/{z}/{x}/{y}.png", "https://b.tile.openstreetmap.org/{z}/{x}/{y}.png", "https://c.tile.openstreetmap.org/{z}/{x}/{y}.png"] } },
  layers: [{ id: "osm", type: "raster", source: "osm" }] };
const START = { lat: 45.44525, lng: 12.33516, hdg: 0 };   // darsena della Misericordia (Sacca della Misericordia): si parte sulla fondamenta più vicina, girati verso le barche
const SWIM_V = 1.9, SWIM_FAST = 3.1, SWIM_Y = .02;   // nuoto: m/s di gioco e quanto si scende in acqua
const JUMP = 4.6, GRAV = 11, SPD = 1.5;   // m/s; camminata, corsa e scatto vanno alla velocità naturale delle animazioni (rig.VW, rig.VJ, rig.VS)
const VIEWS = [{ z: 21, p: 81, chase: true }, { z: 21, p: 85, fp: true }];   // a piedi: corpo intero alle spalle come Fortnite (`chaseCam`), prima persona (occhi del personaggio, si spara)
const MAN_K = .8, BOAT_K = MAN_K, CK = MAN_K / 1.6, BRIC_H = 5.4;   // personaggio e barche alla stessa scala; CK = misure dell'arrampicata rispetto al corpo; bricole alte 5,4 m
// il personaggio un po' più grande del vero, così a zoom 21 si vede bene
const store = { get(k, d){ try{ const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; }catch(e){ return d; } }, set(k, v){ try{ localStorage.setItem(k, JSON.stringify(v)); }catch(e){} } };

// GTVenice gira dentro Naviga (index.html?modo=gtv): app.js passa la sua mappa in window.CV_GTV, con i 3D di piazze, ponti e palazzi.
// Aperto da solo (prove) crea una mappa sua.
const EMB = window.CV_GTV || null;
// Battle Royale (clickvenice.com/battle → ?modo=gtv&br=1): 100 in patana (tu + 99 NPC), 60 cofani da rubare, Bora che si stringe
const BR = { on: !!EMB && /[?&]br=1(&|$)/.test(location.search), ready: false, placed: false, npcs: [], cof: [], hold: 0 };
// Duello 1 contro 1 a Campo San Polo (duello.js, caricato da app.js solo per quella modalità): stanza, rete, regole e schermo; qui sotto solo il collegamento col gioco
const DU = EMB && window.CV_DU && window.CV_DU.on ? window.CV_DU : null, DUG = { n: null, rig: null, w: "", arms: {}, pro: 0, p0: null, muro: null, bora: null, ph: null, fx: null };
const NOST = BR.on || !!DU;   // non è la Storia: niente traghetto, salvataggi, soldi, negozi, missioni, armi per terra
const UI_CSS = `
  #blood{position:fixed;inset:0;z-index:3;pointer-events:none;opacity:0;width:100%;height:100%}
  #hurtF{position:fixed;inset:0;z-index:3;pointer-events:none;opacity:0;background:radial-gradient(ellipse at center,transparent 45%,rgba(150,0,0,.75) 100%);transition:opacity .5s}
  :root{--acc:#F2992E;--safe-t:env(safe-area-inset-top,0px);--safe-b:env(safe-area-inset-bottom,0px);--safe-l:env(safe-area-inset-left,0px);--safe-r:env(safe-area-inset-right,0px)}
  *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
  html,body{margin:0;height:100%;overflow:hidden;background:#d8e8f4;color:#fff;font:15px/1.35 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
    user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;touch-action:none;overscroll-behavior:none}
  button{font:inherit;color:inherit;cursor:pointer}
  #map{position:fixed;inset:0}
  #pad{position:fixed;inset:0;z-index:2;touch-action:none}
  .hud{position:fixed;z-index:3;pointer-events:none}
  .hud *{pointer-events:auto}
  .out{text-shadow:0 0 2px #000,0 0 2px #000,0 2px 6px rgba(0,0,0,.6)}
  #top{top:calc(10px + var(--safe-t));left:calc(150px + var(--safe-l));right:calc(10px + var(--safe-r));display:flex;align-items:center;gap:10px}
  .rb{width:46px;height:46px;border-radius:50%;border:2px solid rgba(255,255,255,.85);background:rgba(5,7,6,.55);display:grid;place-items:center;backdrop-filter:blur(4px)}
  .rb svg{width:22px;height:22px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
  #logo{font:italic 900 26px/1 Impact,"Arial Black",system-ui,sans-serif;letter-spacing:.02em;color:#fff;-webkit-text-stroke:1.5px #000;paint-order:stroke fill}
  #logo b{color:var(--acc)}
  #sp{top:calc(64px + var(--safe-t));right:calc(14px + var(--safe-r));font:italic 800 15px/1 system-ui;text-align:right}
  html.gtvBig #top, html.gtvBig #sp, html.gtvBig #perf{display:none}
  #saved{opacity:0;transition:opacity .5s;color:#7dffb0}
  #saved.on{opacity:1}
  #top{flex-direction:column;align-items:stretch;gap:6px;z-index:6}
  #gs, #gsRes{display:none!important}   /* ricerca tolta (richiesta di Pietro): la destinazione si segna toccando la mappa grande */
  #gs{display:flex;align-items:center;gap:8px;height:46px;border-radius:23px;background:rgba(5,7,6,.62);border:2px solid rgba(255,255,255,.85);padding:0 6px 0 12px;backdrop-filter:blur(4px)}
  #gs svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2.4;stroke-linecap:round;flex:none}
  #gsIn{flex:1;min-width:0;border:0;background:none;color:#fff;font:700 15px/1 system-ui;outline:none}
  #gsIn::placeholder{color:rgba(255,255,255,.7)}
  #gsIn::-webkit-search-cancel-button{display:none}
  #gsX{display:none;width:32px;height:32px;border-radius:50%;border:0;background:rgba(255,255,255,.18);color:#fff;font-size:15px}
  #gs.full #gsX{display:block}
  #gsRes{display:none;background:rgba(10,12,12,.94);border-radius:16px;overflow:hidden;max-height:52vh;overflow-y:auto;box-shadow:0 8px 24px rgba(0,0,0,.45)}
  #gsRes.on{display:block}
  #gsRes button{display:block;width:100%;text-align:left;border:0;background:none;color:#fff;padding:11px 14px;border-bottom:1px solid rgba(255,255,255,.08);font:700 14px/1.25 system-ui}
  #gsRes button small{display:block;font-weight:500;font-size:12px;opacity:.7;margin-top:2px}
  #gsRes p{margin:0;padding:12px 14px;color:#fff;opacity:.75;font:600 13px/1.3 system-ui}
  #rbar #bInfo{margin-left:auto}
  #rbar .rb{width:36px;height:36px;flex:none}
  #rbar .rb svg{width:18px;height:18px}
  #rbar .rb.txt{width:auto;height:32px;padding:0 10px;color:#fff;font:italic 800 11px/1 system-ui;text-decoration:none;letter-spacing:.03em;white-space:nowrap}
  #rbar .rbBr{display:none}
  #tpMenu{display:none;position:absolute;z-index:6;flex-direction:column;gap:6px;padding:6px;border-radius:14px;background:rgba(10,12,12,.92);box-shadow:0 6px 18px rgba(0,0,0,.5)}
  #tpMenu.on{display:flex}
  #tpMenu button{min-width:116px;height:36px;border-radius:99px;border:2px solid rgba(255,255,255,.85);background:rgba(255,255,255,.08);color:#fff;font:italic 800 12px/1 system-ui;letter-spacing:.04em}
  #bNew{-webkit-touch-callout:none;user-select:none}
  #bAud.off{border-color:rgba(255,255,255,.45);opacity:.75}
  @media (orientation:portrait){   /* in verticale: tasti tondi in alto, tasti scritti tutti su una seconda riga */
    #rbar{flex-wrap:wrap;row-gap:8px;gap:8px;padding:calc(10px + var(--safe-t)) 10px 12px}
    #rbar .rbBr{display:block;order:1;flex:0 0 100%;height:0}
    #rbar .rb.txt{order:2;flex:1 1 0;min-width:0;padding:0 4px;font-size:10.5px}
  }
  #perf{top:calc(118px + var(--safe-t));right:calc(12px + var(--safe-r));font:600 11px/1.3 system-ui;opacity:.9;text-align:right;max-width:calc(100vw - 160px)}
  #sp small{display:block;font-size:11px;opacity:.85;margin-top:3px;font-style:normal;font-weight:600;letter-spacing:.08em}
  #btns{right:calc(16px + var(--safe-r));bottom:calc(22px + var(--safe-b));display:grid;grid-template-columns:auto auto;gap:14px;align-items:end}
  .ab{width:74px;height:74px;border-radius:50%;border:3px solid rgba(255,255,255,.9);background:rgba(5,7,6,.5);font:italic 900 13px/1 system-ui;letter-spacing:.04em;
    text-transform:uppercase;display:grid;place-items:center;backdrop-filter:blur(4px);touch-action:none}
  .ab.big{width:92px;height:92px;font-size:15px}
  .ab.sm{width:58px;height:58px;font-size:11px;justify-self:center;grid-column:2}
  .ab.on{background:var(--acc);border-color:#fff;color:#1a0806}
  html.gtvDisl #trim, html.gtvDisl #lift, html.gtvDisl #assetto, html.gtvOar #fuel, html.gtvOar #trim{display:none!important}
  #rescBar{position:fixed;z-index:5;left:50%;bottom:calc(28px + var(--safe-b));transform:translateX(-50%);display:none;gap:10px}
  #rescBar button{min-height:52px;padding:0 18px;border-radius:99px;border:3px solid #fff;font:italic 900 14px/1 system-ui;letter-spacing:.04em;text-transform:uppercase;color:#fff;background:rgba(160,20,20,.85)}
  #rescBar #rescSkip{background:rgba(20,20,24,.85)}
  html.gtvPass #btns, html.gtvPass #stick, html.gtvPass #pad, html.gtvPass #bBoard{display:none!important}
  #gs.ask{box-shadow:0 0 0 3px #ffc400}
  #mis{position:fixed;z-index:4;left:50%;top:calc(178px + var(--safe-t));transform:translateX(-50%);display:none;max-width:min(88vw,420px);padding:8px 14px;border-radius:12px;background:rgba(10,10,12,.72);color:#fff;text-align:center;pointer-events:none;border-left:4px solid #ffc400}
  #mis b{display:block;font:italic 900 14px/1.2 system-ui;letter-spacing:.06em;text-transform:uppercase;color:#ffc400} #mis small{display:block;font:600 13px/1.3 system-ui;margin-top:3px}
  #misCard{position:fixed;inset:0;z-index:9;display:none;align-items:center;justify-content:center;background:rgba(0,0,0,.55)}
  #misCard>div{width:min(88vw,380px);padding:20px;border-radius:18px;background:#141518;color:#fff;border:2px solid #ffc400;font:500 14px/1.4 system-ui}
  #misCard em{font:italic 900 12px/1 system-ui;letter-spacing:.12em;color:#ffc400} #misCard b{display:block;font:italic 900 26px/1.1 system-ui;margin:6px 0 8px;text-transform:uppercase}
  #misCard .mb{display:flex;gap:10px;margin-top:14px} #misCard button{flex:1;min-height:46px;border-radius:12px;border:0;font:italic 900 15px/1 system-ui;text-transform:uppercase}
  #misGo{background:#ffc400;color:#111} #misNo{background:#2a2c31;color:#fff}
  #bShoot,#bPunch{display:none!important} html.gtvFP #bJump{display:none} html.gtvSwim #bJump,html.gtvSwim #bWpn{display:none!important}
  #bAds,#bReload{display:none;position:fixed;z-index:4;width:58px;height:58px;font-size:10px}
  #bAds{right:calc(196px + var(--safe-r));bottom:calc(110px + var(--safe-b));background:rgba(20,60,120,.55)} html.gtvFP.gtvArmed #bAds{display:grid} html.gtvAds #bAds{background:#2f7bd9}
  #bReload{right:calc(196px + var(--safe-r));bottom:calc(36px + var(--safe-b))} html.gtvArmed #bReload{display:grid} #bReload.off{opacity:.35}
  #ammo{position:fixed;z-index:3;right:calc(22px + var(--safe-r));bottom:calc(300px + var(--safe-b));display:none;color:#fff;font:italic 900 34px/1 system-ui;text-shadow:0 2px 4px #000;pointer-events:none}
  #ammo span{font-size:16px;opacity:.8;margin-left:4px} #ammo.low b{color:#ff5a4a} html.gtvArmed #ammo{display:block}
  html.gtvBoat #ammo, html.gtvBoat #bAds, html.gtvBoat #bReload, html.gtvPass #ammo, html.gtvPass #bAds, html.gtvPass #bReload{display:none!important}
  html.gtvAds #xhair{display:none!important}
  /* cecchino di tropss: tasto per cambiare arma, cannocchiale a schermo e barra dello zoom */
  #bWpn{display:none;position:fixed;z-index:4;right:calc(196px + var(--safe-r));bottom:calc(184px + var(--safe-b));width:58px;height:58px;font-size:9px;line-height:1.05;background:rgba(70,80,40,.6)}
  html.gtvSnipOwn.gtvArmed #bWpn{display:grid} html.gtvSnip #bWpn{background:#5b6b2e}
  html.gtvBoat #bWpn, html.gtvPass #bWpn, html.gtvCar #bWpn{display:none!important}
  html.gtvSnip #bReload{display:none!important}
  #scope{position:fixed;inset:0;z-index:3;display:none;pointer-events:none} html.gtvScope #scope{display:block} html.gtvScope #xhair{display:none!important}
  #scope svg{position:absolute;inset:0;width:100%;height:100%}
  #snZ{position:fixed;z-index:5;right:calc(18px + var(--safe-r));top:22%;height:46%;width:46px;display:none;flex-direction:column;align-items:center;gap:6px;color:#e9f0c8;font:900 12px/1 system-ui;text-shadow:0 1px 2px #000;touch-action:none}
  html.gtvScope #snZ{display:flex}
  #snZ button{width:40px;height:40px;border-radius:50%;border:2px solid rgba(233,240,200,.85);background:rgba(0,0,0,.45);color:#e9f0c8;font:900 22px/1 system-ui;padding:0}
  #snTrack{position:relative;flex:1;width:10px;border-radius:5px;background:rgba(233,240,200,.25);border:1px solid rgba(233,240,200,.6)}
  #snThumb{position:absolute;left:50%;width:30px;height:16px;margin:-8px 0 0 -15px;border-radius:8px;background:#c8d66a;box-shadow:0 1px 4px #000}
  #hitm{position:fixed;z-index:3;left:50%;top:45%;width:26px;height:26px;margin:-13px 0 0 -13px;display:none;pointer-events:none}
  #hitm.on{display:block} #hitm i{position:absolute;left:12px;width:2px;height:8px;background:#fff;box-shadow:0 0 2px #000}
  #hitm i:nth-child(1){top:0;transform:rotate(45deg);transform-origin:1px 13px} #hitm i:nth-child(2){top:0;transform:rotate(135deg);transform-origin:1px 13px}
  #hitm i:nth-child(3){top:0;transform:rotate(225deg);transform-origin:1px 13px} #hitm i:nth-child(4){top:0;transform:rotate(315deg);transform-origin:1px 13px}
  #hitm.kill i{background:#ff3b30}
  #xhair{position:fixed;z-index:3;left:50%;top:42%;width:34px;height:34px;margin:-17px 0 0 -17px;display:none;pointer-events:none}
  #xhair i{position:absolute;background:#fff;box-shadow:0 0 2px #000,0 0 1px #000}
  #xhair i:nth-child(1){left:16px;top:0;width:2px;height:11px} #xhair i:nth-child(2){left:16px;bottom:0;width:2px;height:11px}
  #xhair i:nth-child(3){top:16px;left:0;height:2px;width:11px} #xhair i:nth-child(4){top:16px;right:0;height:2px;width:11px}
  #xhair b{position:absolute;left:15px;top:15px;width:4px;height:4px;border-radius:50%;background:#fff;box-shadow:0 0 2px #000}
  #xhair.hit i{background:#ff3b30} #xhair.hit{transform:scale(1.25)}
  html.gtvFP #xhair{display:block}
  /* mirino come Fortnite: quattro archi attorno al centro, sempre al centro dello schermo nella visuale alle spalle */
  html.gtvTP #xhair{display:block} #xhair{width:40px;height:40px;margin:-20px 0 0 -20px;transition:transform .08s}
  #xhair svg{position:absolute;inset:0;width:100%;height:100%;fill:none;stroke:#fff;stroke-width:2.6;stroke-linecap:round;filter:drop-shadow(0 0 1.5px rgba(0,0,0,.85))}
  #xhair b{left:18.5px;top:18.5px;width:3px;height:3px;opacity:.9} #xhair.hit svg{stroke:#ff3b30}
  html.gtvTP.gtvAimTP #xhair{transform:scale(.72)} html.gtvAimTP #bAds{background:rgba(255,255,255,.85)} html.gtvAimTP #bAds svg{fill:#111;stroke:#111}
  #fpGun{position:fixed;z-index:2;right:12%;bottom:-6px;width:min(46vw,260px);display:none;pointer-events:none;transform-origin:70% 100%;transition:transform .09s ease-out}
  html.gtvFP.gtvArmed #fpGun{display:none}
  #fpGun.kick{transform:translateY(16px) rotate(-7deg);transition:none}
  #fpFlash{position:absolute;left:4%;top:-2%;width:34%;opacity:0} #fpGun.kick #fpFlash{opacity:1}
  html.gtvFP #bPunch{grid-column:1}
  #bGun{position:fixed;z-index:4;left:50%;bottom:calc(215px + var(--safe-b));transform:translateX(-50%);display:none;align-items:center;gap:10px;min-height:52px;padding:0 22px 0 8px;border-radius:99px;border:3px solid #fff;background:#1c2b55;color:#fff;font:italic 900 16px/1 system-ui;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap;box-shadow:0 6px 18px rgba(0,0,0,.4);touch-action:none}
  #bGun i{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.22);display:grid;place-items:center}
  #bGun svg{width:22px;height:22px;stroke:#fff;fill:none;stroke-width:2;stroke-linejoin:round}
  #schei{position:fixed;z-index:4;top:calc(64px + var(--safe-t));right:calc(104px + var(--safe-r));display:flex;align-items:center;gap:5px;padding:5px 10px 5px 6px;border-radius:99px;background:rgba(5,7,6,.55);color:#ffd54a;font:italic 900 15px/1 system-ui;backdrop-filter:blur(4px)}
  #schei svg{width:18px;height:18px;stroke:#ffd54a;fill:rgba(255,213,74,.18);stroke-width:1.8;stroke-linecap:round}
  #schei small{font:700 9px/1 system-ui;letter-spacing:.08em;color:#fff;opacity:.8;text-transform:uppercase}
  #schei.pop{animation:scheiPop .5s}
  @keyframes scheiPop{40%{transform:scale(1.25)}}
  .scheiFly{position:absolute;right:8px;top:100%;color:#7CFC9a;font:italic 900 16px/1 system-ui;text-shadow:0 1px 3px #000;animation:scheiFly 1.6s forwards;pointer-events:none}
  .scheiFly.neg{color:#ff6b6b}
  @keyframes scheiFly{from{opacity:1;transform:translateY(0)}to{opacity:0;transform:translateY(26px)}}
  #bLoot{position:fixed;z-index:4;left:50%;bottom:calc(215px + var(--safe-b));transform:translateX(-50%);display:none;align-items:center;gap:10px;min-height:52px;padding:0 22px 0 8px;border-radius:99px;border:3px solid #fff;background:#c99a06;color:#fff;font:italic 900 16px/1 system-ui;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap;box-shadow:0 6px 18px rgba(0,0,0,.4);touch-action:none}
  #bLoot i{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.22);display:grid;place-items:center}
  #bLoot svg{width:22px;height:22px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
  #fuel{position:fixed;z-index:4;top:calc(98px + var(--safe-t));right:calc(104px + var(--safe-r));display:none;align-items:center;gap:6px;padding:4px 9px 4px 6px;border-radius:99px;background:rgba(5,7,6,.55);color:#fff;font:italic 800 12px/1 system-ui}
  html.gtvBoat #fuel{display:flex}
  #limP{position:fixed;z-index:4;top:calc(136px + var(--safe-t));right:calc(104px + var(--safe-r));width:46px;height:46px;border-radius:50%;border:5px solid #d5121b;background:#fff;color:#111;display:none;place-items:center;font:900 16px/1 system-ui;pointer-events:none;box-sizing:border-box}
  #limP.su{animation:limP .5s steps(2) infinite} @keyframes limP{50%{background:#d5121b;color:#fff}}
  #ricP{position:fixed;z-index:4;top:calc(14px + var(--safe-t));left:50%;transform:translateX(-50%);display:none;align-items:center;gap:7px;padding:7px 13px 7px 9px;border-radius:99px;background:rgba(5,7,6,.7);color:#fff;font:italic 900 14px/1 system-ui;text-transform:uppercase;pointer-events:none}
  #ricP i{width:13px;height:13px;border-radius:50%;animation:ricP .34s steps(2) infinite} @keyframes ricP{0%{background:#d5121b}50%{background:#2a6bff}} #ricP.perso{opacity:.55}
  #fuel svg{width:16px;height:16px;stroke:#fff;fill:none;stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round}
  #fuelG{width:54px;height:7px;border-radius:4px;background:rgba(255,255,255,.2);overflow:hidden;display:block}
  #fuelBar{display:block;height:100%;width:100%;background:#12A361;transition:width .4s}
  #fuel.low{animation:fuelLow 1s infinite}
  @keyframes fuelLow{50%{background:rgba(160,20,20,.7)}}
  #bTalk{position:fixed;z-index:4;left:50%;bottom:calc(150px + var(--safe-b));transform:translateX(-50%);display:none;align-items:center;gap:10px;min-height:52px;padding:0 22px 0 8px;border-radius:99px;border:3px solid #fff;background:#0f3b5c;color:#fff;font:italic 900 15px/1 system-ui;letter-spacing:.03em;text-transform:uppercase;white-space:nowrap;box-shadow:0 6px 18px rgba(0,0,0,.4);touch-action:none}
  #bTalk i{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.22);display:grid;place-items:center}
  #bTalk svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linejoin:round}
  #shop{position:fixed;inset:0;z-index:20;display:none;align-items:flex-end;justify-content:center;background:rgba(0,0,0,.45)}
  #shop .shBox{width:min(560px,100%);max-height:86vh;display:flex;flex-direction:column;background:#101214;color:#fff;border-radius:18px 18px 0 0;padding:14px 14px calc(14px + var(--safe-b));font:14px/1.35 system-ui}
  .shHead{display:flex;align-items:flex-start;justify-content:space-between;gap:10px}
  .shHead b{display:block;font:italic 900 20px/1.1 system-ui}.shHead small{display:block;opacity:.7;margin-top:3px}
  #shopX{border:0;background:rgba(255,255,255,.12);color:#fff;width:34px;height:34px;border-radius:50%;font-size:16px}
  #shopTabs{display:flex;gap:6px;margin:12px 0 8px;flex-wrap:wrap}
  #shopTabs button{border:1px solid rgba(255,255,255,.25);background:none;color:#fff;border-radius:99px;padding:7px 12px;font:700 13px system-ui}
  #shopTabs button.on{background:#fff;color:#111}
  #shopB{overflow:auto;-webkit-overflow-scrolling:touch}
  .shNote{opacity:.7;font-size:12px;margin:4px 2px 8px}.shMine{background:rgba(255,213,74,.12);border-radius:10px;padding:8px 10px;margin-bottom:6px;font-size:13px}
  .shRow{display:flex;align-items:center;gap:10px;padding:9px 4px;border-bottom:1px solid rgba(255,255,255,.08)}
  .shN{flex:1;min-width:0}.shN b{display:block}.shN small{opacity:.7}
  .shSp{display:flex;flex-direction:column;align-items:flex-end;font-size:11px;opacity:.85;white-space:nowrap}.shSp b{font-size:12px}
  .shBuy{border:0;border-radius:99px;background:#ffd54a;color:#111;font:italic 900 13px system-ui;padding:9px 12px;white-space:nowrap}
  .shBuy:disabled{opacity:.35}
  .shCol{display:flex;gap:6px;margin-top:6px}.shCol i{width:20px;height:20px;border-radius:50%;border:3px solid;display:block}.shCol i.on{outline:2px solid #fff}
  .shopMk{width:16px;height:16px;cursor:pointer;padding:6px;margin:-6px}   /* solo il pallino, centrato sul punto (6 px di bordo invisibile per toccarlo) */
  .shopMk span{display:none}
  .homeMk b{background:#fff!important}
  #lvl{font:italic 900 10px/1 system-ui;margin-left:4px;padding:3px 6px;border-radius:99px;background:#111;color:#ffc400;letter-spacing:.04em}
  .pumpMk b{background:#12A361!important}
  .tabMk{width:13px;height:13px} .tabMk b{width:13px;height:13px;border-radius:3px;background:#103a8c;border:1.5px solid #fff;color:#fff;font:900 9px/10px system-ui;text-align:center}
  .shopMk b{display:block;width:16px;height:16px;border-radius:50%;background:#ffc400;border:2px solid #111;box-sizing:border-box;font-size:0;color:transparent;box-shadow:0 1px 3px rgba(0,0,0,.6)}   /* cantieri gialli, distributori verdi, casa bianca */
  #bBoard{position:fixed;z-index:4;left:50%;bottom:calc(150px + var(--safe-b));transform:translateX(-50%);display:none;align-items:center;gap:10px;min-height:52px;padding:0 22px 0 8px;
    border-radius:99px;border:3px solid #fff;background:#12A361;color:#fff;font:italic 900 16px/1 system-ui;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap;box-shadow:0 6px 18px rgba(0,0,0,.4);touch-action:none}
  #bBoard i{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.22);display:grid;place-items:center;font-style:normal}
  #bBoard svg{width:22px;height:22px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
  #bBoard.off{background:#c0392b}
  #trim{position:fixed;z-index:4;right:calc(18px + var(--safe-r));bottom:calc(30px + var(--safe-b));display:none;flex-direction:column;align-items:stretch;width:52px;border-radius:26px;border:2px solid rgba(255,255,255,.9);background:rgba(5,7,6,.55);backdrop-filter:blur(4px);overflow:hidden}
  html.gtvBoat #trim{display:flex}
  #camB{position:fixed;z-index:4;right:calc(21px + var(--safe-r));bottom:calc(200px + var(--safe-b));width:46px;height:46px;display:none}
  #sirB{position:fixed;z-index:4;right:calc(77px + var(--safe-r));bottom:calc(200px + var(--safe-b));width:46px;height:46px;display:none;place-items:center} #sirB.on{background:#1d4ed8;border-color:#fff;animation:sirB .68s steps(2) infinite} @keyframes sirB{50%{background:#0b1f5c}}
  html.gtvBig #sirB{display:none!important}
  html.gtvBoat #camB{display:grid;place-items:center} #camB.on{background:#12A361;border-color:#fff} html.gtvBR #camB{bottom:calc(200px + var(--safe-b))}
  html.gtvBoat #bTalk{bottom:calc(220px + var(--safe-b));background:#2f6b5a}
  #bTalk.pump,html.gtvBoat #bTalk.pump{background:#d9822b}
  #shop .shH{margin:14px 4px 4px;font:800 11px/1.2 system-ui;letter-spacing:.08em;color:#8aa;opacity:.9}
  html.gtvBoat #btns{display:none}
  html.gtvCar #btns, html.gtvCar #ammo, html.gtvCar #bAds, html.gtvCar #bReload{display:none!important}
  #trim .tb{height:40px;border:0;background:none;color:#fff;font:900 24px/1 system-ui;touch-action:none;padding:0}
  #trim .tb:active{background:rgba(255,255,255,.18)}
  #trimL{font:italic 900 9px/1.1 system-ui;letter-spacing:.06em;text-align:center;color:#fff;padding:3px 0;border-top:1px solid rgba(255,255,255,.35);border-bottom:1px solid rgba(255,255,255,.35);background:linear-gradient(0deg,rgba(18,163,97,.55) var(--tp,0%),transparent var(--tp,0%))}
  #trimL b{display:block;font-size:17px;font-style:normal}
  #lift{position:fixed;z-index:4;right:calc(80px + var(--safe-r));bottom:calc(30px + var(--safe-b));display:none;flex-direction:column;align-items:stretch;width:52px;border-radius:26px;border:2px solid rgba(255,255,255,.9);background:rgba(5,7,6,.55);backdrop-filter:blur(4px);overflow:hidden}
  html.gtvBoat.gtvLift #lift{display:flex} html.gtvOar #lift{display:none!important}
  #lift .tb{height:40px;border:0;background:none;color:#fff;font:900 24px/1 system-ui;touch-action:none;padding:0}
  #lift .tb:active{background:rgba(255,255,255,.18)}
  #liftL{font:italic 900 9px/1.1 system-ui;letter-spacing:.06em;text-align:center;color:#fff;padding:3px 0;border-top:1px solid rgba(255,255,255,.35);border-bottom:1px solid rgba(255,255,255,.35);background:linear-gradient(0deg,rgba(42,143,216,.6) var(--lp,0%),transparent var(--lp,0%))}
  #liftL b{display:block;font-size:17px;font-style:normal} #lift.cav #liftL{background:linear-gradient(0deg,rgba(226,58,42,.7) var(--lp,0%),transparent var(--lp,0%))}
  #radio{position:fixed;z-index:4;left:10px;top:calc(138px + var(--safe-t));display:none;align-items:center;gap:7px;max-width:58vw;padding:5px 12px 5px 6px;border-radius:14px;border:2px solid rgba(255,255,255,.85);background:rgba(12,14,18,.78);color:#fff;text-align:left}
  #radio i{flex:none;width:26px;height:26px;border-radius:50%;background:#e8336b;display:grid;place-items:center}#radio.off i{background:#555}
  #radio i svg{width:16px;height:16px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
  #radio span{display:flex;flex-direction:column;min-width:0}#radio b{font:italic 900 12px/1.1 system-ui;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  #radio small{font:600 10px/1.2 system-ui;opacity:.8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  #radioBig{position:fixed;z-index:5;left:50%;top:44%;transform:translateX(-50%);display:none;text-align:center;pointer-events:none;color:#fff;text-shadow:0 2px 0 #000,0 0 14px rgba(0,0,0,.7)}
  #radioBig b{display:block;font:italic 900 30px/1 system-ui;letter-spacing:.02em;text-transform:uppercase;color:#ffd54a}#radioBig small{display:block;margin-top:6px;font:700 14px/1.2 system-ui}
  #radioBig.go{animation:rbIn .25s ease-out}@keyframes rbIn{from{opacity:0;transform:translateX(-50%) scale(1.25)}to{opacity:1;transform:translateX(-50%) scale(1)}}
  #cruise{position:fixed;z-index:4;left:50%;top:calc(150px + var(--safe-t));transform:translateX(-50%);display:none;padding:5px 10px;border-radius:12px;background:rgba(18,163,97,.9);color:#fff;font:italic 900 10px/1 system-ui;white-space:nowrap;letter-spacing:.06em;pointer-events:none}
  #cruise.on{display:block}
  #assetto{position:fixed;z-index:4;right:calc(18px + var(--safe-r));bottom:calc(150px + var(--safe-b));opacity:0;transition:opacity .25s;pointer-events:none;
    font:italic 900 10px/1 system-ui;letter-spacing:.08em;color:#fff;border-radius:8px;padding:5px 8px;text-transform:uppercase;white-space:nowrap;background:#12A361}
  #assetto.on{opacity:1} #assetto.ing{background:#e07b16} #assetto.pla{background:#2f7bd9} #assetto.ass{background:#12A361} #assetto.fg{background:#d6312b}
  html:not(.gtvBoat) #assetto, html.gtvOar #assetto{display:none}
  #cam{position:absolute;right:0;top:-62px;width:46px;height:46px}
  #stick{position:fixed;z-index:3;width:128px;height:128px;margin:-64px 0 0 -64px;border-radius:50%;border:3px solid rgba(255,255,255,.75);background:rgba(5,7,6,.25);
    display:none;pointer-events:none}
  #stick i{position:absolute;left:50%;top:50%;width:54px;height:54px;margin:-27px 0 0 -27px;border-radius:50%;background:rgba(255,255,255,.85);box-shadow:0 2px 8px rgba(0,0,0,.4)}
  #hint{left:50%;top:calc(170px + var(--safe-t));transform:translateX(-50%);text-align:center;font-weight:700;font-size:14px;transition:opacity .6s;max-width:86vw}
  #load{position:fixed;inset:0;z-index:9;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:12px;padding:24px 24px calc(30px + env(safe-area-inset-bottom,0px));text-align:center;
    background:linear-gradient(to bottom,rgba(26,6,5,0) 38%,rgba(26,6,5,.85) 56%,#1a0605 64%),url(gtvenice/menu-v.webp) top center/100% auto no-repeat,radial-gradient(120% 60% at 50% 100%,#4a1410,#120403 70%);background-color:#120403}
  @media (orientation:landscape){#load{justify-content:center;align-items:flex-end;padding:24px max(6vw,32px) 24px 24px;
    background:linear-gradient(to right,rgba(26,6,5,0) 40%,rgba(30,6,5,.8) 58%,#22070a 66%),url(gtvenice/menu-h.webp) left center/auto 100% no-repeat,radial-gradient(90% 120% at 100% 30%,#6a1214,#160404 70%);background-color:#160404}
    #load>*{width:min(360px,38vw)} #load #bar{width:min(240px,30vw)} #load #go{width:auto}}
  #load h1{margin:0;font:italic 900 clamp(48px,14vw,76px)/1 "Arial Black",Impact,system-ui,sans-serif;letter-spacing:-.01em;color:#fff;-webkit-text-stroke:3px #6b0d0b;paint-order:stroke fill;filter:drop-shadow(0 3px 10px rgba(0,0,0,.55))}
  #load h1 b{background:linear-gradient(#ffe08a,#f6b331 70%,#e8932a);-webkit-background-clip:text;background-clip:text;color:transparent}
  #load p{margin:0;color:#f1e4dc;font-size:17px;font-weight:600;max-width:340px;text-shadow:0 1px 3px #000}
  #load #cred{border:0;background:none;color:#f1e4dc;font:800 17px/1 system-ui;letter-spacing:.04em;padding:10px 18px;text-shadow:0 1px 3px #000}
  #load small{display:none;background:rgba(0,0,0,.45);border-radius:12px;padding:10px 12px} #load.cred small{display:block}
  #bar{width:240px;height:8px;border-radius:9px;background:rgba(255,255,255,.18);overflow:hidden}
  #bar i{display:block;height:100%;width:0;background:var(--acc);transition:width .2s}
  #go{min-width:min(250px,70vw);min-height:58px;padding:0 34px;border-radius:99px;border:0;background:linear-gradient(#ffd866,#f5b93a);color:#5a1d0a;font:800 22px/1 system-ui;letter-spacing:.04em;box-shadow:0 0 26px rgba(255,196,70,.55),0 4px 0 #b7791f;display:none}
  #load small,#info small{color:#bfa79a;font-size:12px;max-width:340px}
  #load a,#info a{color:#ffd59a}
  #info{position:fixed;inset:0;z-index:8;background:rgba(5,7,6,.82);display:none;align-items:center;justify-content:center;padding:20px}
  #info>div{background:#150a08;border:1px solid #4A1410;border-radius:18px;padding:18px 20px;max-width:380px;width:100%}
  #info h2{margin:0 0 10px;font:italic 900 22px/1 system-ui}
  #info ul{margin:0 0 12px;padding-left:18px;line-height:1.6}
  #info button{margin-top:14px;width:100%;min-height:46px;border-radius:12px;border:0;background:var(--acc);color:#1a0806;font-weight:800}
  #radar{position:fixed;z-index:5;left:calc(12px + var(--safe-l));top:calc(10px + var(--safe-t));width:122px;height:122px;border-radius:50%;overflow:hidden;
    border:3px solid rgba(255,255,255,.9);box-shadow:0 4px 14px rgba(0,0,0,.45);background:#3d4148;transition:all .25s}
  #radar.big{left:0;right:0;top:0;bottom:0;width:auto;height:auto;border-radius:0;border:0}
  #rmap{position:absolute;inset:0;display:none}
  #radar.big #rmap{display:block}
  #rcv{position:absolute;inset:0;width:100%;height:100%}
  #radar.big #rcv{display:none}
  #rtap{position:absolute;inset:0;z-index:2;cursor:pointer}
  #radar.big #rtap{display:none}
  #rnorth{position:absolute;inset:0;z-index:3;pointer-events:none}
  #rnorth b{position:absolute;left:50%;top:3px;margin-left:-8px;width:16px;height:16px;border-radius:50%;background:#fff;color:#111;font:800 10px/16px system-ui;text-align:center}
  #radar.big #rnorth{display:none}
  .me svg{width:22px;height:22px;fill:#fff;stroke:#111;stroke-width:1.6;stroke-linejoin:round;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}
  .wp svg{width:26px;height:26px;fill:#c13cff;stroke:#fff;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
  #rbar{display:none;position:absolute;z-index:4;left:0;right:0;top:0;padding:calc(12px + var(--safe-t)) 14px 14px;background:linear-gradient(rgba(0,0,0,.65),transparent);align-items:center;gap:10px}
  #radar.big #rbar{display:flex}
  #rbar p{margin:0;flex:1;font-weight:700;font-size:14px}
  #wpbox{position:fixed;z-index:4;left:calc(12px + var(--safe-l));top:calc(142px + var(--safe-t));max-width:calc(100vw - 24px);display:none;align-items:center;gap:8px;background:rgba(5,7,6,.6);border-radius:99px;padding:6px 6px 6px 12px;font:italic 800 15px/1 system-ui}
  #wpbox i{width:12px;height:12px;border-radius:3px;background:#c13cff}
  #rwpx{width:32px;height:32px;border-radius:50%;border:0;background:rgba(255,255,255,.18);font-size:16px;line-height:1}
  .maplibregl-ctrl-attrib{font-size:10px}
  .maplibregl-ctrl-bottom-left,.maplibregl-ctrl-bottom-right{z-index:4}

  /* ---------- comandi come Fortnite (richiesta di Pietro, dallo screenshot) ---------- */
  #stick{width:96px;height:96px;margin:-48px 0 0 -48px;border-width:2px;background:rgba(5,7,6,.18)}
  #stick i{width:40px;height:40px;margin:-20px 0 0 -20px;background:rgba(255,255,255,.7)}
  #btns{position:fixed;right:0;bottom:0;width:0;height:0;display:block}
  .ab.ic{display:grid;place-items:center;padding:0;border:2px solid rgba(255,255,255,.55);background:rgba(5,7,6,.42);color:#fff}
  .ab.ic svg{width:54%;height:54%;fill:#fff;stroke:#fff;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
  .ab.ic.on{background:rgba(255,255,255,.85)} .ab.ic.on svg{fill:#111;stroke:#111}
  #bJump{position:absolute;right:calc(22px + var(--safe-r));bottom:calc(24px + var(--safe-b));width:86px;height:86px}
  #bRun{position:absolute;right:calc(124px + var(--safe-r));bottom:calc(34px + var(--safe-b));width:62px;height:62px}
  #cam{position:absolute;right:calc(34px + var(--safe-r));bottom:calc(128px + var(--safe-b));top:auto;width:46px;height:46px}
  #cam{display:none!important}   /* tasto visuale tolto (richiesta di Pietro): la prima persona arriva col tasto Mira */
  #bAds{right:calc(26px + var(--safe-r));bottom:calc(122px + var(--safe-b));width:60px;height:60px;background:rgba(5,7,6,.42)} html.gtvArmed #bAds{display:grid}
  html.gtvAds #bAds{background:rgba(255,255,255,.85)} html.gtvAds #bAds svg{fill:#111;stroke:#111}
  #bReload{right:calc(200px + var(--safe-r));bottom:calc(30px + var(--safe-b));width:50px;height:50px}
  #bWpn{display:none!important}
  #bSk{position:absolute;right:calc(30px + var(--safe-r));bottom:calc(192px + var(--safe-b));width:52px;height:52px} html:not(.gtvSkOk) #bSk{display:none}
  /* scelta delle armi: riquadri in basso al centro, come l'inventario di Fortnite */
  #wbar{left:50%;bottom:calc(14px + var(--safe-b));transform:translateX(-50%);display:none;gap:6px;pointer-events:auto}
  html.gtvHasGun #wbar{display:flex}
  html.gtvBoat #wbar, html.gtvCar #wbar, html.gtvPass #wbar, html.gtvBig #wbar{display:none!important}
  html.gtvDrv:not(.gtvBig) #wbar{display:flex!important;left:calc(50% - 96px)} html.gtvDrv #wbar .ws:not(.sel){display:none} html.gtvDrv .ws{width:56px!important;height:50px!important}
  .ws{width:56px;height:56px;border-radius:8px;border:2px solid rgba(255,255,255,.35);background:rgba(10,14,22,.58);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:0;color:#fff;touch-action:none}
  .ws svg{width:30px;height:24px;fill:#e8edf5;stroke:#e8edf5;stroke-width:1.1;stroke-linejoin:round}
  .ws[data-w="pugni"] svg{fill:none;stroke-width:1.6;stroke-linecap:round}
  .ws small{font:italic 900 8px/1 system-ui;letter-spacing:.06em;opacity:.85}
  .ws.sel{border-color:#fff;background:linear-gradient(#2f6fd6,#1b3f86);transform:translateY(-4px);box-shadow:0 4px 12px rgba(0,0,0,.45)}
  .ws.no{display:none}
  html.gtvMany #wbar{gap:3px} html.gtvMany .ws{width:40px;height:46px} html.gtvMany .ws svg{width:26px;height:20px} html.gtvMany .ws small{font-size:6.5px;letter-spacing:0}
  html.gtvMelee #ammo, html.gtvMelee #bReload, html.gtvMelee #bAds{display:none!important}
  .dnum{position:fixed;left:0;top:0;z-index:4;pointer-events:none;color:#fff;font:italic 900 24px/1 system-ui;-webkit-text-stroke:4px rgba(0,0,0,.75);paint-order:stroke fill;will-change:transform} .dnum.head{color:#ffd83a;font-size:29px}
  #ammo{right:auto;left:calc(50% + var(--wb,180px) / 2 + 12px);bottom:calc(20px + var(--safe-b));font-size:26px} html.gtvMany #ammo{left:calc(50% + var(--wb,180px) / 2 - 76px);bottom:calc(68px + var(--safe-b));font-size:22px}
  html.gtvDrv:not(.gtvBig) #ammo{display:block!important;left:calc(50% - 60px)!important;bottom:calc(22px + var(--safe-b))!important;font-size:22px}
  /* mappa rettangolare (più lontana), angoli tondi */
  #radar{width:172px;height:118px;border-radius:12px;border:2px solid rgba(255,255,255,.85)}
  #rcv{inset:auto;left:0;top:50%;width:100%;height:auto;aspect-ratio:1;transform:translateY(-50%)}
  #wpbox{top:calc(138px + var(--safe-t))}
  /* Sali a bordo / Scendi / Ruba i soldi a destra (richiesta di Pietro): a piedi a sinistra di Mira e sopra Salta, in barca a sinistra di trim e lift */
  #bBoard, #bLoot{left:auto;transform:none;right:calc(96px + var(--safe-r));min-height:46px;padding:0 16px 0 6px;font-size:13px;gap:8px}
  #bBoard i, #bLoot i{width:32px;height:32px}
  #bBoard{bottom:calc(116px + var(--safe-b))} #bLoot{bottom:calc(172px + var(--safe-b))}
  html.gtvBoat #bBoard, html.gtvCar #bBoard{right:calc(146px + var(--safe-r));bottom:calc(30px + var(--safe-b))}
  html.gtvBoat #bLoot, html.gtvCar #bLoot{right:calc(146px + var(--safe-r));bottom:calc(86px + var(--safe-b))}
  @media (orientation:portrait){
    #radar{width:150px;height:100px} #wpbox{top:calc(120px + var(--safe-t))}
    #wbar{left:calc(12px + var(--safe-l));transform:none} #ammo{left:calc(14px + var(--safe-l));bottom:calc(86px + var(--safe-b))}
    #bReload{right:calc(200px + var(--safe-r));bottom:calc(112px + var(--safe-b))}
  }
  html.gtvPon #bTalk{bottom:calc(20px + var(--safe-b))}
  .biG{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}.biR{display:flex;justify-content:space-between;gap:10px;padding:5px 2px;border-bottom:1px solid rgba(255,255,255,.08);font-size:13px}.biR span{opacity:.7}.biR b{text-align:right}
  .biSw{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:52px;margin-top:10px;padding:0 12px;border:0;border-radius:12px;background:rgba(255,255,255,.08);color:#fff;font:700 14px/1.25 system-ui;text-align:left}.biSw small{display:block;font-weight:500;opacity:.7}
  .biSw i{flex:none;width:46px;height:28px;border-radius:99px;background:#565c62;position:relative;transition:background .15s}.biSw i::after{content:"";position:absolute;left:3px;top:3px;width:22px;height:22px;border-radius:50%;background:#fff;transition:transform .15s}.biSw.on i{background:#12a361}.biSw.on i::after{transform:translateX(18px)}
  .shBuy.off{background:rgba(255,255,255,.16);color:#fff} @media (max-width:420px){ .biG{grid-template-columns:1fr} }
  #txP{display:none;position:fixed;z-index:9;left:50%;top:calc(8px + var(--safe-t,0px));transform:translateX(-50%);width:min(460px,calc(100vw - 20px));max-height:calc(100% - 16px);flex-direction:column;border-radius:16px;overflow:hidden;background:#101214;color:#fff;box-shadow:0 10px 30px rgba(0,0,0,.6);font:500 15px/1.3 system-ui}
  #txP.on{display:flex} #txP .th{display:flex;align-items:center;gap:10px;padding:6px 6px 6px 12px} #txP .th i{flex:none;background:#ffc400;color:#111;font:900 13px/1 system-ui;font-style:normal;padding:6px 8px;border-radius:7px} #txP .th b{flex:1;min-width:0;font:800 17px/1.2 system-ui} #txP .th button{flex:none;width:44px;height:44px;border:0;border-radius:50%;background:rgba(255,255,255,.1);color:#fff;font-size:16px}
  #txP form{padding:0 12px 10px} #txP input{width:100%;box-sizing:border-box;height:46px;border:0;border-radius:12px;padding:0 14px;background:#fff;color:#111;font:600 17px system-ui}
  #txP .tr{min-height:0;max-height:260px;overflow-y:auto;touch-action:pan-y} #txP .tr button{display:block;width:100%;min-height:48px;padding:8px 16px;border:0;border-top:1px solid rgba(255,255,255,.1);background:none;color:#fff;text-align:left;font:500 15px/1.25 system-ui} #txP .tr small{display:block;opacity:.7;font-size:12.5px} #txP .tr p,#txP .tp,#txP .tm{margin:0;padding:6px 16px 14px} #txP .tp{font-size:17px} #txP .tm{color:#ffb4a8;padding-top:0}
  #txP .tb2{display:flex;gap:10px;padding:0 12px 12px} #txP .tb2 button{flex:1;min-height:48px;border:0;border-radius:12px;background:rgba(255,255,255,.14);color:#fff;font:800 15px system-ui} #txP .tb2 .ok{background:#ffc400;color:#111} #txP .tb2 .ok:disabled{opacity:.35}
  #ponP{display:none;position:fixed;z-index:8;left:50%;top:50%;transform:translate(-50%,-50%);width:min(660px,calc(100vw - 20px - var(--safe-l) - var(--safe-r)));height:min(520px,calc(100% - 20px));border-radius:16px;overflow:hidden;background:#f4f5f3;color:#15181b;box-shadow:0 12px 40px rgba(0,0,0,.6);grid-template:auto minmax(0,1fr)/auto minmax(0,1fr);font:700 15px/1.2 system-ui;touch-action:none}
  #ponP.on{display:grid}
  #ponP header{grid-column:1/3;display:flex;align-items:center;gap:8px;background:#f2c22e;padding:6px 6px 6px 14px;min-height:44px}
  #ponP header b{font:900 18px/1.1 system-ui} #ponP header span{margin-left:auto;font:600 12px/1.2 system-ui;text-align:right}
  #ponP header button{flex:none;width:44px;height:44px;border:0;border-radius:50%;background:rgba(0,0,0,.12);font:800 17px/1 system-ui;color:#15181b}
  #ponP i{flex:none;display:inline-grid;place-items:center;min-width:22px;height:22px;border-radius:5px;background:#15181b;color:#f2c22e;font:900 13px/1 system-ui;font-style:normal}
  #ponP .pl{display:grid;grid-template-columns:62px 62px;align-content:start;gap:8px;padding:10px;overflow-y:auto;touch-action:pan-y;background:#dfe3e4}
  #ponP .pl button{height:46px;border:2px solid rgba(0,0,0,.28);border-radius:10px;font:900 19px/1 system-ui;padding:0}
  #ponP .pl .ex{grid-column:1/-1;height:44px;margin-top:4px;background:#fff;color:#15181b;font-size:15px}
  #ponP .pl button.on{outline:3px solid #15181b;outline-offset:1px}
  #ponP .pr{display:flex;flex-direction:column;min-height:0;min-width:0}
  #ponP .pd{display:flex;gap:6px;padding:10px 10px 6px;overflow-x:auto;touch-action:pan-x;flex:none}
  #ponP .pd button{flex:none;min-height:36px;padding:0 12px;border-radius:99px;border:1.5px solid #9aa2a8;background:#fff;color:#15181b;font:700 13px/1 system-ui;white-space:nowrap}
  #ponP .pd button.on{background:#15181b;border-color:#15181b;color:#fff}
  #ponP header .bk{width:auto;height:44px;border-radius:12px;padding:0 12px;background:#15181b;color:#fff;font:800 13px/1.15 system-ui;margin-left:8px} #ponP header .bk u{display:block;text-decoration:none;font-weight:600;font-size:11px;color:#f2c22e}
  #ponP header .bk.no{animation:bkno .5s} @keyframes bkno{0%,100%{transform:none}25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
  #ponP .ps{flex:1;min-height:0;overflow-y:auto;touch-action:pan-y;padding:2px 10px 12px;overscroll-behavior:contain}
  #ponP .ps button{position:relative;display:flex;align-items:center;gap:8px;width:100%;min-height:44px;border:0;background:none;color:#15181b;font:700 15px/1.2 system-ui;text-align:left;padding:4px 8px 4px 38px;border-radius:8px}
  #ponP .ps button:active{background:#d5e6ee}
  #ponP .ps button::before{content:"";position:absolute;left:11px;top:0;bottom:0;width:10px;background:var(--c);box-shadow:0 0 0 1.5px rgba(0,0,0,.35);clip-path:inset(0 -2px)}
  #ponP .ps button:first-child::before{top:50%} #ponP .ps button:last-child::before{bottom:50%}
  #ponP .ps u{position:absolute;left:7px;top:50%;width:18px;height:18px;margin-top:-9px;box-sizing:border-box;border-radius:50%;background:#fff;border:3px solid #15181b}
  #ponP .ps .me{font-weight:900} #ponP .ps .me u{background:#d5121b;border-color:#fff;box-shadow:0 0 0 2px #d5121b}
  #ponP .ps em{margin-left:auto;font:800 12px/1 system-ui;color:#fff;background:#d5121b;border-radius:99px;padding:5px 9px}
  @media (max-width:520px){ #ponP{grid-template:auto auto minmax(0,1fr)/minmax(0,1fr)} #ponP header{grid-column:1} #ponP header span{display:none} #ponP header .bk{margin-left:auto} #ponP .pl{grid-template-columns:repeat(auto-fill,minmax(52px,1fr));max-height:122px} }
  #ponFade{position:fixed;inset:0;z-index:9;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;background:#0b1a26;color:#fff;opacity:0;pointer-events:none;transition:opacity .25s}
  #ponFade.on{opacity:1;pointer-events:auto} #ponFade i{order:1;min-width:64px;height:52px;padding:0 10px;box-sizing:border-box;border-radius:12px;display:grid;place-items:center;font:900 28px/1 system-ui;font-style:normal} #ponFade span{order:2;font:600 15px/1 system-ui;color:#c4d3dd} #ponFade b{order:3;font:900 26px/1.15 system-ui;text-align:center;padding:0 20px}
  #shipLift{display:none;position:fixed;z-index:7;left:50%;top:50%;transform:translate(-50%,-50%);flex-direction:column;gap:6px;padding:12px;border-radius:16px;background:rgba(10,14,22,.94);box-shadow:0 10px 30px rgba(0,0,0,.6);min-width:240px}
  #shipLift.on{display:flex}
  #shipLift b{color:#fff;font:italic 900 13px/1 system-ui;letter-spacing:.12em;text-align:center;padding:2px 0 6px}
  #shipLift button{display:flex;align-items:center;gap:10px;height:40px;padding:0 12px 0 6px;border-radius:99px;border:2px solid rgba(255,255,255,.75);background:rgba(255,255,255,.08);color:#fff;font:800 13px/1 system-ui;text-align:left}
  #shipLift button i{display:grid;place-items:center;width:28px;height:28px;border-radius:50%;background:#fff;color:#0e2a4a;font:900 13px/1 system-ui;font-style:normal}
  #shipLift button.on{background:#1b7a3a;border-color:#fff}
  #shipLift button.x{justify-content:center;height:34px;margin-top:4px;border-color:rgba(255,255,255,.35);color:rgba(255,255,255,.8)}
  html.gtvSky #btns, html.gtvSky #wbar, html.gtvSky #ammo, html.gtvSky #bBoard, html.gtvSky #bLoot, html.gtvSky #bTalk, html.gtvSky #bGun, html.gtvSky #xhair, html.gtvSky #cruise{display:none!important}
  #skyAlt{display:none;position:fixed;z-index:5;left:50%;top:calc(14px + var(--safe-t, 0px));transform:translateX(-50%);padding:6px 16px;border-radius:99px;background:rgba(10,14,22,.72);color:#fff;font:italic 900 16px/1 system-ui;letter-spacing:.06em;box-shadow:0 4px 14px rgba(0,0,0,.35)}
  #croInfo{display:none;position:fixed;z-index:5;left:50%;top:calc(14px + var(--safe-t, 0px));transform:translateX(-50%);padding:7px 16px;border-radius:99px;background:rgba(10,14,22,.72);color:#fff;font:800 14px/1 system-ui;white-space:nowrap;box-shadow:0 4px 14px rgba(0,0,0,.35);pointer-events:none}
  #croInfo i{font:600 12px/1 system-ui;opacity:.75;margin-left:10px}
  #skyAlt::before{content:"ALTEZZA ";font-size:11px;opacity:.75}
  @media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
`;
const UI_HTML = `
<canvas id="blood"></canvas><div id="hurtF"></div>
<div id="pad"></div>
<div id="stick"><i></i></div>

<div id="top" class="hud">
  <form id="gs" autocomplete="off"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
    <input id="gsIn" type="search" placeholder="Dove vuoi andare?" enterkeyhint="search"><button type="button" id="gsX" aria-label="Cancella">✕</button></form>
  <div id="gsRes"></div>
</div>
<div id="sp" class="hud out">0 km/h<small id="mode">FERMO</small><small id="fps"></small><small id="saved">SALVATO</small></div>

<div id="hint" class="hud out"></div>
<div id="limP" class="hud" aria-label="Limite di velocità"></div><div id="ricP" class="hud"><i></i><span>Ricercato</span></div>
<div id="perf" class="hud out"></div>
<div id="radar"><canvas id="rcv"></canvas><div id="rmap"></div><div id="rtap" aria-label="Apri la mappa" role="button"></div><div id="rnorth"><b>N</b></div>
  <div id="rbar"><button class="rb" id="rclose" aria-label="Chiudi la mappa"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
  <button class="rb" id="bInfo" aria-label="Comandi e crediti"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.1"/></svg></button>
  <button class="rb" id="bAud" aria-label="Suoni"></button><i class="rbBr"></i>
  <button class="rb txt" id="bMag" aria-label="Magazzino">MAGAZZINO</button>
  <button class="rb txt" id="bNew" aria-label="Vai in darsena (tieni premuto per casa)">DARSENA</button>
  <button class="rb txt" id="bStr" style="display:none" aria-label="Strumenti di tropss">STRUMENTI</button>
  <a class="rb txt" id="bExit" href="./" aria-label="Esci dal gioco">ESCI</a>
  <button class="rb" id="rme" aria-label="Centra su di me"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg></button></div></div>
<div id="wpbox"><i></i><span id="wpd">–</span><button id="rwpx" aria-label="Togli la destinazione">✕</button></div>


<button id="bGun" class="hud"><i><svg viewBox="0 0 24 24"><path d="M3 8h15l1 3h-6l-1 2h-3l-1 5H5l1-5H3z"/></svg></i><span>Prendi la pistola</span></button>
<div id="schei" class="hud" aria-label="Schei"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M14.5 8.5c-.6-.8-1.6-1.2-2.6-1.2-1.6 0-2.9 1-2.9 2.3s1.2 1.8 2.9 2.2 3 1 3 2.4-1.4 2.4-3 2.4c-1.1 0-2.1-.5-2.7-1.3M12 5.8v1.5M12 16.6v1.6"/></svg><b id="scheiV">0</b><small>schei</small><i id="lvl">LIV 1</i></div>
<button id="bLoot" class="hud"><i><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v8M9 11l3-3 3 3"/></svg></i><span>Ruba i soldi</span></button>
<div id="fuel" class="hud"><svg viewBox="0 0 24 24"><path d="M4 20V5a1 1 0 0 1 1-1h8a1 1 0 0 1 1 1v15M3 20h12M14 9h2a2 2 0 0 1 2 2v5a1.5 1.5 0 0 0 3 0V8l-3-3M6 8h6"/></svg><span id="fuelG"><i id="fuelBar"></i></span><b id="fuelV">22 l</b></div>
<button id="bTalk" class="hud"><i><svg viewBox="0 0 24 24"><path d="M4 5h16v10H9l-5 4z"/></svg></i><span>Parla con il dipendente</span></button>
<div id="shop"><div class="shBox"><div class="shHead"><div><b id="shopT"></b><small id="shopS"></small></div><button id="shopX" aria-label="Chiudi">✕</button></div><div id="shopTabs"></div><div id="shopB"></div></div></div>
<button id="bBoard" class="hud"><i><svg viewBox="0 0 24 24"><path d="M3 17l2 3h14l2-3zM12 3v11M12 4l6 8h-6"/></svg></i><span>Sali a bordo</span></button>
<div id="trim" class="hud"><button class="tb" id="trimUp" aria-label="Trim su">+</button><div id="trimL" class="out">TRIM<b id="trimV" style="display:none">0</b></div><button class="tb" id="trimDn" aria-label="Trim giù">−</button></div>
<div id="lift" class="hud"><button class="tb" id="liftUp" aria-label="Power lift su">+</button><div id="liftL" class="out">LIFT<b id="liftV" style="display:none">0</b></div><button class="tb" id="liftDn" aria-label="Power lift giù">−</button></div>
<button id="radio" class="hud"><i><svg viewBox="0 0 24 24"><path d="M4 9h16v11H4zM7 9l10-5"/><circle cx="9" cy="14.5" r="2.4"/><path d="M14 13h4M14 16h4"/></svg></i><span><b>RADIO</b><small></small></span></button><div id="radioBig"><b></b><small></small></div>
<div id="cruise" class="hud">AVANTI DA SOLO · TOCCA LA LEVETTA PER FERMARE</div>
<div id="assetto"></div>
<div id="mis"></div>
<div id="rescBar"><button id="rescPunch">Pugno al barcaiolo</button><button id="rescSkip">Salta il tragitto</button></div>
<div id="misCard"><div><em>NUOVA MISSIONE</em><b>La rimozione</b><p>Esci dal Tortuga in Campo dei Gesuiti: una patana si sta portando via il tuo Cofano MT a rimorchio verso il Tronchetto. Ruba una barchetta, raggiungila e passa sopra la corda del traino.</p>
<div class="mb"><button id="misGo">Inizia</button><button id="misNo">Dopo</button></div></div></div>
<div id="xhair"><svg viewBox="0 0 40 40"><path d="M7.5 15A13 13 0 0 1 15 7.5M25 7.5A13 13 0 0 1 32.5 15M32.5 25A13 13 0 0 1 25 32.5M15 32.5A13 13 0 0 1 7.5 25"/></svg><b></b></div>
<div id="hitm"><i></i><i></i><i></i><i></i></div>
<div id="ammo" class="hud"><b>12</b><span>/ 36</span></div>
<button class="ab ic" id="bAds" aria-label="Mira"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="7.5" fill="none"/><path d="M12 2v6M12 16v6M2 12h6M16 12h6" fill="none"/><circle cx="12" cy="12" r="1.3"/></svg></button>
<button class="ab" id="bWpn">Cecchino</button>
<div id="wbar" class="hud"><button class="ws" data-w="pugni" aria-label="Pugni"><svg viewBox="0 0 24 24"><path d="M7 10V7.5a1.5 1.5 0 0 1 3 0V10M10 9.5V6.5a1.5 1.5 0 0 1 3 0v3M13 9.5V7a1.5 1.5 0 0 1 3 0v3.5M16 10.5V9a1.5 1.5 0 0 1 3 0v4.5c0 4-2.5 6.5-6.5 6.5H12c-3 0-5-2-5.5-4.5L5.5 12A1.6 1.6 0 0 1 8 10.5l1 1.5"/></svg><small>PUGNI</small></button><button class="ws" data-w="coltello" aria-label="Coltello"><svg viewBox="0 0 24 24"><path d="M2 14.5h7v-2h1.2v1L22 10.5c-2 3-5 4.500-8 4.500h-3.800v1.500H9v-1H2z"/></svg><small>COLTELLO</small></button><button class="ws" data-w="pistola" aria-label="Pistola"><svg viewBox="0 0 24 24"><path d="M3 7.5h16.5l.8 3H14l-1 2h-2.6l-1.2 5.5H5.8L7 12.5H3z"/></svg><small>PISTOLA</small></button><button class="ws" data-w="pompa" aria-label="Pompa"><svg viewBox="0 0 24 24"><path d="M1.500 14.500l5-4L8 9h14.500v1.600H20v2.200h-6v-1H9.500L7.500 13l-5.500 4z"/></svg><small>POMPA</small></button><button class="ws" data-w="mitra" aria-label="Mitra"><svg viewBox="0 0 24 24"><path d="M1.500 8.500h5L7.500 7h10v2h5v1.500h-5V12H16l2 5.500h-1.200L15 13.500l-1.500 4h-6v-5H5l-3.500 1.500z"/></svg><small>MITRA</small></button><button class="ws" data-w="fucile" aria-label="Assalto"><svg viewBox="0 0 24 24"><path d="M1.500 9.500h5l1-1.500h9v1.500h6v1.500h-6V12.500h-3.500l1 5h-2.600l-1.400-5H9.500L8.500 16H6.300L7 12.500H5L1.500 14z"/></svg><small>ASSALTO</small></button><button class="ws" data-w="cecchino" aria-label="Cecchino"><svg viewBox="0 0 24 24"><path d="M1.5 13.5h4l1.5-2h9.5l6-1v2l-6 .8-2 1.7h-3l-1 3.5H8l.8-3.5H1.5z"/><path d="M9 9.5h5v2H9z"/></svg><small>CECCHINO</small></button><button class="ws" data-w="razzi" aria-label="Razzi"><svg viewBox="0 0 24 24"><path d="M1.500 8l2 1h12l3-1.500 4 2.500-4 2.500-3-1.500h-3.500V15h-1.800v-4H8.500v4.500H6.700V11H3.500l-2 1z"/></svg><small>RAZZI</small></button></div>
<div id="scope"><svg id="scopeSvg"></svg></div>
<div id="snZ"><button id="snIn" aria-label="Più zoom">+</button><div id="snTrack"><i id="snThumb"></i></div><button id="snOut" aria-label="Meno zoom">−</button><span id="snLab">4,0×</span></div>
<button class="ab ic" id="bReload" aria-label="Ricarica"><svg viewBox="0 0 24 24"><path d="M19 8a8 8 0 1 0 1 6" fill="none"/><path d="M20 3v5h-5"/></svg></button>
<div id="fpGun"><svg viewBox="0 0 200 170"><defs><linearGradient id="fpg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#4a4d52"/><stop offset="1" stop-color="#15171a"/></linearGradient>
<linearGradient id="fps" x1="0" x2="1"><stop offset="0" stop-color="#c79a76"/><stop offset="1" stop-color="#8e6246"/></linearGradient></defs>
<path d="M58 40 L150 38 L156 46 L156 70 L60 72 Z" fill="url(#fpg)" stroke="#000" stroke-width="2"/>
<path d="M62 44 L148 43" stroke="#6b6f75" stroke-width="3"/><rect x="60" y="30" width="8" height="10" fill="#111"/>
<path d="M104 70 L150 70 L160 160 L118 166 Z" fill="#1d1f22" stroke="#000" stroke-width="2"/>
<path d="M92 72 Q96 92 112 94" fill="none" stroke="#111" stroke-width="5"/>
<path d="M96 96 Q120 84 168 96 L200 170 L104 170 Q92 130 96 96 Z" fill="url(#fps)" stroke="#5a3a26" stroke-width="2"/>
<path d="M100 100 Q118 104 124 120" fill="none" stroke="#7a5236" stroke-width="3"/>
<svg id="fpFlash" viewBox="0 0 60 60" x="8" y="20" width="60" height="60"><path d="M30 2 L36 22 L58 18 L40 32 L56 50 L32 40 L22 58 L22 38 L2 40 L18 28 L4 10 L26 20 Z" fill="#ffd35a"/><circle cx="30" cy="30" r="9" fill="#fff6c4"/></svg>
</svg></div>
<button class="rb" id="sirB" aria-label="Sirena"><svg viewBox="0 0 24 24"><path d="M6 18v-5a6 6 0 0 1 12 0v5M4 21h16v-3H4zM12 3V1M4.5 6L3 4.5M19.5 6L21 4.5M2 12H1M23 12h-1M12 10v4"/></svg></button><button class="rb" id="camB" aria-label="Visuale di guida"><svg viewBox="0 0 24 24"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg></button>
<div id="btns" class="hud">
  <button class="rb" id="cam" aria-label="Cambia visuale"><svg viewBox="0 0 24 24"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg></button>
  <button class="ab sm" id="bPunch">Pugno</button>
  <button class="ab" id="bShoot">Spara</button>
  <button class="ab ic" id="bJump" aria-label="Salta"><svg viewBox="0 0 24 24"><path d="M12 3l6 7h-3.6v4.5h-4.8V10H6z"/><path d="M8 18h8M9.5 21h5" fill="none"/></svg></button>
  <button class="ab ic" id="bSk" aria-label="Skateboard"><svg viewBox="0 0 24 24"><path d="M2 9c1.2 2 2.4 3 4.500 3h11c2.100 0 3.300-1 4.500-3" fill="none"/><circle cx="7.500" cy="16" r="2"/><circle cx="16.500" cy="16" r="2"/></svg></button>
  <button class="ab ic" id="bRun" aria-label="Corri"><svg viewBox="0 0 24 24"><circle cx="14.5" cy="4" r="2"/><path d="M8 21l3-6 3 2v5M5 12l3-3 4-1 3 3 3 1M11 15l1-5" fill="none"/><path d="M2 9h3M1 13h3" fill="none"/></svg></button>
</div>

<div id="load">
  <h1>GT<b>Venice</b></h1>
  <p id="lt">Carico il personaggio…</p>
  <div id="bar"><i></i></div>
  <button id="go">GIOCA</button>
  <button id="cred">CREDITI</button>
  <small>Modello 3D «Gangster Dealer Musculo» di <a href="https://sketchfab.com/entropy9ine" target="_blank" rel="noopener">EntropyNine</a>, licenza <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>. Mappa © OpenStreetMap, OpenFreeMap. Pistola 3D «Pistol» di <a href="https://opengameart.org/node/133229" target="_blank" rel="noopener">loafbrr</a> (OpenGameArt), licenza CC0. Altre armi (OpenGameArt, CC0): <a href="https://opengameart.org/content/low-poly-guns-pack" target="_blank" rel="noopener">Quaternius</a>, <a href="https://opengameart.org/content/machine-gun" target="_blank" rel="noopener">Harrison1</a>, <a href="https://opengameart.org/content/low-poly-rpg7" target="_blank" rel="noopener">Lucian Pavel</a>, <a href="https://opengameart.org/node/109794" target="_blank" rel="noopener">AlexanderZotov</a>. Supercar «Race Future» del Car Kit di Kenney (kenney.nl), licenza CC0. Traghetto «Viking Line M/S Viking Grace (2013)» di <a href="https://sketchfab.com/3d-models/viking-line-ms-viking-grace-2013-b111f1e11fd842cfbe7d4504964242b4" target="_blank" rel="noopener">FHA_studios</a> (Sketchfab), licenza <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>; scritte della compagnia tolte, interni fatti per il gioco.</small>
</div>

<div id="info"><div>
  <h2>Comandi</h2>
  <ul>
    <li><b>Telefono:</b> trascina col pollice a sinistra per muoverti, a destra per girare la visuale. Spingi poco la levetta per camminare, tutta per correre; tieni premuto <b>Corri</b> per lo scatto. <b>Salta</b> fa quello che dice. Un tocco sullo schermo senza trascinare dà un pugno, o spara se hai la pistola (trascinando miri); <b>Mira</b> e <b>Ricarica</b> per la pistola.</li>
    <li><b>Tastiera:</b> W A S D o frecce per muoverti, Maiusc per lo scatto, Spazio per saltare, F pugno, mouse per girare la visuale, rotellina per avvicinarti.</li>
    <li>L'occhio sopra i tasti cambia la distanza della telecamera.</li>
    <li><b>Radar:</b> toccalo (o premi M) per aprire la mappa grande; tocca un punto per segnare la destinazione, che appare come una colonna viola.</li>
  </ul>
  <small>Modello 3D «Gangster Dealer Musculo» di <a href="https://sketchfab.com/3d-models/gangster-dealer-musculo-1eed0758ec3d45a7ae5613db8b59eb7b" target="_blank" rel="noopener">EntropyNine</a> (Sketchfab), licenza <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>; texture ridotte per il telefono, animazioni motion capture della Universal Animation Library 1 e 2 di Quaternius (CC0), adattate da clickVenice. Mappa © OpenStreetMap, OpenFreeMap. Pistola 3D «Pistol» di <a href="https://opengameart.org/node/133229" target="_blank" rel="noopener">loafbrr</a> (OpenGameArt), licenza CC0. Altre armi (OpenGameArt, CC0): <a href="https://opengameart.org/content/low-poly-guns-pack" target="_blank" rel="noopener">Quaternius</a>, <a href="https://opengameart.org/content/machine-gun" target="_blank" rel="noopener">Harrison1</a>, <a href="https://opengameart.org/content/low-poly-rpg7" target="_blank" rel="noopener">Lucian Pavel</a>, <a href="https://opengameart.org/node/109794" target="_blank" rel="noopener">AlexanderZotov</a>. Supercar «Race Future» del Car Kit di Kenney (kenney.nl), licenza CC0. Traghetto «Viking Line M/S Viking Grace (2013)» di <a href="https://sketchfab.com/3d-models/viking-line-ms-viking-grace-2013-b111f1e11fd842cfbe7d4504964242b4" target="_blank" rel="noopener">FHA_studios</a> (Sketchfab), licenza <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>; scritte della compagnia tolte, interni fatti per il gioco.</small>
  <button id="bClose">Torna a giocare</button>
</div></div>

`;
(() => {
  const st = document.createElement("style"); st.textContent = UI_CSS + `
  html.gtv, html.gtv body{background:#050706}
  html.gtv #map{position:fixed!important;inset:0!important;width:auto!important;height:auto!important;z-index:1}
  html.gtv body > *:not(#app):not(#splash):not(.gtvUI):not(script):not(style){display:none!important}
  html.gtv #wxFx,
  html.gtv #app > *:not(#v-map), html.gtv #v-map > *:not(#map), html.gtv #map .maplibregl-marker, html.gtv #map .maplibregl-popup{display:none!important}`;
  document.head.appendChild(st);
  const box = document.createElement("div"); box.className = "gtvUI"; box.innerHTML = (EMB ? "" : '<div id="map"></div>') + UI_HTML; document.body.appendChild(box);
  if (EMB) document.documentElement.classList.add("gtv");
})();

const S = { lat: START.lat, lng: START.lng, hdg: START.hdg, yaw: START.hdg, pitch: 74, zoom: 22.25, view: 0,
  v: 0, y: 0, vy: 0, fl: 0, cl: null, jx: 0, jy: 0, run: false, keys: {}, camT: 0, radT: 0, wpT: 0, placed: false, wp: DU ? null : store.get("ln_gtv_wp", null) };
if (DU){ S.lat = DU.F.lat; S.lng = DU.F.lng; S.tpA = -2; }
S.zoom = VIEWS[S.view].fp ? VIEWS[0].z : VIEWS[S.view].z; S.pitch = VIEWS[S.view].fp ? VIEWS[0].p : VIEWS[S.view].p;

/* ---------- mappa ---------- */
if (!window.maplibregl){ $("#lt").textContent = "Controlla la connessione internet e ricarica la pagina."; throw new Error("maplibre"); }
const map = EMB ? EMB.map : new maplibregl.Map({ container: "map", style: STYLE_VECTOR, center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw,
  maxBounds: [[11.95, 45.12], [12.80, 45.68]], minZoom: 12, maxZoom: 21.5, maxPitch: 85, interactive: false, attributionControl: { compact: true }, fadeDuration: 0, antialias: true });
// orizzonte più lontano (richiesta di Pietro): MapLibre taglia la mappa all'85% della distanza dell'orizzonte vero, che con la telecamera
// bassa del gioco è ~200 m; al 99,5% si vede fino a ~800 m a piedi e 1,2-3 km in barca. Vale per tutte le mappe della pagina (la mappa grande è dall'alto: non cambia niente)
let HORIZ_K = .995;
/* piano vicino: MapLibre lo mette a 1/50 dell'altezza dello schermo (in pixel della mappa); con la telecamera in alto (tetto del traghetto, 26-29 m)
   diventa ~8 m e taglierebbe il personaggio e il ponte sotto i piedi. Qui si riporta a mezzo metro rifacendo solo la riga della profondità
   (z = a·w + b) delle matrici usate per disegnare, uguale per la mappa e per i livelli 3D. */
function nearFix(t){ const up = window.GTV_UP; if (!up || t !== map.transform || !t.mercatorMatrix) return; const f = t.farZ, n0 = t.nearZ || t.height / 50, n = Math.min(n0, (CAS.in ? .06 : CMP.in || MIC.in || TAB.in ? .12 : .5) * t._pixelPerMeter); if (!(n > 0) || n >= n0) return;
  const a = (f + n) / (f - n), b = -2 * f * n / (f - n); for (const M of [t.mercatorMatrix, t.modelViewProjectionMatrix, t.alignedModelViewProjectionMatrix]){ if (!M) continue; M[2] = a * M[3]; M[6] = a * M[7]; M[10] = a * M[11]; M[14] = a * M[15] + b; } }
try{ const TP = Object.getPrototypeOf(map.transform); if (!TP.__gtvH){ TP.__gtvH = 1;
  // Con il centro prospettico spostato in su (padding sotto: prima persona che mira verso terra) MapLibre 4 sbaglia la distanza massima
  // (`farZ` in `_calcMatrices`: 2·atan(h/C)·(0,5 + offset.y/2h) diventa piccolissimo o negativo) e taglia tutto il lontano: in alto
  // restava una fascia grigia senza mappa. Durante `_calcMatrices`, se l'offset è verso l'alto, si dà un orizzonte che rende quel
  // calcolo uguale a quello senza offset (la profondità del lontano non dipende dal centro prospettico).
  const C0 = TP._calcMatrices; TP._calcMatrices = function(){ let oy = 0; try{ oy = this.centerOffset.y; }catch(e){} this.__oy = oy < -.5 ? oy : 0; try{ return C0.apply(this, arguments); } finally { this.__oy = 0; nearFix(this); } };
  TP.getHorizon = function(){ const C = this.cameraToCenterDistance, h0 = Math.tan(Math.PI / 2 - this._pitch) * C * HORIZ_K, oy = this.__oy;
    if (!oy || !(h0 > 0)) return h0;
    const want = Math.atan(h0 / C), g = h => 2 * Math.atan(h / C) * (.5 + oy / (2 * h));
    let lo = -oy / 1 + 1e-6, hi = Math.max(-oy, h0) * 4 + 1e4; for (let i = 0; i < 40 && g(hi) < want; i++) hi *= 2;
    for (let i = 0; i < 40; i++){ const m = (lo + hi) / 2; if (g(m) < want) lo = m; else hi = m; }
    return hi; }; } }catch(e){}
let styled = !!EMB;
const fallback = EMB ? 0 : setTimeout(() => { if (!styled) map.setStyle(STYLE_RASTER); }, 9000);
map.on("error", e => { if (!styled && e && e.error && /style|json/i.test(String(e.error.message || ""))){ clearTimeout(fallback); map.setStyle(STYLE_RASTER); } });
map.on("style.load", () => {
  styled = true; clearTimeout(fallback);
  if (EMB){ if (!map.getLayer("gtv-man")) map.addLayer(layer); lite(); return; }   // stile e 3D sono quelli di Naviga
  try{ map.setSky({ "sky-color": "#6fb4ea", "horizon-color": "#d8e8f4", "sky-horizon-blend": .5, "horizon-fog-blend": .1, "fog-color": "#d8e8f4", "fog-ground-blend": 0 }); }catch(e){}
  try{ venezia(); }catch(e){}
  if (!map.getLayer("gtv-man")) map.addLayer(layer);
});
// la mappa di base ridipinta come Venezia vista da terra: masegni, intonaci, pietra d'Istria, acqua di laguna; niente icone né righe delle strade
const INTONACI = ["#d9a27e", "#e8c9a0", "#c9775a", "#e3b68a", "#b8574a", "#efe3cf", "#d58f6b", "#caa27a"];
function venezia(){
  const st = map.getStyle(); if (!st || !st.layers) return;
  const set = (id, k, v) => { try{ if (map.getLayer(id)) map.setPaintProperty(id, k, v); }catch(e){} };
  const hide = id => { try{ map.setLayoutProperty(id, "visibility", "none"); }catch(e){} };
  st.layers.forEach(l => {
    const id = l.id;
    if (/^(poi_|highway-name|highway-shield|road_shield|road_one_way|label_)/.test(id)) hide(id);
    else if (id === "road_area_pattern" || /^(road_|tunnel_)/.test(id)) hide(id);   // calli e campi: basta il pavimento
    else if (/^bridge_.*casing$/.test(id)) set(id, "line-color", "#8f8678");
    else if (/^bridge_/.test(id)) set(id, "line-color", "#e4ddd0");   // ponti in pietra d'Istria
  });
  set("background", "background-color", "#bdb3a4");   // masegni
  set("water", "fill-color", "#3e8a86");
  ["park", "landcover_grass", "landcover_wood"].forEach(id => set(id, "fill-color", "#7f9d62"));
  set("landuse_residential", "fill-color", "#bdb3a4");
  set("building-3d", "fill-extrusion-opacity", 1);
  set("building-3d", "fill-extrusion-vertical-gradient", true);
  set("building-3d", "fill-extrusion-color", ["at", ["%", ["floor", ["*", ["coalesce", ["get", "render_height"], 10], 7.3]], INTONACI.length], ["literal", INTONACI]]);
  try{ map.setLight({ anchor: "map", position: [1.4, 215, 40], color: "#fff1dc", intensity: .38 }); }catch(e){}
}
function padding(){ map.setPadding({ top: Math.round(innerHeight * .3), bottom: 0, left: 0, right: 0 }); }
padding(); addEventListener("resize", padding);

/* ---------- fluidità: risoluzione da gioco e mappa di Naviga alleggerita ---------- */
// risoluzione automatica come nei giochi: parte a 1,25x e scende (fino a 0,75x) se i fotogrammi calano, risale se avanzano
const PR_MAX = Math.min(1.5, window.devicePixelRatio || 1);
let PR = Math.min(1.25, PR_MAX);
const setPR = p => { PR = p; try{ map.setPixelRatio(PR); }catch(e){} };
setPR(PR);
/* Livelli di qualità, solo Android (iPad e iPhone restano sempre al livello 0 = tutto come prima; `?q=0..3` per le prove). Chrome su Android ha
   il processore 3-6 volte più lento di un iPad nel preparare ogni fotogramma: se i fotogrammi calano si accorciano le distanze e si tolgono i dettagli
   lontani, poi si scende di risoluzione; se avanzano si risale. L'ultimo livello buono resta sul telefono (`ln_gtv_q`).
   hor = orizzonte della mappa, cull = 3D di Naviga (m), bld = case rivestite (m), det = balconi/altane (m), alb/albR = alberi, ponti (m), npc = persone (m),
   ped = quante persone, brc = barche NPC (m), lod = barche vere vicine, upd = ricalcolo tessere (ms), cap = fotogrammi al secondo massimi */
const ANDR = /Android/i.test(navigator.userAgent), QT = /[?&]q=([0-3])/.exec(location.search);
const QL = [
  { l: 0, hor: .995, cull: 900, bld: 220, det: 999, alb: 6000, albR: 650, ponti: 320, npc: 70, ped: 99, brc: 420, lod: 12, upd: 150, cap: 0 },
  { l: 1, hor: .99, cull: 700, bld: 180, det: 90, alb: 2500, albR: 450, ponti: 240, npc: 55, ped: 12, brc: 350, lod: 8, upd: 200, cap: 0 },
  { l: 2, hor: .98, cull: 450, bld: 150, det: 60, alb: 1200, albR: 300, ponti: 180, npc: 42, ped: 9, brc: 260, lod: 5, upd: 250, cap: 0 },
  { l: 3, hor: .965, cull: 300, bld: 150, det: 40, alb: 500, albR: 220, ponti: 150, npc: 32, ped: 6, brc: 180, lod: 3, upd: 300, cap: 30 }];
let Q = QL[0]; const QS = { up: 0, dn: 0, ban: -1 };
// nel duello i ponti (che sono anche pavimento e riparo) si costruiscono alla stessa distanza a ogni livello di qualità
const qApp = () => Q.l ? (DU ? Object.assign({}, Q, { ponti: QL[0].ponti }) : Q) : null;
function setQ(l){ Q = QL[Math.max(0, Math.min(3, l))]; HORIZ_K = Q.hor; window.GTV_Q = qApp(); if (ANDR && !QT) try{ localStorage.setItem("ln_gtv_q", Q.l); }catch(e){} if (!DU) try{ BLD.t = 0; BLD.O && (BLD.O = { lat: 0, lng: 0 }); }catch(e){} }
{ let l = 0; if (QT) l = +QT[1]; else if (ANDR){ l = 1; try{ const v = localStorage.getItem("ln_gtv_q"); if (v !== null) l = Math.min(2, Math.max(0, +v || 0)); }catch(e){} } Q = QL[l]; HORIZ_K = Q.hor; window.GTV_Q = qApp(); }
if (ANDR) setPR(Math.min(1, PR_MAX));
function autoRes(fps){
  if (!ANDR || QT){ if (fps < 30 && PR > .75) setPR(Math.max(.75, PR - .25)); else if (fps > 52 && PR < PR_MAX) setPR(Math.min(PR_MAX, PR + .25)); return; }
  // Android: i primi 15 s non contano (sta ancora costruendo), poi servono 2 misure basse di fila (5 s) per scendere e 6 alte (15 s) per risalire
  if (performance.now() - (S.goT || (S.goT = performance.now())) < 15000) return;
  if (fps < 28){ QS.up = 0; if (++QS.dn >= 2){ QS.dn = 0; if (Q.l < 3){ QS.ban = Q.l; setQ(Q.l + 1); } else if (PR > .75) setPR(Math.max(.75, PR - .25)); } }
  else if (fps > 50){ QS.dn = 0; if (++QS.up >= 6){ QS.up = 0; if (PR < Math.min(1.25, PR_MAX)) setPR(Math.min(PR_MAX, PR + .25)); else if (Q.l > 0 && Q.l - 1 !== QS.ban) setQ(Q.l - 1); } }
  else { QS.up = 0; QS.dn = 0; }
}
// in gioco restano solo fondo, acqua, edifici e 3D: via velox, battelli, segnalazioni, rotte, icone e scritte
// senza copiare lo stile intero (getStyle copiava anche i dati dei livelli e faceva scattare il gioco)
function lite(){
  if (!EMB) return;
  let ids = []; try{ ids = map.getLayersOrder ? map.getLayersOrder() : map.style._order; }catch(e){ return; }
  ids.forEach(id => {
    if (id === "gtv-man" || id === "sal3d" || id === "verde") return;   // «verde» = prati di Naviga
    const l = map.getLayer(id); if (!l) return;
    const src = l.source || (l.serialize ? (l.serialize() || {}).source : null);
    const off = l.type === "symbol" || l.type === "circle" || l.type === "heatmap" || l.type === "custom" || (src && src !== "openmaptiles");
    if (off && map.getLayoutProperty(id, "visibility") !== "none") try{ map.setLayoutProperty(id, "visibility", "none"); }catch(e){}
    // l'acqua della mappa con lo stesso colore di quella disegnata dal gioco: niente linea dove finisce l'acqua del gioco, anche lontano in barca
    if (!off){ const sl = l.sourceLayer || l["source-layer"];
      try{ if (sl === "water" && l.type === "fill" && map.getPaintProperty(id, "fill-color") !== WATER_HEX){ map.setPaintProperty(id, "fill-color", WATER_HEX); map.setPaintProperty(id, "fill-opacity", 1); } }catch(e){}
      try{ if (sl === "waterway" && l.type === "line" && map.getPaintProperty(id, "line-color") !== WATER_HEX) map.setPaintProperty(id, "line-color", WATER_HEX); }catch(e){}
      try{ if (sl === "building" && l.type === "fill-extrusion" && !CASE_HX.has(id)){ CASE_HX.add(id); map.setPaintProperty(id, "fill-extrusion-height", CASE_HEXPR); } }catch(e){} }
  });
}
// altezza degli edifici della mappa con la stessa regola dei piani delle case (bldFloors): così non spuntano sopra i tetti delle case
const CASE_RH = ["coalesce", ["get", "render_height"], 0], CASE_N = ["round", ["/", CASE_RH, 3.66]], CASE_HX = new Set();
const CASE_HEXPR = ["case", ["<=", CASE_RH, 5.5], 3.2, ["all", [">=", CASE_N, 1], ["<", CASE_RH, 45], ["<", ["abs", ["-", CASE_RH, ["*", CASE_N, 3.66]]], .6]], ["*", CASE_N, 3.2], CASE_RH];
const WATER_HEX = "#378288";   // il colore con cui si vede l'acqua del gioco (verde laguna illuminato)
if (EMB){ setInterval(lite, 4000); EMB.pos = S; }

/* ---------- personaggio (three.js nella mappa) ---------- */
const scene = new THREE.Scene(), man = new THREE.Group(); man.scale.setScalar(MAN_K); scene.add(man);
// livello dell'acqua 50 cm sotto la fondamenta (richiesta di Pietro): barche, scie, onde e chi nuota stanno nel gruppo abbassato `WGRP`
const WL = -.5, WGRP = new THREE.Group(); WGRP.position.y = WL; scene.add(WGRP);
scene.add(new THREE.HemisphereLight(0xfff4e6, 0x5a4a40, 1.6));
const sun = new THREE.DirectionalLight(0xffffff, 2.2); sun.position.set(-3, 6, 4); scene.add(sun);
const blob = new THREE.Mesh(new THREE.CircleGeometry(.42, 32), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: .32, depthWrite: false }));
blob.rotation.x = -Math.PI / 2; blob.position.y = .03; blob.scale.setScalar(MAN_K); scene.add(blob);
let model = null, rig = null, renderer = null;
// chi rallenta: le funzioni di Naviga (globali) e del gioco sono avvolte da un cronometro; si mostra la più lenta degli ultimi 10 s
const SLOW = { n: "", ms: 0, t: 0 };
/* Registro dei rallentamenti sul server (tabella gtv_log, RPC gtv_log_add): ogni chiamata > 40 ms, ogni lavoro lungo > 80 ms
   e ogni 10 s un riassunto con fps; spedito ogni 15 s e quando chiudi. Così si vedono tutti, non solo l'ultimo. */
const LOG = { q: [], sess: Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 6), depth: 0 };   // una sessione per partita
const LOG_URL = "https://lzqedhmiwywrgeypivbt.supabase.co/rest/v1/rpc/gtv_log_add", LOG_KEY = "sb_publishable_7Uw0Kr2j-eutseOfbuIjCw_fUdPwzwv";
function logRow(fn, ms, extra){ if (LOG.q.length > 400) return; LOG.q.push({ fn, ms: Math.round(ms), fps: S.fpsLast ?? null, info: { t: Math.round(performance.now() / 100) / 10, lat: +S.lat.toFixed(5), lng: +S.lng.toFixed(5), v: Math.round((S.v || 0) * 3.6), ...(extra || {}) } }); }
/* i programmi della scheda grafica (shader) si preparano durante il caricamento: su Android il primo disegno di ogni materiale nuovo costa 50-300 ms e dava scatti giocando */
function warmUp(root){ try{ if (renderer && cam) renderer.compile(root || scene, cam, scene); }catch(e){ console.warn("preparazione", e); } }
function slowNote(name, ms){ if (ms > 40){ logRow(name, ms, LOG.depth ? { dentro: LOG.depth } : null); if (ms > (performance.now() - SLOW.t > 10000 ? 0 : SLOW.ms)){ SLOW.n = name; SLOW.ms = ms; SLOW.t = performance.now(); } } }
function logSend(keep){ if (!LOG.q.length) return; const rows = LOG.q.splice(0, 200);
  try{ fetch(LOG_URL, { method: "POST", keepalive: !!keep, headers: { apikey: LOG_KEY, Authorization: "Bearer " + LOG_KEY, "Content-Type": "application/json" },
    body: JSON.stringify({ p_sess: LOG.sess, p_rows: rows }) }).catch(() => {}); }catch(e){} }
setInterval(() => logSend(false), 15000);
addEventListener("pagehide", () => logSend(true)); document.addEventListener("visibilitychange", () => { if (document.hidden) logSend(true); });
function slowWrap(){
  if (!EMB || slowWrap.done) return; slowWrap.done = true;
  const skip = /^(hav|angDiff|\$|\$\$|store|clamp|lerp|fmt|esc|t|tr|toast)$/;
  for (const k of Object.getOwnPropertyNames(window)){
    let f; try{ f = window[k]; }catch(e){ continue; }
    if (typeof f !== "function" || skip.test(k) || /^[A-Z]/.test(k) || /\[native code\]/.test(Function.prototype.toString.call(f)) || f.prototype && Object.getOwnPropertyNames(f.prototype).length > 1) continue;
    const d = Object.getOwnPropertyDescriptor(window, k); if (!d || !d.writable) continue;
    const w = function(...a){ const t0 = performance.now(); LOG.depth++; try{ return f.apply(this, a); }finally{ LOG.depth--; const ms = performance.now() - t0; slowNote(k, ms); } };
    Object.keys(f).forEach(p => { try{ w[p] = f[p]; }catch(e){} });
    try{ window[k] = w; }catch(e){}
  }
}
const slowMine = (name, f) => function(...a){ const t0 = performance.now(); try{ return f.apply(this, a); }finally{ const ms = performance.now() - t0; slowNote(name, ms); } };
// misure di un secondo: mappa intera, personaggio e barche, 3D di Naviga, calcoli del gioco, lavori lunghi dell'app
const PERF = { map: 0, me: 0, d3: 0, js: 0, long: 0 };
// un fotogramma sopra 150 ms finisce nel registro con le sue parti; «fuori» = tutto il resto (browser, scheda grafica, altri lavori)
const FN = { t: 0, map: 0, me: 0, d3: 0, js: 0 };
function frameNote(t){ const d = t - FN.t, js = PERF.js - FN.js, mp = PERF.map - FN.map, me = PERF.me - FN.me, d3 = PERF.d3 - FN.d3; if (FN.t && d > 150 && d < 5000 && js >= 0 && mp >= 0 && playing) logRow("fotogramma lento", d, { gioco: Math.round(js), mappa: Math.round(mp - me - d3), tu: Math.round(me), d3: Math.round(d3), fuori: Math.round(d - js - mp) });
  FN.t = t; FN.js = PERF.js; FN.map = PERF.map; FN.me = PERF.me; FN.d3 = PERF.d3; }
try{ const o = map._render.bind(map); map._render = t => { const a = performance.now(); const r = o(t); PERF.map += performance.now() - a; return r; }; }catch(e){}
try{ new PerformanceObserver(l => l.getEntries().forEach(e => { PERF.long += e.duration; if (e.duration > 80) logRow("app:lavoro lungo", e.duration); })).observe({ entryTypes: ["longtask"] }); }catch(e){}
function perfWrap3d(){ try{ const L = map.getLayer("sal3d"), im = L && (L.implementation || L); if (!im || im._gtvW || !im.render) return; const o = im.render.bind(im);
  im.render = (gl, m) => { const a = performance.now(); o(gl, m); PERF.d3 += performance.now() - a; }; im._gtvW = true; }catch(e){} }
const beam = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.4, 60, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xc13cff, transparent: true, opacity: .45, depthWrite: false, side: THREE.DoubleSide }));
beam.geometry.translate(0, 30, 0); beam.visible = false; beam.frustumCulled = false; scene.add(beam);

const layer = {
  id: "gtv-man", type: "custom", renderingMode: "3d",
  onAdd(m, gl){ renderer = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl, antialias: true }); renderer.autoClear = false; renderer.debug.checkShaderErrors = false; renderer.outputColorSpace = THREE.SRGBColorSpace; },
  render(gl, args){
    if (!renderer) return;
    const mm = args && args.defaultProjectionData ? args.defaultProjectionData.mainMatrix : args;
    const mc = maplibregl.MercatorCoordinate.fromLngLat([S.lng, S.lat], 0), k = mc.meterInMercatorCoordinateUnits();   // origine = il personaggio
    const l = new THREE.Matrix4().makeTranslation(mc.x, mc.y, mc.z).scale(new THREE.Vector3(k, -k, k)).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
    cam.projectionMatrix = new THREE.Matrix4().fromArray(mm).multiply(l); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const t0 = performance.now(); if (window.GTV_MAT){ scene.matrixWorldAutoUpdate = false; window.GTV_MAT(scene, false); } renderer.resetState();
    if (CHI.in && CHI.g){ renderer.clearDepth(); const h = [CASE.walls, CASE.roofs, CASE.dets].filter(o => o && o.visible); for (const o of h) o.visible = false; renderer.render(scene, cam); for (const o of h) o.visible = true; }   // in chiesa: le case attaccate ai muri non spuntano nelle cappelle
    else if (TAB.in || (CAS.in && CAS.in.gen)){ const G0 = TAB.in ? TAB.g : CAS.g; renderer.clearDepth(); const h = []; for (const o of scene.children) if (o.visible && !o.isLight && o !== man && o !== blob && o !== G0 && !(TAB.in && TAB.N && o === TAB.N.root)){ o.visible = false; h.push(o); } renderer.render(scene, cam); for (const o of h) o.visible = true; }   // stanza chiusa: si disegna solo lei, sopra la città
    else renderer.render(scene, cam);
    if (FP.on && S.gun && GUN.vm){ renderer.clearDepth(); renderer.render(VM.scene, VM.cam); }
    if (SKY.on && SKY.scene){ renderer.clearDepth(); renderer.render(SKY.scene, SKY.cam); }
    PERF.me += performance.now() - t0;
  }
};
const cam = new THREE.Camera();

// animazioni motion capture (Quaternius Universal Animation Library, CC0) adattate allo scheletro del personaggio: gtvenice/animazioni.json
// fermo = animazione originale del modello; camminata, corsa e scatto si sfumano con la velocità e il passo segue il terreno (niente piedi che scivolano)
function makeRig(model, idleClip, A){
  const SLIM = /(Index|Mid|Ring|Pinky|Thumb)\d|Jaw|Tongue|Teeth|Eye|Facial|Breast|RibsTwist|Toe1|ToeBaseShare|KneeShare|ElbowShare|Twist0/;
  const slim = c => { if (c) c.tracks = c.tracks.filter(t => !SLIM.test(t.name)); return c; };
  slim(idleClip); Object.values(A).forEach(x => slim(x.clip));
  const mixer = new THREE.AnimationMixer(model);
  const act = (n, ts) => { const c = A[n]; if (!c) return null; const a = mixer.clipAction(c.clip); a.play(); a.setEffectiveWeight(0); a.timeScale = ts; return a; };
  const idle = idleClip ? mixer.clipAction(idleClip) : null; if (idle) idle.play();
  const LOC = ["Walk_Loop", "Jog_Fwd_Loop", "Sprint_Loop"].map(n => ({ a: act(n, 0), c: A[n] })).filter(x => x.a);
  LOC.forEach(x => { x.v = x.c.s * MAN_K / x.c.d; x.st = x.c.s * MAN_K; });   // velocità e passo naturali (m/s, m per ciclo)
  const air = act("Jump_Loop", 1), land = act("Jump_Land", 1), punch = act("Punch_Cross", 1), dance = act("Dance_Loop", 1);
  const vlt = act("ClimbUp_1m", 1); if (vlt){ vlt.setLoop(THREE.LoopOnce); vlt.clampWhenFinished = true; }
  const swF = act("Swim_Fwd_Loop", 1), swI = act("Swim_Idle_Loop", 1), drv = act("Driving_Loop", 1), sit = act("Sitting_Idle_Loop", 1);
  // pistola puntata (solo braccia, collo e testa di Pistol_Aim_Neutral), si somma alla camminata
  const aimSrc = A.Pistol_Aim_Neutral && A.Pistol_Aim_Neutral.clip, aimA = aimSrc ? mixer.clipAction(new THREE.AnimationClip("aimUp", aimSrc.duration, aimSrc.tracks.filter(t => /Clavicle|Upperarm|Forearm|_Hand_|Neck|Head/.test(t.name)))) : null;
  if (aimA){ aimA.play(); aimA.setEffectiveWeight(0); }
  const mor = act("Death01", 1); if (mor){ mor.setLoop(THREE.LoopOnce); mor.clampWhenFinished = true; }   // a terra (duello)
  const R = { ph: 0, lift: 0, air: 0, mortW: 0, morto: false, land: 0, landT: 9, punch: 0, punchT: 9, dance: 0, dancing: false, VW: LOC[0] ? LOC[0].v : 1.5, VJ: LOC[1] ? LOC[1].v : 4, VS: LOC[2] ? LOC[2].v : 5.3, sprintW: 0, jogW: 0 };
  const v3 = new THREE.Vector3(), feet = []; model.traverse(o => { if (o.isBone && /CC_Base_[LR]_Foot_/.test(o.name)) feet.push(o); });
  const footY = () => { let m = Infinity; for (const b of feet){ b.getWorldPosition(v3); model.worldToLocal(v3); m = Math.min(m, v3.y); } return m; };
  mixer.update(0); model.updateMatrixWorld(true); const rest = footY();
  R.doPunch = () => { if (punch && R.punchT > .8){ R.punchT = 0; punch.reset(); punch.play(); } };
  R.cade = on => { if (on && !R.morto && mor){ mor.reset(); mor.play(); } R.morto = on; if (!on) R.mortW = 0; };
  R.doVault = ts => { if (!vlt) return; vlt.reset(); vlt.timeScale = ts; vlt.play(); };
  R.update = (dt, vg, inAir, spd = 1, swimming = false, seat = null, clim = null) => {
    const v = vg / spd;   // le soglie delle andature sono sulle velocità naturali; la cadenza segue la velocità vera
    // pesi della locomozione dalla velocità
    const w = LOC.map(() => 0); let wi = 0, stride = LOC[0].st, tt;
    if (v < R.VW){ tt = v / R.VW; wi = 1 - tt; w[0] = tt; stride = LOC[0].st; }
    else if (v < R.VJ){ tt = (v - R.VW) / (R.VJ - R.VW); w[0] = 1 - tt; w[1] = tt; stride = LOC[0].st + (LOC[1].st - LOC[0].st) * tt; }
    else if (v < R.VS){ tt = (v - R.VJ) / (R.VS - R.VJ); w[1] = 1 - tt; w[2] = tt; stride = LOC[1].st + (LOC[2].st - LOC[1].st) * tt; }
    else { w[2] = 1; stride = LOC[2].st; }
    R.jogW = w[1]; R.sprintW = w[2];
    R.ph = (R.ph + dt * Math.max(vg, (1 - wi) * .5) / stride) % 1;   // il passo segue la velocità
    LOC.forEach(x => { x.a.time = R.ph * x.c.d; });
    // in aria, atterraggio, pugno, ballo: si sovrappongono sfumando
    const ease = (x, t, k) => x + (t - x) * Math.min(1, dt * k);
    R.air = ease(R.air, inAir ? 1 : 0, inAir ? 10 : 14);
    R.landT += dt; R.land = R.landT < .45 ? Math.min(1, R.landT / .06) * (1 - Math.max(0, (R.landT - .25) / .2)) * Math.max(.3, 1 - v / 4) : 0;
    R.punchT += dt; R.punch = R.punchT < 1 ? Math.min(1, R.punchT / .1) * Math.min(1, (1 - R.punchT) / .15) : 0;
    if (v > .3 || inAir) R.dancing = false; R.dance = ease(R.dance, R.dancing ? 1 : 0, 6);
    if (land && R.landT < .45) land.time = Math.min(land.getClip().duration, .35 + R.landT * 1.6);
    // nuoto: sostituisce tutta la locomozione (bracciate più svelte quando vai veloce)
    // seduto alla guida: sostituisce tutto (anche il nuoto)
    R.seat = seat ? 1 : ease(R.seat || 0, 0, 8); if (seat) swimming = false;
    if (drv) drv.setEffectiveWeight(R.seat * (seat === "volante" || (!seat && R.seatV) ? 1 : 0)); if (sit) sit.setEffectiveWeight(R.seat * (seat === "manetta" || (!seat && !R.seatV) ? 1 : 0)); if (seat) R.seatV = seat === "volante";
    R.swim = ease(R.swim || 0, swimming && swF ? 1 : 0, 5); const fw = Math.min(1, vg / 1.4);
    const ns = 1 - R.seat;
    if (swF){ swF.setEffectiveWeight(R.swim * fw * ns); swF.timeScale = .75 + Math.min(.7, vg * .22); }
    if (swI) swI.setEffectiveWeight(R.swim * (1 - fw) * ns);
    if (swimming){ R.air = 0; R.land = 0; R.punch = 0; R.dance = 0; }
    const ov = [[air, R.air], [land, R.land], [punch, R.punch], [dance, R.dance]].filter(o => o[0]);
    let O = ov.reduce((a, o) => a + o[1], 0); const k = O > 1 ? 1 / O : 1; O = Math.min(1, O) * (1 - R.swim);
    ov.forEach(o => o[0].setEffectiveWeight(o[1] * k * (1 - R.swim) * (1 - (R.seat || 0)) * (1 - (R.vault || 0))));
    R.vault = ease(R.vault || 0, clim === "vault" && vlt ? 1 : 0, clim === "vault" ? 16 : 8); if (vlt) vlt.setEffectiveWeight(R.vault);
    if (mor){ R.mortW = ease(R.mortW, R.morto ? 1 : 0, 10); mor.setEffectiveWeight(R.mortW); }
    const ks = (1 - R.swim) * (1 - R.seat) * (1 - R.vault) * (1 - R.mortW); O *= (1 - R.seat) * (1 - R.vault);
    if (idle) idle.setEffectiveWeight(wi * (1 - O) * ks); else if (LOC[0]) w[0] += wi;
    LOC.forEach((x, i) => x.a.setEffectiveWeight(w[i] * (1 - O) * ks));
    R.aimW = ease(R.aimW || 0, R.aiming ? 1 : 0, 8); if (aimA) aimA.setEffectiveWeight(R.aimW * 3 * ks * (1 - R.punch));
    mixer.update(dt);
    if (!(R.n = (R.n || 0) + 1) || R.n % 3 === 0){ model.updateMatrixWorld(true); R.liftT = Math.max(0, rest - footY()) * (1 - R.air) * (1 - R.swim) * (1 - R.seat) * (1 - (R.vault || 0)) * (clim ? 0 : 1); }   // i piedi non vanno mai sotto terra
    R.lift += ((R.liftT || 0) - R.lift) * Math.min(1, dt * 20);
  };
  R.landed = () => { R.landT = 0; };
  return R;
}
// le animazioni salvate in JSON tornano clip di three.js
async function loadAnims(){
  try{
    const r = await fetch("gtvenice/animazioni.json?v=5"); const j = await r.json(), A = {};
    for (const c of j.clips) A[c.n] = { d: c.d, s: c.s, clip: new THREE.AnimationClip(c.n, c.d, c.t.map(t =>
      t.b.endsWith(".position") ? new THREE.VectorKeyframeTrack(t.b, t.k, t.v) : new THREE.QuaternionKeyframeTrack(t.b, t.k, t.v))) };
    return A;
  }catch(e){ return null; }
}

const bar = $("#bar i");
const ANIMS = loadAnims();
new GLTFLoader().load("gtvenice/avatar.glb?v=1", async g => {
  model = g.scene; model.traverse(o => { if (o.isMesh){ o.frustumCulled = false; if (o.material && o.material.map) o.material.map.anisotropy = 4; } });
  const A = await ANIMS;
  if (!A){ $("#lt").textContent = "Non riesco a caricare le animazioni. Controlla la connessione e ricarica."; return; }
  shareSkel(model); man.add(model); rig = makeRig(model, g.animations[0], A);
  // le barche della darsena si costruiscono adesso, durante il caricamento, non a gioco iniziato
  if (DU){ /* duello: niente barche né traghetto */ }
  else if (EMB && BR.on){ try{ await brPrep(); }catch(e){ console.warn("br", e); $("#lt").textContent = "Non riesco a preparare la Battle Royale: ricarica la pagina"; return; } }
  else if (EMB){ $("#lt").textContent = "Preparo le barche della darsena…"; await new Promise(r => setTimeout(r, 30)); try{ PRE_BOATS = FLEET.map(boatModel); }catch(e){ PRE_BOATS = null; } try{ PRE_TAXI = boatModel(TAXI_SPEC); }catch(e){ PRE_TAXI = null; }
    try{ await MeshoptSimplifier.ready; LOD.geo = (PRE_BOATS || []).map(t => t ? lodGeo(t) : null); }catch(e){ console.warn(e); }
    $("#lt").textContent = "Preparo barche e persone in giro per Venezia…"; await new Promise(r => setTimeout(r, 30));
    try{ NPC.preBoats = npcBoatDefs().map(boatModel); npcBoatsBuild(); gondNpcBuild(); }catch(e){ console.warn(e); }
    if (Q.l){ let gg = null; for (const B of NPC.boats){ if (B.gond) gg = farMake(B, gg); else farMake(B); } } }
  // le persone in giro usano una copia leggera del personaggio (gtvenice/npc.glb: ~1/6 dei triangoli, texture piccole), stesso scheletro e stesse animazioni
  try{ $("#lt").textContent = "Preparo le persone…"; const lo = await new Promise(ok => new GLTFLoader().load("gtvenice/npc.glb?v=1", ok, undefined, () => ok(null)));
    NPC.src = { scene: lo ? lo.scene : model, idle: (lo && lo.animations[0]) || g.animations[0], A }; if (DU) duAvv(); else { if (!/[?&]nopers=1/.test(location.search)) try{ await personeLoad("gtvenice/persone.glb?v=1"); }catch(e){ console.warn("persone", e); } npcBuildAll(); } }catch(e){ console.warn("npc", e); }
  if (EMB && !NOST){ $("#lt").textContent = "Il traghetto entra in laguna…"; try{ await croLoad(); }catch(e){ console.warn("traghetto", e); } }
  bar.style.width = "100%"; $("#lt").textContent = "Pronto. Benvenuto a Venezia.";
  warmUp(); if (DU) return duPronto(); $("#go").style.display = "block";
}, x => { if (x.total) bar.style.width = Math.round(x.loaded / x.total * 100) + "%"; },
() => { $("#lt").textContent = "Non riesco a caricare il personaggio. Controlla la connessione e ricarica."; });

let playing = false;
$("#cred").onclick = () => $("#load").classList.toggle("cred");
$("#go").onclick = () => { $("#load").style.display = "none"; playing = true; try{ if (BR.on) brLaunch(); else croStart(); }catch(e){ console.warn("inizio", e); } setTimeout(adminGun, 1500); try{ const c = SND.ensure(); if (c && c.state === "suspended") c.resume(); }catch(e){} hint(matchMedia("(pointer:coarse)").matches ? "Pollice a sinistra per muoverti, trascina a destra per girare e mirare, tocca lo schermo per colpire" : "W A S D per muoverti, Maiusc per correre, trascina per girare la visuale", 4200); };

/* ---------- dove si può camminare: acqua, case, ponti (come il videogioco di Naviga) ---------- */
const GMT_Z = 14, GMT_S = 1536, GMT = new Map(), GMISS = new Map();
let gmL = null, gmR = null;   // il coseno si ricalcola solo se la latitudine cambia di oltre 10 cm (si chiama migliaia di volte per fotogramma)
const gmM = lat => gmL !== null && Math.abs(lat - gmL) < 1e-6 ? gmR : (gmL = lat, gmR = { y: 111320, x: 111320 * Math.cos(lat * Math.PI / 180) });
const gmOff = (p, hdg, d) => { const r = hdg * Math.PI / 180, k = gmM(p.lat); return { lat: p.lat + Math.cos(r) * d / k.y, lng: p.lng + Math.sin(r) * d / k.x }; };
function tileOf(lat, lng){ const n = 1 << GMT_Z, fx = (lng + 180) / 360 * n, r = lat * Math.PI / 180, fy = (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n; return { tx: Math.floor(fx), ty: Math.floor(fy), fx, fy }; }
/* cavana dei Vigili del Fuoco (VVF in app.js): dentro la pianta della casa c'è acqua (1) e in fondo la banchina (4 = si cammina); si entra in barca dagli archi */
const CAV = {};
// squero di San Trovaso: coordinate locali (x lungo la riva, z verso il rio) e zona dove contano solo i muri del modello
const SQK = {};
function squLocal(p){ if (!SQK.k){ SQK.k = gmM(SQU.O[0]); SQK.c = Math.cos(SQU.a * Math.PI / 180); SQK.s = Math.sin(SQU.a * Math.PI / 180); } const e = (p.lng - SQU.O[1]) * SQK.k.x, n = (p.lat - SQU.O[0]) * SQK.k.y; return { x: e * SQK.c + n * SQK.s, z: e * SQK.s - n * SQK.c }; }
const squOn = () => EMB && typeof SQU !== "undefined" && SQU.on;
function squBits(p){ if (!squOn() || Math.abs(p.lat - SQU.O[0]) > .0006 || Math.abs(p.lng - SQU.O[1]) > .0008) return 0; const { x, z } = squLocal(p); return x > -.8 && x < 27.8 && z > -28.7 && z < (x > 20.9 ? 1.9 : .15) ? 4 : 0; }
// dentro la tesa e il passaggio la telecamera resta tra i muri
function squR(R){ if (!squOn() || Math.abs(S.lat - SQU.O[0]) > .0006 || Math.abs(S.lng - SQU.O[1]) > .0008) return R; const q = squLocal(S), tesa = q.x > -.6 && q.x < 5.55 && q.z < -14 && q.z > -27.3, pas = q.x > 6.6 && q.x < 9 && q.z < -23.8 && q.z > -28; if (!tesa && !pas) return R;
  for (let d = .4; d < R; d += .15){ const p = squLocal(gmOff(gmOff(S, (S.yaw + 90) % 360, SHOULDER * Math.min(1, d / 2.1)), (S.yaw + 180) % 360, d)); if (tesa ? p.z < -14 && (p.x < -.4 || p.x > 5.35 || p.z < -27) : p.z < -23.9 && p.z > -27.8 && (p.x < 6.85 || p.x > 8.75)) return Math.max(.6, d - .15); } return R; }
// davanti alla porta del campanile di San Marco c'è la pianta della Loggetta (non disegnata): lì si cammina, altrimenti il portale non si raggiunge
function cmpBits(p){ if (!cmpOn() || Math.abs(p.lat - 45.43405) > .0004 || Math.abs(p.lng - 12.33908) > .0005) return 0; const { x, z } = cmpLocal(p); return Math.abs(x) < 9.5 && z > SMK_CAMP.s / 2 + .45 && z < SMK_CAMP.s / 2 + 14.5 ? 4 : 0; }
function cavBits(p){ return squBits(p) || cmpBits(p) || cavBits0(p); }
function cavBits0(p){ if (!EMB || typeof VVF === "undefined" || !VVF.det) return 0; if (!CAV.o){ const a = vvfLL(0, 0), b = vvfLL(1, 0); CAV.o = a; CAV.k = gmM(a[1]); CAV.u = [(b[0] - a[0]) * CAV.k.x, (b[1] - a[1]) * CAV.k.y]; }
  const e = (p.lng - CAV.o[0]) * CAV.k.x, n = (p.lat - CAV.o[1]) * CAV.k.y; if (e * e + n * n > 1800) return 0; const s = e * CAV.u[0] + n * CAV.u[1], z = e * CAV.u[1] - n * CAV.u[0];
  if (s < 2.6 || s > 32.7) return 0; if (z <= 1.6 && z > -10.6) return z > -1.1 && !VVF.arc.some(c => Math.abs(s - c) < 2.6) ? 0 : 1; return z <= -10.6 && z > -12.9 ? 4 : 0; }
// dentro la cavana la telecamera non passa attraverso i muri: distanza massima dietro al personaggio
function cavR(R){ if (!EMB || !CAV.o || !VVF.det) return R; let dentro = false; if (Math.hypot((S.lng - CAV.o[0]) * CAV.k.x, (S.lat - CAV.o[1]) * CAV.k.y) > 50) return R;
  for (let d = 0; d < R + .4; d += .25){ const q = gmOff(S, (S.yaw + 180) % 360, d), e = (q.lng - CAV.o[0]) * CAV.k.x, n = (q.lat - CAV.o[1]) * CAV.k.y, s = e * CAV.u[0] + n * CAV.u[1], z = e * CAV.u[1] - n * CAV.u[0], in_ = s > 2.7 && s < 32.6 && z > -12.7 && z < -.2;
    if (in_) dentro = true; else if (dentro) return z > -.2 ? R : Math.max(.7, Math.min(R, d - .35)); } return R; }
function bits(p){ if (BASIN && basinHas(p)) return 1; const cv = cavBits(p); if (cv) return cv; const t = tileOf(p.lat, p.lng), m = GMT.get(t.tx + "/" + t.ty); if (!m) return null;
  return m[Math.min(GMT_S - 1, Math.floor((t.fy - t.ty) * GMT_S)) * GMT_S + Math.min(GMT_S - 1, Math.floor((t.fx - t.tx) * GMT_S))]; }
// 1 = acqua, 2 = casa, 4 = ponte o sottoportego (si passa sempre); tessera non pronta = si passa
function walkable(p){ if (onPier(p)) return true; const b = bits(p); if (b === null) return true; if (b & 4) return true; return !(b & 3); }
// si passa camminando o nuotando: bloccano solo le case e gli scafi delle barche
function passable(p){ if (onPier(p)) return true; if (boats.length && boats.some(B => boatDistP(B, p) < .15)) return false; const b = bits(p); if (b === null) return true; if (b & 4) return true; return !(b & 2) || !!(b & 1); }
function inWater(p){ if (HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in) return false; if (onPier(p)) return false; const b = bits(p); if (b === null || (b & 4)) return false;
  // si nuota dove si vede l'acqua: i contorni veri (poligoni di waterBuild), o la griglia smussata se i poligoni non ci sono
  const V = typeof WATER !== "undefined" && WATER.vec; if (V){ const x = (p.lng - V.lng) * V.kx, y = (p.lat - V.lat) * V.ky;
    if (Math.abs(x) < V.M - 1 && Math.abs(y) < V.M - 1){ for (const w of V.W){ const bb = w.bb; if (x < bb[0] || x > bb[2] || y < bb[1] || y > bb[3]) continue; if (pip(w.R, x, y)) return true; } return false; } }
  const Fg = typeof WATER !== "undefined" && WATER.F; if (Fg){ const fi = ((p.lng - Fg.lng) * Fg.kx + Fg.half) / Fg.C, fj = (Fg.half - (p.lat - Fg.lat) * Fg.ky) / Fg.C;
    if (fi > 0 && fj > 0 && fi < Fg.V - 1 && fj < Fg.V - 1){ const i = fi | 0, j = fj | 0, u = fi - i, v = fj - j, F = Fg.F, V2 = Fg.V;
      return ((F[j * V2 + i] * (1 - u) + F[j * V2 + i + 1] * u) * (1 - v) + (F[(j + 1) * V2 + i] * (1 - u) + F[(j + 1) * V2 + i + 1] * u) * v) >= .5; } }
  return !!(b & 1); }
// passerelle della darsena: rettangoli percorribili sopra l'acqua (c = centro, out = direzione verso il largo, hl = mezza lunghezza, hw = mezza larghezza)
const PIERS = [];
// specchio d'acqua della darsena: nel gioco qui c'è sempre acqua (in Naviga è stata tolta perché è privata e non deve dare indicazioni)
let BASIN = null, DARS = null, PRE_TAXI = null, DARS_P = null;
const TM = { n: 0, npc: 0, nb: 0, occ: 0 };
/* ---------- passi: suono sintetizzato a ogni appoggio del piede (masegni; legno sulle passerelle), più forte e secco correndo ---------- */
const STEPS = { ph: null, fx: null };
const STEP_VOL = .18;   // volume dei passi (prima 1, poi .4: ancora troppo forti per Pietro)
function stepFx(){ const c = SND.ensure(); if (!c) return null; if (!STEPS.fx){ STEPS.fx = c.createGain(); STEPS.fx.gain.value = STEP_VOL; STEPS.fx.connect(SND.bus || c.destination); } return STEPS.fx; }
function footstep(run, wood){
  const out = stepFx(); if (!out || !SND.on || !SND.noise) return; const c = SND.ctx, t = c.currentTime;
  const s = c.createBufferSource(); s.buffer = SND.noise; const bp = c.createBiquadFilter(); bp.type = "bandpass";
  bp.frequency.value = (wood ? 520 : 1300) * (.85 + Math.random() * .3) * (run ? 1.25 : 1); bp.Q.value = wood ? 2.2 : 1.1;
  const g = c.createGain(), v = (run ? .32 : .16) * (.8 + Math.random() * .4); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .004); g.gain.exponentialRampToValueAtTime(.001, t + (run ? .07 : .1));
  s.connect(bp); bp.connect(g); g.connect(out); s.start(t, Math.random() * 1.5, .14);
  // colpo sordo del tallone
  const o = c.createOscillator(); o.type = "sine"; o.frequency.setValueAtTime(wood ? 140 : 95, t); o.frequency.exponentialRampToValueAtTime(50, t + .06);
  const og = c.createGain(); og.gain.setValueAtTime(run ? .35 : .18, t); og.gain.exponentialRampToValueAtTime(.001, t + .07); o.connect(og); og.connect(out); o.start(t); o.stop(t + .08);
}
function stepTick(){
  if (!rig || !SND.ctx || !playing){ return; }
  const ph = rig.ph, prev = STEPS.ph; STEPS.ph = ph;
  if (prev === null || SK.on || S.boat || S.swim || S.cl || S.y > .02 || S.v < .35) return;
  const hit = x => (prev < x && ph >= x) || (prev > ph && (x > prev || x <= ph));
  if (hit(.08) || hit(.58)) footstep(S.v > rig.VJ * SPD * .7, !!onPier(S));
}
/* ---------- suoni d'ambiente: onde dell'acqua (sciacquio sulle rive e sullo scafo) e motori delle barche che passano vicino ----------
   Onde: rumore filtrato con un'onda lenta che sale e scende + colpetti d'acqua a caso; forti a bordo o a nuoto, vicino all'acqua a piedi, niente lontano.
   Motori: fino a 3 voci per le barche a motore più vicine (NPC, Alilaguna, pattuglie, rimozione, Battle Royale) entro 90 m, volume con la distanza,
   giri con la velocità e effetto Doppler (più acuto quando si avvicina, più grave quando si allontana). */
const AMB = { on: false, w: null, wet: 0, slapT: 0, scanT: 0, voices: [], t: 0 };
const AMB_VOL = { wave: .055, eng: .17 };   // onde −75% (Pietro)
function ambInit(){
  const c = SND.ensure(); if (!c || AMB.on) return !!c; AMB.on = true; const out = SND.bus || c.destination;
  // onde: due rumori (basso e sciacquio) con volumi mossi da ambTick
  const nz = (type, f, q) => { const src = c.createBufferSource(); src.buffer = SND.noise; src.loop = true; src.playbackRate.value = .7 + Math.random() * .2;
    const fl = c.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = c.createGain(); g.gain.value = 0; src.connect(fl); fl.connect(g); g.connect(out); src.start(0, Math.random()); return { src, fl, g }; };
  AMB.w = { lo: nz("lowpass", 320, .6), hi: nz("bandpass", 900, .7), ph: Math.random() * 9 };
  AMB.fx = c.createGain(); AMB.fx.gain.value = 1; AMB.fx.connect(out);
  const re = new Float32Array(20), im = new Float32Array(20); for (let k = 1; k < 20; k++) im[k] = Math.pow(.7, k); AMB.pw = c.createPeriodicWave(re, im);
  for (let i = 0; i < 3; i++){ const o = c.createOscillator(); o.setPeriodicWave(AMB.pw); o.frequency.value = 40;
    const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 500; lp.Q.value = .8;
    const am = c.createGain(); am.gain.value = 1; const lfo = c.createOscillator(); lfo.type = "triangle"; lfo.frequency.value = 9; const lg = c.createGain(); lg.gain.value = .25; lfo.connect(lg); lg.connect(am.gain);
    const g = c.createGain(); g.gain.value = 0; o.connect(lp); lp.connect(am); am.connect(g); g.connect(AMB.fx); o.start(); lfo.start();
    AMB.voices.push({ o, lp, g, lfo, B: null, d0: 0 }); }
  return true; }
// colpetto d'acqua contro la riva o lo scafo
function ambSlap(v){ const c = SND.ctx; if (!c || !SND.noise) return; const t = c.currentTime, s = c.createBufferSource(); s.buffer = SND.noise;
  const bp = c.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.value = 350 + Math.random() * 700; bp.Q.value = 1.6;
  const g = c.createGain(), d = .12 + Math.random() * .25; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + .03); g.gain.exponentialRampToValueAtTime(.001, t + d);
  s.connect(bp); bp.connect(g); g.connect(AMB.fx); s.start(t, Math.random() * 1.5, d + .05); }
function ambBoats(){ const L = [];
  const add = (B, kind) => { if (B && B.lat && !B.sink && !B.gone && !B.dead && !B.gond && !(B.dv && B.dv.oar) && B !== S.boat) L.push([B, kind]); };
  if (BR.on){ for (const o of BR.npcs || []) if (o.alive && o.st === "boat") add(o, o.kind === "cof" ? 70 : 40); return L; }
  for (const B of NPC.boats) if (B.placed) add(B, (B.dv && B.dv.hp) || 60);
  for (const A of ALI.list) add(A, 400);
  for (const C of MIS.cops || []) add(C, 150); for (const C of RIC.cops) add(C, 150);
  if (MIS.pat) add(MIS.pat, 40);
  for (const B of boats) if (Math.abs(B.v || 0) > .5) add(B, (B.dv && B.dv.hp) || 60);
  return L; }
function ambTick(dt, now){
  if (!SND.ctx || !playing) return; if (!AMB.on && !ambInit()) return;
  const c = SND.ctx, t = c.currentTime, on = SND.on && !HOUSE.in && !BIA.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in, k = gmM(S.lat);
  // quanta acqua c'è attorno (ogni 0,5 s, 16 punti a 3 e 8 m)
  if (now - AMB.scanT > 500){ AMB.scanT = now; let w = 0, n = 0;
    for (const r of [3, 8]) for (let a = 0; a < 360; a += 45){ const p = gmOff(S, a, r), b = bits(p); n++; if (b !== null && (b & 1) && !(b & 4)) w++; }
    AMB.wet = S.boat || S.swim ? 1 : Math.min(1, w / n * 1.6); }
  // onde: respiro lento (5-8 s) + piccolo mosso; più forte in barca veloce e a nuoto
  AMB.w.ph += dt; const ph = AMB.w.ph, sw = .55 + .3 * Math.sin(ph * .9) + .15 * Math.sin(ph * 2.3 + 1);
  const vb = S.boat ? Math.min(1, Math.abs(S.boat.v || 0) / 12) : 0, base = on ? AMB.wet * AMB_VOL.wave : 0;
  AMB.w.lo.g.gain.setTargetAtTime(base * sw * (S.boat ? .7 : 1), t, .3);
  AMB.w.hi.g.gain.setTargetAtTime(base * .45 * Math.max(0, sw - .3) * (1 - .5 * vb), t, .25);
  AMB.w.hi.fl.frequency.setTargetAtTime(700 + 500 * sw, t, .3);
  if (on && AMB.wet > .2 && now > AMB.slapT){ AMB.slapT = now + 350 + Math.random() * (S.boat ? 900 : 1800); if (!S.boat || Math.abs(S.boat.v || 0) < 4) ambSlap(.0175 * AMB.wet * (S.swim ? 1.4 : 1)); }
  // motori vicini: le 3 barche più vicine entro 90 m
  const L = ambBoats().map(([B, hp]) => { const e = (B.lng - S.lng) * k.x, n = (B.lat - S.lat) * k.y; return { B, hp, e, n, d: Math.hypot(e, n) }; }).filter(o => o.d < 90).sort((a, b) => a.d - b.d).slice(0, 3);
  const used = new Set();
  for (const V of AMB.voices){ const o = L.find(x => x.B === V.B && !used.has(x)); if (o){ used.add(o); V.cur = o; } else V.cur = null; }
  for (const V of AMB.voices) if (!V.cur){ const o = L.find(x => !used.has(x)); if (o){ used.add(o); V.cur = o; V.B = o.B; V.d0 = o.d; } else V.B = null; }
  for (const V of AMB.voices){ const o = V.cur;
    if (!o || !on){ V.g.gain.setTargetAtTime(0, t, .4); continue; }
    const B = o.B, v = Math.abs(B.v || 0), vm = B.vmax || 14, rn = Math.min(1, v / vm), big = o.hp >= 300;
    const vr = dt > 0 ? (V.d0 - o.d) / dt : 0; V.d0 = o.d; const dop = Math.max(.8, Math.min(1.25, 343 / (343 - Math.max(-60, Math.min(60, vr)))));
    const rpm = (big ? 700 : 900) + (big ? 1500 : 4800) * rn, cyl = big ? 6 : (o.hp > 100 ? 6 : 3), fire = rpm / 60 * cyl / 2 * dop;
    V.o.frequency.setTargetAtTime(Math.max(18, fire), t, .08); V.lfo.frequency.setTargetAtTime(3 + 6 * rn, t, .2);
    V.lp.frequency.setTargetAtTime((big ? 260 : 380) + 1400 * rn * Math.max(.2, 1 - o.d / 90), t, .15);
    const pw = .4 + .6 * Math.log10(o.hp / 30 + 1), g = AMB_VOL.eng * pw * (.25 + .75 * rn) * Math.min(1, 6 / Math.max(6, o.d)) * Math.max(0, 1 - o.d / 90);
    V.g.gain.setTargetAtTime(v < .3 ? g * .3 : g, t, .15); }
}
/* ---------- strade del Lido per le macchine (dati/strade-lido.json, OpenStreetMap) e supercar da guidare ----------
   Strade: vie per auto tra l'aeroporto Nicelli e Santa Maria Elisabetta (terziarie, residenziali, di servizio…) come nastri d'asfalto con le
   righe bianche, disegnate entro ~450 m da te e rifatte ogni 80 m. Supercar: «Race Future» del Car Kit di Kenney (CC0), una davanti
   all'aeroporto Nicelli e una a Santa Maria Elisabetta; si guida con la stessa levetta delle barche (su = gas, giù = freno/retro, lati = sterzo). */
const ROAD = { d: null, segs: null, grid: null, g: null, lat: 0, lng: 0, O: { lat: 45.422, lng: 12.377 }, kx: 111320 * Math.cos(45.422 * Math.PI / 180), ky: 111320 };
const ROAD_BOX = [12.362, 45.412, 12.392, 45.432];
fetch("dati/strade-lido.json?v=1").then(r => r.json()).then(d => { ROAD.d = d; roadIndex(); }).catch(() => {});
function roadIndex(){ const R = ROAD, segs = [], grid = new Map(), C = 20;
  R.d.r.forEach(([w, br, ow, g]) => { for (let i = 1; i < g.length; i++){ const ax = (g[i - 1][1] - R.O.lng) * R.kx, ay = (g[i - 1][0] - R.O.lat) * R.ky, bx = (g[i][1] - R.O.lng) * R.kx, by = (g[i][0] - R.O.lat) * R.ky;
    const s = segs.length; segs.push([ax, ay, bx, by, w / 2, ow, i === 1, i === g.length - 1]);
    for (let x = Math.floor((Math.min(ax, bx) - 8) / C); x <= Math.floor((Math.max(ax, bx) + 8) / C); x++) for (let y = Math.floor((Math.min(ay, by) - 8) / C); y <= Math.floor((Math.max(ay, by) + 8) / C); y++){ const k = x + "," + y; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(s); } } });
  R.segs = segs; R.grid = grid; }
// sei su una strada? (distanza dal tratto più vicino minore della mezza larghezza + 0,4 m)
function roadAt(p){ const R = ROAD; if (!R.grid) return false; const x = (p.lng - R.O.lng) * R.kx, y = (p.lat - R.O.lat) * R.ky, l = R.grid.get(Math.floor(x / 20) + "," + Math.floor(y / 20)); if (!l) return false;
  for (const s of l){ const [ax, ay, bx, by, hw] = R.segs[s], dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / L));
    if (Math.hypot(ax + dx * t - x, ay + dy * t - y) < hw + .4) return true; } return false; }
function roadNearBox(){ return S.lng > ROAD_BOX[0] - .005 && S.lng < ROAD_BOX[2] + .005 && S.lat > ROAD_BOX[1] - .004 && S.lat < ROAD_BOX[3] + .004; }
function roadBuild(){
  const R = ROAD; if (R.g){ scene.remove(R.g); R.g.traverse(o => o.geometry && o.geometry.dispose()); R.g = null; }
  R.lat = S.lat; R.lng = S.lng; if (!roadNearBox()) return;
  const ox = (S.lng - R.O.lng) * R.kx, oy = (S.lat - R.O.lat) * R.ky, A = [], Ln = [], quad = (arr, p, y) => { arr.push(p[0], y, -p[1], p[2], y, -p[3], p[4], y, -p[5], p[0], y, -p[1], p[4], y, -p[5], p[6], y, -p[7]); };
  for (const [ax0, ay0, bx0, by0, hw, ow, st, en] of R.segs){ const ax = ax0 - ox, ay = ay0 - oy, bx = bx0 - ox, by = by0 - oy;
    if (Math.min(Math.hypot(ax, ay), Math.hypot(bx, by)) > 470) continue;
    const L = Math.hypot(bx - ax, by - ay); if (L < .05) continue; const ux = (bx - ax) / L, uy = (by - ay) / L, nx = -uy, ny = ux;
    quad(A, [ax + nx * hw, ay + ny * hw, bx + nx * hw, by + ny * hw, bx - nx * hw, by - ny * hw, ax - nx * hw, ay - ny * hw], .02);
    // giunto tondo sull'estremo (così le curve e gli incroci non hanno buchi)
    for (let k = 0; k < 10; k++){ const a0 = k * Math.PI / 5, a1 = (k + 1) * Math.PI / 5; A.push(bx, .02, -by, bx + Math.cos(a1) * hw, .02, -(by + Math.sin(a1) * hw), bx + Math.cos(a0) * hw, .02, -(by + Math.sin(a0) * hw)); }
    if (st) for (let k = 0; k < 10; k++){ const a0 = k * Math.PI / 5, a1 = (k + 1) * Math.PI / 5; A.push(ax, .02, -ay, ax + Math.cos(a1) * hw, .02, -(ay + Math.sin(a1) * hw), ax + Math.cos(a0) * hw, .02, -(ay + Math.sin(a0) * hw)); }
    // righe: tratteggio in mezzo sulle strade a doppio senso larghe, righe continue ai bordi sulle strade grandi
    const line = (off, w, dash) => { for (let s = 0; s < L; s += dash ? 6 : L){ const e = Math.min(L, s + (dash ? 3 : L)), p0x = ax + ux * s + nx * off, p0y = ay + uy * s + ny * off, p1x = ax + ux * e + nx * off, p1y = ay + uy * e + ny * off;
      quad(Ln, [p0x + nx * w, p0y + ny * w, p1x + nx * w, p1y + ny * w, p1x - nx * w, p1y - ny * w, p0x - nx * w, p0y - ny * w], .03); } };
    if (hw >= 2.9 && !ow) line(0, .07, true);
    if (hw >= 3.4){ line(hw - .35, .06, false); line(-hw + .35, .06, false); } }
  if (!A.length) return;
  const G = new THREE.Group(), mk = (arr, mat, ro) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(arr, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = ro; G.add(m); };
  if (!R.mat){ R.mat = new THREE.MeshLambertMaterial({ color: 0x3c3f43, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    R.lmat = new THREE.MeshLambertMaterial({ color: 0xeeeeea, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); }
  mk(A, R.mat, -2); if (Ln.length) mk(Ln, R.lmat, -2);
  R.g = G; scene.add(G);
}
function roadTick(){ const R = ROAD; if (!R.segs) return; const k = gmM(S.lat), d = Math.hypot((S.lat - R.lat) * k.y, (S.lng - R.lng) * k.x);
  if ((!R.g && roadNearBox() && d > 5) || d > 80){ roadBuild(); }
  if (R.g) R.g.position.set((R.lng - S.lng) * k.x, 0, -(R.lat - S.lat) * k.y); }
// supercar
const CAR_K = 1.7 * MAN_K;
const CARS = { glb: null, list: [], spawned: false };
const CAR_SPOTS = [{ lat: 45.426538, lng: 12.381666, h: 52.8, at: "aeroporto Nicelli" }, { lat: 45.418052, lng: 12.369854, h: 81.2, at: "Santa Maria Elisabetta" }];
const CAR_SND = { t: 4, cyl: 8, idle: 950, max: 8000, rough: .12, dark: .3 };
new GLTFLoader().load("gtvenice/supercar.glb?v=1", g => { CARS.glb = g.scene; }, undefined, () => {});
function carSpawn(){ if (CARS.spawned || !CARS.glb || NOST) return; CARS.spawned = true;
  CAR_SPOTS.forEach(sp => { const m = CARS.glb.clone(true), G = new THREE.Group(), inner = new THREE.Group(); inner.add(m); inner.rotation.y = Math.PI / 2; m.scale.setScalar(CAR_K); G.add(inner); G.visible = false; scene.add(G);
    m.traverse(o => { if (o.isMesh){ o.castShadow = false; if (o.material && o.material.isMeshStandardMaterial){ o.material = o.material.clone(); o.material.metalness = .35; o.material.roughness = .35; } } });
    const wh = {}; ["front-left", "front-right", "back-left", "back-right"].forEach(n => { const w = m.getObjectByName("wheel-" + n); if (w){ w.rotation.order = "YXZ"; wh[n] = w; } });
    CARS.list.push({ car: true, name: "Supercar", lat: sp.lat, lng: sp.lng, h: sp.h, v: 0, thr: 0, steer: 0, vent: 0, g: G, inner, wh, L: 2.66 * CAR_K, Bw: 1.2 * CAR_K, vmax: 330 / 3.6, dv: { snd: CAR_SND, hp: 620 }, home: sp }); }); }
function carTick(dt){
  if (!CARS.spawned){ carSpawn(); return; } const k = gmM(S.lat);
  for (const C of CARS.list){ const e = (C.lng - S.lng) * k.x, n = (C.lat - S.lat) * k.y, d = Math.hypot(e, n); C.g.visible = d < 400; if (!C.g.visible) continue;
    C.g.position.set(e, 0, -n); C.g.rotation.y = (90 - C.h) * Math.PI / 180;
    // assetto: si siede in accelerazione, si inclina in curva
    C.inner.rotation.z = (C.inner.rotation.z || 0) + ((C.acc || 0) * -.004 - (C.inner.rotation.z || 0)) * Math.min(1, dt * 5);
    C.inner.rotation.x = (C.inner.rotation.x || 0) + (C.steer * C.v * .004 - (C.inner.rotation.x || 0)) * Math.min(1, dt * 5);
    const spin = C.v / (.3 * CAR_K) * dt; for (const n2 in C.wh){ const w = C.wh[n2]; w.rotation.x += spin; if (n2.startsWith("front")) w.rotation.y = C.steer; } } }
function carBlocked(p){ const b = bits(p); if (roadAt(p)) return false; if (b === null) return true; if (b & 4) return false; return !!(b & 2) || !!(b & 1); }
function carDrive(C, dt, ix, iy){
  const onR = roadAt(C), vtop = onR ? C.vmax : 70 / 3.6; let a = 0;
  if (iy > .05) a = C.v < -.3 ? 14 * iy : iy * (C.v < 28 ? 10 : 10 * 28 / C.v);   // 0-100 in ~3 s
  else if (iy < -.05) a = C.v > .3 ? 14 * iy : 5 * iy;                               // freno, poi retromarcia
  C.thr = Math.max(0, iy); C.acc = a;
  C.v += a * dt; const drag = (iy > .05 ? 0 : .8) + .00045 * C.v * C.v + (onR ? 0 : 2.2); if (Math.abs(C.v) < drag * dt) C.v = 0; else C.v -= Math.sign(C.v) * drag * dt;
  C.v = Math.max(-25 / 3.6, C.v); if (C.v > vtop) C.v = Math.max(vtop, C.v - 9 * dt);
  const maxS = .6 / (1 + Math.abs(C.v) / 12); C.steer += (ix * maxS - C.steer) * Math.min(1, dt * 6);
  C.h = (C.h + C.v / (1.52 * CAR_K) * Math.tan(C.steer) * dt * 180 / Math.PI + 360) % 360;
  const nx = gmOff(C, C.h, C.v * dt), nose = gmOff(nx, C.h, Math.sign(C.v || 1) * C.L * .48);
  if (!carBlocked(nx) && !carBlocked(nose)){ C.lat = nx.lat; C.lng = nx.lng; }
  else { const sp = Math.abs(C.v); if (sp > 8){ try{ hurt((sp * 3.6 - 30) / 90, "auto"); }catch(e){} if (navigator.vibrate) try{ navigator.vibrate(60); }catch(e){} } C.v *= -.25; }
  // investire i passanti
  if (Math.abs(C.v) > 3){ const k = gmM(C.lat); for (const n of NPC.peds){ if (!n.placed || !n.alive) continue; if (Math.hypot((n.lat - C.lat) * k.y, (n.lng - C.lng) * k.x) < C.L * .5){ try{ npcDamage(n, 100); }catch(e){} } } }
  S.lat = C.lat; S.lng = C.lng; S.hdg = C.h; S.v = 0;
}
function carEnter(C){ S.car = C; S.v = 0; S.y = S.vy = 0; S.swim = false; S.hdg = S.yaw = C.h; man.visible = false; if (S.cam){ S.cam.lat = C.lat; S.cam.lng = C.lng; }
  document.documentElement.classList.add("gtvCar"); try{ SND.start(C).catch(() => {}); }catch(e){} hint("Al volante della supercar: levetta su per accelerare, giù per frenare, ai lati per sterzare", 3200); boardShown = ""; boardTick(); }
function carExit(){ const C = S.car; if (!C || Math.abs(C.v) > 2) return; try{ SND.stop(); }catch(e){} S.car = null; C.v = 0; C.thr = 0; C.steer = 0; man.visible = true;
  let to = null; for (const side of [-90, 90]) for (const r of [C.Bw / 2 + .8, C.Bw / 2 + 1.6]){ const q = gmOff(C, (C.h + side + 360) % 360, r); if (!to && bits(q) !== null && !blockedAt(q, 0) && !inWater(q)) to = q; }
  if (!to) to = gmOff(C, (C.h + 270) % 360, C.Bw / 2 + .8);
  S.lat = to.lat; S.lng = to.lng; S.hdg = S.yaw = C.h; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
  document.documentElement.classList.remove("gtvCar"); hint("Sei sceso dalla macchina"); boardShown = ""; boardTick(); }
/* ---------- schei: i soldi del giocatore (in alto a destra, accanto alla velocità; salvati sul telefono e, con l'account, sugli altri telefoni) ---------- */
S.schei = Math.max(0, Math.round(+store.get("ln_gtv_schei", 50) || 0));
function scheiShow(){ const el = $("#scheiV"); if (el) el.textContent = S.schei.toLocaleString("it-IT"); }
function coinSnd(up){ const c = SND.ensure(); if (!c || !SND.on) return; const out = stepFx(), t = c.currentTime;
  (up ? [1320, 1760, 2350] : [520, 390]).forEach((f, i) => { const o = c.createOscillator(), g = c.createGain(); o.type = up ? "triangle" : "square"; o.frequency.value = f;
    g.gain.setValueAtTime(0, t + i * .07); g.gain.linearRampToValueAtTime(up ? .12 : .05, t + i * .07 + .005); g.gain.exponentialRampToValueAtTime(.001, t + i * .07 + .25); o.connect(g); g.connect(out); o.start(t + i * .07); o.stop(t + i * .07 + .3); }); }
function addSchei(n){ n = Math.round(n); if (!n) return 0; if (n < 0) n = -Math.min(S.schei, -n); S.schei += n; store.set("ln_gtv_schei", S.schei); scheiShow(); coinSnd(n > 0);
  const f = document.createElement("div"); f.className = "scheiFly" + (n < 0 ? " neg" : ""); f.textContent = (n > 0 ? "+" : "") + n; $("#schei").appendChild(f); setTimeout(() => f.remove(), 1600);
  const p = $("#schei"); p.classList.remove("pop"); void p.offsetWidth; p.classList.add("pop"); return n; }
scheiShow();
const lootAmount = () => 5 + Math.round(195 * Math.pow(Math.random(), 3));   // 5-200 schei, i bottini grossi sono rari
/* ---------- taxi: a bordo del taxi il gioco trova un cliente che aspetta su una riva (colonna gialla + linea viola);
   lo raccogli fermandoti vicino, solo allora scopri dove vuole andare; arrivato, paga da 50 a 160 schei secondo la distanza ---------- */
const TAXI = { st: null, cust: null, dest: null, n: null, next: 0, beam: null };
const isTaxi = B => !!B && /taxi/i.test(B.name || "");
function taxiSpot(from, r0, r1){
  const k = gmM(from.lat), L = (typeof RIVE !== "undefined" && Array.isArray(RIVE)) ? RIVE : [];
  const ok = L.filter(r => { const d = Math.hypot((r.lat - from.lat) * k.y, (r.lng - from.lng) * k.x); return d >= r0 && d <= r1; });
  if (ok.length){ const r = ok[Math.random() * ok.length | 0]; return { lat: r.lat, lng: r.lng, name: r.n || r.rio || "riva" }; }
  for (let t = 0; t < 80; t++){ const p = gmOff(from, Math.random() * 360, r0 + Math.random() * (Math.min(r1, 450) - r0));
    if (landOk(p) && [0, 60, 120, 180, 240, 300].some(a => waterOk(gmOff(p, a, 3.5)))) return { lat: p.lat, lng: p.lng, name: "" }; }
  return null;
}
// riva vera per il taxi: punto d'acqua con spazio per la barca (acqua a 2,5 m tutto attorno) più vicino al punto, entro 45 m,
// e il cliente a terra a meno di 4 m da lì. Serve che le tessere ci siano: senza, null (si riprova); nessun posto adatto, false.
function taxiShore(p){
  if (bits(p) === null) return null;
  for (let r = 0; r <= 45; r += 1.5) for (let a = 0; a < 360; a += Math.max(10, 90 / Math.max(r, 1))){ const w = r ? gmOff(p, a, r) : p;
    if (!waterOk(w) || ![0, 90, 180, 270].every(b => waterOk(gmOff(w, b, 2.5)))) continue;
    for (let rr = 2.5; rr <= 6; rr += .5) for (let b = 0; b < 360; b += 20){ const q = gmOff(w, b, rr); if (landOk(q) && waterOk(gmOff(q, (b + 180) % 360, 1.5))) return { lat: q.lat, lng: q.lng, w }; } }
  return false;
}
function taxiSnap(tg, now){
  if (!tg || tg.w || now < (tg.snapT || 0)) return; tg.snapT = now + 1000;
  const s = taxiShore(tg.p0 || (tg.p0 = { lat: tg.lat, lng: tg.lng })); if (s === null) return;
  if (s === false){ tg.bad = true; return; }
  tg.lat = s.lat; tg.lng = s.lng; tg.w = s.w; if (TAXI.st && tg === (TAXI.st === "pick" ? TAXI.cust : TAXI.dest)) taxiMark(s.w);
  if (tg === TAXI.cust && TAXI.n){ TAXI.n.lat = s.lat; TAXI.n.lng = s.lng; }
}
function taxiBeam(){ if (TAXI.beam) return TAXI.beam; const m = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 40, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0xffc400, transparent: true, opacity: .5, depthWrite: false, side: THREE.DoubleSide }));
  m.visible = false; scene.add(m); return TAXI.beam = m; }
function taxiNew(){
  const p = taxiSpot(S, 120, 650); if (!p){ TAXI.next = performance.now() + 4000; return; }
  // il cliente sta a terra accanto all'acqua
  let q = p; for (let r = 0; r <= 6 && !landOk(q); r += 1) for (let a = 0; a < 360; a += 30){ const z = gmOff(p, a, r); if (landOk(z)){ q = z; break; } }
  TAXI.cust = { lat: q.lat, lng: q.lng, name: p.name }; TAXI.st = "pick";
  if (!TAXI.n && NPC.src) try{ TAXI.n = npcMake("ped", 7); }catch(e){}
  if (TAXI.n){ TAXI.n.root.visible = true; TAXI.n.lat = q.lat; TAXI.n.lng = q.lng; TAXI.n.st = "idle"; }
  taxiMark(q); hint("Un cliente ti aspetta" + (p.name ? " a " + p.name : "") + ": vai a prenderlo (colonna gialla)", 3800);
}
function taxiMark(p){ S.wp = { lat: p.lat, lng: p.lng, name: "", taxi: true }; S.route = null; S.wpT = 0; store.set("ln_gtv_wp", null); try{ radarWp(); }catch(e){} }
function taxiCancel(){ TAXI.st = null; TAXI.cust = TAXI.dest = null; if (TAXI.n) TAXI.n.root.visible = false; if (TAXI.beam) TAXI.beam.visible = false; }
function taxiTick(dt, now){
  const B = S.boat;
  if (!isTaxi(B) || B.sink){ if (TAXI.st){ if (TAXI.st === "ride") hint("Il cliente è sceso: niente corsa", 2200); taxiCancel(); S.wp = null; store.set("ln_gtv_wp", null); try{ radarWp(); }catch(e){} } return; }
  if (!TAXI.st){ if (now > TAXI.next) taxiNew(); return; }
  { const t0 = TAXI.st === "pick" ? TAXI.cust : TAXI.dest; taxiSnap(t0, now);
    if (t0.bad){ t0.bad = false; if (TAXI.st === "pick"){ taxiCancel(); taxiNew(); return; } const nd = taxiSpot(TAXI.cust, 350, 2600) || taxiSpot(TAXI.cust, 150, 4000); if (nd){ TAXI.dest = nd; taxiMark(nd); } return; } }
  const k = gmM(S.lat), tg0 = TAXI.st === "pick" ? TAXI.cust : TAXI.dest, tg = tg0.w || tg0, d = Math.hypot((tg.lat - B.lat) * k.y, (tg.lng - B.lng) * k.x), slow = Math.abs(B.v) < 2.2;
  const bm = taxiBeam(); bm.visible = d > 8; bm.position.set((tg.lng - S.lng) * k.x, 20, -(tg.lat - S.lat) * k.y);
  bm.material.color.setHex(TAXI.st === "pick" ? 0xffc400 : 0x2ecc71);
  if (TAXI.n && TAXI.st === "pick"){ const n = TAXI.n, e = (n.lng - S.lng) * k.x, nn = (n.lat - S.lat) * k.y; n.root.position.set(e, 0, -nn); n.hdg = (Math.atan2(-e, -nn) * 180 / Math.PI + 360) % 360;
    n.root.rotation.y = Math.PI - n.hdg * Math.PI / 180; n.root.visible = Math.hypot(e, nn) < 120; npcW(n, { idle: 1 }, dt); n.mixer.update(dt); }
  if (TAXI.st === "pick" && d < (TAXI.cust.w ? 8 : 12) && slow){
    if (TAXI.n) TAXI.n.root.visible = false;
    const dest = taxiSpot(TAXI.cust, 350, 2600) || taxiSpot(TAXI.cust, 150, 4000);
    if (!dest){ hint("Il cliente ha cambiato idea", 2000); taxiCancel(); TAXI.next = now + 3000; return; }
    TAXI.dest = dest; TAXI.st = "ride"; TAXI.km = Math.hypot((dest.lat - TAXI.cust.lat) * k.y, (dest.lng - TAXI.cust.lng) * k.x);
    taxiMark(dest);
    hint("Cliente a bordo: vuole andare " + (dest.name ? "a " + dest.name : "qui") + " (" + (TAXI.km < 1000 ? Math.round(TAXI.km) + " m" : (TAXI.km / 1000).toFixed(1) + " km") + ")", 4200);
    if (navigator.vibrate) try{ navigator.vibrate([10, 30, 10]); }catch(e){}
  } else if (TAXI.st === "ride" && d < 16 && slow){
    const pay = Math.round(50 + 110 * Math.max(0, Math.min(1, (TAXI.km - 300) / 2300)));
    addSchei(pay); hint("Corsa finita: il cliente paga " + pay + " schei", 3200);
    taxiCancel(); S.wp = null; store.set("ln_gtv_wp", null); try{ radarWp(); }catch(e){} TAXI.next = now + 5000;
  }
}
/* ---------- scontri tra barche: sopra ~18 km/h la barca più leggera affonda; chi ha la più pesante può rubarle i soldi (5-200 schei) ---------- */
/* gondola contro una barca a motore: affonda sempre la gondola (più fragile di tutte, dopo le patanelle che arriveranno: `B.patanella` la salverà) */
function gondCrash(B, o){ const now = performance.now();
  if (o.gond && !B.patanella){ if (o.sink) return; o.sink = { t0: now }; o.v = 0; NPC.loot = { b: o, amt: lootAmount(), until: now + 25000 }; hint("Hai affondato la gondola!", 2600); }
  else if (B.gond){ if (B.sink) return; B.sink = { t0: now }; hint("Una barca ha affondato la tua gondola!", 3200); setTimeout(() => { try{ sinkMine(B); }catch(e){} }, 4000); }
  if (navigator.vibrate) try{ navigator.vibrate([80, 40, 120]); }catch(e){} }
function boatCrash(B, o, rel){
  // vince lo scafo più pesante (il motore non conta); stesso peso = nessuno affonda
  const kp = Math.round(hullKg(B)), ko = Math.round(hullKgOf(o.spec, (o.m && o.m.userData.drive) || {})), amt = lootAmount();
  if (kp === ko){ hint("Scafi dello stesso peso (" + kp + " kg): nessuno affonda", 2600); if (navigator.vibrate) try{ navigator.vibrate(60); }catch(e){} return; }
  if (ko < kp){ o.sink = { t0: performance.now() }; o.v = 0; NPC.loot = { b: o, amt, until: performance.now() + 25000 };
    hint("Hai affondato la loro barca! Avvicinati e ruba i soldi", 3200); }
  else { const lost = -addSchei(-amt) || 0; B.sink = { t0: performance.now() };
    hint("Il tuo scafo è più leggero (" + kp + " kg contro " + ko + ") e affonda! " + (lost ? "Ti hanno rubato " + lost + " schei" : "Per fortuna non avevi soldi"), 3800); setTimeout(() => { try{ sinkMine(B); }catch(e){} }, 4000); }
  if (navigator.vibrate) try{ navigator.vibrate([80, 40, 120]); }catch(e){}
}
function lootTick(){
  const L = NPC.loot; let show = false;
  if (L){ if (performance.now() > L.until || !L.b.placed){ NPC.loot = null; }
    else { const k = gmM(S.lat), d = Math.hypot((L.b.lat - S.lat) * k.y, (L.b.lng - S.lng) * k.x); show = d < 20; } }
  if (show !== NPC.lootShown){ NPC.lootShown = show; $("#bLoot").style.display = show ? "flex" : "none"; }
}
function takeLoot(){ const L = NPC.loot; if (!L) return; NPC.loot = null; const n = addSchei(L.amt); hint("Hai rubato " + n + " schei", 2600); $("#bLoot").style.display = "none"; NPC.lootShown = false; }
// la tua barca che affonda: dopo un attimo finisci in acqua, poi la barca torna al suo posto in darsena
function sinkTick(now){
  for (const B of boats){ if (!B.sink) continue; const t = (now - B.sink.t0) / 1000;
    if (S.boat === B && t > 1.1){ try{ SND.stop(); }catch(e){} seatMan(null); S.boat = null; B.thr = 0; B.v = 0; document.documentElement.classList.remove("gtvBoat");
      const to = gmOff(B, (B.h + 90) % 360, B.Bw / 2 + 1.5); S.lat = to.lat; S.lng = to.lng; S.fl = 0; S.y = S.vy = 0; S.hdg = S.yaw = B.h; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
      boardShown = ""; boardTick(); S.sankT = now; hint(BR.on ? (BR.out ? "Sei stato eliminato" : "Sei in acqua con metà salute: nuota fino a una barca libera (gialli e azzurri sul radar)") : B.hullId ? "Sei in acqua: la tua barca è affondata" : "Sei in acqua: la barca rubata è persa", 4200); }
    if (t > 9 && S.boat !== B && B.br){ B.sink = null; B.gone = true; B.lat = 0; B.lng = 0; B.g.visible = false; continue; }   // Battle Royale: la barca affondata non torna
    if (t > 9 && S.boat !== B && B.toMag){ scene.remove(B.g); boats.splice(boats.indexOf(B), 1); continue; }
    if (t > 9 && S.boat !== B && B.restore){ B.restore = false; try{ rebuildBoat(B); }catch(e){} }
    if (t > 9 && S.boat !== B){ B.sink = null; B.cap = null; B.wy = B.wvy = B.wp = B.wwp = B.wr = B.wwr = 0; B.air = false; B.lat = B.home.lat; B.lng = B.home.lng; if (B.home.h != null) B.h = B.home.h; B.v = 0; B.thr = 0; B.lift = 0; B.pitch = 0; B.roll = 0; } }
}
/* ---------- benzina: ogni barca ha la sua tanica (capacità e litri); consuma col gas (×4 rispetto al vero, così conta nel gioco),
   pesa (0,74 kg/l + la tanica): più benzina = barca più pesante = meno velocità e spunto. A secco il motore non tira. ---------- */
const TANKS = [{ l: 5, p: 12 }, { l: 12, p: 25 }, { l: 25, p: 45 }, { l: 50, p: 80 }, { l: 100, p: 140 }];
const tankKg = cap => 1.5 + cap * .12;
const ENG_KG0 = { "MerCruiser|5.0 V8 260": 430, "MerCruiser|5.7 V8 300": 460, "MerCruiser|7.4 V8 330 Bravo": 520, "Yamaha|F70": 119, "Mercury|90 2 tempi": 136, "Yamaha|F40": 97, "Yamaha|F40/70": 97, "Selva Marine|Amberjack 25 E.F.I.": 72 };
function fuelInit(B){ if (B.tank == null && B.spec && B.spec.tank0){ B.tank = B.spec.tank0; B.fuel = B.spec.fuel0 || B.tank; } if (B.tank == null){ B.tank = /taxi/i.test(B.name || "") ? 150 : 22; B.fuel = B.tank; } if (B.engKg == null) B.engKg = engKgOf(B.spec); }
function fuelTick(B, dt){ if (B.gond) return; if (BR.on){ B.kgNow = B.dv.kg; B.vmax = B.dv.C * Math.sqrt(B.dv.hp / B.dv.kg) / 3.6; return; }   /* Battle Royale: benzina infinita */   /* gondola: a remi */ fuelInit(B); const D = B.dv;
  B.kgNow = D.kg + B.fuel * .74 + tankKg(B.tank); B.vmax = driveC(B) * Math.sqrt(D.hp / B.kgNow) / 3.6;
  if (B.fuel > 0){ const thr = Math.abs(B.thr); B.fuel = Math.max(0, B.fuel - D.hp * (.02 + .28 * thr * thr) * 4 / 3600 * dt);
    if (B.fuel === 0){ hint((isDiesel(B) ? "Gasolio" : "Benzina") + " finit" + (isDiesel(B) ? "o" : "a") + "! Vai a un distributore (⛽ sul radar) o compra una tanica in un cantiere", 4200); if (navigator.vibrate) try{ navigator.vibrate([40, 40, 40]); }catch(e){} } } }
function fuelShow(){ const B = S.boat, el = $("#fuel"); if (!el) return; if (!B){ return; } fuelInit(B);
  const f = B.fuel / B.tank; $("#fuelBar").style.width = (f * 100) + "%"; $("#fuelBar").style.background = f < .15 ? "#ff4d4d" : f < .35 ? "#ffc400" : "#12A361";
  $("#fuelV").textContent = (B.fuel < 10 ? B.fuel.toFixed(1) : Math.round(B.fuel)) + "/" + B.tank + " l"; el.classList.toggle("low", f < .15); }
/* ---------- cantieri: Donà a Murano (concessionario Mercury: motori e taniche) e Mardegan a San Giuliano (cofani MT e taniche).
   Posizioni indicative: arrivato vicino, il cantiere si sistema sulla riva più vicina (terra accanto all'acqua). Cartello e dipendente;
   a meno di 3 m compare «Parla con il dipendente» e si apre il negozio. Gli acquisti valgono per la tua barca (l'ultima su cui sei salito). ---------- */
const MERC = (() => {
  const L = [["FourStroke", [[2.5, 18], [3.5, 18], [5, 25], [6, 26], [8, 40], [9.9, 38.5], [15, 45], [20, 45], [25, 60], [30, 60], [40, 93], [50, 112], [60, 112], [75, 163], [90, 163], [100, 163], [115, 163], [150, 206], [175, 215], [200, 215], [225, 215], [250, 231], [300, 247]]],
    ["Pro XS", [[115, 159], [150, 206], [175, 215], [200, 215], [225, 215], [250, 231], [300, 247]]],
    ["Verado", [[250, 272], [300, 272], [350, 304], [400, 304], [600, 571]]]];
  const cyl = hp => hp <= 6 ? 1 : hp <= 20 ? 2 : hp <= 30 ? 3 : hp <= 150 ? 4 : hp <= 225 ? 6 : hp <= 300 ? 8 : hp <= 400 ? 10 : 12;
  const out = []; L.forEach(([fam, arr]) => arr.forEach(([hp, kg]) => out.push({ fam, hp, kg, name: fam + " " + hp, price: Math.round((40 + hp * 6) * (fam === "Verado" ? 1.35 : fam === "Pro XS" ? 1.15 : 1)),
    snd: { t: 4, cyl: cyl(hp), idle: hp > 200 ? 600 : 750, max: 6000, rough: fam === "Pro XS" ? .4 : .25, dark: hp > 200 ? .65 : .5 } })));
  return out; })();
const SHOPS = [
  { id: "dona", name: "Cantiere Donà", sub: "Concessionario Mercury · Sacca Serenella, Murano", lat: 45.45581, lng: 12.34669, sell: ["motori", "benzina"], who: "Marco, Cantiere Donà" },
  { id: "mardegan", name: "Cantiere Mardegan", sub: "Cofani MT · San Giuliano", lat: 45.4748, lng: 12.2782, sell: ["barche", "benzina"], who: "Gianni, Cantiere Mardegan" }];
const COFANI = [{ eng: "F40", hp: 40, price: 650 }, { eng: "F70", hp: 70, price: 950 }];
const COFANO_COL = [["Bianco", "#ffffff", "#1fb5a8"], ["Panna", "#f4efe6", "#8c2d19"], ["Blu", "#1d3f8a", "#ffffff"], ["Verde", "#2a6a46", "#f2efe6"], ["Nero", "#141516", "#d23a2a"]];
function shopSign(sh){ const c = document.createElement("canvas"); c.width = 512; c.height = 160; const x = c.getContext("2d");
  x.fillStyle = sh.id === "dona" ? "#111" : "#0f3b5c"; x.fillRect(0, 0, 512, 160); x.fillStyle = "#fff"; x.font = "bold 54px system-ui"; x.textAlign = "center"; x.fillText(sh.name.toUpperCase(), 256, 70);
  x.font = "600 30px system-ui"; x.fillStyle = sh.id === "dona" ? "#c9d1d9" : "#ffd54a"; x.fillText(sh.id === "dona" ? "MOTORI MERCURY · BENZINA" : "COFANI MT · BENZINA", 256, 122);
  const g = new THREE.Group(), tex = new THREE.CanvasTexture(c), m = new THREE.MeshLambertMaterial({ map: tex });
  const b = new THREE.Mesh(new THREE.BoxGeometry(2.6, .8, .06), [m, m, m, m, m, m]); b.position.y = 2.3; g.add(b);
  [-1.1, 1.1].forEach(x0 => { const p = new THREE.Mesh(new THREE.BoxGeometry(.08, 2.3, .08), new THREE.MeshLambertMaterial({ color: 0x555555 })); p.position.set(x0, 1.15, 0); g.add(p); });
  scene.add(g); return g; }
function shopTick(dt, now){
  // lastre dei 3D di Naviga da poter calpestare (gradini della stazione di Santa Lucia, `SAL_SLABS` di app.js)
  if (window.SAL_SLABS && (SLABS.salN !== window.SAL_SLABS.length || SLABS.salV !== window.SAL_SLABS_V)){ SLABS.salV = window.SAL_SLABS_V; for (let i = SLABS.length - 1; i >= 0; i--) if (SLABS[i].sal) SLABS.splice(i, 1);
    window.SAL_SLABS.forEach(x => SLABS.push(Object.assign({ sal: 1 }, x))); SLABS.salN = window.SAL_SLABS.length; }
  if (DU) return; const k = gmM(S.lat); let near = null;
  for (const sh of SHOPS){ const e0 = (sh.lng - S.lng) * k.x, n0 = (sh.lat - S.lat) * k.y, d0 = Math.hypot(e0, n0);
    // si sistema sulla riva più vicina quando le tessere ci sono
    if (!sh.ready && d0 < 300 && bits(sh) !== null){ let best = null;
      for (let r = 0; r <= 90 && !best; r += 3) for (let a = 0; a < 360; a += Math.max(10, 120 / Math.max(r, 1))){ const p = r ? gmOff(sh, a, r) : { lat: sh.lat, lng: sh.lng };
        if (!landOk(p)) continue; const w = [0, 45, 90, 135, 180, 225, 270, 315].find(b => waterOk(gmOff(p, b, 4))); if (w != null){ best = { p, w }; break; } }
      if (best){ sh.lat = best.p.lat; sh.lng = best.p.lng; sh.water = best.w; sh.ready = true; sh.sign = shopSign(sh);
        if (NPC.src) try{ sh.npc = npcMake("ped", sh.id === "dona" ? 2 : 5); sh.npc.root.visible = true; }catch(e){} } }
    if (!sh.ready) continue;
    const e = (sh.lng - S.lng) * k.x, n = (sh.lat - S.lat) * k.y, d = Math.hypot(e, n);
    // cartello dietro al dipendente (verso terra), dipendente girato verso l'acqua
    const back = gmOff(sh, (sh.water + 180) % 360, 2.2), be = (back.lng - S.lng) * k.x, bn = (back.lat - S.lat) * k.y;
    sh.sign.position.set(be, 0, -bn); sh.sign.rotation.y = Math.atan2(Math.sin(sh.water * Math.PI / 180), -Math.cos(sh.water * Math.PI / 180)) + Math.PI; sh.sign.visible = d < 250;
    if (sh.npc){ const N = sh.npc; N.root.visible = d < 90; if (N.root.visible){ N.root.position.set(e, 0, -n); const face = d < 8 ? (Math.atan2(-e, -n) * 180 / Math.PI + 360) % 360 : sh.water;
      N.root.rotation.y = Math.PI - face * Math.PI / 180; npcW(N, { idle: 1 }, dt); N.mixer.update(dt); } }
    if (d < 3 && !S.boat && !S.cl) near = sh; }
  const sv = selvaTick(dt); if (!near && sv) near = SELVA;
  const pm = pumpTick(now); if (!near && pm) near = pm; homeTick(); const hs = houseTick(); if (HOUSE.in) near = hs; else if (!near && hs) near = hs;
  const bs = biaTick(dt); if (BIA.in) near = bs; else if (bs && (!near || bs.bia === "boat")) near = bs;
  const ss = shipTick(dt); if (SHIP.in) near = ss; else if (!near && ss) near = ss;
  const ci = chiTick(now); if (CHI.in) near = ci; else if (!near && ci) near = ci;
  const cm = cmpTick(dt, now); if (CMP.in) near = cm; else if (!near && cm) near = cm;
  const mc = micTick(dt, now); if (MIC.in) near = mc; else if (!near && mc) near = mc;
  const tb = tabTick(dt, now); if (TAB.in) near = tb; else if (!near && tb) near = tb;
  const sq = squShop(dt); if (!near && sq) near = sq;
  const po = ponTick(now); if (PON.in) near = po; else if (!near && po) near = po;
  const cs = casTick(now); if (CAS.in) near = cs; else if (cs && (!near || cs.cas !== "gen")) near = cs;
  const lab = near && (near.cmp || near.mic || near.tab || near.squ || near.cas) ? near.lab : near && near.chi ? (near.chi === "in" ? "Entra nella chiesa" : "Esci dalla chiesa") : near && near.pon ? (near.pon === "in" ? "Entra nell'imbarcadero" : near.pon === "out" ? "Esci dall'imbarcadero" : "Scegli la linea") : near && near.ship ? (near.ship === "in" ? "Sali sul traghetto" : near.ship === "out" ? "Scendi a terra" : "Ascensore · ponte " + SHIP.decks[SHIP.di].n) : near && near.bia ? (near.bia === "out" ? "Esci dal cantiere" : near.bia === "board" ? "Torna in barca" : near.bia === "shop" ? "Parla con " + BIA_SHOP.who.split(",")[0] : "Entra nel Cantiere Biasin") : near && near.house ? (near.house === "in" ? "Entra in casa" : "Esci di casa") : near === SELVA ? (sv === "boat" ? "Entra nel Cantiere Selva" : "Parla con Luca") : near && near.pump ? (isDiesel(S.boat) ? "Fai gasolio" : "Fai benzina") : near ? "Parla con " + near.who.split(",")[0] : "";
  if (near !== SHOP_NEAR || lab !== SHOP_LAB){ SHOP_NEAR = near; SHOP_LAB = lab; $("#bTalk").style.display = near ? "flex" : "none"; $("#bTalk").classList.toggle("pump", !!(near && near.pump)); if (near) $("#bTalk span").textContent = lab; }
}
let SHOP_NEAR = null, SHOP_LAB = "";
/* Cofano MT 530 (richieste di Pietro: col 70 CV 85 km/h, col 300 ~150): C di Crouch 200 fino a 25 CV (~38 km/h), 282 col 70 (~85), poi scende piano a 266 col 300 */
function cofC(h){ return h <= 25 ? 200 : h <= 70 ? 200 + 82 * (h - 25) / 45 : 282 - 16 * Math.min(1, (h - 70) / 230); }
const isCofano = B => /cofano/i.test(((B && B.spec && (B.spec.model || B.spec.name)) || "") + " " + ((B && B.name) || ""));
function driveC(B, hp){ const D = B.dv; if (!isCofano(B) || BR.on) return D.C; return cofC(hp ?? D.hp); }
function boatSpecs(B, hp, kg){ const D = B.dv, kgAll = D.kg - (B.engKg || 0) + kg + (B.fuel || 0) * .74 + tankKg(B.tank || 22);
  const vmax = driveC(B, hp) * Math.sqrt(hp / kgAll) / 3.6, acc = 1.3 * (.8 + 12 * hp / kgAll); let v = 0, t = 0; const tgt = Math.min(40 / 3.6, vmax * .98);
  while (v < tgt && t < 60){ v += acc * Math.max(.3, 1 - v / vmax) * .05; t += .05; }
  return { vmax: vmax * 3.6, t40: vmax * 3.6 < 40 ? null : t, kg: Math.round(kgAll) }; }
function shopOpen(sh){
  const B = myBoat(); if (B) fuelInit(B);
  const box = $("#shop"), body = $("#shopB"); $("#shopT").textContent = sh.name; $("#shopS").textContent = sh.sub + " · parli con " + sh.who.split(",")[0];
  let tab = sh.sell[0];
  const paint = () => {
    $("#shopTabs").innerHTML = sh.sell.map(t => `<button data-t="${t}" class="${t === tab ? "on" : ""}">${{ motori: "Motori Mercury", barche: "Cofani MT", benzina: "Taniche di benzina", selva_motori: "Motori Selva", selva_barche: "Barche Selva", usato: "Usato · Tullio Abbate", lift: "Power lift", eliche: "Eliche" }[t]}</button>`).join("");
    $("#shopTabs").querySelectorAll("button").forEach(b => b.onclick = () => { tab = b.dataset.t; paint(); });
    const mine = B ? `<div class="shMine">La tua barca: <b>${B.name || "barca"}</b>${B.spec && B.spec.engModel ? " · motore " + (B.spec.engBrand || "").replace(" / Mariner", "") + " " + B.spec.engModel : ""} · tanica ${B.tank} l</div>` : "";
    if (tab === "motori" || tab === "selva_motori"){
      const SEL = tab === "selva_motori", LIST = SEL ? SELVA_ENG : MERC, BR = SEL ? "Selva" : "Mercury";
      const inb = !B || isInboard(B);
      let fam0 = "";
      body.innerHTML = mine + (inb ? `<p class="shNote">${B && /taxi|vizianello/i.test(B.name || "") ? "Il taxi ha il motore entrobordo" : "La tua barca ha il motore entrofuoribordo"}: i fuoribordo ${BR} si montano su cofani, patane e motoscafi.</p>` : "") +
        `<p class="shNote">${SEL ? "Tutta la gamma Selva Marine (4 tempi, 4 tempi XSR, 2 tempi). Pesi indicativi, stimati per potenza: il sito Selva non li riporta. I bimotori montano due motori (sulla barca se ne vede uno)." : "Peso a secco indicativo del catalogo Mercury."} Accelerazione e velocità calcolate sulla tua barca, con la benzina che hai a bordo.</p>` +
        LIST.map((m, i) => { const s = B ? boatSpecs(B, m.hp, m.kg) : null, hd = SEL && m.fam !== fam0 ? `<h4 class="shH">${(fam0 = m.fam).toUpperCase()}</h4>` : "";
          return hd + `<div class="shRow"><div class="shN"><b>${m.name}</b><small>${m.hp} CV · ${m.kg} kg · ${m.n > 1 ? "2 × " : ""}${m.snd.cyl} cil. · ${m.snd.t} tempi</small></div>
          <div class="shSp">${s ? `<span>0-40 km/h <b>${s.t40 ? s.t40.toFixed(1) + " s" : "—"}</b></span><span>max <b>${Math.round(s.vmax)} km/h</b></span>` : ""}</div>
          <button class="shBuy" data-i="${i}" ${inb || S.schei < m.price ? "disabled" : ""}>${m.price} schei</button></div>`; }).join("");
      body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const m = LIST[+b.dataset.i]; if (S.schei < m.price) return; if (S.boat){ hint("Scendi a terra per far montare il motore", 2400); return; } addSchei(-m.price); buyEngine(Object.assign({ brand: SEL ? "Selva Marine" : "Mercury / Mariner" }, m)); hint("Montato il " + BR + " " + m.name + (myBoat() && myBoat().hullId ? " sulla tua barca" : " sulla barca che stai usando (se affondi torna in magazzino)"), 3600); paint(); });
    } else if (tab === "lift"){
      const LB = B && canLift(B) ? B : null, cur = LB ? liftOf(LB) : null;
      body.innerHTML = mine + `<p class="shNote">Il power lift (jack plate idraulico) alza e abbassa il fuoribordo mentre navighi, col tasto <b>LIFT</b> accanto al trim (tastiera U/J). In planata, alzandolo fino a ${LIFT_OPT} la barca va fino al <b>10% più veloce</b>; più su l'elica pesca aria e <b>cavita</b>: il motore va su di giri e la barca rallenta. In partenza tienilo basso: alto fa slittare l'elica. Si monta solo sui fuoribordo; se non va sulla barca che stai usando finisce nel magazzino.</p>` +
        (LB ? (cur ? `<p class="shNote">Sulla ${esc2(LB.name || "barca")} c'è già il ${esc2(cur.name)}: quello nuovo lo sostituisce e il vecchio torna in magazzino.</p>` : "") : `<p class="shNote">${B ? "La tua barca ha l'entrobordo o l'entrofuoribordo: il lift va in magazzino, lo monti poi su un fuoribordo." : "Nessuna barca: il lift va in magazzino."}</p>`) +
        BIA_LIFTS.map((m, i) => { const fit = LB && LB.dv.hp <= m.hpMax, s0 = fit ? Math.round(driveC(LB) * Math.sqrt(LB.dv.hp / (LB.kgNow || LB.dv.kg)) * 1.1) : 0;
          return `<div class="shRow"><div class="shN"><b>${esc2(m.name)}</b><small>fuoribordo fino a ${m.hpMax} CV · ${m.kg} kg${LB ? fit ? " · sulla tua barca max ~" + s0 + " km/h" : " · troppo piccolo per i " + LB.dv.hp + " CV della tua barca" : ""}</small></div>
          <button class="shBuy" data-i="${i}" ${S.schei < m.price ? "disabled" : ""}>${m.price} schei</button></div>`; }).join("");
      body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const m = BIA_LIFTS[+b.dataset.i]; if (S.schei < m.price) return; addSchei(-m.price);
        const L = { id: invId(), name: m.name, hpMax: m.hpMax, kg: m.kg, on: null }; INV.lifts.push(L); invSave();
        if (LB && liftFits(L, LB)){ mountLift(LB, L); hint("Power lift montato sulla " + (LB.name || "barca"), 2400); }
        else hint("Power lift nel magazzino: montalo su un fuoribordo (mappa grande → MAGAZZINO)", 3600);
        paint(); });
    } else if (tab === "eliche"){
      const LB = B && canLift(B) ? B : null;
      body.innerHTML = mine + `<p class="shNote">Eliche per i fuoribordo, al posto di quella di serie: cambiano velocità massima e spunto. ${LB ? "Si monta subito sulla tua barca" : "Va nel magazzino"}; la cambi toccando la barca mentre la guidi.</p>` +
        ELICHE.map((m, i) => `<div class="shRow"><div class="shN"><b>${m.name}</b><small>${m.d} · ${eliTxt(m)}</small></div><button class="shBuy" data-i="${i}" ${S.schei < m.price ? "disabled" : ""}>${m.price} schei</button></div>`).join("");
      body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const m = ELICHE[+b.dataset.i]; if (S.schei < m.price) return; addSchei(-m.price); const L = { id: invId(), eli: true, name: m.name, v: m.v, a: m.a, on: null }; INV.lifts.push(L); invSave(); if (LB){ mountLift(LB, L); hint("Elica montata sulla " + (LB.name || "barca"), 2400); } else hint("Elica nel magazzino", 2400); paint(); });
    } else if (tab === "usato"){
      const sold = INV.biaSold || [];
      body.innerHTML = `<p class="shNote">Barche usate in conto vendita, revisionate dal cantiere. Tullio Abbate Elite 25: 7,60 × 2,50 m, entrofuoribordo MerCruiser, più grande e più pesante del Ritmo Mare (negli scontri vince quasi sempre). Arriva con la sua tanica da ${BIA_USATO[0].spec.tank0} litri, non piena: la trovi ormeggiata fuori, davanti alle vetrate, e diventa la tua barca. Pesi e velocità stimati.</p>` +
        BIA_USATO.map((u, i) => { const D = u.spec.drive, kg = D.kg + u.spec.fuel0 * .74 + tankKg(u.spec.tank0), v = D.C * Math.sqrt(D.hp / kg), gone = sold.includes(u.id);
          return `<div class="shRow"><div class="shN"><b>Elite 25 · ${u.anno}</b><small>${u.desc} · ${u.spec.engBrand} ${u.spec.engModel} (${u.spec.hp} CV) · ${u.ore} ore motore · ${D.kg} kg · max ~${Math.round(v)} km/h</small>
          <div class="shCol"><i style="background:${u.spec.colorHull};border-color:${u.spec.colorSeat}"></i></div></div>
          <button class="shBuy" data-i="${i}" ${gone || S.schei < u.price ? "disabled" : ""}>${gone ? "Venduta" : u.price + " schei"}</button></div>`; }).join("");
      body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const u = BIA_USATO[+b.dataset.i]; if (S.schei < u.price || (INV.biaSold || []).includes(u.id)) return;
        const nb = biaBuy(u); if (!nb){ hint("Non trovo un posto in acqua davanti al cantiere: riprova", 2400); return; }
        addSchei(-u.price); hint("La tua Tullio Abbate Elite 25 è ormeggiata fuori, davanti alle vetrate del Biasin", 3600); shopClose(); });
    } else if (tab === "selva_barche"){
      let line0 = "";
      body.innerHTML = `<p class="shNote">Tutte le barche Selva Marine, in vetroresina e pneumatiche, col fuoribordo Selva consigliato. Misure dal nome del modello; pesi e potenze stimati. La trovi ormeggiata qui davanti al cantiere e diventa la tua barca.</p>` +
        SELVA_BOATS.map((s, i) => { const D = s.spec.drive, v = D.C * Math.sqrt(D.hp / (D.kg + 22 * .74 + tankKg(22))), hd = s.line !== line0 ? `<h4 class="shH">${(s.glass ? "Vetroresina · " : "Pneumatiche · ") + (line0 = s.line)}</h4>` : "";
          return hd + `<div class="shRow"><div class="shN"><b>Selva ${s.name}</b><small>${s.L.toFixed(2)} × ${s.beam.toFixed(2)} m · ${s.kg} kg · ${s.eng.name} (${s.eng.hp} CV) · max ~${Math.round(v)} km/h</small></div>
          <button class="shBuy" data-i="${i}" ${S.schei < s.price ? "disabled" : ""}>${s.price} schei</button></div>`; }).join("");
      body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const s = SELVA_BOATS[+b.dataset.i]; if (S.schei < s.price) return; const nb = buyBoatAt(sh, JSON.parse(JSON.stringify(s.spec)));
        if (!nb){ hint("Non trovo un posto in acqua qui davanti: riprova", 2400); return; } addSchei(-s.price); hint("La tua Selva " + s.name + " è ormeggiata davanti al cantiere", 3200); shopClose(); });
    } else if (tab === "barche"){
      body.innerHTML = `<p class="shNote">Cofano MT 530 nuovo, con il fuoribordo Yamaha. Lo trovi ormeggiato qui davanti al cantiere e diventa la tua barca.</p>` +
        COFANI.map((c, i) => { const D = DRIVE["Cofano MT 530|" + c.hp], vmax = D ? D.C * Math.sqrt(c.hp / (D.kg + 22 * .74 + tankKg(22))) : 0;
          return `<div class="shRow"><div class="shN"><b>Cofano MT 530 · Yamaha ${c.eng}</b><small>${c.hp} CV · ${D ? D.kg : "?"} kg · max ~${Math.round(vmax)} km/h</small>
          <div class="shCol">${COFANO_COL.map((col, j) => `<i data-c="${j}" style="background:${col[1]};border-color:${col[2]}" title="${col[0]}"></i>`).join("")}</div></div>
          <button class="shBuy" data-i="${i}" ${S.schei < c.price ? "disabled" : ""}>${c.price} schei</button></div>`; }).join("");
      let col = 0; body.querySelectorAll(".shCol i").forEach(el => el.onclick = () => { col = +el.dataset.c; body.querySelectorAll(".shCol i").forEach(x => x.classList.toggle("on", +x.dataset.c === col)); });
      body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const c = COFANI[+b.dataset.i]; if (S.schei < c.price) return; const ok = buyCofano(sh, c, COFANO_COL[col]); if (!ok){ hint("Non trovo un posto in acqua qui davanti: riprova", 2400); return; } addSchei(-c.price); hint("Il tuo Cofano MT è ormeggiato davanti al cantiere", 3200); shopClose(); });
    } else {
      body.innerHTML = mine + `<p class="shNote">La tanica nuova sostituisce quella della tua barca ed è piena. Più è grande, più strada fai, ma più la barca pesa (benzina 0,74 kg al litro).</p>` +
        TANKS.map((t, i) => { const s = B ? boatSpecs(Object.assign({}, B, { fuel: t.l, tank: t.l }), B.dv.hp, B.engKg || 0) : null;
          return `<div class="shRow"><div class="shN"><b>Tanica ${t.l} litri</b><small>${(t.l * .74 + tankKg(t.l)).toFixed(1)} kg piena${B ? " · autonomia ~" + Math.round(t.l / (B.dv.hp * .3 * 4) * 60) + " min a tutto gas" : ""}</small></div>
          <div class="shSp">${s ? `<span>max <b>${Math.round(s.vmax)} km/h</b></span>` : ""}</div>
          <button class="shBuy" data-i="${i}" ${!B || S.schei < t.p ? "disabled" : ""}>${t.p} schei</button></div>`; }).join("");
      body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const t = TANKS[+b.dataset.i]; if (!B || S.schei < t.p) return; addSchei(-t.p); B.tank = t.l; B.fuel = t.l; hint("Tanica da " + t.l + " litri montata e piena", 2600); saveGame(); paint(); });
    }
  };
  paint(); box.style.display = "flex";
}
function shopClose(){ $("#shop").style.display = "none"; }
function installEngine(B, m){
  const spec = Object.assign({}, B.spec || {}, { engType: "Fuoribordo", engBrand: m.brand || "Mercury / Mariner", engModel: m.name, hp: m.hp });
  const nm = boatModel(spec); if (!nm) return;
  const kgBase = B.dv.kg - (B.engKg || 0);
  B.g.remove(B.m); nm.scale.setScalar(BOAT_K); B.g.add(nm); B.m = nm; B.eng = nm.userData.eng; B.helm = nm.userData.helm; B.spec = spec;
  B.dv = Object.assign({}, B.dv, { hp: m.hp, kg: kgBase + m.kg, snd: m.snd }); B.engKg = m.kg; B.engBuy = m.name; B.engBrand = m.brand || "Mercury"; saveGame();
}
function addBoat(spec, at, h, pier, extra){
  const m = (extra && extra.tplCro) || boatModel(spec); if (!m) return null; const g = new THREE.Group(); m.scale.setScalar(BOAT_K); g.add(m); WGRP.add(g);
  const dv = Object.assign({}, m.userData.drive || { kg: 700, C: 170, hp: 40, trim: 6 });
  const B = { g, m, lat: at.lat, lng: at.lng, h, ph: Math.random() * 6, L: m.userData.len * BOAT_K, Bw: m.userData.beam * BOAT_K, name: spec.name, pier, deck: (m.userData.hy || .5) * BOAT_K,
    helm: m.userData.helm, eng: m.userData.eng, home: { lat: at.lat, lng: at.lng }, dv, vmax: dv.C * Math.sqrt(dv.hp / dv.kg) / 3.6, v: 0, thr: 0, steer: 0, trim: 0, pitch: 0, roll: 0, porp: 0, spec, owned: true };
  Object.assign(B, extra || {}); fuelInit(B); boats.push(B); return B;
}
/* ---------- Mercato, magazzino, livelli e casa ----------
   Regole: tutto ciò che compri non si perde mai del tutto, va nel magazzino (`INV`, localStorage ln_gtv_inv, segue l'account).
   - Motore comprato da solo: si monta sulla barca che stai usando (anche rubata in darsena). Se affondi, il motore torna in magazzino e la barca rubata torna in darsena col suo motore.
   - Barca comprata (scafo + motore): se affonda, scafo e motore finiscono in magazzino; dal magazzino si rimettono in acqua davanti a casa.
   - Quando possiedi sia una barca sia un motore passi al livello 2: ogni partita comincia da casa (HOME, Sant'Elena, davanti allo stadio Penzo)
     e le barche comprate sono ormeggiate nel rio davanti a casa.
   Scontri: vince lo scafo più pesante, il peso del motore non conta; stesso peso identico = nessuno affonda. */
const HULL_KG = { "Cofano MT 530": 600, "Tullio Abbate Ritmo Mare": 500, "Taxi Vizianello": 2180, "Patana Studioplast": 550 };   // scafi senza motore (stimati)
function engKgOf(spec){ if (!spec) return 0; if (/taxi|vizianello/i.test(spec.name || "")) return 420; const m = spec.engModel || "";
  return ENG_KG0[(spec.engBrand || "") + "|" + m] || (SELVA_ENG.find(e => e.name === m) || MERC.find(e => e.name === m) || {}).kg || 0; }
function hullKgOf(spec, drive){ const nm = (spec && (spec.model || spec.name)) || ""; const k = Object.keys(HULL_KG).find(x => nm.indexOf(x) === 0);
  if (k) return HULL_KG[k]; return Math.round(((drive || {}).kg || 700) - engKgOf(spec)); }
const hullKg = B => B.hullKg || (B.hullKg = hullKgOf(B.spec, B.dv));
const INV = Object.assign({ lv: 1, n: 1, hulls: [], engs: [], lifts: [] }, store.get("ln_gtv_inv", {}) || {}); if (!Array.isArray(INV.lifts)) INV.lifts = [];
const invSave = () => store.set("ln_gtv_inv", INV);
const invId = () => "x" + (INV.n++);
const HOME = { lat: 45.42755, lng: 12.36290, civ: "Castello 1330", via: "Viale Piave, Sant'Elena", out: 80, dock: { lat: 45.42742, lng: 12.36311 }, cb: 352 };   // casa sul Viale Piave, il rio di Sant'Elena e lo stadio davanti (a est)
const homeSlot = i => gmOff(HOME.dock, HOME.cb, i * 7.5);
function engItem(m){ const E = { id: invId(), name: m.name, brand: m.brand || "Mercury / Mariner", hp: m.hp, kg: m.kg, snd: m.snd, on: null }; if (m.inb) E.inb = true; return E; }
function engOf(spec, drive){ const m = (spec.engModel || ""), b = spec.engBrand || "";
  return { name: m, brand: b, inb: /entro/i.test(spec.engType || ""), hp: +spec.hp || (drive || {}).hp || 0, kg: engKgOf(spec), snd: (drive || {}).snd || (SELVA_ENG.find(e => e.name === m) || MERC.find(e => e.name === m) || {}).snd }; }
function invLevel(){ if (INV.lv < 2 && INV.hulls.length && INV.engs.length){ INV.lv = 2; invSave(); lvShow();
  hint("LIVELLO 2! Le barche comprate ti aspettano nel rio davanti a casa tua (" + HOME.via + ", " + HOME.civ + ")", 6000); } }
function lvShow(){ const el = $("#lvl"); if (el) el.textContent = "LIV " + INV.lv; }
// vecchie barche comprate (ln_gtv_owned) → magazzino nuovo, una volta sola
function invMigrate(){ const old = store.get("ln_gtv_owned", []) || []; if (!old.length || INV.hulls.length) return;
  old.forEach(o => { try{ const dr = driveOf(o.spec), H = { id: invId(), spec: o.spec, kg: hullKgOf(o.spec, dr), drive: { C: dr.C, trim: dr.trim }, at: { lat: o.lat, lng: o.lng, h: o.h }, pier: o.pier || null, tank: 22, fuel: 22 };
    const E = engItem(engOf(o.spec, dr)); E.on = "h:" + H.id; INV.hulls.push(H); INV.engs.push(E); }catch(e){} });
  store.set("ln_gtv_owned", []); if (INV.hulls.length && INV.engs.length) INV.lv = 2; invSave(); }
const OWNED = [];   // (vecchio elenco: ora è INV.hulls)
function hullSpec(H){ const E = INV.engs.find(e => e.on === "h:" + H.id), sp = Object.assign({}, H.spec, { noAvatar: true });
  if (E) Object.assign(sp, { engType: E.inb ? (H.spec.engType || "Entrofuoribordo") : "Fuoribordo", engBrand: E.brand, engModel: E.name, hp: E.hp, drive: Object.assign({}, H.drive, { kg: H.kg + E.kg, hp: E.hp, snd: E.snd }) });
  else sp.drive = Object.assign({}, H.drive, { kg: H.kg, hp: .01 });
  return sp; }
// chiave di una barca: h: = tua (magazzino), d: = della darsena (posto fisso), n: = rubata e non salvata (missione, soccorso…): chiave a caso,
// così dopo un riavvio il motore montato lì torna in magazzino invece di finire su un'altra barca con lo stesso indice
const boatKey = B => B.hullId ? "h:" + B.hullId : B.noSave ? (B.nkey || (B.nkey = "n:" + Math.random().toString(36).slice(2, 9))) : "d:" + boats.indexOf(B);
const boatByKey = k => !k ? null : k[0] === "h" ? boats.find(B => B.hullId === k.slice(2)) || null : k[0] === "n" ? boats.find(B => B.nkey === k) || null : boats[+k.slice(2)] || null;
const isInboard = B => !!B && (/Taxi|Vizianello/i.test(B.name || "") || /entro/i.test(((B.spec || {}).engType) || ""));   // taxi entrobordo, Elite 25 entrofuoribordo
const canMount = B => !!B && !B.gond && !isInboard(B) && !B.sink && !B.gone;   // gondole a remi ed entrobordo no
function myBoat(){ return boatByKey(S.myKey) || boats[S.myBoat ?? -1] || boats[0] || null; }
function hullBoat(H, at){
  if (H.gond){ const m = gondModel(0); if (!m) return null; const dv = Object.assign({}, GOND_DRIVE), sp = Object.assign({}, H.spec); return addBoat(sp, at, at.h ?? 0, H.pier || { lat: at.lat, lng: at.lng }, { tplCro: m, hullId: H.id, hullKg: H.kg, engKg: 0, gond: true, full: true, deck: .5 * BOAT_K, spec0: sp, dv0: dv, tank: 1, fuel: 1 }); }
  const sp = hullSpec(H), E = INV.engs.find(e => e.on === "h:" + H.id);
  const B = addBoat(sp, at, at.h ?? 0, H.pier || { lat: at.lat, lng: at.lng }, { hullId: H.id, hullKg: H.kg, engKg: E ? E.kg : 0, noEng: !E, tank: H.tank || 22, fuel: H.fuel ?? H.tank ?? 22 });
  return B; }
// rifà la barca col motore giusto (comprato, originale della darsena o nessuno)
function rebuildBoat(B){ if (B.gond) return;
  let sp, ek = 0; const key = boatKey(B), E = INV.engs.find(e => e.on === key);
  if (B.hullId){ const H = INV.hulls.find(h => h.id === B.hullId); if (!H) return; sp = hullSpec(H); ek = E ? E.kg : 0; B.noEng = !E; }
  else if (E){ sp = Object.assign({}, B.spec0 || B.spec, { engType: "Fuoribordo", engBrand: E.brand, engModel: E.name, hp: E.hp, drive: Object.assign({}, B.dv0 || B.dv, { kg: hullKg(B) + E.kg, hp: E.hp, snd: E.snd }) }); ek = E.kg; }
  else { sp = B.spec0 || B.spec; ek = engKgOf(sp); }
  const nm = boatModel(sp); if (!nm) return; B.g.remove(B.m); nm.scale.setScalar(BOAT_K); B.g.add(nm); B.m = nm; B.eng = nm.userData.eng; B.helm = nm.userData.helm; B.spec = sp;
  B.dv = Object.assign({}, sp.drive || driveOf(sp)); B.engKg = ek; B.engBuy = E ? E.id : null; B.engBrand = E ? E.brand : (sp.engBrand || "");
}
function mountEngine(B, E){
  const key = boatKey(B), was = E.on && E.on !== key ? boatByKey(E.on) : null;
  INV.engs.forEach(x => { if (x !== E && x.on === key) x.on = null; });   // il motore comprato che c'era torna in magazzino
  E.on = key; if (was) rebuildBoat(was); rebuildBoat(B); invSave(); saveGame();
}
// barca rubata: ci si monta da solo il tuo motore comprato più potente (se va più del suo); scendendo il motore torna in magazzino
function autoEngine(B){
  if (BR.on || !B || B.hullId || B.mis || B.cop || !canMount(B)) return false;
  const key = boatKey(B), best = INV.engs.filter(E => !E.inb && (!E.on || E.on[0] !== "h")).sort((a, b) => (+b.hp || 0) - (+a.hp || 0))[0];
  if (!best || (+best.hp || 0) <= (+(B.dv0 || B.dv || {}).hp || 0)) return false;
  if (best.on === key && B.engBuy === best.id) return false;
  mountEngine(B, best); hint("Ci hai montato il tuo " + best.name + " (" + best.hp + " CV)", 2800); return true;
}
function engHome(B){   // scendi da una barca non tua: il tuo motore torna in magazzino e lei torna col motore di serie
  if (!B || B.hullId) return; const key = boatKey(B), E = INV.engs.find(e => e.on === key); if (!E) return;
  E.on = null; invSave(); setTimeout(() => { if (S.boat !== B) try{ rebuildBoat(B); }catch(e){} }, 400);
}
/* ---------- power lift idraulico (jack plate), venduto al Cantiere Biasin ----------
   Si monta sui fuoribordo (non entrobordo, entrofuoribordo, gondole). Alza il motore: meno appendici in acqua, fino a +10% di velocità massima
   all'altezza giusta (LIFT_OPT); più su l'elica pesca aria (cavita): il motore va su di giri e la barca rallenta. In partenza il lift alto fa slittare l'elica.
   Come i motori: oggetti in INV.lifts con `on` = chiave della barca; su una barca non tua si monta da solo e scendendo torna in magazzino. */
const LIFT_MAX = 10, LIFT_OPT = 6;
const BIA_LIFTS = [
  { id: "atlas4", name: "T-H Marine Atlas 4\" elettrico", hpMax: 150, price: 240, kg: 9 },
  { id: "cmc65", name: "CMC PL-65 idraulico 6\"", hpMax: 250, price: 320, kg: 14 },
  { id: "bobs6", name: "Bob's Machine Action Jack 6\"", hpMax: 350, price: 420, kg: 13 }];
let LIFT_V = 1;   // cambia a ogni montaggio/smontaggio: le barche ricalcolano il loro lift
const canLift = B => canMount(B) && !B.cop && !B.mis;
const liftOf = B => { if (!B) return null; if (B.jpV !== LIFT_V){ B.jpV = LIFT_V; const k = boatKey(B); B.jp = INV.lifts.find(l => !l.eli && l.on === k) || (B.jp0 && !B.jpOff ? B.jp0 : null); B.eli = INV.lifts.find(l => l.eli && l.on === k) || null; if (!B.jp) B.jpH = 0; } return B.jp; };
const liftFits = (L, B) => !!L && !!B && (+(B.dv || {}).hp || 0) <= L.hpMax;
function mountLift(B, L){ const k = boatKey(B); INV.lifts.forEach(x => { if (x !== L && !x.eli === !L.eli && x.on === k) x.on = null; }); L.on = k; LIFT_V++; B.jpH = B.jpH || 0; invSave(); }
function autoLift(B){   // barca rubata: ci va il tuo lift libero più adatto
  if (BR.on || !B || B.hullId || !canLift(B) || liftOf(B)) return false;
  const L = INV.lifts.filter(x => !x.eli && (!x.on || x.on[0] !== "h") && liftFits(x, B)).sort((a, b) => a.hpMax - b.hpMax)[0]; if (!L) return false; mountLift(B, L); return true; }
function liftHome(B){ if (!B || B.hullId) return; const k = boatKey(B); let ch = false; INV.lifts.forEach(L => { if (L.on === k){ L.on = null; ch = true; } }); if (ch){ LIFT_V++; invSave(); } }
function buyEngine(m){ const B = myBoat(); if (!B) return false; const E = engItem(m); INV.engs.push(E); mountEngine(B, E); invLevel(); invSave(); return true; }
function waterSpot(sh, dist0){ let spot = null; for (let r = dist0 || 4; r <= 34 && !spot; r += 2) for (const a of [0, 25, -25, 50, -50]){ const p = gmOff(sh, sh.water + a, r); if ([0, 90, 180, 270].every(b => waterOk(gmOff(p, b, 3)))){ spot = p; break; } } return spot; }
function buyHull(sh, spec, spot){
  const dr = driveOf(spec), H = { id: invId(), spec: Object.assign({}, spec), kg: hullKgOf(spec, dr), drive: { C: dr.C, trim: dr.trim }, at: { lat: spot.lat, lng: spot.lng, h: (sh.water + 90) % 360 },
    pier: { lat: sh.foot ? sh.foot.lat : sh.lat, lng: sh.foot ? sh.foot.lng : sh.lng }, tank: spec.tank0 || 22, fuel: spec.fuel0 ?? spec.tank0 ?? 22 };
  const E = engItem(engOf(spec, dr)); E.on = "h:" + H.id; INV.hulls.push(H); INV.engs.push(E); invSave();
  const B = hullBoat(H, H.at); if (!B) return null; S.myKey = "h:" + H.id; invLevel(); saveGame(); return B;
}
function buyCofano(sh, c, col){
  const spot = waterSpot(sh, 4); if (!spot) return false;
  const spec = { name: "Cofano MT 530 (mio)", bbCat: "Cofani", bbBrand: "Mardegan / Cantiere MT", model: "Cofano MT 530", colorHull: col[1], colorStripe: col[2], colorDeck: "#c89b62", engType: "Fuoribordo", engBrand: "Yamaha", engModel: c.eng, hp: c.hp, parts: { deck: true, pl: c.hp > 50, ws: false }, liftType: "Manuale", noAvatar: true };
  spec.drive = Object.assign({}, DRIVE["Cofano MT 530|" + c.hp] || DRIVE["Cofano MT 530|40"]);
  return !!buyHull(sh, spec, spot);
}
function buyBoatAt(sh, spec){ const spot = waterSpot(sh, 5); if (!spot) return null; return buyHull(sh, spec, spot); }
function ownedRestore(){ if (ownedRestore.done) return; ownedRestore.done = true; try{ invMigrate(); }catch(e){ console.warn(e); }
  misCofanoEnsure();
  let i = 0; INV.hulls.forEach(H => { if (!H.at) return; try{ const at = Object.assign(homeSlot(i++), { h: HOME.cb }); H.at = at; H.pier = homeShore(at); hullBoat(H, at); }catch(e){ console.warn(e); } }); invSave(); }
const homeShore = p => gmOff(p, (HOME.cb + 270) % 360, 3.5);   // la fondamenta accanto al posto barca (verso ovest)
// la tua barca affonda: le cose comprate vanno in magazzino
function sinkMine(B){
  const key = boatKey(B);
  if (B.hullId){ const H = INV.hulls.find(h => h.id === B.hullId); if (H){ H.at = null; H.fuel = H.tank; } B.toMag = true;
    hint("La tua barca è affondata: scafo e motore sono nel magazzino. Li rimetti in acqua davanti a casa", 4200); }
  else { liftHome(B); const E = INV.engs.find(e => e.on === key); if (E){ E.on = null; B.restore = true; hint("Il tuo motore è salvo nel magazzino; la barca rubata è persa: in darsena ne arriva un'altra col motore di serie", 4200); } }
  if (S.myKey === key) S.myKey = null; invSave();
}
// gli scafi tornano in acqua dal magazzino (davanti a casa)
function hullLaunch(H){ const used = boats.filter(B => B.hullId).length, at = Object.assign(homeSlot(used), { h: HOME.cb }); H.at = at; H.pier = homeShore(at); H.fuel = H.tank || 22; invSave();
  const B = hullBoat(H, at); if (B){ S.myKey = "h:" + H.id; saveGame(); } return B; }
// magazzino (dalla mappa grande)
function magOpen(){
  const box = $("#shop"), body = $("#shopB"); $("#shopT").textContent = "Magazzino"; $("#shopS").textContent = "Livello " + INV.lv + " · casa: " + casNome(HOME);
  $("#shopTabs").innerHTML = "";
  const paint = () => { const B = myBoat(), where = E => { if (!E.on) return "in magazzino"; const b = boatByKey(E.on); if (!b) return "in magazzino"; return E.on[0] === "h" ? "sulla tua " + (b.name || "barca").replace(" (mio)", "") : "sulla barca rubata (" + (b.name || "barca") + ")"; };
    body.innerHTML = casRiga() + `<p class="shNote">Quello che compri non si perde mai: se affondi torna qui. Le barche rimesse in acqua le trovi nel rio davanti a casa.</p>` +
      `<h4 class="shH">MOTORI (${INV.engs.length})</h4>` + (INV.engs.length ? INV.engs.map((E, i) => { const can = !E.inb && canMount(B) && (E.on !== boatKey(B) || (!B.hullId && B.engBuy !== E.id)) && (S.boat !== B || Math.abs(B.v) < 1.5);   // anche se risulta già lì ma la barca ha ancora il suo motore
        return `<div class="shRow"><div class="shN"><b>${esc2((E.brand || "").replace(" / Mariner", "") + " " + E.name)}</b><small>${E.hp} CV · ${E.kg} kg · ${where(E)}</small></div>
        <button class="shBuy" data-e="${i}" ${can ? "" : "disabled"}>Monta</button></div>`; }).join("") : `<p class="shNote">Nessun motore: comprali da Donà (Mercury) o da Selva.</p>`) +
      `<h4 class="shH">POWER LIFT ED ELICHE (${INV.lifts.length})</h4>` + (INV.lifts.length ? INV.lifts.map((L, i) => { const can = canLift(B) && (L.eli || liftFits(L, B)) && L.on !== boatKey(B);
        return `<div class="shRow"><div class="shN"><b>${esc2(L.name)}</b><small>${L.eli ? eliTxt(L) : "fino a " + L.hpMax + " CV"} · ${where(L)}</small></div>
        <button class="shBuy" data-l="${i}" ${can ? "" : "disabled"}>Monta</button></div>`; }).join("") : `<p class="shNote">Nessun power lift né elica: li vende Nicola al Cantiere Biasin.</p>`) +
      `<h4 class="shH">BARCHE (${INV.hulls.length})</h4>` + (INV.hulls.length ? INV.hulls.map((H, i) => { const E = INV.engs.find(e => e.on === "h:" + H.id);
        return `<div class="shRow"><div class="shN"><b>${esc2((H.spec.name || "barca").replace(" (mio)", ""))}</b><small>scafo ${H.kg} kg · ${H.gond ? "a remi" : E ? E.name + " " + E.hp + " CV" : "senza motore"} · ${H.at ? (INV.lv >= 2 ? "in acqua" : "in acqua") : "in magazzino"}</small></div>
        ${H.at ? "" : `<button class="shBuy" data-h="${i}">In acqua</button>`}</div>`; }).join("") : `<p class="shNote">Nessuna barca: i cofani MT da Mardegan, tutte le Selva al Cantiere Selva.</p>`) +
      (B ? `<p class="shNote">«Monta» mette il motore sulla barca che stai usando, anche rubata: <b>${esc2(B.name || "barca")}</b>${canMount(B) ? " (anche a bordo, da fermo)" : " — a questa non si può montare un fuoribordo"}.</p>` : "");
    { const b = body.querySelector("[data-casa]"); if (b) b.onclick = () => { if (!b.dataset.ok){ b.dataset.ok = 1; b.textContent = "Sicuro?"; return; } const d = CAS.in && CAS.k === AFF.k; shopClose(); if (d) casExit(); casDisdici(); }; }
    { const b = body.querySelector("[data-comp]"); if (b) b.onclick = () => { if (casCompra(AFF.k)){ hint("Casa comprata! " + casNome(HOME), 4200); paint(); } }; }
    body.querySelectorAll("[data-pri]").forEach(b => b.onclick = () => { AFF.pri = b.dataset.pri; casNuova(); $("#shopS").textContent = "Livello " + INV.lv + " · casa: " + casNome(HOME); paint(); });
    body.querySelectorAll("[data-e]").forEach(b => b.onclick = () => { const E = INV.engs[+b.dataset.e], B2 = myBoat(); if (!canMount(B2) || (S.boat === B2 && Math.abs(B2.v) >= 1.5)) return;
      mountEngine(B2, E);
      if (S.boat === B2){ seatMan(B2); try{ SND.stop(); SND.start(B2).catch(() => {}); }catch(e){} try{ trimShow(); }catch(e){} }   // a bordo: ti risiedi al posto di guida del motore nuovo
      hint("Montato il " + E.name + " su " + (B2.name || "barca"), 2600); paint(); });
    body.querySelectorAll("[data-l]").forEach(b => b.onclick = () => { const L = INV.lifts[+b.dataset.l], B2 = myBoat(); if (!canLift(B2) || (!L.eli && !liftFits(L, B2))) return;
      mountLift(B2, L); if (S.boat === B2) liftShow(); hint("Montato il " + L.name + " su " + (B2.name || "barca"), 2600); paint(); });
    body.querySelectorAll("[data-h]").forEach(b => b.onclick = () => { const H = INV.hulls[+b.dataset.h]; if (hullLaunch(H)) hint("La tua barca è nel rio davanti a casa (" + HOME.civ + ")", 3000); paint(); });
  };
  paint(); box.style.display = "flex";
}
// casa: porta col numero civico, segnaposto su radar e mappa grande; al livello 2 si parte da qui
const HOMEM = { g: null };
function homeModel(){ const g = new THREE.Group(), cm = c => new THREE.MeshLambertMaterial({ color: c });
  const door = new THREE.Mesh(new THREE.BoxGeometry(1.3, 2.3, .12), cm(0x2f5a3a)); door.position.set(0, 1.15, 0); g.add(door);
  const fr = new THREE.Mesh(new THREE.BoxGeometry(1.6, 2.55, .08), cm(0xe8e2d4)); fr.position.set(0, 1.27, -.03); g.add(fr);
  const c = document.createElement("canvas"); c.width = 256; c.height = 128; const x = c.getContext("2d"); x.fillStyle = "#f5f1e6"; x.fillRect(0, 0, 256, 128); x.strokeStyle = "#111"; x.lineWidth = 8; x.strokeRect(6, 6, 244, 116);
  x.fillStyle = "#111"; x.font = "900 64px serif"; x.textAlign = "center"; x.fillText(HOME.civ.replace("Castello ", ""), 128, 88);
  const pl = new THREE.Mesh(new THREE.PlaneGeometry(.55, .28), new THREE.MeshLambertMaterial({ map: new THREE.CanvasTexture(c) })); pl.position.set(1.05, 1.9, .05); g.add(pl);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(.12, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffe08a })); lamp.position.set(0, 2.75, .2); g.add(lamp);
  return bake(g); }
function homeTick(){
  const k = gmM(S.lat), e = (HOME.lng - S.lng) * k.x, n = (HOME.lat - S.lat) * k.y, d = Math.hypot(e, n);
  if (!HOMEM.g && d < 400){ HOMEM.g = homeModel(); scene.add(HOMEM.g); HOMEM.g.rotation.y = (90 - HOME.out) * Math.PI / 180 - Math.PI / 2; }
  if (HOMEM.g){ HOMEM.g.visible = d < 450 && !HOME.casa; HOMEM.g.position.set(e, 0, -n); }
  // le barche davanti a casa: se il posto calcolato cade sulla riva, si spostano verso il centro del rio
  if (!HOMEM.fixed && d < 300 && bits(HOME) !== null){ HOMEM.fixed = true;
    boats.forEach(B => { if (!B.hullId) return; for (let s = 0; s < 14 && !waterOk(B); s++){ const p = gmOff(B, (HOME.cb + 90) % 360, 1); B.lat = p.lat; B.lng = p.lng; } B.home = { lat: B.lat, lng: B.lng, h: B.h }; }); }
}
function homeStart(){ S.lat = HOME.lat; S.lng = HOME.lng; S.fl = 0; S.y = S.vy = 0; S.cl = null; S.hdg = S.yaw = HOME.out; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
  WATER.lat = 1e3; WATER.tried = false; RLAST = null; try{ map.jumpTo({ center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw }); }catch(e){}
  hint("Sei a casa: " + HOME.via + ", " + HOME.civ + ". Le tue barche sono nel rio qui davanti", 3600); return true; }
/* ---------- Casa: interni di una casa popolare veneziana (Sant'Elena), grande per camminarci ----------
   Si entra a piedi dalla porta (`HOME`): «Entra in casa». Dentro: ingresso e corridoio al centro, cucina-tinello e camera matrimoniale a sinistra,
   soggiorno, bagno e cameretta a destra; pavimenti in terrazzo veneziano (seminato), parquet nelle camere, piastrelle in bagno,
   finestre con gli scuri verdi, lampadari di Murano. Coordinate locali: origine alla porta, +z verso l'interno (a ovest, rotta HOME.out+180), +x a destra.
   Dentro valgono solo i muri e i mobili di `HOUSE` (non le case della mappa); visuale dall'alto come una casa delle bambole; «Esci di casa» dalla porta. */
const HOUSE = { in: false, g: null, W: 7, D: 10, H: 2.7,
  walls: [[-7, 0, -.55, 0], [.55, 0, 7, 0], [-7, 10, 7, 10], [-7, 0, -7, 10], [7, 0, 7, 10],
    [-1.2, 0, -1.2, 2], [-1.2, 3, -1.2, 7], [-1.2, 8, -1.2, 10], [1.2, 0, 1.2, 2.2], [1.2, 3.2, 1.2, 7.2], [1.2, 8.2, 1.2, 10],
    [-7, 5, -1.2, 5], [1.2, 5.5, 5, 5.5], [6, 5.5, 7, 5.5], [4, 5.5, 4, 10]],
  solid: [] };
const houseBi = () => (HOME.out + 180) % 360;
function houseLocal(p){ const k = gmM(HOME.lat), e = (p.lng - HOME.lng) * k.x, n = (p.lat - HOME.lat) * k.y, bi = houseBi() * Math.PI / 180, bx = bi - Math.PI / 2;
  return { x: e * Math.sin(bx) + n * Math.cos(bx), z: e * Math.sin(bi) + n * Math.cos(bi) }; }
const houseWorld = (x, z) => gmOff(gmOff(HOME, houseBi(), z), (houseBi() + 270) % 360, x);
function houseBlocked(p){ const { x, z } = houseLocal(p), r = .26;
  if (x < -HOUSE.W + r || x > HOUSE.W - r || z < r || z > HOUSE.D - r) return true;
  for (const [x0, z0, x1, z1] of HOUSE.walls){ const dx = x1 - x0, dz = z1 - z0, L = dx * dx + dz * dz, t = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / L));
    if (Math.hypot(x - (x0 + t * dx), z - (z0 + t * dz)) < r + .08) return true; }
  for (const [a, b, c, d] of HOUSE.solid) if (x > a - .18 && x < c + .18 && z > b - .18 && z < d + .18) return true;
  return false; }
function houseTex(kind){
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"); let s = kind.length * 7919 + 13; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  if (kind === "terrazzo"){ x.fillStyle = "#c9a98a"; x.fillRect(0, 0, 256, 256);   // seminato veneziano: graniglia di marmi su fondo rosato
    for (let i = 0; i < 2600; i++){ const p = r(), col = p < .3 ? "#f1e9dc" : p < .5 ? "#8e3b2c" : p < .65 ? "#3d3a36" : p < .8 ? "#d9c3a0" : "#b77a5a";
      x.fillStyle = col; x.beginPath(); x.ellipse(r() * 256, r() * 256, 1 + r() * 3.5, 1 + r() * 2.5, r() * 3, 0, 7); x.fill(); }
    x.strokeStyle = "rgba(90,60,40,.35)"; x.lineWidth = 2; x.strokeRect(1, 1, 254, 254); }
  else if (kind === "parquet"){ for (let y = 0; y < 256; y += 32) for (let i = -1; i < 3; i++){ const xx = i * 128 + (y / 32 % 2) * 64; x.fillStyle = `hsl(${26 + r() * 8} ${45 + r() * 15}% ${38 + r() * 10}%)`; x.fillRect(xx, y, 127, 31);
      x.strokeStyle = "rgba(40,20,10,.25)"; for (let j = 0; j < 4; j++){ x.beginPath(); x.moveTo(xx, y + 6 + j * 7 + r() * 3); x.lineTo(xx + 127, y + 6 + j * 7 + r() * 3); x.stroke(); } } }
  else if (kind === "piastrelle"){ x.fillStyle = "#cfd8dc"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++){ x.fillStyle = (i + j) % 2 ? "#f4f6f7" : "#e3ecef"; x.fillRect(i * 32 + 1, j * 32 + 1, 30, 30); } }
  else if (kind === "muro"){ x.fillStyle = "#efe3c8"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 700; i++){ const v = 225 + r() * 25; x.fillStyle = `rgba(${v},${v - 12},${v - 40},.3)`; x.fillRect(r() * 256, r() * 256, 4 + r() * 12, 4 + r() * 12); } }
  else if (kind === "tovaglia"){ for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++){ x.fillStyle = (i + j) % 2 ? "#c62828" : "#fafafa"; x.fillRect(i * 32, j * 32, 32, 32); } }
  else if (kind === "tappeto"){ x.fillStyle = "#7b1f1f"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "#d9b26b"; x.lineWidth = 10; x.strokeRect(14, 14, 228, 228); x.lineWidth = 4; x.strokeRect(36, 36, 184, 184);
    x.fillStyle = "#1f3b5c"; x.beginPath(); x.ellipse(128, 128, 60, 40, 0, 0, 7); x.fill(); x.fillStyle = "#d9b26b"; x.beginPath(); x.ellipse(128, 128, 22, 14, 0, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
function houseModel(){
  const G = new THREE.Group(), cm = c => new THREE.MeshLambertMaterial({ color: c }), H = HOUSE.H, solid = HOUSE.solid; solid.length = 0;
  const T = { terrazzo: houseTex("terrazzo"), parquet: houseTex("parquet"), piastrelle: houseTex("piastrelle"), muro: houseTex("muro"), tovaglia: houseTex("tovaglia"), tappeto: houseTex("tappeto") };
  const M = k => new THREE.MeshLambertMaterial({ map: T[k] });
  // pavimento a riquadri di 1,2 m (terrazzo), parquet e piastrelle (60 cm)
  const floor = (x0, z0, x1, z1, k, tile, y = .03) => { const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); const uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (x1 - x0) / tile, uv.getY(i) * (z1 - z0) / tile);
    const m = new THREE.Mesh(g, M(k)); m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); G.add(m); };
  floor(-7, 0, 7, 10, "terrazzo", 1.2); floor(-7, 5, -1.2, 10, "parquet", 1.6, .04); floor(4, 5.5, 7, 10, "parquet", 1.6, .04); floor(1.2, 5.5, 4, 10, "piastrelle", .6, .04);
  // muri: intonaco color crema, zoccolo scuro, battiscopa
  const wallM = M("muro"), zoc = cm(0x8a6a4a);
  HOUSE.walls.forEach(([x0, z0, x1, z1]) => { const L = Math.hypot(x1 - x0, z1 - z0), a = Math.atan2(z1 - z0, x1 - x0);
    const g = new THREE.BoxGeometry(L + .16, H, .16), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * L / 2.5, uv.getY(i) * H / 2.5);
    const m = new THREE.Mesh(g, wallM); m.position.set((x0 + x1) / 2, H / 2, (z0 + z1) / 2); m.rotation.y = -a; G.add(m);
    const b = new THREE.Mesh(new THREE.BoxGeometry(L + .16, .1, .2), zoc); b.position.set((x0 + x1) / 2, .05, (z0 + z1) / 2); b.rotation.y = -a; G.add(b);
    const top = new THREE.Mesh(new THREE.BoxGeometry(L + .16, .04, .18), cm(0xd8cdb4)); top.position.set((x0 + x1) / 2, H + .02, (z0 + z1) / 2); top.rotation.y = -a; G.add(top); });
  // piastrelle alle pareti: cucina (dietro i fornelli) e bagno fino a 1,6 m
  const tileWall = (x0, z0, x1, z1, h) => { const L = Math.hypot(x1 - x0, z1 - z0), a = Math.atan2(z1 - z0, x1 - x0), g = new THREE.BoxGeometry(L, h, .02), uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * L / .6, uv.getY(i) * h / .6); const m = new THREE.Mesh(g, M("piastrelle")); m.position.set((x0 + x1) / 2, h / 2 + .1, (z0 + z1) / 2); m.rotation.y = -a; G.add(m); };
  tileWall(-6.9, .1, -6.9, 4.9, 1.5); tileWall(1.3, 9.9, 3.9, 9.9, 1.6); tileWall(3.9, 5.6, 3.9, 9.9, 1.6); tileWall(1.3, 5.6, 1.3, 9.9, 1.6);
  // porte aperte (anta di legno contro il muro) e telaio
  const wood = cm(0x6b4226), woodL = cm(0x9a6a3e), white = cm(0xf4f1ea);
  const door = (x, z, ax, w) => { const leaf = new THREE.Mesh(new THREE.BoxGeometry(ax ? .05 : w, 2.1, ax ? w : .05), woodL); leaf.position.set(x + (ax ? .1 : w / 2 + .05), 1.06, z + (ax ? w / 2 + .05 : .1)); G.add(leaf);
    const top = new THREE.Mesh(new THREE.BoxGeometry(ax ? .2 : w + .1, .12, ax ? w + .1 : .2), white); top.position.set(x, 2.16, z); G.add(top); };
  door(-1.2, 2.5, true, 1); door(1.2, 2.7, true, 1); door(-1.2, 7.5, true, 1); door(1.2, 7.7, true, 1); door(5.5, 5.5, false, 1);
  const front = new THREE.Mesh(new THREE.BoxGeometry(1.1, .12, .2), white); front.position.set(0, 2.16, 0); G.add(front);
  // finestre: vetro, telaio bianco, scuri verdi aperti (anche fuori)
  const glass = new THREE.MeshLambertMaterial({ color: 0x8fb6c9, transparent: true, opacity: .55 }), scuri = cm(0x2f5a3a);
  const win = (x, z, ax, w) => { const g = new THREE.Mesh(new THREE.BoxGeometry(ax ? .2 : w, 1.4, ax ? w : .2), glass); g.position.set(x, 1.55, z); G.add(g);
    const fr = new THREE.Mesh(new THREE.BoxGeometry(ax ? .22 : w + .14, .08, ax ? w + .14 : .22), white); fr.position.set(x, .86, z); G.add(fr); const fr2 = fr.clone(); fr2.position.y = 2.26; G.add(fr2);
    [-1, 1].forEach(sd => { const s = new THREE.Mesh(new THREE.BoxGeometry(ax ? .04 : w / 2, 1.45, ax ? w / 2 : .04), scuri);
      if (ax) s.position.set(x + (x < 0 ? -.13 : .13), 1.55, z + sd * (w * .75)); else s.position.set(x + sd * (w * .75), 1.55, z + (z < 1 ? -.13 : .13)); G.add(s); }); };
  win(-4.2, 0, false, 1.2); win(4.2, 0, false, 1.2); win(-4, 10, false, 1.2); win(2.6, 10, false, .7); win(5.5, 10, false, 1); win(-7, 2.5, true, 1.1); win(-7, 7.5, true, 1.1); win(7, 2.5, true, 1.1); win(7, 7.8, true, 1);
  // mobili (box + parti), i solidi bloccano il passaggio
  const box = (x0, z0, x1, z1, y0, h, mat, isSolid) => { const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, h, z1 - z0), typeof mat === "number" ? cm(mat) : mat); m.position.set((x0 + x1) / 2, y0 + h / 2, (z0 + z1) / 2); G.add(m); if (isSolid) solid.push([x0, z0, x1, z1]); return m; };
  const cyl = (x, z, r, y0, h, col, seg = 12) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), cm(col)); m.position.set(x, y0 + h / 2, z); G.add(m); return m; };
  // --- cucina e tinello
  box(-6.95, .4, -6.35, 4.1, 0, .86, 0xf2efe8, true); box(-6.97, .38, -6.33, 4.12, .86, .04, 0x7a5a3a);   // mobili bassi e piano di lavoro
  for (let z = .6; z < 4; z += .6){ box(-6.36, z + .02, -6.34, z + .56, .1, .7, 0xdcd6ca); cyl(-6.33, z + .29, .015, .5, .1, 0x888888, 6); }
  box(-6.9, 1.2, -6.4, 1.8, .9, .03, 0x222222); [1.35, 1.65].forEach(z => [-6.8, -6.5].forEach(x => cyl(x, z, .09, .93, .02, 0x444444)));   // fornelli
  box(-6.9, 2.6, -6.45, 3.3, .82, .08, 0xc9cfd3); cyl(-6.85, 2.95, .02, .9, .35, 0xb0b0b0, 6);   // lavello e rubinetto
  box(-6.95, 4.2, -6.3, 4.85, 0, 1.85, 0xf7f7f7, true); box(-6.31, 4.3, -6.29, 4.4, 1.1, .5, 0x9e9e9e);   // frigorifero
  box(-6.97, .5, -6.62, 3.9, 1.5, .7, 0xf2efe8);   // pensili
  box(-4.8, 2.2, -3.2, 3.2, .74, .04, new THREE.MeshLambertMaterial({ map: T.tovaglia }), false); solid.push([-4.8, 2.2, -3.2, 3.2]);
  [[-4.7, 2.3], [-3.3, 2.3], [-4.7, 3.1], [-3.3, 3.1]].forEach(([x, z]) => box(x - .03, z - .03, x + .03, z + .03, 0, .74, 0x6b4226));
  [[-4.4, 1.8], [-3.6, 1.8], [-4.4, 3.6], [-3.6, 3.6]].forEach(([x, z]) => { box(x - .22, z - .22, x + .22, z + .22, .44, .05, 0x8b5a2b); box(x - .22, z + (z > 2.7 ? .18 : -.22), x + .22, z + (z > 2.7 ? .22 : -.18), .44, .5, 0x8b5a2b); [[-.18, -.18], [.18, -.18], [-.18, .18], [.18, .18]].forEach(([a, b]) => box(x + a - .02, z + b - .02, x + a + .02, z + b + .02, 0, .44, 0x6b4226)); });
  box(-5.2, 4.5, -3, 4.95, 0, 1.05, 0x7a4b2a, true); box(-5.1, 4.52, -3.1, 4.54, .2, .7, 0x8f5d36); box(-5.15, 4.6, -3.05, 4.95, 1.05, .9, 0x7a4b2a); box(-5.05, 4.58, -3.15, 4.6, 1.15, .7, glass);   // credenza
  [[-4.6, .07], [-4.2, .07], [-3.8, .07]].forEach(([x]) => cyl(x, 4.75, .06, 1.2, .14, 0xe8e2d0, 10));   // piatti in vetrina
  // --- soggiorno
  box(6.05, 1.2, 6.95, 3.9, 0, .45, 0x2e6b4f, true); box(6.65, 1.2, 6.95, 3.9, .45, .45, 0x2e6b4f); box(6.05, 1.1, 6.95, 1.3, .45, .25, 0x2e6b4f); box(6.05, 3.8, 6.95, 4.0, .45, .25, 0x2e6b4f);   // divano di velluto
  [[6.4, 1.7], [6.4, 2.55], [6.4, 3.4]].forEach(([x, z]) => box(x - .3, z - .4, x + .3, z + .4, .45, .1, 0x3c8060));
  box(3.9, 3.9, 4.7, 4.7, 0, .42, 0x8c2f2f, true); box(3.9, 4.55, 4.7, 4.7, .42, .5, 0x8c2f2f); box(3.9, 3.9, 4.02, 4.7, .42, .25, 0x8c2f2f); box(4.58, 3.9, 4.7, 4.7, .42, .25, 0x8c2f2f);   // poltrona
  { const t = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.4), new THREE.MeshLambertMaterial({ map: T.tappeto })); t.rotation.x = -Math.PI / 2; t.position.set(4.5, .045, 2.6); G.add(t); }
  box(4.1, 2.25, 5.1, 2.95, .38, .04, 0x5a3a20, true); [[4.15, 2.3], [5.05, 2.3], [4.15, 2.9], [5.05, 2.9]].forEach(([x, z]) => box(x - .02, z - .02, x + .02, z + .02, 0, .38, 0x5a3a20));   // tavolino
  box(1.3, 1.6, 1.75, 3.6, 0, .55, 0x5a3a20, true); box(1.4, 2.0, 1.48, 3.2, .55, .7, 0x111111); box(1.48, 2.05, 1.49, 3.15, .6, .6, 0x1b2a3a);   // mobile e televisore
  box(1.6, 5.0, 3.6, 5.42, 0, 2.1, 0x6b4226, true); for (let y = .45; y < 2.1; y += .42) box(1.62, 5.0, 3.58, 5.02, y, .03, 0x4a2e16);   // libreria
  for (let i = 0; i < 30; i++){ const x = 1.7 + (i % 15) * .125, y = .5 + Math.floor(i / 15) * .84; box(x, 5.05, x + .1, 5.3, y, .3, [0x8b1e1e, 0x1e4b8b, 0x2e6b3a, 0xc9a227, 0x5a3a7a][i % 5]); }
  // --- camera matrimoniale
  box(-6.95, 6.5, -4.9, 8.7, 0, .5, 0xf4efe6, true); box(-6.95, 6.5, -6.85, 8.7, .5, .7, 0x6b4226); box(-6.6, 6.6, -6.1, 8.6, .5, .12, 0xffffff);   // letto
  box(-6.0, 6.45, -4.85, 8.75, .5, .06, 0x2c4f7c);   // coperta
  [[6.1, 6.45], [8.75, 9.1]].forEach(([a, b]) => box(-6.95, a, -6.5, b, 0, .55, 0x6b4226, true));   // comodini
  cyl(-6.75, 6.3, .1, .55, .3, 0xf3d9a0, 10);
  box(-3.6, 9.35, -1.35, 9.95, 0, 2.25, 0x5e3a1f, true); box(-2.5, 9.33, -2.46, 9.35, .2, 1.9, 0x3e2412);   // armadio
  box(-4.1, 5.1, -2.6, 5.6, 0, .9, 0x6b4226, true); box(-3.85, 5.12, -2.85, 5.14, 1.0, .8, 0xc9d6dc);   // comò e specchio
  // --- bagno
  box(1.25, 9.15, 3.95, 9.95, 0, .55, 0xf7f7f7, true); box(1.35, 9.25, 3.85, 9.85, .5, .06, 0x8fc4d8);   // vasca
  box(3.45, 6.0, 3.95, 6.6, 0, .42, 0xffffff, true); box(3.75, 6.05, 3.95, 6.55, .42, .4, 0xffffff);   // WC
  box(3.5, 6.9, 3.95, 7.4, 0, .4, 0xffffff, true);   // bidet
  box(3.5, 7.6, 3.95, 8.3, .8, .12, 0xffffff, true); box(3.55, 7.65, 3.95, 8.25, 0, .8, 0xeeeeee); box(3.93, 7.7, 3.95, 8.2, 1.15, .7, 0xc9d6dc);   // lavandino e specchio
  // --- cameretta
  box(6.05, 7.5, 6.95, 9.95, 0, .45, 0xf4efe6, true); box(6.05, 7.6, 6.95, 9.9, .45, .07, 0xe07b2a); box(6.85, 9.85, 6.95, 9.95, .45, .6, 0x6b4226);   // letto singolo arancione
  box(4.05, 8.4, 4.7, 9.7, .74, .04, 0xe8dcc0, true); [[4.1, 8.45], [4.65, 8.45], [4.1, 9.65], [4.65, 9.65]].forEach(([x, z]) => box(x - .02, z - .02, x + .02, z + .02, 0, .74, 0x888888));   // scrivania
  box(4.8, 8.8, 5.2, 9.2, 0, .45, 0x2a62b8, true);
  box(4.05, 5.6, 4.65, 6.7, 0, 2.0, 0x8b5a2b, true);   // armadio piccolo
  { const c = document.createElement("canvas"); c.width = 128; c.height = 192; const x = c.getContext("2d"); ["#e8721c", "#1d1d1d", "#14804a"].forEach((col, i) => { x.fillStyle = col; x.fillRect(0, i * 64, 128, 64); });   // bandiera arancioneroverde
    const p = new THREE.Mesh(new THREE.PlaneGeometry(.7, 1), new THREE.MeshLambertMaterial({ map: new THREE.CanvasTexture(c) })); p.position.set(6.92, 1.7, 6.2); p.rotation.y = -Math.PI / 2; G.add(p); }
  // --- ingresso e corridoio
  box(-1.15, .7, -.85, 1.8, 0, .8, 0x6b4226, true); box(-1.12, .9, -1.1, 1.6, 1.1, .8, 0xc9d6dc);   // consolle e specchio
  box(.9, .3, 1.15, .55, 0, .5, 0x2f5a3a, true);   // portaombrelli
  { const t = new THREE.Mesh(new THREE.PlaneGeometry(1.2, .7), cm(0x8a3324)); t.rotation.x = -Math.PI / 2; t.position.set(0, .045, .6); G.add(t); }   // zerbino
  { const c = document.createElement("canvas"); c.width = 256; c.height = 192; const x = c.getContext("2d"); x.fillStyle = "#a3161a"; x.fillRect(0, 0, 256, 192); x.fillStyle = "#e2b23a"; x.beginPath(); x.arc(128, 90, 52, 0, 7); x.fill();
    x.fillStyle = "#a3161a"; x.font = "900 54px serif"; x.textAlign = "center"; x.fillText("S M", 128, 108); x.fillStyle = "#e2b23a"; for (let i = 0; i < 6; i++) x.fillRect(16 + i * 40, 160, 24, 32);   // bandiera di San Marco stilizzata
    const p = new THREE.Mesh(new THREE.PlaneGeometry(1, .75), new THREE.MeshLambertMaterial({ map: new THREE.CanvasTexture(c) })); p.position.set(1.11, 1.7, 5); p.rotation.y = -Math.PI / 2; G.add(p); }
  // lampadari di Murano (vetro colorato) e luce calda
  const lamp = (x, z) => { cyl(x, z, .01, 2.2, .5, 0x777777, 4); const cols = [0xff5a7a, 0x56c1ff, 0xffd35a, 0x7ee07e, 0xffffff];
    for (let i = 0; i < 6; i++){ const a = i / 6 * Math.PI * 2, m = new THREE.Mesh(new THREE.ConeGeometry(.08, .3, 8), new THREE.MeshBasicMaterial({ color: cols[i % 5] })); m.position.set(x + Math.cos(a) * .32, 2.05, z + Math.sin(a) * .32); m.rotation.z = Math.PI; G.add(m); }
    const s = new THREE.Mesh(new THREE.SphereGeometry(.14, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff1c4 })); s.position.set(x, 2.1, z); G.add(s); };
  lamp(-4, 2.7); lamp(4.5, 2.6); lamp(-4.3, 7.5); lamp(0, 5);
  // tetto visto da fuori? no: si vede dall'alto come una casa delle bambole. Pavimento esterno coperto sotto i muri
  return bake(G);
}
function houseTick(){
  const k = gmM(S.lat), e = (HOME.lng - S.lng) * k.x, n = (HOME.lat - S.lat) * k.y;
  if (HOUSE.in){ if (!HOUSE.g){ HOUSE.g = houseModel(); scene.add(HOUSE.g); } HOUSE.g.visible = true; HOUSE.g.position.set(e, .01, -n); HOUSE.g.rotation.y = (90 - (houseBi() + 270) % 360) * Math.PI / 180;
    const { x, z } = houseLocal(S); return Math.abs(x) < .8 && z < 1.3 && !S.boat ? (HOUSE.outObj = HOUSE.outObj || { house: "out" }) : null; }
  if (HOUSE.g) HOUSE.g.visible = false; if (HOME.casa) return null;
  const o = gmOff(HOME, HOME.out, .8), d = Math.hypot((o.lat - S.lat) * k.y, (o.lng - S.lng) * k.x);
  if (d < 12 && !CAS.g) casLoadIn(); return d < 2.4 && !S.boat && !S.cl && !S.swim ? (HOUSE.inObj = HOUSE.inObj || { house: "in" }) : null;
}
function houseHide(on){ GTVH.home = on ? [{ type: "Polygon", coordinates: [[[-7.3, -.3], [7.3, -.3], [7.3, 10.3], [-7.3, 10.3], [-7.3, -.3]].map(([x, z]) => { const q = houseWorld(x, z); return [q.lng, q.lat]; })] }] : null; hideApply(); }
function houseEnter(){ if (!CAS.g) casLoadIn(); casEnter("casa0", "casa", { lat: HOME.lat, lng: HOME.lng, out: HOME.out }); }
function houseEnterVecchia(){ HOUSE.in = true; HOUSE.v0 = { z: S.zoom, p: S.pitch }; S.zoom = 21; S.pitch = 38; const p = houseWorld(0, 1.6); S.lat = p.lat; S.lng = p.lng; S.fl = 0; S.y = S.vy = 0; S.cruise = null;
  S.hdg = S.yaw = houseBi(); if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } houseHide(true); hint("Sei a casa: " + HOME.via + ", " + HOME.civ, 2600); }
function houseExit(){ HOUSE.in = false; if (HOUSE.v0){ S.zoom = HOUSE.v0.z; S.pitch = HOUSE.v0.p; } const p = gmOff(HOME, HOME.out, 1.6); S.lat = p.lat; S.lng = p.lng; S.hdg = S.yaw = HOME.out; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } houseHide(false); saveGame(); }
// sagome nascoste nella mappa (cantiere Selva, casa quando sei dentro): un solo elenco per salHideBase di app.js
const GTVH = {};
function hideApply(){ window.GTV_HIDE = [].concat(...Object.values(GTVH).filter(Boolean)); try{ if (typeof salHideBase === "function") salHideBase(); }catch(e){} }
/* ---------- Interno della chiesa dei Gesuiti (`CHI`; dalle foto di Pietro) ----------
   gtvenice/gesuiti-dentro.glb (fatto da strumenti/gesuiti): navata, sei cappelle, crociera con la cupola ribassata, transetto, presbiterio con l'altare a colonne tortili,
   pulpito, confessionali, banchi. La luce (finestre + lampade, con i rimbalzi) è già calcolata nei colori dei vertici: materiali senza luci, costa poco.
   Sta al posto vero, dentro la pianta della chiesa, a grandezza vera; dentro la telecamera è quella normale alle spalle (il soffitto si guarda) e fuori non si disegna niente.
   Coordinate locali = quelle di GES in app.js: x lungo la facciata (0 = asse), z verso il campo (dentro è negativo). Si scarica entro 70 m dal portale. */
const CHI = { in: false, g: null, loading: false, out: null };
const chiOn = () => EMB && typeof GES !== "undefined";
function chiWorld(x, z){ const q = gesLL(x, z); return { lng: q[0], lat: q[1] }; }
function chiLocal(p){ const o = chiWorld(0, 0), k = gmM(o.lat), e = (p.lng - o.lng) * k.x, n = (p.lat - o.lat) * k.y, r = GES.rt * Math.PI / 180; return { x: e * Math.sin(r) + n * Math.cos(r), z: e * Math.cos(r) - n * Math.sin(r) }; }
// dove si cammina (rettangoli in |x|, z) e cosa è solido: [x0, x1, z0, z1, lato (0 = tutti e due)]
const CHI_W = [[-1, 6.55, -30.2, -1.75], [-1, 12.35, -43.65, -29.95], [7.4, 12.15, -48.6, -44.5], [8.1, 11.5, -44.7, -43.3]].concat([-6.5, -15.2, -23.9].flatMap(c => [[6.4, 7.95, c - 2.3, c + 2.3], [7.8, 12.2, c - 2.7, c + 2.7]]));
const CHI_S = [[1.15, 4.22, -26.85, -3.85], [5.45, 6.9, -29.3, -26.9], [5.45, 6.9, -12.05, -9.65], [5.45, 6.9, -20.75, -18.35, 1], [0, 1.85, -2.4, -1.4], [2.55, 3.45, -2.9, -1.95], [0, 5.05, -44, -42.4], [8.95, 12.4, -40.3, -33.3], [10.9, 12.4, -42.8, -40.4, 1], [8.55, 10.95, -30.6, -29.8], [7.3, 12.2, -48.7, -46.6]]
  .concat([-6.5, -15.2, -23.9].flatMap(c => [[10.2, 12.3, c - 2.1, c + 2.1], [7.1, 7.6, c - 2.3, c - .65], [7.1, 7.6, c + .65, c + 2.3]]));
function chiBlocked(p, r = .28, y = 0){ const { x, z } = chiLocal(p), a = Math.abs(x);
  for (const [dx, dz] of [[r, 0], [-r, 0], [0, r], [0, -r]]){ const u = Math.abs(x + dx), w = z + dz; if (!CHI_W.some(q => u >= q[0] && u <= q[1] && w >= q[2] && w <= q[3])) return true; }
  if (y < .3 && tesSolido("ges", x, z, r)) return true;
  return CHI_S.some((q, i) => (y < 1 || (i && i !== 6 && q[1] - q[0] > .6)) && (!q[4] || q[4] * x > 0) && a > q[0] - r && a < q[1] + r && z > q[2] - r && z < q[3] + r); }
function chiLoad(){ if (CHI.g || CHI.loading) return; CHI.loading = true;
  new GLTFLoader().load("gtvenice/gesuiti-dentro.glb?v=1", g => { const G = new THREE.Group(); CHI.luce = []; CHI.mat = [];
    g.scene.traverse(o => { if (!o.isMesh) return; const m = o.material; m.fog = false; m.toneMapped = false; o.frustumCulled = false; if (m.map) m.map.anisotropy = 4; (m.name === "luce" ? CHI.luce : CHI.mat).push([m, m.color.clone()]); });
    G.add(g.scene); G.visible = false; scene.add(G); CHI.g = G; CHI.loading = false; try{ renderer.compile(G, cam); }catch(e){} },
    undefined, e => { console.warn("gesuiti dentro", e); setTimeout(() => { CHI.loading = false; }, 15000); }); }
/* ---------- Tesori nelle chiese (`TES`; richiesta di Pietro: 3 per ogni chiesa con l'interno, 100/150/200 schei) ----------
   Un forziere si apre avvicinandosi, una volta sola per giocatore (`ln_gtv_tes`, segue l'account), poi resta aperto e vuoto. Nuova chiesa con l'interno = nuova voce qui
   ([x, z, rotazione in gradi, schei] nelle coordinate del suo interno), `tesFai` quando il modello è pronto e `tesTick` mentre si è dentro. */
const TES = { ges: [[-9.1, -26.1, 0, 100], [9.1, -17.4, 0, 150], [-11.7, -45.1, 90, 200]] }, TESP = Object.assign({}, store.get("ln_gtv_tes", {}) || {}), TESG = {};
function tesModel(){ const M = c => new THREE.MeshBasicMaterial({ color: c, fog: false, toneMapped: false }), L = M(0x5a3517), L2 = M(0x42260f), O = M(0xc99a35), OS = M(0x8f6a1f), N = M(0x1c0f06), G = new THREE.Group(), W = .62, D = .4, H = .26;
  const box = (p, m, w, h, d, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); p.add(b); return b; };
  box(G, L, W, .03, D, 0, .015, 0); box(G, L, W, H, .03, 0, H / 2, D / 2 - .015); box(G, L2, W, H, .03, 0, H / 2, -D / 2 + .015); [-1, 1].forEach(s => box(G, L2, .03, H, D, s * (W / 2 - .015), H / 2, 0)); box(G, N, W - .06, .01, D - .06, 0, .035, 0);
  [-.24, 0, .24].forEach(x => box(G, x ? OS : O, .05, H + .01, D + .02, x, H / 2, 0).scale.z = 1.001); box(G, N, W - .06, H - .03, D - .06, 0, H / 2 + .012, 0).material = N;   // dentro è buio
  box(G, O, W + .02, .025, .02, 0, H - .01, D / 2 + .004); box(G, O, .1, .1, .03, 0, H - .05, D / 2 + .02); box(G, N, .02, .035, .01, 0, H - .055, D / 2 + .037);
  const C = new THREE.Group(), sh = new THREE.CylinderGeometry(D / 2, D / 2, W, 14, 1, false, 0, Math.PI); sh.rotateZ(Math.PI / 2); C.position.set(0, H, -D / 2); G.add(C);
  const cop = new THREE.Mesh(sh, L); cop.material.side = THREE.DoubleSide; C.add(cop); cop.position.z = D / 2; [-.24, 0, .24].forEach(x => { const f = new THREE.CylinderGeometry(D / 2 + .008, D / 2 + .008, .05, 14, 1, false, 0, Math.PI); f.rotateZ(Math.PI / 2); const m = new THREE.Mesh(f, x ? OS : O); m.material.side = THREE.DoubleSide; m.position.set(x, 0, D / 2); C.add(m); });
  sh.computeBoundingBox(); if (sh.boundingBox.max.y < .05){ C.children.forEach(m => { m.rotation.x = Math.PI; }); }   // la gobba del coperchio sta in alto
  const V = new THREE.Group(), cg = new THREE.CylinderGeometry(.028, .028, .008, 10), mo = [M(0xf2c230), M(0xffe27a), M(0xd49a1a)], r = i => { const v = Math.sin(i * 91.7) * 4375.5; return v - Math.floor(v); };
  for (let i = 0; i < 60; i++){ const m = new THREE.Mesh(cg, mo[i % 3]), x = (r(i) - .5) * (W - .14), z = (r(i + 80) - .5) * (D - .13); m.position.set(x, H - .01 + .05 * (1 - Math.abs(x) * 2.6) + r(i + 9) * .015, z); m.rotation.set((r(i + 30) - .5) * 1.1, 0, (r(i + 50) - .5) * 1.1); V.add(m); }
  const vb = bake(V); vb.visible = false; G.add(vb); G.userData = { cop: C, oro: vb }; return G; }
function tesFai(id, P){ if (TESG[id] || !P) return; const pr = TESP[id] || []; TESG[id] = TES[id].map(([x, z, a], i) => { const g = tesModel(); g.position.set(x, 0, z); g.rotation.y = a * Math.PI / 180; P.add(g); if (pr[i]) g.userData.cop.rotation.x = -1.9; return { g, i, t: 0, preso: !!pr[i] }; }); }
const tesSolido = (id, x, z, r) => TES[id].some(q => Math.abs(x - q[0]) < .22 + r && Math.abs(z - q[1]) < .33 + r);
function tesTick(id, p, now){ const L = TESG[id]; if (!L) return;
  for (const T of L){ const q = TES[id][T.i], U = T.g.userData;
    if (!T.preso && Math.hypot(p.x - q[0], p.z - q[1]) < 1.15){ T.preso = true; T.t = now; U.oro.visible = true; const a = TESP[id] || (TESP[id] = []); a[T.i] = 1; store.set("ln_gtv_tes", TESP); addSchei(q[3]); hint("Tesoro: " + q[3] + " schei", 2600); if (navigator.vibrate) try{ navigator.vibrate([20, 40, 30]); }catch(e){} }
    if (T.t){ const s = (now - T.t) / 1000, k = Math.min(1, s / .7); U.cop.rotation.x = -1.9 * k * (2 - k); U.oro.visible = s < 2.6; U.oro.position.y = s > 1.6 ? -(s - 1.6) * .12 : 0; if (s > 2.7) T.t = 0; } } }
function chiTick(now){
  if (!chiOn()) return null;
  if (CHI.in){ const o = CHI.o || (CHI.o = chiWorld(0, 0)), k = gmM(S.lat), G = CHI.g; G.visible = true; G.position.set((o.lng - S.lng) * k.x, .012, -(o.lat - S.lat) * k.y); G.rotation.y = (90 - GES.rt) * Math.PI / 180;
    if (GES.g) GES.g.visible = false; tesFai("ges", G); tesTick("ges", chiLocal(S), now);
    const nt = !!BRI.night; if (CHI.nt !== nt){ CHI.nt = nt; CHI.luce.forEach(([m, c]) => nt ? m.color.setRGB(.012, .02, .05) : m.color.copy(c)); CHI.mat.forEach(([m, c]) => nt ? m.color.setRGB(c.r * .62, c.g * .5, c.b * .38) : m.color.copy(c)); }   // di notte: finestre buie, luce calda delle lampade
    const { x, z } = chiLocal(S); return Math.abs(x) < 2.6 && z > -5.8 ? (CHI.outO = CHI.outO || { chi: "out" }) : null; }
  if (CHI.g) CHI.g.visible = false;
  if (!playing || NOST || MIS.on || CRO.on || SKY.on || S.boat || S.car || S.pass || S.cl || S.swim || RESC.st || HOUSE.in || BIA.in || SHIP.in || PON.in || !GES.g) return null;
  if (now - (CHI.t || 0) > 250){ CHI.t = now; const { x, z } = chiLocal(S), d = Math.hypot(x, z - 1.5); CHI.near = d < 3.6 && z > -.5; if (d < 70) chiLoad(); }
  return CHI.near ? (CHI.inO = CHI.inO || { chi: "in" }) : null; }
function chiPut(x, z, h){ const p = chiWorld(x, z); S.lat = p.lat; S.lng = p.lng; S.fl = 0; S.y = S.vy = 0; S.v = 0; S.cruise = null; S.camE = 0; S.hdg = S.yaw = h; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function chiEnter(){ if (!CHI.g){ chiLoad(); hint("Apro la chiesa…", 1800); return; }
  CHI.in = true; CHI.near = false; document.documentElement.classList.add("gtvChi"); chiPut(0, -5, (GES.rt + 270) % 360); hint("Chiesa di Santa Maria Assunta, detta dei Gesuiti", 2800); }
function chiExit(){ CHI.in = false; if (CHI.g) CHI.g.visible = false; document.documentElement.classList.remove("gtvChi"); if (GES.g) GES.g.visible = true; chiPut(0, 4.3, (GES.rt + 90) % 360); CHI.t = 0; try{ saveGame(); }catch(e){} }
/* ---------- Interno del Campanile di San Marco (`CMP`; dalle 4 foto di Pietro) ----------
   gtvenice/campanile.glb (fatto da strumenti/campanile/camp.py; le misure qui sotto sono le stesse): atrio, 16 rampe metalliche attorno alla gabbia dell'ascensore,
   cella campanaria a 49,6 m con cinque campane. Luce già calcolata nei vertici. Sta al posto vero dentro la torre (`SMK_CAMP` di app.js); mentre si è dentro il campanile
   esterno è nascosto e dalla cella si vede la città vera. Coordinate locali: x a destra e z verso la porta guardando la facciata da fuori, origine = centro della torre. */
const CMP = { in: false, g: null, loading: false, at: 0, ride: null, sh: 1, R: 2, H: 4.3, I: 3, RI: 3.1, N: 16, Y: 49.6, L: 5.25, E: 1.27 };
const cmpOn = () => EMB && typeof SMK_CAMP !== "undefined" && !!SMK_CAMP.g;
function cmpWorld(x, z){ const C = SMK_CAMP, r = C.b * Math.PI / 180, e = C.c[0] + z * Math.sin(r) - x * Math.cos(r), n = C.c[1] + z * Math.cos(r) + x * Math.sin(r), q = salLL(SAL_O, e, n); return { lng: q[0], lat: q[1] }; }
function cmpLocal(p){ const C = SMK_CAMP, q = salEN(SAL_O, p.lng, p.lat), e = q[0] - C.c[0], n = q[1] - C.c[1], r = C.b * Math.PI / 180; return { x: -e * Math.cos(r) + n * Math.sin(r), z: e * Math.sin(r) + n * Math.cos(r) }; }
// quote dei piani in un punto: terra, rampe (la rampa f sta sul lato f % 4), pianerottoli, cella
function cmpH(x, z){ const C = CMP, H = [], ax = Math.abs(x), az = Math.abs(z);
  if (ax <= C.H && az <= C.H){ H.push(0);
    for (let k = 0; k < 4; k++){ const u = k === 0 ? x : k === 1 ? z : k === 2 ? -x : -z, w = k === 0 ? z : k === 1 ? -x : k === 2 ? -z : x; if (w > -C.I) continue;
      if (Math.abs(u) <= C.I) for (let f = k; f < C.N; f += 4) H.push(f * C.RI + Math.max(0, Math.min(C.RI, (u + C.I) / (2 * C.I) * C.RI + .06))); else if (u > C.I) for (let f = k; f < C.N - 1; f += 4) H.push((f + 1) * C.RI); } }
  if (ax <= C.L && az <= C.L && !(x > -C.H && x < -C.I && az < C.I)) H.push(C.Y);
  return H; }
function cmpFloor(p, Z){ if (CMP.ride) return CMP.ride.y; const { x, z } = cmpLocal(p); let f = 0; for (const h of cmpH(x, z)) if (h <= Z + STEP && h > f) f = h; return f; }
// solidi: [x0, x1, z0, z1, y0, y1]
const CMP_S = (() => { const Y = 49.6, S = [[-3, 3, -3.03, -2.97, -1, 1.5], [-3.03, -2.97, -3, 3.05, Y - .9, Y + 1], [-4.4, -3, 3, 3.05, Y - .9, Y + 1], [-4.4, -4.32, -3, 3.05, Y - .9, Y + 1], [1.3, 2.1, -1.05, .6, Y - .5, Y + 1.5], [4.05, 4.55, -.25, .25, Y - .5, Y + .8], [2.66, 4.4, 1.5, 2.22, -1, 1.1]];
  [0, Y].forEach(y => [-1, 1].forEach(s => S.push([Math.min(s * .62, s * 1.45), Math.max(s * .62, s * 1.45), 1.2, 1.58, y - .5, y + 1.1])));
  [-2.45, 0, 2.45].forEach(c => S.push([c - .55, c + .55, 4.65, 6, Y - .5, Y + 1.2], [c - .55, c + .55, -6, -4.65, Y - .5, Y + 1.2], [4.65, 6, c - .55, c + .55, Y - .5, Y + 1.2], [-6, -4.65, c - .55, c + .55, Y - .5, Y + 1.2]));
  [-1, 1].forEach(a => [-1, 1].forEach(b => S.push([Math.min(a * 4.74, a * 6), Math.max(a * 4.74, a * 6), Math.min(b * 4.74, b * 6), Math.max(b * 4.74, b * 6), Y - .5, Y + 7])));
  return S; })();
function cmpBlocked(p, Z, r = .26){ if (CMP.ride) return true; const q = cmpLocal(p), C = CMP;
  for (const [dx, dz] of [[r, 0], [-r, 0], [0, r], [0, -r], [0, 0]]){ const x = q.x + dx, z = q.z + dz, ax = Math.abs(x), az = Math.abs(z), l = Z > C.Y - .6 ? C.L : C.H; if (ax > l || az > l || (ax < C.E && az < C.E)) return true;
    let f = -9; for (const h of cmpH(x, z)){ if (h > Z + STEP){ if (h < Z + 1.6) return true; } else if (h > f) f = h; }
    if (f < S.fl - .7) return true;   // vuoto: c'è la ringhiera
    for (const s of CMP_S) if (Z > s[4] && Z < s[5] && x > s[0] && x < s[1] && z > s[2] && z < s[3]) return true; }
  return false; }
// muri e solai per i colpi
function cmpMuro(p, y){ const { x, z } = cmpLocal(p), C = CMP, a = Math.max(Math.abs(x), Math.abs(z)); if (y < 0 || y > C.Y + 6.6) return true; if (y < C.Y - .5 && a > C.H) return true; if (a > 40) return false; if (y > C.Y - .5 && y < C.Y + .7 && a > C.L && a < 6) return true;
  if (cmpH(x, z).some(h => h > .5 && y < h && y > h - .25)) return true; return CMP_S.some(s => s[4] > -1.1 && s[1] - s[0] > .2 && y > s[4] && y < s[5] && x > s[0] && x < s[1] && z > s[2] && z < s[3]); }
// telecamera alle spalle tra i muri: si accorcia e si sposta verso il lato libero
function cmpCam(R){ const C = CMP, k = gmM(S.lat), y0 = (S.camE || 0) + 1.35, free = sh => { let ok = .55; const s0 = SHOULDER * sh;
    for (let d = .4; d <= R + .1; d += .15){ const p = gmOff(gmOff(S, (S.yaw + 90) % 360, s0 * Math.min(1, d / 2.1)), (S.yaw + 180) % 360, d), { x, z } = cmpLocal(p), a = Math.max(Math.abs(x), Math.abs(z)), y = y0 + d * .14;
      if (a > (y < C.Y ? C.H - .22 : a < 4.75 || [-2.45, 0, 2.45].some(c => Math.abs(Math.min(Math.abs(x), Math.abs(z)) - Math.abs(c)) < .4) || Math.min(Math.abs(x), Math.abs(z)) > 4.4 ? 4.75 : 5.3) || (!C.ride && a < C.E + .22) || cmpH(x, z).some(h => h > .1 && h > y - 1.05 + .7 && h < y + .4)) break; ok = d; } return Math.min(R, ok); };
  let b = 1, br = free(1); for (const sh of [.4, 0, -.6]){ if (br >= R * .9) break; const q = free(sh); if (q > br + .15){ br = q; b = sh; } }
  C.sh += (b - C.sh) * .12; C.R = br < C.R ? C.R + (br - C.R) * .35 : C.R + (br - C.R) * .06; return Math.max(.55, Math.min(R, C.R)); }
function cmpLoad(){ if (CMP.g || CMP.loading) return; CMP.loading = true;
  new GLTFLoader().load("gtvenice/campanile.glb?v=1", g => { const G = new THREE.Group(), C = CMP; C.mat = [];
    g.scene.traverse(o => { if (!o.isMesh) return; const m = o.material, V = { vetro: .16, scurov: .72 }[m.name]; m.fog = false; m.toneMapped = false; o.frustumCulled = false; if (m.map) m.map.anisotropy = 4; if (V){ m.transparent = true; m.opacity = V; } if (m.transparent) m.depthWrite = false; if (!C.mat.some(q => q[0] === m)) C.mat.push([m, m.color.clone()]); });
    G.add(g.scene); C.cab = g.scene.getObjectByName("cab"); const p = g.scene.getObjectByName("porta"); C.y0 = C.cab.position.y; C.pa = p; C.pb = p.clone(); C.pb.position.y += C.Y; p.parent.add(C.pb); G.visible = false; scene.add(G); C.g = G; C.loading = false; try{ renderer.compile(G, cam); }catch(e){} },
    undefined, e => { console.warn("campanile dentro", e); setTimeout(() => { CMP.loading = false; }, 15000); }); }
function cmpTick(dt, now){ const C = CMP;
  if (!cmpOn()) return null;
  if (C.in){ const o = cmpWorld(0, 0), k = gmM(S.lat), G = C.g; G.visible = true; G.position.set((o.lng - S.lng) * k.x, .012, -(o.lat - S.lat) * k.y); G.rotation.y = Math.PI - SMK_CAMP.b * Math.PI / 180; SMK_CAMP.g.visible = false;
    const nt = !!BRI.night; if (C.nt !== nt){ C.nt = nt; C.mat.forEach(([m, c]) => nt ? m.name === "luce" ? m.color.setRGB(.012, .02, .05) : m.color.setRGB(c.r * .55, c.g * .46, c.b * .38) : m.color.copy(c)); }
    const R = C.ride; if (R){ R.t += dt / R.T; const t = Math.min(1, R.t), e = t * t * (3 - 2 * t); R.y = R.a + (R.b - R.a) * e; S.v = 0; S.fl = R.y; S.y = S.vy = 0; S.camE = R.y; C.cab.position.y = C.y0 + R.y;
      if (t >= 1){ C.at = R.b; C.ride = null; cmpPut(0, 2.1, SMK_CAMP.b, C.at); if (C.at) hint("Cella campanaria: guarda Venezia dall'alto", 2600); } }
    else C.cab.position.y = C.y0 + C.at;
    C.pa.visible = !!C.ride || C.at !== 0; C.pb.visible = !!C.ride || C.at === 0; if (C.ride) return null;
    const { x, z } = cmpLocal(S), up = S.fl > C.Y - .5;
    if ((up || S.fl < .3) && Math.abs(x) < 1 && z > 1 && z < 2.7) return up ? (C.oG = C.oG || { cmp: "lift", lab: "Ascensore: scendi" }) : (C.oS = C.oS || { cmp: "lift", lab: "Ascensore: sali in cima" });
    return S.fl < .3 && Math.abs(x) < 1.6 && z > 2.9 ? (C.oO = C.oO || { cmp: "out", lab: "Esci dal campanile" }) : null; }
  if (C.g) C.g.visible = false;
  if (!playing || NOST || MIS.on || CRO.on || SKY.on || S.boat || S.car || S.pass || S.cl || S.swim || S.fl > 2.5 || RESC.st || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in) return null;
  if (now - (C.t || 0) > 250){ C.t = now; const { x, z } = cmpLocal(S), d = Math.hypot(x, z - SMK_CAMP.s / 2); C.near = d < 6.5 && z > SMK_CAMP.s / 2 - .5 && Math.abs(x) < 4.5; if (d < 70) cmpLoad(); }
  return C.near ? (C.oI = C.oI || { cmp: "in", lab: "Entra nel campanile" }) : null; }
function cmpPut(x, z, h, y){ const p = cmpWorld(x, z); S.lat = p.lat; S.lng = p.lng; S.fl = y || 0; S.y = S.vy = 0; S.fallTop = null; S.v = 0; S.cruise = null; S.camE = y || 0; S.hdg = S.yaw = h; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function cmpEnter(){ if (!CMP.g){ cmpLoad(); hint("Apro il campanile…", 1800); return; } CMP.from = { lat: S.lat, lng: S.lng };
  CMP.in = true; CMP.near = false; CMP.ride = null; CMP.at = 0; CMP.R = 2; document.documentElement.classList.add("gtvCmp"); cmpPut(0, 3.6, (SMK_CAMP.b + 180) % 360, 0); hint("Campanile di San Marco: scale a sinistra in fondo o ascensore", 3200); }
function cmpExit(){ const f = CMP.from; CMP.in = false; CMP.ride = null; if (CMP.g) CMP.g.visible = false; document.documentElement.classList.remove("gtvCmp"); SMK_CAMP.g.visible = true; cmpPut(0, 7, SMK_CAMP.b, 0); if (f){ S.lat = f.lat; S.lng = f.lng; S.cam && Object.assign(S.cam, f); } CMP.t = 0; try{ saveGame(); }catch(e){} }
function cmpLift(){ const C = CMP; if (C.ride) return; const a = S.fl > 20 ? C.Y : 0; C.at = a; cmpPut(0, 0, SMK_CAMP.b, a); C.ride = { a, b: a ? 0 : C.Y, y: a, t: 0, T: 9 }; }
/* ---------- Nave ristorante Michelangelo (`MIC`; dalle 3 foto di Pietro) ----------
   gtvenice/michelangelo-dentro.glb (fatto da strumenti/michelangelo/mich.py; le misure qui sotto sono le stesse): la sala lunga 80 m del ponte superiore, luce già calcolata
   nei vertici; `sala` si disegna intera, `sedia` e `tavolo` sono copie (InstancedMesh). Sta al posto vero dentro lo scafo (`NAVE3` di app.js, nascosto mentre si è dentro):
   dai finestroni si vede Venezia. Coordinate locali: x verso prua, z verso dritta (la riva), pavimento a 2,5 m. */
const MIC = { in: false, g: null, loading: false, Y: 2.5, R: 2, sh: 1, W: 5.1, X: 40, staff: [] };
const micOn = () => EMB && typeof NAVE3 !== "undefined" && !!NAVE3.g;
function micWorld(x, z){ const h = NAVE3.h * Math.PI / 180, k = gmM(NAVE3.lat); return { lng: NAVE3.lng + (x * Math.sin(h) + z * Math.cos(h)) / k.x, lat: NAVE3.lat + (x * Math.cos(h) - z * Math.sin(h)) / k.y }; }
function micLocal(p){ const h = NAVE3.h * Math.PI / 180, k = gmM(NAVE3.lat), e = (p.lng - NAVE3.lng) * k.x, n = (p.lat - NAVE3.lat) * k.y; return { x: e * Math.sin(h) + n * Math.cos(h), z: e * Math.cos(h) - n * Math.sin(h) }; }
// tavoli [x, z] e sedie [x, z, angolo attorno al tavolo]
const MIC_T = [], MIC_C = [];
{ const met = (x, z, A) => { MIC_T.push([x, z]); A.forEach(a => { a *= Math.PI / 180; MIC_C.push([x + Math.cos(a), z + Math.sin(a), a]); }); };
  for (let i = 1; i < 27; i++) for (const s of [-1, 1]){ const x = -35.1 + 2.6 * i; if (s < 0 && x < -33) continue; met(x, s * 3.62, [30 * s, 150 * s, 210 * s, 270 * s, 330 * s]); }
  [-26, -15.6, -5.2, 15.6, 26].forEach(x => met(x, 0, [30, 150, 210, 270, 330])); }
// solidi: cerchi [x, z, raggio] e rettangoli [x0, x1, z0, z1]
const MIC_O = [...MIC_T.map(t => [t[0], t[1], .84]), ...MIC_C.map(c => [c[0], c[1], .26]), [-39.4, -4.5, .4], [-39.3, 2.9, .4], [34.2, 4.4, .4], [34.2, -4.4, .4], [33.2, 2.1, .2], [-35.6, 2.6, .2], [33.2, -2.1, .2], [-22.1, 2.15, .15], [-6.5, -2.15, .15], [14.3, 2.15, .15], [24.7, -2.15, .15], ...[-2.9, -1.7, -.5, .7, 1.9, 3.1].map(z => [34.85, z, .2])];
const MIC_B = [[35.2, 36.1, -3.7, 3.7], [-37.7, -36.3, -4.8, -2.9], ...[-31.2, -20.8, -10.4, 0, 10.4, 20.8, 31.2].flatMap(x => [-1.9, 1.9].map(z => [x - .14, x + .14, z - .14, z + .14]))];
function micSolid(x, z, r){ if (Math.abs(x) > MIC.X - r || Math.abs(z) > MIC.W - .1 - r) return true;
  if (Math.hypot((x - 5.2) / (1.97 + r), z / (.92 + r)) < 1) return true;   // vano della scala con la ringhiera
  for (const b of MIC_B) if (x > b[0] - r && x < b[1] + r && z > b[2] - r && z < b[3] + r) return true;
  for (const o of MIC_O) if (Math.abs(x - o[0]) < 1.2 && Math.hypot(x - o[0], z - o[1]) < o[2] + r) return true;
  for (const N of MIC.staff) if (N && N.root.visible && Math.hypot(x - N.mx, z - N.mz) < .3 + r) return true;
  return false; }
function micBlocked(p, r = .22){ const q = micLocal(p); return micSolid(q.x, q.z, r); }
function micMuro(p, y){ const { x, z } = micLocal(p), h = y - MIC.Y; if (Math.hypot(x, z) > 160) return true; if (Math.abs(x) > MIC.X || Math.abs(z) > MIC.W){ if (Math.abs(x) < MIC.X && h > .45 && h < 1.75) return false; return Math.abs(x) < MIC.X + .3 && Math.abs(z) < MIC.W + .3 || y < 0; }
  if (h < 0 || h > 2.25) return true; if (h < .76 && MIC_T.some(t => Math.hypot(x - t[0], z - t[1]) < .8)) return true; return MIC_B.some((b, i) => (i > 1 || h < 1.1) && x > b[0] && x < b[1] && z > b[2] && z < b[3]); }
// telecamera alle spalle sotto il soffitto basso (2,25 m) e tra le pareti
function micCam(R, a){ const C = MIC, eC = (a <= -2 ? Math.min(30, 8 + .4 * (-2 - a)) : Math.max(-22, 8 - 1.6 * (a + 2))) * Math.PI / 180, top = eC > .02 ? .82 / Math.sin(eC) : 99;
  const free = sh => { let ok = .55; for (let d = .4; d <= R + .1; d += .15){ const p = gmOff(gmOff(S, (S.yaw + 90) % 360, SHOULDER * sh * Math.min(1, d / 2.1)), (S.yaw + 180) % 360, d), { x, z } = micLocal(p); if (Math.abs(x) > C.X - .25 || Math.abs(z) > C.W - .3 || MIC_B.some((b, i) => i > 1 && x > b[0] - .15 && x < b[1] + .15 && z > b[2] - .15 && z < b[3] + .15)) break; ok = d; } return Math.min(R, ok); };
  let b = 1, br = free(1); for (const sh of [.4, 0, -.6]){ if (br >= R * .9) break; const q = free(sh); if (q > br + .15){ br = q; b = sh; } }
  br = Math.min(br, top); C.sh += (b - C.sh) * .12; C.R += (br - C.R) * (br < C.R ? .35 : .08); return Math.max(.55, Math.min(R, C.R)); }
function micLoad(){ if (MIC.g || MIC.loading) return; MIC.loading = true;
  new GLTFLoader().load("gtvenice/michelangelo-dentro.glb?v=1", g => { const G = new THREE.Group(), C = MIC; C.mat = []; C.ist = [];
    g.scene.updateMatrixWorld(true);
    g.scene.traverse(o => { if (!o.isMesh) return; const m = o.material, V = { cristallo_i: .13, cristallo2_i: .32 }[m.name]; m.fog = false; m.toneMapped = false; o.frustumCulled = false; if (m.map) m.map.anisotropy = 4; if (V){ m.transparent = true; m.opacity = V; } if (m.transparent) m.depthWrite = false; if (!C.mat.some(q => q[0] === m)) C.mat.push([m, m.color.clone()]); });
    for (const [n, L] of [["tavolo", MIC_T.map(t => [t[0], t[1], t[1] < 0 ? Math.PI : 0])], ["sedia", MIC_C.map(c => [c[0], c[1], Math.atan2(-Math.cos(c[2]), -Math.sin(c[2]))])]]){
      const N = g.scene.getObjectByName(n), ms = []; N.traverse(q => q.isMesh && ms.push(q)); N.parent.remove(N);
      for (const q of ms){ const I = new THREE.InstancedMesh(q.geometry, q.material, L.length), E = new THREE.Euler();
        const M = L.map(a => new THREE.Matrix4().makeRotationFromEuler(E.set(0, a[2], 0)).setPosition(a[0], 3, a[1]).multiply(q.matrixWorld)); I.frustumCulled = false; I.count = 0; G.add(I);
        C.ist.push({ I, M, L, d: n === "sedia" ? (ANDR ? 24 : 60) : /tovaglia_i/.test(q.material.name) ? 99 : (ANDR ? 9 : 18) }); } }
    G.add(g.scene); G.visible = false; scene.add(G); C.g = G; C.loading = false; try{ renderer.compile(G, cam); }catch(e){} },
    undefined, e => { console.warn("michelangelo dentro", e); setTimeout(() => { MIC.loading = false; }, 15000); }); }
// copie disegnate: solo davanti (o appena dietro) e, per bicchieri e posate, solo vicine
function micIst(){ const C = MIC, { x, z } = micLocal(S), a = (S.yaw - NAVE3.h) * Math.PI / 180, dx = Math.cos(a), dz = Math.sin(a);
  for (const q of C.ist){ let n = 0; q.L.forEach((p, i) => { const u = p[0] - x, v = p[1] - z; if (u * dx + v * dz < -4 || Math.hypot(u, v) > q.d) return; q.I.setMatrixAt(n++, q.M[i]); }); q.I.count = n; q.I.instanceMatrix.needsUpdate = true; } }
// personale: barista, cameriera alla scala, accoglienza [x, z, rotta locale]
const MIC_ST = [[36.9, .6, 180], [2.4, 1.5, 180], [-35.95, -3.9, 0]];
// personale fermo degli interni: persone vestite da lavoro (persone.js); se non ci sono, copie di npc.glb
function staffMake(seme, ruolo){ if (!PS.ok) return NPC.src ? npcMake("ped", seme) : null; const p = personaMake("veneziano", seme, ruolo), root = new THREE.Group(); root.add(p.body); root.scale.setScalar(MAN_K); scene.add(root); p.acts.idle.setEffectiveWeight(1); return { root, p, mixer: p.mixer }; }
function staffPut(N, w, y, h, dt){ const k = gmM(S.lat); N.root.visible = true; N.root.position.set((w.lng - S.lng) * k.x, y, -(w.lat - S.lat) * k.y); N.root.rotation.y = Math.PI - h * Math.PI / 180; if (N.p){ N.mixer.update(dt); personaPose(N.p, dt, performance.now() / 1000); } else { npcW(N, { idle: 1 }, dt); N.mixer.update(dt); } }
function micStaff(dt){ const C = MIC; MIC_ST.forEach(([x, z, f], i) => { let N = C.staff[i];
    if (!C.in){ if (N) N.root.visible = false; return; }
    if (!N){ try{ N = C.staff[i] = staffMake(31 + i, "cameriere"); }catch(e){ N = null; } if (!N) return; N.mx = x; N.mz = z; }
    const me = micLocal(S), d = Math.hypot(me.x - x, me.z - z); if (N.p) N.p.pose = d < 3 ? "parla" : null;
    staffPut(N, micWorld(x, z), C.Y, NAVE3.h + (d < 5 ? Math.atan2(me.z - z, me.x - x) * 180 / Math.PI : f), dt); }); }
function micTick(dt, now){ const C = MIC;
  if (!micOn()) return null;
  if (C.in){ const k = gmM(S.lat), G = C.g; G.visible = true; G.position.set((NAVE3.lng - S.lng) * k.x, C.Y - 3, -(NAVE3.lat - S.lat) * k.y); G.rotation.y = (90 - NAVE3.h) * Math.PI / 180; NAVE3.g.visible = false;
    const nt = !!BRI.night; if (C.nt !== nt){ C.nt = nt; C.mat.forEach(([m, c]) => nt && !/lampada|paralume|uscita/.test(m.name) ? m.color.setRGB(c.r * .72, c.g * .62, c.b * .48) : m.color.copy(c)); }
    if (now - (C.ti || 0) > 120){ C.ti = now; micIst(); } micStaff(dt);
    const { x, z } = micLocal(S); return Math.abs(x + 38.6) < 1.3 && z > 3.2 ? (C.oO = C.oO || { mic: "out", lab: "Scendi a terra" }) : null; }
  if (C.g) C.g.visible = false; micStaff(dt);
  if (now - (C.t || 0) > 250){ C.t = now; const { x, z } = micLocal(S), d = Math.hypot(x + 26, z - 9.4); C.near = d < 4.2 && z > 5.7; if (d < 90 && !NOST) micLoad(); const v = Math.hypot(x, z) < 950; if (NAVE3.g.visible !== v) NAVE3.g.visible = v; }
  if (!playing || NOST || MIS.on || CRO.on || SKY.on || S.boat || S.car || S.pass || S.cl || S.swim || S.fl > 2.5 || RESC.st || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in) return null;
  return C.near ? (C.oI = C.oI || { mic: "in", lab: "Sali sulla Michelangelo" }) : null; }
function micPut(x, z, h, y){ const p = micWorld(x, z); S.lat = p.lat; S.lng = p.lng; S.fl = y; S.y = S.vy = 0; S.fallTop = null; S.v = 0; S.cruise = null; S.camE = y; S.hdg = S.yaw = (h + 720) % 360; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function micEnter(){ if (!MIC.g){ micLoad(); hint("Apro il ristorante…", 1800); return; }
  MIC.in = true; MIC.near = false; MIC.R = 1; document.documentElement.classList.add("gtvCmp"); micPut(-38, 1.2, NAVE3.h, MIC.Y); hint("Ristorante Michelangelo: il bar è in fondo alla sala", 3000); }
function micExit(){ MIC.in = false; if (MIC.g) MIC.g.visible = false; document.documentElement.classList.remove("gtvCmp"); NAVE3.g.visible = true; micPut(-26, 10.2, NAVE3.h + 90, 0); MIC.t = 0; try{ saveGame(); }catch(e){} }
/* ---------- Squero di San Trovaso: maestro d'ascia e gondola in vendita (richiesta di Pietro: 20.000 schei) ----------
   La gondola comprata è una barca tua (`INV.hulls` con `gond: true`): si ricrea all'avvio come le altre, a remi, senza motore; ormeggiata nel rio davanti allo squero. */
const SQS = { N: null, P: 20000 };
function squLLp(x, z){ const q = squLL(x, z); return { lng: q[0], lat: q[1] }; }
function squShop(dt){ if (NOST || !playing || !squOn()){ if (SQS.N) SQS.N.root.visible = false; return null; }
  const { x, z } = squLocal(S), d = Math.hypot(x - 3, z + 12.6), inn = HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in; if (d > 60 || inn){ if (SQS.N) SQS.N.root.visible = false; return null; }
  if (!SQS.N) try{ SQS.N = staffMake(12, "squerarolo"); }catch(e){} if (SQS.N){ const h0 = (90 - SQU.a + 90) % 360, me = squLLp(3, -12.6), k = gmM(S.lat), v = d < 6 ? (Math.atan2((S.lng - me.lng) * k.x, (S.lat - me.lat) * k.y) * 180 / Math.PI + 360) % 360 : h0; if (SQS.N.p) SQS.N.p.pose = d < 3 ? "parla" : null; staffPut(SQS.N, me, .035, v, dt); }
  return d < 2.6 && !S.boat && !S.pass && !S.cl && S.fl < 1 && !MIS.on && !CRO.on && !SKY.on && !RESC.st ? (SQS.o = SQS.o || { squ: 1, lab: "Parla con il maestro d'ascia" }) : null; }
function squBuy(){ if (S.schei < SQS.P) return null; const at = Object.assign(squLLp(10.5, 2.35), { h: (90 - SQU.a + 360) % 360 }), H = { id: invId(), gond: true, spec: Object.assign({}, GOND_SPEC, { name: "Gondola (mia)" }), kg: GOND_DRIVE.kg, drive: { C: GOND_DRIVE.C, trim: 5 }, at, pier: squLLp(10.5, -.8), tank: 1, fuel: 1 };
  const B = hullBoat(H, at); if (!B) return null; addSchei(-SQS.P); INV.hulls.push(H); invSave(); S.myKey = "h:" + H.id; invLevel(); saveGame(); return B; }
function squOpen(){ const body = $("#shopB"); $("#shopT").textContent = "Squero di San Trovaso"; $("#shopS").textContent = "«Le gondole le facciamo a mano, una alla volta.»"; $("#shopTabs").innerHTML = "";
  const mia = INV.hulls.filter(h => h.gond).length, manca = SQS.P - S.schei;
  body.innerHTML = `<div class="shRow"><div class="shN"><b>Gondola</b><small>10,80 × 1,42 m · a remi · ferro di prua, sedili rossi${mia ? " · ne hai già " + mia : ""}</small></div><button class="shBuy" ${manca > 0 ? "disabled" : ""}>20.000 schei</button></div>` + (manca > 0 ? `<p class="shNote">Ti mancano ${manca.toLocaleString("it-IT")} schei.</p>` : `<p class="shNote">La trovi in acqua qui davanti e resta tua.</p>`);
  body.querySelector(".shBuy").onclick = () => { if (squBuy()){ shopClose(); hint("La tua gondola è in acqua davanti allo squero", 3400); } }; $("#shop").style.display = "flex"; }
/* ---------- Tabaccherie (`TAB`; richiesta di Pietro: tutte uguali, con l'insegna T, ci si entra e si compra) ----------
   Punti veri in gtvenice/tabacchi.json; ognuna si mette da sola sulla facciata più vicina (`tabFace`) quando le piante degli edifici ci sono. Modelli `tabacchi-fuori.glb` (vetrina e insegna)
   e `tabacchi-dentro.glb` (9 × 7,2 m), fatti da strumenti/tabacchi/tab.py con le stesse misure. Dentro si disegna solo la stanza (vedi il render), quindi non si nasconde nessun edificio.
   Coordinate locali dentro: origine alla porta, z verso il fondo (rotta `TAB.h`), x a sinistra entrando.
   Zaino `ZAI` (ln_gtv_tab): biglietti ACTV, cartine, sigarette. Un carnet = 10 biglietti a 10 schei; in fermata il biglietto singolo costa 2 (`ponGo`). */
const TAB = { in: false, L: null, g: null, F: null, pool: [], near: null, o: null, h: 0, W: 4.5, D: 7.2, H: 2.75, R: 2, sh: 1, N: null };
const ZAI = Object.assign({ bi: 0, corte: 0, lunghe: 0, sig: 0 }, store.get("ln_gtv_tab", {}) || {}), zaiSave = () => store.set("ln_gtv_tab", ZAI), BIGL = 2;
const TAB_M = [{ k: "bi", n: 10, p: 10, t: "Carnet ACTV da 10 corse", s: "1 scheo a corsa invece di 2 in fermata", u: "biglietti" }, { k: "corte", n: 1, p: 1, t: "Cartine corte", s: "libretto da 50", u: "libretti" }, { k: "lunghe", n: 1, p: 2, t: "Cartine lunghe", s: "libretto da 32", u: "libretti" }, { k: "sig", n: 1, p: 6, t: "Sigarette", s: "pacchetto da 20 · vietate ai minori", u: "pacchetti" }];
function tabWorld(x, z){ const h = TAB.h * Math.PI / 180, k = gmM(TAB.o.lat); return { lng: TAB.o.lng + (z * Math.sin(h) - x * Math.cos(h)) / k.x, lat: TAB.o.lat + (z * Math.cos(h) + x * Math.sin(h)) / k.y }; }
function tabLocal(p){ const h = TAB.h * Math.PI / 180, k = gmM(TAB.o.lat), e = (p.lng - TAB.o.lng) * k.x, n = (p.lat - TAB.o.lat) * k.y; return { x: -e * Math.cos(h) + n * Math.sin(h), z: e * Math.sin(h) + n * Math.cos(h) }; }
const TAB_B = [[-4.5, 2.34, 4.46, 7.2], [-2.4, -1.1, 2, 2.7], [.9, 2.2, 2, 2.7], [-4.5, -4.05, .65, 4.05], [3.74, 4.5, .95, 2.75], [3.95, 4.5, 3, 3.9]];
function tabBlocked(p, r = .22){ const { x, z } = tabLocal(p); return Math.abs(x) > TAB.W - .04 - r || z < .06 + r || z > TAB.D - .04 - r || TAB_B.some(b => x > b[0] - r && x < b[1] + r && z > b[2] - r && z < b[3] + r); }
function tabCam(R, a){ const C = TAB, eC = (a <= -2 ? Math.min(30, 8 + .4 * (-2 - a)) : Math.max(-22, 8 - 1.6 * (a + 2))) * Math.PI / 180, top = eC > .02 ? 1.3 / Math.sin(eC) : 99;
  const free = sh => { let ok = .55; for (let d = .4; d <= R + .1; d += .15){ const p = gmOff(gmOff(S, (S.yaw + 90) % 360, SHOULDER * sh * Math.min(1, d / 2.1)), (S.yaw + 180) % 360, d), { x, z } = tabLocal(p); if (Math.abs(x) > C.W - .2 || z < .2 || z > C.D - .5 || (x > 3.6 && z > .9 && z < 2.8) || (x > 3.8 && z > 2.9 && z < 4) || (1.25 + d * Math.sin(eC) < 1.62 && z > 1.8 && z < 2.9 && ((x > -2.65 && x < -.85) || (x > .65 && x < 2.45)))) break; ok = d; } return Math.min(R, ok); };
  let b = 1, br = free(1); for (const sh of [.4, 0, -.6, -1.2]){ if (br >= R * .9) break; const q = free(sh); if (q > br + .15){ br = q; b = sh; } }
  br = Math.min(br, top); C.sh += (b - C.sh) * .12; C.R += (br - C.R) * (br < C.R ? .35 : .08); return Math.max(.55, Math.min(R, C.R)); }
// facciata più vicina: un lato di almeno 2 m con la terra davanti; la vetrina (3,6 m) si centra sul lato senza uscire dagli spigoli
function tabFace(t){ if (!bldReady(t)) return null; const [x, y] = bldLoc(t), M = 26; let best = null;
  for (const b of BLD.list){ if (b.h < 2.8 || x < b.bb[0] - M || x > b.bb[2] + M || y < b.bb[1] - M || y > b.bb[3] + M) continue;
    for (const r of b.R) for (let j = 1; j < r.length; j++){ const ax = r[j - 1][0], ay = r[j - 1][1], ex = r[j][0] - ax, ey = r[j][1] - ay, L = Math.hypot(ex, ey); if (L < 2) continue;
      const w = Math.min(1.85, L / 2), s = Math.max(w, Math.min(L - w, ((x - ax) * ex + (y - ay) * ey) / L)), cx = ax + ex / L * s, cy = ay + ey / L * s, c = Math.hypot(x - cx, y - cy) + Math.max(0, 3.7 - L) * 3; if (c > M || (best && c >= best.c)) continue;
      let nx = -ey / L, ny = ex / L; if (pip(b.R, cx + nx * .2, cy + ny * .2)){ nx = -nx; ny = -ny; }
      const at = d => ({ lat: BLD.O.lat + (cy + ny * d) / BLD.k.y, lng: BLD.O.lng + (cx + nx * d) / BLD.k.x }), A = at(1.1), B = at(1.7); if (!landOk(A) || !landOk(B) || inWater(A) || bldFind(A) || bldFind(B) || blockedAt(A, 0)) continue;
      best = { c, C: at(0), out: (Math.atan2(nx, ny) * 180 / Math.PI + 360) % 360, s: Math.min(1, L / 3.7) }; } }
  return best; }
function tabLoad(){ if (TAB.L || TAB.ask) return; TAB.ask = 1; fetch("gtvenice/tabacchi.json?v=1").then(r => r.json()).then(j => { TAB.L = j.p.map(q => ({ lat: q[0], lng: q[1], n: q[2], f: null, bt: 0 })); }).catch(() => setTimeout(() => { TAB.ask = 0; }, 20000));
  new GLTFLoader().load("gtvenice/tabacchi-fuori.glb?v=1", g => { g.scene.traverse(o => { if (!o.isMesh) return; const m0 = o.material, lit = /^(T|scritta)$/.test(m0.name); o.material = new THREE.MeshLambertMaterial({ color: m0.color, map: m0.map || null, vertexColors: true, side: THREE.DoubleSide }); if (lit){ o.material.emissive.set(0xffffff); o.material.emissiveMap = m0.map; o.material.emissiveIntensity = .6; } else if (/^(vetrin|porta)/.test(m0.name)){ o.material.emissive.set(0xffe8c0); o.material.emissiveMap = m0.map; o.material.emissiveIntensity = .28; } }); TAB.F = g.scene; }, undefined, e => console.warn("tabacchi", e)); }
function tabIn(){ if (TAB.g || TAB.ing) return; TAB.ing = 1; new GLTFLoader().load("gtvenice/tabacchi-dentro.glb?v=1", g => { const G = new THREE.Group(); g.scene.traverse(o => { if (o.isMesh){ o.material.fog = false; o.material.toneMapped = false; o.frustumCulled = false; if (o.material.map) o.material.map.anisotropy = 4; } }); G.add(g.scene); G.visible = false; scene.add(G); TAB.g = G; try{ renderer.compile(G, cam); }catch(e){} }, undefined, () => setTimeout(() => { TAB.ing = 0; }, 15000)); }
function tabTick(dt, now){ const C = TAB; if (NOST || !playing) return null; tabLoad(); const k = gmM(S.lat);
  if (C.in){ C.pool.forEach(G => { G.visible = false; }); C.g.visible = true; C.g.position.set((C.o.lng - S.lng) * k.x, .012, -(C.o.lat - S.lat) * k.y); C.g.rotation.y = Math.PI - C.h * Math.PI / 180; const { x, z } = tabLocal(S);
    if (!C.N) try{ C.N = staffMake(5, "commesso"); }catch(e){} if (C.N){ if (C.N.p) C.N.p.pose = z > 2.6 && Math.abs(x + .4) < 3.2 ? "parla" : null; staffPut(C.N, tabWorld(-.55, 5.75), .012, (C.h + 180 + Math.max(-35, Math.min(35, (x + .55) * 12)) + 360) % 360, dt); }
    return z < 1.35 && Math.abs(x) < 1.3 ? (C.oO = C.oO || { tab: "out", lab: "Esci dalla tabaccheria" }) : z > 3.1 && x < 2.9 ? (C.oT = C.oT || { tab: "talk", lab: "Parla con il tabaccaio" }) : null; }
  if (C.g) C.g.visible = false; if (C.N) C.N.root.visible = false; if (!C.L || !C.F) return null;
  if (now - (C.t || 0) > 300){ C.t = now; const D = ANDR ? 90 : 170, V = []; let nr = null, nd = 2.4, one = false;
    for (const t of C.L){ const d = Math.hypot((t.lng - S.lng) * k.x, (t.lat - S.lat) * k.y); if (d > D + 30) continue;
      if (!t.f && !one && now > t.bt && bldReady(t)){ one = true; const f = tabFace(t); if (f) t.f = f; else { t.n0 = (t.n0 || 0) + 1; t.bt = now + Math.min(30000, 1500 * t.n0); } }   // la mappa può arrivare dopo: si riprova
      if (!t.f || d > D) continue; V.push(t); if (d < 40) tabIn(); const q = gmOff(t.f.C, t.f.out, .9), e = Math.hypot((q.lng - S.lng) * k.x, (q.lat - S.lat) * k.y); if (e < nd){ nd = e; nr = t; } }
    C.V = V; C.near = nr; }
  while (C.pool.length < C.V.length && C.pool.length < 14){ const G = new THREE.Group(); G.add(C.F.clone()); scene.add(G); C.pool.push(G); }
  C.pool.forEach((G, i) => { const t = C.V[i]; G.visible = !!t && !HOUSE.in && !CHI.in && !CMP.in && !SHIP.in && !PON.in; if (!G.visible) return; const f = t.f; G.position.set((f.C.lng - S.lng) * k.x, .02, -(f.C.lat - S.lat) * k.y); G.rotation.y = Math.PI - f.out * Math.PI / 180; G.scale.set(f.s, 1, 1); });
  if (!C.near || MIS.on || CRO.on || SKY.on || S.boat || S.car || S.pass || S.cl || S.swim || S.fl > 1.2 || RESC.st || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in) return null;
  return C.oI = C.oI || { tab: "in", lab: "Entra in tabaccheria" }; }
function tabPut(p, h){ S.lat = p.lat; S.lng = p.lng; S.fl = 0; S.y = S.vy = 0; S.fallTop = null; S.v = 0; S.cruise = null; S.camE = 0; S.hdg = S.yaw = (h + 360) % 360; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function tabEnter(t){ if (!t || !t.f) return; if (!TAB.g){ tabIn(); hint("Apro la tabaccheria…", 1600); return; } TAB.cur = t; TAB.o = t.f.C; TAB.h = (t.f.out + 180) % 360; TAB.in = true; TAB.R = 1; TAB.near = null; document.documentElement.classList.add("gtvCmp"); tabPut(tabWorld(0, 1.5), TAB.h); hint("Tabaccheria" + (t.n ? " · " + t.n : ""), 2400); }
function tabExit(){ const f = TAB.cur.f; TAB.in = false; TAB.g.visible = false; if (TAB.N) TAB.N.root.visible = false; document.documentElement.classList.remove("gtvCmp"); shopClose(); tabPut(gmOff(f.C, f.out, 1.1), f.out); TAB.t = 0; try{ saveGame(); }catch(e){} }
function tabBuy(i){ const m = TAB_M[i]; if (!m || S.schei < m.p) return false; addSchei(-m.p); ZAI[m.k] += m.n; zaiSave(); return true; }
function tabOpen(){ const body = $("#shopB"); $("#shopT").textContent = "Tabaccheria"; $("#shopS").textContent = "«Buongiorno, cosa le do?»"; $("#shopTabs").innerHTML = "";
  const paint = () => { body.innerHTML = TAB_M.map((m, i) => `<div class="shRow"><div class="shN"><b>${m.t}</b><small>${m.s}${ZAI[m.k] ? " · ne hai " + ZAI[m.k] : ""}</small></div><button class="shBuy" data-i="${i}" ${S.schei < m.p ? "disabled" : ""}>${m.p} ${m.p === 1 ? "scheo" : "schei"}</button></div>`).join("");
    body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { if (tabBuy(+b.dataset.i)) paint(); }); };
  paint(); $("#shop").style.display = "flex"; }
/* ---------- Casa popolare in affitto (`CAS`; richiesta di Pietro): Baia del Re o Sant'Elena, stessi interni, facciate diverse ----------
   Modelli `casa-baia.glb`, `casa-elena.glb` (fuori: nodi fuori, vetri, cartello) e `casa-dentro.glb` (nodi terra, primo, scala, vetro, vetrod), fatti da strumenti/casa (fuori.py, dentro.py).
   Coordinate locali u, v: u 0-10,4 da sinistra a destra guardando la facciata da fuori, v 0-8,4 dalla facciata verso il fondo (muri esterni 0,3 m). Piano terra = magazzino,
   scala interna in due rampe, primo piano a 3,3 m. Sta al posto vero: dentro si nascondono solo i vetri finti di fuori e dalle finestre si vede la città.
   Affitto (deciso da Pietro): 1.000 schei al mese + 1.000 di caparra; se ne ha una sola. `AFF` (ln_gtv_casa, in SYNC_KEYS) = { k, dal, pag, cap }.
   Chi non affitta tiene la casa gratis di prima (`HOME0`); affittando, `HOME` diventa la casa nuova (mappa, ormeggi, tasto Casa). */
const CAS_L = {
  baia: { lat: 45.447041, lng: 12.322753, out: 197.25, civ: "Cannaregio 3060", via: "Fondamenta Moro, Baia del Re", hide: [[12.322703, 45.44715], [12.322686, 45.447112], [12.322768, 45.447094], [12.322865, 45.447073], [12.322892, 45.447131], [12.322712, 45.447171], [12.322703, 45.44715]], riva: 14.2 },
  elena: { lat: 45.428385, lng: 12.362772, out: 81.3, civ: "Castello 1332", via: "Viale Piave, Sant'Elena", riva: 15.2 } };
const CAS_P = { mese: 1000, cap: 1000, comp: 50000 }, CAS_M = 30 * 864e5;
const CAS = { in: null, g: null, R: 1.6, sh: 1, near: null, t: 0, mot: [], mk: "" };
const AFF = Object.assign({ k: null, dal: 0, pag: 0, cap: 0, own: [], pri: null, d: {} }, store.get("ln_gtv_casa", {}) || {}), HOME0 = Object.assign({}, HOME);
const affSave = () => store.set("ln_gtv_casa", AFF);
// solidi [u0, u1, v0, v1, y0, y1], posti vuoti per gli oggetti da comprare più avanti [nome, u, y, v, verso, tipo], cavalletti [u, v]: scritti da dentro.py
const CAS_S = [[9.05,9.15,0,0.55,-1,3.0],[9.05,9.15,1.65,3.95,-1,3.0],[9.05,9.15,0.55,1.65,2.12,3.0],[7.05,9.05,3.85,3.95,-1,3.0],[7.05,10.4,5.2,5.3,-1,3.0],[7.05,7.15,3.85,5.3,-1,3.0],[9.05,9.15,2.85,3.95,2.8,3.3],[7.15,10.4,5.2,5.3,-1,3.3],[7.15,9.15,3.85,3.95,-1,3.3],[0,0.45,3.85,3.95,3.0,6.1],[1.45,4.8,3.85,3.95,3.0,6.1],[6.2,9.1,3.85,3.95,3.0,6.1],[0.45,1.45,3.85,3.95,5.4,6.1],[4.8,6.2,3.85,3.95,5.5,6.1],[1.75,1.85,0,3.85,3.0,6.1],[9.05,9.15,2.85,3.85,3.0,6.1],[9.1,10.4,2.8,2.9,3.0,6.1],[0,3.4,5.2,5.3,3.0,6.1],[4.4,5.8,5.2,5.3,3.0,6.1],[6.8,10.4,5.2,5.3,3.0,6.1],[3.4,4.4,5.2,5.3,5.4,6.1],[5.8,6.8,5.2,5.3,5.4,6.1],[5.3,5.4,5.3,8.4,3.0,6.1],[9.4,9.5,5.3,8.4,3.0,6.1],[0.0,0.5,2.9,3.85,3.2,5.4],[0,0.72,1.0,3.6,-1,0.95],[0.25,3.85,7.9,8.36,-1,1.94],[4.67,5.33,7.17,8.1,-1,1.0],[5.82,6.48,7.17,8.1,-1,1.0],[6.97,7.63,7.17,8.1,-1,1.0],[8.12,8.78,7.17,8.1,-1,1.0],[0,0.92,3.62,4.32,-1,0.45],[0,0.86,5.18,5.48,-1,0.45],[0.2,0.8,5.7,6.3,-1,0.65],[7.15,8.2,3.42,3.86,-1,2.6],[6.82,7.05,4.0,5.15,0.5,1.3],[9.42,10.1,6.42,7.2,-1,1.1],[3.86,4.92,0.5,2.6,3.2,4.15],[1.85,2.3,0.73,2.67,3.2,3.8],[2.0,2.4,0.16,0.56,3.2,3.9],[4.42,4.68,0.19,0.45,3.2,4.7],[6.62,7.52,0.56,1.96,3.2,4.06],[6.2,6.64,0.7,1.14,3.2,4.2],[6.2,6.64,1.38,1.82,3.2,4.2],[7.5,7.94,0.7,1.14,3.2,4.2],[7.5,7.94,1.38,1.82,3.2,4.2],[9.76,10.4,0,2.8,3.2,4.25],[8.36,9.05,3.2,3.85,3.2,5.1],[7.39,8.36,3.23,3.85,3.2,4.25],[0,0.33,4.03,5.13,3.2,5.0],[0,2.1,5.92,7.7,3.2,3.9],[0,0.12,5.92,7.7,3.3,4.4],[0,0.45,5.4,5.88,3.2,3.85],[0,0.45,7.78,8.26,3.2,3.85],[4.62,5.3,5.9,8.05,3.2,5.55],[0,0.93,0,0.93,3.2,5.25],[0,0.54,1.17,1.61,3.2,4.1],[0,0.52,1.87,2.51,3.2,4.2],[1.13,1.75,0,0.63,3.2,4.2]];
const CAS_PT = [["ripiano del magazzino",2.6,1.135,8.13,180,"ripiano"],["parete del magazzino",0.02,1.7,4.7,90,"parete"],["parete verso il portone",6.2,1.9,0.02,0,"parete"],["angolo del magazzino",9.9,0,7.95,180,"terra"],["centro del magazzino",3.4,0,4.6,0,"terra"],["mensola del soggiorno",3.7,4.63,3.72,180,"ripiano"],["parete sopra la mensola",3.1,5.35,3.84,180,"parete"],["mobile della TV",2.1,3.79,2.42,90,"ripiano"],["piano della cucina",10.05,4.2,1.72,270,"ripiano"],["parete del corridoio",1.8,4.85,5.19,180,"parete"],["comodino a destra",0.22,3.8249999999999997,8.02,90,"ripiano"],["parete sopra il letto",0.02,5.05,6.82,90,"parete"],["stanza vuota: parete lunga",5.42,4.8,6.85,90,"parete"],["stanza vuota: centro",7.4,3.3,6.7,0,"terra"],["stanza vuota: angolo",8.95,3.3,7.95,180,"terra"],["stanza vuota: parete della finestra",8.75,4.8,8.38,180,"parete"]];
const CAS_CAV = [[5.0, 7.62], [6.15, 7.62], [7.3, 7.62], [8.45, 7.62]];
/* ---- ogni edificio è una casa (richiesta di Pietro): si affitta (una sola alla volta) o si compra (`CAS_P.comp`, prezzo unico, anche più d'una). Fuori non si aggiunge niente;
   il tasto compare solo attaccati al muro (`CAS_T`). L'interno è sempre lo stesso, messo dietro al punto del muro da cui si entra e disegnato da solo sopra la città.
   Chiave: «baia», «elena», «casa0» (la casa gratis) o «e:lat,lng» = un punto dentro l'edificio. `AFF.d[chiave]` = { lat, lng, out, civ, via, dock, cb } solo per le proprie. */
const CAS_T = .6, CAS_G = {};
const casC = k => !k ? null : k === "casa0" ? (CAS_G.casa0 = CAS_G.casa0 || Object.assign({ gen: true }, HOME0)) : CAS_L[k] || AFF.d[k] || CAS_G[k] || null;
const casMia = k => k === "casa0" || (!!k && (AFF.k === k || AFF.own.includes(k)));
const casPri = () => AFF.pri && AFF.pri !== "casa0" && casMia(AFF.pri) ? AFF.pri : AFF.k || AFF.own[0] || null;
function casApply(){ const k = casPri(), c = casC(k); for (const q in HOME) delete HOME[q]; if (!c){ Object.assign(HOME, HOME0); return; }
  if (!CAS_L[k]){ const p = gmOff(c, c.out, .8); Object.assign(HOME, { lat: p.lat, lng: p.lng, civ: c.civ, via: c.via, out: c.out, cb: c.dock ? c.cb : HOME0.cb, dock: c.dock || HOME0.dock, casa: k }); return; }
  const p = gmOff(c, c.out, 2.2), cb = (c.out + 270) % 360; Object.assign(HOME, { lat: p.lat, lng: p.lng, civ: c.civ, via: c.via, out: c.out, cb, dock: gmOff(gmOff(c, c.out, c.riva), (cb + 180) % 360, 7.5), casa: k }); }
if (!Array.isArray(AFF.own)) AFF.own = []; if (!AFF.d) AFF.d = {}; if (!casC(AFF.k)) AFF.k = null; AFF.own = AFF.own.filter(casC); casApply();
// posto barca: l'acqua più vicina (entro 90 m) e la direzione in cui il rio è libero più a lungo, con la riva dalla parte di `homeShore`
function casDock(o){ const L = (p, a, m) => { let d = 1.5; while (d < m && waterOk(gmOff(p, a, d))) d += 1.5; return d; };
  for (let R = 2; R < 90; R += 2) for (let a = 0; a < 360; a += Math.max(8, 90 / R)){ const p = gmOff(o, a, R); if (!waterOk(p) || [0, 90, 180, 270].some(b => !waterOk(gmOff(p, b, 1.6)))) continue;
    let bs = -1e9, cb = 0; for (let h = 0; h < 360; h += 10){ const run = L(p, h, 40), l = L(p, (h + 270) % 360, 20), q = L(p, (h + 90) % 360, 20), v = run - l * 2 - (l > q ? 15 : 0); if (v > bs){ bs = v; cb = h; } }
    return { dock: { lat: p.lat, lng: p.lng }, cb }; }
  return {}; }
// edifici con un loro interno o una loro funzione: restano com'erano
function casNo(b){ const P = [], put = f => { try{ const q = f(); if (q) P.push(Array.isArray(q) ? q : [q.lng, q.lat]); }catch(e){} };
  put(() => gesLL(0, 14)); put(() => gesLL(0, 30)); put(() => cmpOn() && cmpWorld(0, 0)); [[2, -20], [13, -24], [24, -16]].forEach(q => put(() => squLL(q[0], q[1]))); put(() => vvfLL(12, -7)); put(() => vvfLL(26, -7));
  if (P.some(q => { const [x, y] = bldLoc({ lng: q[0], lat: q[1] }); return pip(b.R, x, y); })) return true;
  const r = b.R[0]; let x = 0, y = 0, A = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++){ x += r[i][0]; y += r[i][1]; A += r[j][0] * r[i][1] - r[i][0] * r[j][1]; } if (Math.abs(A / 2) < 15) return true;
  return !!GTVH.selva && pip(GTVH.selva[0].coordinates, BLD.O.lng + x / r.length / BLD.k.x, BLD.O.lat + y / r.length / BLD.k.y); }
function casMuroVicino(){ if (!bldReady(S)) return null; const e = bldEdge(S, CAS_T); if (!e || e.b.casa || e.b.h < 2.8 || casNo(e.b)) return null;
  const q = gmOff(e.C, (e.nb + 180) % 360, .5), [qx, qy] = bldLoc(q); if (!pip(e.b.R, qx, qy)) return null;
  const mia = [AFF.k, ...AFF.own].find(k => { if (!k || k[0] !== "e") return false; const [la, lo] = k.slice(2).split(",").map(Number), [x, y] = bldLoc({ lat: la, lng: lo }); return Math.abs(x) < 300 && Math.abs(y) < 300 && pip(e.b.R, x, y); });
  const k = mia || "e:" + q.lat.toFixed(6) + "," + q.lng.toFixed(6), W = { lat: e.C.lat, lng: e.C.lng, out: e.nb };
  if (!mia){ let c = null; try{ c = civicoNear(W.lat, W.lng); if (!c && !CAS.cv){ CAS.cv = true; loadCivici().catch(() => { CAS.cv = false; }); } }catch(x){}
    if (!CAS_G[k]){ for (const x in CAS_G) if (x[0] === "e") delete CAS_G[x]; CAS_G[k] = Object.assign({ gen: true, via: "Venezia", civ: "" }, W); } if (c && c.d < 40) CAS_G[k].civ = c.k.replace(/(^| )\S/g, x => x.toUpperCase()) + " " + c.h; }
  return { cas: "gen", k, W, lab: mia ? "Entra" : "Affitta o compra" }; }
const casNome = c => c.via + (c.civ ? (c.gen ? ", " : " · ") + c.civ : "");
function casW(C, u, v){ const r = C.out * Math.PI / 180, x = u - 5.2, z = -(v + .3), k = gmM(C.lat); return { lng: C.lng + (z * Math.sin(r) - x * Math.cos(r)) / k.x, lat: C.lat + (z * Math.cos(r) + x * Math.sin(r)) / k.y }; }
function casUV(C, p){ const r = C.out * Math.PI / 180, k = gmM(C.lat), e = (p.lng - C.lng) * k.x, n = (p.lat - C.lat) * k.y; return { u: -e * Math.cos(r) + n * Math.sin(r) + 5.2, v: -(e * Math.sin(r) + n * Math.cos(r)) - .3 }; }
const casRing = C => [[-.3, -.3], [10.7, -.3], [10.7, 8.7], [-.3, 8.7], [-.3, -.3]].map(([u, v]) => { const q = casW(C, u, v); return [q.lng, q.lat]; });
const casIn = p => { for (const k in CAS_L){ const C = CAS_L[k]; if (Math.abs(p.lat - C.lat) > .0002 || Math.abs(p.lng - C.lng) > .0003) continue; const q = casUV(C, p); if (q.u > -.4 && q.u < 10.8 && q.v > -.4 && q.v < 8.8) return true; } return false; };
// l'edificio della mappa in quel punto lascia il posto alla casa: via dalla mappa, dalle collisioni e dalle facciate
function casHide(){ if (CAS.hid) return; CAS.hid = true; GTVH.cas = Object.values(CAS_L).flatMap(C => [{ type: "Polygon", coordinates: [casRing(C)] }].concat(C.hide ? [{ type: "Polygon", coordinates: [C.hide] }] : [])); hideApply(); }
const casVia = (lng, lat) => { for (const k in CAS_L){ const C = CAS_L[k]; if (Math.abs(lat - C.lat) < .0003 && Math.abs(lng - C.lng) < .0004 && ((C.hide && pip([C.hide], lng, lat)) || pip([casRing(C)], lng, lat))) return true; } return false; };
function casBld(list, grid, O, k, R){ for (const key in CAS_L){ const C = CAS_L[key], x = (C.lng - O.lng) * k.x, y = (C.lat - O.lat) * k.y; if (Math.abs(x) > R || Math.abs(y) > R) continue;
    const r = casRing(C).map(([lo, la]) => [(lo - O.lng) * k.x, (la - O.lat) * k.y]), xs = r.map(p => p[0]), ys = r.map(p => p[1]), bb = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    const a = (C.out + 90) * Math.PI / 180, ux = Math.sin(a), uy = Math.cos(a), s = r.map(p => p[0] * ux + p[1] * uy), q = r.map(p => -p[0] * uy + p[1] * ux), gab = { ux, uy, vx: -uy, vy: ux, s0: Math.min(...s), s1: Math.max(...s), q0: Math.min(...q), q1: Math.max(...q) };
    const i = list.push({ R: [r], h: 6.4, rh: 6.4, bb, casa: key, exc: true, gab, gabH: 4.5 * GAB_T }) - 1;
    for (let gx = Math.floor(bb[0] / BG); gx <= Math.floor(bb[2] / BG); gx++) for (let gy = Math.floor(bb[1] / BG); gy <= Math.floor(bb[3] / BG); gy++){ const kk = gx + "," + gy; let b = grid.get(kk); if (!b) grid.set(kk, b = []); b.push(i); } } }
// ---- dentro: quote, solidi, telecamera
const casFori = (u, v) => (u > 9.15 && v > 2.9 && v < 5.2) || (u > 7.15 && v > 3.95 && v < 5.2);   // vano della scala nel solaio
function casH(u, v){ if (u < 0 || u > 10.4 || v < 0 || v > 8.4) return [];
  const H = []; if (u > 9.15 && v > 1.95 && v < 5.2) H.push(v < 3.95 ? Math.min(1.65, (v - 1.95) / 2 * 1.65 + .09) : 1.65); else if (u > 7.15 && v > 3.95 && v < 5.2) H.push(Math.min(3.3, 1.65 + (9.15 - u) / 2 * 1.65 + .09)); else H.push(0);
  if (!casFori(u, v)) H.push(3.3); return H; }
function casFloor(p, Z){ const { u, v } = casUV(CAS.in, p); let f = 0; for (const h of casH(u, v)) if (h <= Z + STEP && h > f) f = h; return f; }
const casMot = () => CAS.in && casMia(CAS.k) ? INV.engs.filter(E => !E.on).slice(0, CAS_CAV.length) : [];
function casBlocked(p, Z, r = .2){ const q = casUV(CAS.in, p);
  for (const [du, dv] of [[r, 0], [-r, 0], [0, r], [0, -r], [0, 0]]){ const u = q.u + du, v = q.v + dv; if (u < .02 || u > 10.38 || v < .02 || v > 8.38) return true;
    let f = -9; for (const h of casH(u, v)){ if (h > Z + STEP){ if (h < Z + 1.6) return true; } else if (h > f) f = h; } if (f < S.fl - .7) return true;
    for (const s of CAS_S) if (Z + 1.4 > s[4] && Z + .12 < s[5] && u > s[0] && u < s[1] && v > s[2] && v < s[3]) return true; }
  return false; }
function casMuro(p, y){ const { u, v } = casUV(CAS.in, p); if (y < 0 || y > 6.1 || u < 0 || u > 10.4 || v < 0 || v > 8.4) return true; if (y > 3 && y < 3.3 && !casFori(u, v)) return true;
  if (casH(u, v).some(h => h > .2 && h < 3.2 && y < h)) return true; return CAS_S.some(s => y > s[4] && y < s[5] && u > s[0] && u < s[1] && v > s[2] && v < s[3]); }
function casCam(R, a){ const C = CAS, eC = (a <= -2 ? Math.min(30, 8 + .4 * (-2 - a)) : Math.max(-22, 8 - 1.6 * (a + 2))) * Math.PI / 180, y0 = (S.camE || 0) + 1.25, m = .2;
  const no = (u, v, y) => u < m || u > 10.4 - m || v < m || v > 8.4 - m || y > 5.95 || y < .1 || (!casFori(u, v) && y > (u > 9.1 && v < 2.9 ? 2.88 : 2.68) && y < 3.42) || casH(u, v).some(h => h > .2 && h < 3.2 && y < h + .15) || CAS_S.some(s => y > s[4] - .08 && y < s[5] + .08 && u > s[0] - m && u < s[1] + m && v > s[2] - m && v < s[3] + m);
  const free = sh => { let ok = .45; for (let d = .3; d <= R + .1; d += .12){ const { u, v } = casUV(C.in, gmOff(gmOff(S, (S.yaw + 90) % 360, SHOULDER * sh * Math.min(1, d / 2.1)), (S.yaw + 180) % 360, d)); if (no(u, v, y0 + d * Math.sin(eC))) break; ok = d; } return Math.min(R, ok); };
  let b = 1, br = free(1); for (const sh of [.4, 0, -.6, -1.1]){ if (br >= R * .9) break; const q = free(sh); if (q > br + .15){ br = q; b = sh; } }
  C.sh += (b - C.sh) * .14; C.R += (br - C.R) * (br < C.R ? .4 : .08); return Math.max(.45, Math.min(R, C.R)); }
// ---- modelli
function casLoad(k){ const C = CAS_L[k]; if (C.g || C.ld) return; C.ld = true;
  new GLTFLoader().load("gtvenice/casa-" + k + ".glb?v=1", g => { const G = new THREE.Group(), MT = new Map();
    g.scene.traverse(o => { if (!o.isMesh) return; const m0 = o.material; let m = MT.get(m0); if (!m){ m = new THREE.MeshLambertMaterial({ map: m0.map || null, vertexColors: true, side: THREE.FrontSide }); if (m0.map) m0.map.anisotropy = 4; MT.set(m0, m); } o.material = m; });
    C.vet = g.scene.getObjectByName("vetri"); C.car = g.scene.getObjectByName("cartello"); G.add(g.scene); G.visible = false; scene.add(G); C.g = G; try{ renderer.compile(G, cam); }catch(e){} }, undefined, () => setTimeout(() => { C.ld = false; }, 15000)); }
function casLoadIn(){ if (CAS.g || CAS.ld) return; CAS.ld = true;
  new GLTFLoader().load("gtvenice/casa-dentro.glb?v=1", g => { const G = new THREE.Group(); CAS.mat = []; CAS.N = {};
    g.scene.traverse(o => { if (!o.isMesh) return; o.material.fog = false; o.material.toneMapped = false; o.frustumCulled = false; if (o.material.map) o.material.map.anisotropy = 4; });
    ["terra", "primo", "scala", "vetro", "vetrod"].forEach(n => { CAS.N[n] = g.scene.getObjectByName(n); });
    [["vetro", .1], ["vetrod", .24]].forEach(([n, a]) => CAS.N[n].traverse(o => { if (o.isMesh){ o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = a; o.material.depthWrite = false; o.material.side = THREE.DoubleSide; o.renderOrder = 3; } }));
    g.scene.traverse(o => { if (o.isMesh && !CAS.mat.some(q => q[0] === o.material)) CAS.mat.push([o.material, o.material.color.clone()]); });
    CAS.mg = new THREE.Group(); G.add(CAS.mg); G.add(g.scene); G.visible = false; scene.add(G); CAS.g = G; try{ renderer.compile(G, cam); }catch(e){} }, undefined, () => setTimeout(() => { CAS.ld = false; }, 15000)); }
// motori comprati e non montati sui cavalletti
function casMotori(){ const L = casMot(), key = L.map(E => E.id).join(); if (key === CAS.mk) return; CAS.mk = key; CAS.mg.clear();
  L.forEach((E, i) => { let M = CAS.mot[E.id]; if (!M){ try{ const keep = MB.env; MB.env = null; const sel = /selva/i.test(E.brand || ""), m = new THREE.Group(), e = mbYamaha(THREE, E.hp || 40, { style: sel || /yamaha/i.test(E.brand || "") ? "" : "merc", verado: /verado/i.test(E.name || "") ? E.hp : 0 }); e.userData.ob = true; m.add(e); if (sel) selvaCowl(m); MB.env = keep; M = CAS.mot[E.id] = bake(m); }catch(x){ console.warn("motore", x); return; } }
    const B = new THREE.Box3().setFromObject(M); M.position.set(CAS_CAV[i][0] - 5.2, Math.max(.02 - B.min.y + M.position.y, .98), -(CAS_CAV[i][1] + .3)); M.rotation.y = Math.PI / 2; CAS.mg.add(M); }); }
// ---- affitto
const casIt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, "."), casData = t => new Date(t).toLocaleDateString("it-IT", { day: "numeric", month: "long" });
function casBarche(){ let i = 0; HOMEM.fixed = false; INV.hulls.forEach(H => { if (!H.at) return; const at = Object.assign(homeSlot(i++), { h: HOME.cb }), B = boats.find(b => b.hullId === H.id); if (B && S.boat === B) return; H.at = at; H.pier = homeShore(at);
    if (B && !B.sink){ B.lat = at.lat; B.lng = at.lng; B.h = at.h; B.v = 0; B.pier = H.pier; B.home = { lat: at.lat, lng: at.lng, h: at.h }; } }); invSave(); }
function casNuova(){ for (const k in AFF.d) if (!casMia(k)) delete AFF.d[k]; if (AFF.pri && !casMia(AFF.pri)) AFF.pri = null; affSave(); casApply(); casBarche(); CAS.mk = "-"; CAS.t = 0;
  if (HOMEM.mk) try{ HOMEM.mk.setLngLat([HOME.lng, HOME.lat]); HOMEM.mk.getElement().querySelector("span").textContent = "Casa · " + (HOME.civ || HOME.via); }catch(e){} BLD.t = 0; try{ saveGame(); }catch(e){} }
function casPrendi(k){ if (!CAS_L[k] && !AFF.d[k]){ const c = Object.assign({}, CAS_G[k]); AFF.d[k] = Object.assign(c, casDock(gmOff(c, c.out, .8))); } AFF.pri = k; }
function casAffitta(k){ if (!casC(k) || casMia(k)) return false; const back = AFF.k ? AFF.cap : 0, tot = CAS_P.mese + CAS_P.cap; if (S.schei + back < tot) return false; addSchei(back - tot);
  const t = Date.now(); casPrendi(k); AFF.k = k; AFF.dal = t; AFF.pag = t + CAS_M; AFF.cap = CAS_P.cap; casNuova(); return true; }
function casCompra(k){ if (!casC(k) || k === "casa0" || AFF.own.includes(k)) return false; const back = AFF.k === k ? AFF.cap : 0; if (S.schei + back < CAS_P.comp) return false; addSchei(back - CAS_P.comp);
  casPrendi(k); if (AFF.k === k){ AFF.k = null; AFF.cap = AFF.pag = AFF.dal = 0; } AFF.own.push(k); casNuova(); return true; }
function casDisdici(){ if (!AFF.k) return; const c = AFF.cap; AFF.k = null; AFF.cap = AFF.pag = AFF.dal = 0; casNuova(); if (c) addSchei(c); hint("Affitto disdetto" + (c ? ": caparra restituita" : "") + ". Barche e motori sono salvi, casa tua è in " + casNome(HOME), 5200); }
/* ogni 30 giorni veri si paga da solo; dopo un'assenza lunga si paga un mese solo. Senza schei: prima la caparra, poi si torna alla casa gratis (niente si perde) */
function casMese(){ if (!AFF.k || NOST || !playing || Date.now() < AFF.pag) return; AFF.pag = Date.now() + CAS_M;
  if (S.schei >= CAS_P.mese){ addSchei(-CAS_P.mese); affSave(); hint("Affitto pagato: " + casIt(CAS_P.mese) + " schei, fino al " + casData(AFF.pag), 4200); }
  else if (AFF.cap){ AFF.cap = 0; affSave(); hint("Non avevi " + casIt(CAS_P.mese) + " schei: l'affitto di questo mese è stato preso dalla caparra", 5200); }
  else { if (CAS.in && CAS.k === AFF.k) casExit(); AFF.k = null; AFF.pag = AFF.dal = 0; casNuova(); hint("Affitto non pagato: la casa è di nuovo libera. Barche, motori e magazzino restano tuoi", 6000); } }
function casOpen(k){ const C = casC(k), body = $("#shopB"); if (!C) return; $("#shopT").textContent = AFF.k === k ? "La tua casa in affitto" : "Affitta o compra"; $("#shopS").textContent = casNome(C); $("#shopTabs").innerHTML = "";
  const back = AFF.k ? AFF.cap : 0, tot = CAS_P.mese + CAS_P.cap - back, comp = CAS_P.comp - (AFF.k === k ? AFF.cap : 0), riga = (t, d, id, lab, n) => `<div class="shRow"><div class="shN"><b>${t}</b><small>${d}${n > S.schei ? " · ti mancano " + casIt(n - S.schei) + " schei" : ""}</small></div><button class="shBuy" id="${id}" ${n > S.schei ? "disabled" : ""}>${lab} · ${casIt(n)}</button></div>`;
  body.innerHTML = (AFF.k === k ? "" : riga("Affitto · " + casIt(CAS_P.mese) + " schei al mese", "+ " + casIt(CAS_P.cap) + " di caparra, che torna quando disdici" + (AFF.k ? " · lasci la casa in affitto di adesso" : ""), "casA", AFF.k ? "Trasloca" : "Affitta", tot)) +
    riga("Acquisto", "paghi una volta sola e resta tua per sempre", "casB", "Compra", comp);
  const fa = (id, f, t) => { const b = body.querySelector(id); if (b) b.onclick = () => { if (f(k)){ shopClose(); hint(t(), 5200); } }; };
  fa("#casA", casAffitta, () => "Casa tua! " + casNome(casC(k)) + ". Affitto pagato fino al " + casData(AFF.pag)); fa("#casB", casCompra, () => "Casa comprata! " + casNome(casC(k))); $("#shop").style.display = "flex"; }
// le proprie case in cima al menu Magazzino: quella principale ha le barche davanti
const casRiga = () => [AFF.k, ...AFF.own].filter(Boolean).map(k => `<div class="shRow"><div class="shN"><b>${casNome(casC(k))}</b><small>${k === AFF.k ? "in affitto · pagata fino al " + casData(AFF.pag) + (AFF.cap ? " · caparra " + casIt(AFF.cap) : " · caparra usata") : "comprata"}${k === casPri() ? " · casa principale" : ""}</small></div>${k !== casPri() ? `<button class="shBuy" data-pri="${k}">Principale</button>` : ""}${k === AFF.k ? `<button class="shBuy" data-comp="1" ${S.schei + AFF.cap < CAS_P.comp ? "disabled" : ""}>Compra · ${casIt(CAS_P.comp - AFF.cap)}</button><button class="shBuy" data-casa="1">Disdici</button>` : ""}</div>`).join("");
// ---- ogni fotogramma
function casPut(u, v, h, y){ const p = casW(CAS.in, u, v); S.lat = p.lat; S.lng = p.lng; S.fl = y; S.y = S.vy = 0; S.fallTop = null; S.v = 0; S.cruise = null; S.camE = y; S.hdg = S.yaw = (h + 360) % 360; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function casEnter(k, da, W){ if (!CAS.g || (CAS_L[k] && !W && !CAS_L[k].g)){ casLoadIn(); hint("Apro la casa…", 1600); return; } const C = W ? Object.assign({}, casC(k), gmOff(W, (W.out + 90) % 360, 4.57), { out: W.out, gen: true, ex: { lat: S.lat, lng: S.lng } }) : CAS_L[k]; skSet(false); CAS.in = C; CAS.k = k; CAS.R = .8; CAS.near = null; CAS.mk = "-"; document.documentElement.classList.add("gtvCmp");
  casPut(da === "mag" ? 4 : 9.77, da === "mag" ? 1.9 : 1.3, C.out + 180, 0); hint(casMia(k) ? "Casa tua" : "Visita libera: magazzino al piano terra, scala interna, appartamento di sopra", 2800); }
function casExit(){ const C = CAS.in; if (!C) return; const { u } = casUV(C, S), m = u < 8; if (CAS.g) CAS.g.visible = false; if (C.gen){ casPut(9.77, 0, C.out, 0); S.lat = C.ex.lat; S.lng = C.ex.lng; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } } else casPut(m ? 4 : 9.77, -1.5, C.out, 0); CAS.in = null; CAS.t = 0; man.visible = true; shopClose(); document.documentElement.classList.remove("gtvCmp"); try{ saveGame(); }catch(e){} }
function casTick(now){ const k = gmM(S.lat), T = CAS; if (now - (T.tm || 0) > 20000){ T.tm = now; casMese(); }
  const gira = (G, C, y) => { G.position.set((C.lng - S.lng) * k.x, y, -(C.lat - S.lat) * k.y); G.rotation.y = Math.PI - C.out * Math.PI / 180; };
  for (const key in CAS_L){ const C = CAS_L[key], d = C.d = Math.hypot((C.lng - S.lng) * k.x, (C.lat - S.lat) * k.y); if (d < 420){ casLoad(key); casHide(); } if (!C.g) continue;
    const oc = OCC.key && T.in !== C && OCC.key.split("@")[0].split(",").some(i => i !== "" && BLD.list[+i] && BLD.list[+i].casa === key);   // davanti alla telecamera: la disegna trasparente OCC
    C.g.visible = d < (ANDR ? 380 : 620) && !oc && !(HOUSE.in || SHIP.in || CHI.in || PON.in); if (!C.g.visible) continue; gira(C.g, C, .012); C.vet.visible = T.in !== C; C.car.visible = !casMia(key) && d < 120; }
  if (T.in){ const C = T.in, G = T.g, { u, v } = casUV(C, S), su = S.fl; G.visible = true; gira(G, C, .012); T.N.terra.visible = su < 2.4; T.N.primo.visible = su > .5; T.mg.visible = su < 2.4; if (su < 2.4) casMotori(); man.visible = FP.on ? man.visible : T.R > .72;   // telecamera schiacciata al muro: il personaggio non copre la vista
    const nt = !!BRI.night; if (T.gn !== !!C.gen || T.nt !== nt){ T.gn = !!C.gen; T.N.vetro.traverse(o => { if (o.isMesh) o.material.opacity = T.gn ? 1 : .1; }); }   // negli altri edifici fuori dalle finestre c'è un altro muro: vetro chiaro
    if (T.nt !== nt){ T.nt = nt; T.mat.forEach(([m, c]) => nt ? m.color.setRGB(c.r * .86, c.g * .76, c.b * .62) : m.color.copy(c)); }
    if (su < .3 && v < 1.6 && u > 9.15) return T.oO = T.oO || { cas: "out", lab: "Esci di casa" }; if (su < .3 && v < 1.6 && u > 2.3 && u < 5.7) return T.oP = T.oP || { cas: "out", lab: "Esci dal portone" };
    if (su < .3 && casMia(T.k) && u < 1.9 && v > .8 && v < 3.8) return T.oM = T.oM || { cas: "mag", lab: "Magazzino" };
    return null; }
  if (T.g) T.g.visible = false; if (NOST || !playing) return null;
  if (now - T.t > 200){ T.t = now; T.near = null; for (const key in CAS_L){ const C = CAS_L[key]; if (C.d > 60) continue; casLoadIn(); const { u, v } = casUV(C, S), z = -v; if (z < 0 || z > 4 || !C.g) continue; let bd = 1.9;
        for (const [q, uu, zz] of [["mag", 4, .7], ["casa", 9.77, .7], ["cart", 6.8, 2.4]]){ if (q === "cart" && casMia(key)) continue; const d = Math.hypot((u - uu) * (q === "mag" ? .8 : 1), z - zz); if (d < bd){ bd = d; T.near = { cas: q, k: key, lab: q === "mag" ? "Entra nel magazzino" : q === "casa" ? "Entra in casa" : "Affitta o compra" }; } } }
    if (!T.near && !S.boat && !S.car && S.fl < .4 && !S.swim && !S.cl) T.near = casMuroVicino(); if (T.near && T.near.cas === "gen" && casMia(T.near.k)) casLoadIn(); }
  if (!T.near || MIS.on || CRO.on || SKY.on || S.boat || S.car || S.pass || S.cl || S.swim || S.fl > 1.2 || RESC.st || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in) return null;
  return T.near; }
function casTalk(o){ o.cas === "out" ? casExit() : o.cas === "mag" && CAS.in ? magOpen() : o.cas === "cart" ? casOpen(o.k) : o.cas === "gen" ? (casMia(o.k) ? casEnter(o.k, "casa", o.W) : casOpen(o.k)) : casEnter(o.k, o.cas); }

/* ---------- Interni degli imbarcaderi ACTV (`PON`; richiesta di Pietro: uno solo, uguale per tutti) ----------
   A piedi vicino a un imbarcadero: «Entra nell'imbarcadero». Dentro «Scegli la linea» apre il pannello: le linee che passano da quella fermata (tutti i suoi pontili),
   col colore ufficiale, poi tutte le fermate della linea in ordine e per direzione; toccando una fermata ci si teletrasporta davanti al suo imbarcadero.
   Dati in gtvenice/linee-actv.json (orari ufficiali ACTV, GTFS): `f` = id → [nome, pontile, lat, lng], `l` = [linea, colore, [percorsi: id in ordine]].
   Coordinate locali come la casa: origine alla porta, +z verso l'acqua (rotta PON.bi), +x a sinistra di chi entra. */
const PON = { in: false, trip: null, g: null, W: 6.8, D: 6.4, H: 2.6, D0: null, L: null, id: null, solid: [] };
function ponLoad(){ if (PON.ld) return; PON.ld = true;
  fetch("gtvenice/linee-actv.json?v=1").then(r => r.json()).then(j => { PON.L = j.l; PON.F = j.f; PON.by = {};
    for (const id in j.f) (PON.by[j.f[id][0]] = PON.by[j.f[id][0]] || []).push(id);
    PON.at = {}; j.l.forEach((l, i) => l[2].forEach(s => s.forEach(id => { const n = j.f[id][0]; (PON.at[n] = PON.at[n] || new Set()).add(i); }))); }).catch(() => { PON.ld = false; PON.ldT = performance.now() + 2e4; }); }
// centro, direzione e mezza lunghezza del pontone: quello 3D costruito da app.js (`ACTV_P`), altrimenti il punto della fermata
function ponPos(id){ const f = PON.F[id]; let p = null; try{ p = typeof ACTV_P !== "undefined" && ACTV_P[id]; }catch(e){}
  if (!p) return { lat: f[2], lng: f[3], b: 0, hl: 5, no: true };
  return { lat: SAL_O.lat + p.c[1] / 111320, lng: SAL_O.lng + p.c[0] / (111320 * Math.cos(SAL_O.lat * Math.PI / 180)), b: (90 - p.P.rotation.y * 180 / Math.PI + 720) % 360, hl: (p.lw || 13) / 2 }; }
function ponDist(id, q){ const p = ponPos(id), k = gmM(p.lat), e = (q.lng - p.lng) * k.x, n = (q.lat - p.lat) * k.y; if (p.no) return Math.max(0, Math.hypot(e, n) - 6);
  const a = p.b * Math.PI / 180, u = Math.abs(e * Math.sin(a) + n * Math.cos(a)), v = Math.abs(e * Math.cos(a) - n * Math.sin(a)); return Math.hypot(Math.max(0, u - p.hl), Math.max(0, v - 2.7)); }
function ponLocal(q){ const k = gmM(PON.o.lat), e = (q.lng - PON.o.lng) * k.x, n = (q.lat - PON.o.lat) * k.y, bi = PON.bi * Math.PI / 180, bx = bi - Math.PI / 2;
  return { x: e * Math.sin(bx) + n * Math.cos(bx), z: e * Math.sin(bi) + n * Math.cos(bi) }; }
const ponWorld = (x, z) => gmOff(gmOff(PON.o, PON.bi, z), (PON.bi + 270) % 360, x);
function ponBlocked(q){ if (PON.trip) return true; const { x, z } = ponLocal(q), r = .3; if (Math.abs(x) > PON.W - r || z < r || z > PON.D - r) return true;
  for (const [a, b, c, d] of PON.solid) if (x > a - .2 && x < c + .2 && z > b - .2 && z < d + .2) return true; return false; }
const ponInk = c => { const v = parseInt(c.slice(1), 16); return (v >> 16) * .3 + (v >> 8 & 255) * .59 + (v & 255) * .11 > 150 ? "#111" : "#fff"; };
function ponCan(w, h, draw){ const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function ponRR(x, a, b, w, h, r){ x.beginPath(); x.moveTo(a + r, b); x.arcTo(a + w, b, a + w, b + h, r); x.arcTo(a + w, b + h, a, b + h, r); x.arcTo(a, b + h, a, b, r); x.arcTo(a, b, a + w, b, r); x.closePath(); }
function ponBadge(x, n, c, X, Y, w, h){ ponRR(x, X, Y, w, h, h * .22); x.fillStyle = c; x.fill(); x.lineWidth = 2; x.strokeStyle = "rgba(0,0,0,.35)"; x.stroke(); x.fillStyle = ponInk(c); x.textAlign = "center"; x.textBaseline = "middle"; x.font = "900 " + Math.round(h * (n.length > 2 ? .5 : .66)) + "px system-ui"; x.fillText(n, X + w / 2, Y + h * .54); }
const ponSeq = i => PON.L[i][2];
// tabellone con le linee della fermata e i capolinea (niente orari finti)
function ponBoard(){ const name = PON.F[PON.id][0], rows = []; [...(PON.at[name] || [])].forEach(i => { const l = PON.L[i], to = []; ponSeq(i).forEach(s => { if (!s.some(q => PON.F[q][0] === name)) return; const e = PON.F[s[s.length - 1]][0]; if (e !== name && !to.includes(e)) to.push(e); }); rows.push([l[0], l[1], to.join(" · ") || "corsa circolare"]); });
  return ponCan(1024, 512, (x, w, h) => { x.fillStyle = "#14181c"; x.fillRect(0, 0, w, h); x.fillStyle = "#f2c22e"; x.fillRect(0, 0, w, 74); x.fillStyle = "#1b1b1b"; x.font = "900 44px system-ui"; x.textBaseline = "middle"; x.textAlign = "left"; x.fillText("LINEE IN QUESTA FERMATA", 26, 40);
    const two = rows.length > 5, rh = Math.min(82, (h - 92) / Math.ceil(rows.length / (two ? 2 : 1))), cw = two ? w / 2 : w;
    rows.forEach((r, j) => { const c = two ? j % 2 : 0, X = 22 + c * cw, Y = 86 + (two ? j >> 1 : j) * rh; ponBadge(x, r[0], r[1], X, Y, 84, rh - 12); x.textAlign = "left"; x.fillStyle = "#ffb52e"; x.font = "700 " + Math.min(34, Math.round(rh * .5)) + "px system-ui"; x.fillText(r[2], X + 100, Y + (rh - 12) * .54, cw - 130); }); }); }
// mappa della rete: le linee vere della laguna attorno alla città, ognuna col suo colore, e «sei qui»
function ponMap(){ return ponCan(1024, 512, (x, w, h) => { x.fillStyle = "#dcebf1"; x.fillRect(0, 0, w, h); const K = 111320 * .7022, S0 = 760 / (12.432 - 12.3) / K, X = q => 30 + (PON.F[q][3] - 12.3) * K * S0 * 1.18, Y = q => h - 26 - (PON.F[q][2] - 45.414) * 111320 * S0 * 1.18;
    x.save(); ponRR(x, 0, 74, w, h - 74, 1); x.clip(); x.lineJoin = x.lineCap = "round";
    PON.L.forEach((l, i) => { if (/^N/.test(l[0])) return; const o = (i % 5 - 2) * 2.4; l[2].slice(0, 2).forEach(s => { for (const [c, lw] of [["rgba(30,40,50,.55)", 7], [l[1], 5]]){ x.beginPath(); s.forEach((q, j) => x[j ? "lineTo" : "moveTo"](X(q) + o, Y(q) + o)); x.strokeStyle = c; x.lineWidth = lw; x.stroke(); } }); });
    const done = new Set(); for (const q in PON.F){ const n = PON.F[q][0]; if (done.has(n)) continue; done.add(n); x.beginPath(); x.arc(X(q), Y(q), 5, 0, 7); x.fillStyle = "#fff"; x.fill(); x.lineWidth = 2; x.strokeStyle = "#111"; x.stroke(); }
    const a = X(PON.id), b = Y(PON.id), vis = a > 0 && a < w && b > 80 && b < h; if (vis){ x.beginPath(); x.arc(a, b, 13, 0, 7); x.fillStyle = "#d5121b"; x.fill(); x.lineWidth = 4; x.strokeStyle = "#fff"; x.stroke();
      const t = "SEI QUI", tw = 132, tx = Math.max(6, Math.min(w - tw - 6, a - tw / 2)), ty = b > 150 ? b - 58 : b + 20; ponRR(x, tx, ty, tw, 38, 8); x.fillStyle = "#d5121b"; x.fill(); x.fillStyle = "#fff"; x.font = "900 26px system-ui"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(t, tx + tw / 2, ty + 20); }
    x.restore(); x.fillStyle = "#0b4a78"; x.fillRect(0, 0, w, 74); x.fillStyle = "#fff"; x.font = "900 44px system-ui"; x.textAlign = "left"; x.textBaseline = "middle"; x.fillText("RETE DI NAVIGAZIONE", 26, 40); }); }
const ponSign = () => ponCan(1024, 160, (x, w, h) => { const f = PON.F[PON.id], d = f[1]; x.fillStyle = "#f2c22e"; x.fillRect(0, 0, w, h); x.fillStyle = "#1b1b1b"; x.textBaseline = "middle"; x.textAlign = "left"; x.font = "900 92px system-ui"; x.fillText(f[0], 34, 86, d ? 800 : 950);
  if (d){ x.fillRect(872, 20, 120, 120); x.fillStyle = "#f2c22e"; x.textAlign = "center"; x.fillText(d, 932, 86); } });
function ponModel(){
  const G = new THREE.Group(), MC = {}, cm = c => MC[c] || (MC[c] = new THREE.MeshLambertMaterial({ color: c })), W = PON.W, D = PON.D, H = PON.H, solid = PON.solid; solid.length = 0;
  const box = (x0, x1, y0, y1, z0, z1, m, s) => { const o = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), typeof m === "number" ? cm(m) : m); o.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); G.add(o); if (s) solid.push([x0, z0, x1, z1]); return o; };
  const cyl = (x, z, r, y0, y1, c) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, y1 - y0, 14), cm(c)); o.position.set(x, (y0 + y1) / 2, z); G.add(o); };
  // pavimento in gomma grigia a bolli, fascia gialla tattile davanti ai cancelletti, bordo del pontone fuori
  const gomma = ponCan(256, 256, (x, w) => { x.fillStyle = "#6d757b"; x.fillRect(0, 0, w, w); for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++){ x.fillStyle = "#596167"; x.beginPath(); x.arc(i * 32 + 17, j * 32 + 18, 10, 0, 7); x.fill(); x.fillStyle = "#818a90"; x.beginPath(); x.arc(i * 32 + 16, j * 32 + 16, 9, 0, 7); x.fill(); } }); gomma.wrapS = gomma.wrapT = THREE.RepeatWrapping;
  { const g = new THREE.PlaneGeometry(2 * W, D); g.rotateX(-Math.PI / 2); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2 * W / 1.1, uv.getY(i) * D / 1.1); const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: gomma })); m.position.set(0, .03, D / 2); G.add(m); }
  box(-W - .5, W + .5, -.5, .02, -.9, D + .9, 0x55595c); box(-1.7, 1.7, .03, .045, D - .95, D - .55, 0xf2c22e); box(-1, 1, .03, .05, .25, 1.15, 0x2b2f33);   // zerbino
  // pareti: pannello bianco in basso, vetrata coi montanti, fascia gialla e bordo grigio in alto
  const glass = new THREE.MeshLambertMaterial({ color: 0x9cc4d4, transparent: true, opacity: .32, depthWrite: false }), wh = 0xf2f2ee, st = 0xaab1b6;
  const wall = (x0, z0, x1, z1, low) => { const ax = x0 === x1, L = ax ? z1 - z0 : x1 - x0, b = (a0, a1, y0, y1, t, m) => ax ? box(x0 - t, x0 + t, y0, y1, z0 + a0, z0 + a1, m) : box(x0 + a0, x0 + a1, y0, y1, z0 - t, z0 + t, m);
    b(0, L, 0, .85, .06, wh); b(0, L, .85, .92, .08, st); b(0, L, .03, .15, .09, 0x4a5055); if (low) return;   /* verso chi guarda solo il parapetto, se no la vetrata copre il personaggio */ b(0, L, .92, H - .36, .02, glass); b(0, L, H - .36, H - .06, .07, 0xf2c22e); b(0, L, H - .06, H, .1, 0x8d9296); const n = Math.max(1, Math.round(L / 1.35)); for (let i = 0; i <= n; i++){ const a = L * i / n; b(Math.max(0, a - .035), Math.min(L, a + .035), .85, H - .36, .05, wh); } };
  wall(-W, 0, -W, D); wall(W, 0, W, D); wall(-W, 0, -1.05, 0, true); wall(1.05, 0, W, 0, true); wall(-W, D, -1.5, D); wall(1.5, D, W, D);
  // porta verso la riva: montanti e architrave; verso l'acqua i due cancelletti scorrevoli gialli e neri
  [-1.05, 1.05].forEach(x => { box(x - .07, x + .07, 0, 1.15, -.09, .09, st); box(x - .09, x + .09, 1.15, 1.22, -.11, .11, 0xf2c22e); }); [-1.5, 1.5].forEach(x => box(x - .08, x + .08, 0, H, D - .1, D + .1, st)); box(-1.58, 1.58, H - .12, H, D - .1, D + .1, 0x8d9296);
  [[-1.42, -.03], [.03, 1.42]].forEach(([a, b]) => { box(a, b, 1.02, 1.1, D - .04, D + .04, 0xf2c22e); box(a, b, .12, .2, D - .04, D + .04, 0xf2c22e); for (let i = 0; i <= 8; i++){ const x = a + .03 + (b - a - .06) * i / 8; box(x - .02, x + .02, .2, 1.02, D - .02, D + .02, i % 2 ? 0x22262a : 0xf2c22e); } });
  box(-1.42, 1.42, .55, .72, D - .055, D - .045, 0xd5121b); { const t = ponCan(512, 32, (x, w, h) => { x.fillStyle = "#d5121b"; x.fillRect(0, 0, w, h); x.fillStyle = "#fff"; x.font = "800 24px system-ui"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText("ATTENDERE L'ARRIVO DEL BATTELLO", w / 2, 17); }); const m = new THREE.Mesh(new THREE.PlaneGeometry(2.7, .17), new THREE.MeshLambertMaterial({ map: t })); m.position.set(0, .635, D - .06); m.rotation.y = Math.PI; G.add(m); }
  // panchine a doghe di legno lungo i due lati
  [-1, 1].forEach(s => { const X = s * (W - .42); for (let i = 0; i < 4; i++) box(X - .22 + i * .115, X - .13 + i * .115, .44, .48, 1.2, 4.9, 0xa8713f); for (let i = 0; i < 3; i++){ const y = .6 + i * .13, q = s * (W - .14); box(Math.min(q, q - s * .04), Math.max(q, q - s * .04), y, y + .09, 1.2, 4.9, 0xa8713f); } [1.4, 3.05, 4.7].forEach(z => { box(X - .22, X + .22, .4, .44, z - .03, z + .03, 0x4a5055); box(X - .03, X + .03, 0, .4, z - .03, z + .03, 0x4a5055); }); solid.push([X - .24, 1.2, X + .3, 4.9]); });
  // validatrici bianche coi lettori verdi, biglietteria automatica, cestino, estintore, salvagenti
  [-1.75, 1.75].forEach(x => { cyl(x, 1.1, .05, 0, 1, 0x9aa2a8); cyl(x, 1.1, .16, 0, .04, 0x4a5055); box(x - .15, x + .15, .95, 1.42, 1, 1.2, 0xf7f7f7); box(x - .1, x + .1, 1.2, 1.36, 1.2, 1.215, 0x1b2a22); box(x - .08, x + .08, 1.0, 1.14, 1.2, 1.215, 0x27a35a); solid.push([x - .16, .95, x + .16, 1.25]); });
  box(3.2, 4.1, 0, 1.85, .12, .72, 0x0b4a78, true); box(3.3, 4.0, 1.1, 1.6, .72, .735, 0xbfe3f2); box(3.3, 3.6, .8, 1, .72, .735, 0x22262a); box(3.72, 4.0, .8, 1, .72, .735, 0xf2c22e); box(3.2, 4.1, 1.85, 1.98, .1, .74, 0xf2c22e);
  cyl(-3, .45, .2, 0, .8, 0x3c4347); cyl(-3, .45, .21, .8, .86, 0x9aa2a8); solid.push([-3.2, .25, -2.8, .65]); cyl(-4, .2, .09, .5, 1.0, 0xc8161d); cyl(-4, .2, .03, 1.0, 1.12, 0x22262a);
  [-1, 1].forEach(s => { const o = new THREE.Mesh(new THREE.TorusGeometry(.3, .08, 8, 20), cm(0xf26a1b)); o.position.set(s * (W - .1), 1.5, 5.5); o.rotation.y = Math.PI / 2; G.add(o); for (let i = 0; i < 4; i++){ const a = i * Math.PI / 2 + .4, w = new THREE.Mesh(new THREE.BoxGeometry(.18, .1, .18), cm(0xffffff)); w.position.set(s * (W - .1), 1.5 + Math.sin(a) * .3, 5.5 + Math.cos(a) * .3); w.rotation.x = -a; G.add(w); } });
  // cornici dei due tabelloni
  [-1, 1].forEach(s => box(s * 4.1 - 2.28, s * 4.1 + 2.28, .72, 2.98, D - .16, D - .06, 0x2b2f33)); [-1, 1].forEach(s => [-1.9, 1.9].forEach(q => box(s * 4.1 + q - .05, s * 4.1 + q + .05, 0, .72, D - .15, D - .07, 0x2b2f33)));
  box(-1.55, 1.55, H, H + .52, D - .09, D - .03, 0x2b2f33);
  const R = new THREE.Group(); R.add(bake(G)); PON.dyn = [];
  const plate = (w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: 0xffffff })); m.position.set(x, y, z); m.rotation.y = Math.PI; R.add(m); PON.dyn.push(m); };
  plate(4.4, 2.2, 4.1, 1.85, D - .17); plate(4.4, 2.2, -4.1, 1.85, D - .17); plate(3, .47, 0, H + .26, D - .1);
  return R; }
function ponPaint(){ if (PON.pid === PON.id) return; PON.pid = PON.id; [ponBoard, ponMap, ponSign].forEach((f, i) => { const m = PON.dyn[i].material; if (m.map) m.map.dispose(); m.map = f(); m.needsUpdate = true; }); }
function ponTick(now){
  if (PON.trip){ ponArrive(now); return null; }
  if (!PON.L){ if (!NOST && (!PON.ldT || now > PON.ldT)) ponLoad(); return null; }
  if (PON.in){ const k = gmM(S.lat); PON.g.visible = true; PON.g.position.set((PON.o.lng - S.lng) * k.x, .01, -(PON.o.lat - S.lat) * k.y); PON.g.rotation.y = (90 - (PON.bi + 270) % 360) * Math.PI / 180;
    try{ const p = ACTV_P[PON.id]; if (p) p.P.visible = false; }catch(e){}
    const { x, z } = ponLocal(S); return Math.abs(x) < 1.5 && z < 1.5 ? (PON.outO = PON.outO || { pon: "out" }) : (PON.lineO = PON.lineO || { pon: "linee" }); }
  if (PON.g) PON.g.visible = false;
  if (!playing || NOST || MIS.on || CRO.on || SKY.on || S.boat || S.car || S.pass || S.cl || RESC.st || HOUSE.in || BIA.in || SHIP.in) return null;
  if (now - (PON.t || 0) > 300){ PON.t = now; let b = null, bd = 9, one = false; const k = gmM(S.lat); for (const id in PON.F){ const f = PON.F[id]; if (Math.abs(f[2] - S.lat) * k.y > 60 || Math.abs(f[3] - S.lng) * k.x > 60 || !PON.at[f[0]]) continue; const d = ponDist(id, S); if (d > 45) continue;
      // pontoni lontani dalla riva (San Zaccaria, Tronchetto: ~25 m): si entra dal punto di terra più vicino, cercato una volta sola
      PON.lc = PON.lc || {}; if (PON.lc[id] === undefined && !one && bits(S) !== null && bldReady(S)){ one = true; const q = ponLand(id); PON.lc[id] = q ? ponDist(id, q) : 0; }
      const m = d - Math.max(0, (PON.lc[id] || 0) - 6); if (m < bd){ bd = m; b = id; } }
    PON.near = b; }
  return PON.near ? (PON.inO = PON.inO || { pon: "in" }) : null; }
function ponCam(){ if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function ponStop(){ S.fl = 0; S.y = S.vy = 0; S.v = 0; S.cruise = null; S.swim = false; S.cl = null; }
function ponEnter(id, back){ if (!id) return; const p = ponPos(id); if (FP.on) S.view = 0;
  if (!PON.g){ try{ PON.g = ponModel(); }catch(e){ console.warn("imbarcadero", e); hint("Non riesco ad aprire l'imbarcadero", 2200); return; } scene.add(PON.g); }
  PON.from = back ? { lat: S.lat, lng: S.lng, fl: S.fl } : null; PON.id = id; const k = gmM(p.lat), e = (S.lng - p.lng) * k.x, n = (S.lat - p.lat) * k.y, a = (p.b + 90) * Math.PI / 180;
  PON.bi = (p.b + (e * Math.sin(a) + n * Math.cos(a) > 0 ? 270 : 90)) % 360; PON.o = gmOff({ lat: p.lat, lng: p.lng }, (PON.bi + 180) % 360, PON.D / 2);
  PON.in = true; PON.v0 = PON.v0 || { z: S.zoom, p: S.pitch }; S.zoom = 21.45; S.pitch = 55; document.documentElement.classList.add("gtvPon"); const q = ponWorld(0, 2); S.lat = q.lat; S.lng = q.lng; ponStop(); S.hdg = S.yaw = PON.bi; ponCam(); ponPaint();
  GTVH.pon = [{ type: "Polygon", coordinates: [[[-7.4, -1], [7.4, -1], [7.4, 7.4], [-7.4, 7.4], [-7.4, -1]].map(([x, z]) => { const w = ponWorld(x, z); return [w.lng, w.lat]; })] }]; hideApply();
  hint("Imbarcadero " + PON.F[id][0] + (PON.F[id][1] ? " " + PON.F[id][1] : ""), 2200); }
function ponFade(n, c, t, name){ let m = $("#ponFade"); if (!m){ m = document.createElement("div"); m.id = "ponFade"; (document.querySelector(".gtvUI") || document.body).appendChild(m); } m.innerHTML = `<i style="background:${c};color:${ponInk(c)}">${n}</i><b></b><span>${t}</span>`; m.querySelector("b").textContent = name; m.classList.add("on"); }
function ponLeave(){ ponClose(); PON.in = false; document.documentElement.classList.remove("gtvPon"); if (PON.g) PON.g.visible = false; try{ const p = ACTV_P[PON.id]; if (p) p.P.visible = true; }catch(e){} if (PON.v0){ S.zoom = PON.v0.z; S.pitch = PON.v0.p; PON.v0 = null; } GTVH.pon = null; hideApply(); }
// posto a terra più vicino al pontone, libero da muri e oggetti, guardando verso l'imbarcadero
function ponLand(id){ const p = ponPos(id); { let P = null; try{ P = (ACTV_P[id] || {}).pas; }catch(e){} if (P){ const q = { lat: P.terra[1], lng: P.terra[0], h: P.h, id }; if (landOk(q) && !blockedAt(q, 0)) return q; } }   // ai piedi della passerella
  for (let r = 3; r <= 70; r += r < 20 ? 1 : 2.5) for (let a = 0; a < 360; a += Math.max(6, 90 / r)){ const q = gmOff(p, a, r); if (bits(q) === null || !landOk(q) || inWater(q) || ponDist(id, q) < 1 || blockedAt(q, 0) || ![0, 90, 180, 270].every(b => landOk(gmOff(q, b, .6)))) continue; return { lat: q.lat, lng: q.lng, h: (a + 180) % 360, id }; } return null; }
function ponPut(q){ S.lat = q.lat; S.lng = q.lng; ponStop(); S.fl = q.fl || 0; S.hdg = S.yaw = q.h; ponCam(); }
function ponExit(){ const id = PON.id, f = PON.from; ponLeave(); const p = ponPos(id); let q = f; if (q){ const k = gmM(q.lat); q.h = (Math.atan2((q.lng - p.lng) * k.x, (q.lat - p.lat) * k.y) * 180 / Math.PI + 360) % 360; } else { q = ponLand(id); if (q) q.h = (q.h + 180) % 360; }
  if (q) ponPut(q); PON.t = 0; try{ saveGame(); }catch(e){} }
function ponGo(id){ if (PON.trip || !PON.in) return; const f = PON.F[id]; ponLeave(); PON.in = true; PON.trip = { id, t: performance.now() }; const q = ponPos(id);
  S.lat = q.lat; S.lng = q.lng; ponStop(); ponCam(); WATER.lat = 1e3; WATER.tried = false; RLAST = null; try{ map.jumpTo({ center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw }); }catch(e){}
  const l = PON.L[PON.sel.l]; ponFade(l[0], l[1], "Prossima fermata", f[0] + (f[1] ? " " + f[1] : "")); }
function ponArrive(now){ const T = PON.trip, el = now - T.t; ponStop(); if (el < 1100 || now - (T.c || 0) < 250) return; T.c = now; const q0 = T.p ? [T.p.name, "", T.p.lat, T.p.lng] : PON.F[T.id], P = { lat: q0[2], lng: q0[3] };
  let q = null; if (bits(P) !== null && (bldReady(P) || el > 5000)){ PON.in = false; const tr = PON.trip; PON.trip = null; try{ q = T.p ? landNear(P) : ponLand(T.id); }catch(e){ console.warn("fermata", e); } PON.trip = tr; PON.in = true; }
  if (!q && el < 14000) return; PON.trip = null; PON.in = false; $("#ponFade").classList.remove("on");
  if (q){ PON.t = 0; ponPut(q); hint((T.p ? "Sei arrivato: " : "") + q0[0] + (q0[1] ? " " + q0[1] : ""), 2400); try{ saveGame(); }catch(e){} }
  else if (T.p) hint("Sei arrivato: " + q0[0], 2400);
  else ponEnter(T.id, false); }   // la mappa non è arrivata (rete debole): si arriva dentro l'imbarcadero, uguale per tutti
// pannello: linee della fermata a sinistra, percorso della linea scelta a destra
function ponOpen(){ let m = $("#ponP");
  if (!m){ m = document.createElement("div"); m.id = "ponP"; (document.querySelector(".gtvUI") || document.body).appendChild(m); ["pointerdown", "pointermove", "touchstart", "touchmove", "wheel", "mousedown"].forEach(t => m.addEventListener(t, e => e.stopPropagation(), { passive: true }));
    m.addEventListener("click", e => { e.stopPropagation(); const b = e.target.closest("button"); if (!b) return; if (b.dataset.x) ponClose(); else if (b.dataset.e) ponExit(); else if (b.dataset.l){ PON.sel = { l: +b.dataset.l, d: 0 }; ponList(); } else if (b.dataset.d){ PON.sel.d = +b.dataset.d; ponList(); } else if (b.dataset.b) ponBuy(); else if (b.dataset.s){ if (ZAI.bi < 1){ hint("Ti serve un biglietto: compralo qui (2 schei) o prendi il carnet in tabaccheria", 3200); const q = m.querySelector(".bk"); if (q){ q.classList.remove("no"); void q.offsetWidth; q.classList.add("no"); } return; } ZAI.bi--; zaiSave(); ponGo(b.dataset.s); } }); }
  const L = [...PON.at[PON.F[PON.id][0]]]; PON.sel = { l: L[0], d: 0 }; ponList(); m.classList.add("on"); }
function ponBuy(){ if (S.schei < BIGL){ hint("Non hai abbastanza schei per il biglietto", 2200); return; } addSchei(-BIGL); ZAI.bi++; zaiSave(); ponList(); }
function ponClose(){ const m = $("#ponP"); if (m) m.classList.remove("on"); }
function ponList(){ const m = $("#ponP"), f = PON.F[PON.id], name = f[0], L = [...PON.at[name]], l = PON.L[PON.sel.l], esc_ = t => t.replace(/[<>&"]/g, c => "&#" + c.charCodeAt(0) + ";");
  // i percorsi che passano di qui, prima quelli che non finiscono in questa fermata
  const V = l[2].filter(s => s.some(q => PON.F[q][0] === name)).sort((a, b) => (PON.F[a[a.length - 1]][0] === name) - (PON.F[b[b.length - 1]][0] === name)), s = V[PON.sel.d] || V[0], nm = q => PON.F[q][0];
  const lab = v => { const a = nm(v[0]), b = nm(v[v.length - 1]); return a === b ? "Giro da " + a + (V.filter(z => nm(z[0]) === a && nm(z[z.length - 1]) === b).length > 1 ? " via " + nm(v[2]) : "") : a + " → " + b; };
  m.innerHTML = `<header><b>${esc_(name)}</b>${f[1] ? `<i>${f[1]}</i>` : ""}<span>Scegli la linea, poi la fermata</span><button data-b="1" class="bk"><u>${ZAI.bi} ${ZAI.bi === 1 ? "biglietto" : "biglietti"}</u>+1 · ${BIGL} schei</button><button data-x="1" aria-label="Chiudi">✕</button></header><div class="pl">${L.map(i => { const q = PON.L[i]; return `<button data-l="${i}" class="${i === PON.sel.l ? "on" : ""}" style="background:${q[1]};color:${ponInk(q[1])}">${q[0]}</button>`; }).join("")}<button data-e="1" class="ex">Esci</button></div><div class="pr"><div class="pd">${V.map((v, i) => `<button data-d="${i}" class="${v === s ? "on" : ""}">${esc_(lab(v))}</button>`).join("")}</div><div class="ps" style="--c:${l[1]}">${s.map(q => { const F = PON.F[q], me = F[0] === name; return `<button ${me ? "disabled" : `data-s="${q}"`} class="${me ? "me" : ""}"><u></u>${esc_(F[0])}${F[1] ? `<i>${F[1]}</i>` : ""}${me ? "<em>Sei qui</em>" : ""}</button>`; }).join("")}</div></div>`;
  const me = m.querySelector(".ps .me"), ps = m.querySelector(".ps"); requestAnimationFrame(() => { if (me) ps.scrollTop = me.offsetTop - ps.offsetTop - ps.clientHeight / 2 + 22; }); }
/* ---------- scheda della barca (richiesta di Pietro: toccando la propria barca mentre si guida) ----------
   Dati di barca e motore, luci di via (accese/spente a mano, altrimenti da sole di notte), targhe sì/no e accessori comprati: motore, power lift, elica.
   Luci e targhe stanno in `boatOpt(B)`: per le barche tue nel magazzino (`H.opt`, resta salvato), per le altre finché ci sono. */
const boatOpt = B => { const H = B.hullId && INV.hulls.find(h => h.id === B.hullId); return H ? (H.opt || (H.opt = {})) : (B.opt || (B.opt = {})); };
const boatLit = B => { const o = boatOpt(B); return o.luci ?? (!!BRI.night || /[?&]notte=1/.test(location.search)); };
/* eliche: valori da gioco, indicativi. v = velocità massima, a = spunto, rispetto all'elica di serie. Stanno in INV.lifts con `eli` (stesse regole dei power lift) */
const ELICHE = [
  { id: "inox3", name: "Elica inox 3 pale", v: 1.04, a: 1.05, price: 90, d: "un po' meglio in tutto" },
  { id: "inox4", name: "Elica inox 4 pale", v: .97, a: 1.25, price: 110, d: "parte forte, entra prima in planata" },
  { id: "corsa", name: "Elica da corsa a passo lungo", v: 1.08, a: .85, price: 150, d: "la più veloce, ma parte piano" }];
const eliOf = B => { if (!B || BR.on) return null; liftOf(B); return B.eli || null; };
const eliTxt = E => { const p = x => (x > 1 ? "+" : "−") + Math.round(Math.abs(x - 1) * 100) + "%"; return "velocità " + p(E.v) + " · spunto " + p(E.a); };
// targhe (regole di Pietro): LV barche da diporto, RV spazzini (e mototopi da trasporto), VAI Finanza, VE taxi; numero fisso per barca
function targaOf(B){ const o = boatOpt(B); if (!o.targa){ let h = 7; const s = B.npc ? "npc" + NPC.boats.indexOf(B) + ((B.spec || {}).name || "") : boatKey(B), nm = (B.name || "") + " " + ((B.spec || {}).name || "") + " " + ((B.spec || {}).model || ""); for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0;
  o.targa = /vigili del fuoco/i.test(nm) ? "VF " + (1000 + h % 8999) : /finanza/i.test(nm) ? "VAI " + (100 + h % 900) : /taxi|vizianello/i.test(nm) ? "VE " + (1000 + h % 8999) : /spazzatura|mototopo/i.test(nm) ? "RV " + (10000 + h % 89999) : "LV " + (10000 + h % 89999); } return o.targa; }
const TARGA = { t: 0, rc: null };
const rcHits = (rc, m) => { const L = []; m.traverseVisible(o => { if (o.isMesh) L.push(o); }); return rc.intersectObjects(L, false); };   // solo le mesh: gli sprite vogliono la telecamera
function targaMake(B){
  const txt = targaOf(B), c = document.createElement("canvas"); c.width = 256; c.height = 64; const x = c.getContext("2d"); x.fillStyle = "#fbfbf7"; x.fillRect(0, 0, 256, 64); x.strokeStyle = "#16181a"; x.lineWidth = 4; x.strokeRect(3, 3, 250, 58);
  x.fillStyle = "#16181a"; x.font = "900 42px system-ui"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(txt, 128, 35, 234);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; const mat = new THREE.MeshLambertMaterial({ map: tex, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), geo = new THREE.PlaneGeometry(.62, .155), G = new THREE.Group(); G.name = "targa";
  // si appoggia allo scafo vero: raggi da fuori verso la barca, alla quota più alta in cui la fiancata è ancora larga
  const m = B.m, L = m.userData.len || B.L / BOAT_K, W = m.userData.beam || B.Bw / BOAT_K, rc = TARGA.rc || (TARGA.rc = new THREE.Raycaster()); B.g.updateWorldMatrix(true, true);
  const cast = (o, d) => { const a = m.localToWorld(o.clone()), b = m.localToWorld(o.clone().add(d)); rc.set(a, b.sub(a).normalize()); const h = rcHits(rc, m).find(i => i.face); if (!h) return null; const p = m.worldToLocal(h.point.clone()), q = m.worldToLocal(h.point.clone().add(h.face.normal.clone().transformDirection(h.object.matrixWorld))); const n = q.sub(p).normalize(); if (n.dot(d) > 0) n.negate(); return { p, n }; };
  const put = (o, d) => { const hs = []; for (let y = .16; y < 2.4; y += .05){ const h = cast(new THREE.Vector3(o.x, y, o.z), d); if (h && h.n.dot(d) < -.55) hs.push(Object.assign(h, { y, k: h.p.dot(d) })); } if (!hs.length) return;
    const k0 = Math.min(...hs.map(h => h.k)), ok = hs.filter(h => h.k < k0 + .1), top = ok[ok.length - 1].y, spo = h => { let s = 0; for (const o of hs) if (Math.abs(o.y - h.y) < .13) s = Math.max(s, o.p.clone().sub(h.p).dot(h.n)); return s; };   // quanto sporge lo scafo (bottazzi, spigoli) dal piano della targa
    ok.forEach(h => { h.s = spo(h); h.c = Math.abs(h.y - (top - .15)) + (h.s > .02 ? h.s * 8 : 0); }); const h = ok.reduce((a, b) => b.c < a.c ? b : a);
    const e = new THREE.Mesh(geo, mat); e.position.copy(h.p).addScaledVector(h.n, .015 + Math.min(.05, h.s)); const up = new THREE.Vector3(0, 1, 0), zz = h.n.clone(), xx = up.clone().cross(zz).normalize(); e.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(xx, zz.clone().cross(xx), zz)); G.add(e); };
  // sempre sui due fianchi, in alto, verso poppa: lo specchio si trova con un raggio da dietro (il motore non conta)
  let xs = 1e9; for (const y of [.35, .5, .65]) for (const z of [.3, -.3]){ const h = cast(new THREE.Vector3(-L - 1, y, W * z), new THREE.Vector3(1, 0, 0)); if (h) xs = Math.min(xs, h.p.x); } if (xs > 0) xs = -L * .45;
  [-1, 1].forEach(s => put(new THREE.Vector3(xs + Math.max(.6, L * .1), 0, s * (W + 1)), new THREE.Vector3(0, 0, -s)));
  m.add(G); return G; }
function targaTick(now){ if (NOST || now - TARGA.t < 400) return; TARGA.t = now; const k = gmM(S.lat); let one = false;
  for (const B of boats.concat(NPC.boats)){ if (!B.m || B.gond || B.gone || B.sink || B.placed === false || /polizia/i.test(B.name || (B.spec || {}).name || "")) continue; if (B !== S.boat && Math.hypot((B.lat - S.lat) * k.y, (B.lng - S.lng) * k.x) > 30) continue; const no = !!boatOpt(B).noTarga;
    if (B.tg && B.tg.parent === B.m){ B.tg.visible = !no; continue; } if (no || one) continue; one = true; try{ B.tg = targaMake(B); }catch(e){ console.warn("targa", e); B.tg = new THREE.Group(); B.m.add(B.tg); } } }
function bInfoOpen(){
  const B = S.boat; if (!B || NOST) return; S.cruise = null; S.camT = 0; fuelInit(B); const box = $("#shop"), body = $("#shopB"); $("#shopTabs").innerHTML = "";
  const paint = () => { if (S.boat !== B) return shopClose();
    const sp = B.spec || {}, D = B.dv || {}, key = boatKey(B), o = boatOpt(B), lit = boatLit(B), fuo = canMount(B), JL = liftOf(B), EL = eliOf(B), go = Math.abs(B.v) < 1.5, sn = D.snd || {};
    $("#shopT").textContent = (B.name || "Barca").replace(" (mio)", ""); $("#shopS").textContent = B.hullId ? "La tua barca" : B.cro ? "Tender del traghetto" : "Barca non tua";
    const vm = B.gond ? 8 : (B.vmax || 0) * 3.6 * (JL ? 1.1 : 1) * (EL ? EL.v : 1), row = (a, b) => `<div class="biR"><span>${a}</span><b>${b}</b></div>`;
    const sw = (k, t, s, on) => `<button class="biSw ${on ? "on" : ""}" data-sw="${k}" role="switch" aria-checked="${on}"><span><b>${t}</b><small>${s}</small></span><i></i></button>`;
    const loa = +sp.loa || (/MT 530/.test(B.name || "") ? 5.3 : /Elite 25/.test(sp.model || "") ? 7.6 : 0), dim = loa ? loa.toFixed(2).replace(".", ",") + (+sp.beam ? " × " + (+sp.beam).toFixed(2).replace(".", ",") : "") + " m" : "";
    const eng = [(sp.engBrand || B.engBrand || "").replace(" / Mariner", ""), sp.engModel || ""].filter(Boolean).join(" ");
    let h = `<div class="biG"><div><h4 class="shH">BARCA</h4>${row("Modello", esc2(sp.model || B.name || "—"))}${dim ? row("Misure", dim) : ""}${row("Scafo", Math.round(hullKg(B)) + " kg")}${B.gond ? "" : row("Targa", o.noTarga ? "tolta" : targaOf(B))}${row("Velocità massima", "~" + Math.round(vm) + " km/h")}</div>
      <div><h4 class="shH">MOTORE</h4>${B.gond ? row("Propulsione", "a remi") : B.noEng ? row("Motore", "nessuno") : row("Motore", esc2(eng || "di serie")) + row("Potenza", Math.round(D.hp) + " CV") + (sn.cyl ? row("Tipo", sn.cyl + " cilindri" + (sn.t ? ", " + sn.t + " tempi" : "")) : "") + row("Peso", Math.round(B.engKg || engKgOf(sp) || 0) ? Math.round(B.engKg || engKgOf(sp)) + " kg" : "—") + row(isDiesel(B) ? "Gasolio" : "Benzina", (B.fuel || 0).toFixed(1).replace(".", ",") + " / " + B.tank + " l")}</div></div>`;
    if (!B.gond) h += `<div class="biG">${sw("luci", "Luci di via", lit ? "accese" : "spente", lit)}${sw("targa", "Targhe", o.noTarga ? "tolte" : "montate", !o.noTarga)}</div>`;
    h += `<h4 class="shH">ACCESSORI</h4>`;
    if (B.gond || !fuo) h += `<p class="shNote">${B.gond ? "Sulla gondola non si montano accessori." : "Questa barca ha il motore interno: motori, power lift ed eliche del magazzino vanno solo sui fuoribordo."}</p>`;
    else { if (!go) h += `<p class="shMine">Fermati per montare o togliere gli accessori.</p>`;
      const it = (t, s, k, i, on, can) => `<div class="shRow"><div class="shN"><b>${esc2(t)}</b><small>${s}</small></div><button class="shBuy ${on ? "off" : ""}" data-a="${k}" data-i="${i}" ${go && (on || can) ? "" : "disabled"}>${on ? "Togli" : "Monta"}</button></div>`, dove = x => { const b = x.on && x.on !== key && boatByKey(x.on); return b ? " · ora sulla " + esc2((b.name || "barca").replace(" (mio)", "")) : ""; };
      if (B.jp0 && canLift(B)) h += it(B.jp0.name, "power lift di questa barca", "jp0", 0, JL === B.jp0, !JL);
      INV.lifts.forEach((L, i) => { const on = L.on === key; h += L.eli ? it(L.name, eliTxt(L) + dove(L), "l", i, on, canLift(B)) : it(L.name, "power lift fino a " + L.hpMax + " CV" + (liftFits(L, B) ? "" : " · troppo piccolo per questo motore") + dove(L), "l", i, on, canLift(B) && liftFits(L, B)); });
      INV.engs.forEach((E, i) => { if (E.inb) return; const on = E.on === key; h += it((E.brand || "").replace(" / Mariner", "") + " " + E.name, "motore · " + E.hp + " CV · " + E.kg + " kg" + dove(E), "e", i, on, true); });
      if (!INV.lifts.length && !INV.engs.some(E => !E.inb)) h += `<p class="shNote">Non hai ancora comprato accessori. Power lift ed eliche: Cantiere Biasin. Motori: Donà a Murano e Cantiere Selva.</p>`; }
    body.innerHTML = h;
    body.querySelectorAll("[data-sw]").forEach(b => b.onclick = () => { if (b.dataset.sw === "luci"){ o.luci = !boatLit(B); NAVL.t = 0; NAVL.any = true; } else { o.noTarga = !o.noTarga; TARGA.t = 0; } if (B.hullId) invSave(); if (navigator.vibrate) try{ navigator.vibrate(8); }catch(e){} paint(); });
    body.querySelectorAll("[data-a]").forEach(b => b.onclick = () => { if (S.boat !== B || Math.abs(B.v) >= 1.5) return paint(); const i = +b.dataset.i, off = b.classList.contains("off");
      if (b.dataset.a === "jp0"){ B.jpOff = off; LIFT_V++; }
      else if (b.dataset.a === "l"){ const L = INV.lifts[i]; if (off){ L.on = null; LIFT_V++; invSave(); } else mountLift(B, L); }
      else { const E = INV.engs[i]; if (off){ E.on = null; rebuildBoat(B); invSave(); saveGame(); } else mountEngine(B, E); seatMan(B); try{ SND.stop(); if (!B.noEng) SND.start(B).catch(() => {}); }catch(e){} }
      liftShow(); trimShow(); hint(off ? "Tolto: è nel magazzino" : "Montato", 1600); paint(); }); };
  paint(); box.style.display = "flex"; }
/* tocco su una barca: raggio dal dito contro il modello vero (la tua), riquadro sullo schermo un po' allargato (i taxi, che sono piccoli e si muovono) */
function tapBoat(e){ const B = S.boat; if (!B || !B.m) return false; const r = gunScreenRay(e.clientX / innerWidth, e.clientY / innerHeight); if (!r) return false; const rc = TARGA.rc || (TARGA.rc = new THREE.Raycaster()); B.g.updateWorldMatrix(true, true); rc.set(r.o, r.d); return rcHits(rc, B.m).length > 0; }
const TXV = [0, 1, 2, 3, 4, 5, 6, 7];
function boatRect(B){ const u = B.m && B.m.userData; if (!u) return null; B.g.updateWorldMatrix(true, true); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; const L = B.L / BOAT_K / 2, W = B.Bw / BOAT_K / 2, H = (u.hy || .8) * 2;
  for (const i of TXV){ const p = B.m.localToWorld(new THREE.Vector3(i & 1 ? L : -L, i & 2 ? H : 0, i & 4 ? W : -W)), v = new THREE.Vector4(p.x, p.y, p.z, 1).applyMatrix4(cam.projectionMatrix); if (v.w <= 0) return null; const x = (v.x / v.w + 1) / 2 * innerWidth, y = (1 - v.y / v.w) / 2 * innerHeight; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } return [x0, y0, x1, y1]; }
function tapTaxi(e){ const k = gmM(S.lat); let best = null, bd = 220; for (const B of NPC.boats){ if (!B.placed || B.sink || B.dead || B.gond || !/taxi|vizianello/i.test((B.spec && B.spec.name) || B.name || "") || B.g.visible === false) continue; const d = Math.hypot((B.lat - S.lat) * k.y, (B.lng - S.lng) * k.x); if (d >= bd) continue; const r = boatRect(B); if (!r) continue;
    const mx = Math.max(12, 24 - (r[2] - r[0]) / 2), my = Math.max(12, 24 - (r[3] - r[1]) / 2); if (e.clientX > r[0] - mx && e.clientX < r[2] + mx && e.clientY > r[1] - my && e.clientY < r[3] + my){ bd = d; best = B; } } return best; }
// true = il tocco era per una barca (niente sparo né pugno)
function tapWorld(e){ if (!e || NOST || MIS.on || CRO.on || S.car || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in) return false;
  if (S.boat){ if (S.boat.sink || !tapBoat(e)) return false; bInfoOpen(); return true; }
  const T = tapTaxi(e); if (!T) return false; txCall(T); return true; }
/* ---------- taxi (richiesta di Pietro): toccando un taxi si ferma, si avvicina e chiede dove andare ----------
   Barra di ricerca nel gioco (fermate ACTV, posti e civici di clickVenice, poi indirizzi in rete), prezzo detto prima, «Sì, andiamo» = teletrasporto. */
const TX = { st: null, B: null };
const txPrice = m => 10 + Math.round(12 * m / 1000);
function txFree(msg){ const B = TX.B; if (B){ B.resc = false; B.dec = 0; } TX.st = null; TX.B = null; TX.dest = null; const p = $("#txP"); if (p) p.classList.remove("on"); if (document.activeElement && document.activeElement.id === "txIn") document.activeElement.blur(); if (msg) hint(msg, 2600); }
function txCall(B){ if (TX.st || RESC.st){ if (TX.B === B && TX.st === "come") hint("Il taxi sta arrivando", 1600); return; } if (S.cl) return; S.cruise = null;
  const w = misNearWater(S); if (!w){ hint("Il taxi non arriva fin qui: avvicinati a un canale", 2600); return; }
  Object.assign(TX, { st: "come", B, w, t: performance.now(), best: 1e9, bestT: performance.now(), wt: performance.now() }); B.resc = true; B.v *= .3; B.vt = 0; try{ footTaxi(); }catch(e){} hint("Taxi! Si ferma e viene verso di te", 2600); }
function footTaxi(){ const c = SND.ensure(); if (!c || !SND.on) return; const o = c.createOscillator(), g = c.createGain(), t = c.currentTime; o.type = "square"; o.frequency.value = 330; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.05, t + .03); g.gain.setValueAtTime(.05, t + .28); g.gain.linearRampToValueAtTime(0, t + .34); o.connect(g); g.connect(SND.bus || c.destination); o.start(t); o.stop(t + .36); }   // colpo di tromba
function txTick(dt, now){ if (!TX.st) return; const B = TX.B; if (!B || !B.placed || B.sink || B.dead){ txFree("Il taxi non può più venire"); return; } if (S.boat || S.car || S.pass || RESC.st || MIS.on || PON.in || HOUSE.in || BIA.in || SHIP.in){ txFree(); return; }
  if (TX.st !== "come"){ B.v = 0; B.vt = 0; B.want = 0; return; }
  if (now - TX.t < 900){ B.vt = 0; B.want = 0; return; }   // prima si ferma
  if (now - TX.wt > 2500){ TX.wt = now; TX.w = misNearWater(S) || TX.w; }
  const r = rescSteer(B, S.swim ? S : TX.w, dt); B.want = r.want; B.vt = r.d < 12 ? 1.2 : Math.min(7, 1.5 + r.d / 6); if (r.d < TX.best - 2){ TX.best = r.d; TX.bestT = now; } const st = now - TX.bestT;
  if (r.d < 6 || (r.d < 60 && st > 5000)) txAsk(); else if (st > 18000) txFree("Il taxi non riesce a raggiungerti: spostati verso un canale più largo"); }
function txEl(){ let p = $("#txP"); if (p) return p; p = document.createElement("div"); p.id = "txP"; (document.querySelector(".gtvUI") || document.body).appendChild(p); ["pointerdown", "pointermove", "pointerup", "touchstart", "touchmove", "touchend", "wheel", "mousedown"].forEach(t => p.addEventListener(t, e => e.stopPropagation(), { passive: true }));
  p.addEventListener("click", e => { e.stopPropagation(); const b = e.target.closest("button"); if (!b) return; if (b.dataset.x) txFree("Il taxi riparte"); else if (b.dataset.i) txPick(TX.list[+b.dataset.i]); else if (b.dataset.b) txAsk(); else if (b.dataset.ok) txGo(); });
  p.addEventListener("submit", e => { e.preventDefault(); if (TX.list && TX.list[0]) txPick(TX.list[0]); }); return p; }
function txAsk(){ const p = txEl(); TX.st = "ask"; TX.B.v = 0; TX.list = [];
  p.innerHTML = `<div class="th"><i>TAXI</i><b>Dove devi andare?</b><button data-x="1" aria-label="Manda via il taxi">✕</button></div><form><input id="txIn" type="search" enterkeyhint="search" autocomplete="off" autocorrect="off" spellcheck="false" placeholder="Luogo, fermata o civico"></form><div class="tr"></div>`; p.classList.add("on");
  const i = $("#txIn"); let t = 0; i.addEventListener("input", () => { clearTimeout(t); const q = i.value.trim(); if (q.length < 2){ TX.seq = (TX.seq || 0) + 1; TX.list = []; p.querySelector(".tr").innerHTML = ""; return; } t = setTimeout(() => txSearch(q), 300); }); try{ i.focus(); }catch(e){} }
const txN = s => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
async function txSearch(q){ const my = TX.seq = (TX.seq || 0) + 1, out = [], n = txN(q), ws = n.split(" "), add = L => (L || []).forEach(r => { if (r && isFinite(r.lat) && isFinite(r.lng) && !out.some(o => Math.abs(o.lat - r.lat) < 3e-4 && Math.abs(o.lng - r.lng) < 3e-4 && txN(o.name) === txN(r.name))) out.push(r); }), show = busy => { if (my !== TX.seq || TX.st !== "ask") return; TX.list = out.slice(0, 8); $("#txP .tr").innerHTML = TX.list.length ? TX.list.map((r, i) => `<button data-i="${i}"><b>${esc2(String(r.name || q))}</b><small>${esc2(String((r.sub || "").split(" · ")[0]))}${r.sub ? " · " : ""}${fmtM(distTo(r))}</small></button>`).join("") : `<p>${busy ? "Cerco…" : "Nessun posto trovato: prova un altro nome"}</p>`; };
  add([{ name: "Casa", sub: HOME.via, lat: HOME.lat, lng: HOME.lng }, { name: "Darsena della Misericordia", sub: "Le barche", lat: START.lat, lng: START.lng }].filter(r => ws.every(w => txN(r.name).includes(w))));
  try{ add(await civicoSearch(q)); }catch(e){}
  if (PON.F){ const seen = new Set(); for (const id in PON.F){ const f = PON.F[id]; if (seen.has(f[0]) || !ws.every(w => txN(f[0]).includes(w))) continue; seen.add(f[0]); add([{ name: f[0], sub: "Fermata ACTV", lat: f[2], lng: f[3] }]); if (seen.size >= 3) break; } }
  try{ add(localSearch(q)); }catch(e){} show(true); if (my !== TX.seq) return; try{ add(await photon(q)); }catch(e){} show(false); }
function txPick(r){ if (!r) return; const i = $("#txIn"); if (i) i.blur(); TX.st = "price"; TX.dest = { lat: r.lat, lng: r.lng, name: r.name || "" }; TX.m = distTo(r); TX.price = txPrice(TX.m); const miss = TX.price - S.schei;
  $("#txP").innerHTML = `<div class="th"><i>TAXI</i><b>${esc2(TX.dest.name)}</b><button data-x="1" aria-label="Manda via il taxi">✕</button></div><p class="tp">Sono <b>${TX.price} schei</b> per ${fmtM(TX.m)}. Ti va bene?</p>${miss > 0 ? `<p class="tm">Hai ${S.schei} schei: te ne mancano ${miss}.</p>` : ""}<div class="tb2"><button data-b="1">Cambia posto</button><button data-ok="1" class="ok" ${miss > 0 ? "disabled" : ""}>Sì, andiamo</button></div>`; }
function txGo(){ if (TX.st !== "price" || S.schei < TX.price) return; const d = TX.dest; addSchei(-TX.price); txFree();
  ponStop(); S.lat = d.lat; S.lng = d.lng; ponCam(); PON.in = true; PON.trip = { p: d, t: performance.now() }; WATER.lat = 1e3; WATER.tried = false; RLAST = null; try{ map.jumpTo({ center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw }); }catch(e){}
  ponFade("TAXI", "#ffc400", "Ti porto a", d.name); }
// posto libero a terra più vicino al punto
function landNear(p){ for (let r = 0; r <= 90; r += r < 20 ? 1 : 2.5) for (let a = 0; a < 360; a += r ? Math.max(6, 90 / r) : 360){ const q = gmOff(p, a, r); if (bits(q) === null || !landOk(q) || inWater(q) || blockedAt(q, 0) || ![0, 90, 180, 270].every(b => landOk(gmOff(q, b, .5)))) continue; return { lat: q.lat, lng: q.lng, h: r > 1 ? (a + 180) % 360 : S.yaw }; } return null; }
/* ---------- Lancio col paracadute, solo in Battle Royale (come Fortnite; richiesta di Pietro: il gioco normale comincia sul traghetto, `CRO`) ----------
   «Gioca»: il personaggio parte a `SKY.H0` m sopra la sua barca (`brLaunch`; atterrando entro 60 m ci sale da solo) in caduta libera, a pancia in giù;
   levetta = planare nella direzione voluta (relativa alla visuale), avanti tutta = picchiata più veloce. A `SKY.OPEN` m dal suolo (200) si apre da solo
   il paracadute (vela a cassoni a strisce): scende piano e plana, la levetta lo guida. Atterra sul primo piano che trova (strada, tetto, ponte) o in acqua (a nuoto).
   Disegno: la mappa si vede dalla quota vera (telecamera di MapLibre in alto, `skyCam`); il personaggio e la vela stanno in una scena a parte (`SKY.scene`)
   disegnata sopra con una telecamera che guarda dallo stesso punto, perché a quelle quote il piano vicino di MapLibre (~1/50 della distanza) taglierebbe il personaggio. */
const SKY = { on: false, done: false, H0: 900, OPEN: 200, alt: 0, vz: 0, v: 0, chute: 0, open: false, scene: null, cam: null, canopy: null,
  C: { lat: 45.43805, lng: 12.33586 }, F: 60 };
function skyCanopy(){
  const G = new THREE.Group(), cols = [0xe8721c, 0xf4f1e8, 0xc8201e, 0xf4f1e8, 0xe2b23a, 0xf4f1e8, 0xe8721c];
  const R = 4.2, span = 7, n = cols.length, th = 1.35;   // vela ad arco: 7 m di apertura, cassoni a strisce dei colori di Venezia
  cols.forEach((c, i) => { const g = new THREE.CylinderGeometry(R, R, span / n, 18, 1, true, -th / 2, th); g.rotateZ(Math.PI / 2); g.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: c, side: THREE.DoubleSide })); m.position.x = -span / 2 + (i + .5) * span / n; G.add(m); });
  // la vela (arco attorno all'asse x, colmo in alto) sta a 0 di quota: il centro dell'arco è R più sotto
  G.children.forEach(m => { m.position.y = -R; m.scale.z = .45; });   // profilo ribassato (corda ~3 m)
  const pts = []; for (let i = 0; i <= 6; i++){ const x = -span / 2 + i * span / 6, y = -R + R * Math.cos(th / 2) * .98; [-1, 1].forEach(s => { pts.push(new THREE.Vector3(x, y - .02, s * .55)); pts.push(new THREE.Vector3(x * .08, -3.6, s * .12)); }); }
  const lines = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0x2a2a2a, transparent: true, opacity: .7 }));
  G.add(lines);
  return G; }
function skyInit(){
  if (SKY.scene) return; SKY.scene = new THREE.Scene(); SKY.scene.add(new THREE.HemisphereLight(0xffffff, 0x7a8a96, 2.2)); const d = new THREE.DirectionalLight(0xfff4e0, 1.6); d.position.set(-30, 60, 40); SKY.scene.add(d);
  SKY.cam = new THREE.PerspectiveCamera(SKY.F, 1, .05, 200); SKY.canopy = skyCanopy(); SKY.canopy.rotation.order = "YXZ"; SKY.canopy.visible = false; SKY.scene.add(SKY.canopy);
  const el = document.createElement("div"); el.id = "skyAlt"; if (BR.on) el.style.top = "calc(84px + var(--safe-t, 0px))"; (document.querySelector(".gtvUI") || document.body).appendChild(el); }
function skyStart(at){
  try{ skyInit(); }catch(e){ console.warn("lancio", e); return; }
  const a = Math.random() * 360, r = Math.random() * 120, p = at || gmOff(SKY.C, a, r);
  S.lat = p.lat; S.lng = p.lng; S.hdg = S.yaw = 140; S.fl = 0; S.y = S.vy = 0; S.v = 0; S.cruise = null; S.swim = false; S.cl = null; S.camT = 0;
  if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; S.cam.z = 0; }
  SKY.on = true; SKY.alt = SKY.H0; SKY.vz = 40; SKY.v = 0; SKY.chute = 0; SKY.open = false; SKY.scene.add(man); man.position.set(0, 0, 0); blob.visible = false;
  WATER.lat = 1e3; WATER.tried = false; document.documentElement.classList.add("gtvSky");
  try{ map.jumpTo({ center: [S.lng, S.lat], zoom: 14, pitch: 40, bearing: S.yaw }); }catch(e){}
  hint(at ? "Caduta libera: la tua barca è proprio qui sotto, levetta per planare" : "Caduta libera sopra Venezia: levetta per planare dove vuoi atterrare, avanti tutta per scendere più svelto", 4200);
}
function skyLand(f){
  SKY.on = false; SKY.done = true; scene.add(man); man.position.set(0, 0, 0); man.scale.setScalar(MAN_K); blob.visible = true;
  model.rotation.x = 0; model.position.set(0, 0, 0); SKY.canopy.visible = false; $("#skyAlt").style.display = "";
  document.documentElement.classList.remove("gtvSky");
  S.fl = f; S.y = S.vy = 0; S.v = Math.min(SKY.v, 3); S.camE = f; S.chMode = null; S.tpA = -2; SKY.v = 0;
  try{ rig.landed(); }catch(e){} MIS.bootT = performance.now();
  if (navigator.vibrate) try{ navigator.vibrate(25); }catch(e){}
  if (BR.on && brLanded()) return;
  hint(inWater(S) ? "Atterrato in acqua: nuota fino alla riva o a una barca" : "Atterrato a Venezia. Buon divertimento!", 2600);
}
// fisica del lancio: caduta libera (planata fino a 24 m/s, 40-62 m/s in giù), poi paracadute (7 m/s in giù, 4-11 m/s avanti)
function skyTick(dt, ix, iy){
  const mag = Math.min(1, Math.hypot(ix || 0, iy || 0)), want = mag > .12 ? (S.yaw + Math.atan2(ix, iy) * 180 / Math.PI + 360) % 360 : S.hdg;
  if (!SKY.open && SKY.alt <= SKY.OPEN){ SKY.open = true; SKY.canopy.visible = true; hint("Paracadute aperto: guidalo con la levetta", 2600); if (navigator.vibrate) try{ navigator.vibrate([15, 40, 15]); }catch(e){} }
  if (SKY.open) SKY.chute = Math.min(1, SKY.chute + dt / .9);
  const turn = (SKY.open ? 95 : 170) * dt; if (mag > .12) S.hdg = (S.hdg + Math.max(-turn, Math.min(turn, angDiff(S.hdg, want))) + 360) % 360;
  const fwd = mag > .12 ? Math.max(0, Math.cos(angDiff(S.hdg, want) * Math.PI / 180)) * mag : 0;
  const vzT = SKY.open ? 7 - 1.5 * fwd : 40 + 22 * Math.max(0, iy || 0) * (mag > .12 ? 1 : 0), vT = SKY.open ? 4 + 7 * fwd : 24 * fwd;
  SKY.vz += (vzT - SKY.vz) * Math.min(1, dt * (SKY.open ? 1.6 : .9)); SKY.v += (vT - SKY.v) * Math.min(1, dt * (SKY.open ? 1.2 : 1.6));
  if (SKY.v > .01){ const q = gmOff(S, S.hdg, SKY.v * dt); S.lat = q.lat; S.lng = q.lng; }
  SKY.alt -= SKY.vz * dt;
  // a terra: il piano più alto sotto i piedi (tetti e ponti compresi); tessera non pronta = suolo
  if (SKY.alt < 80){ let f = 0; try{ const g = floorAt(S, SKY.alt); if (g !== undefined) f = g; }catch(e){} if (SKY.alt <= f + .02){ skyLand(f); return; } }
  else if (SKY.alt <= 0){ skyLand(0); return; }
  // posa: in caduta libera a pancia in giù (corpo orizzontale centrato), col paracadute appeso in verticale sotto la vela
  const k = SKY.chute, a = (1 - k) * 1.45 - .18 * fwd * (1 - k), cy = .9;
  model.rotation.x = a; model.position.set(0, (1 - k) * (1 - cy * Math.cos(a)), (1 - k) * -cy * Math.sin(a));
  man.rotation.set(0, Math.PI - S.hdg * Math.PI / 180, 0); man.position.set(0, 0, 0);
  if (SKY.canopy.visible){ const s = .25 + .75 * Math.min(1, k * 1.2); SKY.canopy.scale.set(s, s, s); SKY.canopy.position.set(0, 1.25 + 3.6 * s + .2, 0);
    SKY.canopy.rotation.set(-.08 * (1 + fwd), Math.PI - S.hdg * Math.PI / 180, Math.max(-.35, Math.min(.35, -(S.turn || 0) * .004))); }
  const el = $("#skyAlt"); if (el){ el.style.display = "block"; const t = Math.max(0, Math.round(SKY.alt)) + " m"; if (el.textContent !== t) el.textContent = t; }
}
// telecamera del lancio: dietro e sopra il personaggio, guarda in giù (55° in caduta libera, 30° col paracadute); la mappa dalla quota vera
function skyCam(){
  const d2r = Math.PI / 180, H = map.transform.height || innerHeight, W = map.transform.width || innerWidth, cl = Math.cos(S.lat * d2r), k = SKY.chute;
  const dl = (55 - 25 * k) * d2r, Dist = 7 + 5 * k, tgtY = MAN_K * (1 + 1.6 * k), F = SKY.F;
  if (Math.abs((S.chF || 0) - F) > .05){ S.chF = F; try{ const tr = map.transform; tr._fov = F * d2r; tr._calcMatrices(); }catch(e){} }
  const hc = SKY.alt + tgtY + Dist * Math.sin(dl), back = Dist * Math.cos(dl), Dc = hc / Math.sin(dl);
  const cpos = gmOff(S, (S.yaw + 180) % 360, back), ctr = gmOff(cpos, S.yaw, hc / Math.tan(dl));
  const z = Math.min(24, Math.log2(H / 2 / (Math.tan(F / 2 * d2r) * Dc) * 40075016.7 * cl / 512));
  // la stessa telecamera nella scena del personaggio (origine = il personaggio a terra di quota)
  const C = SKY.cam, dir = new THREE.Vector3(Math.cos(dl) * Math.sin(S.yaw * d2r), -Math.sin(dl), -Math.cos(dl) * Math.cos(S.yaw * d2r));
  C.fov = F; C.aspect = W / H; C.updateProjectionMatrix(); C.position.set(0, tgtY, 0).addScaledVector(dir, -Dist); C.lookAt(0, tgtY, 0);
  return { center: [ctr.lng, ctr.lat], bearing: S.yaw, pitch: 90 - dl / d2r, zoom: z };
}
/* ---------- Inizio della partita sul traghetto (richiesta di Pietro; il paracadute resta solo in Battle Royale) ----------
   Il traghetto (`NAVE2` di app.js) parte all'altezza di Sant'Elena e va da solo alla Marittima, sempre per la stessa rotta, già calcolata
   e salvata in gtvenice/inizio.json (`p`: lat, lng, rotta, secondi; `tappe`: nomi dei posti; `tetto`: altezze del tetto del modello, celle di 1 m):
   in gioco si interpola tra due punti e basta. Il personaggio cammina sul tetto (coordinate della nave, x verso prua, z verso dritta) e la nave se lo porta dietro.
   «Scendi dalla nave» (`#bBoard`, sempre attivo): sali sul tender (Cofano MT appeso alla gru di dritta), la gru lo cala in acqua e lo guidi da lì.
   La nave prosegue da sola e si ormeggia al suo posto; dopo, si sale dalla passerella come prima. */
const CRO = { D: null, H: null, on: false, done: false, mv: false, t: 0, i: 0, lat: 0, lng: 0, h: 0, v: 0, L: null, low: 0, B: null, g: null,
  T0: 145.7, K: 2, X: 40, Z: 20, Y: 27.2, START: [60, 4], VY: 10 };   // T0 = si parte a Sant'Elena (secondi della rotta salvata), K = la nave va al doppio della velocità registrata; gru: x del tender, z fuori bordo, altezza da appeso; partenza sul tetto; m/s della calata
async function croLoad(){
  try{ const D = await (await fetch("gtvenice/inizio.json?v=1")).json(), b = atob(D.tetto.b); CRO.H = Uint8Array.from(b, c => c.charCodeAt(0)); CRO.D = D; croAt(CRO.T0); }catch(e){ console.warn("inizio sul traghetto", e); return; }
  try{ CRO.tpl = boatModel(CRO_SPEC); }catch(e){ console.warn("tender", e); }
  // il modello della nave (2 MB) si carica adesso, non a gioco iniziato
  const t0 = performance.now(); while (performance.now() - t0 < 12000 && typeof NAVE2 !== "undefined" && !NAVE2.g){ try{ nave2Tick(); }catch(e){} await new Promise(r => setTimeout(r, 200)); }
}
// dov'è la nave al secondo t
function croAt(t){
  const P = CRO.D.p, n = P.length; let i = CRO.i; if (P[i][3] > t) i = 0; while (i < n - 2 && P[i + 1][3] <= t) i++; CRO.i = i;
  const a = P[i], b = P[i + 1], f = Math.max(0, Math.min(1, (t - a[3]) / Math.max(.01, b[3] - a[3])));
  CRO.lat = a[0] + (b[0] - a[0]) * f; CRO.lng = a[1] + (b[1] - a[1]) * f; CRO.h = (a[2] + angDiff(a[2], b[2]) * f + 360) % 360;
  CRO.v = t >= P[n - 1][3] ? 0 : distOf({ lat: a[0], lng: a[1] }, { lat: b[0], lng: b[1] }) / Math.max(.01, b[3] - a[3]) * CRO.K;
}
function croLocal(p){ const k = gmM(CRO.lat), e = (p.lng - CRO.lng) * k.x, n = (p.lat - CRO.lat) * k.y, r = CRO.h * Math.PI / 180;
  return { x: e * Math.sin(r) + n * Math.cos(r), z: e * Math.cos(r) - n * Math.sin(r) }; }
const croWorld = (x, z) => gmOff(gmOff(CRO, CRO.h, x), CRO.h + 90, z);
// altezza del tetto in un punto (null = fuori: bordo, fumaiolo, ponti più bassi)
function croTop(p){ const L = croLocal(p), T = CRO.D.tetto, i = Math.floor(L.x - T.x), j = Math.floor(L.z - T.z); if (i < 0 || j < 0 || i >= T.w || j >= T.d) return null;
  if (Math.abs(L.x - CRO.X) < 3 && L.z > 12.3) return null;   // piede della gru
  const v = CRO.H[j * T.w + i]; return v ? 25 + (v - 1) / 20 : null; }
// gru del tender: due bracci sul bordo di dritta coi cavi (coordinate della nave)
function croCrane(){
  const G = new THREE.Group(), W = new THREE.MeshLambertMaterial({ color: 0xf2f2ee }), O = new THREE.MeshLambertMaterial({ color: 0xe8721c }), D = new THREE.MeshLambertMaterial({ color: 0x2b2f33 });
  const box = (x, y, z, w, h, d, m, rx) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); if (rx) o.rotation.x = rx; G.add(o); };
  [-1.35, 1.35].forEach(dx => { const x = CRO.X + dx;
    box(x, 26.6, 13.8, .8, .6, 1.6, D); box(x, 28.6, 13.9, .42, 4, .5, W); box(x, 30.7, 17, .36, .42, 6.9, O); box(x, 29.6, 15.2, .2, .24, 3, W, -.75); box(x, 30.35, CRO.Z, .3, .3, .3, D); });
  box(CRO.X, 30.7, 14, 2.7, .22, .22, W); box(CRO.X, 27, 13.6, 1.3, 1, .9, D);   // traversa e verricello
  const g = bake(G); g.name = "gru-tender"; CRO.cab = [-1.35, 1.35].map(dx => { const c = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 1, 5), D); c.position.set(CRO.X + dx, 30.2, CRO.Z); g.add(c); return c; });
  return g;
}
const CRO_SPEC = { noAvatar: true, name: "Cofano MT 530", bbCat: "Cofani", bbBrand: "Mardegan / Cantiere MT", model: "Cofano MT 530", colorHull: "#ffffff", colorStripe: "#e8721c", colorDeck: "#c89b62",
  engType: "Fuoribordo", engBrand: "Yamaha", engModel: "F40/70", hp: 70, parts: { deck: true, pl: true, ws: false }, liftType: "Bob's Machine" };   // 40 sbloccato a 70 CV, col suo power lift (`jp0`)
const CRO_LIFT = { name: "Bob's Machine Action Jack", hpMax: 350, kg: 13 };
function croStart(){
  if (!CRO.D || !CRO.tpl || CRO.on) return false;
  CRO.t = CRO.T0; CRO.i = 0; croAt(CRO.t);
  const w = croWorld(CRO.X, CRO.Z), B = CRO.B = addBoat(CRO_SPEC, w, CRO.h, w, { noSave: true, cro: true, croL: true, croY: CRO.Y, tplCro: CRO.tpl, jp0: CRO_LIFT }); if (!B) return false;
  CRO.on = CRO.mv = true; CRO.low = 0; CRO.g = croCrane(); scene.add(CRO.g);
  const p = croWorld(...CRO.START); S.lat = p.lat; S.lng = p.lng; S.hdg = S.yaw = CRO.h; S.fl = croTop(p) ?? 29.2; S.y = S.vy = 0; S.v = 0; S.cruise = null; S.swim = false; S.cl = null; S.camT = 0; S.camE = S.fl; S.tpA = -2; S.chMode = null;
  S.cam = { lat: S.lat, lng: S.lng, z: 0 }; WATER.lat = 1e3; WATER.tried = false; RLAST = null;
  try{ map.jumpTo({ center: [S.lng, S.lat], zoom: 16, pitch: 80, bearing: S.yaw }); }catch(e){}
  if (!CRO.el){ const el = CRO.el = document.createElement("div"); el.id = "croInfo"; el.innerHTML = "<b></b><i></i>"; (document.querySelector(".gtvUI") || document.body).appendChild(el); }
  boardShown = ""; croTick(0); return true;
}
// cala il tender: ti siedi alla manetta e la gru vi porta in acqua
function croDown(){
  if (!CRO.on || CRO.low || !CRO.B) return; const B = CRO.B; CRO.low = 1; GUN.adsOn = false; S.cruise = null; S.cl = null; S.y = S.vy = 0; S.v = 0; S.fl = 0; S.swim = false;
  S.boat = B; S.myBoat = boats.indexOf(B); S.myKey = boatKey(B); S.hdg = S.yaw = B.h; S.chMode = null; seatMan(B); document.documentElement.classList.add("gtvBoat"); trimShow();
  if (S.cam){ S.cam.lat = B.lat; S.cam.lng = B.lng; } boardShown = ""; if (navigator.vibrate) try{ navigator.vibrate([20, 60, 20]); }catch(e){}
  hint("Tender in calata…", 2600);
}
// il tender tocca l'acqua: si stacca dalla gru e da qui lo guidi tu
function croSplash(){
  const B = CRO.B; B.croL = false; B.croY = 0; B.v = Math.min(CRO.v, B.vmax * .9); B.planed = B.v > Math.min(B.vmax, 16) * .52; B.home = { lat: B.lat, lng: B.lng }; CRO.on = false; CRO.done = true; CRO.low = 0; CRO.el.style.display = "none";
  try{ SND.start(B).catch(() => {}); }catch(e){} radioBoard(true); MIS.bootT = performance.now(); boardShown = ""; WATER.lat = 1e3; WATER.tried = false;
  hint("Il tender è tuo: Cofano MT 40/70 col power lift. Toccalo per vedere barca, luci e accessori", 4200);
}
// via dalla nave senza tender (tasto DARSENA, casa): il tender sparisce
function croLeave(){ if (!CRO.on) return; if (CRO.low){ document.documentElement.classList.remove("gtvBoat"); seatMan(null); S.boat = null; CRO.low = 0; }
  CRO.on = false; CRO.done = true; CRO.el.style.display = "none"; S.fl = S.camE = 0; S.chMode = null; MIS.bootT = performance.now(); boardShown = "nave";
  const B = CRO.B; CRO.B = null; if (B){ WGRP.remove(B.g); const i = boats.indexOf(B); if (i >= 0) boats.splice(i, 1); } }
function croTick(dt){
  if (!CRO.D || !CRO.g) return;
  // chi è a bordo si muove con la nave (posizione, visuale e telecamera)
  const ride = CRO.on && !CRO.low, L = ride ? croLocal(S) : null, C = ride && S.cam ? croLocal(S.cam) : null, h0 = CRO.h, B = CRO.B;
  if (CRO.mv){ CRO.t += dt * CRO.K; croAt(CRO.t); if (CRO.t >= CRO.D.p[CRO.D.p.length - 1][3]){ CRO.mv = false; if (CRO.on) hint("Stazione Marittima, ultima fermata: scendi col tender", 5000); } }
  if (ride){ const p = croWorld(L.x, L.z), dh = angDiff(h0, CRO.h); S.lat = p.lat; S.lng = p.lng; S.hdg = (S.hdg + dh + 360) % 360; S.yaw = (S.yaw + dh + 360) % 360; if (C){ const c = croWorld(C.x, C.z); S.cam.lat = c.lat; S.cam.lng = c.lng; } }
  // tender appeso o in calata
  if (B && B.croL){ if (CRO.low) B.croY = Math.max(0, B.croY - CRO.VY * Math.min(1, .25 + (CRO.Y - B.croY) / 6, .3 + B.croY / 4) * dt);
    const w = croWorld(CRO.X, CRO.Z); B.lat = w.lat; B.lng = w.lng; B.h = CRO.h;
    if (CRO.low){ S.lat = B.lat; S.lng = B.lng; S.hdg = S.yaw = B.h; if (S.cam){ S.cam.lat = B.lat; S.cam.lng = B.lng; } if (B.croY < .05) croSplash(); } }
  // la nave non passa sopra al tender o a chi nuota: li sposta di lato
  if (CRO.mv && !CRO.on && !S.pass){ const q = S.boat || (S.swim ? S : null); if (q){ const l = croLocal(q), W = 16 + (S.boat ? S.boat.Bw / 2 + .3 : .5); if (Math.abs(l.x) < 111 && Math.abs(l.z) < W){ const p = croWorld(l.x, (l.z < 0 ? -1 : 1) * W); q.lat = p.lat; q.lng = p.lng; } } }
  // disegno: modello della nave (livello di Naviga), sua sagoma solida, gru e cavi
  try{ const N = NAVE2.g; if (N){ N.position.set(vdE(CRO.lng), 0, -vdN(CRO.lat)); N.rotation.y = (90 - CRO.h) * Math.PI / 180; } }catch(e){}
  for (const s of SLABS) if (s.nave2){ s.lat = CRO.lat; s.lng = CRO.lng; s.out = CRO.h; }
  const k = gmM(S.lat), e = (CRO.lng - S.lng) * k.x, n = (CRO.lat - S.lat) * k.y; CRO.g.visible = Math.hypot(e, n) < 900 && !SHIP.in;
  if (CRO.g.visible){ CRO.g.position.set(e, 0, -n); CRO.g.rotation.y = (90 - CRO.h) * Math.PI / 180; const y = B && B.croL ? B.croY + .5 : Math.min(29, (CRO.cy = (CRO.cy ?? 1) + dt * 3)), l = 30.2 - y; CRO.cab.forEach(c => { c.scale.y = l; c.position.y = 30.2 - l / 2; }); }
  if (CRO.on && performance.now() - (CRO.uiT || 0) > 500){ CRO.uiT = performance.now(); const T = CRO.D.tappe, a = T.filter(x => x[0] <= CRO.t + .1).pop() || T[0], m = Math.ceil((CRO.D.p[CRO.D.p.length - 1][3] - CRO.t) / 60 / CRO.K);
    CRO.el.style.display = CRO.low ? "none" : "block"; CRO.el.children[0].textContent = a[1]; CRO.el.children[1].textContent = CRO.mv ? "Marittima tra " + m + " min" : "Ultima fermata"; }
}
/* ---------- Traghetto ormeggiato alla Stazione Marittima, vicino alla nave da crociera (modello «Viking Line M/S Viking Grace (2013)»
   di FHA_studios, Sketchfab, CC BY 4.0: la fonte va mostrata; scritte e logo della compagnia nascosti) ----------
   Fuori: app.js (`NAVE2`, navi/traghetto.glb, 218 × 31,5 m). Qui gli interni, come la casa: dalla passerella sulla banchina «Sali sul traghetto»,
   dentro si cammina su un ponte alla volta (visuale dall'alto come la casa), negli atri dei due vani ascensori e scale (`SHIP.cores`) «Ascensore» sceglie il ponte,
   «Scendi a terra» dalla porta del ponte 7 (quella della passerella).
   Coordinate locali: origine al centro della nave, +x verso prua (rotta SHIP.h), +z verso dritta (verso il bacino); la banchina è a sinistra (z < 0).
   Ogni ponte si costruisce la prima volta che ci arrivi (`shipDeck`), fuso con `bake`; muri `walls` (segmenti) e solidi `solid` (riquadri) come la casa. */
const SHIP = { in: false, di: 1, C: { lat: 45.437795, lng: 12.31046 }, h: 30.9, W: 15.4, cores: [-48, 46], door: 20,
  decks: [ { n: 3, name: "Garage", x0: -106, x1: 100, H: 4.6 },
    { n: 7, name: "Reception e negozi", x0: -100, x1: 97, H: 3 },
    { n: 8, name: "Ristoranti e bar", x0: -97, x1: 94, H: 3 },
    { n: 9, name: "Cabine", x0: -96, x1: 90, H: 2.6 },
    { n: 11, name: "Ponte esterno e plancia", x0: -100, x1: 88, H: 2.8, open: true } ],
  g: {}, staff: [] };
function shipLocal(p){ const k = gmM(SHIP.C.lat), e = (p.lng - SHIP.C.lng) * k.x, n = (p.lat - SHIP.C.lat) * k.y, h = SHIP.h * Math.PI / 180;
  return { x: e * Math.sin(h) + n * Math.cos(h), z: e * Math.cos(h) - n * Math.sin(h) }; }
const shipWorld = (x, z) => gmOff(gmOff(SHIP.C, SHIP.h, x), SHIP.h + 90, z);
// mezza larghezza interna dello scafo a questa x: poppa quasi dritta, prua che si stringe
function shipHW(x, D){ const W = SHIP.W; if (x < D.x0 || x > D.x1) return 0; if (x < D.x0 + 4) return W - (D.x0 + 4 - x) * .7;
  if (x <= 36) return W; const t = (x - 36) / (D.x1 - 36); return W * Math.pow(Math.max(0, 1 - t * t), .62); }
function shipBlocked(p){ const D = SHIP.decks[SHIP.di], { x, z } = shipLocal(p), r = .28, G = SHIP.g[SHIP.di];
  if (x < D.x0 + r || x > D.x1 - r || Math.abs(z) > shipHW(x, D) - r) return true; if (!G) return false;
  for (const [x0, z0, x1, z1] of G.walls){ if (x < Math.min(x0, x1) - .5 || x > Math.max(x0, x1) + .5 || z < Math.min(z0, z1) - .5 || z > Math.max(z0, z1) + .5) continue;
    const dx = x1 - x0, dz = z1 - z0, L = dx * dx + dz * dz || 1e-9, t = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / L));
    if (Math.hypot(x - (x0 + t * dx), z - (z0 + t * dz)) < r + .07) return true; }
  for (const [a, b, c, d] of G.solid) if (x > a - .2 && x < c + .2 && z > b - .2 && z < d + .2) return true;
  return false; }
function shipTex(kind){
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"); let s = kind.length * 7919 + 31; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  if (kind === "garage"){ x.fillStyle = "#5d6266"; x.fillRect(0, 0, 256, 256);   // lamiera mandorlata grigia
    for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++){ x.fillStyle = (i + j) % 2 ? "#6c7175" : "#53585c"; x.save(); x.translate(i * 16 + 8, j * 16 + 8); x.rotate((i + j) % 2 ? .6 : -.6); x.fillRect(-5, -1.5, 10, 3); x.restore(); }
    for (let i = 0; i < 300; i++){ x.fillStyle = `rgba(20,20,20,${r() * .12})`; x.fillRect(r() * 256, r() * 256, 6 + r() * 30, 3 + r() * 10); } }
  else if (kind === "blu"){ x.fillStyle = "#1d2f52"; x.fillRect(0, 0, 256, 256);   // moquette blu a onde
    x.strokeStyle = "rgba(120,170,220,.35)"; x.lineWidth = 3; for (let y = 16; y < 256; y += 32){ x.beginPath(); for (let i = 0; i <= 256; i += 8) x.lineTo(i, y + Math.sin(i / 20) * 6); x.stroke(); }
    for (let i = 0; i < 900; i++){ x.fillStyle = `rgba(255,255,255,${r() * .05})`; x.fillRect(r() * 256, r() * 256, 2, 2); } }
  else if (kind === "rossa"){ x.fillStyle = "#7a1f28"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "#c79b4e"; x.lineWidth = 4; x.strokeRect(10, 10, 236, 236);
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++){ x.fillStyle = "#5e1720"; x.beginPath(); x.arc(32 + i * 64, 32 + j * 64, 14, 0, 7); x.fill(); } }
  else if (kind === "beige"){ x.fillStyle = "#b9a888"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 2500; i++){ const v = 150 + r() * 60; x.fillStyle = `rgba(${v},${v - 14},${v - 40},.35)`; x.fillRect(r() * 256, r() * 256, 2, 2); } }
  else if (kind === "marmo"){ x.fillStyle = "#ece8e1"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "rgba(140,130,120,.35)"; x.lineWidth = 1.2;
    for (let i = 0; i < 14; i++){ x.beginPath(); let px = r() * 256, py = r() * 256; x.moveTo(px, py); for (let k = 0; k < 8; k++){ px += (r() - .5) * 60; py += (r() - .3) * 40; x.lineTo(px, py); } x.stroke(); }
    x.strokeStyle = "rgba(90,80,70,.4)"; x.lineWidth = 2; x.strokeRect(1, 1, 254, 254); }
  else if (kind === "teak"){ for (let y = 0; y < 256; y += 16){ x.fillStyle = `hsl(${28 + r() * 6} ${40 + r() * 10}% ${48 + r() * 8}%)`; x.fillRect(0, y, 256, 14); x.fillStyle = "#2b2016"; x.fillRect(0, y + 14, 256, 2);
      const j = r() * 256; x.fillRect(j, y, 2, 14); } }
  else if (kind === "legno"){ for (let y = 0; y < 256; y += 32) for (let i = -1; i < 3; i++){ const xx = i * 128 + (y / 32 % 2) * 64; x.fillStyle = `hsl(${24 + r() * 6} ${38 + r() * 12}% ${30 + r() * 8}%)`; x.fillRect(xx, y, 127, 31); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
function shipLabel(txt, sub, bg, fg){ const c = document.createElement("canvas"); c.width = 512; c.height = 128; const x = c.getContext("2d");
  x.fillStyle = bg || "#0e2a4a"; x.fillRect(0, 0, 512, 128); x.fillStyle = fg || "#fff"; x.textAlign = "center"; x.font = "900 54px system-ui"; x.fillText(txt, 256, sub ? 66 : 84);
  if (sub){ x.font = "600 28px system-ui"; x.fillText(sub, 256, 108); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function shipDeck(di){
  const D = SHIP.decks[di], G = new THREE.Group(), walls = [], solid = [], H = D.H, MC = {};
  const cm = c => MC[c] || (MC[c] = new THREE.MeshLambertMaterial({ color: c }));
  const T = {}, M = k => new THREE.MeshLambertMaterial({ map: T[k] || (T[k] = ["parquet", "piastrelle"].includes(k) ? houseTex(k) : shipTex(k)) });
  const lobby = (x0, x1) => SHIP.cores.some(cx => x1 > cx - 8 && x0 < cx + 8), door7 = (x0, z0, x1, z1) => di === 1 && x1 > SHIP.door - 5 && x0 < SHIP.door + 5 && z0 < -9;
  const free = (x0, z0, x1, z1) => !lobby(x0, x1) && !door7(x0, z0, x1, z1) && Math.max(Math.abs(z0), Math.abs(z1)) < Math.min(shipHW(x0, D), shipHW(x1, D)) - .35 && x0 > D.x0 + .5 && x1 < D.x1 - .5;
  const box = (x0, z0, x1, z1, y0, h, mat, sol) => { const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, h, z1 - z0), typeof mat === "number" ? cm(mat) : mat);
    m.position.set((x0 + x1) / 2, y0 + h / 2, (z0 + z1) / 2); G.add(m); if (sol) solid.push([Math.min(x0, x1), Math.min(z0, z1), Math.max(x0, x1), Math.max(z0, z1)]); return m; };
  const cyl = (x, z, r, y0, h, col, seg = 12, sol) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), typeof col === "number" ? cm(col) : col); m.position.set(x, y0 + h / 2, z); G.add(m); if (sol) solid.push([x - r, z - r, x + r, z + r]); return m; };
  const wall = (x0, z0, x1, z1, h = H, col = 0xe9e6df, t = .14) => { const L = Math.hypot(x1 - x0, z1 - z0); if (L < .05) return; const a = Math.atan2(z1 - z0, x1 - x0);
    const m = new THREE.Mesh(new THREE.BoxGeometry(L + t, h, t), typeof col === "number" ? cm(col) : col); m.position.set((x0 + x1) / 2, h / 2, (z0 + z1) / 2); m.rotation.y = -a; G.add(m); walls.push([x0, z0, x1, z1]); };
  // muro con un passaggio (lungo x o lungo z)
  const wallGap = (x0, z0, x1, z1, g0, g1, h, col) => { if (x0 === x1){ wall(x0, z0, x0, g0, h, col); wall(x0, g1, x0, z1, h, col); } else { wall(x0, z0, g0, z0, h, col); wall(g1, z0, x1, z0, h, col); } };
  const sign = (x, z, rotY, w, txt, sub, bg, fg, y = H - .45) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, w / 4), new THREE.MeshBasicMaterial({ map: shipLabel(txt, sub, bg, fg), side: THREE.DoubleSide }));
    p.position.set(x, y, z); p.rotation.y = rotY; G.add(p); return p; };
  const floorSign = (x, z, rotZ, w, txt, sub, bg, fg) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, w / 4), new THREE.MeshBasicMaterial({ map: shipLabel(txt, sub, bg, fg) }));
    p.rotation.x = -Math.PI / 2; p.rotation.z = rotZ; p.position.set(x, .06, z); G.add(p); return p; };
  // pavimento con la forma dello scafo
  const outline = []; for (let x = D.x0; x <= D.x1 + 1e-6; x += 2) outline.push([x, shipHW(x, D)]); if (outline[outline.length - 1][0] < D.x1) outline.push([D.x1, 0]);
  const floorShape = (mat, tile, y = .02, x0 = D.x0, x1 = D.x1, zs = 1) => { const sh = new THREE.Shape(), pts = [];
    for (let x = x0; x < x1; x += 2) pts.push([x, shipHW(x, D)]); pts.push([x1, shipHW(x1, D)]);
    pts.forEach(([x, w], i) => i ? sh.lineTo(x, -w * zs) : sh.moveTo(x, -w * zs)); for (let i = pts.length - 1; i >= 0; i--) sh.lineTo(pts[i][0], pts[i][1] * zs);
    const g = new THREE.ShapeGeometry(sh); g.rotateX(-Math.PI / 2); const pos = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / tile, pos.getZ(i) / tile);
    const m = new THREE.Mesh(g, mat); m.position.y = y; G.add(m); return m; };
  const floor = (x0, z0, x1, z1, k, tile, y = .04) => { const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); const uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (x1 - x0) / tile, uv.getY(i) * (z1 - z0) / tile); const m = new THREE.Mesh(g, typeof k === "string" ? M(k) : k); m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); G.add(m); return m; };
  // fiancate: muro lungo il contorno con le finestre (pannelli di vetro chiaro), o la battagliola sul ponte esterno
  const hullCol = di === 0 ? 0x70767a : 0xdcd7cc, glassM = new THREE.MeshLambertMaterial({ color: 0x9cc8e4, emissive: 0x3a6a8a, emissiveIntensity: .6 });
  const winEvery = di === 0 ? 0 : di === 3 ? 3.2 : 3, winW = di === 3 ? 1.1 : 2.2, winY = di === 3 ? 1 : .75, winH = di === 3 ? 1 : 1.75;
  const hullSide = sd => { for (let i = 0; i + 1 < outline.length; i++){ const [xa, wa] = outline[i], [xb, wb] = outline[i + 1], za = wa * sd, zb = wb * sd;
      const L = Math.hypot(xb - xa, zb - za), a = Math.atan2(zb - za, xb - xa);
      if (D.open){ const rail = new THREE.Mesh(new THREE.BoxGeometry(L + .05, .06, .08), cm(0xf2f2ee)); rail.position.set((xa + xb) / 2, 1.08, (za + zb) / 2); rail.rotation.y = -a; G.add(rail);
        const mid = rail.clone(); mid.position.y = .55; G.add(mid); const g = new THREE.Mesh(new THREE.BoxGeometry(L, .95, .02), new THREE.MeshLambertMaterial({ color: 0xbfe0f0, transparent: true, opacity: .35 })); g.position.set((xa + xb) / 2, .55, (za + zb) / 2); g.rotation.y = -a; G.add(g);
        box(xa - .04, za - .04, xa + .04, za + .04, 0, 1.1, 0xf2f2ee); continue; }
      const m = new THREE.Mesh(new THREE.BoxGeometry(L + .06, H, .2), cm(hullCol)); m.position.set((xa + xb) / 2, H / 2, (za + zb) / 2); m.rotation.y = -a; G.add(m); }
    if (D.open || !winEvery) return;
    for (let x = D.x0 + 4; x < D.x1 - 6; x += winEvery){ if (di === 1 && sd < 0 && Math.abs(x - SHIP.door) < 3) continue; const w0 = shipHW(x, D), w1 = shipHW(x + winW, D); if (w0 < 6) continue;
      const g = new THREE.Mesh(new THREE.BoxGeometry(winW, winH, .05), glassM); g.position.set(x + winW / 2, winY + winH / 2, sd * ((w0 + w1) / 2 - .12)); g.rotation.y = -Math.atan2(sd * (w1 - w0), winW); G.add(g); } };
  hullSide(-1); hullSide(1);
  if (!D.open){ const bw = shipHW(D.x0 + .01, D); box(D.x0 - .1, -bw, D.x0 + .1, bw, 0, H, hullCol); }
  else box(D.x0 - .05, -SHIP.W + 1, D.x0 + .05, SHIP.W - 1, 0, 1.1, new THREE.MeshLambertMaterial({ color: 0xbfe0f0, transparent: true, opacity: .35 }));
  // atri degli ascensori: vano (3 porte per lato), scala accanto, numero del ponte per terra
  SHIP.cores.forEach(cx => {
    floor(cx - 8, -7.5, cx + 8, 7.5, di === 0 ? "garage" : di === 4 ? "teak" : "marmo", di === 4 ? 2.4 : 1.6, .035);
    box(cx - 3.5, -4, cx + 3.5, 4, 0, H + .2, di === 0 ? 0x8a9095 : 0xd9d2c3, true);
    [-1, 1].forEach(sd => { for (let k = -1; k <= 1; k++){ box(cx + k * 2.2 - .55, sd * 4 - .02, cx + k * 2.2 + .55, sd * 4 + .02, 0, 2.15, 0xb5bcc2);
        box(cx + k * 2.2 - .012, sd * 4.01 - .01, cx + k * 2.2 + .012, sd * 4.01 + .01, 0, 2.15, 0x5f666c); box(cx + k * 2.2 - .15, sd * 4.04 - .01, cx + k * 2.2 + .15, sd * 4.04 + .01, 2.3, .14, 0x16212b); } });
    // scala: gradini che salgono verso prua sul fianco del vano verso poppa
    for (let k = 0; k < 10; k++) box(cx - 3.5 - .32 * (k + 1), -3.6, cx - 3.5 - .32 * k, 3.6, 0, .02 + k * .015, k % 2 ? 0xa59d90 : 0xb6ae9f);
    solid.push([cx - 6.9, -3.6, cx - 3.5, 3.6]); box(cx - 6.9, -3.65, cx - 3.5, -3.55, 0, 1, 0x9aa4ab); box(cx - 6.9, 3.55, cx - 3.5, 3.65, 0, 1, 0x9aa4ab);
    floorSign(cx, -5.8, 0, 5, "PONTE " + D.n, D.name.toUpperCase(), "#0e2a4a"); floorSign(cx, 5.8, Math.PI, 5, "PONTE " + D.n, D.name.toUpperCase(), "#0e2a4a");
    [-1, 1].forEach(sd => sign(cx, sd * 4.04, sd > 0 ? 0 : Math.PI, 3.2, "↑↓  " + SHIP.decks.map(d => d.n).join(" · "), "ascensori e scale", "#0e2a4a", "#fff", 2.75));
  });
  if (di === 0){   // ---------- PONTE 3: garage con auto e camion in fila, pilastri, portellone di poppa
    floorShape(M("garage"), 2.4);
    for (let z = -10.5; z <= 10.5; z += 3) floor(D.x0 + 2, z - .06, D.x1 - 14, z + .06, cm(0xe0b225), 1, .05);   // righe gialle delle corsie
    box(D.x0 + .1, -11, D.x0 + .35, 11, 0, 4.2, 0x3d4246); for (let z = -10; z < 10; z += 1.4) box(D.x0 + .36, z, D.x0 + .4, z + .7, 0, 4.2, z % 2.8 < 1.4 ? 0xe8b400 : 0x1a1a1a);   // portellone a strisce
    for (let x = D.x0 + 10; x < D.x1 - 20; x += 16) [-7.5, 7.5].forEach(z => { if (!lobby(x - .3, x + .3)) box(x - .25, z - .25, x + .25, z + .25, 0, H, 0x9aa1a6, true); });
    for (let x = D.x0 + 6; x < D.x1 - 6; x += 8) [-1, 1].forEach(sd => { const w = shipHW(x, D); if (w > 4) box(x - .6, sd * (w - .15) - .05, x + .6, sd * (w - .15) + .05, H - .6, .12, new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0xffffee, emissiveIntensity: 1 })); });
    const carCols = [0xc62828, 0x1e3a8a, 0xf2f2f2, 0x222222, 0x8a8f94, 0x2e7d32, 0xd9b44a, 0x5d4037, 0x90a4ae, 0x0d47a1];
    let ci = 0;
    for (let lane = -4; lane <= 4; lane++){ const z = lane * 3, truck = Math.abs(lane) <= 1;
      for (let x = D.x0 + 5; x < D.x1 - 6;){ const L = truck ? 16.5 : 4.4, gap = truck ? 1.6 : 1;
        if (!free(x, z - 1.3, x + L, z + 1.3)){ x += 2; continue; }
        if ((ci * 7919) % 11 === 3){ x += L + gap; ci++; continue; }   // qualche posto vuoto
        if (truck){ box(x, z - 1.25, x + 2.3, z + 1.25, .5, 2.6, [0xf2f2f2, 0x1e3a8a, 0xc62828, 0x2e7d32][ci % 4], true); box(x + .05, z - 1.1, x + .15, z + 1.1, 1.7, 1, 0x223344);
          box(x + 2.5, z - 1.27, x + L, z + 1.27, 1.05, 2.9, [0xe9e9e4, 0x546e7a, 0xd84315, 0xf5f5f5][(ci + 1) % 4], true); box(x + 2.5, z - 1.25, x + L, z + 1.25, .15, .9, 0x262626); }
        else { const c = carCols[ci % carCols.length]; box(x, z - .9, x + L, z + .9, .3, .72, c, true); box(x + 1.1, z - .8, x + 3.3, z + .8, 1.02, .5, 0x1c2733);
          box(x + 1.15, z - .78, x + 3.25, z + .78, 1.5, .06, c); box(x + .3, z - .85, x + L - .3, z + .85, 0, .34, 0x151515); }
        x += L + gap; ci++; } }
    sign(D.x0 + .5, 0, Math.PI / 2, 6, "PONTE 3", "GARAGE · NON SOSTARE NEI VEICOLI", "#e8b400", "#111", 3.2);
  }
  else if (di === 1){   // ---------- PONTE 7: atrio con la reception, negozio, caffè, lounge a poppa, area giochi a prua
    floorShape(M("blu"), 2.2);
    floor(6, -15, 36, 12, "marmo", 1.6, .03);   // atrio d'ingresso in marmo
    // porta della passerella (lato banchina)
    box(SHIP.door - 1.4, -SHIP.W - .1, SHIP.door - 1.2, -SHIP.W + .4, 0, 2.6, 0x6a737a); box(SHIP.door + 1.2, -SHIP.W - .1, SHIP.door + 1.4, -SHIP.W + .4, 0, 2.6, 0x6a737a);
    box(SHIP.door - 1.4, -SHIP.W - .1, SHIP.door + 1.4, -SHIP.W + .4, 2.6, .4, 0x6a737a); floorSign(SHIP.door, -13.6, 0, 3, "USCITA", "PASSERELLA · BANCHINA", "#1b7a3a");
    sign(SHIP.door, -SHIP.W + .15, 0, 2.4, "USCITA", "passerella", "#1b7a3a", "#fff", 2.75);
    // reception: bancone a L in legno e pietra, parete col nome, schermi
    box(22, -5.2, 30, -4.2, 0, 1.1, 0x6b4226, true); box(21.9, -5.3, 30.1, -4.1, 1.1, .06, 0xe8e2d6); box(29.2, -4.2, 30, -1, 0, 1.1, 0x6b4226, true); box(29.1, -4.3, 30.1, -.9, 1.1, .06, 0xe8e2d6);
    wall(22, -1, 30.5, -1, H, 0x23395d); sign(26, -1.08, Math.PI, 4.4, "RECEPTION", "informazioni · cabine · cambio", "#23395d", "#fff", 2.2);
    [23.5, 26, 28.5].forEach(x => box(x - .3, -4.7, x + .3, -4.62, 1.16, .4, 0x111820));
    // salotti dell'atrio
    const sofa = (x, z, rot, col) => { if (rot){ box(x - .45, z - 1.1, x + .45, z + 1.1, 0, .45, col, true); box(x + (rot > 0 ? .3 : -.45), z - 1.1, x + (rot > 0 ? .45 : -.3), z + 1.1, .45, .45, col); }
      else { box(x - 1.1, z - .45, x + 1.1, z + .45, 0, .45, col, true); box(x - 1.1, z + (z > 0 ? .3 : -.45), x + 1.1, z + (z > 0 ? .45 : -.3), .45, .45, col); } };
    [[11, 6], [16, 6], [11, 10], [16, 10]].forEach(([x, z], i) => { sofa(x, z, 0, i % 2 ? 0x2e5a88 : 0xb0413e); });
    cyl(13.5, 8, .55, 0, .42, 0x6b4226, 16, true); cyl(32, 6, .8, 0, .9, 0x3c6e47, 16, true); cyl(32, 6, .05, .9, 1.2, 0x2f8a3a, 6);   // tavolino e aiuola con la pianta
    // negozio (x -40 … -12): vetrine, scaffali coi prodotti, casse
    const shopZ = 12.2;
    wallGap(-12, -shopZ, -12, shopZ, -3, 3, H, 0xd7e9f2); wall(-40, -shopZ, -12, -shopZ, H, 0xd7e9f2); wall(-40, shopZ, -12, shopZ, H, 0xd7e9f2); wallGap(-40, -shopZ, -40, shopZ, -2.5, 2.5, H, 0xd7e9f2);
    floor(-40, -shopZ, -12, shopZ, "piastrelle", .8, .03); sign(-11.9, 0, Math.PI / 2, 4.4, "NEGOZIO", "profumi · dolci · liquori", "#7a1f28", "#fff", 2.5);
    const prod = [0xc62828, 0x1565c0, 0xf9a825, 0x2e7d32, 0x6a1b9a, 0xef6c00, 0xffffff, 0x4e342e];
    [-9, -5, 5, 9].forEach((z, r) => { box(-36, z - .4, -17, z + .4, 0, 1.9, 0xf1ede6, true); for (let y = .35; y < 1.9; y += .5) for (let x = -35.8; x < -17.2; x += .36) box(x, z - .38, x + .26, z + .38, y, .28 + ((x * 13 + r) % 3) * .04, prod[Math.abs(Math.round(x * 3 + y * 7 + r)) % prod.length]); });
    [-1, 1].forEach(sd => { box(-15.5, sd * 7 - .5, -13.8, sd * 7 + .5, 0, 1, 0x23395d, true); box(-15.3, sd * 7 - .25, -14.9, sd * 7 + .25, 1, .3, 0x111820); });
    // caffè (x -10 … 4): tavolini rotondi con le sedie
    for (let x = -8; x < 4; x += 3.2) for (const z of [-11, -7.5, 7.5, 11]) if (free(x - 1, z - 1, x + 1, z + 1)){ cyl(x, z, .4, 0, .74, 0xe8e2d6, 14, true); [0, 1, 2].forEach(k => { const a = k * 2.1; box(x + Math.cos(a) * .75 - .22, z + Math.sin(a) * .75 - .22, x + Math.cos(a) * .75 + .22, z + Math.sin(a) * .75 + .22, 0, .45, 0x8b5a2b); }); }
    box(-10, -2, -6, -.8, 0, 1.05, 0x4e342e, true); box(-10.1, -2.1, -5.9, -.7, 1.05, .05, 0xd6cfc2); sign(-8, -2.12, Math.PI, 3, "CAFFÈ", "", "#4e342e", "#fff", 2.4);
    // lounge a poppa (x -100 … -58) dietro la parete col passaggio
    wallGap(-58, -SHIP.W, -58, SHIP.W, -3, 3, H, 0xe9e6df); floorShape(M("rossa"), 2, .03, D.x0, -58);
    for (let x = -94; x < -62; x += 5) for (const z of [-11, -5.5, 5.5, 11]) if (free(x - 1.5, z - 1.5, x + 1.5, z + 1.5)){ cyl(x, z, .5, 0, .5, 0x3b2a1a, 14, true);
      [[-1.2, 0], [1.2, 0], [0, 1.2], [0, -1.2]].forEach(([a, b]) => box(x + a - .38, z + b - .38, x + a + .38, z + b + .38, 0, .7, 0x8c6a3e, true)); }
    box(-75, -1.2, -66, 1.2, 0, 1.1, 0x3b2a1a, true); box(-75.1, -1.3, -65.9, 1.3, 1.1, .05, 0x111111); sign(-70.5, 0, Math.PI / 2, 4, "LOUNGE", "vista sulla scia", "#3b2a1a", "#e8c77a", 2.4);
    // area giochi a prua (x 56 …)
    wallGap(56, -SHIP.W, 56, SHIP.W, -3, 3, H, 0xe9e6df); floorShape(cm(0x3aa0d8), 1, .03, 56, D.x1);
    const play = [0xe53935, 0xfdd835, 0x43a047, 0x1e88e5, 0xfb8c00, 0x8e24aa];
    for (let i = 0; i < 18; i++){ const x = 60 + (i % 6) * 3.2, z = -7 + Math.floor(i / 6) * 6; if (free(x - .7, z - .7, x + .7, z + .7)) box(x - .6, z - .6, x + .6, z + .6, 0, .6 + (i % 3) * .3, play[i % 6], true); }
    for (let i = 0; i < 6; i++){ const x = 60 + i * 2.2, z = 11; if (free(x - .5, z - .5, x + .5, z + .5)){ box(x - .5, z - .4, x + .5, z + .4, 0, 1.8, 0x1a1a2e, true); box(x - .4, z - .41, x + .4, z - .39, 1.1, .5, new THREE.MeshLambertMaterial({ color: play[i % 6], emissive: play[i % 6], emissiveIntensity: .5 })); } }
    sign(56.1, 0, -Math.PI / 2, 4, "AREA GIOCHI", "bambini e videogiochi", "#e53935", "#fff", 2.4);
  }
  else if (di === 2){   // ---------- PONTE 8: buffet a prua, club con bar e pista, caffetteria, ristorante alla carta a poppa
    floorShape(M("blu"), 2.2);
    // buffet
    wallGap(56, -SHIP.W, 56, SHIP.W, -3, 3, H, 0xe9e6df); floorShape(M("legno"), 2, .03, 56, D.x1); sign(56.1, 0, -Math.PI / 2, 4, "BUFFET", "colazione · pranzo · cena", "#2e5a3a", "#fff", 2.4);
    const food = [0xe57373, 0xffd54f, 0x81c784, 0xa1887f, 0xfff3e0, 0xff8a65];
    [-1, 1].forEach(sd => { box(60, sd * 5 - .6, 74, sd * 5 + .6, 0, .9, 0xd8d2c6, true); for (let x = 60.4; x < 73.6; x += .9) box(x, sd * 5 - .4, x + .7, sd * 5 + .4, .9, .08, food[Math.round(x * 3) % food.length]);
      box(60, sd * 5 - .02, 74, sd * 5 + .02, 1.3, .5, new THREE.MeshLambertMaterial({ color: 0xcfe8f5, transparent: true, opacity: .4 })); });
    const table4 = (x, z, cloth) => { if (!free(x - 1.3, z - 1.3, x + 1.3, z + 1.3)) return; box(x - .55, z - .55, x + .55, z + .55, .72, .05, cloth || 0x8b5a2b, true); cyl(x, z, .06, 0, .72, 0x555555, 6);
      [[-.95, 0], [.95, 0], [0, -.95], [0, .95]].forEach(([a, b]) => box(x + a - .22, z + b - .22, x + a + .22, z + b + .22, 0, .46, 0x5d4037)); };
    for (let x = 59; x < 92; x += 3.4) for (const z of [-12, -9, 9, 12, -1, 1.8]) if (!(x < 76 && Math.abs(z) < 7)) table4(x, z, 0xe9e3d6);
    // club: bar, pista da ballo a riquadri luminosi, palco
    floor(-10, -SHIP.W, 38, SHIP.W, cm(0x1c1530), 1, .03);
    for (let i = 0; i < 12; i++) for (let j = 0; j < 10; j++) floor(6 + i, -5 + j, 7 + i, -4 + j, new THREE.MeshLambertMaterial({ color: [0xff3d7f, 0x3dd1ff, 0xffd13d, 0x8a3dff][(i + j) % 4], emissive: [0xff3d7f, 0x3dd1ff, 0xffd13d, 0x8a3dff][(i + j) % 4], emissiveIntensity: .45 }), 1, .045);
    box(20, -6, 26, 6, 0, .5, 0x2a2a2a, true); box(25.6, -6, 26, 6, .5, 2.4, 0x5a1f3a); [-4.5, 0, 4.5].forEach(z => cyl(25.2, z, .25, .5, 1.1, 0x111111, 8));   // palco con le casse
    box(-6, -11.5, 4, -10.3, 0, 1.1, 0x5a1f3a, true); box(-6.1, -11.6, 4.1, -10.2, 1.1, .06, 0x222222); box(-6, -14.6, 4, -14.2, 0, 2.2, 0x2a1a24, true);
    for (let x = -5.5; x < 4; x += .45) box(x, -14.55, x + .14, -14.25, 1.25 + (Math.round(x * 5) % 3) * .12, .35, [0x2e7d32, 0xa1887f, 0x90caf9, 0xffb300][Math.abs(Math.round(x * 5)) % 4]);   // bottiglie
    for (let x = -5.4; x < 4; x += 1.2) cyl(x, -9.6, .22, 0, .75, 0xd4af37, 10, true);   // sgabelli
    sign(-1, -10.25, 0, 4, "BAR", "cocktail · musica dal vivo", "#5a1f3a", "#ffd13d", 2.5);
    for (let x = 30; x < 37; x += 3) for (const z of [-11, -7, 7, 11]) if (free(x - 1, z - 1, x + 1, z + 1)){ cyl(x, z, .4, 0, .62, 0x222222, 12, true); box(x - 1.15, z - .4, x - .5, z + .4, 0, .7, 0x6a1b4d, true); box(x + .5, z - .4, x + 1.15, z + .4, 0, .7, 0x6a1b4d, true); }
    // caffetteria
    for (let x = -38; x < -14; x += 3.2) for (const z of [-11, -7.5, -3.8, 3.8, 7.5, 11]) if (free(x - 1, z - 1, x + 1, z + 1)){ cyl(x, z, .4, 0, .74, 0xf2efe8, 14, true); [0, 2.1, 4.2].forEach(a => box(x + Math.cos(a) * .75 - .22, z + Math.sin(a) * .75 - .22, x + Math.cos(a) * .75 + .22, z + Math.sin(a) * .75 + .22, 0, .45, 0x2e5a88)); }
    // ristorante alla carta
    wallGap(-58, -SHIP.W, -58, SHIP.W, -3, 3, H, 0xe9e6df); floorShape(M("parquet"), 1.6, .03, D.x0, -58); sign(-58.1, 0, Math.PI / 2, 4.4, "RISTORANTE", "alla carta · prenotazione", "#1f2a44", "#e8c77a", 2.4);
    for (let x = -92; x < -62; x += 3.6) for (const z of [-11.5, -7.5, -3.5, 3.5, 7.5, 11.5]) table4(x, z, 0xffffff);
    for (let x = -92; x < -62; x += 3.6) for (const z of [-11.5, -7.5, -3.5, 3.5, 7.5, 11.5]) if (free(x - 1.3, z - 1.3, x + 1.3, z + 1.3)){ cyl(x, z, .04, .77, .22, 0xfff3c4, 6); }   // candele
  }
  else if (di === 3){   // ---------- PONTE 9: cabine esterne (con finestra) e interne, due corridoi
    floorShape(M("beige"), 1.8);
    const cA = 3.6, cB = 6;   // corridoi tra |z| 3,6 e 6
    [-1, 1].forEach(sd => floor(D.x0 + 3, sd > 0 ? cA : -cB, D.x1 - 8, sd > 0 ? cB : -cA, "rossa", 1.4, .04));
    const W = 3.2, bedC = [0xf7f4ee], blanket = [0x23395d, 0x7a1f28, 0x2e5a3a, 0x5d4037];
    let num = 9001;
    const cabin = (xa, zc, zo, sd, inner) => {   // zc = lato del corridoio, zo = lato esterno (sd = verso)
      const xb = xa + W, d = Math.abs(zo - zc); if (d < 3.2) return false;
      wall(xa, zc, xa, zo, H); wall(xa + 1.2, zc, xb, zc, H); wall(xb, zc, xb, zo, H);   // porta tra xa e xa+1,2 (resta aperta)
      box(xa + .1, zc + sd * .1, xa + .14, zc + sd * 1.0, 0, 2.05, 0x9a6a3e);   // anta aperta contro il muro
      const bd = inner ? 1.4 : 1.7, bl = inner ? 1.9 : 2.1;
      box(xa + 1.3, zc + sd * .1, xb - .1, zc + sd * bd, 0, H, 0xf3f1ec, true);   // bagnetto
      box(xa + .2, zo - sd * bl, xb - .2, zo - sd * .1, 0, .45, bedC[0], true); box(xa + .25, zo - sd * (bl - .05), xb - .25, zo - sd * .6, .45, .08, blanket[num % 4]);
      box(xa + .3, zo - sd * .5, xa + 1.4, zo - sd * .15, .45, .14, 0xffffff); box(xb - 1.4, zo - sd * .5, xb - .3, zo - sd * .15, .45, .14, 0xffffff);   // cuscini
      if (!inner) box(xb - .55, zo - sd * 2.6, xb - .15, zo - sd * 2.2, 0, .72, 0x8b5a2b, true);
      box(xa + 1.35, zc - sd * .09, xa + 1.65, zc - sd * .07, 1.5, .12, 0xc9a227); num++;   // targhetta del numero
      return true; };
    for (let x = D.x0 + 4; x + W < D.x1 - 9; ){
      if (lobby(x, x + W)){ x = SHIP.cores.find(cx => x + W > cx - 8 && x < cx + 8) + 8; continue; }
      const w = Math.min(shipHW(x, D), shipHW(x + W, D)) - .1;
      [-1, 1].forEach(sd => { if (w - cB >= 3.2) cabin(x, sd * cB, sd * w, sd, false); cabin(x, sd * cA, 0, -sd, true); });
      x += W; }
  }
  else {   // ---------- PONTE 11: ponte esterno in teak, piscina, idromassaggi, lettini, fumaiolo, plancia di comando a prua
    floorShape(M("teak"), 2.4);
    box(-30, -6, 0, 6, 0, 7, 0xf2f2ee, true); box(-29, -5.5, -1, 5.5, 7, 3.5, 0x1a1a1a); sign(-15, 6.02, 0, 6, "SALA MACCHINE", "vietato l'accesso", "#c62828", "#fff", 3);   // fumaiolo
    box(-72, -5, -56, 5, 0, .5, 0xe9e6df, true); floor(-71.5, -4.5, -56.5, 4.5, new THREE.MeshLambertMaterial({ color: 0x2aa7d8, emissive: 0x0d5a7a, emissiveIntensity: .4 }), 1, .52);   // piscina
    [[-80, -7], [-80, 7]].forEach(([x, z]) => { cyl(x, z, 1.4, 0, .6, 0xe9e6df, 20, true); cyl(x, z, 1.2, .55, .08, new THREE.MeshLambertMaterial({ color: 0x5fd0f0, emissive: 0x1a7a9a, emissiveIntensity: .5 }), 20); });
    for (let x = -96; x < 50; x += 2.1) for (const z of [-12.5, 12.5, -9.5, 9.5]) if (!(x > -74 && x < -54 && Math.abs(z) < 10) && !(x > -32 && x < 2) && free(x - .4, z - 1, x + .4, z + 1)){
      box(x - .35, z - .95, x + .35, z + .95, 0, .32, 0xffffff, true); box(x - .35, z + (z > 0 ? -.95 : .45), x + .35, z + (z > 0 ? -.45 : .95), .32, .25, 0xffffff); }
    for (let x = -50; x < 45; x += 12) [-12.6, 12.6].forEach(z => { if (free(x - 1, z - 1, x + 1, z + 1)){ cyl(x, z, .06, 0, 2.4, 0xdddddd, 6); const u = new THREE.Mesh(new THREE.ConeGeometry(1.4, .6, 8), cm(0xd84315)); u.position.set(x, 2.5, z); G.add(u); } });   // ombrelloni
    // plancia di comando: cabina chiusa con le vetrate, consolle, poltrone
    const bx0 = 66, bx1 = 86;
    const bw0 = shipHW(bx0, D) - .3, bw1 = shipHW(bx1, D) - .3;
    wallGap(bx0, -bw0, bx0, bw0, -1, 1, H, 0xf2f2ee); wall(bx0, -bw0, bx1, -bw1, H, 0xf2f2ee); wall(bx0, bw0, bx1, bw1, H, 0xf2f2ee); wall(bx1, -bw1, bx1, bw1, H, 0xf2f2ee);
    floorShape(cm(0x2b2f36), 1, .04, bx0, bx1);
    [-1, 1].forEach(sd => { const g = new THREE.Mesh(new THREE.BoxGeometry(bx1 - bx0, 1.3, .05), glassM); g.position.set((bx0 + bx1) / 2, 1.5, sd * ((bw0 + bw1) / 2 + .06)); g.rotation.y = sd * Math.atan2(bw0 - bw1, bx1 - bx0); G.add(g); });
    { const g = new THREE.Mesh(new THREE.BoxGeometry(.05, 1.3, bw1 * 2 - .3), glassM); g.position.set(bx1 + .08, 1.5, 0); G.add(g); }
    box(bx1 - 3.2, -bw1 + 1, bx1 - 1.6, bw1 - 1, 0, 1.05, 0x3a3f47, true);   // consolle lungo le vetrate di prua
    for (let z = -bw1 + 1.5; z < bw1 - 1.4; z += 1.1) box(bx1 - 3.15, z, bx1 - 2.6, z + .8, 1.05, .5, new THREE.MeshLambertMaterial({ color: 0x0b2033, emissive: [0x2a8a5a, 0x2a5a9a, 0x9a7a2a][Math.round(z * 3 + 30) % 3], emissiveIntensity: .7 }));
    [-1.6, 1.6].forEach(z => { cyl(bx1 - 5, z, .35, 0, .5, 0x1a1a1a, 12, true); box(bx1 - 5.35, z - .35, bx1 - 5.25, z + .35, .5, .7, 0x1a1a1a); });   // poltrone del comandante e dell'ufficiale
    box(bx0 + 2, -bw0 + 1, bx0 + 4, -bw0 + 2.2, 0, .95, 0x3a3f47, true); box(bx0 + 2.1, -bw0 + 1.1, bx0 + 3.9, -bw0 + 2.1, .95, .03, 0xdedad0);   // tavolo delle carte
    sign(bx0 - .02, 0, -Math.PI / 2, 4, "PLANCIA", "solo personale autorizzato", "#0e2a4a", "#fff", 2.5);
    sign(D.x0 + 2, 0, Math.PI / 2, 5, "PONTE 11", "sole · piscina · vista sulla laguna", "#1b6f8a", "#fff", 1.6);
  }
  const g = bake(G); g.name = "nave-ponte-" + D.n; return { g, walls, solid };
}
function shipBuildDeck(di){ if (SHIP.g[di]) return SHIP.g[di]; const t0 = performance.now(); const o = shipDeck(di); o.g.visible = false; scene.add(o.g); SHIP.g[di] = o;
  try{ slowNote("gioco:shipDeck", performance.now() - t0); }catch(e){} return o; }
// passerella coperta sulla banchina: torretta con la scala e tunnel vetrato fino alla porta del ponte 7 (solo da vedere)
function shipGangway(){
  const G = new THREE.Group(), cm = c => new THREE.MeshLambertMaterial({ color: c }), x = SHIP.door, glass = new THREE.MeshLambertMaterial({ color: 0x9cc8e4, transparent: true, opacity: .45 });
  const box = (x0, y0, z0, x1, y1, z1, m) => { const o = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), m); o.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); G.add(o); };
  box(x - 2, 0, -24.5, x + 2, 7.4, -20.5, cm(0xd9d6cf)); box(x - 2.1, 7.4, -24.6, x + 2.1, 7.7, -20.4, cm(0x6a737a));   // torretta
  for (let k = 0; k < 8; k++) box(x - 2.3 - .01, k * .9, -24.3 + k * .45, x - 2, k * .9 + .2, -23.9 + k * .45, cm(0x8a9095));
  box(x - 1.3, 5.2, -20.5, x + 1.3, 5.35, -15.6, cm(0x6a737a)); box(x - 1.3, 7.5, -20.5, x + 1.3, 7.65, -15.6, cm(0xf2f2ee));   // tunnel
  box(x - 1.32, 5.35, -20.5, x - 1.28, 7.5, -15.6, glass); box(x + 1.28, 5.35, -20.5, x + 1.32, 7.5, -15.6, glass);
  box(x - .9, 0, -22.4, x + .9, 2.3, -20.45, cm(0x23395d));   // porta della torretta
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(3.2, .8), new THREE.MeshBasicMaterial({ map: shipLabel("TRAGHETTO", "imbarco passeggeri", "#23395d", "#fff"), side: THREE.DoubleSide })); sg.position.set(x, 3, -24.56); G.add(sg);
  // la torretta è solida (ci si può anche arrampicare)
  const c = shipWorld(x, -22.5); SLABS.push({ lat: c.lat, lng: c.lng, out: SHIP.h, hl: 2, hw: 2, bot: 0, top: 7.7, shipGw: 1 });
  return bake(G); }
// personale a bordo: receptionist, barista, cuoco del buffet, comandante in plancia (fermi, girati verso di te quando sei vicino)
const SHIP_STAFF = [[1, 26, -2.4, -90], [2, -1, -12.8, 90], [2, 67, 0, 0], [4, 82.2, 0, 0], [1, -14.6, -8.6, 90], [1, -70.5, 2.2, 90]];
function shipStaff(dt, k){
  if (!SHIP.in){ SHIP.staff.forEach(N => N && (N.root.visible = false)); return; }
  SHIP_STAFF.forEach(([di, x, z, f], i) => { let N = SHIP.staff[i];
    if (di !== SHIP.di){ if (N) N.root.visible = false; return; }
    if (!N){ if (!NPC.src) return; try{ N = SHIP.staff[i] = npcMake("ped", 20 + i); }catch(e){ SHIP.staff[i] = null; return; } }
    const at = shipWorld(x, z), e = (at.lng - S.lng) * k.x, n = (at.lat - S.lat) * k.y, d = Math.hypot(e, n);
    N.root.visible = d < 60; if (!N.root.visible) return; N.root.position.set(e, .02, -n);
    const face = d < 5 ? (Math.atan2(-e, -n) * 180 / Math.PI + 360) % 360 : (SHIP.h + f + 360) % 360;
    N.root.rotation.y = Math.PI - face * Math.PI / 180; npcW(N, { idle: 1 }, dt); N.mixer.update(dt); });
}
function shipTick(dt){
  const k = gmM(S.lat), e = (SHIP.C.lng - S.lng) * k.x, n = (SHIP.C.lat - S.lat) * k.y, dd = Math.hypot(e, n), rot = (90 - SHIP.h) * Math.PI / 180;
  try{ if (typeof NAVE2 !== "undefined" && NAVE2.g) NAVE2.g.visible = !SHIP.in; }catch(err){}
  if (dd < 700 && !SHIP.gw && !NOST){ try{ SHIP.gw = shipGangway(); }catch(err){ console.warn("passerella", err); SHIP.gw = new THREE.Group(); } scene.add(SHIP.gw); }
  if (SHIP.gw){ SHIP.gw.visible = dd < 700 && !SHIP.in; if (SHIP.gw.visible){ SHIP.gw.position.set(e, 0, -n); SHIP.gw.rotation.y = rot; } }
  for (const i in SHIP.g){ const o = SHIP.g[i].g; o.visible = SHIP.in && +i === SHIP.di; if (o.visible){ o.position.set(e, .01, -n); o.rotation.y = rot; } }
  shipStaff(dt || 0, k);
  if (!SHIP.in && dd > 300) return null;
  const L = shipLocal(S);
  if (SHIP.in){ if (SHIP.di === 1 && Math.abs(L.x - SHIP.door) < 2.6 && L.z < -12) return (SHIP.outObj = SHIP.outObj || { ship: "out" });
    for (const cx of SHIP.cores) if (Math.abs(L.x - cx) < 6.2 && Math.abs(L.z) < 7.5) return (SHIP.liftObj = SHIP.liftObj || { ship: "lift" });
    return null; }
  if (S.boat || S.car || S.cl || S.swim || S.pass || NOST || CRO.mv) return null;   // finché il traghetto è in viaggio non si sale
  return Math.abs(L.x - SHIP.door) < 3.4 && L.z < -16 && L.z > -28 ? (SHIP.inObj = SHIP.inObj || { ship: "in" }) : null; }
function shipPut(x, z, hdg){ const p = shipWorld(x, z); S.lat = p.lat; S.lng = p.lng; S.fl = 0; S.y = S.vy = 0; S.v = 0; S.cruise = null; S.swim = false; S.cl = null;
  S.hdg = S.yaw = (hdg + 360) % 360; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function shipEnter(){ try{ shipBuildDeck(1); }catch(e){ console.warn("nave", e); hint("Non riesco a salire sul traghetto", 2500); return; }
  SHIP.in = true; SHIP.di = 1; SHIP.v0 = SHIP.v0 || { z: S.zoom, p: S.pitch }; S.zoom = 20.4; S.pitch = 44; shipPut(SHIP.door, -11, SHIP.h + 90);
  hint("A bordo del traghetto, ponte 7: reception, negozio, caffè, lounge a poppa. Gli ascensori sono nei due atri; per scendere torna alla porta USCITA", 5200); }
function shipExit(){ SHIP.in = false; shipLiftClose(); if (SHIP.v0){ S.zoom = SHIP.v0.z; S.pitch = SHIP.v0.p; SHIP.v0 = null; } shipPut(SHIP.door, -25.6, SHIP.h - 90);
  try{ saveGame(); }catch(e){} }
function shipGo(di){ const L = shipLocal(S), cx = SHIP.cores.reduce((a, b) => Math.abs(b - L.x) < Math.abs(a - L.x) ? b : a);
  try{ shipBuildDeck(di); }catch(e){ console.warn("nave", e); return; }
  SHIP.di = di; shipLiftClose(); shipPut(cx, L.z >= 0 ? 5.6 : -5.6, SHIP.h + (L.z >= 0 ? 90 : -90));
  const D = SHIP.decks[di]; hint("Ponte " + D.n + " · " + D.name, 2600); }
function shipLiftOpen(){ let m = $("#shipLift");
  if (!m){ m = document.createElement("div"); m.id = "shipLift"; (document.querySelector(".gtvUI") || document.body).appendChild(m);
    m.addEventListener("pointerdown", e => { e.stopPropagation(); const b = e.target.closest("button"); if (!b) return; e.preventDefault(); if (b.dataset.x) shipLiftClose(); else shipGo(+b.dataset.d); }); }
  m.innerHTML = `<b>ASCENSORE</b>` + SHIP.decks.map((d, i) => `<button data-d="${i}" class="${i === SHIP.di ? "on" : ""}"><i>${d.n}</i>${d.name}</button>`).slice().reverse().join("") + `<button data-x="1" class="x">Chiudi</button>`;
  m.classList.add("on"); }
function shipLiftClose(){ const m = $("#shipLift"); if (m) m.classList.remove("on"); }
/* ---------- Cantiere Selva (Cannaregio, sulla laguna nord tra la Sacca della Misericordia e la fermata Orto, sotto il campanile della Madonna dell'Orto):
   fila di capannoni in mattoni col tetto di coppi, porte verdi, pontile di legno su pali e la piccola gru del rimessaggio sulla porta scura.
   Si entra solo ormeggiandosi sotto la gru (barca ferma entro 4,5 m dal gancio): «Entra nel Cantiere Selva» → scendi sul pontile e si apre lo store.
   Store Selva Marine: tutti i fuoribordo (4 tempi, 4 tempi XSR, 2 tempi, anche i bimotori) e tutte le barche (vetroresina e pneumatiche) del sito selvamarine.com.
   Pesi, misure e potenze delle barche sono stimati dal nome (lunghezza) e dalla linea; il sito dà solo i nomi. ---------- */
const SELVA_ENG = (() => {
  const W = { 2.5: 13, 4: 22, 5: 25, 6: 27, 8: 36, 9.9: 40, 15: 45, 20: 47, 25: 72, 40: 97, 50: 110, 60: 112, 70: 145, 80: 150, 100: 162, 115: 182, 150: 216, 200: 270, 225: 270, 250: 282, 300: 290 };
  const cyl = hp => hp <= 6 ? 1 : hp <= 25 ? 2 : hp <= 40 ? 3 : hp <= 150 ? 4 : 6;
  const Q = [["Guppy 2,5 HP", 2.5], ["Sea Bass 4", 4], ["Sea Bass 5", 5], ["Oyster 6", 6], ["Oyster Big Foot 6", 6, 4], ["Oyster Big Foot Sail 6", 6, 6], ["Sea Bass 6", 6],
    ["Black Bass 8", 8], ["Black Bass Big Foot 8", 8, 5], ["Black Bass Big Foot Sail 8", 8, 7], ["Ray 8", 8], ["Pike 9,9", 9.9], ["Piranha 9,9", 9.9], ["Piranha Sail 9,9", 9.9, 3],
    ["Wahoo 15", 15], ["Wahoo 20", 20], ["Amberjack 25 E.F.I.", 25], ["Aruana 40", 40], ["Dorado 40XS E.F.I.", 40], ["Murena 40XS E.F.I.", 40], ["Dorado 50 E.F.I.", 50],
    ["Dorado 60 E.F.I.", 60], ["Murena 70 E.F.I.", 70], ["Spearfish 80XS E.F.I.", 80], ["Spearfish 100 E.F.I.", 100], ["Swordfish 115 E.F.I.", 115], ["Killer Whale 150 E.F.I.", 150],
    ["Sei Whale 200 E.F.I.", 200], ["Beaked Whale 225 E.F.I.", 225], ["Right Whale 250 E.F.I.", 250], ["White Whale 300 E.F.I.", 300],
    ["Sei Whale 2 x 200 E.F.I.", 200, 0, 2], ["Beaked Whale 2 x 225 E.F.I.", 225, 0, 2], ["Right Whale 2 x 250 E.F.I.", 250, 0, 2], ["White Whale 2 x 300 E.F.I.", 300, 0, 2]];
  const X = [["Dorado 40XSR E.F.I.", 40], ["Murena Best 40XSR E.F.I.", 40], ["Dorado 60XSR E.F.I.", 60], ["Murena 70XSR E.F.I.", 70], ["Spearfish 100XSR E.F.I.", 100],
    ["Swordfish 115XSR E.F.I.", 115], ["Killer Whale 150XSR E.F.I.", 150], ["Sei Whale 200XSR E.F.I.", 200], ["Sei Whale 2 x 200XSR E.F.I.", 200, 0, 2]];
  const out = [], add = (fam, name, hp1, ex, n, t, kg1) => { n = n || 1; const kg = ((kg1 || W[hp1]) + (ex || 0)) * n, hp = hp1 * n;
    out.push({ fam, name, hp, kg, n, cyl: cyl(hp1), brand: "Selva Marine", price: Math.round((30 + hp * 5.4) * (fam === "4 tempi XSR" ? 1.12 : 1)),
      snd: { t, cyl: cyl(hp1), idle: hp1 > 200 ? 600 : t === 2 ? 900 : 750, max: 6000, rough: t === 2 ? .8 : fam === "4 tempi XSR" ? .4 : .25, dark: hp1 > 150 ? .65 : t === 2 ? .3 : .5 } }); };
  Q.forEach(([nm, hp, ex, n]) => add("4 tempi", nm, hp, ex, n, 4));
  X.forEach(([nm, hp, ex, n]) => add("4 tempi XSR", nm, hp, ex, n, 4));
  [["Naxos 15", 15, 34], ["Antibes 30", 30, 50]].forEach(([nm, hp, kg]) => add("2 tempi", nm, hp, 0, 1, 2, kg));
  return out; })();
const SELVA_BOATS = (() => {
  const out = [], ft = .3048;
  const maxHp = (k, L) => k === "tiller" ? (L <= 4.05 ? 20 : L <= 4.55 ? 30 : 40) : k === "open" ? (L <= 5.35 ? 70 : L <= 5.65 ? 90 : L <= 5.85 ? 115 : 200)
    : k === "cabin" ? (L <= 5.95 ? 115 : L <= 6.8 ? 200 : 250) : k === "tender" ? (L < 2.6 ? 6 : L < 3 ? 10 : L < 3.4 ? 15 : L < 3.8 ? 20 : 30)
    : (L < 4.6 ? 40 : L < 5.2 ? 70 : L < 5.6 ? 100 : L < 6 ? 115 : L < 6.6 ? 150 : L < 7.2 ? 200 : L < 8.2 ? 300 : L < 8.7 ? 400 : 600);
  const pick = mx => { const c = SELVA_ENG.filter(e => e.fam === "4 tempi" && !/Sail|Big Foot|Aruana|Murena 40|Pike|Ray/.test(e.name) && e.hp <= mx * .86 && (e.n === 1 || mx >= 400));
    return c.reduce((a, e) => !a || e.hp > a.hp ? e : a, null) || SELVA_ENG[0]; };
  const add = (line, name, L, k) => {
    const hull = k === "tiller" ? 140 * Math.pow(L / 4, 2.5) : k === "open" ? 560 + (L - 5.3) * 330 : k === "cabin" ? 820 + (L - 5.3) * 360
      : k === "tender" ? 6 * Math.pow(L, 2.2) + (/^(PA|CRT)/.test(name) ? 25 : 0) : 7 * Math.pow(L, 2.45) * (k === "work" ? 1.15 : 1);
    const mx = maxHp(k, L), eng = pick(mx), kg = Math.round(hull + eng.kg + 80), C = { tiller: 170, open: 215, cabin: 195, rib: 225, work: 200, tender: 150 }[k];
    const beam = k === "tender" ? Math.max(1.2, L * .47) : k === "rib" || k === "work" ? Math.max(1.5, L * .42) : L * (k === "tiller" ? .38 : .4);
    const cat = k === "tiller" ? "Cofani" : k === "open" ? "Open e Walkaround" : k === "cabin" ? "Pilotine e Cabinati" : "Gommoni e Tender";
    const big = L >= 4.6, rib = k === "rib" || k === "work" || k === "tender";
    const parts = k === "tiller" ? { ws: false, deck: true } : k === "open" ? { ws: true, deck: true, cons: true, top: L > 6 } : k === "cabin" ? { cab: true, ws: true, deck: true }
      : { ws: big, cons: big, top: false };
    const spec = { noAvatar: true, selva: 1, name: "Selva " + name, bbCat: cat, bbBrand: "Selva Marine", model: name, loa: L, beam: +beam.toFixed(2),
      colorHull: rib ? (k === "tender" ? "#d5d9dd" : k === "work" ? "#e46a1e" : "#3a3f45") : "#ffffff", colorStripe: rib ? "#eef3f6" : line === "Open Elegance" || /Elegance/.test(name) ? "#0b2545" : "#2f6b5a",
      colorDeck: rib ? "#eef3f6" : "#eef3f6", engType: "Fuoribordo", engBrand: "Selva Marine", engModel: eng.name, hp: eng.hp, parts,
      drive: { kg, C, hp: eng.hp, trim: 5, snd: eng.snd } };
    const price = Math.round(60 + 14 * L * L * (k === "cabin" ? 1.4 : k === "tender" ? .6 : 1) + eng.price * .9);
    out.push({ line, name, L, beam: spec.beam, kg, mx, eng, price, spec, glass: !rib });
  };
  const len = s => { const m = s.match(/(\d)\.(\d)/); return m ? +(m[1] + "." + m[2]) : 5; };
  [["Open Elegance", ["5.7 Elegance", "6.7 Elegance"], "open"], ["Open Classic", ["D.5.3", "D.5.6"], "open"], ["Tiller", ["T.4.0", "T.4.5", "T.4.8"], "tiller"],
   ["Sun Deck Classic", ["SD 5.7 Cabin", "SD 6.7 Cabin", "SD 7.0 Cabin"], "cabin"], ["Sun Deck Elegance", ["SD 6.7 Cabin Elegance"], "cabin"],
   ["Cruiser", ["C.5.9 Cabin", "C.6.7 Cabin Plus", "C.7.1 Cabin Plus"], "cabin"]].forEach(([line, a, k]) => a.forEach(n => add(line, n, len(n), k)));
  const cm = s => { const m = s.match(/(\d{3})/); return m ? m[1] / 100 : 5; };
  [["Evolution", ["D.500", "D.540", "D.570 FB.", "D.800"], "rib"], ["Evolution Special", ["D.650 Family Special", "D.800 Special", "D.900 Special"], "rib"],
   ["Professional", ["550 PRO", "600 PRO", "700 PRO"], "rib"],
   ["Tender", ["T 200 RL", "T 225 V", "T 230 RL", "T 230 VIB", "T 240 A", "T 255 V", "T 260 RL", "T 270 A", "T 270 VIB", "T 280 DV", "T 285 V", "T 310 A", "T 310 DA", "T 310 DV", "T 310 FV", "T 320 VIB",
     "T 325 V", "T 340 A", "T 340 DA", "T 350 DV", "T 350 VIB", "T 355 V", "T 380 VIB", "T 400 DV"], "tender"],
   ["Plein Air", ["PA 320 ALU", "PA 360 ALU", "PA 390 ALU", "PA 430 ALU", "PA 460 ALU"], "tender"],
   ["Cruiser Tender", ["CRT 325 P", "CRT 325 H", "CRT 345 P", "CRT 345 H", "CRT 365 P", "CRT 365 H"], "tender"],
   ["Pro Work", ["400 Pro Work", "450 Pro Work", "500 Pro Work", "560 Pro Work", "660 Pro Work", "760 Pro Work", "830 Pro Work", "900 Pro Work"], "work"],
   ["Pro Fish", ["560 Pro Fish", "660 Pro Fish"], "rib"]].forEach(([line, a, k]) => a.forEach(n => add(line, n, cm(n), k)));
  [["Living", ["19 Lv", "21 Lv"]], ["Living Plus", ["19 Lv Plus", "21 Lv Plus"]], ["Living Plus Ultra", ["19 Lv Plus Ultra", "21 Lv Plus Ultra"]]]
    .forEach(([line, a]) => a.forEach(n => add(line, n, +(parseInt(n) * ft).toFixed(2), "rib")));
  return out; })();
/* ---------- Radio delle barche (come in GTA): le stazioni e le canzoni le carica tropss in clickVenice (Profilo → Radio di GTVenice, tabella radio_brani).
   Ogni stazione è "in diretta": la canzone e il punto si calcolano dall'ora (tutti sentono la stessa cosa), cambiando stazione e tornando si riprende dalla diretta.
   Si sente solo a bordo; volume: canzone al 50% e tutto il resto (motore, passi, monete) al 50% (bus `SND.bus`). Tasto della radio a bordo o tasto T. ---------- */
const RADIO = { L: null, st: [], cur: store.get("ln_gtv_radio", null), a: null, g: null, track: null, flash: 0, err: 0, loading: null };
function radioLoad(){
  if (RADIO.L) return Promise.resolve(); if (RADIO.loading) return RADIO.loading;
  return RADIO.loading = (async () => { let L = null;
    try{ L = typeof api === "function" ? await api("radio_brani?select=id,stazione,titolo,artista,url,durata_s&order=id.asc") : null; }catch(e){}
    if (Array.isArray(L) && L.length) store.set("ln_gtv_radioL", L); else L = store.get("ln_gtv_radioL", null);   // senza rete: l'ultimo elenco salvato
    RADIO.L = Array.isArray(L) ? L : []; setTimeout(radioDownload, 6000); RADIO.st = [...new Set(RADIO.L.map(a => a.stazione))];
    if (RADIO.cur == null || (RADIO.cur && !RADIO.st.includes(RADIO.cur))) RADIO.cur = RADIO.st[0] || ""; })();
}
/* radio offline: le canzoni si salvano sul telefono (cache «cv-radio-1», una alla volta, in sottofondo, non col risparmio dati)
   e si suonano da lì (blob); quelle tolte dall'elenco si cancellano. Finché una canzone non è salvata si ascolta in streaming. */
const RADIO_CACHE = "cv-radio-1";
async function radioDownload(){
  if (RADIO.dl || !("caches" in window) || !RADIO.L || !RADIO.L.length) return; const cn = navigator.connection; if (cn && cn.saveData) return;
  RADIO.dl = true; try{ const c = await caches.open(RADIO_CACHE), want = new Set(RADIO.L.map(x => x.url));
    for (const k of await c.keys()) if (!want.has(k.url)) await c.delete(k);
    for (const x of RADIO.L){ if (await c.match(x.url)) continue; try{ const r = await fetch(x.url, { mode: "cors" }); if (r.ok) await c.put(x.url, r); }catch(e){ break; } }   // senza rete si riprova alla prossima partita
  }catch(e){} RADIO.dl = false; }
async function radioSrc(url){ try{ if (!("caches" in window)) return url; const r = await (await caches.open(RADIO_CACHE)).match(url); if (!r) return url;
  const b = await r.blob(); if (RADIO.blob) URL.revokeObjectURL(RADIO.blob); return RADIO.blob = URL.createObjectURL(b); }catch(e){ return url; } }
function radioEl(){
  if (RADIO.a) return RADIO.a; const a = new Audio(); a.crossOrigin = "anonymous"; a.preload = "auto";
  a.onended = () => { if (RADIO.a) RADIO.a.dataset.id = ""; radioPlay(); };
  a.onerror = () => { if (++RADIO.err < 4) setTimeout(() => { if (RADIO.a) RADIO.a.dataset.id = ""; radioPlay(1); }, 1200); };
  const c = SND.ensure(); try{ if (!c) throw 0; const src = c.createMediaElementSource(a); RADIO.g = c.createGain(); RADIO.g.gain.value = .32; src.connect(RADIO.g); RADIO.g.connect(SND.pre || c.destination); }catch(e){ a.volume = .32; }
  return RADIO.a = a;
}
function radioNow(st, skip){
  const A = (RADIO.L || []).filter(x => x.stazione === st); if (!A.length) return null;
  const d = x => x.durata_s || 210, tot = A.reduce((s, x) => s + d(x), 0); let t = (Date.now() / 1000) % tot, i = 0;
  for (; i < A.length; i++){ if (t < d(A[i])) break; t -= d(A[i]); } i = (Math.min(i, A.length - 1) + (skip || 0)) % A.length;
  return { x: A[i], off: skip ? 0 : t };
}
function radioPlay(skip){
  if (!S.boat || !RADIO.cur || !SND.on){ radioStop(); return; }
  const n = radioNow(RADIO.cur, skip); if (!n){ radioStop(); return; }
  const a = radioEl(), c = SND.ctx; if (c && c.state === "suspended") c.resume();
  RADIO.track = n.x; mixSet(true); radioShow();
  if (a.dataset.id !== String(n.x.id)){ a.dataset.id = n.x.id; const off = n.off, id = String(n.x.id), t0 = Date.now();
    a.onloadedmetadata = () => { try{ const o = off + (Date.now() - t0) / 1000; if (o > 1 && isFinite(a.duration)) a.currentTime = Math.min(o, a.duration - 2); }catch(e){} };
    radioSrc(n.x.url).then(src => { if (a.dataset.id !== id || !RADIO.track) return; a.src = src; a.play().then(() => { RADIO.err = 0; }).catch(() => {}); }); return; }
  a.play().then(() => { RADIO.err = 0; }).catch(() => {});
}
function radioStop(){ if (RADIO.a && !RADIO.a.paused) RADIO.a.pause(); RADIO.track = null; mixSet(false); radioShow(); }
function mixSet(on){ if (SND.bus && SND.ctx) SND.bus.gain.setTargetAtTime(on ? .5 : 1, SND.ctx.currentTime, .15); }
function radioNext(){
  if (!S.boat) return; const L = [...RADIO.st, ""], i = L.indexOf(RADIO.cur); RADIO.cur = L[(i + 1) % L.length]; store.set("ln_gtv_radio", RADIO.cur);
  RADIO.flash = performance.now(); if (RADIO.a) RADIO.a.dataset.id = ""; if (RADIO.cur) radioPlay(); else radioStop();
  if (navigator.vibrate) try{ navigator.vibrate(12); }catch(e){}
}
function radioShow(){
  const el = $("#radio"), big = $("#radioBig"); if (!el) return;
  const on = !!S.boat && RADIO.st.length > 0; el.style.display = on ? "flex" : "none"; if (!on){ big.style.display = "none"; return; }
  const T = RADIO.track; el.classList.toggle("off", !RADIO.cur);
  el.querySelector("b").textContent = RADIO.cur || "RADIO SPENTA"; el.querySelector("small").textContent = RADIO.cur && T ? T.titolo + (T.artista ? " · " + T.artista : "") : RADIO.cur ? "…" : "Tocca per accendere";
  if (performance.now() - RADIO.flash < 2400){ big.style.display = "block"; big.querySelector("b").textContent = RADIO.cur || "Radio spenta"; big.querySelector("small").textContent = RADIO.cur && T ? T.titolo + (T.artista ? " — " + T.artista : "") : "";
    big.classList.remove("go"); void big.offsetWidth; big.classList.add("go"); clearTimeout(radioShow.t); radioShow.t = setTimeout(() => { big.style.display = "none"; }, 2400); }
}
function radioBoard(on){ if (on){ RADIO.flash = performance.now(); radioLoad().then(() => { if (S.boat) radioPlay(); else radioShow(); }); } else radioStop(); }
/* ---------- Distributori di carburante: gli stessi della mappa di clickVenice (prezzi del Ministero `FUEL`, aggiunti da tropss `EXTRA`/`SEG_PUB`,
   correzioni di tropss `fuelPrice`), senza quelli "a terra". Si paga in schei al cambio fisso `EURO_SCHEO` (1 scheo = 25 €, come i prezzi delle barche e dei motori del gioco
   rispetto ai listini veri). Motori diesel (taxi, entrobordo diesel) solo gasolio, gli altri solo benzina. Si fa rifornimento fermi con la barca entro 16 m dalla pompa. ---------- */
const EURO_SCHEO = 25;
const PUMP = { L: null, T: 0, g: {}, near: null };
const isDiesel = B => !!B && (/diesel|gasolio/i.test(((B.spec || {}).fuel || "") + " " + ((B.spec || {}).engType || "")) || /taxi|vizianello/i.test(B.name || ""));
function pumpList(){
  if (PUMP.L && performance.now() - PUMP.T < 60000) return PUMP.L;
  let F = []; try{ F = (typeof FUEL !== "undefined" && FUEL) || []; }catch(e){}
  if (!F.length && !PUMP.asked){ PUMP.asked = 1; try{ if (typeof loadFuel === "function") loadFuel(); }catch(e){} }
  let ex = [], sg = []; try{ ex = (typeof EXTRA !== "undefined" ? EXTRA : []).filter(x => x.t === "benzinaio").map(x => ({ nome: x.n, lat: x.lat, lng: x.lng, p: {}, extra: x.id })); }catch(e){}
  try{ sg = (typeof SEG_PUB !== "undefined" ? SEG_PUB : []).filter(x => x.tipo === "benzinaio" && !/ · a terra/.test(x.nota || "")).map(x => ({ nome: (x.nota || "Benzinaio").split(" · ")[0], lat: x.lat, lng: x.lng, p: {}, seg: x.id })); }catch(e){}
  const near60 = (a, L) => L.some(s => Math.hypot((s.lat - a.lat) * 111320, (s.lng - a.lng) * 78000) < 60);
  const all = F.filter(s => !s.terra).concat(ex.filter(x => !near60(x, F)), sg.filter(x => !near60(x, F) && !near60(x, ex)));
  const old = PUMP.L || [];
  PUMP.L = all.filter(s => isFinite(+s.lat) && isFinite(+s.lng)).map(s => { const k = s.id ? "i" + s.id : s.extra ? "x" + s.extra : s.seg ? "s" + s.seg : (+s.lat).toFixed(5) + "," + (+s.lng).toFixed(5);
    const o = old.find(x => x.k === k); if (!s._hk) s._hk = k; return Object.assign(o || {}, { k, s, lat: +s.lat, lng: +s.lng, nome: s.nome || s.marca || "Distributore" }); });
  PUMP.T = performance.now(); return PUMP.L;
}
const pumpEur = (P, d) => { let v = null; try{ v = typeof fuelPrice === "function" ? fuelPrice(P.s, d ? "d" : "b") : null; }catch(e){} if (v == null){ const p = P.s.p || {}, k = d ? "d" : "b"; v = p[k] || p[k + "s"] || null; } return v ? +v : null; };
function pumpModel(P){
  const g = new THREE.Group(), cm = c => new THREE.MeshLambertMaterial({ color: c });
  const pad = new THREE.Mesh(new THREE.BoxGeometry(2.6, .25, 1.6), cm(0xb9b4aa)); pad.position.y = .12; g.add(pad);
  [[-.65, 0x2e9e4f, "B"], [.65, 0xf2b738, "D"]].forEach(([x, col, t]) => {
    const body = new THREE.Mesh(new THREE.BoxGeometry(.9, 1.7, .5), cm(0xf4f4f2)); body.position.set(x, 1.1, 0); g.add(body);
    const band = new THREE.Mesh(new THREE.BoxGeometry(.92, .35, .52), cm(col)); band.position.set(x, 1.65, 0); g.add(band);
    const scr = new THREE.Mesh(new THREE.BoxGeometry(.6, .32, .52), cm(0x141414)); scr.position.set(x, 1.25, 0); g.add(scr);
    const hose = new THREE.Mesh(new THREE.TorusGeometry(.32, .03, 6, 14, Math.PI * 1.3), cm(0x111111)); hose.position.set(x + .4, .95, .28); hose.rotation.z = -1.2; g.add(hose);
    const noz = new THREE.Mesh(new THREE.BoxGeometry(.1, .22, .1), cm(col)); noz.position.set(x + .5, 1.3, .3); g.add(noz); });
  const roof = new THREE.Mesh(new THREE.BoxGeometry(3.4, .22, 2.4), cm(0x1f6f43)); roof.position.y = 3.1; g.add(roof);
  [[-1.5, -1], [1.5, -1], [-1.5, 1], [1.5, 1]].forEach(([x, z]) => { const c = new THREE.Mesh(new THREE.BoxGeometry(.12, 3, .12), cm(0xdddddd)); c.position.set(x, 1.5, z * .9); g.add(c); });
  // cartello coi prezzi veri (€/l) e in schei
  const c = document.createElement("canvas"); c.width = 256; c.height = 256; const x = c.getContext("2d"); x.fillStyle = "#14171c"; x.fillRect(0, 0, 256, 256);
  x.fillStyle = "#fff"; x.font = "800 26px system-ui"; x.textAlign = "center"; x.fillText((P.nome || "Distributore").slice(0, 16).toUpperCase(), 128, 38);
  [["BENZINA", false, "#2e9e4f", 100], ["GASOLIO", true, "#f2b738", 190]].forEach(([t, d, col, y]) => { const e = pumpEur(P, d);
    x.fillStyle = col; x.fillRect(14, y - 40, 228, 70); x.fillStyle = "#111"; x.font = "800 18px system-ui"; x.textAlign = "left"; x.fillText(t, 24, y - 16);
    x.font = "900 34px system-ui"; x.textAlign = "right"; x.fillText(e ? e.toFixed(3).replace(".", ",") + " €" : "—", 232, y + 20); });
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshLambertMaterial({ map: new THREE.CanvasTexture(c), side: THREE.DoubleSide })); sg.position.set(-2.4, 2.4, 0); g.add(sg);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.06, .06, 3.2, 6), cm(0xcccccc)); pole.position.set(-2.4, 1.6, -.05); g.add(pole);
  const out = bake(g); scene.add(out); return out;
}
/* ---------- distributore delle Fondamente Nove (Vulcano, imbocco della Sacca della Misericordia), dalle 2 foto di Pietro ----------
   Riva in masegni con la fascia di pietra d'Istria, colonnina multipla grigia e bianca con le pistole verdi, colonnina alta bianca, gabbiotto di legno
   verniciato con le vetrate e il tetto a padiglione, pontile di legno sull'acqua con la fila di pali, corrimano, lampione col cubo bianco delle pompe,
   ombrellone verde, tubi neri per terra. Locale: x lungo la riva, z verso l'acqua (+z), riva a z = dq. */
const FN_PUMP = { lat: 45.445038, lng: 12.336954 };
const isFN = P => /vulcano/i.test(P.nome || "") || Math.hypot((P.lat - FN_PUMP.lat) * 111320, (P.lng - FN_PUMP.lng) * 78100) < 60;
// verso dell'acqua dal punto del distributore: la direzione con l'acqua più vicina (null = tessere non pronte)
function fnOrient(P){ let best = null;
  for (let a = 0; a < 360; a += 5) for (let d = 1; d <= 30; d += 1){ const q = gmOff(P, a, d), b = bits(q); if (b === null) return null; if ((b & 1) && !(b & 4)){ if (!best || d < best.d) best = { out: a, d }; break; } }
  if (!best) return null; let n = 0, sx = 0, sy = 0;   // media delle direzioni quasi alla stessa distanza (riva dritta)
  for (let a = best.out - 40; a <= best.out + 40; a += 5){ for (let d = 1; d <= best.d + 2; d++){ const b = bits(gmOff(P, a, d)); if (b !== null && (b & 1) && !(b & 4)){ if (d <= best.d + 1.5){ sx += Math.sin(a * Math.PI / 180); sy += Math.cos(a * Math.PI / 180); n++; } break; } } }
  return { out: n ? (Math.atan2(sx, sy) * 180 / Math.PI + 360) % 360 : best.out, dq: Math.max(1, best.d - .6) }; }
function fnTex(kind){ const c = document.createElement("canvas"), x = c.getContext("2d");
  if (kind === "mas"){   // 512 px = 2,4 m (UV / 2,4): masegni di trachite chiara in file da 30 cm, lunghi 40-70 cm, fughe di ~1,4 cm, usura leggera e uniforme; si ripete senza giunte
    const Z = 512, RW = 64; c.width = c.height = Z; x.fillStyle = "#7d7973"; x.fillRect(0, 0, Z, Z); let s = 7; const r = () => (s = (s * 9301 + 49297) % 233280) / 233280;
    for (let j = 0; j < Z / RW; j++){ const L = []; let tot = 0; while (tot < Z - 60){ const l = 85 + r() * 65; L.push(l); tot += l; } const k = Z / tot; let px = r() * Z;
      for (const l0 of L){ const l = l0 * k, hue = 34 + r() * 10, sat = 5 + r() * 4, lig = 60 + r() * 7;
        for (const ox of [0, -Z]){ const x0 = px + ox + 1.5, y0 = j * RW + 1.5, w = l - 3, h = RW - 3; if (x0 + w < 0 || x0 > Z) continue;
          x.fillStyle = `hsl(${hue},${sat}%,${lig}%)`; x.fillRect(x0, y0, w, h);
          const gr = x.createLinearGradient(0, y0, 0, y0 + h); gr.addColorStop(0, "rgba(255,255,255,.07)"); gr.addColorStop(.5, "rgba(255,255,255,0)"); gr.addColorStop(1, "rgba(0,0,0,.07)"); x.fillStyle = gr; x.fillRect(x0, y0, w, h);
          x.strokeStyle = "rgba(0,0,0,.08)"; x.lineWidth = 2; x.strokeRect(x0 + 1, y0 + 1, w - 2, h - 2); }
        px = (px + l) % Z; } }
    for (let i = 0; i < 9000; i++){ const v = r(); x.fillStyle = v < .5 ? "rgba(0,0,0,.05)" : "rgba(255,255,255,.05)"; x.fillRect(r() * Z, r() * Z, 1 + r() * 1.6, 1 + r() * 1.6); }   // grana della pietra
    for (let i = 0; i < 70; i++){ const g = x.createRadialGradient(0, 0, 0, 0, 0, 1), cx = r() * Z, cy = r() * Z, rr = 10 + r() * 30;   // usura: macchie lievi, uguali dappertutto
      x.save(); x.translate(cx, cy); x.scale(rr, rr * (.5 + r() * .5)); g.addColorStop(0, r() < .6 ? "rgba(70,62,52,.06)" : "rgba(255,255,255,.05)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.beginPath(); x.arc(0, 0, 1, 0, 6.3); x.fill(); x.restore(); } }
  else if (kind === "legno"){ c.width = 128; c.height = 256; x.fillStyle = "#7a4a26"; x.fillRect(0, 0, 128, 256); for (let i = 0; i < 16; i++){ x.fillStyle = i % 2 ? "#6c3f1f" : "#84522b"; x.fillRect(0, i * 16, 128, 15); x.fillStyle = "rgba(0,0,0,.25)"; x.fillRect(0, i * 16 + 15, 128, 1); } }
  else if (kind === "cubo"){ c.width = c.height = 128; x.fillStyle = "#f4f4f2"; x.fillRect(0, 0, 128, 128); x.strokeStyle = "#111"; x.lineWidth = 6;
    [[20, 26], [70, 26]].forEach(([ox, oy]) => { x.strokeRect(ox, oy, 32, 70); x.strokeRect(ox + 7, oy + 8, 18, 18); x.beginPath(); x.moveTo(ox + 32, oy + 20); x.quadraticCurveTo(ox + 44, oy + 24, ox + 40, oy + 50); x.stroke(); }); }
  else if (kind === "colonna"){ c.width = 128; c.height = 256; x.fillStyle = "#eef0ef"; x.fillRect(0, 0, 128, 256); x.fillStyle = "#9aa0a3"; x.fillRect(0, 0, 128, 110); x.fillStyle = "#1c2126"; x.fillRect(14, 14, 100, 36); x.fillStyle = "#c8102e"; x.beginPath(); x.arc(64, 140, 14, 0, 6.3); x.fill(); x.fillStyle = "#1d8a3e"; [24, 52, 80].forEach(xx => x.fillRect(xx, 62, 22, 34)); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }   // three la limita al massimo della scheda
function fnModel(o){
  const g = new THREE.Group(), cm = c => new THREE.MeshLambertMaterial({ color: c }), dq = o.dq;
  const box = (x0, x1, y0, y1, z0, z1, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), m); b.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); g.add(b); return b; };
  // pavimento in masegni (trachite) e fascia bianca di pietra d'Istria lungo la riva
  const mas = fnTex("mas"); mas.repeat.set(14 / 2.4, (dq + 6) / 2.4);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, dq + 6), new THREE.MeshLambertMaterial({ map: mas })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, .012, (dq - 6) / 2 - .3); g.add(fl);
  box(-7, 7, 0, .03, dq - .55, dq, cm(0xe8e3d8));
  // pontile di legno sull'acqua (a quota della riva, un po' più basso) con la cornice scura
  const wood = cm(0x8a6a4a), dark = cm(0x4a3422); box(-1.2, 7, -.12, -.04, dq, dq + 1.6, wood); box(-1.2, 7, -.3, -.12, dq + 1.5, dq + 1.65, dark); box(-1.2, 7, -.3, -.12, dq, dq + .1, dark);
  // fila di pali di legno oltre il pontile, altezze diverse
  const pm = cm(0x9b7b57), pm2 = cm(0x7d5f40); for (let i = 0; i < 12; i++){ const x = -.8 + i * .62, h = 1.1 + ((i * 37) % 7) * .12, p = new THREE.Mesh(new THREE.CylinderGeometry(.15, .17, h + 1.6, 8), i % 3 ? pm : pm2); p.position.set(x, (h + 1.6) / 2 + WL - 1.4 + .3, dq + 1.85); g.add(p); }
  // corrimano tubolare
  const steel = cm(0xb9bcbe); [1.6, 2.4].forEach(x => box(x - .025, x + .025, 0, .95, dq + .4, dq + .45, steel)); box(1.6, 2.4, .93, .97, dq + .4, dq + .45, steel);
  // gabbiotto di legno verniciato: zoccolo pieno, vetrate in alto coi montanti, tetto a padiglione con la gronda larga
  const legno = new THREE.MeshLambertMaterial({ map: fnTex("legno") }), cx = 0, cz = dq - 1.2, W = 2, D = 1.6;
  box(cx - W / 2, cx + W / 2, 0, 1.05, cz - D / 2, cz + D / 2, legno);
  const glass = new THREE.MeshLambertMaterial({ color: 0x5c6a72, transparent: true, opacity: .7 }); box(cx - W / 2 + .04, cx + W / 2 - .04, 1.05, 2.25, cz - D / 2 + .04, cz + D / 2 - .04, glass);
  [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, -1], [0, 1]].forEach(([sx, sz]) => box(cx + sx * W / 2 - .05, cx + sx * W / 2 + .05, 1.05, 2.25, cz + sz * D / 2 - .05, cz + sz * D / 2 + .05, dark));
  [-1, 1].forEach(sx => box(cx + sx * W / 2 - .05, cx + sx * W / 2 + .05, 1.05, 2.25, cz - .05, cz + .05, dark));
  box(cx - W / 2 - .02, cx + W / 2 + .02, 1.02, 1.1, cz - D / 2 - .02, cz + D / 2 + .02, dark); box(cx - W / 2 - .08, cx + W / 2 + .08, 2.25, 2.45, cz - D / 2 - .08, cz + D / 2 + .08, cm(0x5a3a22));
  const roof = new THREE.Mesh(new THREE.ConeGeometry(1.75, .55, 4, 1), cm(0x4c3322)); roof.rotation.y = Math.PI / 4; roof.scale.set(1.12, 1, .92); roof.position.set(cx, 2.72, cz); g.add(roof);
  box(cx - .08, cx + .08, 2.95, 3.15, cz - .08, cz + .08, cm(0x333333));   // lampeggiante sul tetto
  box(cx + W / 2 + .05, cx + W / 2 + .1, 1.4, 2.0, cz - .3, cz + .3, cm(0xd9e2e8));   // cartello bianco di lato
  // lampione grigio col cubo bianco delle pompe e il braccio della luce
  const lx = 4.2, lz = dq - .25, pole = new THREE.Mesh(new THREE.CylinderGeometry(.06, .08, 4.6, 8), cm(0x8f9396)); pole.position.set(lx, 2.3, lz); g.add(pole);
  const cubo = new THREE.Mesh(new THREE.BoxGeometry(.8, .7, .8), new THREE.MeshLambertMaterial({ map: fnTex("cubo") })); cubo.position.set(lx, 4.9, lz); g.add(cubo);
  box(lx, lx + 1.1, 4.0, 4.06, lz - .03, lz + .03, cm(0x8f9396)); box(lx + .7, lx + 1.25, 3.94, 4.04, lz - .12, lz + .12, cm(0xe8e8e2));
  // colonnina multipla (grigia sopra, bianca sotto, pistole verdi) e colonnina alta bianca
  const col = new THREE.MeshLambertMaterial({ map: fnTex("colonna") }); box(-4.2, -2.8, 0, 1.55, dq - 3.2, dq - 2.6, col);
  box(-4.25, -2.75, 1.55, 1.62, dq - 3.25, dq - 2.55, cm(0x7c8285));
  box(-1.9, -1.35, 0, 1.75, dq - 2.4, dq - 1.9, cm(0xf2f2f0)); box(-1.88, -1.37, 1.3, 1.62, dq - 2.41, dq - 1.89, cm(0x3a3f44));
  // ombrellone verde
  const um = new THREE.Mesh(new THREE.ConeGeometry(1.9, .55, 8, 1, true), new THREE.MeshLambertMaterial({ color: 0x1f6b3d, side: THREE.DoubleSide })); um.position.set(-3.2, 2.5, dq - 4.3); g.add(um);
  const up = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 2.5, 6), steel); up.position.set(-3.2, 1.25, dq - 4.3); g.add(up);
  // tubi neri per terra
  const hm = cm(0x161616); [[-2.6, dq - 2.2, 1.1, .4], [-.8, dq - .8, .9, 2.2], [1.2, dq - .3, .7, 4]].forEach(([x, z, r, a]) => { const t = new THREE.Mesh(new THREE.TorusGeometry(r, .035, 5, 20, Math.PI * 1.2), hm); t.rotation.set(-Math.PI / 2, 0, a); t.position.set(x, .04, z); g.add(t); });
  const out = bake(g); scene.add(out); return out;
}
// ogni 0,5 s: modelli dei distributori entro 350 m, e quello a cui puoi fare rifornimento (barca ferma entro 16 m)
function pumpTick(now){
  // i distributori si riposizionano a ogni fotogramma (la scena è centrata su di te): solo così stanno fermi
  if (now - (PUMP.t2 || 0) < 500){ if (PUMP.L){ const k = gmM(S.lat); for (const P of PUMP.L) if (P.g) P.g.position.set((P.lng - S.lng) * k.x, 0, -(P.lat - S.lat) * k.y); } return PUMP.near; } PUMP.t2 = now;
  const L = pumpList(), k = gmM(S.lat); let best = null, bd = 1e9;
  for (const P of L){ const e = (P.lng - S.lng) * k.x, n = (P.lat - S.lat) * k.y, d = Math.hypot(e, n); P.d = d;
    if (d < 350 && !P.g){ try{ if (isFN(P)){ const o = fnOrient(P); if (o){ P.g = fnModel(o); P.g.rotation.y = Math.PI - o.out * Math.PI / 180; } }   // Fondamente Nove: girato verso l'acqua
        else { P.g = pumpModel(P); P.g.rotation.y = Math.random() * 6.28; } }catch(err){ console.warn("distributore", err); } }
    if (P.g){ P.g.visible = d < 400; P.g.position.set(e, 0, -n); if (d > 900){ scene.remove(P.g); P.g.traverse(o => o.geometry && o.geometry.dispose()); P.g = null; } }
    const ref = S.boat ? S.boat : S; const dd = Math.hypot((P.lat - ref.lat) * k.y, (P.lng - ref.lng) * k.x);
    if (dd < bd){ bd = dd; best = P; } }
  const B = S.boat;
  PUMP.near = best && B && bd < 16 && Math.abs(B.v) < 1.4 ? (best.nearObj = best.nearObj || { pump: 1, P: best }) : null;
  return PUMP.near;
}
function pumpOpen(P){
  const B = S.boat || myBoat(); if (!B) return; fuelInit(B);
  const dsl = isDiesel(B), eur = pumpEur(P, dsl), perL = eur ? eur / EURO_SCHEO : null;
  const box = $("#shop"), body = $("#shopB"); $("#shopT").textContent = P.nome; $("#shopS").textContent = "Distributore · prezzi della mappa di clickVenice · 1 scheo = " + EURO_SCHEO + " €";
  $("#shopTabs").innerHTML = "";
  const paint = () => {
    const miss = Math.max(0, B.tank - B.fuel), cost = l => Math.max(1, Math.ceil(l * perL - 1e-9));
    const row = (l, lab) => l < .05 ? "" : `<div class="shRow"><div class="shN"><b>${lab}</b><small>${l.toFixed(1).replace(".", ",")} l · ${(l * eur).toFixed(2).replace(".", ",")} €</small></div><button class="shBuy" data-l="${l}" ${S.schei < cost(l) ? "disabled" : ""}>${cost(l) === 1 ? "1 scheo" : cost(l) + " schei"}</button></div>`;
    body.innerHTML = `<p class="shNote">La tua barca: <b>${esc2(B.name || "barca")}</b> · motore ${dsl ? "<b>diesel</b>: va a gasolio" : "<b>a benzina</b>"}. Serbatoio ${B.fuel.toFixed(1).replace(".", ",")} / ${B.tank} l.</p>` +
      (!eur ? `<p class="shNote" style="color:#ffb4b4">Questo distributore non ha un prezzo del ${dsl ? "gasolio" : "la benzina"}: qui non puoi fare rifornimento.</p>`
      : `<div class="shRow"><div class="shN"><b>${dsl ? "Gasolio" : "Benzina"} ${eur.toFixed(3).replace(".", ",")} €/l</b><small>= ${perL.toFixed(3).replace(".", ",")} schei al litro</small></div></div>` +
        (miss < .05 ? `<p class="shNote">Hai già il pieno.</p>` : row(miss, "Il pieno") + [5, 10, 20].filter(l => l < miss - .5).map(l => row(l, "+ " + l + " litri")).join("")));
    body.querySelectorAll(".shBuy").forEach(b => b.onclick = () => { const l = +b.dataset.l, c = cost(l); if (S.schei < c) return; addSchei(-c); B.fuel = Math.min(B.tank, B.fuel + l); fuelInit(B); fuelShow(); saveGame();
      hint(`Fatto: ${l.toFixed(1).replace(".", ",")} l di ${dsl ? "gasolio" : "benzina"}`, 2200); paint(); });
  };
  paint(); box.style.display = "flex";
}
const esc2 = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
// il cantiere (Google Maps 45.44711, 12.33382, Sacca della Misericordia vicino alla fermata Orto): facciata sull'acqua dall'angolo est A verso 298° (153 m, lato nord dell'edificio OSM 138804109), acqua a 28°; gru a CR metri da A
const SELVA = { id: "selva", name: "Cantiere Selva", sub: "Concessionario Selva Marine · Murano", who: "Luca, Cantiere Selva", sell: ["selva_motori", "selva_barche", "benzina"],
  A: { lat: 45.446748, lng: 12.334730 }, out: 298, len: 153, CR: 69 * 153 / 131, K: 153 / 131, g: null, ready: false, water: 28 };
SELVA.hook = gmOff(gmOff(SELVA.A, SELVA.out, SELVA.CR), SELVA.water, 4.2);
SELVA.foot = gmOff(gmOff(SELVA.A, SELVA.out, SELVA.CR + 2.2), SELVA.water, 1.1);   // sul pontile, accanto alla gru
SELVA.lat = SELVA.hook.lat; SELVA.lng = SELVA.hook.lng;
function selvaTex(kind){
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"); let s = kind.length * 977; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  if (kind === "brick"){ x.fillStyle = "#a89780"; x.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 256; y += 16) for (let i = -1; i < 9; i++){ const xx = i * 34 + (y / 16 % 2) * 17; const h = 14 + r() * 18, l = 30 + r() * 12;
      x.fillStyle = `hsl(${h} ${38 + r() * 18}% ${l}%)`; x.fillRect(xx + 1, y + 1, 32, 14); }
    for (let i = 0; i < 7; i++){ x.fillStyle = `rgba(205,190,165,${.25 + r() * .3})`; x.beginPath(); x.ellipse(r() * 256, r() * 256, 20 + r() * 40, 10 + r() * 25, r() * 3, 0, 7); x.fill(); } }
  else if (kind === "coppi"){ x.fillStyle = "#8f4a33"; x.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 16; i++){ x.fillStyle = `hsl(${13 + r() * 8} ${45 + r() * 15}% ${36 + r() * 10}%)`; x.fillRect(i * 16 + 2, 0, 12, 256); x.fillStyle = "rgba(0,0,0,.25)"; x.fillRect(i * 16 + 13, 0, 3, 256); }
    for (let y = 0; y < 256; y += 32){ x.fillStyle = "rgba(0,0,0,.2)"; x.fillRect(0, y, 256, 3); }
    for (let i = 0; i < 30; i++){ x.fillStyle = `rgba(70,70,60,${r() * .25})`; x.fillRect(r() * 256, r() * 256, 16, 20 + r() * 40); } }
  else { x.fillStyle = "#b5b0a4"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 900; i++){ const v = 150 + r() * 60; x.fillStyle = `rgba(${v},${v - 4},${v - 12},.35)`; x.fillRect(r() * 256, r() * 256, 3 + r() * 9, 3 + r() * 9); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
function selvaModel(){
  const CRM = 69, G = new THREE.Group(), TX = { brick: selvaTex("brick"), coppi: selvaTex("coppi"), intonaco: selvaTex("intonaco") };
  const tm = k => new THREE.MeshLambertMaterial({ map: TX[k] }), cm = c => new THREE.MeshLambertMaterial({ color: c });
  const M = { brick: tm("brick"), coppi: tm("coppi"), into: tm("intonaco") };
  // scatola con UV in metri (una piastrella ogni 2,5 m): x lungo la riva, z verso terra (negativo), fronte sull'acqua a z = 0
  const box = (x0, x1, d, h, mat, y0 = 0, z0 = 0) => { const w = x1 - x0, g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, U = 2.5;
    const f = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]]; for (let i = 0; i < 24; i++){ const [a, b] = f[i >> 2]; uv.setXY(i, uv.getX(i) * a / U, uv.getY(i) * b / U); }
    const m = new THREE.Mesh(g, mat); m.position.set(x0 + w / 2, y0 + h / 2, z0 - d / 2); G.add(m); return m; };
  const uvm = g => { const p = g.attributes.position, uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++){ uv[i * 2] = (p.getX(i) + p.getZ(i)) / 2.5; uv[i * 2 + 1] = p.getY(i) / 2.5; } g.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); return g; };
  // tetto a due falde con la gronda verso l'acqua (colmo parallelo alla riva)
  const roofLong = (x0, x1, d, h, rise) => { const sh = new THREE.Shape(); sh.moveTo(-.5, h); sh.lineTo(d + .5, h); sh.lineTo(d / 2, h + rise); sh.lineTo(-.5, h);
    const g = new THREE.ExtrudeGeometry(sh, { depth: x1 - x0 + .6, bevelEnabled: false }); g.rotateY(Math.PI / 2); g.translate(x0 - .3, 0, 0);
    const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) * 1); const m = new THREE.Mesh(uvm(g), M.coppi); m.scale.z = 1; G.add(m);
    // il timpano (muro sotto le falde, alle due teste)
    [x0, x1].forEach(xx => { const s2 = new THREE.Shape(); s2.moveTo(0, h); s2.lineTo(d, h); s2.lineTo(d / 2, h + rise - .05); const g2 = new THREE.ShapeGeometry(s2); g2.rotateY(Math.PI / 2); g2.translate(xx + (xx === x0 ? -.01 : .01), 0, 0);
      const t = new THREE.Mesh(uvm(g2), M.brick); t.material.side = THREE.DoubleSide; G.add(t); });
    return m; };
  // tetto a capanna con il timpano verso l'acqua (colmo perpendicolare alla riva)
  const roofGable = (x0, x1, d, h, rise, wall) => { const w = x1 - x0, sh = new THREE.Shape(); sh.moveTo(-.4, h); sh.lineTo(w + .4, h); sh.lineTo(w / 2, h + rise); sh.lineTo(-.4, h);
    const g = new THREE.ExtrudeGeometry(sh, { depth: d + .6, bevelEnabled: false }); g.translate(x0, 0, -d - .3); G.add(new THREE.Mesh(uvm(g), M.coppi));
    const s2 = new THREE.Shape(); s2.moveTo(0, h); s2.lineTo(w, h); s2.lineTo(w / 2, h + rise - .08); const g2 = new THREE.ShapeGeometry(s2); g2.translate(x0, 0, .01); G.add(new THREE.Mesh(uvm(g2), wall)); };
  const flat = (x, y, w, h, c, z = .04) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, .06), cm(c)); m.position.set(x, y + h / 2, z); G.add(m); return m; };
  // zoccolo di pietra con la riga scura dell'acqua alta
  box(29, 131, .25, .55, cm(0xcfc8b8), 0, .25); box(29, 131, .27, .14, cm(0x3d4a3c), 0, .27);
  // 1) la testa est (0-29 m) è il Cantiere Biasin: lo disegna biaModel
  // 2) capannone lungo e basso (29-80 m): muro di mattoni, tetto di coppi verso l'acqua, porta grigia, porta scura del rimessaggio con la gru
  box(29, 80, 14, 4.7, M.brick); roofLong(29, 80, 14, 4.7, 1.9);
  flat(45, 0, 1.6, 2.6, 0x9aa1a5); flat(CRM, 0, 4.4, 4.5, 0x141414, .05); flat(CRM, 4.2, 4.8, .35, 0x3a2d22, .08);
  [[52, 2.6], [55, 2.5], [58, 2.6]].forEach(([x, y]) => { const t = new THREE.Mesh(new THREE.TorusGeometry(.32, .09, 8, 18), cm(0xd8321e)); t.position.set(x, y, .16); G.add(t); });
  flat(63, 2.5, 1, .6, 0xffffff); flat(63, 2.65, .8, .3, 0xc62828, .08); flat(76, 2.4, 1.2, .55, 0xffffff); flat(78.5, 2.1, .7, .7, 0xd9c23a);
  const lad = new THREE.Group(); for (let i = 0; i < 6; i++){ const r = new THREE.Mesh(new THREE.BoxGeometry(.5, .04, .04), cm(0xcccccc)); r.position.set(0, .2 + i * .3, 0); lad.add(r); }
  [-.25, .25].forEach(x => { const s = new THREE.Mesh(new THREE.BoxGeometry(.04, 1.9, .04), cm(0xcccccc)); s.position.set(x, .95, 0); lad.add(s); }); lad.position.set(CRM + 3.2, -1.2, 2.05); G.add(lad);
  // 3) corpo in mattoni con il portone verde (80-101 m)
  box(80, 101, 13, 5.6, M.brick); roofGable(80, 101, 13, 5.6, 2.4, M.brick); flat(90.5, 0, 3.6, 4.4, 0x2f5a3a); flat(90.5, 4.4, 4, .25, 0x8a8f8a);
  // 4) capannoni intonacati con i portoni verdi (101-131 m)
  box(101, 116, 14, 6.2, M.into); roofGable(101, 116, 14, 6.2, 2.6, M.into); flat(108.5, 0, 4.2, 4.8, 0x2f5a3a); flat(108.5, 4.8, 4.6, .3, 0xdedbd2);
  flat(104, 2.5, 1, .9, 0xbac3bf); box(116, 131, 14, 6.4, M.into); roofGable(116, 131, 14, 6.4, 2.6, M.into); flat(123.5, 0, 4.2, 4.8, 0x2f5a3a); flat(123.5, 4.8, 4.6, .3, 0xdedbd2);
  // tetti dietro più alti, coi lucernari (come nella foto)
  box(88, 128, 16, 7.4, M.into, 0, -14); roofGable(88, 128, 16, 7.4, 1.4, M.into); box(95, 120, .3, 1.2, cm(0x6f8189), 6.4, -14.2);
  // pontile di legno sui pali lungo la riva (dal capannone lungo fino in fondo)
  const wood = cm(0x6e5338), pole = cm(0x7d6a55), dk = new THREE.Mesh(new THREE.BoxGeometry(131 - 34, .14, 1.8), wood); dk.position.set((34 + 131) / 2, .03, 1.1); G.add(dk);
  const pg = new THREE.CylinderGeometry(.11, .13, 2.2, 7); for (let x = 34; x <= 131; x += 2.2) [.3, 1.9].forEach(z => { const p = new THREE.Mesh(pg, pole); p.position.set(x, -.95, z); G.add(p); });
  const tg = new THREE.CylinderGeometry(.1, .13, 3.6, 7); for (let x = 36; x <= 131; x += 6.6){ const p = new THREE.Mesh(tg, pole); p.position.set(x + (x % 3), .3, 2.15); G.add(p); }
  // la gru del rimessaggio: colonna e braccio azzurri sulla porta, braccio sopra l'acqua, carrucola e gancio gialli
  const blu = cm(0x2a62b8), gr = new THREE.Group(); gr.position.set(CRM - 2.7, 0, .35);
  const col = new THREE.Mesh(new THREE.BoxGeometry(.28, 5.8, .28), blu); col.position.y = 2.9; gr.add(col);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(.22, .3, 4.6), blu); arm.position.set(0, 5.55, 2.1); gr.add(arm);
  const br = new THREE.Mesh(new THREE.BoxGeometry(.12, .12, 3), blu); br.position.set(0, 4.5, 1.05); br.rotation.x = .78; gr.add(br);
  const tr = new THREE.Mesh(new THREE.BoxGeometry(.4, .35, .5), cm(0xf2c230)); tr.position.set(0, 5.25, 3.85); gr.add(tr);
  const ca = new THREE.Mesh(new THREE.CylinderGeometry(.015, .015, 3, 4), cm(0x222222)); ca.position.set(0, 3.6, 3.85); gr.add(ca);
  const hk = new THREE.Mesh(new THREE.TorusGeometry(.14, .045, 6, 12, 4.4), cm(0xf2c230)); hk.position.set(0, 2.05, 3.85); gr.add(hk);
  const fa = new THREE.Mesh(new THREE.BoxGeometry(2.6, .07, .07), cm(0xd8d8d8)); fa.position.set(2.7, 1.9, 3.85); fa.rotation.y = 0; gr.add(fa);   // bilancino delle cinghie
  [1.6, 3.8].forEach(x => { const s = new THREE.Mesh(new THREE.BoxGeometry(.06, 1.6, .06), cm(0x1d4e89)); s.position.set(x, 1.1, 3.85); gr.add(s); });
  G.add(gr);
  // insegna
  const c = document.createElement("canvas"); c.width = 512; c.height = 128; const x = c.getContext("2d"); x.fillStyle = "#f6f6f2"; x.fillRect(0, 0, 512, 128);
  x.fillStyle = "#2f6b5a"; x.fillRect(0, 96, 512, 32); x.fillStyle = "#123"; x.font = "bold 62px system-ui"; x.textAlign = "center"; x.fillText("CANTIERE SELVA", 256, 74);
  x.fillStyle = "#fff"; x.font = "600 22px system-ui"; x.fillText("SELVA MARINE · RIMESSAGGIO · BENZINA", 256, 120);
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(6, 1.5), new THREE.MeshLambertMaterial({ map: new THREE.CanvasTexture(c) })); sg.position.set(CRM - 7.5, 3.3, .08); G.add(sg);
  // tutto lungo quanto la facciata vera (il disegno è fatto su 131 m); dietro, il resto del cantiere con la sua pianta di OSM (way 138804109), più basso
  const OUT = new THREE.Group(); G.scale.x = SELVA.K; OUT.add(G);
  const k = gmM(SELVA.A.lat), ro = SELVA.out * Math.PI / 180, rw = SELVA.water * Math.PI / 180, sh = new THREE.Shape();
  // la testa est (34 m dalla punta A, 57 m verso terra) è il Cantiere Biasin: la pianta qui si ferma al suo muro destro e al suo fondo
  const fpP = SELVA_FP.map(([la, lo]) => { const e = (lo - SELVA.A.lng) * k.x, n = (la - SELVA.A.lat) * k.y; return [e * Math.sin(ro) + n * Math.cos(ro), e * Math.sin(rw) + n * Math.cos(rw)]; });
  const iA = SELVA_FP.findIndex(([la, lo]) => la === 45.446748 && lo === 12.334731); if (iA > 0) fpP.splice(iA - 1, 3, [34.2, .1], [34.2, -57.4]);
  fpP.forEach(([x, z], i) => i ? sh.lineTo(x, z) : sh.moveTo(x, z));
  const fg = new THREE.ExtrudeGeometry(sh, { depth: 4.2, bevelEnabled: false }); fg.rotateX(Math.PI / 2); fg.translate(0, 4.2, 0);
  const p = fg.attributes.position, uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++){ uv[i * 2] = (p.getX(i) + p.getZ(i)) / 2.5; uv[i * 2 + 1] = (p.getY(i) + p.getZ(i) * .3) / 2.5; } fg.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  OUT.add(new THREE.Mesh(fg, [new THREE.MeshLambertMaterial({ map: TX.coppi }), M.brick]));
  return OUT;
}
const SELVA_FP = [[45.446826,12.332687],[45.446863,12.332715],[45.446862,12.332721],[45.446896,12.332742],[45.4469,12.332744],[45.446902,12.332739],[45.44711,12.332897],[45.447086,12.332964],[45.447205,12.333056],[45.447243,12.333086],[45.4473,12.332934],[45.447398,12.333007],[45.447339,12.333166],[45.447293,12.333288],[45.44726,12.333371],[45.447192,12.333549],[45.447136,12.33369],[45.447016,12.334017],[45.446966,12.33415],[45.44692,12.334272],[45.446793,12.334611],[45.446748,12.334731],[45.446305,12.334315],[45.44636,12.334198],[45.446311,12.334151],[45.44633,12.334111],[45.446261,12.334046],[45.446329,12.333896],[45.446219,12.333795],[45.446153,12.333737],[45.446131,12.333716],[45.445972,12.333572],[45.445915,12.333521],[45.445917,12.333517],[45.445813,12.333425],[45.44575,12.33337],[45.445795,12.33327],[45.445847,12.333311],[45.445841,12.333326],[45.445852,12.333335],[45.446015,12.333472],[45.446023,12.333457],[45.446031,12.333464],[45.446083,12.333511],[45.446215,12.333631],[45.446321,12.333728],[45.446575,12.33396],[45.446625,12.334005],[45.446658,12.33392],[45.446669,12.333891],[45.446717,12.333767],[45.446928,12.333943],[45.446953,12.333882],[45.446738,12.333709],[45.446516,12.33353],[45.446498,12.333575],[45.446479,12.333622],[45.446379,12.333542],[45.446392,12.333512],[45.446402,12.333491],[45.44642,12.333505],[45.446497,12.333318],[45.446465,12.333294],[45.446484,12.333244],[45.446516,12.33327],[45.446539,12.333214],[45.446443,12.333133],[45.446479,12.333032],[45.44651,12.333055],[45.446523,12.333018],[45.44656,12.333047],[45.446553,12.333067],[45.446695,12.333178],[45.446708,12.333142],[45.44666,12.333107],[45.446688,12.333036],[45.44669,12.333037]];

function selvaBuild(){
  const g = selvaModel(), out = bake(g); SELVA.g = out; scene.add(out); out.rotation.y = (90 - SELVA.out) * Math.PI / 180;
  // pontile percorribile (come le passerelle della darsena)
  const c = gmOff(gmOff(SELVA.A, SELVA.out, (34 + 131) / 2 * SELVA.K), SELVA.water, 1.1); PIERS.push({ lat: c.lat, lng: c.lng, out: SELVA.out, hl: (131 - 34) / 2 * SELVA.K, hw: .9 });
  // gli edifici della mappa sotto i capannoni si nascondono (la striscia lungo la riva, 0-14 m verso terra)
  const P = SELVA_FP.concat([SELVA_FP[0]]).map(([la, lo]) => [lo, la]);   // il cantiere della mappa si nasconde tutto: lo ridisegna il gioco
  GTVH.selva = [{ type: "Polygon", coordinates: [P] }]; hideApply();
  if (NPC.src) try{ SELVA.npc = npcMake("ped", 7); SELVA.npc.root.visible = true; }catch(e){}
  SELVA.ready = true;
}
function selvaTick(dt){
  const k = gmM(S.lat), e = (SELVA.A.lng - S.lng) * k.x, n = (SELVA.A.lat - S.lat) * k.y, d = Math.hypot(e, n);
  if (!SELVA.g){ if (d < 500) selvaBuild(); return null; }
  SELVA.g.position.set(e, 0, -n); SELVA.g.visible = d < 650;
  if (SELVA.npc){ const N = SELVA.npc, f = SELVA.foot, fe = (f.lng - S.lng) * k.x, fn = (f.lat - S.lat) * k.y, fd = Math.hypot(fe, fn); N.root.visible = fd < 90;
    if (N.root.visible){ N.root.position.set(fe, .1, -fn); const face = fd < 8 ? (Math.atan2(-fe, -fn) * 180 / Math.PI + 360) % 360 : SELVA.water; N.root.rotation.y = Math.PI - face * Math.PI / 180; npcW(N, { idle: 1 }, dt); N.mixer.update(dt); } }
  // ormeggiato sotto la gru: barca quasi ferma col centro entro 4,5 m dal gancio
  const H = SELVA.hook, near = B => B && Math.hypot((B.lat - H.lat) * k.y, (B.lng - H.lng) * k.x) < 4.5;
  if (S.boat) return near(S.boat) && Math.abs(S.boat.v) < 1.3 ? "boat" : null;
  const mb = myBoat(), fd = Math.hypot((SELVA.foot.lat - S.lat) * k.y, (SELVA.foot.lng - S.lng) * k.x);
  return fd < 5 && !S.cl && near(mb) ? "foot" : null;
}
function selvaEnter(){
  const B = S.boat;
  if (B){ B.v = B.thr = 0; B.lat = SELVA.hook.lat; B.lng = SELVA.hook.lng; B.h = SELVA.out; B.home = { lat: B.lat, lng: B.lng, h: B.h }; B.pier = SELVA.foot;
    boardToggle(); S.lat = SELVA.foot.lat; S.lng = SELVA.foot.lng; S.hdg = S.yaw = (SELVA.water + 180) % 360; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
    hint("Ormeggiato sotto la gru del Cantiere Selva", 2600); }
  shopOpen(SELVA);
}
// motore Selva sui modelli di meBarca senza motore proprio: si disegna il fuoribordo Yamaha e lo si ridipinge col bianco Selva (via scritte e loghi)
function selvaCowl(m){ m.traverse(o => { if (!o.userData || !o.userData.ob) return; let n = 0; const kill = [];
  o.traverse(x => { if (!x.isMesh || !x.material) return; const mt = Array.isArray(x.material) ? x.material[0] : x.material;
    if (mt.map){ kill.push(x); return; } if (x.geometry && x.geometry.type === "ExtrudeGeometry" && n < 2){ x.material = mt.clone(); x.material.color = new THREE.Color(n ? "#2f6b5a" : "#f1f1f1"); n++; } });
  kill.forEach(x => x.parent && x.parent.remove(x)); }); }

/* ---------- Cantieri Biasin (Fondamenta Gasparo Contarini 3535, sulla laguna nord, dalle foto di Pietro): è la testa est del blocco del Cantiere Selva
   (dall'angolo A della facciata, 34 m verso 298°, 58 m verso terra a 208°, il muro sinistro lungo il lato OSM della way 138804109).
   Fuori: facciata d'intonaco ocra con lo zoccolo di mattoni, scritta CANTIERI BIASIN a sinistra, tetto a padiglione di coppi, tre campate:
   la bocca scura della darsena interna con le rotaie del paranco, due grandi vetrate coi telai grigi; pali in acqua, pontiletto di legno, barchetta bianca.
   Dentro (si entra dalle vetrate a piedi o ormeggiandosi davanti alla darsena): darsena interna con banchina e bordo d'acciaio, paranco rosso con le fasce,
   parete di tavole con lo striscione YAMAHA, la bandiera di San Marco, porta, finestra, estintore, tavolo e sedia; porta verde con l'USCITA e panca;
   salone del rimessaggio con capriate d'acciaio, lamiera coi lucernari, colonne, carroponte rosso coi comandi gialli, barche coperte coi teloni blu e bianchi,
   fuoribordi Yamaha e Mercury; capannone lungo con capriate di legno, pilastri di mattoni, finestroni a destra, barche sui carrelli (la rossa col Selva,
   la bianca con la riga rossa). Coordinate locali: x lungo la facciata da A (rotta 298), d verso terra (rotta 208); nel modello X = x, Z = −d. ---------- */
const BIA = { in: false, g: null, roof: null, A: { lat: 45.446748, lng: 12.334730 }, out: 298, inl: 208, water: 28, W: 34, D: 58, walls: [], solid: [], v0: null };
const biaXl = d => 5.5 * d / 58;   // il muro sinistro segue il lato della pianta OSM
function biaLocal(p){ const k = gmM(BIA.A.lat), e = (p.lng - BIA.A.lng) * k.x, n = (p.lat - BIA.A.lat) * k.y, ro = BIA.out * Math.PI / 180, ri = BIA.inl * Math.PI / 180;
  return { x: e * Math.sin(ro) + n * Math.cos(ro), d: e * Math.sin(ri) + n * Math.cos(ri) }; }
const biaWorld = (x, d) => gmOff(gmOff(BIA.A, BIA.out, x), BIA.inl, d);
BIA.walls = [[0, 0, 34, 0], [0, 0, 5.5, 58], [34, 0, 34, 58], [5.5, 58, 34, 58], [13, 0, 13, 11.4], [13, 12.6, 13, 24],
  [biaXl(24), 24, 6, 24], [7.2, 24, 13, 24], [13, 24, 18, 24], [29, 24, 34, 24]];
function biaBlocked(p){ const { x, d } = biaLocal(p), r = .26;
  if (d < r || d > BIA.D - r || x < biaXl(d) + r || x > BIA.W - r) return true;
  for (const [x0, z0, x1, z1] of BIA.walls){ const dx = x1 - x0, dz = z1 - z0, L = dx * dx + dz * dz, t = Math.max(0, Math.min(1, ((x - x0) * dx + (d - z0) * dz) / L));
    if (Math.hypot(x - (x0 + t * dx), d - (z0 + t * dz)) < r + .12) return true; }
  for (const [a, b, c, e] of BIA.solid) if (x > a - .2 && x < c + .2 && d > b - .2 && d < e + .2) return true;
  return false; }
function biaTex(kind){
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"); let s = kind.length * 4241 + 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  if (kind === "ocra"){ x.fillStyle = "#d3a25a"; x.fillRect(0, 0, 256, 256);   // intonaco ocra un po' scrostato e dilavato
    for (let i = 0; i < 1400; i++){ const v = r(); x.fillStyle = v < .5 ? `rgba(236,190,118,${.15 + r() * .2})` : `rgba(160,110,50,${.08 + r() * .14})`; x.fillRect(r() * 256, r() * 256, 2 + r() * 14, 2 + r() * 10); }
    for (let i = 0; i < 10; i++){ x.fillStyle = `rgba(120,85,45,${.06 + r() * .08})`; x.fillRect(r() * 256, 0, 4 + r() * 10, 256); } }
  else if (kind === "cemento"){ x.fillStyle = "#a9a7a1"; x.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 1600; i++){ const v = 140 + r() * 60; x.fillStyle = `rgba(${v},${v},${v - 6},.35)`; x.fillRect(r() * 256, r() * 256, 2 + r() * 6, 2 + r() * 6); }
    for (let i = 0; i < 6; i++){ x.fillStyle = `rgba(70,66,58,${.08 + r() * .1})`; x.beginPath(); x.ellipse(r() * 256, r() * 256, 10 + r() * 40, 6 + r() * 26, r() * 3, 0, 7); x.fill(); }
    x.strokeStyle = "rgba(60,60,60,.45)"; x.lineWidth = 2; x.strokeRect(0, 0, 256, 256); }
  else if (kind === "assi"){ for (let i = 0; i < 8; i++){ x.fillStyle = `hsl(${24 + r() * 8} ${32 + r() * 14}% ${30 + r() * 12}%)`; x.fillRect(i * 32, 0, 32, 256);
      x.fillStyle = "rgba(25,14,6,.55)"; x.fillRect(i * 32 + 30, 0, 2, 256); x.strokeStyle = "rgba(30,18,8,.25)"; for (let j = 0; j < 4; j++){ x.beginPath(); x.moveTo(i * 32 + 5 + j * 6 + r() * 3, 0); x.lineTo(i * 32 + 5 + j * 6 + r() * 3, 256); x.stroke(); } } }
  else if (kind === "lamiera"){ x.fillStyle = "#b8bcbf"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 16; i++){ const g = x.createLinearGradient(i * 16, 0, i * 16 + 16, 0); g.addColorStop(0, "#8f9599"); g.addColorStop(.5, "#d2d6d8"); g.addColorStop(1, "#8f9599"); x.fillStyle = g; x.fillRect(i * 16, 0, 16, 256); } }
  else if (kind === "pietra"){ x.fillStyle = "#c9c2b2"; x.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 64) for (let i = -1; i < 3; i++){ x.strokeStyle = "rgba(90,85,75,.5)"; x.lineWidth = 2; x.strokeRect(i * 128 + (y / 64 % 2) * 64, y, 128, 64); }
    for (let i = 0; i < 500; i++){ x.fillStyle = `rgba(120,115,100,${r() * .2})`; x.fillRect(r() * 256, r() * 256, 3, 3); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t; }
const biaLabelCache = {};
function biaLabel(txt, bg, fg, w = 256, h = 64, font = "900 40px system-ui"){ const key = [txt, bg, fg, w, h, font].join("|"); if (biaLabelCache[key]) return biaLabelCache[key];
  const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d"); if (bg){ x.fillStyle = bg; x.fillRect(0, 0, w, h); }
  x.fillStyle = fg; x.font = font; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(txt, w / 2, h / 2 + 2);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return (biaLabelCache[key] = t); }
// barca semplice: pianta a punta estrusa (opera viva più stretta), riga, telone, fuoribordo con la scritta; poppa in x = 0, prua verso +x, chiglia a y = 0
function biaBoat(o){
  const G = new THREE.Group(), L = o.L, B = o.B, H = o.H || .95, cm = c => new THREE.MeshLambertMaterial({ color: c });
  const plan = (l, b) => { const s = new THREE.Shape(); s.moveTo(0, -b / 2); s.lineTo(l * .55, -b / 2); s.quadraticCurveTo(l * .92, -b * .42, l, 0); s.quadraticCurveTo(l * .92, b * .42, l * .55, b / 2); s.lineTo(0, b / 2); s.lineTo(0, -b / 2); return s; };
  const ext = (l, b, h, y, col, sx = 0) => { const g = new THREE.ExtrudeGeometry(plan(l, b), { depth: h, bevelEnabled: true, bevelSize: .06, bevelThickness: .06, bevelSegments: 2 }); g.rotateX(-Math.PI / 2); g.translate(sx, y, 0);
    const m = new THREE.Mesh(g, typeof col === "number" ? cm(col) : col); G.add(m); return m; };
  ext(L * .9, B * .72, H * .42, 0, o.bottom || o.col, L * .03); ext(L, B, H * .58, H * .4, o.col);
  if (o.stripe) ext(L * 1.002, B * 1.02, .12, H * .72, o.stripe, -.001);
  if (o.cover){ const g = new THREE.ExtrudeGeometry(plan(L * .97, B * .98), { depth: .34, bevelEnabled: true, bevelSize: .12, bevelThickness: .16, bevelSegments: 3 }); g.rotateX(-Math.PI / 2); g.translate(L * .015, H + .04, 0); G.add(new THREE.Mesh(g, cm(o.cover)));
    for (let i = 1; i < 4; i++){ const t = new THREE.Mesh(new THREE.BoxGeometry(.03, .05, B * 1.08), cm(0xe8e2d2)); t.position.set(L * i / 4.2, H + .42, 0); G.add(t); } }
  else { const dk = new THREE.Mesh(new THREE.BoxGeometry(L * .55, .06, B * .82), cm(o.deck || 0xe9e6dc)); dk.position.set(L * .38, H + .03, 0); G.add(dk);
    const cs = new THREE.Mesh(new THREE.BoxGeometry(.5, .7, B * .5), cm(o.col)); cs.position.set(L * .55, H + .35, 0); G.add(cs);
    const ws = new THREE.Mesh(new THREE.BoxGeometry(.06, .35, B * .52), new THREE.MeshLambertMaterial({ color: 0x5d7480, transparent: true, opacity: .55 })); ws.position.set(L * .61, H + .85, 0); ws.rotation.z = -.5; G.add(ws); }
  if (o.eng) biaOutboard(G, o.eng, H, o.engScale || 1);
  return G; }
function biaOutboard(G, e, H, k = 1, standing){
  const cm = c => new THREE.MeshLambertMaterial({ color: c }), E = new THREE.Group(), col = e === "mercury" ? 0x16181a : e === "selva" ? 0xf1f1f1 : 0x3f4448;
  const cowl = new THREE.Mesh(new THREE.BoxGeometry(.5, .55, .42), cm(col)); cowl.position.set(0, .28, 0); E.add(cowl);
  const cap = new THREE.Mesh(new THREE.BoxGeometry(.46, .1, .38), cm(col)); cap.position.set(-.02, .6, 0); E.add(cap);
  const txt = e === "mercury" ? "MERCURY" : e === "selva" ? "SELVA" : "YAMAHA", tex = biaLabel(txt, null, e === "selva" ? "#2f6b5a" : "#ffffff", 256, 64, "900 46px system-ui");
  [1, -1].forEach(sd => { const p = new THREE.Mesh(new THREE.PlaneGeometry(.44, .11), new THREE.MeshLambertMaterial({ map: tex, transparent: true, opacity: .98 })); p.position.set(0, .34, sd * .215); if (sd < 0) p.rotation.y = Math.PI; E.add(p); });
  if (e === "yamaha"){ const b = new THREE.Mesh(new THREE.BoxGeometry(.5, .05, .425), cm(0x1d3f8f)); b.position.set(0, .14, 0); E.add(b); }
  const sh = new THREE.Mesh(new THREE.BoxGeometry(.14, .75 * k, .12), cm(e === "mercury" ? 0x22252a : 0x6c7378)); sh.position.set(.05, -.38 * k, 0); E.add(sh);
  const lo = new THREE.Mesh(new THREE.BoxGeometry(.34, .14, .1), cm(e === "mercury" ? 0x22252a : 0x6c7378)); lo.position.set(.08, -.78 * k, 0); E.add(lo);
  const pr = new THREE.Mesh(new THREE.CylinderGeometry(.13, .13, .03, 3), cm(0x9aa0a4)); pr.rotation.z = Math.PI / 2; pr.position.set(-.12, -.8 * k, 0); E.add(pr);
  E.scale.setScalar(k); E.position.set(standing ? 0 : -.28, standing ? .8 * k + .1 : H + .02, 0); G.add(E); return E; }
function biaModel(){
  const G = new THREE.Group(), R = new THREE.Group(), cm = c => new THREE.MeshLambertMaterial({ color: c }), solid = BIA.solid; solid.length = 0;
  const T = { ocra: biaTex("ocra"), cem: biaTex("cemento"), assi: biaTex("assi"), lam: biaTex("lamiera"), pietra: biaTex("pietra"), brick: selvaTex("brick"), coppi: selvaTex("coppi") };
  const M = {}; Object.keys(T).forEach(k => M[k] = new THREE.MeshLambertMaterial({ map: T[k] }));
  const U = 2.5;
  // scatola da x0..x1, d0..d1 (d verso terra), y0..y0+h, UV in metri
  const box = (x0, x1, d0, d1, y0, h, mat, par = G, tile = U) => { const w = x1 - x0, dd = d1 - d0, g = new THREE.BoxGeometry(w, h, dd), uv = g.attributes.uv;
    const f = [[dd, h], [dd, h], [w, dd], [w, dd], [w, h], [w, h]]; for (let i = 0; i < 24; i++){ const [a, b] = f[i >> 2]; uv.setXY(i, uv.getX(i) * a / tile, uv.getY(i) * b / tile); }
    const m = new THREE.Mesh(g, typeof mat === "number" ? cm(mat) : mat); m.position.set((x0 + x1) / 2, y0 + h / 2, -(d0 + d1) / 2); par.add(m); return m; };
  // muro lungo un segmento (x0,d0)-(x1,d1)
  const seg = (x0, d0, x1, d1, y0, h, th, mat, par = G, tile = U) => { const L = Math.hypot(x1 - x0, d1 - d0), g = new THREE.BoxGeometry(L, h, th), uv = g.attributes.uv;
    const f = [[th, h], [th, h], [L, th], [L, th], [L, h], [L, h]]; for (let i = 0; i < 24; i++){ const [a, b] = f[i >> 2]; uv.setXY(i, uv.getX(i) * a / tile, uv.getY(i) * b / tile); }
    const m = new THREE.Mesh(g, typeof mat === "number" ? cm(mat) : mat); m.position.set((x0 + x1) / 2, y0 + h / 2, -(d0 + d1) / 2); m.rotation.y = Math.atan2(d1 - d0, x1 - x0); par.add(m); return m; };
  const plane = (x0, x1, d0, d1, y, mat, down, par = G, tile = U) => { const g = new THREE.PlaneGeometry(x1 - x0, d1 - d0); g.rotateX(down ? Math.PI / 2 : -Math.PI / 2); const uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (x1 - x0) / tile, uv.getY(i) * (d1 - d0) / tile); const m = new THREE.Mesh(g, mat); m.position.set((x0 + x1) / 2, y, -(d0 + d1) / 2); par.add(m); return m; };
  // cartello verticale su un muro: piano rivolto verso −d (verso la laguna) o verso ±x
  const sign = (x, d, y, w, h, tex, face, par = G) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: tex, transparent: true, opacity: .98 }));
    m.position.set(x, y, -d); m.rotation.y = face === "-d" ? 0 : face === "+d" ? Math.PI : face === "+x" ? Math.PI / 2 : -Math.PI / 2; par.add(m); return m; };
  const EH = 7.6, SH = 6.2, red = 0xc8201e, steel = 0x8d969c, grey = 0x8d949a, glass = new THREE.MeshLambertMaterial({ color: 0x3e525c, transparent: true, opacity: .55 }), wood = cm(0x6e5338), yel = 0xf2c230;

  /* ===== pavimenti, acqua della darsena interna ===== */
  { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(34, 0); sh.lineTo(34, -58); sh.lineTo(5.5, -58); sh.lineTo(0, 0);
    const hole = new THREE.Path(); hole.moveTo(3.5, 0); hole.lineTo(3.5, -19); hole.lineTo(9.5, -19); hole.lineTo(9.5, 0); hole.lineTo(3.5, 0);
    // il pavimento lascia il buco della darsena: la forma dalla bocca va dentro, quindi si fa il contorno esterno passando dalla darsena
    const fl = new THREE.Shape(); fl.moveTo(0, 0); fl.lineTo(3.5, 0); fl.lineTo(3.5, -19); fl.lineTo(9.5, -19); fl.lineTo(9.5, 0); fl.lineTo(34, 0); fl.lineTo(34, -58); fl.lineTo(5.5, -58); fl.lineTo(0, 0);
    const g = new THREE.ShapeGeometry(fl); g.rotateX(Math.PI / 2); const p = g.attributes.position, uv = new Float32Array(p.count * 2);
    for (let i = 0; i < p.count; i++){ uv[i * 2] = p.getX(i) / 3; uv[i * 2 + 1] = p.getZ(i) / 3; } g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    const m = new THREE.Mesh(g, M.cem); m.position.y = .03; G.add(m); }
  plane(3.5, 9.5, -1.5, 19, WL + .03, new THREE.MeshLambertMaterial({ color: 0x2f7177 }));   // acqua (anche appena fuori dalla bocca)
  // muri della darsena (pietra) giù fino all'acqua e bordo d'acciaio della banchina
  [[3.5, 0, 3.5, 19], [9.5, 0, 9.5, 19], [3.5, 19, 9.5, 19]].forEach(([a, b, c, d]) => { seg(a, b, c, d, -1.1, 1.13, .12, M.pietra); seg(a, b, c, d, -.02, .07, .2, 0x3c4146); });
  for (let d = 2; d < 19; d += 4){ [3.62, 9.38].forEach(x => { const f = new THREE.Mesh(new THREE.CylinderGeometry(.18, .18, .5, 10), cm(0x1b1b1b)); f.rotation.x = Math.PI / 2; f.position.set(x, -.2, -d); G.add(f); }); }   // parabordi
  [[9.9, 4], [9.9, 12], [3.1, 8]].forEach(([x, d]) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(.09, .12, .35, 8), cm(0x2a2a2a)); b.position.set(x, .2, -d); G.add(b); });   // bitte
  { const lad = new THREE.Group(); for (let i = 0; i < 6; i++){ const r = new THREE.Mesh(new THREE.BoxGeometry(.04, .04, .5), cm(0xb8b8b8)); r.position.set(0, -.15 - i * .28, 0); lad.add(r); }
    [-.25, .25].forEach(z => { const s = new THREE.Mesh(new THREE.BoxGeometry(.05, 2, .05), cm(0xb8b8b8)); s.position.set(0, -.4, z); lad.add(s); }); lad.position.set(3.58, 0, -1.4); G.add(lad); }   // scaletta sulla bocca
  BIA.solid.push([3.5, -2, 9.5, 19]);

  /* ===== facciata sulla laguna (d = 0): intonaco ocra sopra lo zoccolo di mattoni, tre campate ===== */
  const fa = (x0, x1, y0, y1) => { if (y0 < 1.2){ seg(x0, .17, x1, .17, y0, Math.min(1.2, y1) - y0, .35, M.brick); } if (y1 > 1.2) seg(x0, .17, x1, .17, Math.max(1.2, y0), y1 - Math.max(1.2, y0), .35, M.ocra); };
  fa(0, 3.5, 0, EH); fa(9.5, 15, 0, EH); fa(21, 25, 0, EH); fa(31, 34, 0, EH); fa(3.5, 9.5, 6.0, EH); fa(15, 21, 5.0, EH); fa(25, 31, 5.0, EH);
  seg(-.15, -.05, 34.15, -.05, EH - .25, .3, .25, 0xe6dfcf);   // cornicione di pietra
  seg(3.3, -.03, 9.7, -.03, 4.25, .18, .2, 0x6a6e72);   // trave sopra la bocca della darsena
  // vetrata sopra la bocca: telai grigi
  { const gg = new THREE.Mesh(new THREE.BoxGeometry(6, 1.6, .04), glass); gg.position.set(6.5, 5.15, -.12); G.add(gg); for (let x = 3.5; x <= 9.51; x += 1.5) seg(x - .04, .1, x + .04, .1, 4.35, 1.65, .08, grey); seg(3.5, .1, 9.5, .1, 5.1, .07, .08, grey); }
  // due vetrate grandi coi telai grigi (porte scorrevoli)
  [15, 25].forEach(x0 => { const gg = new THREE.Mesh(new THREE.BoxGeometry(6, 5, .04), glass); gg.position.set(x0 + 3, 2.5, -.12); G.add(gg);
    for (let x = x0; x <= x0 + 6.01; x += 1.5) seg(x - .05, .1, x + .05, .1, 0, 5, .1, grey);
    [0, 2.3, 4.0, 4.95].forEach(y => seg(x0, .1, x0 + 6, .1, y, .07, .1, grey)); seg(x0 - .1, .05, x0 + 6.1, .05, 4.95, .12, .2, 0x6a6e72);
    [x0 + 2.9, x0 + 3.1].forEach(x => seg(x, -.02, x + .04, -.02, 1.0, .6, .04, 0xd8d8d8)); });   // maniglioni
  // scritta CANTIERI BIASIN a sinistra, dipinta sull'intonaco
  sign(6.7, -.02, 6.75, 12.4, 1.15, biaLabel("CANTIERI BIASIN", null, "#3b2a1c", 1024, 96, "700 78px Georgia, serif"), "-d");
  // lati e fondo: intonaco sul corpo davanti, mattoni sul capannone lungo
  seg(0, 0, biaXl(24), 24, 0, EH, .3, M.ocra); seg(34, 0, 34, 24, 0, EH, .3, M.ocra);
  seg(biaXl(24), 24, 5.5, 58, 0, SH, .3, M.brick); seg(34, 24, 34, 58, 0, SH, .3, M.brick); seg(5.5, 58, 34, 58, 0, SH, .3, M.brick);
  // finestroni del capannone lungo, sul lato destro (anche da fuori si vedono i telai)
  for (let d = 29.5; d < 56; d += 5){ const gg = new THREE.Mesh(new THREE.BoxGeometry(.06, 3.1, 3.4), new THREE.MeshLambertMaterial({ color: 0xcfe3ea, transparent: true, opacity: .6 })); gg.position.set(34, 3.0, -(d + 2.5)); G.add(gg);
    [d + .8, d + 2.5, d + 4.2].forEach(dd => seg(34, dd - .04, 34, dd + .04, 1.45, 3.1, .14, 0x55606a)); [1.45, 3.0, 4.55].forEach(y => seg(34, d + .8, 34, d + 4.2, y, .07, .14, 0x55606a)); }

  /* ===== tramezzi interni ===== */
  seg(13, 0, 13, 11.4, 0, EH - .2, .22, M.ocra); seg(13, 12.6, 13, 24, 0, EH - .2, .22, M.ocra); seg(13, 11.4, 13, 12.6, 2.3, EH - 2.5, .22, M.ocra);
  // parete di tavole in fondo alla darsena (con la porta verso il capannone lungo)
  seg(biaXl(24), 24, 6, 24, 0, EH - .2, .14, M.assi, G, 1.6); seg(7.2, 24, 13, 24, 0, EH - .2, .14, M.assi, G, 1.6); seg(6, 24, 7.2, 24, 2.2, EH - 2.4, .14, M.assi, G, 1.6);
  seg(13, 24, 18, 24, 0, EH - .2, .22, M.ocra); seg(29, 24, 34, 24, 0, EH - .2, .22, M.ocra); seg(18, 24, 29, 24, 4.6, EH - 4.8, .22, M.ocra);
  seg(17.8, 24, 18.2, 24, 0, 4.6, .3, 0x6a6e72); seg(28.8, 24, 29.2, 24, 0, 4.6, .3, 0x6a6e72); seg(17.8, 24, 29.2, 24, 4.45, .25, .3, 0x6a6e72);

  /* ===== darsena interna (foto 3 e 5) ===== */
  // porta verde nel tramezzo, con l'USCITA verde sopra, e panca di legno
  seg(12.86, 11.4, 12.86, 12.6, 0, 2.25, .06, 0x2f6a3e); seg(13.14, 11.4, 13.14, 12.6, 0, 2.25, .06, 0x2f6a3e);
  sign(12.85, 12, 2.6, .6, .22, biaLabel("USCITA ⇨", "#17914a", "#ffffff", 256, 96, "900 52px system-ui"), "-x");
  box(12.35, 12.85, 2.5, 6.5, .42, .06, 0x8a6236); [[2.7], [6.3]].forEach(([d]) => box(12.4, 12.8, d - .06, d + .06, 0, .42, 0x5a3e22)); box(12.78, 12.86, 2.5, 6.5, .5, .4, 0x8a6236); BIA.solid.push([12.35, 2.5, 12.9, 6.5]);
  // parete di tavole: striscione YAMAHA blu, bandiera di San Marco, porta, finestra, estintore
  { const c = document.createElement("canvas"); c.width = 512; c.height = 160; const x = c.getContext("2d"); x.fillStyle = "#1d3f8f"; x.fillRect(0, 0, 512, 160);
    x.strokeStyle = "#fff"; x.lineWidth = 7; x.beginPath(); x.arc(84, 80, 46, 0, 7); x.stroke(); for (let i = 0; i < 3; i++){ const a = -Math.PI / 2 + i * 2.094; x.beginPath(); x.moveTo(84 + Math.cos(a) * 12, 80 + Math.sin(a) * 12); x.lineTo(84 + Math.cos(a) * 40, 80 + Math.sin(a) * 40); x.stroke(); }
    x.fillStyle = "#fff"; x.font = "italic 900 78px system-ui"; x.textBaseline = "middle"; x.fillText("YAMAHA", 150, 84);
    sign(9.6, 23.9, 3.4, 4.2, 1.3, new THREE.CanvasTexture(c), "-d"); }
  { const c = document.createElement("canvas"); c.width = 256; c.height = 192; const x = c.getContext("2d"); x.fillStyle = "#a3161a"; x.fillRect(0, 0, 256, 192); x.fillStyle = "#e2b23a"; x.beginPath(); x.arc(110, 84, 50, 0, 7); x.fill();
    x.fillStyle = "#a3161a"; x.font = "900 50px serif"; x.textAlign = "center"; x.fillText("S M", 110, 100); x.fillStyle = "#e2b23a"; for (let i = 0; i < 6; i++) x.fillRect(12 + i * 40, 158, 22, 34);
    sign(3.9, 23.9, 3.3, 1.6, 1.2, new THREE.CanvasTexture(c), "-d"); }
  seg(6, 23.86, 7.2, 23.86, 2.15, .1, .1, 0x4a321d); { const lf = new THREE.Mesh(new THREE.BoxGeometry(1.15, 2.1, .05), cm(0x5b3d22)); lf.position.set(6.05, 1.05, -23.4); lf.rotation.y = -1.25; G.add(lf); }   // porta aperta
  { const gg = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.0, .03), new THREE.MeshLambertMaterial({ color: 0xbfd8e2, transparent: true, opacity: .6 })); gg.position.set(10, 1.75, -23.88); G.add(gg); seg(9.1, 23.86, 10.9, 23.86, 1.22, .07, .08, 0xe8e8e8); seg(9.1, 23.86, 10.9, 23.86, 2.25, .07, .08, 0xe8e8e8); seg(9.96, 23.86, 10.04, 23.86, 1.22, 1.08, .08, 0xe8e8e8); }
  { const e = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, .5, 10), cm(0xd01c1c)); e.position.set(12.4, 1.15, -23.8); G.add(e); const h = new THREE.Mesh(new THREE.BoxGeometry(.1, .08, .1), cm(0x222222)); h.position.set(12.4, 1.44, -23.8); G.add(h);
    sign(12.4, 23.85, 1.85, .3, .3, biaLabel("🧯", "#d01c1c", "#ffffff", 64, 64, "40px system-ui"), "-d"); }
  // tavolo e sedia sulla banchina in fondo
  box(10.4, 11.8, 21.3, 22.3, .74, .05, 0xd9d2c3); [[10.48, 21.38], [11.72, 21.38], [10.48, 22.22], [11.72, 22.22]].forEach(([x, d]) => box(x - .03, x + .03, d - .03, d + .03, 0, .74, 0x6e6e6e)); BIA.solid.push([10.4, 21.3, 11.8, 22.3]);
  box(10.9, 11.35, 20.5, 20.95, .45, .05, 0x2a62b8); box(10.9, 11.35, 20.45, 20.52, .45, .5, 0x2a62b8); [[10.93, 20.53], [11.32, 20.53], [10.93, 20.92], [11.32, 20.92]].forEach(([x, d]) => box(x - .02, x + .02, d - .02, d + .02, 0, .45, 0x777777));
  box(10.6, 11.0, 21.6, 22.0, .79, .02, 0xfafafa);   // fogli sul tavolo
  // paranco rosso sopra la darsena: due vie di corsa lungo l'acqua (escono anche dalla bocca), trave rossa, carrello e fasce rosse
  [3.2, 9.8].forEach(x => { box(x - .12, x + .12, -1.8, 18.5, 5.2, .32, 0x4f565c); for (let d = 0; d < 19; d += 6) box(x - .1, x + .1, d - .1, d + .1, 0, 5.2, x < 5 ? 0x4f565c : 0x4f565c); });
  BIA.solid.push([3.0, 5.9, 3.4, 6.1], [9.6, 5.9, 10.0, 6.1], [9.6, 11.9, 10.0, 12.1], [9.6, 17.9, 10.0, 18.1], [3.0, 11.9, 3.4, 12.1], [3.0, 17.9, 3.4, 18.1]);
  box(2.95, 10.05, 6.75, 7.25, 5.52, .45, red); [2.95, 9.6].forEach(x => box(x, x + .45, 6.55, 7.45, 5.45, .35, yel));
  [5.4, 7.6].forEach(x => { box(x - .25, x + .25, 6.7, 7.3, 5.05, .45, red); box(x - .03, x + .03, 6.97, 7.03, 2.6, 2.45, 0x2b2b2b); box(x - .12, x + .12, 6.9, 7.1, 2.4, .25, yel);
    box(x - .05, x + .05, 6.4, 6.5, .55, 1.9, red); box(x - .05, x + .05, 7.5, 7.6, .55, 1.9, red); box(x - .05, x + .05, 6.4, 7.6, .5, .08, red); });   // fasce che pendono sull'acqua
  box(6.4, 6.55, 7.6, 7.72, 1.1, .32, yel); box(6.46, 6.49, 7.63, 7.69, 1.42, 3.6, 0x222222);   // pulsantiera gialla

  /* ===== salone del rimessaggio (foto 2) ===== */
  const cols = []; for (const d of [6, 12, 18]) for (const x of [13.45, 33.55]) cols.push([x, d]);
  cols.forEach(([x, d]) => { box(x - .15, x + .15, d - .15, d + .15, 0, 6.3, steel); BIA.solid.push([x - .15, d - .15, x + .15, d + .15]); box(x - .3, x + .3, d - .3, d + .3, 5.25, .12, steel); });
  // vie di corsa e carroponte rosso coi comandi gialli
  [13.9, 33.1].forEach(x => box(x - .16, x + .16, .4, 23.6, 5.4, .38, 0x5b6268));
  box(13.8, 33.2, 8.7, 9.3, 5.82, .55, red); [13.8, 32.6].forEach(x => box(x, x + .6, 8.4, 9.6, 5.7, .4, yel));
  box(20.2, 33.1, 8.82, 8.9, 6.4, .03, 0xffd400);
  [23.3, 27.3].forEach(x => { box(x - .3, x + .3, 8.65, 9.35, 5.3, .5, red); box(x - .03, x + .03, 8.97, 9.03, 2.75, 2.6, 0x2b2b2b); box(x - .15, x + .15, 8.85, 9.15, 2.55, .25, yel); });
  box(23.0, 27.6, 8.95, 9.05, 2.45, .1, yel);   // bilancino
  // barca bianca sollevata dalle fasce rosse
  { const b = biaBoat({ L: 6.4, B: 2.25, H: 1, col: 0xf4f4f0, bottom: 0xe9e9e3, stripe: 0x1d3f8f, eng: "yamaha" }); b.position.set(22.0, 1.15, -9); G.add(b);
    [23.3, 27.3].forEach(x => { box(x - .07, x + .07, 7.8, 7.9, 1.05, 1.45, red); box(x - .07, x + .07, 10.1, 10.2, 1.05, 1.45, red); box(x - .07, x + .07, 7.8, 10.2, 1.0, .06, red); }); }
  box(21.4, 21.62, 7.6, 7.8, 1.2, .3, yel); box(21.48, 21.54, 7.67, 7.73, 1.5, 4.3, 0x222222);   // pulsantiera
  BIA.solid.push([21.6, 7.8, 28.6, 10.2]);
  // barche coperte coi teloni, sui cavalletti
  const stand = (x, d0, d1) => { [d0 + .8, d1 - .8].forEach(d => { box(x - .9, x + .9, d - .12, d + .12, 0, .35, 0x7a5a3a); }); };
  const parked = (x, d0, L, B, o) => { const b = biaBoat(Object.assign({ L, B }, o)); b.rotation.y = Math.PI / 2; b.position.set(x, .38, -d0); G.add(b); stand(x, d0, d0 + L); BIA.solid.push([x - B / 2 - .1, d0 - .5, x + B / 2 + .1, d0 + L + .1]); };
  parked(31.2, 2.2, 6.4, 2.2, { col: 0xf1f1ee, cover: 0x1f4f9c, eng: "yamaha" });
  parked(31.2, 13.0, 6.2, 2.2, { col: 0xf1f1ee, cover: 0xeeeeea, eng: "mercury" });
  parked(16.4, 12.6, 6.0, 2.1, { col: 0xe9e9e4, cover: 0x2a5aa8, eng: "yamaha" });
  parked(19.4, 15.2, 5.4, 2.0, { col: 0xf4f4f0, cover: 0xf2f2ef, eng: "mercury" });
  // fuoribordi sui cavalletti lungo il muro destro e il tramezzo
  const rack = (x, d, e, k = 1.1) => { box(x - .35, x + .35, d - .35, d + .35, 0, .8 * k, 0x6b4a2a); const g = new THREE.Group(); biaOutboard(g, e, 0, k, true); g.position.set(x, .02, -d); g.rotation.y = Math.PI; G.add(g); BIA.solid.push([x - .4, d - .4, x + .4, d + .4]); };
  rack(33.2, 20.2, "yamaha"); rack(33.2, 21.4, "mercury"); rack(33.2, 22.6, "yamaha", 1.3); rack(13.8, 20.6, "mercury"); rack(13.8, 21.9, "yamaha");
  // capriate d'acciaio e lampade (col tetto: nella visuale dall'alto dentro il cantiere coprirebbero tutto)
  for (const d of [3, 6, 9, 12, 15, 18, 21]){ box(13.1, 33.9, d - .06, d + .06, 6.3, .14, 0x9aa3aa, R);
    const tr = (xa, ya, xb, yb) => { const L = Math.hypot(xb - xa, yb - ya), m = new THREE.Mesh(new THREE.BoxGeometry(L, .1, .1), cm(0x9aa3aa)); m.position.set((xa + xb) / 2, (ya + yb) / 2, -d); m.rotation.z = Math.atan2(yb - ya, xb - xa); R.add(m); };
    tr(13.1, 6.4, 23.5, 7.5); tr(23.5, 7.5, 33.9, 6.4); for (let i = 1; i < 6; i++){ const xa = 13.1 + i * 10.4 / 6, ya = 6.4 + 1.1 * i / 6; tr(xa, 6.4, xa, ya); tr(xa, 6.4, 13.1 + (i + 1) * 10.4 / 6, 6.4 + 1.1 * (i + 1) / 6); tr(33.9 - (xa - 13.1), 6.4, 33.9 - (xa - 13.1), ya); } }
  // lampade industriali
  for (const d of [4.5, 13.5, 19.5]) for (const x of [18, 28]){ const l = new THREE.Mesh(new THREE.ConeGeometry(.3, .25, 12, 1, true), cm(0x3a4046)); l.position.set(x, 6.0, -d); R.add(l); const b = new THREE.Mesh(new THREE.SphereGeometry(.12, 8, 6), new THREE.MeshBasicMaterial({ color: 0xfff6d8 })); b.position.set(x, 5.86, -d); R.add(b); }

  /* ===== capannone lungo (foto 4) ===== */
  for (let d = 29; d < 57; d += 5){ const xl = biaXl(d) + .3; [xl, 33.55].forEach(x => { box(x - .3, x + .3, d - .3, d + .3, 0, SH, M.brick); BIA.solid.push([x - .3, d - .3, x + .3, d + .3]); });
    // capriata di legno: catena, puntoni, monaco e saette
    const xa = biaXl(d), w = 34 - xa, mx = xa + w / 2, top = SH + 2.6;
    const tr = (x0, y0, x1, y1, th = .2) => { const L = Math.hypot(x1 - x0, y1 - y0), m = new THREE.Mesh(new THREE.BoxGeometry(L, th, .2), cm(0x7a5634)); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, -d); m.rotation.z = Math.atan2(y1 - y0, x1 - x0); R.add(m); };
    tr(xa, SH, 34, SH, .26); tr(xa, SH, mx, top); tr(mx, top, 34, SH); tr(mx, SH, mx, top, .18); tr(mx, SH + .3, mx - w / 4, SH + 1.3, .14); tr(mx, SH + .3, mx + w / 4, SH + 1.3, .14); }
  // barche sui carrelli, in due file con il corridoio in mezzo
  const trolley = (x, d0, L) => { box(x - .45, x - .35, d0, d0 + L * .9, .28, .1, 0x7d868c); box(x + .35, x + .45, d0, d0 + L * .9, .28, .1, 0x7d868c);
    [d0 + .4, d0 + L * .5, d0 + L * .85].forEach(d => box(x - .45, x + .45, d - .05, d + .05, .28, .1, 0x7d868c));
    [[-.5, d0 + .6], [.5, d0 + .6], [-.5, d0 + L * .8], [.5, d0 + L * .8]].forEach(([dx, d]) => { const w = new THREE.Mesh(new THREE.CylinderGeometry(.16, .16, .1, 12), cm(0x151515)); w.rotation.z = Math.PI / 2; w.position.set(x + dx, .16, -d); G.add(w); });
    box(x - .05, x + .05, d0 + L * .9, d0 + L * 1.05, .28, .1, 0x7d868c); };
  const onTrolley = (x, d0, L, B, o, back) => { const b = biaBoat(Object.assign({ L, B }, o)); b.rotation.y = back ? -Math.PI / 2 : Math.PI / 2; b.position.set(x, .4, back ? -(d0 + L) : -d0); G.add(b); trolley(x, d0, L); BIA.solid.push([x - B / 2 - .1, d0 - .5, x + B / 2 + .1, d0 + L + .4]); };
  onTrolley(10.2, 26.6, 5.6, 2.05, { col: 0xc0221d, bottom: 0xb51e1a, stripe: 0xf1f1f1, eng: "selva", deck: 0xe6e1d4 });   // la barca rossa col Selva
  onTrolley(10.6, 35.4, 5.8, 2.1, { col: 0xf6f6f2, stripe: 0xc8201e, eng: "yamaha" });   // bianca con la riga rossa
  onTrolley(11.2, 44.2, 6.0, 2.15, { col: 0xf2f2ee, cover: 0x1f4f9c, eng: "mercury" });
  onTrolley(11.6, 52.0, 5.0, 1.95, { col: 0xe6e8ea, stripe: 0x1d3f8f, eng: "yamaha" });
  // fila di destra d 26,6 / 35,4 / 44,2: le tre Elite 25 usate in vendita sui carrelli (biaUsedTick), costruite a parte e tolte quando le compri
  BIA_USED_SLOT.forEach(([x, d0]) => { trolley(x, d0, 7.6); BIA.solid.push([x - 1.35, d0 - .5, x + 1.35, d0 + 7.6 + .4]); });
  onTrolley(27.4, 52.0, 4.8, 1.9, { col: 0xf6f6f2, cover: 0x2a5aa8, eng: "selva" }, true);
  for (let d = 30; d < 57; d += 8) for (const x of [12, 25]){ const l = new THREE.Mesh(new THREE.BoxGeometry(1.4, .06, .22), new THREE.MeshBasicMaterial({ color: 0xf6f8ff })); l.position.set(x, 5.9, -d); R.add(l); }   // neon

  /* ===== tetti (si vedono da fuori e in prima persona; nella visuale dall'alto dentro il cantiere spariscono) ===== */
  // padiglione di coppi sul corpo davanti
  { const x0 = -.6, x1 = 34.6, d0 = -.6, d1 = 24.6, h = EH, rise = 3, dm = (d0 + d1) / 2, half = (d1 - d0) / 2, ra = x0 + half, rb = x1 - half, pos = [], uv = [];
    const tri = (a, b, c, ax) => [a, b, c].forEach(p => { pos.push(p[0], p[1], -p[2]); uv.push((ax ? p[2] : p[0]) / 2.5, (ax ? p[0] : p[2]) / 2.5); });
    const F0 = [x0, h, d0], F1 = [x1, h, d0], B0 = [x0, h, d1], B1 = [x1, h, d1], Ra = [ra, h + rise, dm], Rb = [rb, h + rise, dm];
    tri(F0, F1, Rb); tri(F0, Rb, Ra); tri(B1, B0, Ra); tri(B1, Ra, Rb); tri(B0, F0, Ra, 1); tri(F1, B1, Rb, 1);
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.computeVertexNormals(); R.add(new THREE.Mesh(g, M.coppi)); }
  // tetto a capanna del capannone lungo, colmo lungo il capannone
  { const x0 = 1.8, x1 = 34.5, w = x1 - x0, sh = new THREE.Shape(); sh.moveTo(0, SH); sh.lineTo(w, SH); sh.lineTo(w / 2, SH + 2.8); sh.lineTo(0, SH);
    const g = new THREE.ExtrudeGeometry(sh, { depth: 34.6, bevelEnabled: false }); const p = g.attributes.position, uv = new Float32Array(p.count * 2);
    for (let i = 0; i < p.count; i++){ uv[i * 2] = p.getZ(i) / 2.5; uv[i * 2 + 1] = (p.getX(i) + p.getY(i)) / 2.5; } g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    g.translate(x0, 0, -58.3); R.add(new THREE.Mesh(g, M.coppi)); const tg = new THREE.ShapeGeometry(sh); tg.translate(x0, 0, -58.02); R.add(new THREE.Mesh(tg, M.brick)); }
  // soffitti visti da dentro: lamiera coi lucernari nel salone, travetti di legno sulla darsena e nel capannone lungo
  plane(13.1, 33.9, .2, 23.9, 7.45, M.lam, true, R, 1.2);
  for (let d = 2; d < 23; d += 4){ const s = new THREE.Mesh(new THREE.PlaneGeometry(20.6, 1.2), new THREE.MeshBasicMaterial({ color: 0xe9f3f6 })); s.rotation.x = Math.PI / 2; s.position.set(23.5, 7.43, -d); R.add(s); }
  plane(biaXl(12), 12.9, .2, 23.9, 7.2, M.assi, true, R, 1.6); for (let d = 1.5; d < 24; d += 1.4) box(.3, 12.9, d - .07, d + .07, 7.0, .2, 0x5d4128, R);
  [8, 16].forEach(d => box(.3, 12.9, d - .08, d + .08, 6.5, .16, 0x8d969c, R));
  plane(5, 33.8, 24.3, 57.7, SH + 2.55, M.assi, true, R, 1.6);
  return { G: bake(G), R: bake(R) };
}
function biaBuild(){
  const m = biaModel(); BIA.g = m.G; BIA.roof = m.R; [BIA.g, BIA.roof].forEach(o => { o.rotation.y = (90 - BIA.out) * Math.PI / 180; scene.add(o); });
  // pontiletto di legno davanti alle vetrate, che si attacca al pontile del Selva
  const c = biaWorld(26, -.95); PIERS.push({ lat: c.lat, lng: c.lng, out: BIA.out, hl: 14.2, hw: .85 });
  const D = new THREE.Group(), wood = new THREE.MeshLambertMaterial({ color: 0x6e5338 }), pole = new THREE.MeshLambertMaterial({ color: 0x7d6a55 });
  const dk = new THREE.Mesh(new THREE.BoxGeometry(28.4, .14, 1.7), wood); dk.position.set(26, .03, .95); D.add(dk);
  const pg = new THREE.CylinderGeometry(.11, .13, 2.2, 7); for (let x = 12; x <= 40; x += 2.4) [.2, 1.7].forEach(z => { const p = new THREE.Mesh(pg, pole); p.position.set(x, -.95, z); D.add(p); });
  const tg = new THREE.CylinderGeometry(.11, .14, 4.2, 7); [[1.2, 3], [10.8, 3.2], [12.4, 2.6], [19.6, 4.3], [25.8, 4.3], [33, 3]].forEach(([x, z]) => { const p = new THREE.Mesh(tg, pole); p.position.set(x, .4, z); D.add(p); });
  const bb = biaBoat({ L: 5.2, B: 1.95, H: .9, col: 0xf6f6f2, stripe: 0x1d3f8f, eng: "yamaha" }); bb.position.set(20.1, -.55, 3.3); D.add(bb);   // barchetta bianca ormeggiata davanti
  BIA.dock = bake(D); BIA.dock.rotation.y = BIA.g.rotation.y; scene.add(BIA.dock);
}
// bocca della darsena interna del Biasin: acqua navigabile anche se la mappa la dà come edificio (ci si entra con la barca)
function biaMouth(q){ if (!BIA.g || BIA.in) return false; const L = biaLocal(q); return L.x > 3.6 && L.x < 9.4 && L.d > -3 && L.d < 6; }
function biaTick(dt){
  const k = gmM(S.lat), e = (BIA.A.lng - S.lng) * k.x, n = (BIA.A.lat - S.lat) * k.y, dd = Math.hypot(e, n);
  if (BIA.g){ biaSeller(dt || 0, k); try{ biaUsedTick(dd, performance.now()); }catch(err){ console.warn("usato", err); } }
  if (!BIA.g){ if (dd < 500) try{ biaBuild(); }catch(err){ console.warn("biasin", err); BIA.g = BIA.g || new THREE.Group(); } return null; }
  const vis = dd < 650; [BIA.g, BIA.roof, BIA.dock].forEach(o => { if (!o) return; o.position.set(e, 0, -n); o.visible = vis; });
  if (BIA.roof) BIA.roof.visible = vis && (!BIA.in || FP.on);
  const L = biaLocal(S);
  if (BIA.in){ if (Math.hypot(L.x - 11.1, L.d - 22.4) < 4.2) return (BIA.shopObj = BIA.shopObj || { bia: "shop" });   // il venditore dietro al tavolo (entro ~4 m)
    if (BIA.boat && L.d > 2 && L.d < 13 && ((L.x > 9.4 && L.x < 13) || (L.x < 3.6 && L.x > biaXl(L.d)))) return (BIA.brdObj = BIA.brdObj || { bia: "board" });   // banchina sotto la gru
    // uscita: la porta verde col cartello USCITA, tutta la fascia davanti (vetrate e banchina alla bocca)
    if (Math.hypot(L.x - 13, L.d - 12) < 2.2 || L.d < 3.2) return (BIA.outObj = BIA.outObj || { bia: "out" });
    return null; }
  // in barca dentro la bocca della darsena interna: si entra nel cantiere (si carica tutto l'interno, la barca va sotto la gru)
  if (S.boat && !S.boat.sink){ const b = biaLocal(S.boat); if (b.x > 3.6 && b.x < 9.4 && b.d > 1.2 && b.d < 8){ try{ biaEnter("boat"); }catch(err){ console.warn(err); } return null; } }
  // in barca: ferma (sotto ~6 km/h) davanti al cantiere, dalla punta del Selva al Casino degli Spiriti, fino a 16 m dalla facciata
  if (S.boat){ const b = biaLocal(S.boat); return b.x > -5 && b.x < 40 && b.d > -16 && b.d < .5 && Math.abs(S.boat.v) < 1.7 ? (BIA.boatObj = BIA.boatObj || { bia: "boat" }) : null; }
  if (S.cl || S.swim) return null;
  return L.d > -2.2 && L.d < .2 && ((L.x > 14.6 && L.x < 21.4) || (L.x > 24.6 && L.x < 31.4)) ? (BIA.inObj = BIA.inObj || { bia: "in" }) : null;
}
function biaEnter(mode){
  if (!BIA.g || !BIA.solid.length) return;
  let p;
  if (mode === "boat" && S.boat){ const B = S.boat, mo = biaWorld(6.5, 8); B.v = B.thr = 0; B.lat = mo.lat; B.lng = mo.lng; B.h = BIA.water; B.home = { lat: B.lat, lng: B.lng, h: B.h }; B.pier = biaWorld(11.2, 8);
    boardToggle(); BIA.boat = B; p = biaWorld(11.2, 8); }   // la barca entra nella darsena interna, sotto la gru, con la prua verso la laguna; tu scendi in banchina
  else p = biaWorld(18, 1.9);
  BIA.in = true; BIA.v0 = { z: S.zoom, p: S.pitch }; S.zoom = 20.6; S.pitch = 46; S.lat = p.lat; S.lng = p.lng; S.fl = 0; S.y = S.vy = 0; S.cruise = null; S.swim = false; S.cl = null;
  S.hdg = S.yaw = BIA.inl; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
  hint((BIA.boat ? "Cantieri Biasin: la tua barca è nella darsena interna, per ripartire torna in banchina sotto la gru rossa. " : "Cantieri Biasin. ") + "Nicola (usato e power lift) è al tavolo in fondo alla banchina; per uscire la porta verde USCITA o le vetrate", 5200); }
// dalla banchina sotto la gru: risali in barca e la barca esce dalla bocca della darsena, prua verso la laguna
function biaBoard(){ const B = BIA.boat; if (!B) return; BIA.in = false; BIA.boat = null; if (BIA.v0){ S.zoom = BIA.v0.z; S.pitch = BIA.v0.p; }
  const o = biaWorld(6.5, -4.5); B.lat = o.lat; B.lng = o.lng; B.h = BIA.water; B.v = B.thr = 0; B.home = { lat: B.lat, lng: B.lng, h: B.h }; B.pier = biaWorld(12.2, -1);
  S.lat = B.lat; S.lng = B.lng; boardNear = B; boardToggle(); if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } }
function biaExit(){ BIA.in = false; if (BIA.boat){ const B = BIA.boat, o = biaWorld(6.5, -4.5); B.lat = o.lat; B.lng = o.lng; B.h = BIA.water; B.home = { lat: B.lat, lng: B.lng, h: B.h }; B.pier = biaWorld(12.2, -1); BIA.boat = null; } if (BIA.v0){ S.zoom = BIA.v0.z; S.pitch = BIA.v0.p; } const L = biaLocal(S), p = L.x < 13 ? biaWorld(12.2, -1.0) : biaWorld(Math.max(15.5, Math.min(30.5, L.x)), -1.0);
  S.lat = p.lat; S.lng = p.lng; S.fl = 0; S.y = S.vy = 0; S.hdg = S.yaw = BIA.water; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } saveGame(); }
/* ---------- usato al Cantiere Biasin: Tullio Abbate Elite 25 (foto di Pietro), entrofuoribordo MerCruiser ----------
   Nicola sta dietro al tavolo sulla banchina in fondo alla darsena interna; ogni barca usata si vende una volta sola (INV.biaSold).
   Velocità con Crouch: C 245 (carena offshore a V profonda), 5.7 da 300 CV → ~88 km/h col pieno parziale. Valori stimati, si cambiano qui. */
const BIA_SHOP = { id: "biasin", name: "Cantieri Biasin", sub: "Usato · Fondamenta Gasparo Contarini, Cannaregio", sell: ["usato", "lift", "eliche"], who: "Nicola, Cantieri Biasin", water: BIA.water };
const ELITE_SND = { t: 4, cyl: 8, idle: 650, max: 6000, rough: .3, dark: .85 };   // V8 MerCruiser
const eliteSpec = (o) => ({ name: "Tullio Abbate Elite 25", bbBrand: "Tullio Abbate", model: "Elite (25/28/30)", loa: 7.6, beam: 2.5, colorHull: o.hull, colorStripe: o.str, colorSeat: o.seat,
  engType: "Entrofuoribordo", engBrand: "MerCruiser", engModel: o.eng, hp: o.hp, parts: {}, tank0: 200, fuel0: o.fuel, noAvatar: true,
  drive: { kg: 1650 + o.ekg, C: 245, hp: o.hp, trim: 6, snd: ELITE_SND } });
const BIA_USATO = [
  { id: "elite25_90", anno: 1990, ore: 640, price: 1900, desc: "bianca, sedili fucsia, prendisole lime (quella della foto)", spec: eliteSpec({ hull: "#f7f7f5", str: "#9bd21e", seat: "#c8197a", eng: "5.7 V8 300", hp: 300, ekg: 460, fuel: 90 }) },
  { id: "elite25_87", anno: 1987, ore: 1150, price: 1450, desc: "bianca, sedili e filetto blu", spec: eliteSpec({ hull: "#f4f2ec", str: "#1d3f8a", seat: "#1d3f8a", eng: "5.0 V8 260", hp: 260, ekg: 430, fuel: 60 }) },
  { id: "elite25_93", anno: 1993, ore: 820, price: 2400, desc: "nera, sedili e filetto rossi", spec: eliteSpec({ hull: "#141516", str: "#d23a2a", seat: "#d23a2a", eng: "7.4 V8 330 Bravo", hp: 330, ekg: 520, fuel: 110 }) }];
// usato in vendita: ogni Elite 25 non ancora venduta sta sul suo carrello nel capannone lungo, col cartello VENDESI verso il corridoio
const BIA_USED_SLOT = [[27.4, 26.6], [27.4, 35.4], [27.4, 44.2]];
function biaSignTex(u){ const c = document.createElement("canvas"); c.width = 512; c.height = 320; const x = c.getContext("2d");
  x.fillStyle = "#fbfbf6"; x.fillRect(0, 0, 512, 320); x.fillStyle = "#c8201e"; x.fillRect(0, 0, 512, 86); x.fillStyle = "#fff"; x.font = "900 64px system-ui"; x.textAlign = "center"; x.fillText("VENDESI", 256, 66);
  x.fillStyle = "#1a1a1a"; x.font = "800 38px system-ui"; x.fillText("Tullio Abbate Elite 25", 256, 140); x.font = "600 30px system-ui"; x.fillText(u.anno + " · " + (u.spec.engBrand || "") + " " + (u.spec.engModel || ""), 256, 186);
  x.fillText(u.ore + " ore di moto", 256, 226); x.fillStyle = "#c8201e"; x.font = "900 46px system-ui"; x.fillText(u.price + " schei", 256, 292);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function biaUsedTick(dd, now){
  // coi livelli Android le barche in vendita (30 mila triangoli l'una, dentro i muri) si costruiscono e si disegnano solo da vicino
  const lim = Q.l ? 70 : 260; if (Q.l && BIA.used) Object.values(BIA.used).forEach(g => { if (g) g.visible = BIA.in || dd < lim; });
  if (!BIA.g || (dd > lim && !BIA.in)) return; if (!BIA.used){ BIA.used = {}; }
  const sold = INV.biaSold || [];
  BIA_USATO.forEach((u, i) => { const have = BIA.used[u.id];
    if (sold.includes(u.id)){ if (have){ have.parent && have.parent.remove(have); BIA.used[u.id] = null; } return; }
    if (have || have === false || now < (BIA.usedNext || 0)) return;
    BIA.usedNext = now + 600;   // una barca per volta (boatModel costa)
    const m = boatModel(u.spec); if (!m){ BIA.used[u.id] = false; return; }
    const box = new THREE.Box3().setFromObject(m), cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
    const [x, d0] = BIA_USED_SLOT[i], L = box.max.x - box.min.x, g = new THREE.Group(), inner = new THREE.Group();
    inner.add(m); m.position.set(-cx, .44 - box.min.y, -cz); g.add(inner); g.rotation.y = -Math.PI / 2; g.position.set(x, 0, -(d0 + Math.min(7.6, L) / 2));
    // cartello VENDESI su un'asta, girato verso il corridoio
    const sg = new THREE.Group(), pl = new THREE.Mesh(new THREE.PlaneGeometry(1.1, .69), new THREE.MeshBasicMaterial({ map: biaSignTex(u) }));
    pl.position.set(0, 1.55, 0); sg.add(pl); const st = new THREE.Mesh(new THREE.CylinderGeometry(.025, .025, 1.25, 6), new THREE.MeshLambertMaterial({ color: 0x555b60 })); st.position.y = .62; sg.add(st);
    sg.rotation.y = -Math.PI / 2; sg.position.set(x - 1.75, 0, -(d0 + 2.2));
    const all = new THREE.Group(); all.add(g, sg); BIA.g.add(all); BIA.used[u.id] = all; });
}
// venditore: dietro al tavolo, girato verso la darsena (verso di te quando ti avvicini)
function biaSeller(dt, k){
  if (!BIA.npc){ if (!NPC.src || BIA.npcTry) return; BIA.npcTry = true; try{ BIA.npc = npcMake("ped", 3); }catch(e){ return; } }
  const N = BIA.npc, at = biaWorld(11.1, 23.1), e = (at.lng - S.lng) * k.x, n = (at.lat - S.lat) * k.y, d = Math.hypot(e, n);
  N.root.visible = BIA.in && d < 40; if (!N.root.visible) return;
  N.root.position.set(e, 0, -n); const face = d < 6 ? (Math.atan2(-e, -n) * 180 / Math.PI + 360) % 360 : BIA.water;
  N.root.rotation.y = Math.PI - face * Math.PI / 180; npcW(N, { idle: 1 }, dt); N.mixer.update(dt);
}
// la barca comprata si ormeggia fuori, di fianco al pontiletto davanti alle vetrate, parallela alla facciata
function biaBuy(u){
  const spot0 = biaWorld(29.3, -3.0), foot = biaWorld(29.3, -1.0), sh = Object.assign({}, BIA_SHOP, { lat: foot.lat, lng: foot.lng, foot });
  const spot = bits(spot0) === null || waterOk(spot0) ? spot0 : waterSpot(sh, 4); if (!spot) return null;
  const B = buyHull(sh, JSON.parse(JSON.stringify(u.spec)), spot); if (!B) return null;
  INV.biaSold = (INV.biaSold || []).concat(u.id); invSave(); return B;
}

/* ---------- bricole della mappa di clickVenice (BRIC di Naviga): in 3D attorno a te (320 m, max 400), come quelle della darsena;
   sono anche pali su cui arrampicarsi e ostacoli per le barche (lastre "pole" in SLABS, rifatte ogni 40 m) ---------- */
const BRI = { g: null, mesh: null, cap: null, lat: 0, lng: 0, n: -1, MAX: 400 };
function briRefresh(){
  const L = (typeof BRIC !== "undefined" && Array.isArray(BRIC)) ? BRIC : null; if (!L || !L.length) return;
  const k = gmM(S.lat), R = 320, near = [];
  for (const b of L){ const e = (b.lng - S.lng) * k.x, n = (b.lat - S.lat) * k.y; if (Math.abs(e) < R && Math.abs(n) < R){ const d = e * e + n * n; if (d < R * R) near.push([d, b, e, n]); } }
  near.sort((a, b) => a[0] - b[0]); near.length = Math.min(near.length, BRI.MAX);
  if (!BRI.g){ const G = bake(darsenaBricola([0, 0], 0, true)); let geo = null, mat = null; G.traverse(o => { if (o.isMesh && !geo){ geo = o.geometry; mat = o.material; } }); if (!geo) return;
    BRI.mesh = new THREE.InstancedMesh(geo, mat, BRI.MAX); BRI.mesh.frustumCulled = false;
    BRI.cap = new THREE.InstancedMesh(bricCaps(), new THREE.MeshLambertMaterial({ color: 0xffffff }), BRI.MAX); BRI.cap.frustumCulled = false;
    BRI.lamp = new THREE.InstancedMesh(new THREE.SphereGeometry(.13, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffe3a0 }), BRI.MAX); BRI.lamp.frustumCulled = false;
    BRI.halo = new THREE.InstancedMesh(new THREE.SphereGeometry(.55, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffc860, transparent: true, opacity: .25, blending: THREE.AdditiveBlending, depthWrite: false }), BRI.MAX); BRI.halo.frustumCulled = false;
    BRI.lamp.visible = BRI.halo.visible = false;
    BRI.g = new THREE.Group(); BRI.g.add(BRI.mesh, BRI.cap, BRI.lamp, BRI.halo); scene.add(BRI.g); }
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), zero = new THREE.Vector3(0, 0, 0), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  near.forEach(([, b, e, n], i) => { const seed = Math.abs(Math.round(b.lat * 1e5) + Math.round(b.lng * 1e5));
    q.setFromAxisAngle(up, seed % 628 / 100); m.compose(new THREE.Vector3(e, 0, -n), q, one); BRI.mesh.setMatrixAt(i, m);
    const c = b.col && typeof bricTop === "function" ? bricTop(b.col) : null;
    m.compose(new THREE.Vector3(e, 0, -n), q, one); col.set(c || "#4a1410"); BRI.cap.setColorAt(i, col); BRI.cap.setMatrixAt(i, m);
    const lp = new THREE.Vector3(BRIC_P[0][0], 0, BRIC_P[0][1]).applyQuaternion(q);   // fanale sul palo centrale, il più alto
    m.compose(new THREE.Vector3(e + lp.x, BRIC_H + .16, -n + lp.z), q, one); BRI.lamp.setMatrixAt(i, m); BRI.halo.setMatrixAt(i, m); });
  BRI.lamp.count = BRI.halo.count = near.length; BRI.lamp.instanceMatrix.needsUpdate = BRI.halo.instanceMatrix.needsUpdate = true;
  BRI.mesh.count = BRI.cap.count = near.length; BRI.mesh.instanceMatrix.needsUpdate = BRI.cap.instanceMatrix.needsUpdate = true; if (BRI.cap.instanceColor) BRI.cap.instanceColor.needsUpdate = true;
  BRI.lat = S.lat; BRI.lng = S.lng; BRI.n = L.length;
  for (let i = SLABS.length - 1; i >= 0; i--) if (SLABS[i].dyn) SLABS.splice(i, 1);
  near.forEach(([, b]) => SLABS.push({ lat: b.lat, lng: b.lng, out: 0, hl: .7, hw: .7, bot: -2, top: BRIC_H, climb: "pole", dyn: 1 }));
}
// di notte (la notte di clickVenice: sole 6° sotto l'orizzonte o scelta nelle impostazioni) ogni bricola ha il suo fanale acceso in cima, con l'alone che pulsa piano
function briNight(now){
  if (!BRI.nT || now - BRI.nT > 5000){ BRI.nT = now; let nt = false; try{ nt = typeof NIGHT !== "undefined" ? !!NIGHT : (typeof sunAlt === "function" && sunAlt(new Date()) < -6); }catch(e){} if (/[?&]notte=1/.test(location.search)) nt = true; BRI.night = nt; }
  if (!BRI.g || !BRI.lamp) return;
  BRI.lamp.visible = BRI.halo.visible = !!BRI.night; if (BRI.night) BRI.halo.material.opacity = .22 + .1 * Math.sin(now / 700); }
/* luci di via delle barche di notte (richiesta di Pietro): rossa a sinistra, verde a dritta, bianca a poppa su un'asta corta, con l'alone.
   Accese sulla barca che guidi, sulle barche NPC, sugli Alilaguna e su ogni barca in moto; spente sulle barche ormeggiate ferme, sulle gondole, su quelle che affondano. */
/* luci di via (richiesta di Pietro): niente luci aggiunte, si accendono quelle vere dello scafo (`mbVie` e cofano MT in app.js: occhi rosso e verde, tonde bianche a poppa).
   `viaTake` le stacca dal modello prima di fonderlo: gruppo «via» con le lenti in un disegno solo (materiale spento o acceso) e un alone piccolo per luce, visibile solo da accese */
const NAVL = { tex: null, t: 0, off: null, on: null, h: {} };
function navlTex(){ if (NAVL.tex) return NAVL.tex; const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, "rgba(255,255,255,.95)"); gr.addColorStop(.18, "rgba(255,255,255,.5)"); gr.addColorStop(.5, "rgba(255,255,255,.13)"); gr.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  return NAVL.tex = new THREE.CanvasTexture(c); }
function viaTake(m){ const L = [], H = []; m.updateMatrixWorld(true); const inv = m.matrixWorld.clone().invert();
  m.traverse(o => { const u = o.userData || {}; if (o.isMesh && u.via != null) L.push(o); else if (u.alone != null || (o.isPointLight && /^(luci|faro)$/.test(u.part || ""))) H.push(o); });
  const G = new THREE.Group(), geos = [], c = new THREE.Color(); G.name = "via";
  L.forEach(o => { let g = o.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)); if (g.index) g = g.toNonIndexed(); Object.keys(g.attributes).forEach(a => { if (a !== "position" && a !== "normal") g.deleteAttribute(a); });
    c.set(o.userData.via); const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3); g.setAttribute("color", new THREE.BufferAttribute(a, 3)); geos.push(g); o.parent.remove(o); });
  if (!NAVL.off){ NAVL.off = new THREE.MeshLambertMaterial({ vertexColors: true, color: 0x6a6a6a, side: THREE.DoubleSide }); NAVL.on = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }); }
  if (geos.length){ const e = new THREE.Mesh(mergeGeometries(geos, false), NAVL.off); e.name = "lenti"; G.add(e); }
  H.forEach(o => { if (o.isSprite){ const col = o.userData.alone, w = !(col === 0x22ff55 || col === 0xff2a1a), h = new THREE.Sprite(NAVL.h[col] || (NAVL.h[col] = new THREE.SpriteMaterial({ map: navlTex(), color: col, transparent: true, opacity: .8, blending: THREE.AdditiveBlending, depthWrite: false })));
      h.position.copy(o.getWorldPosition(new THREE.Vector3()).applyMatrix4(inv)); h.scale.set(w ? .34 : .62, w ? .34 : .34, 1); h.visible = false; G.add(h); } if (o.parent) o.parent.remove(o); });
  return G; }
function viaSet(B, on){ const m = B.m || B.g; if (!m) return; let V = m._via; if (V === undefined || (V && !V.parent)) V = m._via = m.getObjectByName("via") || null; if (!V) return;
  if (V._on !== on){ V._on = on; V.children.forEach(o => { if (o.isSprite) o.visible = on; else o.material = on ? NAVL.on : NAVL.off; }); }
  if (B.far){ if (on && B.isFar && !B.viaF){ B.viaF = new THREE.Group(); V.children.forEach(o => { if (o.isSprite) B.viaF.add(o.clone()); }); B.viaF.scale.setScalar(BOAT_K); B.g.add(B.viaF); } if (B.viaF) B.viaF.visible = on && !!B.isFar; } }   // copia lontana: solo gli aloni
function navLightsTick(now){ if (now - NAVL.t < 300) return; NAVL.t = now;
  const night = !!BRI.night || /[?&]notte=1/.test(location.search); if (!night && !NAVL.any) return; NAVL.any = false;
  const lit = (B, auto) => { if (B.npc || B.cop) return auto; const o = B.hullId || B.opt ? boatOpt(B).luci : undefined; return o === undefined ? auto : o; };   // a mano dalla scheda della barca
  const each = (B, moving) => { if (!B || !B.g) return; const on = B.g.visible !== false && !B.sink && !B.gone && !B.dead && !B.gond && !B.cap && lit(B, night && (moving || B === S.boat || Math.abs(B.v || 0) > .4));
    viaSet(B, on); if (on) NAVL.any = true; };
  for (const B of boats) each(B, false);
  for (const B of NPC.boats) each(B, B.placed !== false);
  for (const B of ALI.list) each(B, true); }
function briTick(){ if (!BRI.g) return; const k = gmM(S.lat); BRI.g.position.set((BRI.lng - S.lng) * k.x, 0, -(BRI.lat - S.lat) * k.y); }
/* ---------- danni: urti forti (barca, cadute dall'alto, muri presi di corsa) sporcano lo schermo di sangue in proporzione alla gravità ----------
   macchie disegnate su un canvas sopra la mappa (gocce, schizzi, colature), che sbiadiscono piano; un lampo rosso ai bordi per ogni colpo */
const BLOOD = { A: 0, t: 0, cv: null };
function hurt(sev, why){
  if (DU && why !== "duello") return; sev = Math.max(0, Math.min(1, sev)); if (sev < .04) return; const now = performance.now(); if (now - BLOOD.t < 350) return; BLOOD.t = now;
  const cv = BLOOD.cv || (BLOOD.cv = $("#blood")); if (!cv) return; const dpr = Math.min(2, devicePixelRatio || 1);
  if (cv.width !== Math.round(innerWidth * dpr)){ cv.width = Math.round(innerWidth * dpr); cv.height = Math.round(innerHeight * dpr); }
  const c = cv.getContext("2d"), W = cv.width, H = cv.height, R = Math.min(W, H);
  const blob = (x, y, r) => { const gr = c.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(110,0,0,.95)"); gr.addColorStop(.6, "rgba(140,6,6,.85)"); gr.addColorStop(1, "rgba(150,10,10,0)");
    c.fillStyle = gr; c.beginPath(); const n = 9 + (Math.random() * 6 | 0); for (let i = 0; i <= n; i++){ const a = i / n * Math.PI * 2, rr = r * (.7 + Math.random() * .35); i ? c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr) : c.moveTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } c.fill(); };
  const n = Math.round(2 + sev * 14);
  for (let k = 0; k < n; k++){
    // solo sui bordi dello schermo (sinistra, destra, sopra, sotto), mai in mezzo
    const sd = Math.random() * 4 | 0, bw = .13, u = Math.random() * bw;
    const x = sd === 0 ? u * W : sd === 1 ? (1 - u) * W : Math.random() * W, y = sd === 2 ? u * H : sd === 3 ? (1 - u) * H : Math.random() * H;
    const r = R * (.025 + Math.random() * (.03 + .06 * sev)); blob(x, y, r);
    for (let d = 0; d < 4 + sev * 10; d++){ const a = Math.random() * Math.PI * 2, dd = r * (1 + Math.random() * 2.2); blob(x + Math.cos(a) * dd, y + Math.sin(a) * dd, r * (.06 + Math.random() * .18)); }
    if (Math.random() < .3 + sev * .5){ c.strokeStyle = "rgba(120,0,0,.8)"; c.lineCap = "round"; let yy = y, w = r * .25, xx = x;   // colatura
      c.beginPath(); c.moveTo(xx, yy); const L = r * (1 + Math.random() * 4 * sev); for (let s = 0; s < 8; s++){ xx += (Math.random() - .5) * w * .3; yy += L / 8; c.lineWidth = w * (1 - s / 9); c.lineTo(xx, yy); c.stroke(); c.beginPath(); c.moveTo(xx, yy); }
      blob(xx, yy, w * .7); }
  }
  // il centro resta pulito: si cancella con una sfumatura ovale
  c.globalCompositeOperation = "destination-out"; const cg = c.createRadialGradient(0, 0, 0, 0, 0, 1); cg.addColorStop(0, "rgba(0,0,0,1)"); cg.addColorStop(.66, "rgba(0,0,0,1)"); cg.addColorStop(.9, "rgba(0,0,0,0)");
  c.setTransform(W * .5, 0, 0, H * .5, W / 2, H / 2); c.fillStyle = cg; c.fillRect(-1, -1, 2, 2); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = "source-over";
  BLOOD.A = Math.min(1, BLOOD.A + .35 + sev * .65); cv.style.opacity = BLOOD.A;
  const f = $("#hurtF"); if (f){ f.style.transition = "none"; f.style.opacity = Math.min(1, .3 + sev); requestAnimationFrame(() => { f.style.transition = "opacity 1.2s"; f.style.opacity = 0; }); }
  if (navigator.vibrate) try{ navigator.vibrate(Math.round(40 + sev * 160)); }catch(e){}
  if (sev > .55 && !DU) hint(why === "caduta" ? "Che volo! Sei ferito" : "Botta fortissima! Sei ferito", 2200);
}
function bloodTick(dt){ if (BLOOD.A <= 0) return; if (performance.now() - BLOOD.t < 2500) return;
  BLOOD.A = Math.max(0, BLOOD.A - dt * .09); const cv = BLOOD.cv; if (!cv) return; cv.style.opacity = BLOOD.A; if (BLOOD.A === 0) cv.getContext("2d").clearRect(0, 0, cv.width, cv.height); }
/* ---------- edifici che coprono la visuale: quelli tra la telecamera e il personaggio (più alti della linea dello sguardo)
   si nascondono nella mappa (filtro `distance` di Naviga, window.GTV_OCC → salHideBase) e si ridisegnano qui trasparenti, così si vede dove vai.
   Il filtro della mappa si cambia solo quando cambia l'insieme degli edifici (e al massimo ogni ~0,9 s): rifarlo costa. ---------- */
const OCC = { key: "", pend: "", pendT: 0, t: 0, g: null, lat: 0, lng: 0, chk: 0 };
const OCC_MAT = new THREE.MeshLambertMaterial({ color: 0xe8e0d2, transparent: true, opacity: .2, depthWrite: false });
function occTick(now){ if (/[?&]noocc=1/.test(location.search)) return;
  if (now - OCC.chk < 180 || !BLD.O || typeof salHideBase !== "function") return; OCC.chk = now;
  let cam = null; try{ cam = map.transform.getCameraPosition(); }catch(e){}
  const hits = new Map();
  if (cam && cam.lngLat && !HOUSE.in && !BIA.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in){ const k = gmM(S.lat), ce = (cam.lngLat.lng - S.lng) * k.x, cn = (cam.lngLat.lat - S.lat) * k.y, Lh = Math.hypot(ce, cn);
    const Ha = feetZ() + 1.7 * MAN_K, alt = cam.altitude || 60;
    for (let d = .8; d < Lh; d += 1){ const p = { lat: S.lat + cn * d / Lh / k.y, lng: S.lng + ce * d / Lh / k.x }, b = bldFind(p); if (!b || hits.has(b)) continue;
      if (b.h > Ha + (alt - Ha) * d / Lh) hits.set(b, [p.lng, p.lat]); } }
  const key = [...hits.keys()].map(b => BLD.list.indexOf(b)).sort((a, b) => a - b).join(",") + "@" + (BLD.O.lat).toFixed(5);
  if (key === OCC.key){ OCC.pend = ""; return; }
  if (key !== OCC.pend){ OCC.pend = key; OCC.pendT = now; return; }
  if (now - OCC.pendT < 250 || now - OCC.t < 900) return;
  OCC.key = key; OCC.pend = ""; OCC.t = now;
  const pts = [...hits.values()];
  window.GTV_OCC = pts.length ? ["!", ["<", ["distance", { type: "MultiPoint", coordinates: pts }], .3]] : null;
  try{ salHideBase(); }catch(e){}
  // fantasmi trasparenti degli edifici nascosti
  if (OCC.g){ scene.remove(OCC.g); OCC.g.traverse(o => { if (o.geometry) o.geometry.dispose(); }); OCC.g = null; }
  if (hits.size){ const G = new THREE.Group();
    hits.forEach((pt, b) => { try{ const r0 = b.R[0], sh = new THREE.Shape(r0.map(([x, y]) => new THREE.Vector2(x, y)));
      b.R.slice(1).forEach(r => sh.holes.push(new THREE.Path(r.map(([x, y]) => new THREE.Vector2(x, y)))));
      const geo = new THREE.ExtrudeGeometry(sh, { depth: b.h, bevelEnabled: false }); geo.rotateX(-Math.PI / 2);   // y = nord → -z, altezza su y
      const m = new THREE.Mesh(geo, OCC_MAT); m.renderOrder = 2; G.add(m); }catch(e){} });
    scene.add(G); OCC.g = G; OCC.lat = BLD.O.lat; OCC.lng = BLD.O.lng; }
}
function occPos(){ if (!OCC.g) return; const k = gmM(S.lat); OCC.g.position.set((OCC.lng - S.lng) * k.x, 0, -(OCC.lat - S.lat) * k.y); }
/* ---------- NPC: 10 barche (modelli di meBarca con colori diversi, col pilota), 10 persone a piedi, 5 vigili (Polizia Locale) con la pistola ----------
   Persone e vigili sono copie del personaggio (scheletro clonato) con pantaloni e pelle di colori diversi; i vigili hanno berretto bianco,
   giubbotto blu con la scritta e la pistola in mano. 3 pugni a un vigile → cade (Death01) e lascia la pistola: «Prendi la pistola». */
const NPC = { src: null, peds: [], boats: [], built: false, gunDrop: null };
function npcBoatDefs(){ return (() => {
  const H = [["#b8182a", "#ffffff"], ["#ffffff", "#1d3f8a"], ["#2a7a3b", "#f2f2f2"], ["#f2c230", "#222222"], ["#111111", "#d23a2a"], ["#e8e1d0", "#2a6fa8"], ["#7a1f5c", "#ffffff"], ["#3fa7c9", "#ffffff"]];
  const base = [FLEET_NPC[0], FLEET_NPC[1], FLEET_NPC[3], FLEET_NPC[4], FLEET_NPC[0], FLEET_NPC[1], FLEET_NPC[2], FLEET_NPC[3], FLEET_NPC[4], FLEET_NPC[2]];
  const L = base.map((b, i) => Object.assign({}, b, { noAvatar: false, name: (b.name || "barca") + " NPC " + (i + 1), colorHull: H[i % H.length][0], colorStripe: H[i % H.length][1] }));
  // al posto di un cofano e di una patana doppi due mototopi, e in più la Finanza e la barca della spazzatura, coi loro colori e il loro equipaggio
  L[4] = Object.assign({}, LAVORO.topo, { crew: true, carico: "cassone" }); L[7] = Object.assign({}, LAVORO.topo, { crew: true, carico: "bancali", crewCol: "#2d3a2e" });
  L.push(Object.assign({}, LAVORO.gdf, { crew: true }), Object.assign({}, LAVORO.spazz, { crew: true }));
  return L;
})(); }
/* un solo scheletro per personaggio: il modello è fatto di 7 pezzi e ognuno aveva il suo scheletro da 102 ossa (stesse ossa, a meno di una scala fissa data
   dalla quantizzazione): 7 volte gli stessi calcoli e 7 tele di matrici mandate alla scheda grafica a ogni fotogramma. La scala fissa passa nella bindMatrix. */
function shareSkel(root){
  const L = []; root.traverse(o => { if (o.isSkinnedMesh) L.push(o); }); if (L.length < 2) return; const A = L[0].skeleton, inv = A.boneInverses.map(m => m.clone().invert()), M = new THREE.Matrix4();
  for (const o of L.slice(1)){ const K = o.skeleton; if (K === A || K.bones.length !== A.bones.length || K.bones.some((b, i) => b !== A.bones[i])) continue;
    const C = inv[0].clone().multiply(K.boneInverses[0]); if (!K.boneInverses.every((b, i) => { M.multiplyMatrices(inv[i], b); return M.elements.every((v, j) => Math.abs(v - C.elements[j]) < 1e-3); })) continue;
    o.bind(A, C.multiply(o.bindMatrix)); K.dispose(); } }
function cloneSkinned(src){
  const c = src.clone(true), cb = {}; c.traverse(o => { if (o.isBone) cb[o.name] = o; });
  c.traverse(o => { if (o.isSkinnedMesh){ const s = o.skeleton; o.bind(new THREE.Skeleton(s.bones.map(b => cb[b.name] || b), s.boneInverses), o.bindMatrix); } });
  shareSkel(c); return c;
}
const npcBone = (root, re) => { let b = null; root.traverse(o => { if (o.isBone && re.test(o.name)) b = o; }); return b; };
function pistolMesh(){ const G3 = pistolGLB(); if (G3) return G3; const g = new THREE.Group(), m = new THREE.MeshLambertMaterial({ color: 0x1b1b1d });
  const sl = new THREE.Mesh(new THREE.BoxGeometry(.03, .035, .17), m); sl.position.set(0, .02, .05); g.add(sl);
  const gr = new THREE.Mesh(new THREE.BoxGeometry(.028, .1, .045), m); gr.position.set(0, -.03, -.015); gr.rotation.x = -.25; g.add(gr); return g; }
function vestTex(){ const c = document.createElement("canvas"); c.width = 256; c.height = 128; const x = c.getContext("2d");
  x.fillStyle = "#1c2b55"; x.fillRect(0, 0, 256, 128); x.fillStyle = "#e8e23a"; x.fillRect(0, 84, 256, 14);
  x.fillStyle = "#fff"; x.font = "bold 30px system-ui"; x.textAlign = "center"; x.fillText("POLIZIA", 128, 40); x.fillText("LOCALE", 128, 74); return new THREE.CanvasTexture(c); }
function npcMake(kind, i){
  const S0 = NPC.src, root = new THREE.Group(), body = cloneSkinned(S0.scene); root.add(body); root.scale.setScalar(MAN_K);
  const tint = kind === "cop" ? 0x22305a : [0x2b2b2b, 0x6b4a2a, 0x3a5a8a, 0x8a8a80, 0x5a2a2a, 0x2f5a3a, 0xa08a60, 0x404a70, 0x1a1a1a, 0x7a6a9a][i % 10];
  const skin = [0xffffff, 0xf3d6c0, 0xc79a76, 0x8e6246, 0xffe8d8][i % 5];
  body.traverse(o => { if (!o.isMesh) return; const mn = (o.material && o.material.name) || "";
    if (/eyelash|LACRIMAL|Eye1|MOUTH/i.test(mn)){ o.visible = false; return; }
    // la geometria è condivisa con il personaggio: una sfera larga basta perché la scheda grafica salti chi è fuori dall'inquadratura
    if (!o.geometry.userData.npcSphere){ o.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 1.6); o.geometry.userData.npcSphere = true; }
    o.frustumCulled = true; o.material = o.material.clone();
    if (/Cloth/i.test(mn)) o.material.color.setHex(tint); else if (/Body|Head/i.test(mn)) o.material.color.setHex(skin);
    if (kind === "cop" && /Body/i.test(mn)) o.material.color.setHex(0x22305a);   // maniche e busto coperti (divisa scura)
  });
  const mixer = new THREE.AnimationMixer(body), A = S0.A, act = n => { const c = n === "idle" ? S0.idle : A[n] && A[n].clip; if (!c) return null; const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); return a; };
  const acts = { idle: act("idle"), walk: act("Walk_Loop"), run: act("Jog_Fwd_Loop"), hit: act("Hit_Chest"), death: act("Death01"), pidle: act("Pistol_Idle_Loop"), aim: act("Pistol_Aim_Neutral") };
  [acts.hit, acts.death].forEach(a => { if (a){ a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; } });
  mixer.update(0); root.updateMatrixWorld(true);
  const n = { kind, i, root, body, mixer, acts, w: {}, st: "walk", t: 0, hp: 100, lat: 0, lng: 0, hdg: Math.random() * 360, v: 0, alive: true, upd: 0 };
  if (kind === "cop"){ const head = npcBone(body, /CC_Base_Head_?\d*$/), sp = npcBone(body, /CC_Base_Spine02_?\d*$/), hand = npcBone(body, /CC_Base_R_Hand_?\d*$/);
    const box = new THREE.Box3().setFromObject(body), top = box.max.y / MAN_K, P = new THREE.Vector3();
    const put = (obj, bone, x, y, z) => { obj.position.set(x, y, z); body.add(obj); body.updateMatrixWorld(true); if (bone) bone.attach(obj); };
    // berretto bianco con fascia blu e visiera
    if (head){ head.getWorldPosition(P); body.worldToLocal(P); const cap = new THREE.Group(), W = new THREE.MeshLambertMaterial({ color: 0xf6f6f6 });
      const cr = new THREE.Mesh(new THREE.CylinderGeometry(.105, .1, .08, 16), W); cap.add(cr);
      const bd = new THREE.Mesh(new THREE.CylinderGeometry(.102, .102, .03, 16), new THREE.MeshLambertMaterial({ color: 0x1c2b55 })); bd.position.y = -.035; cap.add(bd);
      const vz = new THREE.Mesh(new THREE.BoxGeometry(.14, .012, .07), new THREE.MeshLambertMaterial({ color: 0x111111 })); vz.position.set(0, -.05, .1); cap.add(vz);
      put(cap, head, P.x, top - .05, P.z + .01); }
    // giubbotto blu con la scritta sulla schiena
    if (sp){ sp.getWorldPosition(P); body.worldToLocal(P); const v = new THREE.Group(), tex = vestTex();
      const vb = new THREE.Mesh(new THREE.BoxGeometry(.4, .42, .26), new THREE.MeshLambertMaterial({ color: 0x1c2b55 })); v.add(vb);
      const band = new THREE.Mesh(new THREE.BoxGeometry(.405, .04, .265), new THREE.MeshLambertMaterial({ color: 0xe8e23a })); band.position.y = -.1; v.add(band);
      const back = new THREE.Mesh(new THREE.PlaneGeometry(.34, .17), new THREE.MeshBasicMaterial({ map: tex })); back.position.set(0, .05, -.135); back.rotation.y = Math.PI; v.add(back);
      put(v, sp, P.x, P.y - .02, P.z); }
    if (hand){ hand.getWorldPosition(P); body.worldToLocal(P); const gun = pistolMesh(); put(gun, hand, P.x - .02, P.y - .03, P.z + .06); n.gun = gun; }
  }
  scene.add(root); return n;
}
/* ---------- turisti, veneziani e maranza (richiesta di Pietro) ----------
   Corpi, vestiti, accessori e pose in persone.js. Qui i GRUPPI: ognuno nasce, si muove e sparisce tutto intero. Al massimo tante persone quante prima (`perMax`: 10, meno su
   Android coi livelli di qualità), scelte per zona (`perMix`). Se persone.glb non si carica restano le 10 persone di prima (npc.glb, `npcTick`). */
const PER = { on: false, pool: { turista: [], veneziano: [], maranza: [] }, G: [], t: 0, vis: 0 };
const PER_V = { turista: .75, veneziano: 1.4, maranza: 1.05, corsa: 3.1 };
// monumenti davanti ai quali i turisti si fermano
const MONUM = [[45.4346, 12.3392], [45.4337, 12.3397], [45.4380, 12.3359], [45.4317, 12.3289], [45.4308, 12.3347], [45.4412, 12.3226], [45.4408, 12.3213], [45.4351, 12.3497], [45.4348, 12.3595], [45.4369, 12.3266], [45.4393, 12.3419], [45.4293, 12.3431], [45.4424, 12.3299]].map(([lat, lng]) => ({ lat, lng }));
const perMax = () => Q.l ? Math.max(0, Q.ped - Math.ceil(Q.ped / 3)) : 10;
const perD = (a, b) => { const k = gmM(S.lat); return Math.hypot((a.lat - b.lat) * k.y, (a.lng - b.lng) * k.x); };
function perMix(){ const v = (la, ln, r) => perD(S, { lat: la, lng: ln }) < r;
  if (v(45.4339, 12.3386, 330) || v(45.4380, 12.3359, 230)) return [.7, .3, 0];                              // San Marco, Rialto
  if (v(45.4382, 12.3187, 330) || v(45.4410, 12.3215, 300)) return [.4, .2, .4];                             // Piazzale Roma, stazione
  if (S.lng > 12.3445 || (S.lat > 45.4412 && S.lng > 12.3235 && S.lng < 12.3445)) return [.25, .55, .2];   // Castello, Sant'Elena, Cannaregio
  return [.4, .3, .3]; }
function perTarget(N, mar){ const f = perMix(); let m = mar && N * f[2] >= 1.5 ? (N * f[2] >= 3.5 ? 4 : 3) : 0; if (m > N) m = 0; let t = Math.round(N * f[0]); if (t === 1) t = 2; t = Math.min(t, N - m); if (t === 1) t = 0; return { turista: t, veneziano: N - m - t, maranza: m }; }
function personeBuild(){ const lite = Q.l ? 1 : 0, R = { turista: ["guida", "", "", "trolley", "", "", "", ""], veneziano: ["", "spesa", "carrello", "lavoro", "", "", "lavoro"], maranza: ["", "", "", ""] };
  for (const tipo in R) R[tipo].slice(0, R[tipo].length - (lite && tipo !== "maranza" ? 2 : 0)).forEach((ruolo, i) => { const p = personaMake(tipo, i + 1, ruolo), root = new THREE.Group(); root.add(p.body); root.scale.setScalar(MAN_K); root.visible = false; scene.add(root);
    const n = { kind: "ped", tipo, ruolo, i: NPC.peds.length, root, body: p.body, mixer: p.mixer, acts: p.acts, p, w: {}, st: "walk", t: 0, hp: 100, lat: 0, lng: 0, hdg: 0, v: 0, y: 0, alive: true, placed: false, upd: 0, g: null }; NPC.peds.push(n); PER.pool[tipo].push(n); });
  PER.on = true; }
// spazio aperto: niente case entro R metri e terra tutto attorno
const aperto = (p, R) => { for (let a = 0; a < 360; a += 45) if (!landOk(gmOff(p, a, R * .75))) return false; return !(bldReady(p) && bldEdge(p, R)); };
const perPonte = p => { brSlabY(p); return BRS.L.some(s => s.top > .4 && perD(s, p) < 13); };
const covo = p => landOk(p) && !brSlabY(p) && (aperto(p, 7) || (aperto(p, 2.4) && perPonte(p)));   // dove stanno i maranza: campi grandi o vicino a un ponte
// un posto per i maranza si cerca prima di fargli spazio (pochi tentativi per volta): se non c'è, il loro posto va agli altri
function perCovo(now){ const c = PER.covo; if (c && now - c.t < 12000 && perD(c.p, S) > 18 && perD(c.p, S) < 105) return c.p; if (now - (PER.covoT || 0) < 2500) return null; PER.covoT = now; PER.covo = null;
  for (let t = 0; t < 18; t++){ const p = gmOff(S, Math.random() * 360, 22 + Math.random() * 74); if (covo(p)){ PER.covo = { p, t: now }; return p; } } return null; }
function perSpawn(tipo, k, seen){
  const L = PER.pool[tipo].filter(n => !n.placed); if (L.length < k) return false; let mon = null; if (tipo === "turista") mon = MONUM.find(m => perD(m, S) < 130);
  for (let t = 0; t < 26; t++){ const c = mon && t % 2 ? mon : S, p = tipo === "maranza" && PER.covo && t < 20 ? gmOff(PER.covo.p, Math.random() * 360, Math.random() * 3) : gmOff(c, Math.random() * 360, c === mon ? 6 + Math.random() * 30 : 24 + Math.random() * 78), d = perD(p, S); if (d < 16 || d > 115) continue;
    if (d < Math.min(60, Q.npc) && Math.abs(angDiff(S.yaw, bearOf(S, p))) < 48 && t < 20 && !seen) continue;   // non nascono sotto gli occhi
    if (tipo === "maranza" ? !covo(p) : !(landOk(p) && landOk(gmOff(p, 0, 1)) && landOk(gmOff(p, 180, 1)))) continue;
    L.sort(() => Math.random() - .5); let M; if (tipo === "turista"){ const gd = k >= 3 && Math.random() < .55 ? L.find(n => n.ruolo === "guida") : null, rest = L.filter(n => n.ruolo !== "guida" && !(gd && n.ruolo === "trolley")); M = (gd ? [gd] : []).concat(rest).slice(0, k); if (M.length < k) return false; } else M = L.slice(0, k);
    const G = { tipo, n: M, st: tipo === "maranza" ? "cerchio" : "va", t: 0, dur: 20 + Math.random() * 25, hdg: Math.random() * 360, cool: 4 + Math.random() * 12, tr: [], c: p, seme: Math.random() * 9 };
    M.forEach((n, i) => { let q = tipo === "maranza" ? gmOff(p, i * 360 / k, .75) : gmOff(p, G.hdg + 180, i * .8); if (!landOk(q)) q = p; Object.assign(n, { lat: q.lat, lng: q.lng, placed: true, alive: true, hp: 100, st: "walk", t: 0, v: 0, y: brSlabY(q), hdg: G.hdg, g: G, tgt: null, face: null, pw: 0 }); n.root.visible = false; n.p.pose = undefined;
      Object.values(n.acts).forEach(a => { a.stop(); a.play(); a.setEffectiveWeight(0); }); n.w = {}; });
    PER.G.push(G); return true; }
  return false; }
const perOff = n => { perArma(n, null); n.placed = false; n.root.visible = false; n.g = null; };
function perDrop(G){ G.n.forEach(n => { if (n.alive && n.g === G) perOff(n); }); G.n = []; }
// regia: una volta al secondo guarda chi manca e chi è di troppo, sempre a gruppi interi
function perDirector(){
  PER.G = PER.G.filter(G => { G.n = G.n.filter(n => n.placed && n.alive); if (!G.n.length) return false; const d = Math.min(...G.n.map(n => perD(n, S))); if (d > 170 || (G.via && d > Math.min(40, Q.npc))){ perDrop(G); return false; } return true; });
  const N = perMax(), act = NPC.peds.filter(n => n.p && n.placed), tot = act.length;
  if (tot > N){ const ex = tot - N, L = PER.G.slice().sort((a, b) => { const fa = a.n.length >= ex ? a.n.length - ex : 9 + ex - a.n.length, fb = b.n.length >= ex ? b.n.length - ex : 9 + ex - b.n.length; return fa - fb || perD(b.n[0], S) - perD(a.n[0], S); }); if (L[0]) perDrop(L[0]); return; }
  if (!bldReady(S) || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in) return;
  const cnt = t => act.filter(n => n.tipo === t).length, T = perTarget(N, cnt("maranza") > 0 || (perMix()[2] > 0 && !!perCovo(performance.now()))), free = N - tot;
  // la zona è cambiata: un gruppo di troppo se ne va solo quando non lo vedi
  for (const t in T) if (cnt(t) > T[t] + 1){ const G = PER.G.find(G => G.tipo === t && G.n.every(n => !n.root.visible || perD(n, S) > Q.npc * .8)); if (G){ perDrop(G); return; } }
  if (T.maranza && !cnt("maranza")){ if (free >= T.maranza){ if (!perSpawn("maranza", T.maranza)) PER.covo = null; return; } }   // senza posto per un gruppo intero (o senza campi) niente maranza
  let x = T.turista - cnt("turista"); if (x >= 2 && free >= 2){ let k = Math.min(4, x, free); if (x - k === 1 && k > 2) k--; if (perSpawn("turista", k)) return; }
  x = T.veneziano - cnt("veneziano"); if (x >= 1 && free >= 1) perSpawn("veneziano", x >= 2 && free >= 2 && Math.random() < .45 ? 2 : 1); }
// un passo verso un punto: aggira muri e acqua, rallenta arrivando
function perStep(n, q, v, dt, off){ const d = perD(n, q); const want = d < .1 ? 0 : Math.min(v * (d > 5 ? 2.3 : d > 1.6 ? 1.5 : 1), Math.max(.25, d * 2.2)); n.v += (want - n.v) * Math.min(1, dt * 7); if (d < .1 || n.v < .02) return d;
  const b0 = bearOf(n, q) + (off || 0); let h = null; for (const a of [0, 28, -28, 58, -58, 95, -95, 140, -140]){ const b = (b0 + a * (n.lato || 1) + 720) % 360; if (landOk(gmOff(n, b, .45)) || landOk(gmOff(n, b, n.v * dt + .02)) && d < .5){ h = b; if (Math.abs(a) > 60 && a * (n.lato || 1) < 0) n.lato = -(n.lato || 1); break; } }
  if (h === null){ n.v = 0; return d; } const p = gmOff(n, h, Math.min(d, n.v * dt)); if (landOk(p)){ n.lat = p.lat; n.lng = p.lng; } n.hdg = (n.hdg + angDiff(n.hdg, h) * Math.min(1, dt * 7) + 360) % 360; return d; }
const perFace = (n, h, dt) => { n.v += (0 - n.v) * Math.min(1, dt * 9); n.hdg = (n.hdg + angDiff(n.hdg, h) * Math.min(1, dt * 5) + 360) % 360; };
// punto della scia del capogruppo a una certa distanza: chi segue passa dove è passato lui
function perTrail(G, dist){ let a = G.n[0], s = 0; for (const p of G.tr){ const d = perD(a, p); if (s + d >= dist){ const u = (dist - s) / Math.max(.01, d); return { lat: a.lat + (p.lat - a.lat) * u, lng: a.lng + (p.lng - a.lng) * u, h: p.h }; } s += d; a = p; } const L = G.tr[G.tr.length - 1]; return L ? { lat: L.lat, lng: L.lng, h: L.h } : gmOff(G.n[0], G.hdg + 180, dist); }
function perGuida(G, v, dt, now, verso){ const n = G.n[0]; let h = G.hdg;
  if (verso) h += angDiff(h, verso.h) * Math.min(1, dt * verso.w); h += Math.sin(now / 1900 + G.seme * 7) * 9 * dt;
  const a1 = landOk(gmOff(n, h, 1.2)), a2 = landOk(gmOff(n, h, 2.4)); if (!a1 || !a2){ let best = null; for (const a of [25, -25, 50, -50, 80, -80, 115, -115, 150, -150, 180]){ const b = (h + a * (G.lato || 1) + 720) % 360; if (landOk(gmOff(n, b, 1.2)) && landOk(gmOff(n, b, 2.4))){ best = b; if (Math.abs(a) > 70) G.lato = a * (G.lato || 1) > 0 ? 1 : -1; break; } } h = best ?? (h + 180) % 360; }
  G.hdg = (h + 360) % 360; let off = 0;
  // i veneziani superano chi va piano
  if (G.tipo === "veneziano") for (const o of NPC.peds){ if (o === n || !o.placed || !o.alive || o.g === G) continue; const d = perD(o, n); if (d > 2.6 || (o.v || 0) > n.v + .1 || Math.abs(angDiff(G.hdg, bearOf(n, o))) > 32) continue; const s = angDiff(G.hdg, bearOf(n, o)) > 0 ? -1 : 1; off = landOk(gmOff(n, G.hdg + s * 42, 1.3)) ? s * 42 : landOk(gmOff(n, G.hdg - s * 42, 1.3)) ? -s * 42 : 0; break; }
  n.v += (v - n.v) * Math.min(1, dt * 4); const p = gmOff(n, G.hdg + off, n.v * dt); if (landOk(p)){ n.lat = p.lat; n.lng = p.lng; } else n.v *= .5; n.hdg = (n.hdg + angDiff(n.hdg, G.hdg + off) * Math.min(1, dt * 6) + 360) % 360;
  if (!G.tr.length || perD(n, G.tr[0]) > .45){ G.tr.unshift({ lat: n.lat, lng: n.lng, h: G.hdg }); if (G.tr.length > 26) G.tr.pop(); } }
function perSegui(G, v, dt){ G.n.forEach((n, i) => { if (!i) return; const cop = G.tipo === "veneziano", q0 = perTrail(G, cop ? .15 : .55 + Math.ceil(i / 2) * .62), lat = cop ? .62 : (i % 2 ? -.36 : .36); let q = gmOff(q0, (q0.h ?? G.hdg) + 90, lat); if (!landOk(q)) q = cop ? perTrail(G, .8) : q0;
    const d = perStep(n, q, v, dt); if (d > 9){ n.lost = (n.lost || 0) + dt; if (n.lost > 5 && (!n.root.visible || n.lost > 14)){ n.lat = q0.lat; n.lng = q0.lng; n.lost = 0; } } else n.lost = 0; }); }
// foto: si sceglie l'inquadratura e ognuno ha il suo posto
function perFoto(G, mon){ const L = G.n[0], h = mon ? bearOf(L, mon) : (G.hdg + 90) % 360, foto = G.n.filter(n => n.ruolo !== "guida" && n.p.acc.some(a => a === "telefono" || a === "macchinaMano")); if (!foto.length) return false; const F = foto[Math.floor(Math.random() * foto.length)], oth = G.n.filter(n => n !== F), A = gmOff(F, h, 2.2);
  const mode = Math.random() < .4 && F.p.acc.includes("telefono") ? "selfie" : oth.length && landOk(A) && landOk(gmOff(A, h + 90, .6)) && landOk(gmOff(A, h - 90, .6)) && brSlabY(A) >= brSlabY(F) - .7 && Math.random() < .6 ? "posa" : "vista"; G.st = "foto"; G.t = 0; G.dur = 7 + Math.random() * 6; G.modo = mode;
  G.n.forEach(n => { n.tgt = null; n.arr = 0; }); F.face = mode === "selfie" ? (h + 180) % 360 : h; F.fp = mode === "selfie" ? "selfie" : "foto"; F.tgt = { lat: F.lat, lng: F.lng };
  oth.forEach((n, i) => { const s = (i % 2 ? 1 : -1) * (.32 + .42 * (i >> 1)); let q; if (n.ruolo === "guida"){ q = gmOff(F, h + 120, 1.3); n.face = h; n.fp = "guida"; } else if (mode === "posa"){ q = gmOff(A, h + 90, s); n.face = (h + 180) % 360; n.fp = i % 2 ? "posa" : null; } else if (mode === "selfie"){ q = gmOff(gmOff(F, h, .35), h + 90, s + (s > 0 ? .1 : -.1)); n.face = (h + 180) % 360; n.fp = i % 2 ? null : "posa"; } else { q = gmOff(F, h + 90, (i % 2 ? 1 : -1) * (.7 + .5 * (i >> 1))); n.face = h; n.fp = n.p.acc.includes("telefono") || n.p.acc.includes("macchinaMano") ? "foto" : "indica"; }
    n.tgt = landOk(q) ? q : { lat: n.lat, lng: n.lng }; }); return true; }
const perBase = n => n.ruolo === "guida" ? "guida" : n.p.acc.includes("trolley") || n.p.acc.includes("carrello") ? "tira" : n.p.acc.includes("borsaSpesa") ? "porta" : undefined;
function perCerchio(G, c){ G.st = "cerchio"; G.t = 0; G.dur = 25 + Math.random() * 25; G.c = c; G.n.forEach((n, i) => { n.tgt = gmOff(c, G.seme * 40 + i * 360 / G.n.length, G.n.length > 3 ? .85 : .72); if (!landOk(n.tgt)) n.tgt = { lat: c.lat, lng: c.lng }; }); }
/* ---------- Polizia e maranza rispondono al fuoco (richiesta di Pietro) ----------
   Sparando a un vigile (colpito, o mancato di poco) tutti i vigili entro 120 m ti sparano; sparando a un maranza il suo gruppo si arma: UNO solo ha la pistola,
   gli altri ti corrono addosso col coltello. Danni dalla tabella ARMI (Fortnite: pistola 26 con la distanza, coltello 20). Cadenza e precisione sono scelte del gioco.
   Nella Storia ora ci sono i punti vita (`VITA`, 100): li tolgono solo questi colpi, tornano da soli dopo 6 s tranquilli; a zero vai a terra e ti risvegli davanti all'Ospedale Civile. */
const VITA = { hp: 100, t: 0, ko: 0, el: null }, RISP = { tr: [], geo: null };
const OSPEDALE = { lat: 45.43935, lng: 12.34165, name: "Ospedale Civile" };
const rispVia = () => !!(VITA.ko || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in || CRO.on || SKY.on || S.pass || PON.trip);
function rispondi(n){ if (NOST || !n || n.du || rispVia()) return; const now = performance.now();
  if (n.kind === "cop"){ for (const c of NPC.peds) if (c.kind === "cop" && c.placed && c.alive && perD(c, S) < 120){ if (!c.fuoco) c.cad = .5 + Math.random() * 1.1; c.fuoco = now + 2e4; } return; }
  const G = n.g; if (!G || G.tipo !== "maranza") return; if (!G.armi){ G.armi = true; const L = G.n.filter(m => m.alive); G.sp = L.length ? L[Math.floor(Math.random() * L.length)] : null; G.n.forEach((m, i) => { m.pugno = .3 + i * .35; m.pw = 0; m.cad = .7 + Math.random() * .6; perArma(m, m === G.sp ? "pistola" : "coltello"); }); }
  G.via = false; G.st = "attacca"; G.t = 0; G.dur = 30; }
// colpo passato a meno di 1,5 m da un vigile o da un maranza: conta come avergli sparato
function rispVicino(o, d, len){ if (NOST) return; const k = gmM(S.lat); for (const n of NPC.peds){ if (!n.placed || !n.alive || n.fuoco || (n.g && n.g.armi) || !(n.kind === "cop" || n.tipo === "maranza")) continue;
    const x = (n.lng - S.lng) * k.x - o.x, y = (n.y || 0) + .8 - o.y, z = -(n.lat - S.lat) * k.y - o.z, t = x * d.x + y * d.y + z * d.z; if (t < 0 || t > len + 1.5) continue; if (Math.hypot(x - d.x * t, y - d.y * t, z - d.z * t) < 1.5) rispondi(n); } }
// si vedono? niente case né muri in mezzo (controllo ogni 0,3 s)
function rispVede(n, now){ if (now - (n.vdT || 0) < 300) return n.vd; n.vdT = now; const k = gmM(S.lat), e = (S.lng - n.lng) * k.x, m = (S.lat - n.lat) * k.y, d = Math.hypot(e, m), y0 = (n.y || 0) + 1.1, y1 = feetZ() + .9; n.vd = true;
  for (let t = .8; t < d - .6; t += .8){ const p = { lat: n.lat + m * t / d / k.y, lng: n.lng + e * t / d / k.x }, y = y0 + (y1 - y0) * t / d, b = bldFind(p); if (b && b.h > y && !((bits(p) || 0) & 4)){ n.vd = false; break; } if (slabAt(p).some(s => y > s.bot && y < s.top)){ n.vd = false; break; } } return n.vd; }
function rispSpara(n, d, dt){ n.cad = (n.cad ?? 1) - dt; if (n.cad > 0) return; n.cad = 1.5 + Math.random() * 1.1; const k = gmM(S.lat), r = n.hdg * Math.PI / 180;
  const mz = new THREE.Vector3((n.lng - S.lng) * k.x + Math.sin(r) * .55, (n.y || 0) + 1.32 * MAN_K, -(n.lat - S.lat) * k.y - Math.cos(r) * .55), to = new THREE.Vector3(0, (S.boat ? .3 : feetZ()) + MAN_K * .95, 0);
  const mov = S.boat ? Math.abs(S.boat.v) : S.car ? Math.abs(S.car.v) : S.v, ok = Math.random() < Math.max(.08, .42 - d * .008) * (mov > 4 ? .55 : 1);
  if (!ok){ const a = Math.random() * 6.28, q = .45 + Math.random() * .8; to.x += Math.cos(a) * q; to.z += Math.sin(a) * q; to.y += (Math.random() - .35) * q; const v = to.clone().sub(mz); to.addScaledVector(v, 12 / Math.max(6, v.length())); }
  try{ duSuono(() => wpnSnd("pistola"), Math.max(.12, Math.pow(1 - Math.min(1, d / 170), 2)), mz.x, -mz.z); }catch(e){}
  gunWFlash.position.copy(mz); gunWFlash.visible = true; gunLight.position.copy(mz); gunLight.intensity = 25; GUN.flashT = .055; rispScia(mz, to);
  if (ok) colpito(dmgAt(ARMI.pistola, d)); }
function rispScia(a, b){ const T = RISP.tr.find(q => q.t >= .09) || (RISP.tr.length < 6 ? (RISP.tr.push({ m: new THREE.Mesh(RISP.geo || (RISP.geo = new THREE.CylinderGeometry(.012, .012, 1, 5).rotateX(Math.PI / 2)), new THREE.MeshBasicMaterial({ color: 0xffe2a0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })), t: 1 }), scene.add(RISP.tr[RISP.tr.length - 1].m), RISP.tr[RISP.tr.length - 1]) : RISP.tr[0]);
  T.t = 0; T.m.position.copy(a).add(b).multiplyScalar(.5); T.m.scale.set(1, 1, a.distanceTo(b)); T.m.lookAt(b); T.m.visible = true; }
// vigile che risponde al fuoco: se ti vede entro 38 m si ferma, mira e spara, altrimenti ti viene incontro
function copFuoco(n, want, d, dt, now){ if (now > n.fuoco || d > 130 || rispVia()){ n.fuoco = 0; n.st = "walk"; n.t = 0; return; }
  if (d < 38 && rispVede(n, now)){ n.fuoco = Math.max(n.fuoco, now + 12e3); want.aim = 1; n.v = 0; n.hdg = bearOf(n, S); if (Math.abs((n.w.aim || 0)) > .7) rispSpara(n, d, dt); }
  else { perStep(n, S, 1.5, dt); n.spd = n.v; if (n.v > .3) want.run = 1; else want.pidle = 1; } }
// arma in mano ai maranza (pistola o coltello): segue il polso
function perArma(n, w){ if (n.arma){ n.root.remove(n.arma.g); n.arma = null; } if (!w) return; let g = w === "pistola" ? pistolMesh() : armModel(w); if (!g) g = new THREE.Mesh(new THREE.BoxGeometry(.02, .035, .2).translate(0, 0, -.12), new THREE.MeshLambertMaterial({ color: 0xc9ced3 })); if (w !== "pistola") g.rotation.y = Math.PI; const c = new THREE.Group(); c.add(g); n.root.add(c); n.arma = { g: c, w }; }
const PA1 = new THREE.Vector3(), PA2 = new THREE.Vector3();
function perArmaPos(n){ const A = n.arma, b = n.p.bone; if (!A) return; if (!n.alive){ A.g.visible = false; return; } A.g.visible = true; b.WristR.updateWorldMatrix(true, false); b.WristR.getWorldPosition(PA1); b.LowerArmR.getWorldPosition(PA2); n.root.worldToLocal(PA1); n.root.worldToLocal(PA2); PA2.subVectors(PA1, PA2).normalize(); A.g.position.copy(PA1).addScaledVector(PA2, .075); A.g.rotation.set(A.w === "pistola" ? 0 : -Math.max(-1, Math.min(1, PA2.y)) - .15, 0, 0); }
function perDisarma(G){ G.armi = false; G.sp = null; NPC.peds.forEach(n => { if (n.arma && (!n.g || n.g === G)) perArma(n, null); }); }
function perArmati(G, A, dt, now){ const L = A[0]; if (G.t > G.dur || rispVia() || perD(L, S) > 90){ perDisarma(G); A.forEach(n => { n.p.pose = undefined; n.pw = 0; }); G.st = "sposta"; G.dest = null; G.t = 0; return; }
  const piedi = perAMe(); A.forEach((n, i) => { if (n.st === "hit") return; const d = perD(n, S);
    if (n === G.sp){ n.pw = 0; if (d < 24 && rispVede(n, now)){ perFace(n, bearOf(n, S), dt); n.p.pose = "mira"; if ((n.p.w.mira || 0) > .8) rispSpara(n, d, dt); } else { n.p.pose = undefined; perStep(n, S, PER_V.corsa, dt); } return; }
    n.p.pose = n.pw ? "affondo" : "lama"; if (!piedi){ if (d > 7) perStep(n, S, PER_V.corsa, dt); else perFace(n, bearOf(n, S), dt); n.pw = 0; return; }
    const q = gmOff(S, bearOf(S, n) + (i - (A.length - 1) / 2) * 14, .8); if (d > 1.15) perStep(n, q, PER_V.corsa * 1.15, dt); else perFace(n, bearOf(n, S), dt);
    n.pugno = (n.pugno ?? .5) - dt; if (d < 1.3 && n.pugno <= 0 && !n.pw){ n.pw = .001; n.colpo = false; n.pugno = 1.6 + Math.random() * .9; }
    if (n.pw){ n.pw += dt; if (!n.colpo && n.pw > .3){ n.colpo = true; if (perD(n, S) < 1.4 && S.y < .7) colpito(ARMI.coltello.dmg); } if (n.pw > .6) n.pw = 0; } }); }
// punti vita nella Storia
function vitaShow(){ let m = VITA.el; if (!m){ m = VITA.el = document.createElement("div"); m.id = "vita"; m.style.cssText = "position:fixed;left:50%;bottom:calc(74px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);display:none;align-items:center;gap:8px;padding:5px 11px 5px 8px;border-radius:99px;background:rgba(10,14,22,.62);border:1px solid rgba(255,255,255,.25);z-index:4;pointer-events:none";
    m.innerHTML = '<svg viewBox="0 0 24 24" style="width:15px;height:15px;fill:#ff4d4d"><path d="M12 21s-7.5-4.6-9.6-9.2C1 8.6 3 5 6.6 5c2.1 0 3.6 1.2 5.4 3.2C13.8 6.2 15.3 5 17.4 5 21 5 23 8.6 21.6 11.8 19.5 16.4 12 21 12 21z"/></svg><u style="display:block;width:150px;height:10px;border-radius:3px;background:rgba(255,255,255,.22);overflow:hidden"><s style="display:block;height:100%"></s></u><em style="font:italic 900 13px/1 system-ui;color:#fff;min-width:24px"></em>'; (document.querySelector(".gtvUI") || document.body).appendChild(m); }
  const v = Math.max(0, Math.ceil(VITA.hp)), on = v < 100 && !PON.trip; if (m.style.display !== (on ? "flex" : "none")) m.style.display = on ? "flex" : "none"; if (v === VITA.v) return; VITA.v = v; const b = m.querySelector("s"); b.style.width = v + "%"; b.style.background = v > 60 ? "#12A361" : v > 25 ? "#ffc400" : "#ff4d4d"; m.querySelector("em").textContent = v; }
function colpito(d){ if (NOST || VITA.ko || rispVia()) return; VITA.hp = Math.max(0, VITA.hp - Math.round(d)); VITA.t = performance.now(); BLOOD.t = Math.min(BLOOD.t, VITA.t - 400); hurt(Math.min(.5, .12 + d / 90), "colpo"); vitaShow(); if (VITA.hp <= 0) vitaKo(); }
function rispBasta(){ for (const n of NPC.peds){ if (n.fuoco){ n.fuoco = 0; n.st = "walk"; n.t = 0; } } for (const G of PER.G) if (G.armi){ perDisarma(G); G.n.forEach(n => { n.p.pose = undefined; n.pw = 0; }); G.st = "sposta"; G.dest = null; G.t = 0; } }
function vitaKo(){ rispBasta(); VITA.ko = performance.now(); S.cruise = null; S.v = 0; GUN.adsOn = false; if (S.cl) try{ clDrop(); }catch(e){} if (S.boat) S.boat.thr = 0; else if (!S.car) try{ rig.cade(true); }catch(e){} hint("Sei a terra", 2400); }
function vitaRitorno(){ VITA.ko = 0; if (MIS.on) try{ misFail("sei finito a terra"); }catch(e){ console.warn(e); } if (S.car){ S.car.v = 0; try{ carExit(); }catch(e){ console.warn(e); } } if (S.boat){ S.boat.v = 0; try{ boardToggle(); }catch(e){ console.warn(e); } }
  try{ rig.cade(false); }catch(e){} S.swim = false; S.cl = null; S.fl = 0; S.y = S.vy = 0; VITA.hp = 100; BLOOD.A = Math.min(BLOOD.A, .01); BLOOD.t = 0; const d = OSPEDALE; ponStop(); S.lat = d.lat; S.lng = d.lng; ponCam(); PON.in = true; PON.trip = { p: d, t: performance.now() }; WATER.lat = 1e3; WATER.tried = false; RLAST = null; try{ map.jumpTo({ center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw }); }catch(e){}
  ponFade("A TERRA", "#b3261e", "Ti risvegli davanti a", d.name); vitaShow(); }
function rispTick(dt, now){ for (const T of RISP.tr) if (T.t < .09){ T.t += dt; T.m.material.opacity = Math.max(0, 1 - T.t / .09); if (T.t >= .09) T.m.visible = false; }
  if (VITA.ko){ if (now - VITA.ko > 2600) vitaRitorno(); return; } if (VITA.hp < 100){ if (now - VITA.t > 6000) VITA.hp = Math.min(100, VITA.hp + dt * 12); vitaShow(); } }
// te la sei presa con uno di loro a mani nude (o col coltello): il gruppo ti viene addosso per qualche secondo
function perOffeso(n){ const G = n.g; if (G && G.armi) return; if (!G || G.tipo !== "maranza" || G.st === "scappa" || G.via) return; if (G.st !== "attacca") G.t = 0; G.st = "attacca"; G.dur = 9; G.n.forEach((m, i) => { m.pugno = .3 + i * .45; }); }
const perAMe = () => !S.boat && !S.car && !S.pass && !S.swim && !S.cl && !HOUSE.in && !BIA.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in && !CRO.on && !SKY.on && S.fl < 2.5;
function perGroup(G, dt, now){ G.t += dt; G.cool -= dt; const A = G.n = G.n.filter(n => n.placed && n.alive); if (!A.length) return; const L = A[0], v = PER_V[G.tipo];
  if (G.armi) A.forEach(n => { if (n.st === "flee") n.st = "walk"; });
  if (A.some(n => n.st === "flee")){ A.forEach(n => { if (n.st !== "hit") n.st = "walk"; n.lato = 0; }); G.st = "scappa"; G.t = 0; G.dur = 7; }   // sparo sentito, o colpito uno del gruppo
  if (G.tipo === "maranza" && A.length < 2 && G.st !== "attacca"){ if (!G.via){ G.via = true; G.st = "scappa"; G.t = 0; } G.dur = 1e9; }   // mai da soli
  if (G.st === "scappa"){ A.forEach((n, i) => { const b = (i && perD(n, L) > 3 ? bearOf(n, L) : bearOf(S, L)) + (i % 2 ? 14 : -14); let q = gmOff(n, b, 3);   // scappano insieme
      if (!landOk(gmOff(n, b, 1))) for (const a of [40, -40, 80, -80, 120, -120]) if (landOk(gmOff(n, b + a, 1)) && landOk(gmOff(n, b + a, 2))){ q = gmOff(n, b + a, 3); break; } perStep(n, q, PER_V.corsa, dt); n.p.pose = undefined; });
    if (G.t > G.dur){ G.tr = []; G.hdg = L.hdg; G.cool = 15; if (G.tipo === "maranza"){ G.st = "sposta"; G.dest = null; } else G.st = "va"; G.t = 0; } return; }
  if (G.st === "attacca" && G.armi){ perArmati(G, A, dt, now); return; }
  if (G.st === "attacca"){ if (G.t > G.dur || !perAMe() || perD(L, S) > 45){ G.st = "sposta"; G.dest = null; G.t = 0; return; }
    A.forEach((n, i) => { n.p.pose = undefined; if (n.st === "hit") return; const d = perD(n, S), b = bearOf(S, n), q = gmOff(S, b + (i - (A.length - 1) / 2) * 14, .78); if (d > 1.12) perStep(n, q, PER_V.corsa * 1.15, dt); else perFace(n, bearOf(n, S), dt); n.pugno = (n.pugno ?? .5) - dt; if (d < 1.25 && n.pugno <= 0 && !n.pw){ n.pw = .001; n.colpo = false; n.acts.punch.time = 0; n.pugno = 1.5 + Math.random() * .9; }
      if (n.pw){ n.pw += dt; if (!n.colpo && n.pw > .34){ n.colpo = true; if (perD(n, S) < 1.35 && S.y < .7) hurt(.13, "pugno"); } if (n.pw > .75) n.pw = 0; } }); return; }
  if (G.tipo === "maranza"){
    if (G.st === "sposta"){ if (!G.dest){ for (let t = 0; t < 14 && !G.dest; t++){ const p = gmOff(L, Math.random() * 360, 18 + Math.random() * 50); if (covo(p)) G.dest = p; } if (!G.dest) G.dest = { lat: L.lat, lng: L.lng }; }
      const d = perD(L, G.dest); if (d < 1.6 || G.t > 70){ const c = d < 1.6 ? G.dest : { lat: L.lat, lng: L.lng }; perCerchio(G, c); G.dest = null; return; }
      perGuida(G, v, dt, now, { h: bearOf(L, G.dest), w: 1.6 }); L.p.pose = undefined; A.forEach((n, i) => { if (!i) return; const q0 = perTrail(G, i === 1 ? .1 : .75); let q = gmOff(q0, (q0.h ?? G.hdg) + 90, i % 2 ? .7 : i === 2 ? 0 : -.6); if (!landOk(q)) q = perTrail(G, i * .7); perStep(n, q, v, dt); if (perD(n, L) > 22 && !n.root.visible){ n.lat = q0.lat; n.lng = q0.lng; } n.p.pose = i === 2 ? "guarda" : undefined; }); return; }
    if (!A[0].tgt) perCerchio(G, G.c); A.forEach((n, i) => { const d = n.tgt ? perD(n, n.tgt) : 0; if (d > .25 && !(n.fermo && d < .6)){ perStep(n, n.tgt, v, dt); n.fermo = false; n.p.pose = undefined; } else { n.fermo = true; perFace(n, bearOf(n, G.c), dt); const k = Math.floor(G.t / 6 + i * 1.7) % 4; n.p.pose = k === 0 ? "parla" : k === 2 && i % 2 ? "guarda" : "tasche"; } });
    if (G.t > G.dur){ G.st = "sposta"; G.t = 0; G.dest = null; G.tr = []; G.hdg = L.hdg; A.forEach(n => { n.tgt = null; }); } return; }
  if (G.st === "foto"){ A.forEach(n => { const d = n.tgt ? perD(n, n.tgt) : 0; if (d > .22 && G.t < 5 && !n.arr){ perStep(n, n.tgt, v * 1.2, dt); n.p.pose = perBase(n); } else { n.arr = 1; perFace(n, n.face ?? n.hdg, dt); n.p.pose = Math.abs(angDiff(n.hdg, n.face ?? n.hdg)) < 40 ? (perBase(n) === "tira" ? "tira" : n.fp || undefined) : perBase(n); } });
    if (G.t > G.dur){ G.st = "va"; G.t = 0; G.cool = 18 + Math.random() * 25; G.tr = []; } return; }
  if (G.st === "chiacchiera"){ const C = G.con ? G.con.n[0] : A[1]; if (!C || !C.alive || G.t > G.dur || (G.con && G.con.st !== "chiacchiera")){ G.st = "va"; G.t = 0; G.con = null; G.cool = 30 + Math.random() * 40; G.tr = []; return; }
    const pair = G.con ? [[A[0], C]] : [[A[0], A[1]], [A[1], A[0]]]; pair.forEach(([n, o], i) => { const d = perD(n, o); if (d > 1.05) perStep(n, gmOff(o, bearOf(o, n), .85), 1, dt); else perFace(n, bearOf(n, o), dt); const b = perBase(n), mio = (Math.floor(G.t / 3.5) + (G.con ? G.turno : i)) % 2; n.p.pose = b ? b : d < 1.2 && !mio ? "parla" : undefined; }); return; }
  // in cammino
  let verso = null; if (G.tipo === "turista"){ let m = null, md = 210; for (const q of MONUM){ const d = perD(q, L); if (d < md && q !== G.visto){ md = d; m = q; } } if (m && md > 16) verso = { h: bearOf(L, m), w: .35 };
    if (G.cool < 0 && ((m && md < 75 && aperto(L, 2.6)) || brSlabY(L) > .75 || Math.random() < dt * .012)){ if (perFoto(G, m && md < 75 ? m : null)){ if (m && md < 75 && Math.random() < .5) G.visto = m; return; } G.cool = 12; } }
  else if (G.cool < 0){ G.cool = 3; if (aperto(L, 3.5) && !brSlabY(L)){ if (A.length === 2 && Math.random() < .3){ G.st = "chiacchiera"; G.t = 0; G.dur = 10 + Math.random() * 12; G.con = null; return; }
      if (A.length === 1){ const o = PER.G.find(o => o !== G && o.tipo === "veneziano" && o.st === "va" && o.n.length === 1 && perD(o.n[0], L) < 6); if (o){ [G, o].forEach((g, i) => { g.st = "chiacchiera"; g.t = 0; g.dur = 12 + G.seme; g.con = i ? G : o; g.turno = i; }); return; } } } }
  perGuida(G, v, dt, now, verso); perSegui(G, v, dt); A.forEach(n => { n.p.pose = perBase(n); }); }
function persTick(dt, now, k){
  if (now - PER.t > 900){ PER.t = now; try{ perDirector(); }catch(e){ console.warn("persone", e); } }
  for (const G of PER.G.slice()) perGroup(G, dt, now);
  S.folla = 0; const piedi = perAMe(), zMe = S.fl + (S.y || 0) * MAN_K, ts = now / 1000, L = NPC.peds;
  for (const n of L){ if (!n.p || !n.placed) continue; n.t += dt; const want = {}; let e = (n.lng - S.lng) * k.x, nn = (n.lat - S.lat) * k.y, d = Math.hypot(e, nn);
    if (d > 200 || (!n.alive && n.t > 40)){ perOff(n); continue; }
    if (!n.alive){ want.death = 1; n.p.pose = null; n.v = 0; }
    else { if (n.st === "hit"){ want.hit = 1; n.v = 0; if (n.t > .5){ const G = n.g; n.st = G && G.st === "attacca" ? "walk" : "flee"; n.t = 0; } }
      else if (n.pw) want.punch = 1; else if (n.v > 1.9) want.run = 1; else { const w = Math.min(1, n.v / .3); want.walk = w; want.idle = 1 - w; }
      // tra loro si fanno posto, e a te si scansano sempre: possono rallentarti, mai fermarti
      for (const o of L){ if (o === n || !o.placed || !o.alive) continue; const x = (n.lng - o.lng) * k.x, y = (n.lat - o.lat) * k.y, q = Math.hypot(x, y); if (q > .5 || q < 1e-3) continue; const p = { lat: n.lat + y / q * (.5 - q) * dt * 3 / k.y, lng: n.lng + x / q * (.5 - q) * dt * 3 / k.x }; if (landOk(p)){ n.lat = p.lat; n.lng = p.lng; } }
      if (piedi && d < .62 && Math.abs((n.y || 0) - zMe) < 1.1){ const me = Math.abs(angDiff(S.hdg, Math.atan2(e, nn) * 180 / Math.PI)); if (S.v > .1 && me < 80) S.folla = Math.max(S.folla, 1 - d / .62); const b = d > .02 ? Math.atan2(e, nn) * 180 / Math.PI : S.hdg + 90, s = angDiff(S.hdg, b) >= 0 ? 1 : -1, u = Math.min(.62 - d, dt * 2.6); for (const a of [b, S.hdg + s * 90, S.hdg - s * 90]){ const p = gmOff(n, a, u); if (landOk(p)){ n.lat = p.lat; n.lng = p.lng; break; } } e = (n.lng - S.lng) * k.x; nn = (n.lat - S.lat) * k.y; d = Math.hypot(e, nn); } }
    { const lw = S.gun && ARMI[curW()].rate !== 1 && curW() !== "pompa" ? [160, 120, 110, 95][Q.l] : 0; n.root.visible = d < Math.max(Q.npc, lw) && !(Q.l && d > 5 && !S.pass && Math.abs(angDiff(S.yaw, Math.atan2(e, nn) * 180 / Math.PI)) > 100); } if (!n.root.visible){ n.y = brSlabY(n); continue; }
    n.y = (n.y || 0) + (brSlabY(n) - (n.y || 0)) * Math.min(1, dt * 10); n.root.position.set(e, n.y, -nn); n.root.rotation.y = Math.PI - n.hdg * Math.PI / 180;
    npcW(n, want, dt); n.acts.walk.timeScale = Math.max(.7, Math.min(1.75, n.v / (n.p.vWalk * MAN_K))); n.acts.run.timeScale = Math.max(.8, Math.min(1.5, n.v / (n.p.vRun * MAN_K)));
    n.upd += dt; if ((Q.l ? d < 10 : d < 45) || n.upd > (Q.l ? (d < 25 ? .045 : .09) : d < 90 ? .05 : .1)){ n.mixer.update(n.upd); personaPose(n.p, n.upd, ts); n.upd = 0; }
    if (n.arma) perArmaPos(n); }
}
function npcBuildAll(){ if (NPC.built || !NPC.src || /[?&]nonpc=1/.test(location.search)) return; NPC.built = true;
  if (PS.ok) try{ personeBuild(); }catch(e){ console.warn("persone", e); PER.on = false; NPC.peds.forEach(n => scene.remove(n.root)); NPC.peds.length = 0; }
  if (!PER.on) for (let i = 0; i < 10; i++) NPC.peds.push(npcMake("ped", i));   // riserva: le persone di prima
  for (let i = 0; i < 5; i++) NPC.peds.push(npcMake("cop", i));
  NPC.peds.forEach(n => { n.root.visible = false; n.placed = false; });
}
const landOk = p => { if (casIn(p)) return false; const b = bits(p); return b !== null && (!!(b & 4) || !(b & 3)) && !onPier(p); };
const waterOk = p => { const b = bits(p); return b !== null && !!(b & 1); };
const COP_R = 32;   // i vigili restano entro 32 m dalla loro caserma
function npcSpawnPed(n){
  if (n.kind === "cop"){ const k = gmM(S.lat), L = POLIZIA.map(([lat, lng]) => ({ lat, lng, d: Math.hypot((lat - S.lat) * k.y, (lng - S.lng) * k.x) })).filter(q => q.d < 150).sort((a, b) => a.d - b.d); if (!L.length) return false; n.cas = L[n.i % Math.min(2, L.length)]; }
  for (let t = 0; t < 40; t++){ const a = Math.random() * 360, r = n.kind === "cop" ? 4 + Math.random() * (COP_R - 4) : 18 + Math.random() * 100, p = gmOff(n.kind === "cop" ? n.cas : S, a, r);
    if (landOk(p) && landOk(gmOff(p, n.hdg, 1.5))){ n.lat = p.lat; n.lng = p.lng; n.placed = true; n.alive = true; n.hp = 100; n.st = "walk"; n.t = 0; n.root.visible = true;
      if (n.kind === "cop" && n.gun && !n.gun.parent){ /* pistola rubata: ne riceve un'altra */ const hand = npcBone(n.body, /CC_Base_R_Hand_?\d*$/); if (hand){ hand.add(n.gun); } }
      Object.values(n.acts).forEach(a => { if (a){ a.stop(); a.play(); a.setEffectiveWeight(0); } }); return true; } }
  return false;
}
function npcW(n, want, dt){ for (const k in n.acts){ const a = n.acts[k]; if (!a) continue; const w0 = n.w[k] || 0, w = w0 + ((want[k] || 0) - w0) * Math.min(1, dt * 8); n.w[k] = w; a.setEffectiveWeight(w); } }
function npcTick(dt, now){
  if (!NPC.built || !S.placed) return;
  const k = gmM(S.lat), VW = (NPC.src.A.Walk_Loop ? NPC.src.A.Walk_Loop.s * MAN_K / NPC.src.A.Walk_Loop.d : 1.2);
  if (PER.on) persTick(dt, now, k);
  for (const n of NPC.peds){ if (n.p) continue;
    if (Q.l && (n.kind === "cop" ? n.i >= Math.ceil(Q.ped / 3) : n.i >= Q.ped - Math.ceil(Q.ped / 3))){ if (n.placed){ n.placed = false; n.root.visible = false; } continue; }
    if (!n.placed){ if (now - (n.tryT || 0) > 1500){ n.tryT = now; npcSpawnPed(n); } continue; }
    let e = (n.lng - S.lng) * k.x, nn = (n.lat - S.lat) * k.y, d = Math.hypot(e, nn);
    if (d > 200 || (!n.alive && n.t > 40)){ n.placed = false; n.root.visible = false; continue; }
    n.t += dt; const want = {};
    if (!n.alive){ want.death = 1; }
    else if (n.st === "hit"){ want.hit = 1; if (n.t > .45){ n.st = n.kind === "cop" ? "aim" : "flee"; n.t = 0; } }
    else if (n.fuoco) copFuoco(n, want, d, dt, now);
    else if (n.st === "aim"){ want.aim = 1; n.hdg = (Math.atan2(-e, -nn) * 180 / Math.PI + 360) % 360; if (n.t > 10){ n.st = "walk"; n.t = 0; } }
    else {
      const flee = n.st === "flee"; if (flee && n.t > 6){ n.st = "walk"; n.t = 0; }
      if (n.st === "idle"){ (n.kind === "cop" ? want.pidle = 1 : want.idle = 1); if (n.t > (n.idleT || 3)){ n.st = "walk"; n.t = 0; } }
      else {
        const v = flee ? VW * 2.6 : VW * (n.kind === "cop" ? .9 : 1); (flee ? want.run = 1 : want.walk = 1);
        if (flee){ const away = (Math.atan2(e, nn) * 180 / Math.PI + 360) % 360; n.hdg += angDiff(n.hdg, away) * Math.min(1, dt * 3); }
        else { const cs = n.kind === "cop" && n.cas; if (cs && Math.hypot((n.lat - cs.lat) * k.y, (n.lng - cs.lng) * k.x) > COP_R) n.hdg += angDiff(n.hdg, bearOf(n, cs)) * Math.min(1, dt * 1.5); else n.hdg += Math.sin(now / 1700 + n.i * 7) * 12 * dt; }
        const ahead = gmOff(n, n.hdg, 1.2);
        if (!landOk(ahead) || !landOk(gmOff(n, n.hdg, 2.4))){ let best = null; for (const a of [35, -35, 70, -70, 110, -110, 180]){ const h = (n.hdg + a + 360) % 360; if (landOk(gmOff(n, h, 1.2)) && landOk(gmOff(n, h, 2.4))){ best = h; break; } } n.hdg = best ?? (n.hdg + 180) % 360; }
        else { const q = gmOff(n, n.hdg, v * dt); n.lat = q.lat; n.lng = q.lng; }
        n.hdg = (n.hdg + 360) % 360;
        if (!flee && Math.random() < dt * .04){ n.st = "idle"; n.t = 0; n.idleT = 2 + Math.random() * 4; }
        n.spd = v; } }
    e = (n.lng - S.lng) * k.x; nn = (n.lat - S.lat) * k.y; d = Math.hypot(e, nn);
    { const lw = S.gun && ARMI[curW()].rate !== 1 && curW() !== "pompa" ? [160, 120, 110, 95][Q.l] : 0;   // con un'arma da lontano le persone si vedono (e si colpiscono) più in là
      n.root.visible = d < Math.max(Q.npc, lw) && !(Q.l && d > 5 && !S.pass && Math.abs(angDiff(S.yaw, Math.atan2(e, nn) * 180 / Math.PI)) > 100); } if (!n.root.visible) continue;   // sui telefoni Android chi è alle spalle non si anima
    { const fy = brSlabY(n); n.y = (n.y || 0) + (fy - (n.y || 0)) * Math.min(1, dt * 10); }   // sui ponti 3D camminano sull'arco, non sulla linea a terra
    n.root.position.set(e, n.y, -nn); n.root.rotation.y = Math.PI - n.hdg * Math.PI / 180;
    npcW(n, want, dt);
    // il passo segue la velocità; animazioni aggiornate meno spesso lontano
    if (n.acts.walk) n.acts.walk.timeScale = (n.spd || VW) / VW; if (n.acts.run) n.acts.run.timeScale = 1.1;
    n.upd += dt; if ((Q.l ? d < 10 : d < 45) || n.upd > (Q.l ? (d < 25 ? .045 : .09) : d < 90 ? .05 : .1)){ n.mixer.update(n.upd); n.upd = 0; }
  }
  // pistola per terra: «Prendi la pistola»
  const G = NPC.gunDrop; let near = false;
  if (G){ const ge = (G.lng - S.lng) * k.x, gn = (G.lat - S.lat) * k.y; G.m.position.set(ge, .03, -gn); near = Math.hypot(ge, gn) < 1.6 && !S.boat && !CRO.on && S.fl < 1.5; }
  NPC.gunNear = near; const W = WLOOT.near, lab = W ? (owns(W.kind) && !ARMI[W.kind].melee ? "Prendi i colpi" : "Prendi " + ARMI[W.kind].un.replace(/^una /, "la ").replace(/^un /, "il ")) : near ? (S.pist ? "Prendi i colpi" : "Prendi la pistola") : "";
  if (lab !== NPC.gunShown){ NPC.gunShown = lab; $("#bGun span").textContent = lab; $("#bGun").style.display = lab ? "flex" : "none"; }
}
function npcPunch(){
  const kn = S.gun && ARM().melee, k = gmM(S.lat); let best = null, bd = kn ? 1.4 : 1.15;
  for (const n of NPC.peds){ if (!n.placed || !n.alive) continue; const e = (n.lng - S.lng) * k.x, nn = (n.lat - S.lat) * k.y, d = Math.hypot(e, nn);
    const a = Math.atan2(e, nn) * 180 / Math.PI; if (d < bd && Math.abs(angDiff(S.hdg, a)) < 55){ bd = d; best = n; } }
  if (!best) return; const n = best;
  if (navigator.vibrate) try{ navigator.vibrate(25); }catch(e){}
  const k2 = new THREE.Vector3((n.lng - S.lng) * k.x, (n.y || 0) + FP.NPC_H * MAN_K, -(n.lat - S.lat) * k.y); hitMark(n.du ? DU.colpisci("pugno", ARMI.coltello.dmg, false) : npcDamage(n, ARMI.coltello.dmg)); if (n.p) perOffeso(n); dmgNum(k2, ARMI.coltello.dmg); if (kn) gunBurst(k2.setY((n.y || 0) + 1), "sangue");
}
/* punti vita degli NPC: 100, come in Fortnite; danni nella tabella ARMI (pugno e coltello 20) */
function npcDamage(n, dmg){
  n.hp = Math.max(0, (n.hp ?? 100) - dmg); if (n.hp <= 0){ npcKill(n); return true; }
  n.st = "hit"; n.t = 0; if (n.acts.hit){ n.acts.hit.reset(); n.acts.hit.play(); }
  return false;
}
/* soldi dei pedoni: chi va a terra lascia un rotolo di banconote (5-80 schei) che si raccoglie passandoci sopra (1,6 m) entro 60 s */
const CASH = { list: [], geo: null, mat: null };
function cashDrop(n){ const amt = 5 + Math.floor(Math.random() * 76), p = gmOff(n, ((n.hdg || 0) + 200) % 360, .5);
  if (!CASH.geo){ CASH.geo = new THREE.BoxGeometry(.16, .07, .09); CASH.mat = new THREE.MeshLambertMaterial({ color: 0x3f9b4f, emissive: 0x0d3a16 }); CASH.band = new THREE.MeshLambertMaterial({ color: 0xf2c94c, emissive: 0x403000 }); }
  const g = new THREE.Group(), a = new THREE.Mesh(CASH.geo, CASH.mat), b = new THREE.Mesh(new THREE.BoxGeometry(.04, .075, .095), CASH.band); g.add(a, b); g.scale.setScalar(MAN_K * 1.6); scene.add(g);
  CASH.list.push({ lat: p.lat, lng: p.lng, y: n.y || 0, amt, g, t0: performance.now() }); }
function cashTick(now){ if (!CASH.list.length) return; const k = gmM(S.lat), base = S.fl + (S.y || 0) * MAN_K;
  for (let i = CASH.list.length - 1; i >= 0; i--){ const c = CASH.list[i], e = (c.lng - S.lng) * k.x, nn = (c.lat - S.lat) * k.y, age = (now - c.t0) / 1000;
    if (age > 60){ scene.remove(c.g); CASH.list.splice(i, 1); continue; }
    c.g.position.set(e, c.y + .12 + Math.sin(age * 3) * .04, -nn); c.g.rotation.y = age * 1.8; c.g.visible = Math.hypot(e, nn) < 90;
    if (!S.boat && Math.hypot(e, nn) < 1.6 && Math.abs(base - c.y) < 1.2){ scene.remove(c.g); CASH.list.splice(i, 1); const got = addSchei(c.amt); hint("Hai raccolto " + got + " schei", 1800); } } }
function npcKill(n){
  n.hp = 0; n.alive = false; try{ cashDrop(n); }catch(e){} n.t = 0; n.st = "dead"; if (n.acts.death){ n.acts.death.reset(); n.acts.death.play(); }
  if (n.gun && !NPC.gunDrop){ const m = n.gun; m.parent && m.parent.remove(m); const g = new THREE.Group(); m.position.set(0, 0, 0); m.rotation.set(Math.PI / 2, 0, Math.random() * 6); g.add(m); g.scale.setScalar(MAN_K); scene.add(g);
    m.scale.set(1, 1, 1); const p = gmOff(n, (n.hdg + 70) % 360, .6); NPC.gunDrop = { lat: p.lat, lng: p.lng, m: g, gun: m, from: n }; }
}
/* ---------- Armi sparse per la mappa (richiesta di Pietro; non in BR, dove gli avversari sono solo in barca) ----------
   Tutte le armi di `ARMI`, ognuna con la sua luce colorata (`col`), sui tetti, nelle calli e nelle piazze. Posti sempre uguali, scelti dalla posizione: la mappa è divisa in celle
   di `WL_C` m e ogni cella ha, a sorte fissa, al massimo un'arma in calle, una in piazza e una su un tetto. Le celle si guardano una volta sola, quando gli edifici attorno
   sono pronti (`BLD`), quindi niente elenco da scaricare. Presa un'arma, lì ricompare dopo 5 minuti (`WL_BACK`). */
const WL_C = 55, WL_BACK = 3e5, WL_K = gmM(45.4371), WLOOT = { cells: new Map(), list: [], near: null, T: 0, pool: null, vis: [] };
const wlRnd = (a, b, c) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 2147483647 ^ 0x5bd1e995); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// che arma c'è: sui tetti di più quelle da lontano, a terra di più quelle da vicino
const WL_MIX = { tetto: [["cecchino", .3], ["fucile", .22], ["mitra", .14], ["razzi", .14], ["pompa", .1], ["pistola", .1]], terra: [["pistola", .22], ["fucile", .2], ["pompa", .18], ["coltello", .15], ["mitra", .1], ["cecchino", .08], ["razzi", .07]] };
const wlKind = (where, r) => { const L = WL_MIX[where] || WL_MIX.terra; for (const [k, p] of L){ if (r < p) return k; r -= p; } return L[0][0]; };
function wlCell(ci, cj){
  const out = [], O = { lat: 45.4 + (cj + .5) * WL_C / WL_K.y, lng: 12.2 + (ci + .5) * WL_C / WL_K.x }, at = i => ({ lat: O.lat + (wlRnd(ci, cj, i) - .5) * WL_C / WL_K.y, lng: O.lng + (wlRnd(ci, cj, i + 50) - .5) * WL_C / WL_K.x });
  const add = (where, p, y, vy) => out.push({ kind: wlKind(where, wlRnd(ci, cj, where === "tetto" ? 901 : where === "piazza" ? 902 : 903)), where, lat: p.lat, lng: p.lng, y, vy, back: 0 });
  // a terra: calle = muro entro 2 m, piazza = niente muri entro 5 m ma case entro 22 m
  const wantC = wlRnd(ci, cj, 1) < .5, wantP = wlRnd(ci, cj, 2) < .6; let c = !wantC, q = !wantP;
  for (let i = 10; i < 42 && !(c && q); i++){ const p = at(i); if (!landOk(p) || bldFind(p) || slabAt(p).length) continue;
    const e2 = bldEdge(p, 2); if (e2){ if (!c && !bldBlock(p, 0, bits(p))){ add("calle", p, 0, .35); c = true; } }
    else if (!q && !bldEdge(p, 5) && bldEdge(p, 22)){ add("piazza", p, 0, .35); q = true; } }
  // tetto: tra le case della cella quella con la sorte più bassa (non dipende dall'ordine), abbastanza grande e non altissima
  if (wlRnd(ci, cj, 3) < .55){ let best = null, br = 2;
    for (const b of BLD.list){ bldGab(b); if (b.exc || b.h > 22) continue; const x = (b.bb[0] + b.bb[2]) / 2, y = (b.bb[1] + b.bb[3]) / 2, p = { lat: BLD.O.lat + y / BLD.k.y, lng: BLD.O.lng + x / BLD.k.x };
      if (Math.abs(p.lat - O.lat) * WL_K.y > WL_C / 2 || Math.abs(p.lng - O.lng) * WL_K.x > WL_C / 2 || (b.bb[2] - b.bb[0]) * (b.bb[3] - b.bb[1]) < 40 || bldFind(p) !== b) continue;
      const r = wlRnd(Math.round(p.lat * 2e4), Math.round(p.lng * 2e4), 7); if (r < br){ br = r; best = { p, b }; } }
    if (best) add("tetto", best.p, bldTop(best.b, best.p), .35); }
  return out; }
// disegni pronti da riusare: 8 per arma al massimo, i più vicini
function wlPool(){ if (WLOOT.pool || !GUN.glb || !GUN.armi) return WLOOT.pool; const bg = new THREE.CylinderGeometry(.16, .3, 2.6, 12, 1, true).translate(0, 1.1, 0), O = {};
  for (const kind in ARMI){ let m = armModel(kind); if (kind === "pistola" || kind === "cecchino") m = bake(m); m.scale.setScalar(kind === "pistola" ? 1.9 : kind === "coltello" ? 2 : 1.15);
    const bm = new THREE.MeshBasicMaterial({ color: ARMI[kind].col, transparent: true, opacity: .3, side: THREE.DoubleSide, depthWrite: false });
    O[kind] = Array.from({ length: 8 }, () => { const g = new THREE.Group(), a = m.clone(true); a.name = "arma"; g.add(a, new THREE.Mesh(bg, bm)); g.visible = false; scene.add(g); return g; }); }
  WLOOT.pool = O; warmUp(O.fucile[0]); warmUp(O.razzi[0]); return O; }
function wlTick(now){
  if (NOST || !playing) return; const P = wlPool(); if (!P) return; const k = gmM(S.lat), busy = CRO.on || S.boat || S.car || S.pass || S.cl || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in;
  if (now - WLOOT.T > 400){ WLOOT.T = now;
    // celle nuove attorno (al massimo 3 per giro)
    if (!CRO.on && bldReady(S)){ const ci = Math.floor((S.lng - 12.2) * WL_K.x / WL_C), cj = Math.floor((S.lat - 45.4) * WL_K.y / WL_C); let n = 0;
      for (let r = 0; r <= 2 && n < 3; r++) for (let i = -r; i <= r && n < 3; i++) for (let j = -r; j <= r && n < 3; j++){ if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue; const key = (ci + i) + "," + (cj + j); if (WLOOT.cells.has(key)) continue;
        const q = { lat: 45.4 + (cj + j + .5) * WL_C / WL_K.y, lng: 12.2 + (ci + i + .5) * WL_C / WL_K.x }; if (Math.abs(q.lat - BLD.O.lat) * BLD.k.y > (Q.bld < 200 ? 75 : 90) || Math.abs(q.lng - BLD.O.lng) * BLD.k.x > (Q.bld < 200 ? 75 : 90) || bits(q) === null) continue;
        n++; const L = wlCell(ci + i, cj + j); WLOOT.cells.set(key, L); WLOOT.list.push(...L); } }
    // le più vicine entro 95 m
    const near = WLOOT.list.filter(w => now >= w.back).map(w => [Math.hypot((w.lng - S.lng) * k.x, (w.lat - S.lat) * k.y), w]).filter(x => x[0] < 95).sort((a, b) => a[0] - b[0]);
    WLOOT.vis = []; const c = {}; for (const kd in P) c[kd] = 0; for (const [, w] of near){ if (c[w.kind] >= 8) continue; WLOOT.vis.push([w, P[w.kind][c[w.kind]++]]); }
    for (const kd in P) P[kd].forEach((g, i) => { g.visible = i < c[kd] && !HOUSE.in && !BIA.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in; }); }
  const base = S.fl + (S.y || 0) * MAN_K; let best = null, bd = 1.7;
  for (const [w, g] of WLOOT.vis){ const e = (w.lng - S.lng) * k.x, n = (w.lat - S.lat) * k.y, d = Math.hypot(e, n); if (now < w.back){ g.visible = false; continue; } g.position.set(e, w.y + w.vy, -n); const a = g.children[0]; a.rotation.y = now / 900; a.position.y = .3 + Math.sin(now / 450) * .06;
    if (!busy && d < bd && Math.abs(base - w.y) < 1.3){ bd = d; best = w; } }
  WLOOT.near = best; }
// prende l'arma: chi ce l'ha già prende le munizioni
function wlTake(){ const w = WLOOT.near; if (!w) return false; w.back = performance.now() + WL_BACK; WLOOT.near = null;
  armTake(w.kind);
  gunSnd("rack"); if (navigator.vibrate) try{ navigator.vibrate([15, 40, 15]); }catch(e){} return true; }
// mette la pistola nella mano destra
function armPistol(m){ S.pist = S.gun = S.gunOwn = true; ARMI.pistola.mag = ARMI.pistola.cap; ARMI.pistola.res = ARMI.pistola.res0; GUN.rl = 0; const hand = npcBone(model, /CC_Base_R_Hand_?\d*$/);
  if (hand){ man.updateMatrixWorld(true); const P = new THREE.Vector3(); hand.getWorldPosition(P); man.worldToLocal(P); m.position.set(P.x - .02, P.y - .03, P.z + .06); m.rotation.set(0, 0, 0); man.add(m); man.updateMatrixWorld(true); hand.attach(m); }
  GUN.hand = m; wpnSet("pistola", true); setTimeout(gunHud, 0); }
function takeGun(){ if (wlTake()) return; const G = NPC.gunDrop; if (!G || !NPC.gunNear) return;
  scene.remove(G.m); NPC.gunDrop = null; NPC.gunNear = false;
  if (S.pist){ armTake("pistola"); return; }
  G.from.gun = pistolMesh(); armPistol(G.gun); hint("Hai preso la pistola del vigile", 2400); if (navigator.vibrate) try{ navigator.vibrate([15, 40, 15]); }catch(e){}
}
/* barche NPC: girano da sole dove c'è acqua (sonde davanti a ventaglio), rallentano in curva, evitano rive, bricole e altre barche */
function npcBoatsBuild(){ NPC.boats = []; if (/[?&]nonpc=1/.test(location.search)) return; (NPC.preBoats || []).forEach((m, i) => { if (!m) return;
  const g = new THREE.Group(); m.scale.setScalar(BOAT_K); g.add(m); g.visible = false; WGRP.add(g);
  NPC.boats.push({ spec: (NPC.defs || (NPC.defs = npcBoatDefs()))[i], g, m, L: m.userData.len * BOAT_K, Bw: m.userData.beam * BOAT_K, lat: 0, lng: 0, h: 0, v: 0, vt: 4, cruise: 3.5 + (i % 4) * 1.6, ph: i * 2.1, placed: false, dec: 0, want: 0, npc: true }); }); }
// zona di casa di una barca NPC (spec.zona): il punto più vicino e quanto è lontano
function npcZona(B, da){ const Z = B.spec && B.spec.zona; if (!Z) return null; const k = gmM(S.lat); let b = null; for (const [lat, lng] of Z.p){ const d = Math.hypot((lat - da.lat) * k.y, (lng - da.lng) * k.x); if (!b || d < b.d) b = { lat, lng, d }; } b.R = Z.R; return b; }
function npcBoatSpawn(B){
  const Zn = npcZona(B, S); if (Zn && Zn.d > 420) return;   // chi ha una zona di casa nasce solo lì
  for (let t = 0; t < 40; t++){ const a = Math.random() * 360, r = Zn ? Math.random() * Zn.R : 40 + Math.random() * 260, p = gmOff(Zn || S, a, r);
    if (Zn){ const k = gmM(S.lat), d = Math.hypot((p.lat - S.lat) * k.y, (p.lng - S.lng) * k.x); if (d < 40 || d > 460) continue; }
    let ok = waterOk(p); for (let j = 0; ok && j < 8; j++) ok = waterOk(gmOff(p, j * 45, Math.max(6, B.L * .62)));
    if (ok){ B.lat = p.lat; B.lng = p.lng; B.h = Math.random() * 360; B.v = 0; B.placed = true; B.g.visible = true; return; } }
}
function npcBoatTick(dt, now){
  if (!NPC.boats.length || !S.placed) return;
  const k = gmM(S.lat), t = now / 1000;
  // per ogni barca solo quelle entro 60 m e gli ostacoli entro 40, elenchi rifatti ogni 0,5 s (prima ~20 barche × ~150 a ogni fotogramma)
  const others = B => { if (!B.nbL || now - B.nbT > 500){ B.nbT = now + Math.random() * 100; const la = 60 / k.y, lo = 60 / k.x, near = o => o !== B && Math.abs(o.lat - B.lat) < la && Math.abs(o.lng - B.lng) < lo;
      B.nbL = boats.filter(near).concat(NPC.boats.filter(near), copAttive().filter(near)); B.nbS = SLABS.filter(s => (s.climb === "pole" || s.hard) && Math.abs(s.lat - B.lat) * k.y < 40 + s.hl + s.hw && Math.abs(s.lng - B.lng) * k.x < 40 + s.hl + s.hw); }
    return B.nbL.filter(o => o.placed !== false); };
  for (const B of NPC.boats){
    if (!B.placed){ if (now - (B.tryT || 0) > 2000){ B.tryT = now; npcBoatSpawn(B); } continue; }
    let e = (B.lng - S.lng) * k.x, n = (B.lat - S.lat) * k.y;
    if (B.isFar && (B.dead || B.sink)) farShow(B, 0);
    if (B.dead){ B.v = Math.max(0, B.v - 2.2 * dt); const nx = gmOff(B, B.h, B.v * dt); if (B.v > 0 && waterOk(gmOff(nx, B.h, B.L / 2))){ B.lat = nx.lat; B.lng = nx.lng; } else B.v = 0;
      e = (B.lng - S.lng) * k.x; n = (B.lat - S.lat) * k.y; if (Math.hypot(e, n) > 480){ B.placed = false; B.g.visible = false; pilotRevive(B); continue; }
      B.g.position.set(e, Math.sin(t * 1.1 + B.ph) * .05, -n); B.g.rotation.set(Math.sin(t * .9 + B.ph) * .03, (90 - B.h) * Math.PI / 180, Math.sin(t * 1.3 + B.ph) * .03, "YXZ"); continue; }
    if (B.sink){ const st = (now - B.sink.t0) / 1000, sk = Math.min(1, st / 6); B.v = 0;
      B.g.position.set(e, -sk * 2.6, -n); B.g.rotation.set(sk * .55, (90 - B.h) * Math.PI / 180, sk * .25, "YXZ");
      if (st > 12){ B.sink = null; B.placed = false; B.g.visible = false; pilotRevive(B); } continue; }
    if (Math.hypot(e, n) > 480){ B.placed = false; B.g.visible = false; continue; }
    // ogni 0,25 s: dove andare (prima dritto, poi a ventaglio sempre più largo)
    if (SIR.F.length && !B.resc && now - (B.cdT || 0) > 150){ B.cdT = now; const c = sirCede(B); B.cede = !!c; if (c){ B.want = c.want; B.vt = c.vt; B.dec = .3; } } else if (!SIR.F.length) B.cede = false;
    if (!B.resc) B.dec -= dt; if (!B.resc && B.dec <= 0){ B.dec = .25;
      const P = Math.max(10, Math.min(30, B.v * 2.5 + 8)), ray = h => [.33, .66, 1].every(f => waterOk(gmOff(B, h, P * f))) && [-1, 1].every(s => waterOk(gmOff(gmOff(B, h, P * .5), h + 90 * s, B.Bw)));
      const Zn = npcZona(B, B), giri = [0, 15, -15, 35, -35, 60, -60, 90, -90, 140, -140, 180]; if (Zn && Zn.d > Zn.R){ const v = bearOf(B, Zn); giri.sort((x, y) => Math.abs(angDiff(B.h + x, v)) - Math.abs(angDiff(B.h + y, v))); }   // fuori zona: torna verso casa
      let pick = null; for (const a of giri){ const h = (B.h + a + Math.sin(t * .3 + B.ph) * 6 + 360) % 360; if (ray(h)){ pick = a; break; } }
      B.want = pick ?? 180; B.vt = Math.abs(B.want) >= 60 ? 1.5 : B.cruise;
      // come le barche vere: il limite del canale dove sono (5 km/h nei rii, 7 Canal Grande, 11 attorno alla città, 20 in laguna), qualcuno un po' sopra
      if (!B.gond){ if (!B.over) B.over = 1 + ((B.ph * 7.3) % 1) * .25; let lim = 11; try{ lim = typeof nearKmh === "function" ? nearKmh(B.lat, B.lng) : 11; }catch(e){}
        B.vt = Math.min(B.vt, lim / 3.6 * B.over); }
      // barche davanti: rallenta e scansa
      for (const o of others(B)){ const dd = boatDistP(o, gmOff(B, B.h, Math.min(14, 4 + B.v * 1.5))); if (dd < 3){ B.vt = Math.min(B.vt, 1); B.want = 40; break; } } }
    const turn = Math.max(-1, Math.min(1, B.want / (B.cede ? 12 : 30))) * (22 + 20 * Math.min(1, B.v / 3)) * (B.cede ? 2.4 : 1) * dt; B.h = (B.h + turn + 360) % 360; B.want -= turn;
    { const vt = B.cede && Math.abs(B.want) > 70 ? Math.min(B.vt, 2) : B.vt, a = B.cede ? 2.6 : 1; B.v += Math.max(-2.5 * a * dt, Math.min(1.82 * a * dt, vt - B.v)); }
    const nx = gmOff(B, B.h, B.v * dt), tip = gmOff(nx, B.h, B.L / 2);
    const hit = !waterOk(tip) || others(B).some(o => boatDistP(o, tip) < .1) || B.nbS.some(s => inRect(s, tip)) || (S.swim && Math.hypot((S.lng - tip.lng) * k.x, (S.lat - tip.lat) * k.y) < 1.2);
    if (!hit){ B.lat = nx.lat; B.lng = nx.lng; } else { B.v = 0; B.want = 150; }
    e = (B.lng - S.lng) * k.x; n = (B.lat - S.lat) * k.y; const vis = Math.hypot(e, n) < Q.brc; B.g.visible = vis; if (!vis) continue; farShow(B, Math.hypot(e, n));
    const pl = Math.min(1, Math.max(0, (B.v - 4) / 4));
    B.g.position.set(e, Math.sin(t * 1.1 + B.ph) * .04 + pl * .1, -n);
    B.g.rotation.set(Math.sin(t * .9 + B.ph) * .02 - Math.max(-1, Math.min(1, B.want / 60)) * .06 * Math.min(1, B.v / 4), (90 - B.h) * Math.PI / 180, pl * .05 + Math.sin(t * 1.3 + B.ph) * .02, "YXZ");
  }
}
/* ---------- arrampicata: muri con i cornicioni, gru e bricole (automatica quando salti contro una superficie alla portata) ----------
   Altezze vere degli edifici (render_height della mappa, tessere z14) in BLD; oggetti 3D del gioco come "lastre" (SLABS: rettangoli con fondo e cima).
   S.fl = altezza del piano su cui stai (0 = terra/acqua), S.y = salto sopra il piano (unità del modello). S.cl = stato di arrampicata. */
const STEP = .4, FLOOR = 3.2, REACH = 2.9, HANG = 3.0 * CK, DW = .5 * CK, BODY = 2.6 * CK;   // metri (REACH = mani alzate dai piedi)
const BLD = { O: null, k: null, list: [], grid: new Map(), t: 0 }, BG = 8;
const SLABS = [];
function bldScan(){ const t0 = performance.now();
  let F = []; try{ F = map.querySourceFeatures("openmaptiles", { sourceLayer: "building" }); }catch(e){ return; }
  const O = DU ? { lat: DU.F.lat, lng: DU.F.lng } : { lat: S.lat, lng: S.lng }, k = gmM(O.lat), R = DU ? 220 : Q.bld, list = [], grid = new Map(), seen = new Set();
  const me = tileOf(O.lat, O.lng), tm = 40075016.7 * Math.cos(O.lat * Math.PI / 180) / (1 << GMT_Z);   // metri per tessera z14
  for (const f of F){ const v = f._vectorTileFeature || {}, z = f._z ?? v._z, x = f._x ?? v._x, y = f._y ?? v._y; if (z !== GMT_Z) continue;
    if (Math.abs(x - me.tx) > 1 || Math.abs(y - me.ty) > 1) continue;
    // prima il riquadro nella tessera (non costa), solo se è vicino si legge la forma
    if (v.bbox){ try{ const ext = v.extent || 4096, bb = v.bbox(), px = (me.fx - x) * ext, py = (me.fy - y) * ext, r = (R + 30) / tm * ext;
      if (bb[2] < px - r || bb[0] > px + r || bb[3] < py - r || bb[1] > py + r) continue; }catch(e){} }
    const g = f.geometry; if (!g) continue; const P = g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : null; if (!P) continue;
    const h = +(f.properties && f.properties.render_height) || 0;
    for (const rings of P){ const r0 = rings[0]; if (!r0 || r0.length < 4) continue;
      const fx = (r0[0][0] - O.lng) * k.x, fy = (r0[0][1] - O.lat) * k.y; if (Math.abs(fx) > R + 80 || Math.abs(fy) > R + 80) continue;
      if (r0.length < 12 && casVia(r0.reduce((a, q) => a + q[0], 0) / r0.length, r0.reduce((a, q) => a + q[1], 0) / r0.length)) continue;   // qui c'è la casa in affitto
      const RR = rings.map(r => r.map(([lo, la]) => [(lo - O.lng) * k.x, (la - O.lat) * k.y]));
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of RR[0]){ if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (x1 < -R || x0 > R || y1 < -R || y0 > R) continue;
      const key = Math.round(x0 * 5) + "," + Math.round(y0 * 5) + "," + Math.round(x1 * 5) + "," + Math.round(y1 * 5) + "," + h; if (seen.has(key)) continue; seen.add(key);
      const i = list.push({ R: RR, h: Math.max(3, h || 10), rh: h, bb: [x0, y0, x1, y1] }) - 1;
      for (let gx = Math.floor(x0 / BG); gx <= Math.floor(x1 / BG); gx++) for (let gy = Math.floor(y0 / BG); gy <= Math.floor(y1 / BG); gy++){ const kk = gx + "," + gy; let a = grid.get(kk); if (!a) grid.set(kk, a = []); a.push(i); } } }
  if (list.length) casBld(list, grid, O, k, R);
  bldFloors(list, grid);
  if (list.length || !BLD.O){ BLD.O = O; BLD.k = k; BLD.list = list; BLD.grid = grid; }
  BLD.t = performance.now(); slowNote("gioco:bldScan", BLD.t - t0);
}
/* piani veri degli edifici (case con gli STILI_CASE): l'altezza della mappa (render_height di OpenMapTiles) viene da height o da
   building:levels × 3,66 m (5 m se non c'è niente). Livelli → piani da 3,2 m; height esplicita → si tiene; niente dati → 3-4 piani
   dalla sagoma, mai più dei vicini noti entro 30 m. La mappa disegna gli stessi edifici con la stessa regola (`CASE_HEXPR` in lite). */
function bldFloors(list, grid){
  for (const b of list){ const rh = b.rh || 0, n = Math.round(rh / 3.66);
    if (rh > 5.5 && n >= 1 && Math.abs(rh - n * 3.66) < .6 && rh < 45){ b.fl = n; b.h = n * CASA_FL; }
    else if (rh > 5.5){ b.fl = Math.max(1, Math.round(rh / CASA_FL)); b.h = rh; }
    else b.fl = 0; }
  for (const b of list) if (!b.fl){ const r = b.R[0]; let A = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) A += r[j][0] * r[i][1] - r[i][0] * r[j][1]; A = Math.abs(A / 2);
    let est = A < 90 ? 3 : 4, nmax = 0; const [x0, y0, x1, y1] = b.bb;
    for (let gx = Math.floor((x0 - 30) / BG); gx <= Math.floor((x1 + 30) / BG); gx++) for (let gy = Math.floor((y0 - 30) / BG); gy <= Math.floor((y1 + 30) / BG); gy++)
      for (const j of grid.get(gx + "," + gy) || []){ const o = list[j]; if (o !== b && o.fl && o.rh > 5.5 && o.h > nmax) nmax = o.h; }
    if (nmax) est = Math.max(1, Math.min(est, Math.floor(nmax / CASA_FL + .01)));
    b.fl = est; b.h = est * CASA_FL; }
}
const bldLoc = p => [(p.lng - BLD.O.lng) * BLD.k.x, (p.lat - BLD.O.lat) * BLD.k.y];
const bldReady = p => BLD.O && BLD.list.length && Math.abs((p.lat - BLD.O.lat) * 111320) < 120 && Math.abs((p.lng - BLD.O.lng) * BLD.k.x) < 120;
function pip(R, x, y){ let c = false; for (const r of R) for (let i = 0, j = r.length - 1; i < r.length; j = i++){ const xi = r[i][0], yi = r[i][1], xj = r[j][0], yj = r[j][1];
  if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; }
function bldFind(p){ if (!bldReady(p) || cavBits(p)) return null; const [x, y] = bldLoc(p), a = BLD.grid.get(Math.floor(x / BG) + "," + Math.floor(y / BG)); if (!a) return null;
  let best = null; for (const i of a){ const b = BLD.list[i]; if (x < b.bb[0] || x > b.bb[2] || y < b.bb[1] || y > b.bb[3]) continue; if ((!best || b.h > best.h) && pip(b.R, x, y)) best = b; } return best; }
// lato di edificio più vicino a un punto (entro rmax m): punto sul muro, normale verso fuori, edificio
function bldEdge(p, rmax, only){ if (!bldReady(p)) return null; const [x, y] = bldLoc(p); let best = null;
  const cells = new Set(); for (let gx = Math.floor((x - rmax) / BG); gx <= Math.floor((x + rmax) / BG); gx++) for (let gy = Math.floor((y - rmax) / BG); gy <= Math.floor((y + rmax) / BG); gy++) (BLD.grid.get(gx + "," + gy) || []).forEach(i => cells.add(i));
  for (const i of cells){ const b = BLD.list[i]; if (only && b !== only) continue; if (x < b.bb[0] - rmax || x > b.bb[2] + rmax || y < b.bb[1] - rmax || y > b.bb[3] + rmax) continue;
    for (const r of b.R) for (let j = 1; j < r.length; j++){ const ax = r[j - 1][0], ay = r[j - 1][1], ex = r[j][0] - ax, ey = r[j][1] - ay, L2 = ex * ex + ey * ey; if (L2 < 1e-4) continue;
      const t = Math.max(0, Math.min(1, ((x - ax) * ex + (y - ay) * ey) / L2)), cx = ax + ex * t, cy = ay + ey * t, d = Math.hypot(x - cx, y - cy);
      if (d <= rmax && (!best || d < best.d)) best = { d, cx, cy, ex, ey, b }; } }
  if (!best) return null; const L = Math.hypot(best.ex, best.ey); let nx = -best.ey / L, ny = best.ex / L;   // normale del lato
  const tx = best.cx + nx * .2, ty = best.cy + ny * .2; if (pip(best.b.R, tx, ty)){ nx = -nx; ny = -ny; }   // verso fuori dall'edificio
  return { C: { lat: BLD.O.lat + best.cy / BLD.k.y, lng: BLD.O.lng + best.cx / BLD.k.x }, nb: (Math.atan2(nx, ny) * 180 / Math.PI + 360) % 360, b: best.b, d: best.d };
}
// altezza dell'edificio in un punto della mappa delle collisioni (undefined = edifici non ancora letti)
/* ---------- case comuni in 3D con gli STILI_CASE (stili-case.js, dalle foto di Pietro) ----------
   Gli edifici della mappa attorno al personaggio (piante di `BLD`, 160 m) si rivestono senza cambiarne pianta, posizione e altezza
   (piani veri da `bldFloors`): muri 6 cm fuori da quelli della mappa, a arcate di 2,6 m per piano di 3,2 m dell'atlante (`caseAtlante`),
   centrate su ogni lato con l'avanzo ai capi in muro liscio (niente finestre stirate). Lo stile si sceglie dal fronte: lato che tocca
   l'acqua (campioni a 2 m fuori dal muro) largo su canale (acqua ≥ 16 m) → palazzettoCanale o mattoniGotico; stretto o su rio →
   casaStretta (fronte < 6,5 m) o rioStretto; niente acqua → casaSemplice. Porta d'acqua solo a metà del lato più lungo sull'acqua,
   porte di terra sui lati lunghi senz'acqua. Seme fisso dalla posizione: tinta dell'intonaco e dei coppi (colori nei vertici), colore
   delle persiane, alcune chiuse, altana su ~1 casa su 3. Tetto a due falde in coppi sulle piante quasi rettangolari, piano altrove;
   balconi in pietra con balaustri sul fronte, cornicione, camino veneziano. 3 disegni in tutto: muri, tetti, dettagli.
   Esclusi: zone 3D di Naviga (`salAll()`), Cantiere Selva e casa (`GTVH`). Gli edifici nascosti dalla visuale (`OCC`) spariscono anche qui. */
const CASE = { O: null, walls: null, roofs: null, dets: null, rng: [], key: "", tex: null, t: 0 };
function caseExcluded(cx, cy, R){   // centro in metri da BLD.O
  const lng = BLD.O.lng + cx / BLD.k.x, lat = BLD.O.lat + cy / BLD.k.y;
  try{ if (typeof salAll === "function") for (const z of salAll()){ if (z.casa){ if (z.fp && pip([z.fp], lng, lat)) return true; if (R && z.casa.some(q => pip(R, (q[0] - BLD.O.lng) * BLD.k.x, (q[1] - BLD.O.lat) * BLD.k.y))) return true; continue; } const b = z.box; if (b && lng > b[0] && lng < b[2] && lat > b[1] && lat < b[3]) return true; } }catch(e){}
  for (const k in GTVH){ const L = GTVH[k]; if (!L) continue; for (const gj of L){ const R = gj.coordinates && gj.coordinates[0]; if (R && pip([R], lng, lat)) return true; } }
  return false;
}
function caseRnd(lat, lng){ let a = (Math.round(lat * 2e4) * 73856093) ^ (Math.round(lng * 2e4) * 19349663); a = Math.imul(a ^ (a >>> 13), 0x5bd1e995) | 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const caseWet = (x, y) => { const b = bits({ lat: BLD.O.lat + y / BLD.k.y, lng: BLD.O.lng + x / BLD.k.x }); return b !== null && !!(b & 1) && !(b & 4); };
const hexRGB = h => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
const CASA_NEU = hexRGB(CASA_NEUTRO);
/* falde del tetto di una casa (null = piano o casa non rivestita): la stessa forma per il disegno e per chi ci cammina sopra */
function bldGab(b){ if (b.gab !== undefined) return b.gab; b.gab = null; b.gabH = 0; if (/[?&]nocase=1/.test(location.search)) return null;
  const r0 = b.R[0]; let cx = 0, cy = 0; for (const [px, py] of r0){ cx += px; cy += py; } if (caseExcluded(cx / r0.length, cy / r0.length, b.R)){ b.exc = true; return null; }
  if (!HOME.casa){ const q = gmOff(HOME, (HOME.out + 180) % 360, 1.5); if (pip(b.R, (q.lng - BLD.O.lng) * BLD.k.x, (q.lat - BLD.O.lat) * BLD.k.y)){ b.exc = true; return null; } }
  const ring = r0, n = ring.length; let lg = null; for (let i = 0; i < n - 1; i++){ const L = Math.hypot(ring[i + 1][0] - ring[i][0], ring[i + 1][1] - ring[i][1]); if (!lg || L > lg.L) lg = { L, ux: (ring[i + 1][0] - ring[i][0]) / L, uy: (ring[i + 1][1] - ring[i][1]) / L }; }
  let gab = null;
  if (b.R.length === 1 && n <= 12 && lg){ let ux = lg.ux, uy = lg.uy, s0 = 1e9, s1 = -1e9, q0 = 1e9, q1 = -1e9; for (const [px, py] of ring){ const s = px * ux + py * uy, q = -px * uy + py * ux; s0 = Math.min(s0, s); s1 = Math.max(s1, s); q0 = Math.min(q0, q); q1 = Math.max(q1, q); }
      let Ap = 0; for (let i = 0, j = n - 1; i < n; j = i++) Ap += ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1]; Ap = Math.abs(Ap / 2);
      if (Ap / ((s1 - s0) * (q1 - q0)) > .9){ if (s1 - s0 < q1 - q0){ [ux, uy] = [-uy, ux]; [s0, s1, q0, q1] = [q0, q1, -s1, -s0]; }
        if (q1 - q0 >= 3 && q1 - q0 <= 14) gab = { ux, uy, vx: -uy, vy: ux, s0, s1, q0, q1 }; } }
  if (gab) b.gabH = (gab.q1 - gab.q0) / 2 * GAB_T; return b.gab = gab; }
const GAB_T = Math.tan(22 * Math.PI / 180);
// quota del tetto in un punto (metri dal centro di BLD): sulle falde sale verso il colmo
function bldTop(b, p){ const g = bldGab(b); if (!g) return b.h; const [x, y] = bldLoc(p), q = -x * g.uy + y * g.ux; return b.h + Math.max(0, (g.q1 - g.q0) / 2 - Math.abs(q - (g.q0 + g.q1) / 2)) * GAB_T; }
function caseBuild(){ CASE.job = null; for (const _ of caseGen()); }
// a pezzi: qualche millisecondo per fotogramma, intanto restano le case di prima. `BLD` può cambiare nel frattempo: si rimette quello di partenza mentre si lavora
function caseStep(ms){ const J = CASE.job, keep = { O: BLD.O, k: BLD.k, list: BLD.list, grid: BLD.grid, t: BLD.t }, t0 = performance.now(); Object.assign(BLD, J.B);
  try{ while (performance.now() - t0 < ms) if (J.it.next().done){ CASE.job = null; break; } }catch(e){ CASE.job = null; CASE.bldT = J.B.t; console.warn("case", e); }finally{ Object.assign(BLD, keep); } }
function* caseGen(){
  if (!BLD.O || !BLD.list.length) return; const t0 = performance.now();
  if (!CASE.tex){ const A = caseAtlante(), t = new THREE.CanvasTexture(A.canvas); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = renderer ? Math.min(8, renderer.capabilities.getMaxAnisotropy()) : 4; CASE.tex = t; CASE.A = A;
    const mt = new THREE.CanvasTexture(A.mask); mt.anisotropy = t.anisotropy; CASE.mtex = mt;
    const r = new THREE.CanvasTexture(coppiCanvas()); r.colorSpace = THREE.SRGBColorSpace; r.wrapS = r.wrapT = THREE.RepeatWrapping; r.anisotropy = t.anisotropy; CASE.rtex = r; }
  const A = CASE.A, AW = A.cols * A.cw, AH = A.rows * A.ch, PAD = 2;
  const P = [], N = [], U = [], C = [], RP = [], RU = [], RC = [], DP = [], DC = [], rng = [];
  const uvOf = i => { const c = i % A.cols, r = Math.floor(i / A.cols); return [(c * A.cw + PAD) / AW, ((c + 1) * A.cw - PAD) / AW, 1 - ((r + 1) * A.ch - PAD) / AH, 1 - (r * A.ch + PAD) / AH]; };
  let tint = [1, 1, 1], rtint = [1, 1, 1];
  // muro: da (ax,ay) a (bx,by) in metri (x est, y nord), scena z = −nord; f0..f1 = parte del riquadro in larghezza
  const quad = (ax, ay, bx, by, y0, y1, nx, ny, ci, f0 = 0, f1 = 1) => { const [u0, u1, v0, v1] = uvOf(ci), ua = u0 + (u1 - u0) * f0, ub = u0 + (u1 - u0) * f1;
    P.push(ax, y0, -ay, bx, y0, -by, bx, y1, -by, ax, y0, -ay, bx, y1, -by, ax, y1, -ay); for (let i = 0; i < 6; i++){ N.push(nx, 0, -ny); C.push(tint[0], tint[1], tint[2]); }
    U.push(ua, v0, ub, v0, ub, v1, ua, v0, ub, v1, ua, v1); };
  const rtri = (a, b, c, ua, ub, uc) => { RP.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]); RU.push(ua[0], ua[1], ub[0], ub[1], uc[0], uc[1]); const t = rtint; RC.push(t[0], t[1], t[2], t[0], t[1], t[2], t[0], t[1], t[2]); };
  const dtri = (a, b, c, col) => { DP.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]); DC.push(col[0], col[1], col[2], col[0], col[1], col[2], col[0], col[1], col[2]); };
  const W3 = (x, y, h) => [x, h, -y];
  // scatola in un riferimento (o + u·s + v·d), s0..s1, d0..d1, quota y0..y1
  const fbox = (ox, oy, ux, uy, vx, vy, s0, s1, d0, d1, y0, y1, col) => { const pt = (s, d) => [ox + ux * s + vx * d, oy + uy * s + vy * d];
    const c = [pt(s0, d0), pt(s1, d0), pt(s1, d1), pt(s0, d1)], bt = c.map(p => W3(p[0], p[1], y0)), tp = c.map(p => W3(p[0], p[1], y1));
    dtri(tp[0], tp[1], tp[2], col); dtri(tp[0], tp[2], tp[3], col); const cb = col.map(v => v * .72); dtri(bt[0], bt[2], bt[1], cb); dtri(bt[0], bt[3], bt[2], cb);
    for (let i = 0; i < 4; i++){ const j = (i + 1) % 4, cs = col.map(v => v * (.8 + .08 * (i % 2))); dtri(bt[i], bt[j], tp[j], cs); dtri(bt[i], tp[j], tp[i], cs); } };
  const frust = (cx, cy, y0, y1, r0, r1, col, n = 6) => { for (let i = 0; i < n; i++){ const a0 = i / n * Math.PI * 2, a1 = (i + 1) / n * Math.PI * 2, cs = col.map(v => v * (.78 + .22 * Math.abs(Math.cos(a0 + .6))));
    const p0 = W3(cx + Math.cos(a0) * r0, cy + Math.sin(a0) * r0, y0), p1 = W3(cx + Math.cos(a1) * r0, cy + Math.sin(a1) * r0, y0), q0 = W3(cx + Math.cos(a0) * r1, cy + Math.sin(a0) * r1, y1), q1 = W3(cx + Math.cos(a1) * r1, cy + Math.sin(a1) * r1, y1);
    dtri(p0, p1, q1, cs); dtri(p0, q1, q0, cs); dtri(W3(cx, cy, y1), q0, q1, col); } };
  const STONE = [.9, .88, .84], WOOD = [.46, .34, .23], BRICK = [.6, .31, .21], BELL = [.9, .87, .82];
  const chimney = (cx, cy, yb, yt) => { fbox(cx, cy, 1, 0, 0, 1, -.22, .22, -.22, .22, yb, yt, BRICK); frust(cx, cy, yt, yt + .75, .26, .5, BELL); frust(cx, cy, yt + .75, yt + .85, .52, .52, BELL.map(v => v * .92)); frust(cx, cy, yt + .85, yt + 1.12, .3, .02, [.55, .3, .2]); };
  const altana = (ox, oy, ux, uy, aw, ad, yp, ybot) => { const vx = -uy, vy = ux;
    for (const s of [-1, 1]) for (const d of [-1, 1]){ const s0 = s * (aw / 2 - .15), d0 = d * (ad / 2 - .15), y = ybot(s0, d0); fbox(ox, oy, ux, uy, vx, vy, s0 - .12, s0 + .12, d0 - .12, d0 + .12, y - .1, yp, BRICK); }
    fbox(ox, oy, ux, uy, vx, vy, -aw / 2, aw / 2, -ad / 2, ad / 2, yp, yp + .12, WOOD);
    const rail = WOOD.map(v => v * .85);
    for (const d of [-1, 1]){ const dd = d * (ad / 2 - .04); fbox(ox, oy, ux, uy, vx, vy, -aw / 2, aw / 2, dd - .04, dd + .04, yp + 1.05, yp + 1.12, rail); fbox(ox, oy, ux, uy, vx, vy, -aw / 2, aw / 2, dd - .03, dd + .03, yp + .3, yp + .35, rail);
      for (let s = -aw / 2 + .04; s <= aw / 2; s += aw / 6) fbox(ox, oy, ux, uy, vx, vy, s - .03, s + .03, dd - .03, dd + .03, yp + .12, yp + 1.05, rail); }
    for (const s of [-1, 1]){ const ss = s * (aw / 2 - .04); fbox(ox, oy, ux, uy, vx, vy, ss - .04, ss + .04, -ad / 2, ad / 2, yp + 1.05, yp + 1.12, rail); fbox(ox, oy, ux, uy, vx, vy, ss - .03, ss + .03, -ad / 2, ad / 2, yp + .3, yp + .35, rail); } };
  const hx = !HOME.casa ? (() => { const q = gmOff(HOME, (HOME.out + 180) % 360, 1.5); return [(q.lng - BLD.O.lng) * BLD.k.x, (q.lat - BLD.O.lat) * BLD.k.y]; })() : null;
  const one = b => {
    const r0 = b.R[0]; let cx = 0, cy = 0; for (const [px, py] of r0){ cx += px; cy += py; } cx /= r0.length; cy /= r0.length;
    if (caseExcluded(cx, cy, b.R) || (hx && pip(b.R, hx[0], hx[1]))){ rng.push(null); return; }
    const w0 = P.length / 3, rr0 = RP.length / 3, d0i = DP.length / 3, H = b.h, fl = Math.max(1, b.fl || Math.round(H / CASA_FL)), fh = H / fl;
    const R = caseRnd(BLD.O.lat + cy / BLD.k.y, BLD.O.lng + cx / BLD.k.x);
    // lati: lunghezza, direzione, normale verso fuori, acqua davanti
    const E = [], far = Math.hypot(cx, cy) > Q.det;   // lontano (Android): niente balconi, cornicioni, camini e altane
    for (let ri = 0; ri < b.R.length; ri++){ const ring = b.R[ri]; let Ar = 0; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) Ar += ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1];
      const outRight = ri === 0 ? Ar > 0 : Ar < 0;
      for (let i = 0; i < ring.length - 1; i++){ const [ax, ay] = ring[i], [bx, by] = ring[i + 1], L = Math.hypot(bx - ax, by - ay); if (L < .4) continue;
        let nx = (by - ay) / L, ny = -(bx - ax) / L; if (!outRight){ nx = -nx; ny = -ny; }
        const o = .06; let Ax = ax + nx * o, Ay = ay + ny * o, Bx = bx + nx * o, By = by + ny * o; if (!outRight){ [Ax, Bx] = [Bx, Ax]; [Ay, By] = [By, Ay]; }
        const e = { Ax, Ay, Bx, By, L, nx, ny, tx: (Bx - Ax) / L, ty: (By - Ay) / L, wet: false, wid: 0, inner: ri > 0 };
        if (L >= 2 && ri === 0){ let w = 0; for (const t of [.25, .5, .75]) if (caseWet(Ax + (Bx - Ax) * t + nx * 2, Ay + (By - Ay) * t + ny * 2)) w++;
          if (w >= 2){ e.wet = true; const mx = (Ax + Bx) / 2, my = (Ay + By) / 2; let d = 2; while (d < 60 && caseWet(mx + nx * (d + 2), my + ny * (d + 2))) d += 2; e.wid = d; } }
        E.push(e); } }
    const wetE = E.filter(e => e.wet).sort((a, c) => c.L - a.L), front = wetE[0] || E.filter(e => !e.inner).sort((a, c) => c.L - a.L)[0];
    let st = "casaSemplice";
    if (wetE.length){ const f = wetE[0]; st = f.wid >= 16 && f.L >= 8 ? (R() < .55 ? "palazzettoCanale" : "mattoniGotico") : f.L < 6.5 ? "casaStretta" : "rioStretto"; }
    b.stile = st;
    // colore dell'intonaco: uno dei colori veneziani dello stile (seme fisso della casa), le case semplici a volte a mattoni a vista
    if (st === "casaSemplice" && R() < .2) st = "casaSempliceMattoni";
    const sp = CASA_STILE[st], cid = A.idx[st], shV = R() < .5 ? 0 : 1, brick = !!sp.brick;
    const pal = CASA_PAL[st], pcol = pal ? pal[Math.floor(R() * pal.length) % pal.length] : null, lum = .95 + R() * .1;
    if (pcol){ const t = hexRGB(pcol); tint = t.map((v, i) => v / CASA_NEU[i] * lum); } else tint = [1, 1, 1];
    const rl = .84 + R() * .26; rtint = [rl, rl * (.94 + R() * .1), rl * (.9 + R() * .14)];
    const balFl = sp.noBal || fl < 3 ? [] : (st === "palazzettoCanale" || st === "mattoniGotico") && fl >= 4 ? [1, 2] : [1];
    for (const e of E){
      const nb = Math.floor(e.L / CASA_BAY), m = (e.L - nb * CASA_BAY) / 2, mid = Math.floor((nb - 1) / 2);
      const door = e.wet ? (e === wetE[0] && nb >= 1 ? "W" : null) : (!e.inner && e.L > 5 && nb >= 2 ? "D" : null);
      const at = s => [e.Ax + e.tx * s, e.Ay + e.ty * s];
      for (let f = 0; f < fl; f++){ const y0 = f * fh, y1 = y0 + fh, plain = f === 0 ? cid.PG : cid.P;
        if (nb === 0){ const [p0x, p0y] = at(0), [p1x, p1y] = at(e.L); quad(p0x, p0y, p1x, p1y, y0, y1, e.nx, e.ny, plain, 0, Math.min(1, e.L / CASA_BAY)); continue; }
        if (m > .03){ const [a1, a2] = at(0), [b1, b2] = at(m), [c1, c2] = at(e.L - m), [d1, d2] = at(e.L), fr = m / CASA_BAY;
          quad(a1, a2, b1, b2, y0, y1, e.nx, e.ny, plain, 1 - fr, 1); quad(c1, c2, d1, d2, y0, y1, e.nx, e.ny, plain, 0, fr); }
        for (let q = 0; q < nb; q++){ const s0 = m + q * CASA_BAY, [a1, a2] = at(s0), [b1, b2] = at(s0 + CASA_BAY); let ci;
          if (f === 0) ci = door && q === mid ? cid[door] : cid.G;
          else if (e === front && q === mid && balFl.includes(f)) ci = cid.B;
          else if (f === fl - 1 && fl >= 2) ci = cid.T;
          else ci = R() < .18 ? (shV ? cid.FC2 : cid.FC) : (shV ? cid.F2 : cid.F);
          quad(a1, a2, b1, b2, y0, y1, e.nx, e.ny, ci);
          if (ci === cid.B && !far){   // balcone in pietra con balaustri
            const sc = s0 + CASA_BAY / 2, bw = sp.balW || 1.4, dep = sp.balD || .5, yb = y0 + .12, ox = e.Ax, oy = e.Ay;
            fbox(ox, oy, e.tx, e.ty, e.nx, e.ny, sc - bw / 2 - .05, sc + bw / 2 + .05, 0, dep, yb - .14, yb, STONE);
            for (const sd of [-1, 1]) fbox(ox, oy, e.tx, e.ty, e.nx, e.ny, sc + sd * (bw / 2 - .12) - .06, sc + sd * (bw / 2 - .12) + .06, 0, dep - .06, yb - .4, yb - .14, STONE.map(v => v * .92));
            fbox(ox, oy, e.tx, e.ty, e.nx, e.ny, sc - bw / 2, sc + bw / 2, dep - .16, dep - .02, yb + .58, yb + .66, STONE);
            for (const sd of [-1, 1]) fbox(ox, oy, e.tx, e.ty, e.nx, e.ny, sc + sd * bw / 2 - .07, sc + sd * bw / 2 + .07, 0, dep - .02, yb, yb + .66, STONE);
            for (let s = sc - bw / 2 + .2; s < sc + bw / 2 - .1; s += .19) fbox(ox, oy, e.tx, e.ty, e.nx, e.ny, s - .035, s + .035, dep - .12, dep - .05, yb, yb + .58, STONE); } } }
      if (!e.inner && e.L > 1 && !far) fbox(e.Ax, e.Ay, e.tx, e.ty, e.nx, e.ny, -.05, e.L + .05, -.02, .2, H - .24, H, STONE);   // cornicione
    }
    // tetto: a due falde sulle piante quasi rettangolari (colmo sul lato lungo), piano altrove
    const ring = r0;
    const gab = bldGab(b);
    let lg = null; if (!gab) for (let i = 0; i < r0.length - 1; i++){ const dx = r0[i + 1][0] - r0[i][0], dy = r0[i + 1][1] - r0[i][1], L = Math.hypot(dx, dy); if (L > .4 && (!lg || L > lg.L)) lg = { L, ux: dx / L, uy: dy / L }; }   // lato più lungo: direzione dell'altana sui tetti piani (mancava: la costruzione delle case si fermava con un errore)
    const tp = Math.tan(22 * Math.PI / 180); let roofY = () => H + .04, ridge = H;
    if (gab){ const { ux, uy, vx, vy, s0, s1, q0, q1 } = gab, o = .22, qm = (q0 + q1) / 2, hw = (q1 - q0) / 2, rh = hw * tp; ridge = H + rh;
      const pt = (s, q, y) => W3(ux * s + vx * q, uy * s + vy * q, y), yE = H - o * tp, sl = (hw + o) / Math.cos(22 * Math.PI / 180) / 1.6;
      const S0 = s0 - .15, S1 = s1 + .15;
      for (const sd of [1, -1]){ const qe = sd > 0 ? q1 + o : q0 - o, a = pt(S0, qe, yE), c = pt(S1, qe, yE), d = pt(S1, qm, ridge), e2 = pt(S0, qm, ridge), uA = [S0 / 1.6, 0], uC = [S1 / 1.6, 0], uD = [S1 / 1.6, sl], uE = [S0 / 1.6, sl];
        if (sd > 0){ rtri(a, d, c, uA, uD, uC); rtri(a, e2, d, uA, uE, uD); } else { rtri(a, c, d, uA, uC, uD); rtri(a, d, e2, uA, uD, uE); } }
      const gcol = (brick ? hexRGB(sp.brick) : hexRGB(pcol || sp.col)).map(v => v * lum * .92);
      for (const s of [s0 - .06, s1 + .06]){ const a = pt(s, q0, H), c = pt(s, q1, H), d = pt(s, qm, ridge); dtri(a, c, d, gcol); }
      roofY = (s, q) => H + Math.max(0, hw - Math.abs(q - qm)) * tp; }
    else try{ const sh = new THREE.Shape(r0.map(([px, py]) => new THREE.Vector2(px, py))); b.R.slice(1).forEach(rr => sh.holes.push(new THREE.Path(rr.map(([px, py]) => new THREE.Vector2(px, py)))));
      const g = new THREE.ShapeGeometry(sh).toNonIndexed(), p = g.attributes.position.array;
      for (let i = 0; i < p.length; i += 9){ const a = [p[i], H + .04, -p[i + 1]], bb = [p[i + 3], H + .04, -p[i + 4]], cc = [p[i + 6], H + .04, -p[i + 7]]; rtri(a, cc, bb, [p[i] / 1.6, p[i + 1] / 1.6], [p[i + 6] / 1.6, p[i + 7] / 1.6], [p[i + 3] / 1.6, p[i + 4] / 1.6]); } g.dispose(); }catch(e){}
    // camino veneziano e altana (circa 1 casa su 3)
    const area = (b.bb[2] - b.bb[0]) * (b.bb[3] - b.bb[1]);
    if (area > 40 && !far){ let px, py, yb;
      if (gab){ const s = gab.s0 + (gab.s1 - gab.s0) * (.2 + R() * .15), q = (gab.q0 + gab.q1) / 2 + (gab.q1 - gab.q0) * .22; px = gab.ux * s + gab.vx * q; py = gab.uy * s + gab.vy * q; yb = roofY(s, q) - .25; }
      else { px = cx + (R() - .5) * 2; py = cy + (R() - .5) * 2; yb = H; }
      if (pip(b.R, px, py)) chimney(px, py, yb, Math.max(yb + 1.1, ridge + .9)); }
    if (fl >= 2 && area > 35 && !far && R() < .34){ const aw = 2.6, ad = 2.1;
      if (gab){ const s = gab.s0 + (gab.s1 - gab.s0) * .7, q = (gab.q0 + gab.q1) / 2, ox = gab.ux * s + gab.vx * q, oy = gab.uy * s + gab.vy * q;
        if (gab.s1 - gab.s0 > aw + 1 && gab.q1 - gab.q0 > ad + .4) altana(ox, oy, gab.ux, gab.uy, aw, ad, ridge + .8, (sd, dd) => roofY(s + sd, q + dd)); }
      else if (lg){ const vx = -lg.uy, vy = lg.ux, ok = [[-1, -1], [1, -1], [1, 1], [-1, 1]].every(([a, c]) => pip(b.R, cx + lg.ux * a * aw / 2 + vx * c * ad / 2, cy + lg.uy * a * aw / 2 + vy * c * ad / 2));
        if (ok) altana(cx, cy, lg.ux, lg.uy, aw, ad, H + 1.0, () => H); } }
    rng.push([w0, P.length / 3 - w0, rr0, RP.length / 3 - rr0, d0i, DP.length / 3 - d0i]);
  };
  for (const b of BLD.list){ one(b); yield; }
  const olds = [CASE.walls, CASE.roofs, CASE.dets];
  const mk = (pos, ex, mat) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); ex(g);
    const idx = new Uint32Array(pos.length / 3); for (let i = 0; i < idx.length; i++) idx[i] = i; g.setIndex(new THREE.BufferAttribute(idx, 1));
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; return m; };
  // muri: l'intonaco (maschera CASE.mtex) prende il colore della casa dai vertici, il resto del disegno resta com'è
  if (!CASE.wmat){ const m = new THREE.MeshLambertMaterial({ map: CASE.tex, vertexColors: true });
    m.onBeforeCompile = sh => { sh.uniforms.plMask = { value: CASE.mtex };
      sh.fragmentShader = "uniform sampler2D plMask;\n" + sh.fragmentShader.replace("#include <color_fragment>", "#ifdef USE_COLOR\n  diffuseColor.rgb *= mix(vec3(1.0), vColor, texture2D(plMask, vMapUv).r);\n#endif"); };
    m.customProgramCacheKey = () => "casePlaster"; CASE.wmat = m; }
  CASE.rmat = CASE.rmat || new THREE.MeshLambertMaterial({ map: CASE.rtex, vertexColors: true, side: THREE.DoubleSide });
  CASE.dmat = CASE.dmat || new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  const nw = mk(P, g => { g.setAttribute("normal", new THREE.Float32BufferAttribute(N, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); }, CASE.wmat); yield;
  const nr = mk(RP, g => { g.setAttribute("uv", new THREE.Float32BufferAttribute(RU, 2)); g.setAttribute("color", new THREE.Float32BufferAttribute(RC, 3)); g.computeVertexNormals(); }, CASE.rmat); yield;
  const nd = mk(DP, g => { g.setAttribute("color", new THREE.Float32BufferAttribute(DC, 3)); g.computeVertexNormals(); }, CASE.dmat); yield;
  olds.forEach(o => { if (o){ scene.remove(o); o.geometry.dispose(); } }); CASE.walls = nw; CASE.roofs = nr; CASE.dets = nd; scene.add(nw, nr, nd);
  CASE.rng = rng; CASE.O = BLD.O; CASE.bldT = BLD.t; CASE.key = ""; CASE.n = rng.filter(Boolean).length;
}
// edifici nascosti dalla visuale (OCC) o dentro casa: si tolgono i loro triangoli dagli indici
function caseHide(set){
  const key = [...set].sort((a, b) => a - b).join(","); if (key === CASE.key || !CASE.walls) return; CASE.key = key;
  for (const [mesh, ai, ci] of [[CASE.walls, 0, 1], [CASE.roofs, 2, 3], [CASE.dets, 4, 5]]){ const tot = mesh.geometry.attributes.position.count, idx = mesh.geometry.index.array; let w = 0;
    const cut = []; set.forEach(i => { const r = CASE.rng[i]; if (r) cut.push([r[ai], r[ai] + r[ci]]); }); cut.sort((a, b) => a[0] - b[0]);
    let c = 0; for (let v = 0; v < tot; v++){ while (c < cut.length && v >= cut[c][1]) c++; if (c < cut.length && v >= cut[c][0]) continue; idx[w++] = v; }
    mesh.geometry.setDrawRange(0, w); mesh.geometry.index.needsUpdate = true; }
}
function caseTick(){
  if (/[?&]nocase=1/.test(location.search)) return;
  if (BLD.O && !CASE.job && BLD.t !== CASE.bldT && performance.now() - CASE.t > 600){ CASE.t = performance.now(); CASE.job = { it: caseGen(), B: { O: BLD.O, k: BLD.k, list: BLD.list, grid: BLD.grid, t: BLD.t } }; }
  if (CASE.job) caseStep(CASE.walls ? 4 : 12);
  if (!CASE.walls || !CASE.O) return; const k = gmM(S.lat), x = (CASE.O.lng - S.lng) * k.x, z = -(CASE.O.lat - S.lat) * k.y;
  for (const m of [CASE.walls, CASE.roofs, CASE.dets]) m.position.set(x, 0, z);
  const vis = !HOUSE.in; CASE.walls.visible = CASE.roofs.visible = CASE.dets.visible = vis;
  const set = new Set(); if (OCC.key && OCC.key.split("@")[1] === (CASE.O.lat).toFixed(5)) OCC.key.split("@")[0].split(",").forEach(s => { if (s !== "") set.add(+s); });
  caseHide(set);
}
/* ---------- Missione «La rimozione» (una volta sola) ----------
   Esci dal bar pizzeria Tortuga (Salizada dei Spechieri, vicino a Campo dei Gesuiti): una patana della rimozione si è appena portata via
   il tuo Cofano MT a rimorchio e corre verso il Tronchetto. Ruba la barchetta col 9.9 «fatto 20» ormeggiata nel rio più vicino,
   raggiungi la patana e passa sopra la corda del traino: la corda si spezza, il Cofano è di nuovo tuo (scafo + motore nel magazzino, livello 2).
   Se la patana arriva al Tronchetto la missione fallisce e si può riprovare. Fatta una volta, non si ripete (`ln_gtv_mis`, segue l'account). */
const MIS = { on: false, st: "", done: Object.assign({}, store.get("ln_gtv_mis", {}) || {}) };
const MIS_BAR = { lat: 45.4437636, lng: 12.3387949, name: "Tortuga" };   // bar pizzeria Tortuga, Salizada dei Spechieri 4888 (Google Maps)
const MIS_TRONCHETTO = { lat: 45.4405, lng: 12.3080 };
const MIS_V = 7.2;   // patana col cofano a rimorchio: ~26 km/h (la barchetta col 20 CV fa ~37 km/h)
const MIS_ROPE = 7;   // metri di corda tra la poppa della patana e la prua del cofano
const misSpecs = () => {
  const small = SELVA_BOATS.filter(s => s.glass).sort((a, b) => a.L - b.L)[0];
  const bar = Object.assign({}, small ? small.spec : FLEET_NPC[4], { noAvatar: true, name: "Barchetta 9.9/20", engBrand: "Yamaha", engModel: "9.9/20", hp: 20, colorHull: "#efe9dc", colorStripe: "#2a5d8f",
    drive: { kg: 330, C: 150, hp: 20, trim: 5, snd: { t: 2, cyl: 2, idle: 950, max: 6000, rough: .7, dark: .25 } } });   // il 9.9 sbloccato: va come un 20
  const pat = Object.assign({}, FLEET_NPC[3], { noAvatar: false, name: "Patana della rimozione", colorHull: "#c9c9c4", colorStripe: "#d0302a" });
  const cof = { noAvatar: true, name: "Cofano MT 530 (mio)", bbCat: "Cofani", bbBrand: "Mardegan / Cantiere MT", model: "Cofano MT 530", colorHull: "#f4efe6", colorStripe: "#1f4fbf", colorDeck: "#c89b62",
    engType: "Fuoribordo", engBrand: "Yamaha", engModel: "F40/70", hp: 70, parts: { deck: true, pl: false, ws: false }, liftType: "Manuale", drive: Object.assign({}, DRIVE["Cofano MT 530|70"]) };   // il 40 sbloccato: va come un 70
  return { bar, pat, cof }; };
function misUI(t, sub){ const el = $("#mis"); if (!t){ el.style.display = "none"; return; } el.style.display = "block"; el.innerHTML = `<b>${t}</b>${sub ? `<small>${sub}</small>` : ""}`; }
function misOffer(){ if (MIS.done.rimozione || MIS.on || MIS.offered) return; MIS.offered = true; $("#misCard").style.display = "flex"; }
function misStart(){
  $("#misCard").style.display = "none"; if (MIS.done.rimozione || MIS.on) return;
  if (S.boat){ hint("Scendi dalla barca per iniziare la missione", 2400); return; }
  if (HOUSE.in) houseExit();
  if (BIA.in) biaExit();
  if (SHIP.in) shipExit();
  if (PON.in) ponExit(); if (PON.in) ponExit(); if (CHI.in) chiExit(); if (CMP.in) cmpExit(); if (MIC.in) micExit(); if (TAB.in) tabExit(); if (CAS.in) casExit();  if (typeof taxiCancel === "function") try{ taxiCancel(); }catch(e){}
  MIS.on = true; MIS.st = "load"; MIS.t0 = performance.now(); S.cl = null; S.swim = false; S.fl = 0; S.y = S.vy = 0; S.cruise = null;
  S.lat = MIS_BAR.lat; S.lng = MIS_BAR.lng; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
  misUI("La rimozione", "Caricamento…");
}
function misNearWater(p){ for (let r = 3; r <= 160; r += 2) for (let a = 0; a < 360; a += Math.max(8, 120 / r)){ const q = gmOff(p, a, r); if (waterOk(q) && [0, 90, 180, 270].every(b => waterOk(gmOff(q, b, 2.2)))) return q; } return null; }
function misNearLand(p){ for (let r = 1; r <= 30; r += 1) for (let a = 0; a < 360; a += 15){ const q = gmOff(p, a, r); if (landOk(q)) return q; } return null; }
function misPath(R){ const P = (R && R.pts || []).map(q => Array.isArray(q) ? { lat: q[0], lng: q[1] } : q).filter(q => isFinite(q.lat)); if (P.length < 2) return null;
  const cum = [0]; for (let i = 1; i < P.length; i++){ const k = gmM(P[i].lat); cum.push(cum[i - 1] + Math.hypot((P[i].lat - P[i - 1].lat) * k.y, (P[i].lng - P[i - 1].lng) * k.x)); } return { P, cum, len: cum[cum.length - 1] }; }
function misAt(path, s){ const { P, cum } = path; s = Math.max(0, Math.min(path.len, s)); let i = 1; while (i < P.length - 1 && cum[i] < s) i++;
  const a = P[i - 1], b = P[i], t = (s - cum[i - 1]) / Math.max(.01, cum[i] - cum[i - 1]), k = gmM(a.lat);
  const h = (Math.atan2((b.lng - a.lng) * k.x, (b.lat - a.lat) * k.y) * 180 / Math.PI + 360) % 360; return { lat: a.lat + (b.lat - a.lat) * t, lng: a.lng + (b.lng - a.lng) * t, h }; }
function misSign(){ const c = document.createElement("canvas"); c.width = 512; c.height = 160; const x = c.getContext("2d"); x.fillStyle = "#1b1b1b"; x.fillRect(0, 0, 512, 160);
  x.strokeStyle = "#e0b24a"; x.lineWidth = 8; x.strokeRect(8, 8, 496, 144); x.fillStyle = "#e0b24a"; x.font = "900 72px serif"; x.textAlign = "center"; x.fillText("TORTUGA", 256, 92);
  x.font = "600 26px system-ui"; x.fillStyle = "#f3efe4"; x.fillText("BAR · PIZZERIA", 256, 134);
  const g = new THREE.Group(), m = new THREE.Mesh(new THREE.PlaneGeometry(1.8, .56), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), side: THREE.DoubleSide })); m.position.y = 2.9; g.add(m);
  const p = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, 2.9, 6), new THREE.MeshLambertMaterial({ color: 0x222222 })); p.position.y = 1.45; g.add(p); g.scale.setScalar(MAN_K / .8); return g; }
function misPlace(o, lat, lng, h, y){ const k = gmM(S.lat), e = (lng - S.lng) * k.x, n = (lat - S.lat) * k.y; o.position.set(e, y || 0, -n); if (h != null) o.rotation.y = (90 - h) * Math.PI / 180; o.visible = Math.hypot(e, n) < 450; }
function misSetup(){
  // all'uscita del bar: punto calpestabile più vicino, poi la barchetta nel rio più vicino e il percorso della patana fino al Tronchetto
  unstick(); const exit = { lat: S.lat, lng: S.lng };
  // la patana parte dal rio davanti al Tortuga col Cofano a traino; la barchetta da rubare è ormeggiata poco più in là
  const front = misNearWater(exit); if (!front){ misFail("Non trovo il rio vicino al bar"); return; }
  const fk = gmM(front.lat), far = q => Math.hypot((q.lat - front.lat) * fk.y, (q.lng - front.lng) * fk.x) >= 22;
  let spot = null; for (let r = 3; r <= 160 && !spot; r += 2) for (let a = 0; a < 360; a += Math.max(8, 120 / r)){ const q = gmOff(exit, a, r); if (far(q) && waterOk(q) && [0, 90, 180, 270].every(b => waterOk(gmOff(q, b, 2.2)))){ spot = q; break; } }
  if (!spot) spot = gmOff(front, 0, 22);
  const SP = misSpecs(), pier = misNearLand(spot) || exit, k = gmM(spot.lat);
  const toShore = (Math.atan2((pier.lng - spot.lng) * k.x, (pier.lat - spot.lat) * k.y) * 180 / Math.PI + 360) % 360;
  MIS.bar = addBoat(SP.bar, spot, (toShore + 90) % 360, pier, { mis: true, noSave: true });
  if (!MIS.bar){ misFail("Barchetta non pronta"); return; }
  MIS.bar.fuel = 12; MIS.bar.tank = 12;
  // percorso della patana: solo rete dei canali (ROUTE_QUICK, senza la griglia dell'acqua che costava 1,5-8 s sul telefono) e ricordato sul telefono
  const ck = front.lat.toFixed(4) + "," + front.lng.toFixed(4); let cached = null; try{ const c = store.get("ln_gtv_mispath", null); if (c && c.k === ck && c.P && c.P.length > 1) cached = c.P; }catch(e){}
  let R = null;
  if (cached) R = { pts: cached };
  else { try{ ROUTE_QUICK = true; R = computeRoute(front, MIS_TRONCHETTO); }catch(e){} finally{ try{ ROUTE_QUICK = false; }catch(e){} }
    try{ if (R && R.pts && R.pts.length > 1) store.set("ln_gtv_mispath", { k: ck, P: R.pts.map(q => Array.isArray(q) ? [+q[0].toFixed(6), +q[1].toFixed(6)] : [+q.lat.toFixed(6), +q.lng.toFixed(6)]) }); }catch(e){} }
  MIS.path = misPath(R); if (!MIS.path || MIS.path.len < 200){ misFail("Percorso per il Tronchetto non trovato"); return; }
  MIS.v = 0;
  const mk = spec => { const m = boatModel(spec); const g = new THREE.Group(); if (m){ m.scale.setScalar(BOAT_K); g.add(m); } WGRP.add(g); return { g, m, L: m ? m.userData.len * BOAT_K : 5 }; };
  MIS.pat = mk(SP.pat); MIS.cof = mk(SP.cof); MIS.cofSpec = SP.cof; MIS.patSpec = SP.pat;
  MIS.s = MIS.pat.L / 2 + MIS_ROPE + MIS.cof.L + .5;   // il Cofano parte proprio davanti al Tortuga, la patana poco avanti
  MIS.rope = new THREE.Mesh(new THREE.CylinderGeometry(.035, .035, 1, 6), new THREE.MeshLambertMaterial({ color: 0xf2c21b })); WGRP.add(MIS.rope);
  MIS.beam = new THREE.Mesh(new THREE.CylinderGeometry(.9, .9, 40, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0xff3b30, transparent: true, opacity: .35, depthWrite: false })); scene.add(MIS.beam);
  MIS.sign = misSign(); MIS.signAt = gmOff(exit, (toShore + 180) % 360, 1.2); scene.add(MIS.sign);
  S.hdg = S.yaw = toShore; MIS.st = "steal"; MIS.cut = false; MIS.tStart = performance.now();
  misUI("La rimozione", "La patana si porta via il tuo Cofano MT verso il Tronchetto! Ruba la barchetta nel rio");
  hint("Esci dal Tortuga: la rimozione si è presa il tuo Cofano MT!", 3600); if (navigator.vibrate) try{ navigator.vibrate([20, 60, 20]); }catch(e){}
}
function misFail(why){ hint(why ? "Missione fallita: " + why : "Missione fallita", 3800); misEnd(false); }
function misEnd(ok){
  if (MIS.pat && MIS.patAt){ Object.assign(MIS.pat, { lat: MIS.patAt.lat, lng: MIS.patAt.lng, h: MIS.patAt.h, v: MIS.v }); npcAdopt(MIS.pat, MIS.patSpec); MIS.pat = null; }   // la patana continua a girare come NPC
  (MIS.cops || []).forEach(C => { if (!C.placed) return; npcAdopt(C, C.spec); const A = NPC.boats[NPC.boats.length - 1]; if (A.g === C.g) Object.assign(A, { sink: C.sink || null, dead: !!C.dead, php: C.php, hp: C.hp }); }); MIS.cops = null; sirenOn(false);
  for (const o of [MIS.pat && MIS.pat.g, MIS.cof && !ok && MIS.cof.g, MIS.rope, MIS.beam, MIS.sign]) if (o){ scene.remove(o); }
  if (MIS.bar && !ok && S.boat !== MIS.bar){ scene.remove(MIS.bar.g); const i = boats.indexOf(MIS.bar); if (i >= 0) boats.splice(i, 1); }
  MIS.on = false; MIS.st = ""; MIS.pat = MIS.rope = MIS.beam = MIS.sign = null; if (!ok) MIS.cof = null; MIS.offered = ok; misUI(null);
  if (S.wp && S.wp.mis){ S.wp = null; try{ radarWp(); }catch(e){} }
  if (!ok) setTimeout(() => { if (!MIS.done.rimozione){ MIS.offered = false; misOffer(); } }, 4000);
}
// chi ha già completato la rimozione ha il suo Cofano MT (F40/70) ormeggiato sotto casa: se manca nel magazzino lo si aggiunge
function misCofanoEnsure(){
  if (!MIS.done.rimozione) return; let H = INV.hulls.find(h => h.mis) || INV.hulls.find(h => /Cofano MT 530/.test((h.spec && h.spec.name) || "") && (h.spec.colorStripe || "") === "#1f4fbf");
  const SP = misSpecs().cof;
  if (!H){ const dr = driveOf(SP); H = { id: invId(), spec: Object.assign({}, SP), kg: hullKgOf(SP, dr), drive: { C: dr.C, trim: dr.trim }, at: { lat: HOME.dock.lat, lng: HOME.dock.lng, h: HOME.cb }, pier: homeShore(HOME.dock), tank: 22, fuel: 22, mis: true };
    const E = engItem(engOf(SP, dr)); E.on = "h:" + H.id; INV.hulls.push(H); INV.engs.push(E); }
  H.mis = true; if (!H.at) H.at = { lat: HOME.dock.lat, lng: HOME.dock.lng, h: HOME.cb };
  // il motore della missione è il 40 sbloccato a 70
  const E = INV.engs.find(e => e.on === "h:" + H.id); if (E && /^F40$/.test(E.name)){ E.name = "F40/70"; E.hp = 70; H.spec.engModel = "F40/70"; H.spec.hp = 70; H.spec.drive = Object.assign({}, DRIVE["Cofano MT 530|70"]); }
  invLevel(); invSave();
}
function misWin(){
  MIS.done.rimozione = true; store.set("ln_gtv_mis", MIS.done);
  const C = MIS.cof, at = { lat: MIS.cofAt.lat, lng: MIS.cofAt.lng }, h = MIS.cofAt.h;
  if (C){ scene.remove(C.g); MIS.cof = null; }
  try{ const sh = { lat: at.lat, lng: at.lng, water: h }; const B = buyHull(sh, MIS.cofSpec, at); if (B){ B.h = h; const H = INV.hulls.find(x => x.id === B.hullId); if (H){ H.mis = true; invSave(); } } }catch(e){ console.warn(e); }
  addSchei(100); misUI("Missione completata", "Hai tagliato la corda: il tuo Cofano MT è di nuovo tuo");
  hint("Corda tagliata! Il Cofano MT è tuo: salta a bordo", 4200); if (navigator.vibrate) try{ navigator.vibrate([30, 60, 30, 60, 60]); }catch(e){}
  const keep = MIS.bar; MIS.bar = null; if (keep){ keep.mis = false; keep.noSave = true; }   // la barchetta resta in acqua (non si salva)
  setTimeout(() => misUI(null), 6000); misEnd(true); saveGame();
}
// la barca passa sopra la corda: segmento percorso dalla barca contro la corda (metri locali), o la barca a meno di mezzo baglio dalla corda
function segX(a, b, c, d){ const r = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0]); if (Math.abs(r) < 1e-9) return false;
  const t = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / r, u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / r; return t >= 0 && t <= 1 && u >= 0 && u <= 1; }
function segD(p, a, b){ const dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L)); return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy); }
function misTick(dt, now){
  if (NOST) return;
  if (!MIS.on){ if (playing && !MIS.offered && !MIS.done.rimozione && now - (MIS.bootT || (MIS.bootT = now)) > 6000 && !SKY.on && !CRO.on && !S.boat && !S.swim && !RESC.st) misOffer(); return; }
  if (MIS.st === "load"){
    if (now - MIS.t0 > 25000){ misFail("la zona non si è caricata"); return; }
    if (bits(S) === null || typeof computeRoute !== "function") return;
    if (typeof G !== "undefined" && G && !G.done && typeof loadGraph === "function"){ if (!MIS.gl){ MIS.gl = true; loadGraph().catch(() => {}); } return; }
    if (now - MIS.t0 < 1500) return; misSetup(); return;
  }
  // patana: piano all'inizio, poi a tutta; segue la rete dei canali fino al Tronchetto
  if (!MIS.cut){ const el = now - MIS.tStart, tgt = el < 4000 ? 0 : el < 15000 ? 3.2 : MIS_V; MIS.v += (tgt - MIS.v) * Math.min(1, dt * .6); MIS.s += MIS.v * dt;
    if (MIS.s >= MIS.path.len - 8){ misFail("la patana è arrivata al Tronchetto"); return; } }
  else { MIS.s += MIS.v * dt; MIS.v = Math.max(0, MIS.v - dt * 1.2); }
  const P = misAt(MIS.path, MIS.s), Lp = MIS.pat.L, Lc = MIS.cof.L; MIS.patAt = P;
  if (!MIS.cut) MIS.cofAt = misAt(MIS.path, MIS.s - Lp / 2 - MIS_ROPE - Lc / 2);
  else { MIS.cofV = Math.max(0, (MIS.cofV ?? 3) - dt * .8); MIS.cofAt = Object.assign({}, gmOff(MIS.cofAt, MIS.cofAt.h, MIS.cofV * dt), { h: MIS.cofAt.h }); }
  const bob = Math.sin(now / 900) * .04;
  misPlace(MIS.pat.g, P.lat, P.lng, P.h, bob); misPlace(MIS.cof.g, MIS.cofAt.lat, MIS.cofAt.lng, MIS.cofAt.h, bob * .8);
  if (MIS.sign) misPlace(MIS.sign, MIS.signAt.lat, MIS.signAt.lng, null);
  // corda: dalla poppa della patana alla prua del cofano
  const k = gmM(S.lat), loc = q => [(q.lng - S.lng) * k.x, (q.lat - S.lat) * k.y];
  const st = gmOff(P, (P.h + 180) % 360, Lp / 2 - .2), bw = gmOff(MIS.cofAt, MIS.cofAt.h, Lc / 2 - .2), A = loc(st), Bp = loc(bw);
  if (!MIS.cut){ const mx = (A[0] + Bp[0]) / 2, my = (A[1] + Bp[1]) / 2, L = Math.hypot(Bp[0] - A[0], Bp[1] - A[1]);
    MIS.rope.visible = true; MIS.rope.position.set(mx, .35, -my); MIS.rope.scale.set(1, L, 1);
    MIS.rope.rotation.set(0, 0, 0); MIS.rope.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(Bp[0] - A[0], 0, -(Bp[1] - A[1])).normalize()); }
  else MIS.rope.visible = false;
  // colonna rossa sopra la patana e segnaposto sul radar
  misPlace(MIS.beam, P.lat, P.lng, null, 20); MIS.beam.visible = !MIS.cut && MIS.st === "chase" && Math.hypot(...loc(P)) > 25;
  const tgt = MIS.st === "steal" ? MIS.bar : P; if (tgt && (!S.wp || S.wp.mis) && now - (MIS.wpT || 0) > 500){ MIS.wpT = now; S.wp = { lat: tgt.lat, lng: tgt.lng, taxi: true, mis: true }; try{ radarWp(); }catch(e){} }
  if (MIS.st === "chase" && !MIS.cops && now - MIS.stoleT > 15000) copsSpawn();
  copsTick(dt, now); if (!MIS.on) return;
  if (MIS.st === "steal" && S.boat === MIS.bar){ MIS.st = "chase"; MIS.stoleT = now; misUI("La rimozione", "Raggiungi la patana e passa sopra la corda del traino!"); hint("Barchetta rubata: il 9.9 è fatto 20, vai!", 2600); }
  if (MIS.st === "chase" && S.boat && !MIS.cut){
    const B = S.boat, cur = loc(B), prev = MIS.prevB || cur; MIS.prevB = cur;
    const d = Math.hypot(...loc(P)); if (now - (MIS.distT || 0) > 1000){ MIS.distT = now; misUI("La rimozione", d > 40 ? "La patana è a " + (d < 1000 ? Math.round(d) + " m" : (d / 1000).toFixed(1) + " km") + " · passa sopra la corda!" : "Passa sopra la corda tra la patana e il Cofano!"); }
    if (segX(prev, cur, A, Bp) || segD(cur, A, Bp) < Math.max(.6, (B.Bw || 1.6) * .4)){
      MIS.cut = true; MIS.cofV = Math.max(1.5, MIS.v * .7); MIS.v *= .9;
      try{ hurt(.08); }catch(e){} misWin(); }
  }
}
/* ---------- Soccorso: quando affondi, la barca NPC più vicina ti viene a prendere ----------
   Ti carica a bordo (passeggero a poppa), ti chiede dove vuoi andare (si apre la mappa grande e la tocchi; prima era la barra di ricerca, tolta:
   `gsSearch`/`setDest`) e ti porta lì andando dritta verso la destinazione ed evitando le rive (niente calcolo del percorso).
   Durante il tragitto: «Pugno» butta in acqua il barcaiolo e la barca diventa tua da guidare; «Salta il tragitto» ti porta subito a destinazione. */
const RESC = { st: null, B: null, dest: null, t: 0 };
function rescStart(){
  if (RESC.st || !NPC.boats.length || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in) return;
  const k = gmM(S.lat); let best = null, bd = 1e9;
  for (const B of NPC.boats){ if (!B.placed || B.sink || B.gond) continue; const d = Math.hypot((B.lat - S.lat) * k.y, (B.lng - S.lng) * k.x); if (d < bd){ bd = d; best = B; } }
  if (!best){ best = NPC.boats.find(B => !B.sink && !B.gond); if (!best) return; npcBoatSpawn(best); if (!best.placed) return; }
  RESC.st = "come"; RESC.B = best; RESC.t = performance.now(); RESC.best = 1e9; RESC.bestT = RESC.t; best.resc = true;
  hint("Tieni duro: una barca sta venendo a soccorrerti", 3000); rescUI();
}
function rescUI(){ const bar = $("#rescBar"); bar.style.display = RESC.st === "ride" || RESC.st === "ask" ? "flex" : "none";
  $("#rescSkip").style.display = RESC.st === "ride" ? "" : "none"; document.documentElement.classList.toggle("gtvPass", RESC.st === "ask" || RESC.st === "ride"); }
function rescRelease(){ const B = RESC.B; if (B){ B.resc = false; B.vt = 0; } S.pass = null; RESC.st = null; RESC.B = null; RESC.dest = null; rescUI(); }
function rescLand(at){   // scendi sulla riva più vicina al punto (tessere permettendo)
  let to = null; for (let r = 1; r <= 40 && !to; r += 1) for (let a = 0; a < 360; a += 15){ const q = gmOff(at, a, r); if (bits(q) !== null && walkable(q) && !inWater(q)){ to = q; break; } }
  if (!to) to = at; S.lat = to.lat; S.lng = to.lng; S.fl = 0; S.y = S.vy = 0; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } return !!to; }
function rescAsk(){ RESC.st = "ask"; rescUI(); misUI && misUI(null);
  try{ openBig(); }catch(e){} setTimeout(() => hint("A bordo! Tocca sulla mappa dove vuoi andare", 4200), 50); }
function rescDest(p){ if (RESC.st !== "ask" && RESC.st !== "ride") return false; RESC.dest = { lat: p.lat, lng: p.lng, name: p.name || "" }; RESC.st = "ride"; RESC.best = 1e9; RESC.bestT = performance.now(); gsF.classList.remove("ask");
  hint("Il barcaiolo ti porta " + (p.name ? "a " + p.name : "lì") + " · puoi saltare il tragitto o… tirargli un pugno e prenderti la barca", 4600); rescUI(); return true; }
function rescSkip(){ if (RESC.st !== "ride" || !RESC.dest) return; const d = RESC.dest; rescRelease(); S.lat = d.lat; S.lng = d.lng; S.fl = 0; S.y = S.vy = 0; S.swim = false;
  if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } RESC.landAt = performance.now(); hint("Sei arrivato" + (d.name ? " a " + d.name : ""), 2600); S.wp = null; try{ radarWp(); }catch(e){} }
function rescPunch(){ const B = RESC.B; if (!B || (RESC.st !== "ride" && RESC.st !== "ask")) return;
  try{ rig.doPunch(); }catch(e){} if (navigator.vibrate) try{ navigator.vibrate([25, 40, 25]); }catch(e){}
  const spec = Object.assign({}, B.spec, { noAvatar: true, crew: false }), at = { lat: B.lat, lng: B.lng }, h = B.h;
  setTimeout(() => {
    rescRelease(); B.placed = false; B.g.visible = false; B.tryT = performance.now() + 20000;   // il barcaiolo finisce in acqua, la sua barca è tua
    const NB = addBoat(spec, at, h, null, { noSave: true }); if (!NB){ rescLand(at); return; }
    NB.pier = gmOff(at, (h + 90) % 360, 3); NB.home = { lat: at.lat, lng: at.lng, h }; boardNear = NB; boardToggle();
    hint("Hai buttato in acqua il barcaiolo: la barca è tua", 3200); }, 300);
}
// barca di soccorso: va verso di te (o verso la destinazione) scegliendo la direzione libera più vicina a quella giusta
function rescSteer(B, tgt, dt){
  const k = gmM(B.lat), d = Math.hypot((tgt.lat - B.lat) * k.y, (tgt.lng - B.lng) * k.x), brg = (Math.atan2((tgt.lng - B.lng) * k.x, (tgt.lat - B.lat) * k.y) * 180 / Math.PI + 360) % 360;
  const P = Math.max(8, Math.min(26, B.v * 2.5 + 6)), ray = h => [.33, .66, 1].every(f => waterOk(gmOff(B, h, Math.min(d, P) * f))) && [-1, 1].every(s => waterOk(gmOff(gmOff(B, h, Math.min(d, P) * .5), h + 90 * s, B.Bw * .8)));
  let pick = null; for (const a of [0, 12, -12, 25, -25, 40, -40, 60, -60, 85, -85, 120, -120, 160, -160]){ const h = (brg + a + 360) % 360; if (ray(h)){ pick = h; break; } }
  return { d, want: pick == null ? 150 : angDiff(B.h, pick) };
}
function rescTick(dt, now){
  if (NOST) return;
  const B = RESC.B;
  if (!RESC.st){ if (S.swim && S.sankT && now - S.sankT > 1500 && now - S.sankT < 4000){ S.sankT = 0; rescStart(); } return; }
  if (!B || !B.placed || B.sink){ rescRelease(); return; }
  if (RESC.st === "come"){
    if (S.boat || !S.swim){ if (S.boat || !inWater(S)){ hint("Il soccorso non serve più", 1800); rescRelease(); return; } }
    const r = rescSteer(B, S, dt); B.want = r.want; B.vt = r.d < 10 ? 1 : Math.min(6, 1.5 + r.d / 6);
    if (r.d < RESC.best - 3){ RESC.best = r.d; RESC.bestT = now; } else if (now - RESC.bestT > 25000){ hint("La barca non riesce a raggiungerti: nuota verso riva", 2600); rescRelease(); return; }
    if (r.d < 6 || (r.d < 25 && now - RESC.bestT > 4000)){ B.v = 0; B.vt = 0; S.pass = B; S.swim = false; if (r.d >= 6) hint("Il barcaiolo ti lancia una cima e ti tira a bordo", 2200); rescAsk(); }   // bloccata vicino (barche, rive): ti lancia una cima
    return;
  }
  // a bordo: passeggero a poppa
  const seat = gmOff(B, (B.h + 180) % 360, B.L * .22); S.lat = seat.lat; S.lng = seat.lng; S.hdg = B.h; S.fl = (B.m && B.m.userData.hy || .5) * BOAT_K; S.y = S.vy = 0; S.swim = false;
  if (RESC.st === "ask"){ B.vt = 0; B.want = 0; return; }
  const r = rescSteer(B, RESC.dest, dt); B.want = r.want; B.vt = r.d < 40 ? 2 : 6.5;
  if (r.d < RESC.best - 5){ RESC.best = r.d; RESC.bestT = now; }
  const stuck = now - RESC.bestT > 6000;
  if (r.d < 45 || (stuck && r.d < 250)){ B.v = 0; const d = RESC.dest; rescRelease(); rescLand(B); hint("Sei arrivato" + (r.d < 45 ? (d.name ? " a " + d.name : "") : ": più vicino di così in barca non si arriva"), 3000); S.wp = null; try{ radarWp(); }catch(e){} return; }
  if (stuck && now - (RESC.lostT || 0) > 20000){ RESC.lostT = now; hint("Il barcaiolo cerca la strada… puoi saltare il tragitto", 2600); }
}
/* pattuglie della Polizia Locale nella missione: arrivano 15 s dopo che hai rubato la barchetta, ti inseguono a 50-70 km/h
   (lampeggianti blu, sirena), sbattono contro le rive e lì perdono velocità; se una ti sperona la barchetta affonda e la missione fallisce.
   A missione finita (vinta o persa) diventano barche NPC normali. */
const COP_SPEC = () => Object.assign({}, (SELVA_BOATS.find(s => /Pilotin|Cruiser|Sun Deck/.test(s.spec.bbCat + " " + s.name)) || SELVA_BOATS[SELVA_BOATS.length - 1]).spec,
  { noAvatar: false, name: "Polizia Locale", colorHull: "#1c2b55", colorStripe: "#f4f4f4", engBrand: "Yamaha", engModel: "F200", hp: 200 });
function copMake(i){
  const m = boatModel(COP_SPEC()); if (!m) return null; m.scale.setScalar(BOAT_K); const g = new THREE.Group(); g.add(m); WGRP.add(g);
  const L = m.userData.len * BOAT_K, Bw = m.userData.beam * BOAT_K, lights = copLivrea(g, m, L, Bw); try{ copVigile(m); }catch(e){ console.warn("vigile", e); }
  return { g, m, L, Bw, lights, lat: 0, lng: 0, h: 0, v: 0, vmax: (50 + Math.random() * 20) / 3.6, i, spec: COP_SPEC(), placed: false, npc: true, cop: true, ph: i * 2.1 };
}
// il vigile al timone (la barca Selva è un modello senza avatar): pezzo a parte «pilot», così gli si può sparare
function copVigile(m){ if (m.getObjectByName("pilot") || typeof mbKit !== "function") return;
  const h = m.userData.helm, x = h && h.hand ? h.hand.x - .42 : -m.userData.len * .165, z = h && h.hand ? h.hand.z : 0;
  // il pagliolo: la superficie più alta sotto il ginocchio, mai più su del bordo
  const rc = new THREE.Raycaster(); m.updateWorldMatrix(true, true);
  rc.set(m.localToWorld(new THREE.Vector3(x, 5, z)), new THREE.Vector3(0, -1, 0)); const ys = rcHits(rc, m).map(q => m.worldToLocal(q.point.clone()).y);
  const y = h && h.floor !== undefined ? h.floor : ys.length ? Math.min(ys[0], m.userData.hy) : m.userData.hy * .3;
  const K = mbKit(THREE); K.uomo(x, y, z, { shirt: "#1c2b55", legs: "#161d33", hat: "#f4f5f2", peak: true, vest: "#22366e" }); K.G.traverse(o => { if (o.material) o.material.envMap = null; }); K.G.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(K.G), P = bake(K.G); P.name = "pilot"; P.userData.box = b; m.add(P); }
// barra coi lampeggianti e scritta POLIZIA LOCALE (anche sulla barca rubata)
function copLivrea(g, m, L, Bw){ const top = (m.userData.hy || .6) * BOAT_K * 2.2;
  const bar = new THREE.Group(), red = new THREE.MeshBasicMaterial({ color: 0x0a2cff }), red2 = new THREE.MeshBasicMaterial({ color: 0x0a2cff });
  const a = new THREE.Mesh(new THREE.BoxGeometry(.22, .14, .5), red), b = new THREE.Mesh(new THREE.BoxGeometry(.22, .14, .5), red2); a.position.z = -.28; b.position.z = .28; bar.add(a, b);
  const base = new THREE.Mesh(new THREE.BoxGeometry(.3, .06, 1.2), new THREE.MeshLambertMaterial({ color: 0x222222 })); base.position.y = -.08; bar.add(base);
  // appoggiata sul tetto della cabina: il punto più alto del modello attorno al centro (prima stava sospesa in aria)
  let by = top, bx = -L * .1; try{ const rc = new THREE.Raycaster(), P = []; m.updateWorldMatrix(true, true);
    for (let i = -3; i <= 3; i++){ rc.set(m.localToWorld(new THREE.Vector3(i * .035 * m.userData.len, 6, 0)), new THREE.Vector3(0, -1, 0)); const q = rcHits(rc, m)[0]; if (q){ const v = m.worldToLocal(q.point.clone()); P.push([v.x, v.y]); } }
    if (P.length){ const mx = Math.max(...P.map(q => q[1])), H = P.filter(q => q[1] > mx - .06); bx = H.reduce((a, q) => a + q[0], 0) / H.length * BOAT_K; by = mx * BOAT_K + .11; } }catch(e){}
  bar.position.set(bx, by, 0); g.add(bar);
  // scritta POLIZIA LOCALE sulle fiancate
  const c = document.createElement("canvas"); c.width = 512; c.height = 96; const x = c.getContext("2d"); x.fillStyle = "#1c2b55"; x.fillRect(0, 0, 512, 96); x.fillStyle = "#fff"; x.font = "900 58px system-ui"; x.textAlign = "center"; x.fillText("POLIZIA LOCALE", 256, 68);
  const tx = new THREE.CanvasTexture(c), mat = new THREE.MeshBasicMaterial({ map: tx, side: THREE.DoubleSide });
  [-1, 1].forEach(s => { const p = new THREE.Mesh(new THREE.PlaneGeometry(L * .45, L * .085), mat); p.position.set(0, top * .38, s * (Bw / 2 + .02)); if (s < 0) p.rotation.y = Math.PI; g.add(p); });
  return [red, red2];
}
function copsSpawn(){
  const k = gmM(S.lat); MIS.cops = [];
  for (let i = 0; i < 2; i++){ const C = copMake(i); if (!C) continue;
    for (let t = 0; t < 60 && !C.placed; t++){ const a = (S.boat ? S.boat.h + 180 : 0) + (Math.random() - .5) * 140, r = 180 + Math.random() * 140, p = gmOff(S, a, r);
      if (waterOk(p) && [0, 90, 180, 270].every(b => waterOk(gmOff(p, b, 3)))){ C.lat = p.lat; C.lng = p.lng; C.h = (Math.atan2((S.lng - p.lng) * k.x, (S.lat - p.lat) * k.y) * 180 / Math.PI + 360) % 360; C.placed = true; } }
    if (!C.placed){ const p = gmOff(S.boat || S, ((S.boat ? S.boat.h : 0) + 180 + i * 20) % 360, 120); C.lat = p.lat; C.lng = p.lng; C.h = S.boat ? S.boat.h : 0; C.placed = true; }
    MIS.cops.push(C); }
  hint("Arriva la Polizia Locale! Scappa e non farti speronare", 3200); if (navigator.vibrate) try{ navigator.vibrate([40, 80, 40]); }catch(e){}
  sirenOn(true);
}
const SIREN = { o: null, g: null };
function sirenOn(on){ const c = SND.ensure(); if (!c) return;
  if (on && !SIREN.o){ const o = c.createOscillator(), l = c.createOscillator(), lg = c.createGain(), g = c.createGain(), f = c.createBiquadFilter(); o.type = "square"; o.frequency.value = 760; l.frequency.value = .9; lg.gain.value = 170;
    l.connect(lg); lg.connect(o.frequency); f.type = "bandpass"; f.frequency.value = 900; f.Q.value = .8; g.gain.value = 0; o.connect(f); f.connect(g); g.connect(stepFx() || c.destination); o.start(); l.start(); SIREN.o = o; SIREN.l = l; SIREN.g = g; }
  if (!on && SIREN.o){ try{ SIREN.o.stop(); SIREN.l.stop(); }catch(e){} SIREN.o = SIREN.l = SIREN.g = null; } }
/* ---------- Sirena sulle barche della Polizia, della Finanza e dei Vigili del Fuoco (richiesta di Pietro) ----------
   A bordo c'è il tasto tondo con la sirena (`#sirB`, tastiera N): suono bitonale e lampeggiante blu. Con la sirena accesa (e per le pattuglie della missione) le barche NPC e gli
   Alilaguna che stanno sulla tua rotta fino a 110 m davanti si spostano di lato, più svelti del solito, e aspettano che passi (`sirCede`). Nei rii stretti si accostano alla riva. */
const SIR = { on: false, B: null, o: null, spr: null, F: [], T: 0 };
const sirBoat = B => !!B && !B.sink && !BR.on && /polizia|finanza|vigili del fuoco/i.test((B.name || "") + " " + ((B.spec && (B.spec.name || B.spec.model)) || ""));
function sirSet(on){ on = !!(on && sirBoat(S.boat)); SIR.on = on; SIR.B = on ? S.boat : null; $("#sirB").classList.toggle("on", on); const c = SND.ensure(); if (!c) return;
  if (on && !SIR.o){ const o = c.createOscillator(), l = c.createOscillator(), lg = c.createGain(), g = c.createGain(), f = c.createBiquadFilter(); o.type = "square"; o.frequency.value = 555; l.type = "square"; l.frequency.value = .85; lg.gain.value = 88; l.connect(lg); lg.connect(o.frequency); f.type = "bandpass"; f.frequency.value = 950; f.Q.value = .7; g.gain.value = 0; o.connect(f); f.connect(g); g.connect(SND.bus || c.destination); o.start(); l.start(); SIR.o = [o, l, g]; }
  if (!on && SIR.o){ const [o, l, g] = SIR.o; SIR.o = null; g.gain.setTargetAtTime(0, c.currentTime, .05); setTimeout(() => { try{ o.stop(); l.stop(); g.disconnect(); }catch(e){} }, 400); } }
function sirTick(now){ const can = sirBoat(S.boat) && !S.pass; if (can !== SIR.can){ SIR.can = can; $("#sirB").style.display = can ? "grid" : "none"; } if (SIR.on && (!can || SIR.B !== S.boat)) sirSet(false);
  const F = SIR.F; F.length = 0; if (SIR.on) F.push(S.boat); if (MIS.cops) for (const C of MIS.cops) if (C.placed && C.v > 3 && !C.dead && !C.sink) F.push(C); if (RIC.on) for (const C of RIC.cops) if (C.v > 3 && !C.dead && !C.sink) F.push(C);
  if (SIR.o) SIR.o[2].gain.setTargetAtTime(SND.on ? .05 : 0, SND.ctx.currentTime, .05);
  const ph = Math.floor(now / 170) % 2, B = SIR.on ? S.boat : null, L = SIR.lit; if (L && L !== B){ if (L.lights) L.lights.forEach(m => m.color.setHex(0x0a2cff)); SIR.lit = null; }
  if (!B){ if (SIR.spr) SIR.spr.visible = false; return; } SIR.lit = B;
  if (B.lights){ B.lights[0].color.setHex(ph ? 0x2a6bff : 0x0a0a30); B.lights[1].color.setHex(ph ? 0x0a0a30 : 0x2a6bff); }
  const P = B.m && B.m.userData.lamp; if (!SIR.spr) SIR.spr = new THREE.Sprite(new THREE.SpriteMaterial({ map: navlTex(), color: 0x3a6bff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
  if (P && B.m){ if (SIR.spr.parent !== B.m) B.m.add(SIR.spr); SIR.spr.position.set(P[0], P[1], P[2]); SIR.spr.scale.setScalar(ph ? .95 : .3); SIR.spr.visible = true; } else SIR.spr.visible = false; }
// la barca B è sulla rotta di una sirena? → dove andare: { want, vt }, oppure null
function sirCede(B){ for (const F of SIR.F){ if (F === B) continue; const k = gmM(F.lat), e = (B.lng - F.lng) * k.x, n = (B.lat - F.lat) * k.y, r = F.h * Math.PI / 180, av = e * Math.sin(r) + n * Math.cos(r), la = e * Math.cos(r) - n * Math.sin(r), cl = (F.Bw + B.Bw) / 2 + 5;
    if (av < -8 || av > 110 || Math.abs(la) > cl + 6) continue; const par = Math.abs(angDiff(B.h, F.h)) < 90 ? F.h : (F.h + 180) % 360;
    if (Math.abs(la) >= cl) return { want: 0, vt: .8 };   // già di lato: aspetta
    const at = (a, l) => gmOff(gmOff(F, F.h, a), F.h + 90, l); let best = null;
    for (const s of [1, -1]){ let o = 0; for (let q = 1; q <= cl; q++){ if (!waterOk(at(av + 5, s * (q + B.Bw / 2))) || !waterOk(at(av, s * (q + B.Bw / 2)))) break; o = q; } const pt = o - Math.abs(s * o - la) * .3; if (!best || pt > best.pt) best = { s, o, pt }; }
    const l = best.s * best.o; if (Math.abs(l - la) < .9) return { want: angDiff(B.h, par), vt: 0 };
    const t = at(av + 5, l); return { want: angDiff(B.h, bearOf(B, t)), vt: 7 }; }
  return null; }
/* ---------- Limite di velocità vicino alla polizia e ricercato (`RIC`; richiesta di Pietro) ----------
   Più la barca è vicina alla polizia (caserme di `POLIZIA`, vigili a piedi, barche di Polizia e Finanza in giro) più il limite scende (`polLimite` di app.js, scala
   decisa da tropss negli Strumenti); oltre `pol_d1` nessun limite. Superandolo di `pol_toll` per 0,8 s sei ricercato: le pattuglie escono dall'acqua più vicina alla polizia
   e inseguono la barca. Affiancato e fermo per 2 s = multa; lontano da tutte (o fuori dalla barca) per `pol_tempo` secondi = seminate. Speronando frenano, non affondano. */
const RIC = { on: false, cops: [], pool: [], T: 0, d: 1e9, lim: null, su: 0, perso: 0, fermo: 0, urto: 0, via: 0 };
const ricNo = () => NOST || !playing || MIS.on || CRO.on || SKY.on || VITA.ko || S.pass || RESC.st;
function polDist(p){ const k = gmM(p.lat); let d = 1e9; const f = (la, lo) => { const q = Math.hypot((la - p.lat) * k.y, (lo - p.lng) * k.x); if (q < d) d = q; };
  for (const [la, lo] of POLIZIA) f(la, lo); for (const n of NPC.peds) if (n.kind === "cop" && n.placed && n.alive) f(n.lat, n.lng);
  for (const B of NPC.boats) if (B.placed && !B.sink && !B.dead && /polizia|finanza/i.test(((B.spec && B.spec.name) || ""))) f(B.lat, B.lng); return d; }
// pattuglie in acqua (inseguimento e missione)
const COP0 = []; function copAttive(){ const a = RIC.cops, b = MIS.cops; if (!a.length && !(b && b.length)) return COP0; return (b ? a.concat(b) : a).filter(C => C.placed); }
// sparare a una barca della polizia (o della Finanza) = ricercato
function ricOffesa(B){ if (RIC.on || ricNo() || !B || B === S.boat || !(B.cop || (B.npc && /polizia|finanza/i.test((B.spec && B.spec.name) || "")))) return; RIC.pace = 0;
  if (RIC.cops.some(C => C.placed && !C.sink && !C.dead) && regV("pol_barche") > 0){ RIC.on = true; RIC.perso = RIC.fermo = 0; sirenOn(true); } else ricStart(); }
// affonda, o senza pilota va alla deriva: true = non guida nessuno
function copFuori(C, dt, now){ if (!C.sink && !C.dead) return false; const k = gmM(S.lat), t = now / 1000; if (C.sink) C.v = 0; else { C.v = Math.max(0, C.v - 2.2 * dt); const nx = gmOff(C, C.h, C.v * dt); if (C.v > 0 && waterOk(gmOff(nx, C.h, C.L / 2)) && !copUrto(C, nx, now)){ C.lat = nx.lat; C.lng = nx.lng; } else C.v = 0; }
  const e = (C.lng - S.lng) * k.x, n = (C.lat - S.lat) * k.y, st = C.sink ? (now - C.sink.t0) / 1000 : 0, sk = Math.min(1, st / 6);
  if (st > 12 || Math.hypot(e, n) > 480){ C.placed = C.g.visible = false; return true; }
  C.g.visible = true; C.g.position.set(e, C.sink ? -sk * 2.6 : Math.sin(t * 1.1 + C.ph) * .05, -n); C.g.rotation.set(C.sink ? sk * .55 : Math.sin(t * .9 + C.ph) * .03, (90 - C.h) * Math.PI / 180, C.sink ? sk * .25 : Math.sin(t * 1.3 + C.ph) * .03, "YXZ"); C.lights.forEach(l => l.color.setHex(0x0a0a30)); return true; }
// distanza tra due scafi (rettangoli girati): > 0 staccati, < 0 quanto sono uno dentro l'altro lungo l'asse (e, n) che va da `o` ad A
function scafi(A, q, o){ const k = gmM(q.lat), e = (q.lng - o.lng) * k.x, n = (q.lat - o.lat) * k.y, a = A.h * Math.PI / 180, b = o.h * Math.PI / 180, ax = [[Math.sin(a), Math.cos(a)], [Math.cos(a), -Math.sin(a)], [Math.sin(b), Math.cos(b)], [Math.cos(b), -Math.sin(b)]]; let s = -1e9, x = 0, y = 0;
  for (const [u, v] of ax){ const d = e * u + n * v, r = (Math.abs(ax[0][0] * u + ax[0][1] * v) * A.L + Math.abs(ax[1][0] * u + ax[1][1] * v) * A.Bw + Math.abs(ax[2][0] * u + ax[2][1] * v) * o.L + Math.abs(ax[3][0] * u + ax[3][1] * v) * o.Bw) / 2, g = Math.abs(d) - r; if (g > s){ s = g; const z = d < 0 ? -1 : 1; x = u * z; y = v * z; } }
  return { s, e: x, n: y }; }
function copVicini(C, now){ if (!C.nbL || now - C.nbT > 300){ C.nbT = now; const la = 60 / 111320, lo = 60 / 78000, near = o => o !== C && o.L && Math.abs(o.lat - C.lat) < la && Math.abs(o.lng - C.lng) < lo; C.nbL = boats.filter(near).concat(NPC.boats.filter(near), copAttive().filter(near), ALI.list.filter(near)); }
  return C.nbL.filter(o => o.placed !== false && !o.sink && !o.gone && !o.croL); }
function copUrto(C, q, now){ for (const o of copVicini(C, now)){ const b = scafi(C, q, o); if (b.s < .12 && b.s < scafi(C, C, o).s - 1e-4) return o; } return null; }
function ricStart(){ const N = Math.round(regV("pol_barche")); if (!N) return; RIC.on = true; RIC.perso = RIC.fermo = 0; RIC.urto = performance.now(); RIC.via = 0; const k = gmM(S.lat);
  const resti = RIC.cops.filter(C => C.placed && (C.dead || C.sink)); for (const C of RIC.cops) if (!resti.includes(C)) C.g.visible = C.placed = false; RIC.cops = resti.slice();   // quelle colpite restano dove sono
  for (let i = 0; i < N; i++){ let C = RIC.pool.find(c => !c.placed); if (!C && RIC.pool.length < 8 && (C = copMake(RIC.pool.length))) RIC.pool.push(C); if (!C) continue; let best = null;
    for (let t = 0; t < 90; t++){ const p = gmOff(S.boat || S, Math.random() * 360, 100 + Math.random() * 150); if (!waterOk(p) || ![0, 90, 180, 270].every(b => waterOk(gmOff(p, b, 2.5))) || RIC.cops.some(o => Math.hypot((o.lat - p.lat) * k.y, (o.lng - p.lng) * k.x) < 12)) continue; const d = polDist(p); if (!best || d < best.d) best = { p, d }; }
    if (!best) continue; pilotRevive(C); Object.assign(C, best.p, { h: bearOf(best.p, S), v: 0, placed: true, okT: performance.now(), sink: null, hp: 0, nbL: null, dev: 0, i }); RIC.cops.push(C); }
  if (RIC.cops.length === resti.length){ RIC.on = false; return; } sirenOn(true); if (navigator.vibrate) try{ navigator.vibrate([40, 80, 40]); }catch(e){} }
function ricEnd(){ if (!RIC.on) return; RIC.on = false; RIC.su = 0; RIC.via = performance.now(); sirenOn(false); }
// multa: affiancata e fermata
function ricMulta(){ const m = regV("pol_multa"), t = m ? -addSchei(-m) || 0 : 0; ricEnd(); RIC.pace = performance.now() + 8000; hint(t ? "Multa per eccesso di velocità: " + casIt(t) + " schei" : "La polizia ti ha fermato", 3600); }
function ricTick(dt, now){ const E = $("#limP"), W = $("#ricP"), B = S.boat, no = ricNo();
  if (no && RIC.on) ricEnd();
  if (now - RIC.T > 200){ const q = Math.min(.5, (now - RIC.T) / 1000); RIC.T = now; const g = !no && B && !B.sink && !B.croL && !(B.dv && B.dv.oar) && !sirBoat(B); RIC.d = g ? polDist(S) : 1e9; RIC.lim = g ? polLimite(RIC.d) : null;
    const v = B ? Math.abs(B.v) * 3.6 : 0, L = RIC.lim == null ? null : Math.max(5, Math.round(RIC.lim / 5) * 5), over = L != null && v > L + regV("pol_toll");
    RIC.su = over && now > (RIC.pace || 0) ? RIC.su + q : 0; if (!RIC.on && RIC.su > .8) ricStart();
    if (L !== RIC.vL){ RIC.vL = L; E.style.display = L == null ? "none" : "grid"; if (L != null) E.textContent = L; } E.classList.toggle("su", over); W.style.display = RIC.on ? "flex" : "none"; W.classList.toggle("perso", RIC.perso > .5); }
  if (!RIC.cops.length) return;
  if (!RIC.on && now - RIC.via > 9000) for (const C of RIC.cops) if (!C.dead && !C.sink) C.g.visible = C.placed = false;
  if (RIC.cops.some(C => !C.placed)){ RIC.cops = RIC.cops.filter(C => C.placed); }
  const k = gmM(S.lat), me = B || S, vm = regV("pol_vel") / 3.6; let near = 1e9;
  if (B) RIC.last = { lat: B.lat, lng: B.lng };
  for (const C of RIC.cops){ if (copFuori(C, dt, now)) continue; const lato = C.i % 2 ? 1 : -1, fil = (C.Bw + (B ? B.Bw : 2)) / 2 + .5, d0 = Math.hypot((me.lat - C.lat) * k.y, (me.lng - C.lng) * k.x);
    // da lontano taglia la strada, da vicino si affianca (una per lato, le altre dietro)
    const meta = !RIC.on ? gmOff(C, C.h, 60) : !B ? RIC.last || S : d0 > 40 ? gmOff(B, B.h, Math.min(25, Math.abs(B.v) * 1.2)) : gmOff(gmOff(B, B.h, Math.max(0, B.v) * .8 + 1.5 - (C.i >> 1) * (C.L + 2)), B.h + 90 * lato, fil + .4);
    C.vmax = !RIC.on ? 5 : B ? Math.max(1.2, Math.min(vm, Math.abs(B.v) + d0 * .4 - 1.5)) : vm; const d = copGo(C, meta, me, dt, now, RIC.on); near = Math.min(near, d);
    if (RIC.on && B && !B.sink && now - RIC.urto > 1800 && Math.abs(B.v) > 2 && d < 15 && scafi(C, C, B).s < .25){ RIC.urto = now; B.v *= .55; if (navigator.vibrate) try{ navigator.vibrate(70); }catch(x){} }
    copDraw(C, now); }
  if (RIC.on){ const v = B ? Math.abs(B.v) : 0; RIC.fermo = B && near < 9 && v < 2 ? RIC.fermo + dt : 0; if (RIC.fermo > 2) return ricMulta();
    RIC.perso = !B || near > regV("pol_fuga") ? RIC.perso + dt : 0; if (RIC.perso > regV("pol_tempo")) ricEnd(); }
  if (SIREN.g) SIREN.g.gain.setTargetAtTime(SND.on ? Math.max(0, .09 * (1 - near / 300)) : 0, SND.ensure().currentTime, .2); }
// una pattuglia va verso `tgt` in acqua; `me` = chi insegue (per ricomparire dietro se resta incastrata). Torna la distanza da `me`
function copGo(C, tgt, me, dt, now, segue){ const k = gmM(S.lat);
    // barche davanti (non la tua): le scansa
    if (now > (C.devT || 0)){ C.dev = 0; const p = gmOff(C, C.h, C.L / 2 + 2 + C.v), p2 = gmOff(C, C.h, C.L / 2 + 1 + C.v * .4), o = copVicini(C, now).find(o => o !== S.boat && (boatDistP(o, p) < 1.6 || boatDistP(o, p2) < 1.4));
      if (o){ C.dev = angDiff(C.h, bearOf(C, o)) > 0 ? -40 : 40; C.devT = now + 600; } }
    if (C.dev) tgt = gmOff(C, bearOf(C, tgt) + C.dev, 25);
    const r = rescSteer(C, tgt, dt), d = Math.hypot((me.lat - C.lat) * k.y, (me.lng - C.lng) * k.x);
    const turnMax = (75 - 40 * Math.min(1, C.v / C.vmax)) * dt, tr = Math.max(-turnMax, Math.min(turnMax, r.want)); C.h = (C.h + tr + 360) % 360;
    const vt = Math.abs(r.want) > 70 ? C.vmax * .35 : C.vmax; C.v += Math.max(-8 * dt, Math.min(4.5 * dt, vt - C.v));
    const nx = gmOff(C, C.h, C.v * dt), tip = gmOff(nx, C.h, C.L / 2);
    const ur = copUrto(C, nx, now);
    if (ur){ C.v = Math.min(C.v, ur === S.boat ? Math.abs(ur.v || 0) * .9 : .5); if (ur !== S.boat){ C.dev = angDiff(C.h, bearOf(C, ur)) > 0 ? -70 : 70; C.devT = now + 900; } }
    else if (waterOk(tip)){ C.lat = nx.lat; C.lng = nx.lng; } else { C.v *= .25; C.h = (C.h + (r.want >= 0 ? 25 : -25) + 360) % 360; }
    // mai uno scafo dentro l'altro: se succede (girando, o arriva un'altra barca) si scosta
    for (const o of copVicini(C, now)){ const b = scafi(C, C, o); if (b.s >= 0) continue; const m = Math.min(-b.s, (3 + (o.dir ? ALI.V : Math.abs(o.v || 0))) * dt), q = { lat: C.lat + b.n * m / k.y, lng: C.lng + b.e * m / k.x }; if (waterOk(q)){ C.lat = q.lat; C.lng = q.lng; } }
    // incastrata (o fuori dall'acqua) per 6 s: ricompare in acqua 150-250 m dietro di te
    if ((C.v > 1.5 && waterOk(C)) || !segue || d < 15) C.okT = now; else if (now - (C.okT || (C.okT = now)) > 6000){ C.okT = now;
      for (let t = 0; t < 40; t++){ const p = gmOff(me, (S.boat ? S.boat.h + 180 : 0) + (Math.random() - .5) * 160, 150 + Math.random() * 100); if (waterOk(p) && [0, 90, 180, 270].every(b => waterOk(gmOff(p, b, 3)))){ C.lat = p.lat; C.lng = p.lng; C.v = C.vmax * .5; break; } } }
    return d; }
function copDraw(C, now){ const k = gmM(S.lat), e = (C.lng - S.lng) * k.x, n = (C.lat - S.lat) * k.y, pl = Math.min(1, C.v / 8);
    C.g.position.set(e, Math.sin(now / 700 + C.i) * .04 + pl * .14, -n); C.g.rotation.set(0, (90 - C.h) * Math.PI / 180, pl * .06, "YXZ"); C.g.visible = Math.hypot(e, n) < 450;
    const ph = Math.floor(now / 160 + C.i) % 2; C.lights[0].color.setHex(ph ? 0x0a2cff : 0x0a0a30); C.lights[1].color.setHex(ph ? 0x0a0a30 : 0x2a6bff); }
function copsTick(dt, now){
  const L = MIS.cops; if (!L || !L.length) return; const k = gmM(S.lat), me = S.boat || S; let near = 1e9;
  for (const C of L){ if (!C.placed || copFuori(C, dt, now)) continue;
    // mira davanti alla tua barca (anticipo), sceglie la direzione libera più vicina, gira come un motoscafo
    const lead = S.boat ? Math.min(25, Math.abs(S.boat.v) * 1.2) : 0, tgt = gmOff(me, S.boat ? S.boat.h : 0, lead);
    const d = copGo(C, tgt, me, dt, now, true); near = Math.min(near, d);
    // sperona la barchetta
    if (S.boat && !S.boat.sink && d < 12 && scafi(C, C, S.boat).s < .2 && !MIS.cut){
      S.boat.sink = { t0: performance.now() }; S.boat.v = 0; try{ hurt(.3); }catch(e){} if (navigator.vibrate) try{ navigator.vibrate([80, 40, 120]); }catch(e){}
      misFail("la Polizia ti ha speronato e la barchetta affonda"); return; }
    copDraw(C, now);
  }
  if (SIREN.g) SIREN.g.gain.setTargetAtTime(SND.on ? Math.max(0, .09 * (1 - near / 300)) : 0, SND.ensure().currentTime, .2);
}
// a missione finita patana e pattuglie restano in giro come barche NPC normali
function npcAdopt(o, spec){ if (!o || !o.g) return; NPC.boats.push({ spec: Object.assign({}, spec), g: o.g, m: o.m, L: o.L, Bw: o.Bw || (o.m ? o.m.userData.beam * BOAT_K : 2), lat: o.lat, lng: o.lng, h: o.h, v: Math.min(o.v || 0, 6), vt: 4,
  cruise: 4 + Math.random() * 3, ph: Math.random() * 6, placed: true, dec: 0, want: 0, npc: true, adopted: true }); }
/* ---------- Gondole (10 NPC + 5 in darsena da guidare) e battelli Alilaguna (10, a 50 km/h attorno a Venezia) ----------
   Gondola: stessa forma della gondola 3D di Naviga (`gondolaShape` di app.js: scafo nero asimmetrico, ferro di prua, riccio, seggiolini rossi,
   gondoliere con la maglia a righe e la paglietta), estrusa in three.js e fusa con `bake`; lunga 10,8 m × `BOAT_K`. A remi: niente motore né suono,
   ~7 km/h (`GOND_DRIVE`). Le NPC girano come le altre barche NPC (piano, 1,2-1,8 m/s). */
const GOND_DRIVE = { kg: 600, C: 196, hp: 1, trim: 5, oar: true };   // C·√(1/600) ≈ 8 km/h
function gondModel(men){
  const G = new THREE.Group(), GM = new THREE.Group(), col = {};
  // il gondoliere: i pezzi in più rispetto alla gondola vuota (stessa forma con men 0) vanno a parte, così si può colpire (pilota)
  const base = new Set(); if (men){ try{ gondolaShape((P, b, t, c) => base.add(JSON.stringify([P, b, t, c])), { seats: true, men: 0 }); }catch(e){} }
  const add = (P, b, t, c) => { const sh = new THREE.Shape(P.map(([x, y]) => new THREE.Vector2(x, y))), h = Math.max(.02, t - b);
    const geo = new THREE.ExtrudeGeometry(sh, { depth: h, bevelEnabled: false }); geo.rotateX(-Math.PI / 2); geo.translate(0, b, 0);
    const m = new THREE.Mesh(geo, col[c] || (col[c] = new THREE.MeshLambertMaterial({ color: c }))); (men && !base.has(JSON.stringify([P, b, t, c])) ? GM : G).add(m); };
  try{ gondolaShape(add, { seats: true, men }); }catch(e){ return null; }
  G.rotation.y = GM.rotation.y = -Math.PI / 2;   // nella forma la prua è verso −z: la giro verso +x come le barche del gioco
  const W = new THREE.Group(); W.add(G); const out = bake(W);
  if (GM.children.length){ const W2 = new THREE.Group(); W2.add(GM); W2.updateMatrixWorld(true); const pb = new THREE.Box3().setFromObject(W2), pil = bake(W2); pil.name = "pilot"; pil.userData.box = pb; out.add(pil); }
  out.userData = { len: 10.8, beam: 1.4, hy: .5, drive: Object.assign({}, GOND_DRIVE), gondola: true };
  return out;
}
const GOND_SPEC = { name: "Gondola", bbCat: "Gondola", oar: true };
function gondNpcBuild(){
  if (/[?&]nonpc=1/.test(location.search)) return;
  for (let i = 0; i < 10; i++){ const m = gondModel(1); if (!m) return; m.scale.setScalar(BOAT_K); const g = new THREE.Group(); g.add(m); g.visible = false; WGRP.add(g);
    NPC.boats.push({ spec: GOND_SPEC, g, m, L: 10.8 * BOAT_K, Bw: 1.4 * BOAT_K, lat: 0, lng: 0, h: 0, v: 0, vt: 1.5, cruise: 1.2 + (i % 4) * .2, ph: i * 1.7, placed: false, dec: 0, want: 0, npc: true, gond: true }); }
}
// 5 gondole ormeggiate di fianco al pontile di bordo della darsena, lato laguna
function gondDarsena(){
  const tpl = gondModel(0); if (!tpl) return;
  // lato esterno del pontile di bordo (verso la laguna), sul tratto lungo a nord-ovest
  const all = DARS_SHORE.concat(DARS_EDGE), c0 = { lat: all.reduce((s, q) => s + q[0], 0) / all.length, lng: all.reduce((s, q) => s + q[1], 0) / all.length };
  const pts = DARS_EDGE.slice(2).map(([la, lo]) => ({ lat: la, lng: lo }));
  const segs = []; for (let i = 0; i + 1 < pts.length; i++) segs.push({ a: pts[i], b: pts[i + 1], len: distOf(pts[i], pts[i + 1]), out: bearOf(pts[i], pts[i + 1]) });
  const tot = segs.reduce((s, q) => s + q.len, 0), L = 10.8 * BOAT_K, Bw = 1.4 * BOAT_K;
  for (let i = 0; i < 5; i++){ let s = 4 + i * (L + 1.6); if (s + L > tot) break; let q = segs[0]; for (const z of segs){ if (s <= z.len){ q = z; break; } s -= z.len; }
    const mid = gmOff(q.a, q.out, Math.min(q.len, s + L / 2));
    const toBasin = bearOf(mid, c0), side = angDiff(q.out, toBasin) > 0 ? -90 : 90, at = gmOff(mid, (q.out + side + 360) % 360, 1.2 + Bw / 2 + .4);
    const m = i ? tpl.clone(true) : tpl; m.scale.setScalar(BOAT_K); const g = new THREE.Group(); g.add(m); WGRP.add(g);
    const dv = Object.assign({}, GOND_DRIVE);
    boats.push({ g, m, lat: at.lat, lng: at.lng, h: q.out, ph: i * 1.3, L, Bw, name: "Gondola", pier: mid, deck: .5 * BOAT_K, helm: null, eng: null, home: { lat: at.lat, lng: at.lng, h: q.out },
      spec: GOND_SPEC, spec0: GOND_SPEC, dv, dv0: Object.assign({}, dv), vmax: dv.C * Math.sqrt(dv.hp / dv.kg) / 3.6, v: 0, thr: 0, steer: 0, trim: 0, pitch: 0, roll: 0, porp: 0,
      full: true, gond: true, noSave: true, tank: 1, fuel: 1 }); }
}
/* Alilaguna: 10 battelli bianchi con le fasce blu e la scritta, su un giro attorno a Venezia in acqua aperta (Fondamente Nove, Sant'Elena,
   Bacino di San Marco, canale della Giudecca, Marittima, Tronchetto, San Giobbe, Sacca della Misericordia); il giro si calcola una volta
   con la rete dei canali (`ROUTE_QUICK`, un tratto per fotogramma) e si ricorda sul telefono (`ln_gtv_ali`). Vanno a 50 km/h, metà in un
   senso e metà nell'altro, distanziati; si disegnano entro 600 m. Se ti prendono in barca la tua barca affonda; a nuoto ti fanno male. */
const ALI_WP = [[45.4458, 12.3442], [45.4378, 12.3618], [45.4292, 12.3690], [45.4316, 12.3440], [45.4286, 12.3290], [45.4302, 12.3160], [45.4400, 12.3075], [45.4478, 12.3150], [45.4478, 12.3330]];
const ALI = { path: null, legs: null, i: 0, list: [], V: 50 / 3.6, tried: false };
function aliModel(){
  const G = new THREE.Group(), M = c => new THREE.MeshLambertMaterial({ color: c });
  const L = 16, Bw = 3.6;
  const hull = new THREE.Shape([[-L / 2, -Bw / 2], [L * .22, -Bw / 2], [L / 2, 0], [L * .22, Bw / 2], [-L / 2, Bw / 2]].map(([x, y]) => new THREE.Vector2(x, y)));
  const hg = new THREE.ExtrudeGeometry(hull, { depth: 1.3, bevelEnabled: false }); hg.rotateX(-Math.PI / 2); hg.translate(0, -.3, 0); G.add(new THREE.Mesh(hg, M(0xf4f4f2)));
  const st = new THREE.ExtrudeGeometry(hull, { depth: .22, bevelEnabled: false }); st.rotateX(-Math.PI / 2); st.scale(1.01, 1, 1.01); st.translate(0, .55, 0); G.add(new THREE.Mesh(st, M(0x1d4fa3)));
  const cab = new THREE.Mesh(new THREE.BoxGeometry(L * .62, 1.7, Bw * .84), M(0xf7f7f5)); cab.position.set(-L * .06, 1.85, 0); G.add(cab);
  const win = new THREE.Mesh(new THREE.BoxGeometry(L * .6, .6, Bw * .86), M(0x1b2836)); win.position.set(-L * .06, 2.05, 0); G.add(win);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(L * .66, .14, Bw * .9), M(0xe9e9e6)); roof.position.set(-L * .06, 2.77, 0); G.add(roof);
  const band = new THREE.Mesh(new THREE.BoxGeometry(L * .62, .16, Bw * .855), M(0xf29a1d)); band.position.set(-L * .06, 1.2, 0); G.add(band);
  const ph = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.0, 1.8), M(0xf7f7f5)); ph.position.set(L * .27, 2.0, 0); G.add(ph);   // plancia di comando
  const c = document.createElement("canvas"); c.width = 512; c.height = 96; const x = c.getContext("2d"); x.fillStyle = "#f7f7f5"; x.fillRect(0, 0, 512, 96);
  x.fillStyle = "#1d4fa3"; x.font = "italic 900 64px system-ui"; x.textAlign = "center"; x.fillText("Alilaguna", 256, 70);
  const tm = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c) });
  [-1, 1].forEach(s => { const p = new THREE.Mesh(new THREE.PlaneGeometry(5.2, .95), tm); p.position.set(-L * .06, 1.0, s * (Bw * .43)); if (s < 0) p.rotation.y = Math.PI; G.add(p); });
  try{ mbVie(THREE, G); }catch(e){} const via = viaTake(G), out = bake(G); out.add(via); out.scale.setScalar(BOAT_K); return out;
}
function aliPrepare(now){
  if (ALI.path || /[?&]nonpc=1/.test(location.search)) return;
  if (!ALI.legs){ const c = store.get("ln_gtv_ali", null); if (c && c.v === 1 && c.P && c.P.length > 10){ aliStart(c.P); return; }
    if (typeof computeRoute !== "function" || typeof G === "undefined" || !G) return;
    if (!G.done){ if (!ALI.gl && typeof loadGraph === "function"){ ALI.gl = true; loadGraph().catch(() => {}); } return; }
    ALI.legs = []; ALI.i = 0; }
  if (now - (ALI.t || 0) < 400) return; ALI.t = now;   // un tratto alla volta, per non bloccare il gioco
  const a = ALI_WP[ALI.i], b = ALI_WP[(ALI.i + 1) % ALI_WP.length]; let R = null;
  try{ ROUTE_QUICK = true; R = computeRoute({ lat: a[0], lng: a[1] }, { lat: b[0], lng: b[1] }); }catch(e){} finally{ try{ ROUTE_QUICK = false; }catch(e){} }
  const pts = (R && R.pts || []).map(q => Array.isArray(q) ? [q[0], q[1]] : [q.lat, q.lng]); ALI.legs.push(pts.length > 1 ? pts : [a, b]);
  if (++ALI.i >= ALI_WP.length){ const P = [].concat(...ALI.legs).map(q => [+(+q[0]).toFixed(6), +(+q[1]).toFixed(6)]); store.set("ln_gtv_ali", { v: 1, P }); aliStart(P); }
}
function aliStart(P){
  if (ALI.list.length) return; ALI.path = misPath({ pts: P }); if (!ALI.path) return; const tpl = aliModel();
  for (let i = 0; i < 10; i++){ const m = i ? tpl.clone(true) : tpl, g = new THREE.Group(); g.add(m); g.visible = false; WGRP.add(g);
    ALI.list.push({ g, off: ALI.path.len * i / 10, dir: i % 2 ? -1 : 1, L: 16 * BOAT_K, Bw: 3.6 * BOAT_K, lat: 0, lng: 0, h: 0 }); }
}
function aliTick(dt, now){
  if (NOST) return;
  aliPrepare(now); if (!ALI.path) return; const P = ALI.path, k = gmM(S.lat), t = now / 1000;
  for (const F of ALI.list){
    let s = ((F.off + F.dir * t * ALI.V) % P.len + P.len) % P.len; const a = misAt(P, s); F.lat = a.lat; F.lng = a.lng; F.h = F.dir > 0 ? a.h : (a.h + 180) % 360;
    { let g = 0; for (const Z of SIR.F){ const e = (F.lng - Z.lng) * k.x, n = (F.lat - Z.lat) * k.y, r = Z.h * Math.PI / 180, av = e * Math.sin(r) + n * Math.cos(r), la = e * Math.cos(r) - n * Math.sin(r); if (av < -12 || av > 130 || Math.abs(la) > 10) continue; for (const s of la >= 0 ? [1, -1] : [-1, 1]) if (waterOk(gmOff(F, Z.h + 90, s * 11))){ const q = angDiff(F.h, Z.h + 90); g = s * 9 * (Math.abs(q) < 90 ? 1 : -1); break; } }   // si sposta dalla rotta della sirena
      F.sc = (F.sc || 0) + Math.max(-4 * dt, Math.min(4 * dt, g - (F.sc || 0))); if (Math.abs(F.sc) > .05){ const q = gmOff(F, F.h + 90, F.sc); F.lat = q.lat; F.lng = q.lng; } }
    const e = (F.lng - S.lng) * k.x, n = (F.lat - S.lat) * k.y, d = Math.hypot(e, n); F.g.visible = d < 600;
    if (!F.g.visible) continue;
    F.g.position.set(e, Math.sin(now / 600 + F.off) * .03 + .12, -n); F.g.rotation.set(0, (90 - F.h) * Math.PI / 180, .02, "YXZ");
    if (d < 25){ const B = S.boat;
      if (B && !B.sink && boatDistP(F, B) < Math.max(.4, B.Bw * .45)){ B.sink = { t0: performance.now() }; B.v = 0; try{ hurt(.35); }catch(e){} hint("Ti ha preso in pieno un Alilaguna!", 2600); if (navigator.vibrate) try{ navigator.vibrate([90, 40, 140]); }catch(e){} }
      else if (S.swim && boatDistP(F, S) < .3 && now - (F.hitT || 0) > 1500){ F.hitT = now; try{ hurt(.25); }catch(e){} } }
  }
}
function bldH(p){ if (!bldReady(p)) return undefined; const b = bldFind(p); if (b) return b.h; const e = bldEdge(p, 1.6); return e ? e.b.h : 10; }
// altezza dell'arco dei ponti 3D in questo punto (lastre `br` che app.js mette in SAL_SLABS), 0 altrove: per gli NPC a piedi
// solo le lastre dei ponti vicino al personaggio (elenco rifatto ogni 0,4 s): si chiama per ogni persona a ogni fotogramma
const BRS = { t: -1e9, L: [] };
function brSlabY(p){ let y = 0; const t = performance.now(); if (t - BRS.t > 400){ BRS.t = t; BRS.L = SLABS.filter(s => s.br && Math.abs(s.lat - S.lat) * 111320 < 90 && Math.abs(s.lng - S.lng) * 78000 < 90); }
  for (const s of BRS.L) if (s.br && s.top > y && inRect(s, p)) y = s.top; return y; }
function slabAt(p){ const r = []; for (const s of SLABS) if (inRect(s, p)) r.push(s); return r; }
// il piano più alto sotto i piedi (cima ≤ Z + gradino); undefined = non si sa ancora
function floorAt(p, Z){ if (CAS.in) return casFloor(p, Z); if (CMP.in) return cmpFloor(p, Z); if (MIC.in) return MIC.Y; if (CRO.on){ const h = croTop(p); return h !== null && h <= Z + STEP ? h : S.fl; } if (HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in) return 0; let f = 0; const b = bits(p);
  if (bldReady(p)){ const bb = bldFind(p); if (bb && bb.h <= Z + STEP) f = bldTop(bb, p); }   // piante vere degli edifici
  else if (b !== null && (b & 2)){ const h = bldH(p); if (h === undefined) return undefined; if (h <= Z + STEP) f = Math.max(f, h); }
  for (const s of slabAt(p)) if (s.top <= Z + STEP && s.top > f) f = s.top;
  return f; }
// qualcosa blocca il corpo a questa altezza?
function blockedAt(p, Z){
  if (CRO.on){ const h = croTop(p); return h === null || h > Z + STEP; }
  if (HOUSE.in) return houseBlocked(p);
  if (BIA.in) return biaBlocked(p);
  if (SHIP.in) return shipBlocked(p);
  if (PON.in) return ponBlocked(p);
  if (CHI.in) return chiBlocked(p);
  if (CAS.in) return casBlocked(p, Z);
  if (CMP.in) return cmpBlocked(p, Z);
  if (MIC.in) return micBlocked(p);
  if (TAB.in) return tabBlocked(p);
  if (Z < 1.2){ if (onPier(p)) return false; if (boats.length && boats.some(B => boatDistP(B, p) < .15)) return true; if (NPC.boats.some(B => B.placed && boatDistP(B, p) < .15)) return true; }
  for (const s of SLABS) if (s.bot < Z + BODY && s.top > Z + STEP && inRect(s, p)) return true;
  const b = bits(p); if (b === null) return false;
  if (bldReady(p)) return bldBlock(p, Z, b);   // piante vere degli edifici (non la griglia di 1,1 m che chiudeva le calli strette)
  if ((b & 2) && !(b & 4)){ const h = bldH(p); return (h === undefined ? 10 : h) > Z + STEP; }
  if ((b & 2) && (b & 4) && Z > 2){ const h = bldH(p); return h !== undefined && h > Z + STEP; }   // sottoportego: sotto si passa, ma in alto c'è la casa
  return false;
}
const feetZ = () => S.fl + S.y * MAN_K;
/* pedone contro gli edifici, dalle piante vettoriali di BLD: il personaggio è un cerchio di raggio PED_R che scivola lungo i muri
   (passa in ogni calle larga almeno 2 × PED_R + 0,1 m). Sottoporteghi (bit 4 delle tessere): dentro la casa in basso si passa,
   e un muro con un sottoportego subito dietro non ferma. */
const PED_R = .35;
function vecMove(q, Z){
  let [x, y] = bldLoc(q);
  for (let it = 0; it < 4 && !cavBits(q); it++){ let moved = false; const seen = new Set();   // nella cavana bastano i solidi del modello
    const at = () => ({ lat: BLD.O.lat + y / BLD.k.y, lng: BLD.O.lng + x / BLD.k.x }), b0 = bits(at()), pas = b0 !== null && !!(b0 & 4) && Z < 2;
    for (let gx = Math.floor((x - PED_R) / BG); gx <= Math.floor((x + PED_R) / BG); gx++) for (let gy = Math.floor((y - PED_R) / BG); gy <= Math.floor((y + PED_R) / BG); gy++)
      for (const i of BLD.grid.get(gx + "," + gy) || []){ if (seen.has(i)) continue; seen.add(i); const B = BLD.list[i];
        if (B.h <= Z + STEP || x < B.bb[0] - PED_R || x > B.bb[2] + PED_R || y < B.bb[1] - PED_R || y > B.bb[3] + PED_R) continue;
        if (pip(B.R, x, y)){ if (pas) continue; return null; }
        for (const r of B.R) for (let j = 1; j < r.length; j++){ const ax = r[j - 1][0], ay = r[j - 1][1], ex = r[j][0] - ax, ey = r[j][1] - ay, L2 = ex * ex + ey * ey; if (L2 < 1e-6) continue;
          const t = Math.max(0, Math.min(1, ((x - ax) * ex + (y - ay) * ey) / L2)), cx = ax + ex * t, cy = ay + ey * t, dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy); if (d >= PED_R) continue;
          if (d < 1e-4) return null;
          if (Z < 2){ const w = { lat: BLD.O.lat + (cy - dy / d * .3) / BLD.k.y, lng: BLD.O.lng + (cx - dx / d * .3) / BLD.k.x }, bq = bits(w); if (bq !== null && (bq & 4)) continue; }
          x = cx + dx / d * (PED_R + .003); y = cy + dy / d * (PED_R + .003); moved = true; } }
    if (!moved) break; }
  const r = { lat: BLD.O.lat + y / BLD.k.y, lng: BLD.O.lng + x / BLD.k.x };
  return blockedAt(r, Z) ? null : r;   // altri ostacoli (lastre, barche) o ancora stretto tra due muri
}
function bldBlock(p, Z, b){
  if (cavBits(p)) return false;
  const [x, y] = bldLoc(p), seen = new Set(), pas = b !== null && !!(b & 4);
  for (let gx = Math.floor((x - PED_R) / BG); gx <= Math.floor((x + PED_R) / BG); gx++) for (let gy = Math.floor((y - PED_R) / BG); gy <= Math.floor((y + PED_R) / BG); gy++)
    for (const i of BLD.grid.get(gx + "," + gy) || []){ if (seen.has(i)) continue; seen.add(i); const B = BLD.list[i];
      if (B.h <= Z + STEP || x < B.bb[0] - PED_R || x > B.bb[2] + PED_R || y < B.bb[1] - PED_R || y > B.bb[3] + PED_R) continue;
      if (pip(B.R, x, y)){ if (pas && Z < 2) continue; return true; }
      // il bordo del cerchio tocca un muro?
      for (const r of B.R) for (let j = 1; j < r.length; j++){ const ax = r[j - 1][0], ay = r[j - 1][1], ex = r[j][0] - ax, ey = r[j][1] - ay, L2 = ex * ex + ey * ey; if (L2 < 1e-6) continue;
        const t = Math.max(0, Math.min(1, ((x - ax) * ex + (y - ay) * ey) / L2)), cx = ax + ex * t, cy = ay + ey * t, dx = cx - x, dy = cy - y, d = Math.hypot(dx, dy); if (d >= PED_R) continue;
        if (Z < 2 && d > 1e-3){ const q = { lat: BLD.O.lat + (cy + dy / d * .3) / BLD.k.y, lng: BLD.O.lng + (cx + dx / d * .3) / BLD.k.x }, bq = bits(q); if (bq !== null && (bq & 4)) continue; }
        return true; } }
  return false;
}
// cosa c'è davanti: cima, tipo di arrampicata, muro (punto, direzione verso fuori), dove si arriva in cima
function obstacle(Z){
  for (const d of [.55 * CK + .15, .85 * CK + .2]){ const p = gmOff(S, S.hdg, d);
    for (const s of SLABS){ if (!(s.bot < Z + BODY && s.top > Z + STEP && inRect(s, p))) continue;
      const k = gmM(s.lat), e = (S.lng - s.lng) * k.x, n = (S.lat - s.lat) * k.y, r = s.out * Math.PI / 180, u = e * Math.sin(r) + n * Math.cos(r), w = e * Math.cos(r) - n * Math.sin(r);
      let nb, off; if (Math.abs(u) / s.hl > Math.abs(w) / s.hw){ nb = u > 0 ? s.out : (s.out + 180) % 360; off = { u: Math.sign(u) * s.hl, w: Math.max(-s.hw, Math.min(s.hw, w)) }; }
      else { nb = (s.out + (w > 0 ? 90 : 270)) % 360; off = { u: Math.max(-s.hl, Math.min(s.hl, u)), w: Math.sign(w) * s.hw }; }
      if (s.climb) off = Math.abs(off.u) === s.hl ? { u: off.u, w: 0 } : { u: 0, w: off.w };   // scala e pali: ci si attacca al centro della faccia
      const C = gmOff(gmOff(s, s.out, off.u), (s.out + 90) % 360, off.w);
      const land = s.hl < 1.2 && s.hw < 1.2 ? { lat: s.lat, lng: s.lng } : gmOff(C, (nb + 180) % 360, .9);
      return { top: s.top, climb: s.climb || "wall", C, nb, land, slab: s }; }
    const b = bits(p); if (b === null || !(b & 2) || (b & 4)) continue;
    const h = bldH(p); if (h === undefined || h <= Z + STEP) continue;
    const e = bldEdge(S, 2.5) || bldEdge(p, 2.5);
    let C, nb; if (e){ C = e.C; nb = e.nb; } else { nb = (S.hdg + 180) % 360; C = p; for (let t = 0; t < d; t += .1){ const q = gmOff(S, S.hdg, t), bq = bits(q); if (bq !== null && (bq & 2) && !(bq & 4)){ C = q; break; } } }
    return { top: h, climb: "wall", C, nb, land: gmOff(C, (nb + 180) % 360, .9), b: e && e.b }; }
  return null;
}
const roomOn = o => { const f = floorAt(o.land, o.top); return f !== undefined && f >= o.top - .25 && !blockedAt(o.land, o.top); };
function corniceFor(o, Z){ for (let c = FLOOR * Math.floor((Z + REACH + .4) / FLOOR); c >= FLOOR; c -= FLOOR) if (c <= o.top - .8 && c >= Z + 1) return c; return null; }
// attaccati al muro: posizione a DW dal muro, girato verso il muro
function clAttach(o){ const p = gmOff(o.C, o.nb, DW); S.lat = p.lat; S.lng = p.lng; S.hdg = (o.nb + 180) % 360; S.v = 0; S.y = 0; S.vy = 0; }
function tryGrab(fromWater){
  if (HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in || CRO.on) return false;
  if (S.cl || S.boat) return false; const Z = feetZ(), o = obstacle(Z); if (!o) return false;
  const dh = o.top - Z;
  if (o.climb === "ladder" || o.climb === "pole"){ clStart("ladder", o, { Zb: Math.max(Z, o.slab.bot + .2) }); return true; }
  if (fromWater) return false;
  if (dh <= STEP) return false;
  const room = roomOn(o);
  if (dh <= 1.05 * MAN_K && room){ clStart("vault", o, { Z0: Z }); return true; }
  if (dh <= REACH + .3){ if (room){ clStart("pull", o, { Z0: Math.max(Z, o.top - HANG) }); return true; } clStart("hang", o, { c: o.top }); return true; }
  if (o.climb === "wall"){ const c = corniceFor(o, Z); if (c){ clStart("hang", o, { c }); return true; } }
  return false;
}
const CL_LBL = { vault: "SCAVALCA", pull: "SALE", hang: "APPESO", climb: "ARRAMPICA", ladder: "SCALA" };
function clStart(st, o, x){
  const was = S.cl; S.cl = Object.assign({ st, t: 0, o, top: o.top }, x);
  if (st !== "vault") clAttach(o); else { S.cl.P0 = { lat: S.lat, lng: S.lng }; S.hdg = (o.nb + 180) % 360; S.v = 0; rig.doVault(.8); }
  const fresh = !was || was.st === "vault";
  if (st === "hang"){ S.cl.Zb = x.c - HANG; S.fl = S.cl.Zb; if (fresh) gripsReset(S.cl.Zb); }
  if (st === "pull"){ S.cl.P0 = { lat: S.lat, lng: S.lng }; S.fl = S.cl.Z0; if (fresh) gripsReset(S.cl.Z0); }
  if (st === "ladder"){ S.fl = S.cl.Zb; if (fresh) gripsReset(S.cl.Zb); }
  if (st === "climb") S.fl = S.cl.Zb;
  if (!was && navigator.vibrate) try{ navigator.vibrate(18); }catch(e){}
  if ((st === "hang" || st === "ladder") && !clStart.hinted){ clStart.hinted = true; hint(st === "ladder" ? "Su e giù per salire e scendere · Salta per lasciarti andare" : "Su per arrampicarti · giù per scendere · di lato per spostarti · Salta per lasciarti andare", 4200); }
}
function clDrop(){ const c = S.cl; if (!c) return; const Z = S.fl; S.cl = null; const p = gmOff(S, (S.hdg + 180) % 360, .35); if (!blockedAt(p, Z)){ S.lat = p.lat; S.lng = p.lng; }
  const f = floorAt(S, Z); S.fl = f === undefined ? 0 : f; S.y = Math.max(0, (Z - S.fl) / MAN_K); S.vy = 0; }
function clEnd(o){ S.cl = null; S.lat = o.land.lat; S.lng = o.land.lng; S.fl = o.top; S.y = 0; S.vy = 0; S.v = 0; }
const smooth = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
function climbTick(dt, ix, iy){
  const c = S.cl, o = c.o; c.t += dt;
  if (c.st === "vault"){ const D = .84, u = c.t / D;
    S.fl = c.Z0 + (o.top - c.Z0) * smooth((u - .08) / .5);
    const f = smooth(u), P1 = o.land; S.lat = c.P0.lat + (P1.lat - c.P0.lat) * f; S.lng = c.P0.lng + (P1.lng - c.P0.lng) * f;
    if (u >= 1) clEnd(o); return; }
  if (c.st === "pull"){ const A = .7, B = .45;
    if (c.t < A){ c.Zb = c.Z0 + (o.top - c.Z0) * smooth(c.t / A); }
    else { c.Zb = o.top; const f = smooth((c.t - A) / B), P0 = gmOff(o.C, o.nb, DW); S.lat = P0.lat + (o.land.lat - P0.lat) * f; S.lng = P0.lng + (o.land.lng - P0.lng) * f; }
    S.fl = c.Zb; if (c.t >= A + B) clEnd(o); return; }
  if (c.st === "hang"){
    if (iy > .55){ if (c.c + FLOOR <= o.top - .8) clStart("climb", o, { Zb: c.Zb, Zt: c.c + FLOOR - HANG, c: c.c + FLOOR, dir: 1 });
      else if (roomOn(o)) clStart("pull", o, { Z0: c.Zb }); return; }
    if (iy < -.55){ if (c.c - FLOOR >= FLOOR - .01) clStart("climb", o, { Zb: c.Zb, Zt: c.c - FLOOR - HANG, c: c.c - FLOOR, dir: -1 }); else clDrop(); return; }
    if (Math.abs(ix) > .45 && o.climb === "wall"){   // di lato lungo il muro, sotto il cornicione
      const side = (S.hdg + (ix > 0 ? 90 : 270)) % 360, C2 = gmOff(o.C, side, 1.1 * dt * Math.min(1, Math.abs(ix) * 1.4)), inner = gmOff(C2, S.hdg, .3), b = bits(inner);
      const h = bldH(inner), e = bldEdge(gmOff(C2, o.nb, DW), 1.5);
      if (b !== null && (b & 2) && h !== undefined && h >= c.c + .5 && e){ o.C = e.C; o.nb = e.nb; o.land = gmOff(e.C, (e.nb + 180) % 360, .9); o.top = h; clAttach(o); c.side = ix; }
      else c.side = 0;
    } else c.side = 0;
    S.fl = c.Zb; return; }
  if (c.st === "climb"){ const v = 1.6 * c.dir; c.Zb += v * dt;
    if ((c.dir > 0 && c.Zb >= c.Zt) || (c.dir < 0 && c.Zb <= c.Zt)){ c.Zb = c.Zt; S.fl = c.Zb; clStart("hang", o, { c: c.c }); return; }
    S.fl = c.Zb; return; }
  if (c.st === "ladder"){ const base = Math.max(0, (o.slab && o.slab.bot) || 0);
    if (Math.abs(iy) > .25) c.Zb += 1.5 * Math.sign(iy) * Math.min(1, Math.abs(iy) * 1.3) * dt;
    c.dir = Math.abs(iy) > .25 ? Math.sign(iy) : 0;
    if (c.Zb + HANG >= o.top && roomOn(o)){ clStart("pull", o, { Z0: Math.min(c.Zb, o.top - HANG) }); return; }
    if (c.Zb > o.top - HANG) c.Zb = o.top - HANG;
    const g = floorAt(gmOff(S, (S.hdg + 180) % 360, .2), c.Zb) || 0;
    if (c.Zb <= Math.max(base - .3, g) && iy < -.25){ c.Zb = g; S.fl = g; S.cl = null; S.y = 0; return; }
    if (c.Zb < g) c.Zb = g;
    S.fl = c.Zb; return; }
}
/* ---------- posa dell'arrampicata: mani e piedi con IK a due ossa sugli appigli (scena: x est, z sud) ---------- */
const LIMB = { ch: null, v: [0, 1, 2, 3, 4].map(() => new THREE.Vector3()), q: new THREE.Quaternion(), q2: new THREE.Quaternion(), w: 0, g: null };
function limbs(){ if (LIMB.ch) return LIMB.ch; const f = re => { let b = null; model.traverse(o => { if (o.isBone && re.test(o.name)) b = o; }); return b; };
  LIMB.ch = { hL: { u: f(/CC_Base_L_Upperarm_\d*$/), f: f(/CC_Base_L_Forearm_\d*$/), h: f(/CC_Base_L_Hand_\d*$/) }, hR: { u: f(/CC_Base_R_Upperarm_\d*$/), f: f(/CC_Base_R_Forearm_\d*$/), h: f(/CC_Base_R_Hand_\d*$/) },
    fL: { u: f(/CC_Base_L_Thigh_\d*$/), f: f(/CC_Base_L_Calf_\d*$/), h: f(/CC_Base_L_Foot_\d*$/) }, fR: { u: f(/CC_Base_R_Thigh_\d*$/), f: f(/CC_Base_R_Calf_\d*$/), h: f(/CC_Base_R_Foot_\d*$/) } };
  return LIMB.ch; }
function limbIK(L, T, pole, w){ const { u, f, h } = L; if (!u || !f || !h) return; const [U, F, H, E] = LIMB.v;
  const q0 = u.quaternion.clone(), q1 = f.quaternion.clone();
  u.getWorldPosition(U); f.getWorldPosition(F); h.getWorldPosition(H);
  const a = U.distanceTo(F), b = F.distanceTo(H), d = Math.min(a + b - 1e-3, Math.max(.05, U.distanceTo(T)));
  const dir = T.clone().sub(U).normalize(), cosA = (a * a + d * d - b * b) / (2 * a * d), sinA = Math.sqrt(Math.max(0, 1 - cosA * cosA));
  const perp = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir))).normalize();
  E.copy(U).add(dir.clone().multiplyScalar(cosA * a)).add(perp.multiplyScalar(sinA * a));
  const rot = (bone, from, to) => { LIMB.q.setFromUnitVectors(from.normalize(), to.normalize()); bone.getWorldQuaternion(LIMB.q2);
    const pq = new THREE.Quaternion(); bone.parent.getWorldQuaternion(pq); bone.quaternion.copy(pq.invert().multiply(LIMB.q.multiply(LIMB.q2))); bone.updateMatrixWorld(true); };
  rot(u, F.clone().sub(U), E.clone().sub(U)); f.getWorldPosition(F); h.getWorldPosition(H); rot(f, H.clone().sub(F), T.clone().sub(F));
  if (w < 1){ u.quaternion.copy(q0.slerp(u.quaternion, w)); f.quaternion.copy(q1.slerp(f.quaternion, w)); u.updateMatrixWorld(true); }
}
// appigli: altezza (m, assoluta) di ogni mano e piede; chi resta troppo in basso (o in alto, scendendo) si sposta più su con un arco
const GR = { hL: { y: 0, m: 1, y0: 0 }, hR: { y: 0, m: 1, y0: 0 }, fL: { y: 0, m: 1, y0: 0 }, fR: { y: 0, m: 1, y0: 0 } };
function gripsReset(Zb){ GR.hL.y = Zb + 2.9 * CK; GR.hR.y = Zb + 2.5 * CK; GR.fL.y = Zb + .5 * CK; GR.fR.y = Zb + .1 * CK; Object.values(GR).forEach(g => { g.m = 1; g.y0 = g.y; }); }
function gripMove(g, y){ g.y0 = g.y; g.to = y; g.m = 0; }
function gripsTick(dt, Zb, mode, c){
  const rung = y => mode === "ladder" ? Math.round(y / .35) * .35 : y;
  Object.values(GR).forEach(g => { if (g.m < 1){ g.m = Math.min(1, g.m + dt / .2); g.y = g.y0 + (g.to - g.y0) * smooth(g.m); } });
  const busy = (a, b) => a.m < 1 || b.m < 1;
  if (mode === "hang"){   // mani sul cornicione, piedi puntati sul muro
    [["hL", c], ["hR", c], ["fL", Zb + .55 * CK], ["fR", Zb + .15 * CK]].forEach(([k, y]) => { const g = GR[k]; if (g.m >= 1 && Math.abs(g.y - y) > .05 && !(k[0] === "h" ? busy(GR.hL, GR.hR) : busy(GR.fL, GR.fR))) gripMove(g, y); });
    return; }
  const dir = S.cl && S.cl.dir || 0; if (!dir) return;
  const hs = [GR.hL, GR.hR], fs = [GR.fL, GR.fR];
  if (!busy(...hs)){ const g = dir > 0 ? (hs[0].y < hs[1].y ? hs[0] : hs[1]) : (hs[0].y > hs[1].y ? hs[0] : hs[1]);
    if (dir > 0 && g.y < Zb + 2.25 * CK) gripMove(g, rung(Zb + 3.2 * CK)); if (dir < 0 && g.y > Zb + 3.2 * CK) gripMove(g, rung(Zb + 2.3 * CK)); }
  if (!busy(...fs)){ const g = dir > 0 ? (fs[0].y < fs[1].y ? fs[0] : fs[1]) : (fs[0].y > fs[1].y ? fs[0] : fs[1]);
    if (dir > 0 && g.y < Zb - .05 * CK) gripMove(g, rung(Zb + .8 * CK)); if (dir < 0 && g.y > Zb + .9 * CK) gripMove(g, rung(Zb + .05 * CK)); }
}
function climbPose(dt){
  const c = S.cl, on = c && c.st !== "vault";
  LIMB.w += ((on ? 1 : 0) - LIMB.w) * Math.min(1, dt * (on ? 12 : 6)); if (LIMB.w < .01) return;
  if (c && on){ if (c.st === "hang") gripsTick(dt, c.Zb, "hang", c.c); else if (c.st === "climb") gripsTick(dt, c.Zb, "climb"); else if (c.st === "ladder") gripsTick(dt, c.Zb, "ladder");
    else if (c.st === "pull"){ GR.hL.y = GR.hR.y = c.o.top + .02; const u = c.t / .7; GR.fL.y = c.Zb + (.3 + .5 * Math.min(1, u)) * CK; GR.fR.y = c.Zb + .1 * CK; } }
  const L = limbs(); man.updateMatrixWorld(true);
  const f = S.hdg * Math.PI / 180, F = new THREE.Vector3(Math.sin(f), 0, -Math.cos(f)), Rt = new THREE.Vector3(Math.cos(f), 0, Math.sin(f));
  let wall = DW; if (c && c.st === "pull" && c.t > .7) wall = DW - smooth((c.t - .7) / .45) * (DW + .6);   // in cima: mani e piedi restano sul bordo mentre il corpo va avanti
  const pt = (side, fw, y) => F.clone().multiplyScalar(fw).add(Rt.clone().multiplyScalar(side)).setY(y);
  const lift = k => { const g = GR[k]; return g.m < 1 ? Math.sin(g.m * Math.PI) * .18 * CK : 0; };   // la mano o il piede si stacca un po' dal muro mentre si sposta
  const yH = k => Math.min(GR[k].y, S.fl + 3.45 * CK), yF = k => Math.max(GR[k].y, S.fl - .2 * CK);
  const down = new THREE.Vector3(0, -1, 0);
  limbIK(L.hL, pt(-.3 * CK, wall - .08 * CK - lift("hL"), yH("hL")), down.clone().add(Rt.clone().multiplyScalar(-.9)).add(F.clone().multiplyScalar(-.4)), LIMB.w);
  limbIK(L.hR, pt(.3 * CK, wall - .08 * CK - lift("hR"), yH("hR")), down.clone().add(Rt.clone().multiplyScalar(.9)).add(F.clone().multiplyScalar(-.4)), LIMB.w);
  limbIK(L.fL, pt(-.2 * CK, wall - .12 * CK - lift("fL"), yF("fL")), F.clone().add(Rt.clone().multiplyScalar(-.35)), LIMB.w);
  limbIK(L.fR, pt(.2 * CK, wall - .12 * CK - lift("fR"), yF("fR")), F.clone().add(Rt.clone().multiplyScalar(.35)), LIMB.w);
}
/* ---------- Skateboard (`SK`; richiesta di Pietro: muoversi a terra in skate) ----------
   Tasto `#bSk` (K) a piedi: sali e scendi. Levetta = spinta e curva, tutta indietro = frena, Corri = spinta più forte, Salta = ollie, Salta in volo = kickflip.
   Lasciando la levetta si continua a rotolare. In salita sui ponti si rallenta, in discesa si prende velocità (`grad`). Si scende da soli in acqua, arrampicandosi,
   a bordo e negli interni (`skNo`). Il personaggio sta di lato sulla tavola: posa fatta con l'IK di gambe e braccia (`skPose`), il piede dietro scende a spingere.
   Velocità di gioco: 32 km/h, 45 con Corri, 58 al massimo in discesa. */
const SK = { on: false, w: 0, g: null, fl: null, dy: 0, pt: 9, since: 9, yaw: 0, pitch: 0, grad: 0, flip: 0, air: false, drop: 1, ank: .09, V: 9, VB: 12.5, VX: 16 };
const skNo = () => NOST || !playing || CRO.on || SKY.on || S.boat || S.car || S.pass || S.swim || S.cl || VITA.ko || HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in;
function skModel(){
  const G = new THREE.Group(), F = new THREE.Group(), add = (geo, c, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: c })); m.position.set(x, y, z); F.add(m); return m; };
  // tavola: punta e coda rialzate, bordi in legno, nastro nero sopra e grafica sotto. y 0 = terra, piano a 0,10 m
  const NZ = 22, NX = 6, HL = .41, HW = .105, top = [], yAt = z => .1 + Math.max(0, Math.abs(z) - .27) * .42 , wAt = z => { const e = Math.max(0, Math.abs(z) - (HL - HW)) / HW; return HW * Math.sqrt(Math.max(.02, 1 - e * e)); };
  const skin = (off, up, mat, uv) => { const P = [], U = [], I = []; for (let i = 0; i <= NZ; i++){ const z = -HL + 2 * HL * i / NZ, w = wAt(z); for (let j = 0; j <= NX; j++){ const x = w * (2 * j / NX - 1); P.push(x, yAt(z) + off + .006 * (x / HW) ** 2, z); U.push(i / NZ, .5 + x / HW / 2); } }
    for (let i = 0; i < NZ; i++) for (let j = 0; j < NX; j++){ const a = i * (NX + 1) + j, b = a + NX + 1; up ? I.push(a, b, a + 1, a + 1, b, b + 1) : I.push(a, a + 1, b, a + 1, b + 1, b); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); F.add(new THREE.Mesh(g, mat)); };
  const cv = document.createElement("canvas"); cv.width = 512; cv.height = 128; const c = cv.getContext("2d"); const gr = c.createLinearGradient(0, 0, 512, 0); gr.addColorStop(0, "#7d1420"); gr.addColorStop(.5, "#d8452a"); gr.addColorStop(1, "#f2a72c"); c.fillStyle = gr; c.fillRect(0, 0, 512, 128);
  c.fillStyle = "rgba(255,240,205,.9)"; for (let i = 0; i < 6; i++) c.fillRect(40 + i * 80, 92 + (i % 2) * 8, 60, 4); c.font = "italic 900 74px system-ui"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#fff6df"; c.fillText("VENEZIA", 256, 54);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
  skin(.0125, true, new THREE.MeshLambertMaterial({ color: 0x1b1c1f }));  skin(0, false, new THREE.MeshLambertMaterial({ map: tx }));
  { const P = [], I = []; const ring = []; for (let i = 0; i <= NZ; i++) ring.push([wAt(-HL + 2 * HL * i / NZ), -HL + 2 * HL * i / NZ]); for (let i = NZ; i >= 0; i--) ring.push([-ring[i][0], ring[i][1]]);
    ring.forEach(([x, z]) => { const y = yAt(z) + .006 * (x / HW) ** 2; P.push(x, y, z, x, y + .0125, z); }); const n = ring.length; for (let i = 0; i < n; i++){ const a = i * 2, b = (i + 1) % n * 2; I.push(a, a + 1, b, b, a + 1, b + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.MeshLambertMaterial({ color: 0xc99a5e, side: THREE.DoubleSide }); F.add(new THREE.Mesh(g, m)); }
  for (const z of [-.205, .205]){ add(new THREE.BoxGeometry(.055, .012, .085), 0x9aa0a6, 0, .094, z); add(new THREE.BoxGeometry(.04, .035, .035), 0xb9bec4, 0, .072, z); add(new THREE.CylinderGeometry(.009, .009, .2, 8).rotateZ(Math.PI / 2), 0xc9ced3, 0, .052, z);
    for (const x of [-.085, .085]){ const w = add(new THREE.CylinderGeometry(.03, .03, .036, 14).rotateZ(Math.PI / 2), 0xf3ead2, x, .03, z); add(new THREE.CylinderGeometry(.011, .011, .04, 8).rotateZ(Math.PI / 2), 0x3a3d42, x, .03, z); } }
  F.traverse(o => { o.frustumCulled = false; }); const T = new THREE.Group(); F.position.y = -.1; T.position.y = .1; T.add(F); G.add(T); SK.fl = T; SK.g = G; man.add(G); G.visible = false; }
function skVia(){ if (SK.B) Object.values(SK.B).forEach(b => skRotW(b, 0)); SK.w = 0; SK.dy = 0; if (SK.g) SK.g.visible = false; model.rotation.order = "XYZ"; model.rotation.y = 0; model.position.z = 0; }
function skSet(on){ if (on === SK.on || (on && skNo())) return; if (on && !SK.g) skModel(); SK.on = on; $("#bSk").classList.toggle("on", on); SK.pt = SK.since = 9; SK.dy = 0; SK.flip = 0; SK.air = false; SK.grad = 0; skRoll();
  if (on){ SK.drop = 0; if (S.v > 1) S.v += 1.5; skClack(.5); } else { S.v = Math.min(S.v, rig.VJ * SPD); if (skNo()) skVia(); } if (navigator.vibrate) try{ navigator.vibrate(12); }catch(e){} }
const skBtn = $("#bSk"); skBtn.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); skSet(!SK.on); });
addEventListener("keydown", e => { if (e.code === "KeyK" && !e.repeat && !/INPUT|TEXTAREA/.test((e.target || {}).tagName || "")) skSet(!SK.on); });
// suoni: ruote sulla pietra (rumore basso + tac-tac dei giunti dei masegni) e colpo secco della tavola
function skRoll(){ const c = SND.ctx; if (!SK.on || !c || !SND.noise){ if (SK.sg) SK.sg.gain.setTargetAtTime(0, c.currentTime, .05); return; }
  if (!SK.sg){ const s = c.createBufferSource(); s.buffer = SND.noise; s.loop = true; const lp = SK.sf = c.createBiquadFilter(); lp.type = "bandpass"; lp.frequency.value = 420; lp.Q.value = .7; SK.sg = c.createGain(); SK.sg.gain.value = 0; s.connect(lp); lp.connect(SK.sg); SK.sg.connect(SND.bus || c.destination); s.start(); } }
function skClack(v, f = 900){ const out = stepFx(); if (!out || !SND.on || !SND.noise) return; const c = SND.ctx, t = c.currentTime, s = c.createBufferSource(); s.buffer = SND.noise; const b = c.createBiquadFilter(); b.type = "bandpass"; b.frequency.value = f; b.Q.value = 1.6; const g = c.createGain(); g.gain.setValueAtTime(v * 1.6, t); g.gain.exponentialRampToValueAtTime(.001, t + .06); s.connect(b); b.connect(g); g.connect(out); s.start(t, Math.random() * 1.5, .08); }
// ---- movimento: velocità e direzione (la posizione la sposta il ciclo del gioco, con gli stessi muri di quando cammini)
function skMove(dt, ix, iy, mag, running){
  const air = S.y > .02 || S.vy > 0, dir = (S.yaw + Math.atan2(ix, iy) * 180 / Math.PI + 360) % 360, d = mag >= .12 ? angDiff(S.hdg, dir) : 0;
  const tgt = mag < .12 ? 0 : (running ? SK.VB : 3 + (SK.V - 3) * Math.min(1, mag / .8)) * (1 - .3 * Math.min(1, S.folla || 0)); let v = S.v; SK.brake = false;
  if (!air){
    if (mag < .12) v -= (.9 + .012 * v * v) * dt;
    else if (Math.abs(d) > 115 && v > 2){ v -= 9 * dt; SK.brake = true; }
    else if (v < tgt) v = Math.min(tgt, v + 5.2 * (1 - .62 * v / tgt) * dt); else v = Math.max(tgt, v - 1.6 * dt);
    v -= 9.8 * SK.grad * .75 * dt; }
  S.v = Math.max(0, Math.min(SK.VX, v)); if (mag < .12 && S.v < .15) S.v = 0;
  if (mag >= .12 && !SK.brake){ const mx = (S.v < 2 ? 420 : 235 - 125 * Math.min(1, S.v / 12)) * (air ? .45 : 1) * dt; S.hdg = (S.hdg + Math.max(-mx, Math.min(mx, d * Math.min(1, dt * 9))) + 360) % 360; }
  // spinta col piede: finché si accelera, poi ogni tanto per tenere la velocità
  SK.pt += dt; SK.since += dt; if (!air && !SK.brake && tgt > 1 && SK.pt > .75 && (S.v < tgt * .9 || SK.since > 2.8)){ SK.pt = 0; SK.since = 0; }
  // pendenza sotto la tavola (ponti)
  const Z = feetZ(); let g = 0; if (!air){ const a = floorAt(gmOff(S, S.hdg, .45), Z + .1), b = floorAt(gmOff(S, (S.hdg + 180) % 360, .45), Z + .1); if (a !== undefined && b !== undefined && Math.abs(a - b) < .8) g = (a - b) / .9; } SK.grad += (g - SK.grad) * Math.min(1, dt * 7); }
function skJump(){ if (S.y <= .001){ S.vy = JUMP * .92; SK.flip = 0; SK.fT = 0; skClack(.8, 1100); return; } if (!SK.fT && S.y > .05){ SK.fT = 1e-3; } }
// ---- posa e tavola (dopo le animazioni, prima del disegno)
// l'animazione non riscrive un osso che non cambia: prima di girarlo si riparte dalla sua posa, se no la rotazione si somma a ogni fotogramma
function skRotW(b, ang){ if (!b) return; const u = b.userData; if (u.skA && b.quaternion.equals(u.skA)) b.quaternion.copy(u.skB); if (!ang){ u.skA = null; return; } u.skB = (u.skB || new THREE.Quaternion()).copy(b.quaternion); b.updateMatrixWorld(true); const q = LIMB.q.setFromAxisAngle(LIMB.v[0].set(0, 1, 0), ang); b.getWorldQuaternion(LIMB.q2); const pq = new THREE.Quaternion(); b.parent.getWorldQuaternion(pq); b.quaternion.copy(pq.invert().multiply(q.multiply(LIMB.q2))); u.skA = (u.skA || new THREE.Quaternion()).copy(b.quaternion); b.updateMatrixWorld(true); }
function skBones(){ if (SK.B) return SK.B; const f = re => { let b = null; model.traverse(o => { if (!b && o.isBone && re.test(o.name)) b = o; }); return b; }; return SK.B = { sp: f(/CC_Base_Spine02_\d*$/), nk: f(/CC_Base_NeckTwist01_\d*$/), hd: f(/CC_Base_Head_\d*$/) }; }
function skTick(dt){
  const no = skNo(); if (no !== SK.no){ SK.no = no; document.documentElement.classList.toggle("gtvSkOk", !no); } if (SK.on && no) skSet(false);
  const go = SK.on ? 1 : 0; SK.w += (go - SK.w) * Math.min(1, dt * 11); if (!SK.g) return; if (!SK.on && SK.w < .03){ if (SK.w) skVia(); return; }
  const c = SND.ctx; if (SK.sg && c){ const v = SK.on && S.y <= .02 && SND.on ? Math.min(1, S.v / 11) : 0; SK.sg.gain.setTargetAtTime(v * .16, c.currentTime, .04); SK.sf.frequency.setTargetAtTime(260 + 45 * S.v, c.currentTime, .08);
    SK.cl = (SK.cl || 0) + S.v * dt; if (v > .1 && SK.cl > .62){ SK.cl = 0; skClack(.10 + .12 * v, 700 + Math.random() * 300); } }
  const air = S.y > .02, ez = (a, b, k) => a + (b - a) * Math.min(1, dt * k); if (SK.air && !air){ skClack(1, 800); SK.sq = 1; if (S.vy === 0 && navigator.vibrate) try{ navigator.vibrate(10); }catch(e){} } SK.air = air; SK.sq = ez(SK.sq || 0, 0, 7);
  SK.drop = Math.min(1, SK.drop + dt / .18); if (SK.fT > 0){ SK.fT = Math.min(1, SK.fT + dt / .42); SK.flip = smooth(SK.fT) * Math.PI * 2; if (SK.fT >= 1 && !air){ SK.fT = 0; SK.flip = 0; } } if (!air && SK.fT){ SK.fT = 0; SK.flip = 0; }
  const push = SK.pt < .7 && !air ? SK.pt / .7 : -1, gun = !!S.gun, W = SK.w, lean = Math.max(-.3, Math.min(.3, (S.turn || 0) * S.v * .00035));
  SK.lean = ez(SK.lean || 0, lean, 7); SK.pitch = ez(SK.pitch, air ? Math.max(-.35, Math.min(.5, S.vy / JUMP * .55)) : SK.brake ? .22 : Math.atan(SK.grad), air ? 16 : 10);
  SK.yaw = ez(SK.yaw, push >= 0 ? -.45 : gun ? -.5 : SK.brake ? -1.45 : -1.12, 7); SK.dy *= Math.exp(-dt * 11); if (Math.abs(SK.dy) < .002) SK.dy = 0;
  man.position.y += SK.dy; if (blob) blob.position.y += 0;
  const G = SK.g; G.visible = !FP.on; G.position.y = S.y + (1 - SK.drop) * .5; G.rotation.set(-SK.pitch, 0, 0); SK.fl.rotation.set(0, 0, SK.flip + SK.lean * .55); SK.fl.position.y = .1 + (SK.fT > 0 ? .12 * Math.sin(Math.PI * SK.fT) : 0); if (!SK.on) G.position.y -= 0, G.visible = G.visible && W > .5;
  // corpo di lato, ginocchia piegate, peso nella curva
  const cr = .1 + .05 * Math.min(1, S.v / 10) + .16 * SK.sq + (air ? .10 : 0) + (push >= 0 ? .06 * Math.sin(Math.PI * push) : 0) + (running0() ? .03 : 0);
  model.rotation.order = "ZYX"; model.rotation.set(0, SK.yaw * W, (SK.lean * .8) * W); model.position.y = S.y + rig.lift * (1 - W) + (.1 - cr) * W; model.position.z = -.02 * W;
  const L = limbs(), Bn = skBones(); man.updateMatrixWorld(true); if (!SK.am){ const p = L.fL.h.getWorldPosition(new THREE.Vector3()); man.worldToLocal(p); SK.am = Math.max(.06, Math.min(.16, p.y - model.position.y)); }
  const A = SK.am, up = SK.fT > 0 ? .16 * Math.sin(Math.PI * SK.fT) : 0, on = (x, z) => G.localToWorld(new THREE.Vector3(x, .115 + A + up, z)), lo = (x, y, z) => man.localToWorld(new THREE.Vector3(x, y, z)), dirL = (x, y, z) => new THREE.Vector3(x, y, z).transformDirection(man.matrixWorld);
  let R = on(.03, -.20);   // piede dietro: sulla coda, oppure a terra che spinge da davanti a dietro
  if (push >= 0){ const t = push, a = t < .22 ? smooth(t / .22) : t > .74 ? 1 - smooth((t - .74) / .26) : 1, s = Math.max(0, Math.min(1, (t - .18) / .5)), q = lo(-.2, S.y + A + (t > .62 ? .16 * Math.sin(Math.PI * Math.min(1, (t - .62) / .38)) : t < .22 ? .05 : 0), .16 - .62 * s); R.lerp(q, a); }
  const kn = dirL(-1, .1, 0); limbIK(L.fL, on(.03, .19), kn.clone().add(dirL(0, 0, .55)), W); limbIK(L.fR, R, push >= 0 ? dirL(-.4, .1, 1) : kn.clone().add(dirL(0, 0, -.35)), W);
  // braccia larghe per l'equilibrio (non con un'arma in mano), testa verso dove si va
  if (!gun && rig.punch < .05){ const sw = Math.sin(performance.now() / 420) * .03, k = (push >= 0 ? .55 : .85) * W, h = model.position.y, e = dirL(0, -1, 0);
    limbIK(L.hL, lo(-.14 - SK.lean * .5, h + 1.16 + sw + (air ? .16 : 0) + SK.lean * .5, .50), e.clone().add(dirL(.4, 0, 0)), k); limbIK(L.hR, lo(-.10 + SK.lean * .5, h + 1.10 - sw + (air ? .20 : 0) - SK.lean * .5, -.52), e.clone().add(dirL(.4, 0, 0)), k); }
  const hy = -SK.yaw * W; skRotW(Bn.sp, hy * (gun ? .7 : .22)); skRotW(Bn.nk, hy * (gun ? .15 : .33)); skRotW(Bn.hd, hy * (gun ? .15 : .36)); }
const running0 = () => S.runBtn || S.keys.run;
/* ---------- gru edile vicino alla darsena: base in cemento, torre a traliccio con la scala, braccio e controbraccio percorribili ---------- */
const CRANE = { g: null, built: false };
function craneModel(MH, JL, CJ){
  const g = new THREE.Group(), Y = wm(0xf2b705), Y2 = wm(0xd99a00), GREY = wm(0x8d8d8d), DARK = wm(0x2a2a2a), CONC = wm(0xb5b0a6);
  const bar = (a, b, r, m) => { const v = new THREE.Vector3().subVectors(b, a), L = v.length(), c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 5), m);
    c.position.copy(a).addScaledVector(v, .5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.normalize()); g.add(c); };
  const V = (x, y, z) => new THREE.Vector3(x, y, z), box = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); g.add(b); return b; };
  box(4, 1, 4, 0, .5, 0, CONC);   // zavorra
  const s = .8, sec = 2, y0 = 1;
  const C4 = [[-s, -s], [s, -s], [s, s], [-s, s]];
  C4.forEach(([x, z]) => bar(V(x, y0, z), V(x, MH, z), .07, Y));
  for (let y = y0; y < MH - .01; y += sec){ for (let i = 0; i < 4; i++){ const [x1, z1] = C4[i], [x2, z2] = C4[(i + 1) % 4]; bar(V(x1, y, z1), V(x2, y, z2), .04, Y); bar(V(x1, y, z1), V(x2, Math.min(MH, y + sec), z2), .035, Y2); } }
  // scala dentro la torre (sul lato verso terra)
  for (let y = y0 + .3; y < MH; y += .35) bar(V(-.3, y, -s + .12), V(.3, y, -s + .12), .025, GREY);
  bar(V(-.3, y0, -s + .12), V(-.3, MH, -s + .12), .03, GREY); bar(V(.3, y0, -s + .12), V(.3, MH, -s + .12), .03, GREY);
  // ralla, piattaforma con grigliato e ringhiere
  box(3.6, .5, 3.6, 0, MH - .25, 0, Y2); box(3.6, .06, 3.6, 0, MH + .03, 0, GREY);
  // cabina del gruista
  const cab = box(1.7, 2, 1.9, -1.6, MH + 1.1, 1.2, Y); const gl = box(1.72, .9, 1.4, -1.6, MH + 1.5, 1.35, wm(0x8fb8c8)); gl.position.x -= .01;
  // punta della torre (cuspide)
  [[-.6, -.6], [.6, -.6], [.6, .6], [-.6, .6]].forEach(([x, z]) => bar(V(x, MH, z), V(0, MH + 6, 0), .06, Y));
  // braccio verso il largo (+z): due correnti in basso con il grigliato e uno in alto, diagonali ogni 2 m
  const w = .6, jh = 1.4, z0 = 1.8;
  bar(V(-w, MH, z0), V(-w, MH, z0 + JL), .05, Y); bar(V(w, MH, z0), V(w, MH, z0 + JL), .05, Y); bar(V(0, MH + jh, z0), V(0, MH + .3, z0 + JL), .05, Y);
  for (let z = z0; z < z0 + JL - .01; z += 2){ const yt = MH + jh - (jh - .3) * (z - z0) / JL, yt2 = MH + jh - (jh - .3) * (z + 2 - z0) / JL;
    bar(V(-w, MH, z), V(w, MH, z), .03, Y2); bar(V(-w, MH, z), V(0, yt2, Math.min(z0 + JL, z + 2)), .03, Y2); bar(V(w, MH, z), V(0, yt2, Math.min(z0 + JL, z + 2)), .03, Y2);
    bar(V(-w, MH, z), V(0, yt, z), .03, Y2); bar(V(w, MH, z), V(0, yt, z), .03, Y2); }
  box(.8, .05, JL, .98, MH + .03, z0 + JL / 2, GREY);   // passerella di lato al braccio, con la ringhiera
  bar(V(1.38, MH + 1, z0), V(1.38, MH + 1, z0 + JL), .025, Y2); for (let z = z0; z <= z0 + JL; z += 2) bar(V(1.38, MH, z), V(1.38, MH + 1, z), .025, Y2);
  // controbraccio con i blocchi di contrappeso
  bar(V(-1, MH, -z0), V(-1, MH, -z0 - CJ), .06, Y); bar(V(1, MH, -z0), V(1, MH, -z0 - CJ), .06, Y);
  box(2.1, .05, CJ, 0, MH + .03, -z0 - CJ / 2, GREY);
  for (let i = 0; i < 4; i++) box(2.2, 1.1, .7, 0, MH - .5, -z0 - CJ + .5 + i * .75, CONC);
  // tiranti dalla cuspide
  bar(V(0, MH + 6, 0), V(0, MH + .6, z0 + JL * .7), .02, DARK); bar(V(0, MH + 6, 0), V(0, MH + .3, -z0 - CJ + .4), .02, DARK);
  // carrello, fune e gancio
  box(1, .35, 1, 0, MH - .2, z0 + JL * .55, DARK); bar(V(0, MH - .3, z0 + JL * .55), V(0, MH * .4, z0 + JL * .55), .015, DARK);
  box(.5, .6, .3, 0, MH * .4 - .3, z0 + JL * .55, wm(0xd23a2a));
  return g;
}
function craneBuild(){
  if (CRANE.built || !DARS) return; CRANE.built = true;
  const land = (DARS.out + 180) % 360, along = (DARS.out + 90) % 360;
  const clear = q => { for (let r = 0; r <= 3.2; r += 1.6) for (let a = 0; a < 360; a += 45){ const p = r ? gmOff(q, a, r) : q, b = bits(p); if (b === null || (b & 3)) return false; } return true; };
  let spot = null;
  for (let r = 14; r <= 80 && !spot; r += 3) for (const l of [-34, 34, -42, 42, -26, 26, -50, 50]){ const q = gmOff(gmOff(DARS, land, r), along, l); if (clear(q)){ spot = q; break; } }
  if (!spot){ CRANE.built = false; return; }
  const MH = 28, JL = 26, CJ = 9, out = DARS.out;
  const g = bake(craneModel(MH, JL, CJ)); g.rotation.y = Math.atan2(Math.sin(out * Math.PI / 180), -Math.cos(out * Math.PI / 180)); scene.add(g);
  CRANE.g = g; CRANE.lat = spot.lat; CRANE.lng = spot.lng;
  const at = d => gmOff(spot, out, d);
  SLABS.push({ ...at(0), out, hl: 2, hw: 2, bot: -1, top: 1 },
    { ...at(0), out, hl: .85, hw: .85, bot: 1, top: MH, climb: "ladder" },
    { ...at(0), out, hl: 1.8, hw: 1.8, bot: MH - .5, top: MH },
    { ...gmOff(at(1.8 + JL / 2), (out + 270) % 360, .98), out, hl: JL / 2, hw: .42, bot: MH - .4, top: MH },
    { ...at(-1.8 - CJ / 2), out, hl: CJ / 2, hw: 1.05, bot: MH - 1.1, top: MH });
}
function craneTick(){ if (!CRANE.g) return; const k = gmM(S.lat), e = (CRANE.lng - S.lng) * k.x, n = (CRANE.lat - S.lat) * k.y; CRANE.g.position.set(e, 0, -n); CRANE.g.visible = Math.hypot(e, n) < 900; }

function inRect(P, p){ if (Math.abs(p.lat - P.lat) * 111320 > P.hl + P.hw + .5) return false;   // lontano: niente seni e coseni
  const k = gmM(p.lat), e = (p.lng - P.lng) * k.x, n = (p.lat - P.lat) * k.y, r = P.out * Math.PI / 180;
  return Math.abs(e * Math.sin(r) + n * Math.cos(r)) <= P.hl && Math.abs(e * Math.cos(r) - n * Math.sin(r)) <= P.hw; }
function onPier(p){ if (!PIERS.length) return null; const k = gmM(p.lat);
  for (const P of PIERS){ const e = (p.lng - P.lng) * k.x, n = (p.lat - P.lat) * k.y, r = P.out * Math.PI / 180, u = e * Math.sin(r) + n * Math.cos(r), w = e * Math.cos(r) - n * Math.sin(r);
    if (Math.abs(u) <= P.hl && Math.abs(w) <= P.hw) return P; } return null; }
/* Lavoratore che disegna le tessere delle collisioni (OffscreenCanvas) e archivio delle tessere fatte sul telefono (IndexedDB, compresse, 30 giorni) */
const TW = (() => {
  const code = `onmessage = e => { const { k, x, y, S, Z, w, b, l } = e.data, n = 1 << Z;
    const c = new OffscreenCanvas(S, S), g = c.getContext("2d", { willReadFrequently: true });
    const px = lng => ((lng + 180) / 360 * n - x) * S, py = lat => { const r = lat * Math.PI / 180; return ((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n - y) * S; };
    const fill = (L, col) => { g.fillStyle = col; L.forEach(geo => { const P = geo.type === "Polygon" ? [geo.coordinates] : geo.type === "MultiPolygon" ? geo.coordinates : [];
      P.forEach(rings => { g.beginPath(); rings.forEach(R => R.forEach(([lo, la], i) => i ? g.lineTo(px(lo), py(la)) : g.moveTo(px(lo), py(la)))); g.fill("evenodd"); }); }); };
    g.globalCompositeOperation = "lighter"; fill(w, "#ff0000"); fill(b, "#00ff00"); g.strokeStyle = "#0000ff"; g.lineCap = "round";
    l.forEach(([geo, bn]) => { g.lineWidth = bn === "bridge" ? 3 : 2; const L = geo.type === "LineString" ? [geo.coordinates] : geo.type === "MultiLineString" ? geo.coordinates : [];
      L.forEach(q => { g.beginPath(); q.forEach(([lo, la], i) => i ? g.lineTo(px(lo), py(la)) : g.moveTo(px(lo), py(la))); g.stroke(); }); });
    const D = g.getImageData(0, 0, S, S).data, m = new Uint8Array(S * S);
    for (let i = 0, j = 0; i < m.length; i++, j += 4) m[i] = (D[j] > 110 ? 1 : 0) | (D[j + 1] > 110 ? 2 : 0) | (D[j + 2] > 110 ? 4 : 0);
    postMessage({ k, m }, [m.buffer]); };`;
  let W = null; try{ if (typeof OffscreenCanvas !== "undefined") W = new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" }))); }catch(e){ W = null; }
  if (W) W.onmessage = e => { const { k, m } = e.data; GMT.set(k, m); GMISS.delete(k); TC.put(k, m); RLAST = null; };
  const geoOf = f => ({ type: f.geometry.type, coordinates: f.geometry.coordinates });
  return { send(k, t){
    const msg = { k, x: t.x, y: t.y, S: GMT_S, Z: GMT_Z, w: t.w, b: t.b, l: t.l };
    if (W) try{ W.postMessage(msg); return; }catch(e){}
    // senza lavoratore (browser vecchi): si disegna qui come prima
    const c = document.createElement("canvas"); c.width = c.height = GMT_S; const g = c.getContext("2d", { willReadFrequently: true }), n = 1 << GMT_Z;
    const px = lng => ((lng + 180) / 360 * n - t.x) * GMT_S, py = lat => { const r = lat * Math.PI / 180; return ((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n - t.y) * GMT_S; };
    const fill = (L, col) => { g.fillStyle = col; L.forEach(geo => { const P = geo.type === "Polygon" ? [geo.coordinates] : geo.type === "MultiPolygon" ? geo.coordinates : [];
      P.forEach(rings => { g.beginPath(); rings.forEach(R => R.forEach(([lo, la], i) => i ? g.lineTo(px(lo), py(la)) : g.moveTo(px(lo), py(la)))); g.fill("evenodd"); }); }); };
    g.globalCompositeOperation = "lighter"; fill(t.w, "#ff0000"); fill(t.b, "#00ff00"); g.strokeStyle = "#0000ff"; g.lineCap = "round";
    t.l.forEach(([geo, bn]) => { g.lineWidth = bn === "bridge" ? 3 : 2; const L = geo.type === "LineString" ? [geo.coordinates] : geo.type === "MultiLineString" ? geo.coordinates : [];
      L.forEach(q => { g.beginPath(); q.forEach(([lo, la], i) => i ? g.lineTo(px(lo), py(la)) : g.moveTo(px(lo), py(la))); g.stroke(); }); });
    const D = g.getImageData(0, 0, GMT_S, GMT_S).data, m = new Uint8Array(GMT_S * GMT_S);
    for (let i = 0, j = 0; i < m.length; i++, j += 4) m[i] = (D[j] > 110 ? 1 : 0) | (D[j + 1] > 110 ? 2 : 0) | (D[j + 2] > 110 ? 4 : 0);
    GMT.set(k, m); GMISS.delete(k); TC.put(k, m); c.width = c.height = 1; }, geoOf };
})();
const TC = (() => {
  const V = "v1", MAXAGE = 30 * 864e5; let dbp = null; const checked = new Set();
  const db = () => dbp || (dbp = new Promise(ok => { try{ const r = indexedDB.open("gtv-tessere", 1); r.onupgradeneeded = () => r.result.createObjectStore("t"); r.onsuccess = () => ok(r.result); r.onerror = () => ok(null); }catch(e){ ok(null); } }));
  const gz = async u => new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer());
  const gunz = async u => new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  return { checked,
    async get(k){ try{ const d = await db(); if (!d) return null; const v = await new Promise(ok => { const q = d.transaction("t").objectStore("t").get(k + "@" + V); q.onsuccess = () => ok(q.result || null); q.onerror = () => ok(null); });
      if (!v || Date.now() - v.t > MAXAGE) return null; const m = await gunz(v.z); return m.length === GMT_S * GMT_S ? m : null; }catch(e){ return null; } },
    async put(k, m){ try{ const d = await db(); if (!d) return; const z = await gz(m); d.transaction("t", "readwrite").objectStore("t").put({ t: Date.now(), z }, k + "@" + V); }catch(e){} } };
})();
function tilesBuild(){ const _t0 = performance.now(); try{ return tilesBuild_(); }finally{ const ms = performance.now() - _t0; slowNote("gioco:tilesBuild", ms); } }
function tilesBuild_(){
  const need = new Set(); const add = q => { const t = tileOf(q.lat, q.lng); need.add(t.tx + "/" + t.ty); };
  add(S); [0, 90, 180, 270].forEach(a => add(gmOff(S, a, 300)));
  const now = performance.now();
  // in barca si prepara più lontano davanti
  if (S.boat) [0, 40, -40].forEach(a => add(gmOff(S, (S.hdg + a + 360) % 360, 600)));   // in barca solo davanti (a piedi bastano 300 m)
  // memoria: si tengono tutte le tessere che servono adesso (a piedi ~4, in barca fino a ~12) più qualcuna; mai scartare una che serve,
  // se no si ricostruisce subito e si entra in un giro continuo (era il rallentamento a 2 fps in barca)
  if (GMT.size > Math.max(10, need.size + 3)){ const me = tileOf(S.lat, S.lng);
    [...GMT.keys()].filter(k => !need.has(k)).map(k => { const [x, y] = k.split("/").map(Number); return [k, Math.abs(x - me.tx) + Math.abs(y - me.ty)]; })
      .sort((a, b) => b[1] - a[1]).slice(0, GMT.size - Math.max(10, need.size + 3)).forEach(([k]) => { GMT.delete(k); TC.checked.delete(k); }); }
  let want = new Set([...need].filter(k => !GMT.has(k) && !(GMISS.get(k)?.t > now)));
  // prima si guarda se la tessera è già salvata sul telefono
  want.forEach(k => { if (TC.checked.has(k)) return; TC.checked.add(k); GMISS.set(k, { n: 0, t: now + 5000 }); TC.get(k).then(m => { if (m) { GMT.set(k, m); GMISS.delete(k); } else GMISS.delete(k); }); });
  want = new Set([...want].filter(k => !(GMISS.get(k)?.t > now)));
  if (!want.size || !map.getSource("openmaptiles")) return;
  const T = new Map(), get = f => { const v = f._vectorTileFeature || {}, z = f._z ?? v._z, x = f._x ?? v._x, y = f._y ?? v._y;
    if (z !== GMT_Z || x === undefined) return null; const k = x + "/" + y; if (!want.has(k)) return null; let t = T.get(k); if (!t){ t = { x, y, w: [], b: [], l: [] }; T.set(k, t); } return t; };
  try{ map.querySourceFeatures("openmaptiles", { sourceLayer: "water" }).forEach(f => { const t = get(f); if (t) t.w.push(TW.geoOf(f)); }); }catch(e){}
  try{ map.querySourceFeatures("openmaptiles", { sourceLayer: "building" }).forEach(f => { const t = get(f); if (t) t.b.push(TW.geoOf(f)); }); }catch(e){}
  try{ map.querySourceFeatures("openmaptiles", { sourceLayer: "transportation" }).forEach(f => { const bn = f.properties && f.properties.brunnel; if (bn !== "bridge" && bn !== "tunnel") return; const t = get(f); if (t) t.l.push([TW.geoOf(f), bn]); }); }catch(e){}
  // tessere non trovate (non ancora caricate o tutta laguna): si riprova con attesa crescente, non ogni 0,7 s
  want.forEach(k => { const t = T.get(k); if (t && (t.w.length || t.b.length)) return; const o = GMISS.get(k) || { n: 0 }; o.n++; o.t = now + Math.min(30000, 1500 * 2 ** o.n); GMISS.set(k, o); });
  let done = 0;
  T.forEach((t, k) => {
    if (!t.w.length && !t.b.length) return;
    // il disegno della tessera (1536 × 1536) lo fa un lavoratore a parte: il gioco non si ferma
    GMISS.set(k, { n: 0, t: now + 8000 }); TW.send(k, t);
  });

}
setInterval(() => { if (styled) tilesBuild();
  // case e altezze attorno: a piedi ogni 40 m, in barca ogni 60 m e al massimo ogni 1,2 s (prima in barca non si rileggevano e le case nuove non comparivano)
  const bD = S.boat ? 60 : 40;
  if (DU){ if (styled && !BLD.list.length && bits(DU.F) !== null) bldScan(); }   // duello: gli stessi edifici, letti una volta sola attorno al centro del campo, a ogni livello di qualità
  else if (styled && (!S.boat || performance.now() - BLD.t > 1200) && (!BLD.O || Math.abs((S.lat - BLD.O.lat) * 111320) > bD || Math.abs((S.lng - BLD.O.lng) * BLD.k.x) > bD || (!BLD.list.length && performance.now() - BLD.t > 3000))) bldScan();
  if (S.moored && !CRANE.built && !NOST) craneBuild();
  if (S.placed && (typeof BRIC !== "undefined") && BRIC.length && (BRI.n !== BRIC.length || Math.abs((S.lat - BRI.lat) * 111320) > 40 || Math.abs((S.lng - BRI.lng) * 78000) > 40)){ const t0 = performance.now(); briRefresh(); slowNote("gioco:bricole", performance.now() - t0); } if (!S.placed && bits(S) !== null && (!BR.on || BR.ready)){ S.placed = true; if (!walkable(S) && !BR.on && !CRO.on) unstick(); }
  if (S.placed && !DOCK_A) DOCK_A = { lat: S.lat, lng: S.lng };
  if (S.placed && !S.moored){ try{ S.moored = moorBoats() !== false; }catch(e){ S.moored = true; console.warn(e); }
    if (S.moored && !NOST){ try{ ownedRestore(); }catch(e){ console.warn(e); } let ld = false; try{ ld = loadGame(); }catch(e){ console.warn(e); } if (!ld){ INV.engs.forEach(E => { if (E.on && E.on[0] !== "h") E.on = null; }); INV.lifts.forEach(L => { if (L.on && L.on[0] !== "h") L.on = null; }); LIFT_V++; invSave();   /* partita nuova: le barche della darsena tornano al posto col loro motore, i motori comprati montati lì tornano in magazzino */ let dars = false; try{ dars = sessionStorage.getItem("gtv_dars") === "1"; sessionStorage.removeItem("gtv_dars"); }catch(_){} } invLevel(); lvShow(); if (S.wp) setTimeout(routeTo, 1200); } } }, 700);
function unstick(){ for (let r = 1.5; r <= 80; r += 1.5) for (let a = 0; a < 360; a += Math.max(10, 90 / r)){ const q = gmOff(S, a, r); if (bits(q) !== null && walkable(q)){ S.lat = q.lat; S.lng = q.lng; return; } } }

/* ---------- comandi ---------- */
const pad = $("#pad"), stick = $("#stick"), knob = $("#stick i");
const T = { move: null, look: null, pinch: null };
const P = new Map();
pad.addEventListener("pointerdown", e => {
  try{ pad.setPointerCapture(e.pointerId); }catch(_){} P.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (e.pointerType !== "mouse" && e.clientX < innerWidth * .45 && !T.move){ T.move = { id: e.pointerId, x: e.clientX, y: e.clientY }; stick.style.left = e.clientX + "px"; stick.style.top = e.clientY + "px"; stick.style.display = "block"; knob.style.transform = ""; }
  else if (!T.look){ T.look = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t0: performance.now() };
    if (e.pointerType === "mouse" && e.button === 2 && FP.on && S.gun) GUN.adsOn = true; }
  else if (S.gun && !T.fire && T.look.id !== e.pointerId && e.clientX > innerWidth * .45){ T.fire = { id: e.pointerId }; tapAction(); }   // secondo dito: spara mentre l'altro mira
  if (T.move && T.move.id === e.pointerId){ T.move.x0 = e.clientX; T.move.y0 = e.clientY; T.move.t0 = performance.now(); T.move.far = false; }
});
pad.addEventListener("pointermove", e => {
  const p = P.get(e.pointerId); if (!p) return; p.x = e.clientX; p.y = e.clientY;
  if (T.move && T.move.id === e.pointerId){
    let dx = e.clientX - T.move.x, dy = e.clientY - T.move.y; const d = Math.hypot(dx, dy), R = 42;
    if (d > R){ dx *= R / d; dy *= R / d; }
    knob.style.transform = `translate(${dx}px,${dy}px)`; S.jx = dx / R; S.jy = -dy / R; if (d > 12) T.move.far = true;
  } else if (T.look && T.look.id === e.pointerId){
    const k = (e.pointerType === "mouse" ? .22 : .32) * (FP.on ? Math.max(.12, FP.fov / 60) : 1);
    S.yaw = (S.yaw + (e.clientX - T.look.x) * k + 360) % 360;
    if (!FP.on){ if (S.boat || S.car || S.pass || HOUSE.in || BIA.in || SHIP.in || PON.in) S.pitch = Math.max(52, Math.min(S.drv ? 110 : 82, S.pitch - (e.clientY - T.look.y) * .12)); else S.tpA = Math.max(-34, Math.min(20, (S.tpA ?? -2) - (e.clientY - T.look.y) * .12)); }
    else FP.aim = Math.max(-28, Math.min(22, FP.aim - (e.clientY - T.look.y) * .12 * Math.max(.12, FP.fov / 60)));
    T.look.x = e.clientX; T.look.y = e.clientY; S.camT = performance.now();
  }
});
const up = e => { P.delete(e.pointerId); const tap = e.type === "pointerup"; if (T.fire && T.fire.id === e.pointerId) T.fire = null;
  if (T.move && T.move.id === e.pointerId){ const M = T.move; T.move = null; S.jx = S.jy = 0; stick.style.display = "none"; if (tap && !M.far && performance.now() - M.t0 < 350) tapAction(e); }
  if (T.look && T.look.id === e.pointerId){ const L = T.look; T.look = null; if (e.pointerType === "mouse" && e.button === 2){ GUN.adsOn = false; return; }
    if (tap && !L.fire && Math.hypot(e.clientX - L.x0, e.clientY - L.y0) < 12 && performance.now() - L.t0 < 350) tapAction(e); } };
pad.addEventListener("pointerup", up); pad.addEventListener("pointercancel", up);
pad.addEventListener("wheel", e => { e.preventDefault(); if (document.documentElement.classList.contains("gtvScope")){ snipeZoom(SNIPE.zoom * (e.deltaY < 0 ? 1.12 : 1 / 1.12)); return; } S.zoom = Math.max(19.5, Math.min(21.5, S.zoom - e.deltaY * .002)); }, { passive: false });
pad.addEventListener("contextmenu", e => e.preventDefault());

const bRun = $("#bRun");
const runOn = on => { S.runBtn = on; bRun.classList.toggle("on", on); };
bRun.addEventListener("pointerdown", e => { e.preventDefault(); bRun.setPointerCapture(e.pointerId); runOn(true); });
["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => bRun.addEventListener(ev, () => runOn(false)));
const jump = () => { if (S.cl){ if (S.cl.st === "hang" || S.cl.st === "ladder" || S.cl.st === "climb") clDrop(); return; }
  if (DU && DU.fermo) return; if (SK.on){ skJump(); S.grabT = performance.now() + 700; return; } if (S.y <= 0.001 && playing && !S.boat && !S.swim){ S.vy = JUMP; S.grabT = performance.now() + 1100; if (navigator.vibrate) try{ navigator.vibrate(12); }catch(e){} } };
$("#bJump").addEventListener("pointerdown", e => { e.preventDefault(); jump(); });
const punchNow = () => { if (playing && rig && !(DU && (DU.fermo || rig.punchT < 1)) && S.y <= 0 && !S.cl){ rig.dancing = false; rig.doPunch(); setTimeout(npcPunch, 260); } };
$("#bPunch").addEventListener("pointerdown", e => { e.preventDefault(); if (FP.on) S.hdg = S.yaw; punchNow(); });
$("#bShoot").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); shoot(); });
addEventListener("keydown", e => { if (e.code === "KeyX") GUN.keyF = true; if (e.code === "KeyX" || e.code === "Enter" && FP.on) shoot(); if (e.code === "KeyR" && !S.boat) gunReload(); if (e.code === "KeyZ" && S.gun) aimToggle(); });
addEventListener("mousedown", e => { if (FP.on && S.gun && e.button === 2 && e.target && e.target.tagName === "CANVAS"){ GUN.adsOn = true; e.preventDefault(); } });
addEventListener("mouseup", e => { if (e.button === 2) GUN.adsOn = false; });
addEventListener("keyup", e => { if (e.code === "KeyX") GUN.keyF = false; });
addEventListener("contextmenu", e => { if (FP.on && e.target && e.target.tagName === "CANVAS") e.preventDefault(); });
$("#bReload").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); gunReload(); });
$("#bAds").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); aimToggle(); });
/* Mira (al posto del vecchio tasto visuale): dalla terza persona passa in prima persona e mira; di nuovo = torna alla visuale alle spalle */
function aimToggle(){ if (!S.gun || ARM().melee || S.boat || S.car || S.cl || S.pass) return; const fi = VIEWS.findIndex(v => v.fp);
  if (!snipOn() && !FP.on){ GUN.adsOn = !GUN.adsOn; return; }   // pistola: mira dalla spalla, la visuale resta quella alle spalle
  if (!FP.on){ S.aimPrev = S.view; S.view = fi; S.zoom = VIEWS[0].z; S.pitch = VIEWS[0].p; GUN.adsOn = true; return; }
  if (GUN.adsOn){ GUN.adsOn = false; const p = S.aimPrev != null && VIEWS[S.aimPrev] && !VIEWS[S.aimPrev].fp ? S.aimPrev : 0; S.view = p; S.zoom = VIEWS[p].z; S.pitch = VIEWS[p].p; S.aimPrev = null; }
  else GUN.adsOn = true; }
document.querySelectorAll("#wbar .ws").forEach(b => b.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); wslot(b.dataset.w); }));
$("#bWpn").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); wpnSet(S.wpn === "cecchino" ? "pistola" : "cecchino"); });
window.addEventListener("blur", () => { GUN.keyF = false; });
$("#snIn").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); snipeZoom(SNIPE.zoom + .5); });
$("#snOut").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); snipeZoom(SNIPE.zoom - .5); });
{ const tr = $("#snTrack"); const set = e => { const r = tr.getBoundingClientRect(), u = 1 - Math.max(0, Math.min(1, (e.clientY - r.top) / r.height)); snipeZoom(SNIPE.Z0 + u * (SNIPE.Z1 - SNIPE.Z0)); };
  tr.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); try{ tr.setPointerCapture(e.pointerId); }catch(_){} tr.dragging = true; set(e); });
  tr.addEventListener("pointermove", e => { if (tr.dragging){ e.stopPropagation(); set(e); } });
  ["pointerup", "pointercancel"].forEach(ev => tr.addEventListener(ev, () => tr.dragging = false));
  $("#snZ").addEventListener("pointerdown", e => e.stopPropagation()); }
addEventListener("mousedown", e => { if (FP.on && e.button === 0 && e.target && e.target.tagName === "CANVAS") shoot(); });
addEventListener("keydown", e => { if (e.target && e.target.tagName === "INPUT") e.stopImmediatePropagation(); }, true);
addEventListener("keyup", e => { if (e.target && e.target.tagName === "INPUT") e.stopImmediatePropagation(); }, true);
addEventListener("keydown", e => { if (e.code === "KeyF") punchNow(); });
S.bview = store.get("ln_gtv_bview2", 0); $("#camB").classList.toggle("on", !!S.bview);   // in barca e in macchina: 0 = vicina come GTA, 1 = più lontana
$("#camB").addEventListener("click", () => { S.bview = S.bview ? 0 : 1; store.set("ln_gtv_bview2", S.bview); $("#camB").classList.toggle("on", !!S.bview); hint(S.bview ? "Visuale lontana" : "Visuale da vicino", 1600); });
$("#sirB").addEventListener("click", e => { e.stopPropagation(); sirSet(!SIR.on); });
addEventListener("keydown", e => { if (e.code === "KeyN" && sirBoat(S.boat)) sirSet(!SIR.on); });
$("#cam").addEventListener("click", () => { S.view = (S.view + 1) % VIEWS.length; const V = VIEWS[S.view].fp ? VIEWS[0] : VIEWS[S.view]; S.zoom = V.z; S.pitch = V.p; store.set("ln_gtv_view3", S.view);
  if (VIEWS[S.view].fp) hint(S.gun ? "Prima persona · trascina per mirare, tocca lo schermo per sparare" : "Prima persona · prendi la pistola a un vigile per sparare", 2400); });
$("#bInfo").addEventListener("click", e => { e.stopPropagation(); $("#info").style.display = "flex"; });
$("#bExit").addEventListener("click", () => { try{ saveGame(); }catch(e){} });
const audLab = () => { const b = $("#bAud"); b.classList.toggle("off", !SND.on); b.setAttribute("aria-label", SND.on ? "Suoni accesi: tocca per spegnere" : "Suoni spenti: tocca per accendere");
  b.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 9h4l5-4v14l-5-4H4z"/>' + (SND.on ? '<path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/>' : '<path d="M17 9l5 6M22 9l-5 6"/>') + '</svg>'; };
$("#bAud").addEventListener("click", e => { e.stopPropagation(); SND.on = !SND.on; store.set("ln_gtv_audio", SND.on); SND.mute(!SND.on); audLab(); });
setTimeout(audLab, 0);
$("#bMag").addEventListener("click", e => { e.stopPropagation(); try{ closeBig(); }catch(_){} magOpen(); });
$("#bMis") && $("#bMis").addEventListener("click", e => { e.stopPropagation(); try{ closeBig(); }catch(_){} if (MIS.done.rimozione) hint("Missione «La rimozione» già completata", 2200); else if (MIS.on) hint("Missione in corso", 1600); else { MIS.offered = false; misOffer(); } });
$("#rescPunch").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); rescPunch(); });
$("#rescSkip").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); rescSkip(); });
$("#misGo").addEventListener("click", e => { e.stopPropagation(); misStart(); });
$("#misNo").addEventListener("click", e => { e.stopPropagation(); $("#misCard").style.display = "none"; hint("La missione è nella mappa grande: MISSIONE", 2400); });
// DARSENA: ti porta subito sul pontile centrale della darsena (senza uscire dal gioco); tenendo premuto compare anche «Casa»
function tpGo(to){
  if (MIS.on){ hint("Non durante la missione", 1800); return; } if (S.pass || RESC.st){ hint("Non mentre ti portano in barca", 1800); return; }
  try{ closeBig(); }catch(_){} S.cruise = null; croLeave();
  if (S.car){ S.car.v = 0; try{ carExit(); }catch(e){ console.warn(e); } }
  if (S.boat){ S.boat.v = 0; try{ boardToggle(); }catch(e){ console.warn(e); } }
  if (HOUSE.in) try{ houseExit(); }catch(e){} if (BIA.in) try{ biaExit(); }catch(e){} if (SHIP.in) try{ shipExit(); }catch(e){} if (PON.trip) return; if (PON.in) try{ ponExit(); }catch(e){} if (CHI.in) try{ chiExit(); }catch(e){} if (CMP.in) try{ cmpExit(); }catch(e){} if (MIC.in) try{ micExit(); }catch(e){} if (TAB.in) try{ tabExit(); }catch(e){} if (CAS.in) try{ casExit(); }catch(e){}
  S.swim = false; S.cl = null; S.fl = 0; S.y = S.vy = 0;
  if (to === "casa"){ homeStart(); saveGame(); return; }
  const P = DARS_P || { lat: START.lat, lng: START.lng, h: S.hdg };
  S.lat = P.lat; S.lng = P.lng; S.hdg = S.yaw = P.h; if (!DARS_P) try{ unstick(); }catch(e){}
  if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } WATER.lat = 1e3; WATER.tried = false; RLAST = null;
  try{ map.jumpTo({ center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw }); }catch(e){}
  hint("Sei in darsena", 1600); saveGame();
}
{ const b = $("#bNew"); let lt = null, long = false;
  const menu = document.createElement("div"); menu.id = "tpMenu"; menu.innerHTML = '<button data-to="darsena">DARSENA</button><button data-to="casa">CASA</button>'; $("#radar").appendChild(menu);
  const hideM = () => menu.classList.remove("on");
  menu.addEventListener("click", e => { e.stopPropagation(); const t = e.target.closest("button"); if (!t) return; hideM(); tpGo(t.dataset.to); });
  b.addEventListener("pointerdown", e => { long = false; clearTimeout(lt); lt = setTimeout(() => { long = true; const r = b.getBoundingClientRect(), R0 = $("#radar").getBoundingClientRect();
    menu.style.left = Math.max(8, Math.min(R0.width - 130, r.left - R0.left)) + "px"; menu.style.top = (r.bottom - R0.top + 6) + "px"; menu.classList.add("on"); try{ navigator.vibrate && navigator.vibrate(20); }catch(_){} }, 500); });
  ["pointerup", "pointercancel", "pointerleave"].forEach(ev => b.addEventListener(ev, () => clearTimeout(lt)));
  b.addEventListener("contextmenu", e => e.preventDefault());
  b.addEventListener("click", e => { e.stopPropagation(); if (long){ long = false; return; } hideM(); tpGo("darsena"); });
  $("#radar").addEventListener("pointerdown", e => { if (!menu.contains(e.target) && e.target !== b) hideM(); }); }
$("#bClose").addEventListener("click", () => { $("#info").style.display = "none"; });

const KEYMAP = { KeyW: "f", ArrowUp: "f", KeyS: "b", ArrowDown: "b", KeyA: "l", ArrowLeft: "l", KeyD: "r", ArrowRight: "r" };
addEventListener("keydown", e => { if (KEYMAP[e.code]){ S.keys[KEYMAP[e.code]] = 1; e.preventDefault(); }
  if (e.key === "Shift") S.keys.run = 1; if (e.code === "Space"){ jump(); e.preventDefault(); }
  if (e.code === "KeyQ") S.yaw = (S.yaw - 6 + 360) % 360; if (e.code === "KeyE") S.yaw = (S.yaw + 6) % 360;
});
addEventListener("keyup", e => { if (KEYMAP[e.code]) S.keys[KEYMAP[e.code]] = 0; if (e.key === "Shift") S.keys.run = 0; });
addEventListener("blur", () => { S.keys = {}; S.jx = S.jy = 0; runOn(false); });

let hintT = 0;
function hint(t, ms){ const h = $("#hint"); h.textContent = t; h.style.opacity = 1; clearTimeout(hintT); hintT = setTimeout(() => h.style.opacity = 0, ms || 2500); }

/* ---------- prima persona (terza visuale dell'occhio): occhi del personaggio, si spara con la pistola del vigile ----------
   MapLibre 4 arriva a pitch 85: telecamera a 85°, campo visivo 60° e zoom scelto così che la telecamera stia all'altezza degli occhi
   (al massimo zoom 21, oltre la mappa di base sul telefono non si disegna: su schermi bassi gli occhi stanno un po' più su).
   Il mirino sta sulla linea orizzontale degli occhi (5° sopra il centro dello schermo). Non vale in barca né arrampicandosi. */
const FP = { fov: 60, eye: 1.62, shotT: 0, aim: -4, NPC_H: 1.76 };   // aim = mira in gradi sopra (+) o sotto (−) l'orizzonte; altezza degli NPC × MAN_K
const fpActive = () => !!(VIEWS[S.view] && VIEWS[S.view].fp && !S.boat && !S.car && !S.cl);
function fpSet(on){
  if (on === FP.on) return; FP.on = on; document.documentElement.classList.toggle("gtvFP", on); if (!on){ GUN.adsOn = false; GUN.ads = 0; FP.fov = 60; }
  if (VIEWS[S.view] && VIEWS[S.view].fp){ S.zoom = VIEWS[0].z; S.pitch = VIEWS[0].p; }   // in barca o arrampicandosi la prima persona lascia la visuale normale
  try{ map.transform.fov = on ? FP.fov : 36.87; }catch(e){}
  S.chF = null; S.chMode = null;   // la telecamera alle spalle rimette il suo campo visivo (altrimenti restava 36,87° = visuale vecchia, lontana)
  if (model) model.visible = !on;
  if (on){ const tr = map.transform; FP.y0 = Math.tan(5 * Math.PI / 180) / Math.tan(FP.fov / 2 * Math.PI / 180) * .5;
    $("#xhair").style.top = (50 - FP.y0 * 100) + "%"; }
}
function fpCam(){
  const tr = map.transform, p = 85 * Math.PI / 180, lat = S.lat * Math.PI / 180;
  // a nuoto gli occhi (WL + 0,35 = −0,15 m) starebbero sotto il piano della mappa, dove MapLibre non può mettere la telecamera:
  // l'altezza negativa dava zoom NaN (schermo grigio o immagine ferma). Si tengono 0,3 m sopra il piano (0,8 m sull'acqua del gioco).
  const alt0 = S.swim ? .3 : FP.eye * MAN_K + S.fl + (S.y || 0) * MAN_K;
  // zoom del cannocchiale (e della mira) senza cambiare punto di vista: in MapLibre l'altezza della telecamera = distanza dal centro
  // (0,5·altezza schermo / tan(campo/2)) / pixel per metro × cos(inclinazione). Stringendo il campo la distanza cresce e, con lo zoom
  // fermo a 21, la telecamera saliva (a 6× ~6,6 volte più in alto: sembrava di guardare da un punto più alto). Ora lo zoom della mappa
  // sale insieme (+log2 del rapporto delle distanze), così la telecamera resta negli occhi e si stringe solo il campo, come un vero zoom.
  const Hc = map.getCanvas().clientHeight || innerHeight, C60 = Hc / 2 / Math.tan(Math.PI / 6), Cn = tr.cameraToCenterDistance || C60;
  const ppm = z => 512 * 2 ** z / (40075016.7 * Math.cos(lat)), D21 = C60 / ppm(21);
  const z0 = Math.min(S.swim ? 23.3 : 21, 21 + Math.log2(D21 / (alt0 / Math.cos(p)))), z = Math.min(24, z0 + Math.max(0, Math.log2(Cn / C60)));
  if (z > (tr.maxZoom || 22) - .01){ try{ map.setMaxZoom(24); }catch(e){} }
  const alt = Cn / ppm(z) * Math.cos(p);
  const eyeP = gmOff(S, S.yaw, .12), c = gmOff(eyeP, S.yaw, alt * Math.tan(p));
  FP.alt = alt;
  // la visuale segue la mira anche in su e in giù, col mirino sempre al centro dello schermo. MapLibre 4 non va oltre 85° di inclinazione
  // (asse 5° sotto l'orizzonte) e abbassando l'inclinazione la telecamera salirebbe (zoom massimo 21): si sposta il centro prospettico
  // (padding) finché la direzione mirata arriva al centro (con campo 60° si arriva a ~30° dall'asse: mira da −35° a +25°). Col cannocchiale
  // del cecchino si aggiunge il respiro.
  { const H = map.getCanvas().clientHeight || innerHeight, f = H / 2 / Math.tan(FP.fov / 2 * Math.PI / 180), sc = snipOn() && GUN.ads > .02;
    const th = (5 + FP.aim + (FP.rec || 0) + (sc ? SNIPE.swY : 0)) * Math.PI / 180, off = Math.max(-H / 2 + 1, Math.min(H / 2 - 1, f * Math.tan(th)));
    const y = (H / 2 + off - f * Math.tan(th)) / H; if (Math.abs(y - (FP.yS ?? -1)) > .001){ FP.yS = y; $("#xhair").style.top = (y * 100).toFixed(2) + "%"; }
    return { center: [c.lng, c.lat], bearing: sc ? (S.yaw + SNIPE.swX + 360) % 360 : S.yaw, pitch: 85, zoom: z, padding: off >= 0 ? { top: 2 * off, bottom: 0, left: 0, right: 0 } : { top: 0, bottom: -2 * off, left: 0, right: 0 } }; }
}
function shotSnd(){ const c = SND.ensure(); if (!c || !SND.on) return; const out = stepFx(), t = c.currentTime, n = Math.floor(c.sampleRate * .35);
  const b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (c.sampleRate * .045));
  const s = c.createBufferSource(); s.buffer = b; const f = c.createBiquadFilter(); f.type = "lowpass"; f.frequency.setValueAtTime(5200, t); f.frequency.exponentialRampToValueAtTime(700, t + .2);
  const g = c.createGain(); g.gain.value = .9; s.connect(f); f.connect(g); g.connect(out); s.start(t);
  const o = c.createOscillator(), og = c.createGain(); o.frequency.setValueAtTime(140, t); o.frequency.exponentialRampToValueAtTime(42, t + .18);
  og.gain.setValueAtTime(.7, t); og.gain.exponentialRampToValueAtTime(.001, t + .22); o.connect(og); og.connect(out); o.start(t); o.stop(t + .25);
  // eco tra le case
  const dl = c.createDelay(); dl.delayTime.value = .14; const eg = c.createGain(); eg.gain.value = .22; g.connect(dl); dl.connect(eg); eg.connect(out); }
/* ---------- pistola 3D e sparo «come COD» ----------
   Modello «Pistol» di loafbrr (OpenGameArt, CC0): gtvenice/pistola.glb (texture webp 512, 2,4 mila triangoli), canna lungo +x, impugnatura in basso.
   Colpo istantaneo (hitscan) dagli occhi lungo il mirino in prima persona; in terza persona dal petto con mira assistita sul più vicino davanti.
   Prima persona: pistola vera in mano in una scena a parte (VM) disegnata sopra tutto dopo clearDepth, con rinculo, carrello che arretra,
   bossolo, vampata, mira di precisione (tasto MIRA) e ricarica animata. Caricatore e riserva di ogni arma in ARMI (GUN.mag/GUN.res = quelli dell'arma in uso). */
/* ---------- Arsenale con i numeri di Fortnite (richiesta di Pietro: niente valori inventati) ----------
   Tutte in versione Rara (blu), 100 punti vita come in Fortnite. Fonti: fortnite.gg (danno, cadenza, caricatore, ricarica, testa), fortnite.weirdgloop.org
   (pompa v42.10, cecchino, lanciarazzi v42.00), note della patch 3.4 (calo con la distanza di pistola e fucile d'assalto).
   `fall` = [metri, frazione del danno], in mezzo si interpola; senza `fall` il danno non cala mai (mitragliatrice, cecchino e lanciarazzi in Fortnite sono così).
   Il coltello è il «Combat Knife» di Fortnite, che è un piccone: 20 a colpo, uno al secondo, niente testa; anche il pugno fa 20.
   Raggio dell'esplosione 3 m = quello del lanciarazzi quadruplo (300 unità, PC Gamer): per il lanciarazzi normale non è pubblicato.
   NON di Fortnite (non pubblicati): velocità del razzo `V`, apertura dei colpi `sp`, scorte trovate per terra `res0`/`more`. */
const ARMI = {
  coltello: { nome: "Coltello", un: "un coltello", dmg: 20, head: 1, rate: 1, melee: true, cap: 0, RL: 0, col: 0xd9dee3 },
  pistola: { nome: "Pistola", un: "una pistola", dmg: 26, head: 2, rate: 6.75, cap: 16, RL: 1.4, sp: 1, res0: 48, more: 32, col: 0x4fc3ff, fall: [[28, 1], [47.5, .85], [70, .75]] },
  pompa: { nome: "Fucile a pompa", un: "un fucile a pompa", dmg: 103, head: 2, rate: .7, cap: 5, RL: 4.5, sp: 6, pal: 10, min: 3, max: 185, res0: 15, more: 10, col: 0xff7a45, y: .058, z: -.69,
    fall: [[6, 1], [10, .8], [13, .6], [15, .49], [18, .35], [28.5, .14], [31, 0]] },
  mitra: { nome: "Mitragliatrice", un: "una mitragliatrice leggera", dmg: 22, head: 1.75, rate: 7, cap: 60, RL: 4, sp: 1.5, auto: true, res0: 60, more: 60, col: 0x9be15d, y: .08, z: -.7 },
  fucile: { nome: "Fucile d'assalto", un: "un fucile d'assalto", dmg: 33, head: 1.5, rate: 5.5, cap: 30, RL: 2.5, sp: .8, auto: true, res0: 90, more: 60, col: 0xc78bff, y: .09, z: -.56, fall: [[50, 1], [75, .8], [95, .66]] },
  cecchino: { nome: "Cecchino", un: "un cecchino", dmg: 110, head: 2.5, rate: .75, cap: 1, RL: 3, res0: 10, more: 5, col: 0xffb52e },
  razzi: { nome: "Lanciarazzi", un: "un lanciarazzi", dmg: 105, head: 1, rate: .75, cap: 1, RL: 3.5, sp: .3, struct: 300, R: 3, V: 35, res0: 4, more: 2, col: 0xff4d5e, y: .057, z: -.63 } };
for (const k in ARMI) Object.assign(ARMI[k], { own: false, mag: ARMI[k].cap, res: 0, hand: null });
const owns = w => w === "pistola" ? !!S.pist : w === "cecchino" ? SNIPE.own : !!(ARMI[w] && ARMI[w].own);
const curW = () => S.swim ? "pistola" : owns(S.wpn) ? S.wpn : Object.keys(ARMI).find(owns) || "pistola";   // l'arma in uso (a nuoto solo la pistola)
const ARM = () => ARMI[curW()];
const dmgAt = (A, t) => { const F = A.fall; if (!F || t <= F[0][0]) return A.dmg; for (let i = 1; i < F.length; i++) if (t < F[i][0]) return A.dmg * (F[i - 1][1] + (F[i][1] - F[i - 1][1]) * (t - F[i - 1][0]) / (F[i][0] - F[i - 1][0])); return A.dmg * F[F.length - 1][1]; };
const GUN = { glb: null, get cap(){ return ARM().cap; }, get RL(){ return ARM().RL; }, get mag(){ return ARM().mag; }, set mag(v){ ARM().mag = v; }, get res(){ return ARM().res; }, set res(v){ ARM().res = v; }, rl: 0, bloom: 0, kick: 0, slide: 0, ads: 0, adsOn: false, shotT: 0, last: 0, fx: [], hand: null, vm: null };
const VM = { scene: new THREE.Scene(), cam: new THREE.PerspectiveCamera(54, 1, .01, 20) };
VM.scene.add(new THREE.HemisphereLight(0xfff6ea, 0x40362e, 1.5)); { const l = new THREE.DirectionalLight(0xffffff, 1.6); l.position.set(-.6, 1, .5); VM.scene.add(l); }
VM.flashL = new THREE.PointLight(0xffb84a, 0, 2, 2); VM.scene.add(VM.flashL);
const gunFlashTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d");
  const g = x.createRadialGradient(64, 64, 2, 64, 64, 60); g.addColorStop(0, "rgba(255,255,230,1)"); g.addColorStop(.25, "rgba(255,200,90,.9)"); g.addColorStop(1, "rgba(255,120,20,0)");
  x.fillStyle = g; x.beginPath(); for (let i = 0; i < 16; i++){ const a = i / 16 * Math.PI * 2, r = i % 2 ? 22 : 62; x.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r); } x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const gunFlashMat = new THREE.SpriteMaterial({ map: gunFlashTex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true });
// luce della vampata nel mondo (sempre presente a intensità 0: accenderla e spegnerla ricompilerebbe i materiali)
const gunLight = new THREE.PointLight(0xffb060, 0, 9, 2); scene.add(gunLight);
const gunWFlash = new THREE.Sprite(gunFlashMat); gunWFlash.scale.setScalar(.35); gunWFlash.visible = false; gunWFlash.renderOrder = 9; scene.add(gunWFlash);
// scia del proiettile e schegge dell'impatto: un solo disegno ciascuno
const TRACER = new THREE.Mesh(new THREE.CylinderGeometry(.012, .012, 1, 5, 1, true).rotateX(Math.PI / 2).translate(0, 0, -.5),
  new THREE.MeshBasicMaterial({ color: 0xffe6a0, transparent: true, opacity: .85, blending: THREE.AdditiveBlending, depthWrite: false }));
TRACER.visible = false; TRACER.frustumCulled = false; scene.add(TRACER);
const PART_N = 160, PARTS = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: 0xffffff }), PART_N);
PARTS.setColorAt(0, new THREE.Color()); PARTS.count = 0; PARTS.frustumCulled = false; PARTS.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(PARTS);
const PART = [];   // { a: ancoraggio lat/lng, p, v, life, t, s, c }
function gunMats(root){ root.traverse(o => { if (!o.isMesh) return; const m = o.material;
  o.material = new THREE.MeshPhongMaterial({ map: m.map, normalMap: m.normalMap, color: 0xffffff, specular: 0x5a5a5a, shininess: 70 }); o.castShadow = false; }); }
new GLTFLoader().load("gtvenice/pistola.glb?v=1", g => { GUN.glb = g.scene; gunMats(GUN.glb); }, undefined, () => {});
/* le altre armi in un file solo (gtvenice/armi.glb): fucile d'assalto e pompa del Low Poly Guns Pack di Quaternius, mitragliatrice di Harrison1, RPG7 di Lucian Pavel,
   coltello di AlexanderZotov (tutti OpenGameArt, CC0). Canna verso −z, origine sull'impugnatura. */
new GLTFLoader().load("gtvenice/armi.glb?v=1", g => { const M = new Map(); g.scene.traverse(o => { if (!o.isMesh) return; const m = o.material; if (!M.has(m)) M.set(m, new THREE.MeshPhongMaterial({ map: m.map, vertexColors: !m.map, color: 0xffffff, specular: 0x4a4a4a, shininess: 45 })); o.material = M.get(m); });
  GUN.armi = g.scene; }, undefined, () => {});
function armModel(w){ if (w === "cecchino") return rifleModel(); if (w === "pistola"){ const g = new THREE.Group(), p = pistolMesh(); p.rotation.y = Math.PI; g.add(p); return g; }
  if (!GUN.armi) return null; const g = new THREE.Group(), o = GUN.armi.getObjectByName(w); if (o) g.add(o.clone());
  if (w === "razzi"){ const r = GUN.armi.getObjectByName("razzo"); if (r){ const c = r.clone(); c.name = "testata"; g.add(c); } }
  if (w === "mitra"){ // cassetta dei colpi e bipiede
    const m = new THREE.MeshPhongMaterial({ color: 0x3a3d22, shininess: 12 }), k = new THREE.MeshPhongMaterial({ color: 0x1b1c1e, shininess: 40 });
    const b = new THREE.Mesh(new THREE.BoxGeometry(.085, .13, .15), m); b.position.set(-.012, -.095, -.15); g.add(b);
    [-1, 1].forEach(s => { const l = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .24, 6), k); l.position.set(s * .045, -.04, -.45); l.rotation.z = s * .38; g.add(l); }); }
  if (ARMI[w].z){ const mz = new THREE.Object3D(); mz.name = "muzzle"; mz.position.set(0, ARMI[w].y, ARMI[w].z); g.add(mz); } return g; }
// arma nella mano destra del personaggio (come il fucile da cecchino)
function armHand(w){ const A = ARMI[w]; if (A.hand || !model) return; const R = armModel(w); if (!R) return; R.rotation.y = Math.PI; const h = npcBone(model, /CC_Base_R_Hand_?\d*$/);
  if (h){ man.updateMatrixWorld(true); const P = new THREE.Vector3(); h.getWorldPosition(P); man.worldToLocal(P); R.position.set(P.x - .02, P.y - .02, P.z + .05); man.add(R); man.updateMatrixWorld(true); h.attach(R); }
  R.visible = false; A.hand = R; }
/* l'arma punta sempre dove guarda il personaggio (la mano dà solo la posizione): in mira segue il mirino, altrimenti canna un po' in basso */
const HQ = [new THREE.Quaternion(), new THREE.Quaternion(), new THREE.Quaternion()], HX = new THREE.Vector3(1, 0, 0);
/* ---------- impugnatura vera (richiesta di Pietro): l'arma sta nel palmo e le dita si chiudono attorno ----------
   Il palmo si ricava dalle nocche (`presa`, una volta per scheletro): f = verso le dita, a = dal mignolo all'indice, n = fuori dal palmo. `IMP` = per ogni arma il punto
   dell'impugnatura nel modello, verso della canna, e quanto si piegano le dita (gradi in più rispetto alla mano aperta; le dita non hanno animazioni). */
const IMP_D = ["Index", "Mid", "Ring", "Pinky", "Thumb"];
const IMP = {
  pistola: { g: [0, -.03, -.015], z: 1, d: { Index: [16, 42, 25], Mid: [48, 82, 48], Ring: [48, 82, 44], Pinky: [46, 80, 40] }, p: [[0, 0, 22], [0, 0, 18], [0, 0, 18]], n: .17, l: .8 },
  coltello: { g: [0, 0, 0], z: -1, lama: true, d: { Index: [66, 78, 45], Mid: [70, 78, 45], Ring: [68, 76, 38], Pinky: [66, 74, 25] }, p: [[0, 0, 30], [0, 0, 30], [0, 0, 30]], n: .3, l: .92 } };
IMP.fucile = IMP.pompa = IMP.mitra = IMP.razzi = IMP.cecchino = { g: [0, -.03, 0], z: -1, d: IMP.pistola.d, p: IMP.pistola.p, n: .17, l: .8 };
IMP.sinistra = { d: { Index: [20, 44, 22], Mid: [22, 46, 24], Ring: [24, 48, 24], Pinky: [26, 48, 22] }, p: [[0, 0, 0], [0, 0, 0], [0, 0, 0]] };   // mano sinistra che avvolge la destra
const IMV = [0, 1, 2, 3, 4].map(() => new THREE.Vector3()), IMQ = [0, 1, 2].map(() => new THREE.Quaternion()), IMM = new THREE.Matrix4(), IME = new THREE.Euler();
function presa(root, lato = "R"){ const k = "imp" + lato; if (root.userData[k]) return root.userData[k]; const f = n => npcBone(root, new RegExp("CC_Base_" + lato + "_" + n + "_?\\d*$")), h = f("Hand"); if (!h) return null;
  const D = {}; for (const n of IMP_D) D[n] = [1, 2, 3].map(i => { const b = f(n + i); return b && { b, q: b.quaternion.clone() }; }); if (IMP_D.some(n => D[n].some(x => !x))) return null;
  root.updateWorldMatrix(true, true); const loc = b => h.worldToLocal(b.getWorldPosition(new THREE.Vector3())), i1 = loc(D.Index[0].b), p1 = loc(D.Pinky[0].b), m1 = loc(D.Mid[0].b), r1 = loc(D.Ring[0].b);
  const K = i1.clone().add(p1).add(m1).add(r1).multiplyScalar(.25), L = K.length(), F = K.clone().normalize(), a = i1.clone().sub(p1); a.addScaledVector(F, -a.dot(F)).normalize(); const n = new THREE.Vector3().crossVectors(F, a).multiplyScalar(lato === "R" ? 1 : -1).normalize();
  if (loc(D.Mid[2].b).sub(m1).dot(n) < 0) n.negate();   // le dita, anche aperte, piegano un po' verso il palmo
  return root.userData[k] = { h, D, L, F, a, n, key: "", s: D.Mid[1].q.z < 0 ? -1 : 1 }; }   // s: verso in cui si piegano le dita (specchiato a sinistra)
function dita(M, w){ if (!M || M.key === w) return; M.key = w; const I = IMP[w]; for (const n of IMP_D) M.D[n].forEach((x, i) => { x.b.quaternion.copy(x.q); if (!I) return;
  const g = n === "Thumb" ? I.p[i] : [0, 0, I.d[n][i] * M.s]; x.b.quaternion.multiply(IMQ[0].setFromEuler(IME.set(g[0] * Math.PI / 180, g[1] * Math.PI / 180, g[2] * Math.PI / 180))); }); }
// posizione (e, se `mira` < 1, direzione) dell'arma nella mano: coltello sempre nel pugno, pistola abbassata in linea con le dita, in mira dove guarda il mirino
function impugna(root, H, w, mira, colpo = 0){ const M = presa(root), I = IMP[w]; if (!M || !I || !H || H.parent !== M.h) return; dita(M, w);
  if (I.lama || (w === "pistola" && mira < 1)){ const [x, y, z] = IMV; if (I.lama){ z.copy(M.a).addScaledVector(M.F, .18 + 1.1 * colpo).normalize();   /* nell'affondo la lama va in avanti */ y.copy(M.F).negate(); } else { z.copy(M.F); y.copy(M.a); } z.multiplyScalar(I.z); y.addScaledVector(z, -y.dot(z)).normalize(); x.crossVectors(y, z); IMQ[1].setFromRotationMatrix(IMM.makeBasis(x, y, z)); if (I.lama) H.quaternion.copy(IMQ[1]); else H.quaternion.copy(IMQ[1].slerp(H.quaternion, mira)); }
  const G = IMV[3].set(...I.g).multiply(H.scale).applyQuaternion(H.quaternion); H.position.copy(M.F).multiplyScalar(M.L * I.l).addScaledVector(M.n, M.L * I.n).sub(G); }
// mano sinistra di appoggio: mirando con la pistola avvolge la destra da davanti (presa a due mani)
function appoggio(root, L, H, w, k){ const M = presa(root, "L"); if (!M || !L || !L.u) return; if (!H || k < .02 || w !== "pistola"){ dita(M, ""); return; } dita(M, "sinistra");
  H.updateWorldMatrix(true, false); const [b, u, rt] = IMV, Q = H.getWorldQuaternion(IMQ[0]); b.set(0, 0, IMP[w].z).applyQuaternion(Q); u.set(0, 1, 0).applyQuaternion(Q); rt.crossVectors(b, u);
  const sc = M.h.getWorldScale(new THREE.Vector3()).x, F = new THREE.Vector3(), a = new THREE.Vector3(), T = H.localToWorld(new THREE.Vector3(...IMP[w].g));
  F.copy(b).multiplyScalar(.74).addScaledVector(rt, .55).addScaledVector(u, -.38).normalize(); a.copy(u).addScaledVector(F, -u.dot(F)).normalize(); T.addScaledVector(rt, -.026 * MAN_K).addScaledVector(b, .036 * MAN_K).addScaledVector(u, -.012 * MAN_K);
  const n = new THREE.Vector3().crossVectors(F, a), W = T.addScaledVector(F, -M.L * .8 * sc).addScaledVector(n, -M.L * .3 * sc);
  limbIK(L, W, u.clone().negate().addScaledVector(rt, -.8), k);
  IMQ[1].setFromRotationMatrix(IMM.makeBasis(F, a, n)); IMQ[2].setFromRotationMatrix(IMM.makeBasis(M.F, M.a, IMV[4].crossVectors(M.F, M.a))).invert(); IMQ[1].multiply(IMQ[2]); M.h.parent.getWorldQuaternion(IMQ[2]).invert(); M.h.quaternion.slerp(IMQ[2].multiply(IMQ[1]), k); }
function handAim(dt){ if (model && (!S.gun || S.cl || S.swim || S.car)){ dita(presa(model), ""); dita(presa(model, "L"), ""); } if (!S.gun || FP.on || S.boat || S.car || !man) return; const w = curW(), H = w === "pistola" ? GUN.hand : w === "cecchino" ? SNIPE.hand : ARMI[w].hand; if (!H || !H.parent) return;
  const to = rig && rig.aiming ? (S.tpA ?? -2) : ARMI[w].melee ? -12 : -32; GUN.hp = (GUN.hp ?? to) + (to - (GUN.hp ?? to)) * Math.min(1, dt * 10); const a = GUN.hp * Math.PI / 180;
  H.parent.updateWorldMatrix(true, false); H.parent.getWorldQuaternion(HQ[0]).invert(); man.getWorldQuaternion(HQ[1]); H.quaternion.copy(HQ[0]).multiply(HQ[1]);
  if (w !== "pistola") H.quaternion.multiply(HQ[2].set(0, 1, 0, 0)).multiply(HQ[2].setFromAxisAngle(HX, a)); else H.quaternion.multiply(HQ[2].setFromAxisAngle(HX, -a));
  if (!S.cl){ const k = Math.min(1, rig ? rig.aimW * 1.15 : 1); impugna(model, H, w, k, rig ? rig.punch : 0); appoggio(model, limbs().hL, H, w, k * (rig ? 1 - rig.punch : 1)); } }
/* prende un'arma: nuova = piena con la scorta e subito in mano, già posseduta = colpi in più */
function armTake(w){ const A = ARMI[w], had = owns(w);
  if (had){ if (w === "cecchino"){ if (!GUN.inf) SNIPE.ammo += A.more; } else A.res += A.more || 0; gunHud(); if (A.melee) wslot(w); else hint(A.nome + ": +" + A.more + (A.more === 1 ? " colpo" : " colpi"), 1800); return; }
  if (w === "pistola") armPistol(pistolMesh()); else { S.gun = S.gunOwn = true; if (w === "cecchino"){ SNIPE.ammo = A.res0; snipeArm(); } else { A.own = true; A.mag = A.cap; A.res = A.res0 || 0; armHand(w); } }
  wpnSet(w, true); hint("Hai preso " + A.un + (A.auto ? ": tieni premuto lo schermo per la raffica" : ""), 2400); }
/* numero del danno sul bersaglio, come Fortnite: bianco sul corpo, giallo alla testa. Nient'altro (richiesta di Pietro). */
const DNUM = [];
function dmgNum(P, dmg, head){ const v = Math.round(dmg); if (!(v > 0)) return; const e = document.createElement("div"); e.className = "dnum" + (head ? " head" : ""); e.textContent = v; (document.querySelector(".gtvUI") || document.body).appendChild(e);
  DNUM.push({ e, a: { lat: S.lat, lng: S.lng }, p: P.clone(), t: 0, dx: (Math.random() - .5) * 44 }); if (DNUM.length > 14) DNUM.shift().e.remove(); }
function dmgTick(dt){ if (!DNUM.length) return; const k = gmM(S.lat), cv = map.getCanvas(), W = cv.clientWidth || innerWidth, H = cv.clientHeight || innerHeight;
  for (let i = DNUM.length - 1; i >= 0; i--){ const D = DNUM[i]; D.t += dt; if (D.t > .95){ D.e.remove(); DNUM.splice(i, 1); continue; }
    const q = new THREE.Vector4(D.p.x + (D.a.lng - S.lng) * k.x, D.p.y + .25, D.p.z - (D.a.lat - S.lat) * k.y, 1).applyMatrix4(cam.projectionMatrix); if (!(q.w > 0)){ D.e.style.opacity = 0; continue; }
    const x = (q.x / q.w + 1) / 2 * W + D.dx, y = (1 - q.y / q.w) / 2 * H - 18 - 46 * (1 - Math.pow(1 - D.t / .95, 2)), s = D.t < .1 ? .6 + D.t * 7 : Math.max(1, 1.3 - (D.t - .1) * 2);
    D.e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%) scale(${s.toFixed(2)})`; D.e.style.opacity = D.t > .65 ? (.95 - D.t) / .3 : 1; } }
/* ---------- razzi: volano dritti e lenti senza cadere, scoppiano dove toccano; danno uguale in tutto il raggio (in Fortnite non cala) e anche a chi spara se è vicino ---------- */
const RKT = [];
function rocketFire(mz, d){ const g = new THREE.Group(), r = GUN.armi && GUN.armi.getObjectByName("razzo"); if (r){ const c = r.clone(); c.position.z += .45; c.position.y -= ARMI.razzi.y; g.add(c); }
  const f = new THREE.Sprite(gunFlashMat); f.scale.setScalar(.5); f.position.z = .35; g.add(f); g.scale.setScalar(MAN_K); scene.add(g);
  const k = gmM(S.lat); RKT.push({ g, f, lat: S.lat - mz.z / k.y, lng: S.lng + mz.x / k.x, y: mz.y, d: d.clone(), t: 0, sm: 0 }); rocketSnd(); }
function rocketTick(dt){ for (let i = RKT.length - 1; i >= 0; i--){ const R = RKT[i], A = ARMI.razzi, k = gmM(S.lat), o = new THREE.Vector3((R.lng - S.lng) * k.x, R.y, -(R.lat - S.lat) * k.y), L = A.V * Math.min(dt, .1), h = gunTrace(o, R.d, L);
    R.t += dt; const hit = h.npc || h.pilot || h.kind, p = o.clone().addScaledVector(R.d, hit ? h.t : L);
    if (hit || R.t > 12){ scene.remove(R.g); RKT.splice(i, 1); rocketBoom(p, h); continue; }
    R.lat = S.lat - p.z / k.y; R.lng = S.lng + p.x / k.x; R.y = p.y; R.g.position.copy(p); R.g.lookAt(p.clone().sub(R.d)); R.f.material.rotation = Math.random() * 6;
    R.sm += dt; if (R.sm > .035 && PART.length < PART_N - 50){ R.sm = 0; const c = .55 + Math.random() * .3; PART.push({ a: { lat: S.lat, lng: S.lng }, p: p.clone().addScaledVector(R.d, -.5), v: new THREE.Vector3((Math.random() - .5) * .5, .3, (Math.random() - .5) * .5), life: .9, t: 0, s: .16, c: new THREE.Color(c, c, c), g: -.4 }); } } }
const BOOM = new THREE.Sprite(gunFlashMat.clone()); BOOM.visible = false; BOOM.renderOrder = 9; scene.add(BOOM);
function rocketBoom(P, h){ const A = ARMI.razzi, k = gmM(S.lat), a = { lat: S.lat, lng: S.lng }; let any = false, dead = false;
  for (const n of NPC.peds){ if (!n.placed || !n.alive) continue; const x = (n.lng - S.lng) * k.x, z = -(n.lat - S.lat) * k.y, y = n.y || 0, H = FP.NPC_H * MAN_K, q = new THREE.Vector3(x, Math.max(y, Math.min(y + H, P.y)), z), dd = q.distanceTo(P);
    if (n === h.npc || dd < A.R){ if (npcDamage(n, A.dmg)) dead = true; any = true; rispondi(n); dmgNum(new THREE.Vector3(x, y + H, z), A.dmg); }
    else if (dd < 120 && n.st !== "aim" && n.st !== "flee" && !n.fuoco && !(n.g && n.g.armi)){ n.st = n.kind === "cop" ? "aim" : "flee"; n.t = 0; } }
  for (const B of [...boats, ...NPC.boats, ...copAttive()]){ if (!B || B.sink || B.gone || B.placed === false || !B.lat || !B.L || (B.croL && B === CRO.B)) continue; const e = (B.lng - S.lng) * k.x - P.x, n = (B.lat - S.lat) * k.y + P.z; if (Math.hypot(e, n) > A.R + B.L) continue;
    const r = B.h * Math.PI / 180, u = Math.max(0, Math.abs(e * Math.sin(r) + n * Math.cos(r)) - B.L / 2), w = Math.max(0, Math.abs(e * Math.cos(r) - n * Math.sin(r)) - B.Bw / 2);
    if (Math.hypot(u, w, Math.max(0, P.y - WL - 1.2)) < A.R || B === h.boat || B === h.pilot){ dmgNum(new THREE.Vector3(P.x + e, 1, P.z - n), A.struct); boatShot(B, false, A.struct); any = true; } }
  if (any) hitMark(dead);
  { const my = S.fl + (S.y || 0) * MAN_K, dd = Math.hypot(P.x, P.z, P.y - Math.max(my, Math.min(my + 1.5, P.y))); if (dd < A.R) hurt(1, "razzo"); boomSnd(Math.hypot(P.x, P.y, P.z)); }
  const C = [0xfff0b0, 0xffb347, 0xff7a1a, 0xd8450c], G = [0x3a3632, 0x57514a, 0x6f6860];
  for (let i = 0; i < 46 && PART.length < PART_N; i++){ const fire = i < 24, v = new THREE.Vector3(Math.random() - .5, Math.random() * .8 + .05, Math.random() - .5).normalize().multiplyScalar(fire ? 3 + Math.random() * 7 : 1 + Math.random() * 3);
    PART.push({ a, p: P.clone(), v, life: fire ? .3 + Math.random() * .35 : .9 + Math.random() * .8, t: 0, s: fire ? .22 + Math.random() * .2 : .4 + Math.random() * .35, c: new THREE.Color((fire ? C : G)[i % (fire ? 4 : 3)]), g: fire ? 5 : -.8 }); }
  if (h.kind === "acqua") gunBurst(P, "acqua"); BOOM.userData = { t: 0, a, p: P.clone() }; BOOM.visible = true; gunLight.position.copy(P); gunLight.intensity = 160; GUN.flashT = .14; if (navigator.vibrate) try{ navigator.vibrate([60, 30, 40]); }catch(e){} }
function boomTick(dt){ if (!BOOM.visible) return; const U = BOOM.userData, k = gmM(S.lat); U.t += dt; if (U.t > .28){ BOOM.visible = false; return; }
  BOOM.position.set(U.p.x + (U.a.lng - S.lng) * k.x, U.p.y, U.p.z - (U.a.lat - S.lat) * k.y); BOOM.scale.setScalar(ARMI.razzi.R * (.8 + U.t * 4.5)); BOOM.material.opacity = 1 - U.t / .28; }
// rumore a scoppio per le armi nuove: v = volume, f = quanto è acuto, d = durata, b = colpo basso
function blastSnd(v, f, d, b){ const c = SND.ensure(); if (!c || !SND.on) return; const out = stepFx(), t = c.currentTime, n = Math.floor(c.sampleRate * d * 3), bf = c.createBuffer(1, n, c.sampleRate), x = bf.getChannelData(0); for (let i = 0; i < n; i++) x[i] = (Math.random() * 2 - 1) * Math.exp(-i / (c.sampleRate * d * .45));
  const s = c.createBufferSource(); s.buffer = bf; const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.setValueAtTime(f, t); lp.frequency.exponentialRampToValueAtTime(Math.max(120, f * .1), t + d * 1.6); const g = c.createGain(); g.gain.value = v; s.connect(lp); lp.connect(g); g.connect(out); s.start(t);
  const o = c.createOscillator(), og = c.createGain(); o.frequency.setValueAtTime(b, t); o.frequency.exponentialRampToValueAtTime(b * .3, t + d); og.gain.setValueAtTime(v * .8, t); og.gain.exponentialRampToValueAtTime(.001, t + d * 1.3); o.connect(og); og.connect(out); o.start(t); o.stop(t + d * 1.4); }
const rocketSnd = () => { blastSnd(.9, 2600, .3, 90); setTimeout(() => blastSnd(.35, 1500, .6, 60), 60); };
const boomSnd = d => setTimeout(() => blastSnd(1.9 / (1 + d / 60), 3200, .55, 70), Math.min(1500, d / 340 * 1000));
const wpnSnd = w => w === "pistola" ? shotSnd() : w === "fucile" ? blastSnd(.85, 6200, .1, 150) : w === "mitra" ? blastSnd(.9, 4600, .11, 120) : blastSnd(1.3, 4200, .2, 85);
/* pistola da tenere in mano (personaggio, vigili, per terra): canna verso +z, impugnatura al centro come la vecchia scatola; "muzzle" = volata */
function pistolGLB(){ if (!GUN.glb) return null; const w = new THREE.Group(), c = GUN.glb.clone(); c.rotation.y = -Math.PI / 2; c.position.set(0, -.09, .035); w.add(c);
  const mz = new THREE.Object3D(); mz.name = "muzzle"; mz.position.set(0, .058, .19); w.add(mz); return w; }
/* pistola in prima persona: perno sull'impugnatura, canna verso −z, mirini sull'asse a y = .107 */
function gunVM(){ if (GUN.vm || !GUN.glb) return GUN.vm; const root = new THREE.Group(), c = GUN.glb.clone(); c.rotation.y = Math.PI / 2; c.position.set(0, -.06, -.05); root.add(c);
  c.traverse(o => { if (o.isMesh) o.frustumCulled = false; });
  const P = {}; ["Pistol_Slide", "Pistol_Slide4", "Pistol_Barrel", "Pistol_Hammer", "Pistol_Magazine.001"].forEach(n => { const o = c.getObjectByName(n); if (o) P[n] = { o, x: o.position.x, y: o.position.y }; });
  const fl = new THREE.Sprite(gunFlashMat); fl.position.set(0, .09, -.24); fl.scale.setScalar(.13); fl.visible = false; root.add(fl);
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(.0045, .0045, .02, 8), new THREE.MeshPhongMaterial({ color: 0xc8962e, specular: 0xffe08a, shininess: 90 })); shell.visible = false; VM.scene.add(shell);
  VM.scene.add(root); GUN.vm = { root, P, fl, shell, sh: null }; return GUN.vm; }
function gunSnd(kind){ const c = SND.ensure(); if (!c || !SND.on) return; const out = stepFx(), t = c.currentTime;
  const tick = (at, f, d, v) => { const n = Math.floor(c.sampleRate * d), b = c.createBuffer(1, n, c.sampleRate), x = b.getChannelData(0);
    for (let i = 0; i < n; i++) x[i] = (Math.random() * 2 - 1) * Math.exp(-i / (c.sampleRate * d * .25));
    const s = c.createBufferSource(); s.buffer = b; const bp = c.createBiquadFilter(); bp.type = "bandpass"; bp.frequency.value = f; bp.Q.value = 3; const g = c.createGain(); g.gain.value = v;
    s.connect(bp); bp.connect(g); g.connect(out); s.start(t + at); };
  if (kind === "dry"){ tick(0, 3200, .03, .5); return; }
  if (kind === "out"){ tick(0, 1800, .05, .5); tick(.05, 900, .08, .35); return; }
  if (kind === "in"){ tick(0, 1400, .05, .6); tick(.03, 2600, .04, .4); return; }
  if (kind === "rack"){ tick(0, 2200, .05, .55); tick(.11, 1600, .06, .6); return; }
  if (kind === "shell"){ tick(.35, 5200, .03, .18); tick(.45, 4600, .03, .1); return; } }
function gunHud(){ const a = $("#ammo"); if (!a) return; if (!GUN.inf && snipOn()){ a.querySelector("b").textContent = SNIPE.ammo; a.querySelector("span").textContent = "colpi"; a.classList.toggle("low", SNIPE.ammo <= 3); $("#bReload").classList.add("off"); return; }
  a.querySelector("b").textContent = GUN.inf ? "∞" : GUN.rl > 0 ? "··" : GUN.mag; a.querySelector("span").textContent = GUN.inf ? "" : "/ " + GUN.res;
  a.classList.toggle("low", !GUN.inf && GUN.mag <= GUN.cap * .2);
  { const H = ARMI.razzi.hand, t = H && H.getObjectByName("testata"); if (t) t.visible = GUN.inf || ARMI.razzi.mag > 0; } $("#bReload").classList.toggle("off", GUN.mag >= GUN.cap || !GUN.res || GUN.rl > 0); }
function gunReload(){ if (!S.gun || GUN.inf || GUN.rl > 0 || GUN.mag >= GUN.cap || snipOn() || ARM().melee) return; if (!GUN.res){ hint("Colpi finiti: cercane altri sui tetti, nelle calli e nelle piazze", 2200); return; }
  GUN.rl = GUN.RL; GUN.adsOn = false; gunSnd("out"); setTimeout(() => GUN.rl > 0 && gunSnd("in"), GUN.RL * 470); setTimeout(() => S.gun && gunSnd("rack"), GUN.RL * 800); gunHud(); }
function hitMark(kill){ const h = $("#hitm"); if (!h) return; h.className = kill ? "on kill" : "on"; h.style.top = ((FP.on ? FP.yS ?? .45 : TP.yS ?? .5) * 100).toFixed(2) + "%";
  clearTimeout(hitMark.t); hitMark.t = setTimeout(() => h.className = "", kill ? 320 : 170); }
/* schegge: tipo «muro» (polvere di intonaco), «metallo» (scintille), «sangue», «acqua» (spruzzo) */
function gunBurst(at, kind, nrm){ const k = gmM(S.lat), A = { lat: S.lat, lng: S.lng };
  const C = { muro: [0xd8cdb8, 0xb8ab94, 0x9b8f7c], metallo: [0xffd27a, 0xffa53a, 0xfff2c0], sangue: [0x8a0a0a, 0xb01212, 0x5a0606], acqua: [0xeaf6f4, 0xcfe9e6, 0xffffff], terra: [0x8f8576, 0xb2a894, 0x6e665a] }[kind] || [0xcccccc];
  const n = kind === "acqua" ? 16 : kind === "sangue" ? 14 : 10;
  for (let i = 0; i < n && PART.length < PART_N; i++){ const sp = kind === "metallo" ? 6 : kind === "acqua" ? 2.2 : 2.6;
    const v = new THREE.Vector3((Math.random() - .5) * sp, Math.random() * sp * (kind === "acqua" ? 1.8 : .9), (Math.random() - .5) * sp); if (nrm) v.addScaledVector(nrm, sp * .6);
    PART.push({ a: A, p: at.clone(), v, life: (kind === "metallo" ? .25 : .55) + Math.random() * .35, t: 0, s: kind === "metallo" ? .02 : kind === "acqua" ? .06 : .035 + Math.random() * .03, c: new THREE.Color(C[i % C.length]), g: kind === "metallo" ? 6 : 9.8 }); } }
function gunFxTick(dt){ rocketTick(dt); boomTick(dt); dmgTick(dt); const k = gmM(S.lat), M = new THREE.Matrix4(), q = new THREE.Quaternion();
  let j = 0; for (let i = PART.length - 1; i >= 0; i--){ const P = PART[i]; P.t += dt; if (P.t > P.life){ PART.splice(i, 1); continue; } }
  for (const P of PART){ P.v.y -= P.g * dt; P.p.addScaledVector(P.v, dt); if (P.p.y < 0){ P.p.y = 0; P.v.set(0, 0, 0); }
    const ox = (P.a.lng - S.lng) * k.x, oz = -(P.a.lat - S.lat) * k.y, s = P.s * (1 - P.t / P.life * .7);
    M.compose(new THREE.Vector3(P.p.x + ox, P.p.y, P.p.z + oz), q, new THREE.Vector3(s, s, s)); PARTS.setMatrixAt(j, M); PARTS.setColorAt(j, P.c); j++; }
  PARTS.count = j; PARTS.instanceMatrix.needsUpdate = true; if (PARTS.instanceColor) PARTS.instanceColor.needsUpdate = true;
  // scia: un tratto di 4 m che corre a 420 m/s dalla volata al punto colpito
  const T = GUN.tr; if (T){ T.t += dt; const ox = (T.a.lng - S.lng) * k.x, oz = -(T.a.lat - S.lat) * k.y, d = T.t * (T.sp || 420);
    const tl = T.sp ? 14 : 4; if (d - tl > T.len){ GUN.tr = null; TRACER.visible = false; }
    else { const a = Math.max(0, d - tl), b = Math.min(T.len, d); TRACER.visible = b > a;
      TRACER.position.set(T.o.x + T.d.x * b + ox, T.o.y + T.d.y * b, T.o.z + T.d.z * b + oz); TRACER.lookAt(TRACER.position.clone().add(T.d)); TRACER.scale.set(1, 1, Math.max(.01, b - a)); } }
  if (GUN.flashT > 0){ GUN.flashT -= dt; if (GUN.flashT <= 0){ gunLight.intensity = 0; gunWFlash.visible = false; VM.flashL.intensity = 0; if (GUN.vm) GUN.vm.fl.visible = false; } } }
/* dove va il colpo: il primo tra persone (testa = sfera, corpo = capsula), muri, tetti, barche, terra e acqua */
function gunTrace(o, d, maxD){ const k = gmM(S.lat), H = FP.NPC_H * MAN_K;
  let best = null, bt = maxD, head = false;
  const segHit = (ax, ay, az, by, r) => {   // capsula verticale da (ax,ay,az) a (ax,by,az): distanza minima tra raggio e segmento
    const ux = d.x, uy = d.y, uz = d.z, w0x = o.x - ax, w0y = o.y - ay, w0z = o.z - az, L = by - ay;
    const b = uy, a = 1, c = 1, dd = ux * w0x + uy * w0y + uz * w0z, e = w0y, den = a * c - b * b;
    let sc, tc; if (den < 1e-6){ sc = 0; tc = e; } else { sc = (b * e - c * dd) / den; tc = (a * e - b * dd) / den; }
    tc = Math.max(0, Math.min(L, tc)); sc = Math.max(0, (tc * b - dd)); const px = o.x + ux * sc - ax, py = o.y + uy * sc - (ay + tc), pz = o.z + uz * sc - az;
    return Math.hypot(px, py, pz) < r ? sc : null; };
  const sph = (cx, cy, cz, r) => { const lx = o.x - cx, ly = o.y - cy, lz = o.z - cz, b = lx * d.x + ly * d.y + lz * d.z, c = lx * lx + ly * ly + lz * lz - r * r, h = b * b - c;
    if (h < 0) return null; const t = -b - Math.sqrt(h); return t > 0 ? t : null; };
  for (const n of NPC.peds){ if (!n.placed || !n.alive || !n.root || !n.root.visible) continue;
    const x = (n.lng - S.lng) * k.x, z = -(n.lat - S.lat) * k.y, y = n.y || 0; if (Math.hypot(x - o.x, z - o.z) > bt + 1) continue;
    const th = sph(x, y + H * .925, z, .13 * MAN_K * 1.15); if (th !== null && th < bt){ bt = th; best = n; head = true; continue; }
    const tb = segHit(x, y + H * .08, z, y + H * .82, .24 * MAN_K); if (tb !== null && tb < bt){ bt = tb; best = n; head = false; } }
  // piloti delle barche NPC: capsula del corpo seduto e sfera della testa (dal riquadro del pilota nel modello)
  let pB = null; for (const B of [...NPC.boats, ...copAttive()]){ const P = pilotOf(B); if (!P || !B.placed || B.sink || B.dead || B.resc || !B.g.visible) continue;
    const x = (B.lng - S.lng) * k.x, z = -(B.lat - S.lat) * k.y; if (Math.hypot(x - o.x, z - o.z) > bt + 8) continue;
    const bx = P.userData.box, c = { x: (bx.min.x + bx.max.x) / 2, z: (bx.min.z + bx.max.z) / 2 }; B.g.updateMatrixWorld(true); const lo = B.m.localToWorld(new THREE.Vector3(c.x, bx.min.y, c.z)), hi = B.m.localToWorld(new THREE.Vector3(c.x, bx.max.y, c.z));
    const sz = (bx.max.y - bx.min.y) * BOAT_K, hr = Math.max(.1, sz * .13), cx = x + (lo.x - B.g.position.x), cz = z + (lo.z - B.g.position.z);
    const th = sph(cx, hi.y - hr, cz, hr * 1.15); if (th !== null && th < bt){ bt = th; best = null; pB = B; head = true; continue; }
    const tb = segHit(cx, lo.y, cz, hi.y - hr * 2, Math.max(.18, sz * .2)); if (tb !== null && tb < bt){ bt = tb; best = null; pB = B; head = false; } }
  // mondo: si avanza a passi di 30 cm (fino alla persona colpita o al massimo)
  let hit = null; const ll = { lat: 0, lng: 0 };
  for (let t = .25; t < bt; t += .3){ const x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t; ll.lat = S.lat - z / k.y; ll.lng = S.lng + x / k.x;
    if (TAB.in){ const q = tabLocal(ll); if (y < 0 || y > TAB.H || Math.abs(q.x) > TAB.W || q.z < 0 || q.z > TAB.D || (y < 1.05 && tabBlocked(ll, .01))){ hit = { t, kind: "muro" }; break; } continue; }
    if (MIC.in){ if (micMuro(ll, y)){ hit = { t, kind: "muro" }; break; } continue; }
    if (CAS.in){ if (casMuro(ll, y)){ hit = { t, kind: "muro" }; break; } continue; }
    if (CMP.in){ if (cmpMuro(ll, y)){ hit = { t, kind: "muro" }; break; } continue; }
    if (HOUSE.in || BIA.in || SHIP.in || PON.in || CHI.in || CMP.in || MIC.in || TAB.in || CAS.in){ if (y < 3.2 && (HOUSE.in ? houseBlocked(ll) : BIA.in ? biaBlocked(ll) : PON.in ? ponBlocked(ll) : CHI.in ? chiBlocked(ll, .02, y) : shipBlocked(ll))){ hit = { t, kind: "muro" }; break; } if (y < 0){ hit = { t, kind: "terra" }; break; } continue; }
    if (y < 1.6){ const bh = boatHitAt(ll, y, pB); if (bh){ hit = { t, kind: "metallo", boat: bh.B, eng: bh.eng }; break; } }
    let solid = false; for (const s of slabAt(ll)) if (y >= s.bot && y <= s.top){ solid = true; break; }
    if (solid){ hit = { t, kind: "muro" }; break; }
    const b = bits(ll);
    if (b !== null && (b & 2)){ const h = bldH(ll), hh = h === undefined ? 10 : h; if ((b & 4) ? (y > 2.6 && y < hh) : y < hh){ hit = { t, kind: "muro" }; break; } }
    if (y < .02){ hit = { t, kind: inWater(ll) ? "acqua" : "terra" }; break; } }
  if (hit) return { t: hit.t, kind: hit.kind, boat: hit.boat, eng: hit.eng };
  if (best) return { t: bt, npc: best, head };
  if (pB) return { t: bt, pilot: pB, head };
  return { t: maxD, kind: null };
}
// mira assistita in terza persona: chi è più vicino al centro davanti a te (entro 16° e 45 m)
function gunAssist(o){ const k = gmM(S.lat); let best = null, bs = 1e9;
  for (const n of NPC.peds){ if (!n.placed || !n.alive || !n.root || !n.root.visible) continue; const x = (n.lng - S.lng) * k.x, z = -(n.lat - S.lat) * k.y, dd = Math.hypot(x, z);
    if (dd > 45 || dd < .3) continue; const a = Math.abs(angDiff(S.yaw, Math.atan2(x, -z) * 180 / Math.PI)); if (a > 16) continue; const s = a * 2 + dd; if (s < bs){ bs = s; best = { n, x, z }; } }
  if (!best) return null; const y = (best.n.y || 0) + FP.NPC_H * MAN_K * .62, v = new THREE.Vector3(best.x - o.x, y - o.y, best.z - o.z); return { n: best.n, d: v.normalize() }; }
/* terza persona (come Fortnite): il colpo va dove sta il mirino al centro dello schermo. Raggio dalla telecamera attraverso il mirino,
   saltando il tratto fino al personaggio; poi il colpo parte dal petto verso il punto trovato (così i muri tra te e il bersaglio fermano il colpo). */
function tpAimDir(o){ const r = gunScreenRay(.5, TP.yS ?? .5); if (!r) return null;
  const skip = Math.max(0, o.clone().sub(r.o).dot(r.d)) + .5, o0 = r.o.clone().addScaledVector(r.d, skip), t = gunTrace(o0, r.d, 400).t;
  const P = o0.addScaledVector(r.d, Math.max(2, Math.min(400, t || 400))), d = P.sub(o); if (!(d.lengthSq() > 1e-6)) return null; d.normalize();
  S.hdg = (Math.atan2(d.x, -d.z) * 180 / Math.PI + 360) % 360; return d; }
function gunScreenRay(fx, fy){ try{ const inv = cam.projectionMatrixInverse, nx = fx * 2 - 1, ny = 1 - fy * 2;
  const a = new THREE.Vector4(nx, ny, -1, 1).applyMatrix4(inv), b = new THREE.Vector4(nx, ny, .5, 1).applyMatrix4(inv);
  if (!a.w || !b.w) return null; a.divideScalar(a.w); b.divideScalar(b.w);
  const o = new THREE.Vector3(a.x, a.y, a.z), d = new THREE.Vector3(b.x - a.x, b.y - a.y, b.z - a.z); if (!(d.lengthSq() > 1e-9) || !isFinite(o.x + o.y + o.z)) return null;
  return { o, d: d.normalize() }; }catch(e){ return null; } }
/* tropss: pistola con colpi infiniti fin dall'inizio */
const isTropss = () => { try{ const p = store.get("ln_profile", null); return !!(p && /^tropss$/i.test(p.clickname || "")); }catch(e){ return false; } };
if (isTropss() && typeof strOpen === "function"){ $("#bStr").style.display = ""; $("#bStr").addEventListener("click", e => { e.stopPropagation(); strOpen(); }); }
function adminGun(){ if (!isTropss() || !model || NOST) return; GUN.inf = true;
  if (!S.pist) armPistol(pistolMesh()); snipeArm(); for (const w in ARMI) if (w !== "pistola" && w !== "cecchino"){ const A = ARMI[w]; A.own = true; A.mag = A.cap; armHand(w); if (!A.hand) setTimeout(() => { armHand(w); wpnVis(); }, 4000); }
  const w = store.get("ln_gtv_wpn", "pistola"); wpnSet(ARMI[w] ? w : "pistola", true); gunHud(); hint("Armi di tropss: colpi infiniti", 2400); }
/* ---------- cecchino di tropss: fucile a otturatore girevole, colpi infiniti, cannocchiale con zoom regolabile ----------
   Fisica di Fortnite (Bolt-Action Sniper): proiettile a 450 m/s, gravità × 0,12, nessun calo del danno; un colpo in canna, ricarica 3 s. Arriva dopo il tempo di volo; reticolo a mil-dot in primo piano focale (1 mil = 10 cm a 100 m,
   la scala si allarga con lo zoom). Respiro: la croce ondeggia, meno dopo un secondo fermo col cannocchiale, di più camminando. Otturatore a mano:
   un colpo ogni 1,25 s. Zoom 1,5×-6× (barra a destra, + e −, rotella): oltre ~6× MapLibre 4 non riesce a mostrare l'orizzonte (inclinazione max 85°). */
const SNIPE = { own: false, zoom: Math.max(1.5, Math.min(6, +store.get("ln_gtv_snz", 4) || 4)), Z0: 1.5, Z1: 6, V0: 450, G: 9.81 * .12, get CYC(){ return GUN.inf ? 1 / ARMI.cecchino.rate : ARMI.cecchino.RL; }, shotT: -1e9, swX: 0, swY: 0, steady: 0, vm: null, hand: null, svgK: "", ammo: 0 };
const snipOn = () => S.wpn === "cecchino" && SNIPE.own && S.gun && !S.swim;   // a nuoto solo la pistola
function wpnVis(){ const sn = snipOn(), w = curW(), C = document.documentElement.classList; C.toggle("gtvSnip", sn); C.toggle("gtvSwim", !!S.swim); C.toggle("gtvMelee", !!S.gun && !!ARMI[w].melee);
  if (GUN.hand) GUN.hand.visible = !!S.gun && w === "pistola" && !!S.pist; if (SNIPE.hand) SNIPE.hand.visible = sn && !FP.on; for (const k in ARMI) if (ARMI[k].hand) ARMI[k].hand.visible = !!S.gun && k === w && !FP.on; wbarUpd(); }
/* scelta delle armi in basso al centro (come Fortnite): pugni = arma in tasca (S.gun falso, S.gunOwn resta vero) */
let WBK = "";
function wbarUpd(){ const own = !!(S.gun || S.gunOwn), sel = S.gun ? curW() : "pugni", L = Object.keys(ARMI).filter(w => owns(w) && (!S.swim || w === "pistola")), k = own + sel + L;
  if (k === WBK) return; WBK = k; const n = L.length + 1, C = document.documentElement; C.classList.toggle("gtvHasGun", own); C.classList.toggle("gtvMany", n > 4); C.style.setProperty("--wb", (n > 4 ? n * 40 + (n - 1) * 3 : n * 62 - 6) + "px");
  document.querySelectorAll("#wbar .ws").forEach(b => { const w = b.dataset.w; b.classList.toggle("sel", w === sel); b.classList.toggle("no", w !== "pugni" && !L.includes(w)); }); }
function wslot(w){ if (S.drv){ const L = drvGuns(); wpnSet(L[(L.indexOf(curW()) + 1) % L.length]); DRV.prev = null; return; }
  if (!(S.gun || S.gunOwn) || S.boat || S.car || S.pass) return;
  if (w === "pugni"){ if (!S.gun) return; S.gun = false; S.gunOwn = true; GUN.adsOn = false; if (VIEWS[S.view].fp){ S.view = 0; S.zoom = VIEWS[0].z; S.pitch = VIEWS[0].p; } wpnVis(); hint("Pugni", 900); return; }
  if (!owns(w) || (S.swim && w !== "pistola")) return;
  const was = S.gun; S.gun = true; S.gunOwn = true; if (!was || w !== S.wpn) wpnSet(w, was && w === S.wpn); else wpnVis(); }
// fucile: origine sull'impugnatura, canna verso −z, asse della canna a y .04, asse del cannocchiale a y .105
function rifleModel(){ const g = new THREE.Group();
  const poly = new THREE.MeshPhongMaterial({ color: 0x353b2c, specular: 0x1c1c1c, shininess: 18 }), metal = new THREE.MeshPhongMaterial({ color: 0x17181a, specular: 0x6a6a6a, shininess: 70 }),
    rub = new THREE.MeshPhongMaterial({ color: 0x0d0d0d, shininess: 5 }), glass = new THREE.MeshPhongMaterial({ color: 0x0c2c3d, specular: 0xbfe0ff, shininess: 140 });
  const box = (w, h, d, m, x, y, z, rx) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); if (rx) o.rotation.x = rx; g.add(o); return o; };
  const cyl = (r1, r2, l, m, x, y, z, seg) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, l, seg || 16).rotateX(Math.PI / 2), m); o.position.set(x, y, z); g.add(o); return o; };
  box(.05, .06, .24, metal, 0, .03, -.05);                    // castello
  cyl(.011, .0095, .62, metal, 0, .04, -.48);                  // canna
  cyl(.017, .017, .07, metal, 0, .04, -.82, 8);                // freno di bocca
  box(.056, .055, .36, poly, 0, .005, -.31);                   // astina
  box(.046, .12, .3, poly, 0, -.015, .25); box(.04, .032, .15, poly, 0, .06, .23);   // calcio e appoggiaguancia
  box(.05, .135, .022, rub, 0, -.015, .41);                    // calciolo
  box(.036, .11, .045, poly, 0, -.065, .075, .32);             // impugnatura
  box(.034, .085, .075, metal, 0, -.035, -.075);               // caricatore
  box(.006, .03, .05, metal, 0, -.03, .02);                    // ponticello
  cyl(.018, .018, .30, metal, 0, .105, -.06);                  // tubo del cannocchiale
  cyl(.029, .019, .075, metal, 0, .105, -.245); cyl(.02, .026, .065, metal, 0, .105, .115);   // obiettivo e oculare
  const lens = (z, r) => { const o = new THREE.Mesh(new THREE.CircleGeometry(r, 20), glass); o.position.set(0, .105, z); g.add(o); const o2 = o.clone(); o2.rotation.y = Math.PI; g.add(o2); };
  lens(-.284, .026); lens(.149, .022);
  { const t = new THREE.Mesh(new THREE.CylinderGeometry(.013, .013, .035, 14), metal); t.position.set(0, .135, -.06); g.add(t);   // torretta di alzo
    const w = new THREE.Mesh(new THREE.CylinderGeometry(.011, .011, .03, 14).rotateZ(Math.PI / 2), metal); w.position.set(.032, .105, -.06); g.add(w); }   // e di deriva
  box(.03, .045, .016, metal, 0, .08, -.15); box(.03, .045, .016, metal, 0, .08, .03);   // anelli
  [-.012, .012].forEach(x => { const b = new THREE.Mesh(new THREE.CylinderGeometry(.004, .004, .2, 6).rotateX(Math.PI / 2), metal); b.position.set(x, -.03, -.38); g.add(b); });   // bipiede chiuso
  // otturatore: manetta che si alza e arretra a ogni colpo
  const bolt = new THREE.Group(); bolt.position.set(.026, .045, .035); g.add(bolt);
  { const h = new THREE.Mesh(new THREE.CylinderGeometry(.0045, .0045, .055, 8).rotateZ(Math.PI / 2), metal); h.position.x = .027; bolt.add(h);
    const k = new THREE.Mesh(new THREE.SphereGeometry(.011, 12, 10), metal); k.position.x = .056; bolt.add(k); }
  const mz = new THREE.Object3D(); mz.name = "muzzle"; mz.position.set(0, .04, -.86); g.add(mz);
  g.userData.bolt = bolt; g.userData.mz = mz; return g; }
// fucile in mano: tropss dall'inizio (colpi infiniti), gli altri quando lo trovano in giro (10 colpi)
function snipeArm(){ SNIPE.own = true; document.documentElement.classList.add("gtvSnipOwn");
  if (!SNIPE.hand){ const R = rifleModel(); R.rotation.y = Math.PI; const h = npcBone(model, /CC_Base_R_Hand_?\d*$/);
    if (h){ man.updateMatrixWorld(true); const Pp = new THREE.Vector3(); h.getWorldPosition(Pp); man.worldToLocal(Pp); R.position.set(Pp.x - .02, Pp.y - .02, Pp.z + .05); man.add(R); man.updateMatrixWorld(true); h.attach(R); }
    R.visible = false; SNIPE.hand = R; } }
function wpnSet(w, quiet){ if (!owns(w)) w = Object.keys(ARMI).find(owns) || "pistola"; S.wpn = w; if (!DU) store.set("ln_gtv_wpn", w); GUN.rl = 0; GUN.bloom = 0; GUN.adsOn = false;
  if (w !== "cecchino" && VIEWS[S.view].fp){ S.view = 0; S.zoom = VIEWS[0].z; S.pitch = VIEWS[0].p; }   // solo il cannocchiale è in prima persona
  wpnVis(); if (!quiet) hint(ARMI[w].nome, 1000); gunHud(); }
function snipeZoom(z){ SNIPE.zoom = Math.max(SNIPE.Z0, Math.min(SNIPE.Z1, Math.round(z * 10) / 10)); store.set("ln_gtv_snz", SNIPE.zoom);
  $("#snLab").textContent = SNIPE.zoom.toFixed(1).replace(".", ",") + "×"; $("#snThumb").style.top = ((1 - (SNIPE.zoom - SNIPE.Z0) / (SNIPE.Z1 - SNIPE.Z0)) * 100).toFixed(1) + "%"; }
setTimeout(() => snipeZoom(SNIPE.zoom), 0);   // la barra dello zoom si disegna dopo che l'interfaccia c'è
function snipeSnd(){ const c = SND.ensure(); if (!c || !SND.on) return; const out = stepFx(), t = c.currentTime, n = Math.floor(c.sampleRate * .7);
  const b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (c.sampleRate * .06));
  const s = c.createBufferSource(); s.buffer = b; const f = c.createBiquadFilter(); f.type = "lowpass"; f.frequency.setValueAtTime(7000, t); f.frequency.exponentialRampToValueAtTime(380, t + .4);
  const g = c.createGain(); g.gain.value = 1.5; s.connect(f); f.connect(g); g.connect(out); s.start(t);
  const o = c.createOscillator(), og = c.createGain(); o.frequency.setValueAtTime(95, t); o.frequency.exponentialRampToValueAtTime(28, t + .4);
  og.gain.setValueAtTime(1.2, t); og.gain.exponentialRampToValueAtTime(.001, t + .5); o.connect(og); og.connect(out); o.start(t); o.stop(t + .55);
  // eco lunga tra le case e sulla laguna
  [[.19, .35], [.46, .2], [.9, .1]].forEach(([dt, v]) => { const dl = c.createDelay(1.5); dl.delayTime.value = dt; const eg = c.createGain(); eg.gain.value = v;
    const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 1400; g.connect(dl); dl.connect(lp); lp.connect(eg); eg.connect(out); }); }
function snipeShoot(){ const now = performance.now();
  if (now - SNIPE.shotT < SNIPE.CYC * 1000) return;   // l'otturatore non è ancora richiuso
  if (!GUN.inf){ if (SNIPE.ammo <= 0){ SNIPE.shotT = now - 700; gunSnd("dry"); hint("Colpi da cecchino finiti: cercane un altro in giro per Venezia", 2200); return; } SNIPE.ammo--; setTimeout(gunHud, 0); }
  SNIPE.shotT = now; GUN.last = now; GUN.shotT = now; snipeSnd(); if (navigator.vibrate) try{ navigator.vibrate(45); }catch(e){}
  setTimeout(() => gunSnd("out"), 330); setTimeout(() => gunSnd("in"), 760);
  const k = gmM(S.lat), base = S.swim ? WL - .9 * MAN_K : S.fl + (S.y || 0) * MAN_K, yr = S.yaw * Math.PI / 180, scoped = FP.on && GUN.ads > .85;
  let o, d, mz;
  if (FP.on){ const r = gunScreenRay(.5, FP.yS ?? .45); if (r){ o = r.o; d = r.d; } else { const ar = FP.aim * Math.PI / 180; o = new THREE.Vector3(0, FP.alt ?? base + FP.eye * MAN_K, 0); d = new THREE.Vector3(Math.sin(yr) * Math.cos(ar), Math.sin(ar), -Math.cos(yr) * Math.cos(ar)); }
    mz = o.clone().addScaledVector(d, scoped ? .9 : .8).add(new THREE.Vector3(0, scoped ? -.06 : -.14, 0)); }
  else { o = S.drv ? drvFrom() : new THREE.Vector3(0, base + 1.35 * MAN_K, 0); const ta = tpAimDir(o), as = ta ? null : gunAssist(o); if (ta) d = ta; else if (as){ d = as.d; S.hdg = (Math.atan2(d.x, -d.z) * 180 / Math.PI + 360) % 360; } else d = new THREE.Vector3(Math.sin(yr), 0, -Math.cos(yr));
    mz = o.clone().addScaledVector(d, 1); gunWFlash.position.copy(mz); gunWFlash.visible = true; GUN.aimT = now; }
  // dispersione: minima col cannocchiale, larga dal fianco e camminando
  { const sp = (scoped ? .015 : FP.on ? 1.2 : .6) * (1 + Math.min(2, S.v * .5)) * Math.PI / 180, ax = new THREE.Vector3(Math.cos(yr), 0, Math.sin(yr));
    d.applyAxisAngle(ax, (Math.random() - .5) * sp).applyAxisAngle(new THREE.Vector3(0, 1, 0), (Math.random() - .5) * sp).normalize(); }
  gunLight.position.copy(mz); gunLight.intensity = 40; GUN.flashT = .07;
  // traiettoria: tarata a 100 m (la canna punta un filo in su), poi caduta e frenata dell'aria, a passi di 0,04 s (~34 m)
  const g = SNIPE.G, V = SNIPE.V0, zero = Math.atan(.5 * g * Math.pow(100 / V, 2) / 100), ax = new THREE.Vector3(-Math.cos(yr), 0, -Math.sin(yr));
  const v = d.clone().applyAxisAngle(new THREE.Vector3(-d.z, 0, d.x).normalize(), zero).multiplyScalar(V);   // gira verso l'alto
  if (!isFinite(v.x)) v.copy(d).multiplyScalar(V);
  let p = o.clone(), tf = 0, hit = null, P = null, hd = d.clone(); const DT = .04;
  for (let i = 0; i < 70; i++){ const seg = v.clone().multiplyScalar(DT), L = seg.length(), dn = seg.clone().divideScalar(L);
    const r = gunTrace(p, dn, L);
    if (r.npc || r.pilot || r.kind){ hit = r; P = p.clone().addScaledVector(dn, r.t); tf += DT * r.t / L; hd = dn; break; }
    p.add(seg); tf += DT; v.y -= g * DT; if (p.y < WL - 3) break; }
  const end = P || p, td = end.clone().sub(mz), len = td.length(); if (len > .5) GUN.tr = { a: { lat: S.lat, lng: S.lng }, o: mz.clone(), d: td.normalize(), len, t: 0, sp: V };
  FP.rec = (FP.rec || 0) + (scoped ? 2.6 : 3.4); S.yaw = (S.yaw + (Math.random() - .3) * .8 + 360) % 360; GUN.kick = 1.4;
  const from = { lat: S.lat, lng: S.lng };
  // il colpo arriva dopo il tempo di volo
  setTimeout(() => { if (!hit) return; const Q = P.clone().add(new THREE.Vector3((from.lng - S.lng) * k.x, 0, -(from.lat - S.lat) * k.y));
    hitTarget(hit, ARMI.cecchino.dmg * (hit.head ? ARMI.cecchino.head : 1), Q, hd); }, Math.max(0, tf * 1000));
  // lo sparo si sente lontano: chi è entro 120 m scappa, i vigili ti puntano
  for (const n of NPC.peds){ if (!n.placed || !n.alive || n === (hit && hit.npc)) continue; const dd = Math.hypot((n.lng - S.lng) * k.x, (n.lat - S.lat) * k.y);
    if (dd < 120 && n.st !== "aim" && n.st !== "flee" && !n.fuoco && !(n.g && n.g.armi)){ n.st = n.kind === "cop" ? "aim" : "flee"; n.t = 0; } }
}
// cannocchiale disegnato: nero attorno, croce con i pali spessi, mil-dot (in primo piano focale: si allargano con lo zoom), zoom in basso
function scopeDraw(){ const W = innerWidth, H = innerHeight, cy = (FP.yS ?? .5) * H, cx = W / 2, R = Math.min(W, H) * .47;
  const f = H / 2 / Math.tan(FP.fov / 2 * Math.PI / 180), mil = f * .001, key = [W, H, cy | 0, mil.toFixed(2)].join(","); if (key === SNIPE.svgK) return; SNIPE.svgK = key;
  let h = `<defs><radialGradient id="sv" cx="${cx}" cy="${cy}" r="${R}" gradientUnits="userSpaceOnUse"><stop offset=".82" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient></defs>`;
  h += `<path fill="#000" fill-rule="evenodd" d="M0 0H${W}V${H}H0Z M${cx - R} ${cy}a${R} ${R} 0 1 0 ${2 * R} 0a${R} ${R} 0 1 0 ${-2 * R} 0Z"/><circle cx="${cx}" cy="${cy}" r="${R}" fill="url(#sv)"/>`;
  const L = (x1, y1, x2, y2, w) => `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="#050505" stroke-width="${w}"/>`;
  const inner = Math.min(R * .55, mil * 10.5);
  h += L(cx - R, cy, cx - inner, cy, 5) + L(cx + inner, cy, cx + R, cy, 5) + L(cx, cy - R, cx, cy - inner, 5) + L(cx, cy + inner, cx, cy + R, 5);
  h += L(cx - inner, cy, cx + inner, cy, 1.2) + L(cx, cy - inner, cx, cy + inner, 1.2);
  for (let i = 1; i <= 10; i++){ const q = i * mil; if (q > inner - 2) break; const r = Math.max(1.4, Math.min(3.2, mil * .12));
    for (const [x, y] of [[cx + q, cy], [cx - q, cy], [cx, cy + q], [cx, cy - q]]) h += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}" fill="#050505"/>`; }
  h += `<text x="${cx}" y="${(cy + R * .86).toFixed(0)}" fill="#e9f0c8" font-size="13" font-weight="800" text-anchor="middle" font-family="system-ui" style="paint-order:stroke" stroke="#000" stroke-width="3">${SNIPE.zoom.toFixed(1).replace(".", ",")}×</text>`;
  $("#scopeSvg").innerHTML = h; }
function snipeTick(dt, now, on){
  if (!SNIPE.own) return;
  if (SNIPE.hand) SNIPE.hand.visible = snipOn() && !FP.on;
  const scope = on && GUN.ads > .85; document.documentElement.classList.toggle("gtvScope", scope);
  // respiro: la croce ondeggia (figura a 8 lenta), meno dopo un secondo fermo col cannocchiale, di più camminando e subito dopo lo sparo
  SNIPE.steady = scope ? Math.min(1, SNIPE.steady + dt / 1.2) : 0;
  const t = now / 1000, amp = on ? (.11 + .14 * Math.min(1, S.v * .6)) * (1 - .55 * SNIPE.steady) * (1 + Math.max(0, 1 - (now - SNIPE.shotT) / 1200) * 1.5) * GUN.ads : 0;
  SNIPE.swX = Math.sin(t * 1.05) * amp; SNIPE.swY = Math.sin(t * 2.1 + .6) * amp * .7 + Math.sin(t * .37) * amp * .5;
  if (scope) scopeDraw();
  if (!on){ if (SNIPE.vm) SNIPE.vm.visible = false; return; }
  if (!SNIPE.vm){ SNIPE.vm = rifleModel(); SNIPE.vm.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); VM.scene.add(SNIPE.vm);
    SNIPE.shell = new THREE.Mesh(new THREE.CylinderGeometry(.0065, .0065, .05, 8), new THREE.MeshPhongMaterial({ color: 0xc8962e, specular: 0xffe08a, shininess: 90 })); SNIPE.shell.visible = false; VM.scene.add(SNIPE.shell); }
  const R = SNIPE.vm; R.visible = !scope;
  const cv = map.getCanvas(), W = cv.clientWidth || innerWidth, Hh = cv.clientHeight || innerHeight;
  VM.cam.aspect = W / Hh; VM.cam.fov = 54; VM.cam.setViewOffset(W, Hh, 0, (.5 - (FP.yS ?? .45)) * Hh, W, Hh); VM.cam.updateProjectionMatrix();
  GUN.kick *= Math.exp(-dt * 7);
  const a = Math.min(1, GUN.ads / .85), mv = Math.min(1, S.v / 2.5) * (1 - a * .8), ph = now / 1000 * (5 + S.v * 1.2);
  const dy = angDiff(GUN.yaw0 ?? S.yaw, S.yaw); GUN.yaw0 = S.yaw; GUN.sw = ((GUN.sw || 0) + dy * .004) * Math.exp(-dt * 9);
  // otturatore: alza (0,3-0,45 s), indietro e bossolo (0,45-0,6), avanti (0,6-0,75), giù (0,75-0,9)
  const bt = (now - SNIPE.shotT) / 1000, B = R.userData.bolt; let up = 0, back = 0, lift = 0;
  if (bt > .3 && bt < .9){ up = bt < .45 ? (bt - .3) / .15 : bt < .75 ? 1 : 1 - (bt - .75) / .15; back = bt < .45 ? 0 : bt < .6 ? (bt - .45) / .15 : bt < .75 ? 1 - (bt - .6) / .15 : 0; lift = Math.sin(Math.min(1, (bt - .3) / .6) * Math.PI); }
  B.rotation.z = up * 1.2; B.position.z = .035 + back * .085;
  if (bt > .5 && bt < .52 && !SNIPE.sh) SNIPE.sh = { t: 0 };
  // dal fianco ↔ all'occhio (l'oculare del cannocchiale davanti all'occhio, poi si vede il cannocchiale a schermo)
  R.position.set(.15 * (1 - a) - GUN.sw * (1 - a) + Math.sin(ph) * .006 * mv - lift * .02, -.19 * (1 - a) - .105 * a - Math.abs(Math.cos(ph)) * .006 * mv - lift * .03, -.33 * (1 - a) - .2 * a + GUN.kick * .06);
  R.rotation.set(GUN.kick * .16 + lift * .12, .05 * (1 - a) + GUN.sw * 2, lift * .25 + Math.sin(ph * .5) * .01 * mv);
  if (SNIPE.sh){ SNIPE.sh.t += dt; const tt = SNIPE.sh.t, S0 = new THREE.Vector3(.03, .06, .02).applyMatrix4(R.matrixWorld);
    SNIPE.shell.visible = true; SNIPE.shell.position.set(S0.x + tt * 1.2, S0.y + tt * 1.4 - 4.9 * tt * tt, S0.z + tt * .2); SNIPE.shell.rotation.set(tt * 25, 0, tt * 18); if (tt > .55){ SNIPE.sh = null; SNIPE.shell.visible = false; } }
}
/* tocco sullo schermo senza trascinare: spara (con la pistola) o pugno */
/* ---------- sparare alla guida (richiesta di Pietro): in barca e in macchina, tocco = sparo dove sta il mirino ----------
   `S.drv` = alla guida con un'arma da fuoco. Salendo coi pugni o col coltello si impugna da sola un'arma da fuoco (e scendendo si rimette com'era).
   In basso un solo riquadro con l'arma in uso: toccandolo si passa alla prossima. Il braccio destro punta il mirino mentre miri o spari. */
const DRV = { prev: null, L: null };
const drvGuns = () => Object.keys(ARMI).filter(w => owns(w) && !ARMI[w].melee);
function drvTick(){ const B = S.boat, on = !!(playing && ((B && !B.croL && !B.sink) || S.car) && (S.gun || S.gunOwn) && !SKY.on && !BIA.in && drvGuns().length);
  if (on === !!S.drv) return; S.drv = on; document.documentElement.classList.toggle("gtvDrv", on); GUN.adsOn = false; if (T.look) T.look.chk = true;
  if (on){ DRV.prev = !S.gun ? "pugni" : ARM().melee ? curW() : null; if (DRV.prev){ S.gun = S.gunOwn = true; if (ARMI[S.wpn] && !ARMI[S.wpn].melee && owns(S.wpn)) wpnVis(); else wpnSet(drvGuns()[0], true); } gunHud(); }
  else { if (DRV.prev === "pugni") S.gun = false; else if (DRV.prev) wpnSet(DRV.prev, true); DRV.prev = null; wpnVis(); } }
function drvLimb(){ if (DRV.L || !model) return DRV.L; const L = {}; model.traverse(o => { if (!o.isBone) return; if (/R_Upperarm_\d+$/.test(o.name)) L.u = o; else if (/R_Forearm_\d+$/.test(o.name)) L.f = o; else if (/R_Hand_\d+$/.test(o.name)) L.h = o; }); return DRV.L = L.u && L.f && L.h ? L : null; }
// da dove parte il colpo: la spalla destra di chi guida (in macchina il personaggio non si vede: il finestrino)
function drvFrom(){ const L = S.boat && drvLimb(); if (!L) return new THREE.Vector3(0, 1.05, 0); L.u.updateWorldMatrix(true, false); const o = new THREE.Vector3(); L.u.getWorldPosition(o); o.y = Math.max(o.y + .1, WL + 1.4); return o; }   // almeno sopra la sponda delle barche accanto
// dopo l'animazione e la posizione della barca: braccio teso verso il mirino e arma in linea; quando non miri l'arma sparisce e la mano torna dov'era
function drvArm(now){ const w = curW(), H = w === "pistola" ? GUN.hand : w === "cecchino" ? SNIPE.hand : ARMI[w].hand, aim = now - GUN.last < 2200 || (now - (S.camT || 0) < 1500 && S.camT > 0);
  if (H) H.visible = aim; const L = aim && drvLimb(); if (!L) return; S.boat.g.updateMatrixWorld(true);
  const y = S.yaw * Math.PI / 180, a = (S.pitch - 90) * Math.PI / 180, d = new THREE.Vector3(Math.sin(y) * Math.cos(a), Math.sin(a), -Math.cos(y) * Math.cos(a)), t = new THREE.Vector3(); L.u.getWorldPosition(t);
  limbIK(L, t.addScaledVector(d, .52 * MAN_K), new THREE.Vector3(0, -1, 0), 1);
  if (!H || !H.parent) return; H.parent.updateWorldMatrix(true, false); H.parent.getWorldQuaternion(HQ[0]).invert(); HQ[1].setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI - y); H.quaternion.copy(HQ[0]).multiply(HQ[1]);
  if (w !== "pistola") H.quaternion.multiply(HQ[2].set(0, 1, 0, 0)).multiply(HQ[2].setFromAxisAngle(HX, a)); else H.quaternion.multiply(HQ[2].setFromAxisAngle(HX, -a)); impugna(model, H, w, 1); }
function tapAction(e){ if (playing && e && e.clientX !== undefined && !SKY.on && !S.pass && !RESC.st) try{ if (tapWorld(e)) return; }catch(err){ console.warn("tocco", err); }
  if (!playing || SKY.on || ((S.boat || S.car) && !S.drv) || S.pass || RESC.st === "ask" || RESC.st === "ride") return; if (S.gun) shoot(); else { if (FP.on) S.hdg = S.yaw; punchNow(); } }
/* colpito qualcosa: danno, numero, sangue o schegge */
function hitTarget(r, dmg, P, d){ const back = d.clone().negate(); dmg = Math.round(dmg);
  if (r.npc){ const dead = r.npc.du ? DU.colpisci(curW(), dmg, r.head) : npcDamage(r.npc, dmg); if (!r.npc.du) rispondi(r.npc); gunBurst(P, "sangue", back); hitMark(dead); dmgNum(P, dmg, r.head); if (navigator.vibrate) try{ navigator.vibrate([10, 20, 30]); }catch(e){} }
  else if (r.pilot){ const B = r.pilot; ricOffesa(B); if (!(B.php > 0)) B.php = 100; B.php = Math.max(0, B.php - dmg); gunBurst(P, "sangue", back); hitMark(B.php <= 0); dmgNum(P, dmg, r.head); if (B.php <= 0) pilotKill(B); }
  else if (r.kind){ gunBurst(P.addScaledVector(d, -.05), r.kind, back); if (r.boat && dmg > 0){ const v = r.eng ? 200 : dmg; dmgNum(P, v); boatShot(r.boat, r.eng, v); } } }
function shoot(){
  if (!playing || VITA.ko || (DU && DU.fermo)) return;
  if (((S.boat || S.car) && !S.drv) || S.cl || RESC.st === "ride") return;
  if (!S.gun){ if (FP.on) hint("Ti serve un'arma: cercala sui tetti, nelle calli e nelle piazze", 2400); return; }
  if (snipOn()) return snipeShoot();
  const now = performance.now(), w = curW(), A = ARMI[w]; if (!owns(w)) return;
  if (now - GUN.shotT < 1000 / A.rate - 8 || GUN.rl > 0) return;
  if (A.melee){ if (S.y > 0) return; GUN.shotT = now; if (FP.on) S.hdg = S.yaw; punchNow(); return; }
  if (GUN.inf) GUN.mag = GUN.cap; if (GUN.mag <= 0){ GUN.shotT = now; gunSnd("dry"); if (GUN.res) gunReload(); else hint("Caricatore vuoto", 1200); return; }
  GUN.shotT = now; GUN.last = now; if (!GUN.inf) GUN.mag--; gunHud(); if (DU) DU.sparato(w);
  if (w !== "razzi"){ wpnSnd(w); gunSnd("shell"); } if (w === "pompa") setTimeout(() => gunSnd("rack"), 450); if (navigator.vibrate) try{ navigator.vibrate(28); }catch(e){}
  const k = gmM(S.lat), base = S.swim ? WL - .9 * MAN_K : S.fl + (S.y || 0) * MAN_K, yr = S.yaw * Math.PI / 180;   // a nuoto si spara dal pelo dell'acqua
  let o, d, mz;
  if (FP.on){ const ar = (FP.aim + (FP.rec || 0)) * Math.PI / 180, ca = Math.cos(ar);
    o = new THREE.Vector3(Math.sin(yr) * .12, FP.alt ?? base + FP.eye * MAN_K, -Math.cos(yr) * .12);
    d = new THREE.Vector3(Math.sin(yr) * ca, Math.sin(ar), -Math.cos(yr) * ca);
    // il colpo va esattamente dove sta il mirino: raggio dalla telecamera vera della mappa attraverso il punto del mirino sullo schermo
    { const r = gunScreenRay(.5, FP.yS ?? .45); if (r){ o = r.o; d = r.d; } }
    // dispersione: piccola mirando, di più dal fianco e correndo
    const sp = (GUN.ads > .6 ? .12 : .9 + Math.min(1.6, S.v * .35)) * Math.PI / 180;
    const rx = new THREE.Vector3(Math.cos(yr), 0, Math.sin(yr)); d.applyAxisAngle(rx, (Math.random() - .5) * sp).applyAxisAngle(new THREE.Vector3(0, 1, 0), (Math.random() - .5) * sp).normalize();
    mz = o.clone().addScaledVector(d, .35).add(rx.multiplyScalar(GUN.ads > .6 ? 0 : .09)).add(new THREE.Vector3(0, GUN.ads > .6 ? -.03 : -.1, 0));
    FP.rec = (FP.rec || 0) + (GUN.ads > .6 ? .7 : 1.2); S.yaw = (S.yaw + (Math.random() - .5) * (GUN.ads > .6 ? .35 : .7) + 360) % 360; GUN.kick = 1; GUN.slide = 1;
    if (GUN.vm){ GUN.vm.fl.visible = true; GUN.vm.fl.material.rotation = Math.random() * 6; VM.flashL.intensity = 3; const sh = GUN.vm.shell; sh.visible = true; GUN.vm.sh = { t: 0 }; }
  } else {
    o = S.drv ? drvFrom() : new THREE.Vector3(0, base + 1.3 * MAN_K, 0);
    const ta = tpAimDir(o), as = ta ? null : gunAssist(o); if (ta) d = ta; else if (as){ d = as.d; S.hdg = (Math.atan2(d.x, -d.z) * 180 / Math.PI + 360) % 360; }
    else d = new THREE.Vector3(Math.sin(yr), 0, -Math.cos(yr));
    const sp = A.pal ? 0 : (ta ? (GUN.adsOn ? .25 : .7 + Math.min(1.2, S.v * .3)) : as ? .6 : 1.5) * A.sp * (1 + GUN.bloom) * Math.PI / 180; d.applyAxisAngle(new THREE.Vector3(0, 1, 0), (Math.random() - .5) * sp); d.y += (Math.random() - .5) * sp; d.normalize(); GUN.bloom = Math.min(2, GUN.bloom + .22);
    mz = null; const HD = w === "pistola" ? GUN.hand : A.hand, m = !S.drv && HD && HD.getObjectByName("muzzle"); if (m){ man.updateMatrixWorld(true); mz = new THREE.Vector3(); m.getWorldPosition(mz); }
    if (!mz) mz = o.clone().addScaledVector(d, .6);
    gunWFlash.position.copy(mz); gunWFlash.visible = true; GUN.aimT = now; }
  gunLight.position.copy(mz); gunLight.intensity = 25; GUN.flashT = .055;
  let r = {};
  if (w === "razzi") rocketFire(mz, d);
  else { // un colpo, o i 10 pallini del pompa: a ogni bersaglio un solo numero (almeno 3 pallini contati, al massimo `max`)
    const HT = new Map(), up = new THREE.Vector3(-d.x * d.y, d.x * d.x + d.z * d.z, -d.z * d.y).normalize(), rt = new THREE.Vector3().crossVectors(d, up);
    for (let i = 0; i < (A.pal || 1); i++){ const q = d.clone(); if (A.pal){ const a = i * 2.4, m = Math.tan(A.sp / 2 * Math.PI / 180) * Math.sqrt((i + .5) / A.pal); q.addScaledVector(rt, Math.cos(a) * m).addScaledVector(up, Math.sin(a) * m).normalize(); }
      const h = gunTrace(o, q, A.pal ? A.fall[A.fall.length - 1][0] : 400), P = o.clone().addScaledVector(q, h.t); if (!i) r = h;
      if (!i || (A.pal && h.npc)){ const td = P.clone().sub(mz), len = td.length(); if (len > .5) GUN.tr = { a: { lat: S.lat, lng: S.lng }, o: mz.clone(), d: td.normalize(), len, t: 0 }; }   // scia dalla volata al punto colpito
      const key = h.npc || h.pilot || h.boat; if (!key){ if (h.kind) gunBurst(P.addScaledVector(q, -.05), h.kind, q.clone().negate()); continue; }
      const T = HT.get(key) || { h, P, n: 0, dmg: 0 }; T.n++; T.dmg += dmgAt(A, h.t) / (A.pal || 1) * (h.head ? A.head : 1); if (h.head) T.h = h; HT.set(key, T); }
    for (const T of HT.values()) hitTarget(T.h, A.pal ? Math.min(A.max, T.dmg * Math.max(1, A.min / T.n)) : T.dmg, T.P, d); }
  // chi sente lo sparo scappa, i vigili ti puntano
  for (const n of NPC.peds){ if (!n.placed || !n.alive || n === r.npc) continue; const dd = Math.hypot((n.lng - S.lng) * k.x, (n.lat - S.lat) * k.y);
    if (dd < (w === "razzi" ? 120 : 45) && n.st !== "aim" && n.st !== "flee" && !n.fuoco && !(n.g && n.g.armi)){ n.st = n.kind === "cop" ? "aim" : "flee"; n.t = 0; } }
  if (w !== "razzi") rispVicino(o, d, r.t || 60);
  if (!GUN.inf && !GUN.mag && GUN.res) setTimeout(gunReload, 260);
}
/* barche: 200 punti vita; lo scafo perde il danno dell'arma (razzo 300), il motore −200 (a poppa: il fuoribordo dietro lo specchio, o il vano motore degli entrobordo).
   A zero affonda: le barche NPC lasciano i soldi da rubare come negli scontri; quelle della darsena tornano al posto dopo un po'; le tue vanno nel magazzino. */
const BOAT_HP = 200;
/* pilota delle barche NPC: 100 punti vita (corpo −40, testa −100); ucciso sparisce, la barca si ferma e si può rubare («Sali a bordo») */
const pilotOf = B => B && B.m ? (B.pil !== undefined ? B.pil : (B.pil = B.m.getObjectByName("pilot") || null)) : null;
function pilotKill(B){ const P = pilotOf(B); if (P) P.visible = false; B.dead = true; B.php = 0; B.vt = 0; B.want = 0; }
function pilotRevive(B){ const P = pilotOf(B); if (P) P.visible = true; B.dead = false; B.php = 100; }
// salire su una barca NPC col pilota ucciso: diventa una barca da guidare (come col pugno al barcaiolo), quella NPC rinasce altrove dopo un po'
function npcSteal(B){ const spec = Object.assign({}, B.spec, { noAvatar: true, crew: false }), at = { lat: B.lat, lng: B.lng }, h = B.h;
  B.placed = false; B.g.visible = false; B.tryT = performance.now() + 20000; pilotRevive(B);
  const NB = addBoat(spec, at, h, null, { noSave: true }); if (!NB) return null; if (/polizia/i.test(spec.name || "")) try{ boatEnsure(NB); NB.lights = copLivrea(NB.g, NB.m, NB.L, NB.Bw); }catch(e){ console.warn("livrea", e); }
  NB.pier = gmOff(at, (h + 90) % 360, 3); NB.home = { lat: at.lat, lng: at.lng, h }; return NB; }
function boatHitAt(ll, y, skip){ const k = gmM(S.lat);
  const test = B => { if (!B || B === S.boat || B === skip || B.sink || B.gone || B.placed === false || !B.lat || !B.L) return null;
    const e = (ll.lng - B.lng) * k.x, n = (ll.lat - B.lat) * k.y, r = B.h * Math.PI / 180, u = e * Math.sin(r) + n * Math.cos(r), w = e * Math.cos(r) - n * Math.sin(r);
    const L2 = B.L / 2, W2 = B.Bw / 2, inb = /taxi|vizianello|entro/i.test((B.name || "") + " " + ((B.spec && B.spec.engType) || ""));
    if (Math.abs(u) <= L2 && Math.abs(w) <= W2 && y - WL < 1.25 * BOAT_K + .3){ return { B, eng: inb && u < -L2 + 1.8 * BOAT_K && Math.abs(w) < .9 * BOAT_K }; }
    if (!inb && !B.gond && u < -L2 && u > -L2 - .75 * BOAT_K && Math.abs(w) < .38 * BOAT_K && y - WL < 1.35 * BOAT_K) return { B, eng: true };   // fuoribordo dietro lo specchio
    return null; };
  for (const B of boats){ const h = test(B); if (h) return h; }
  for (const B of NPC.boats){ const h = test(B); if (h) return h; }
  for (const B of copAttive()){ const h = test(B); if (h) return h; }
  return null; }
function boatShot(B, eng, dmg){
  if (B.sink || B.gone) return; ricOffesa(B); if (!(B.hp > 0)) B.hp = BOAT_HP;
  B.hp = Math.max(0, B.hp - dmg); hitMark(B.hp <= 0);
  if (B.hp > 0) return;
  const now = performance.now();
  if (NPC.boats.includes(B) || B.cop){ B.sink = { t0: now }; B.v = 0; NPC.loot = { b: B, amt: lootAmount(), until: now + 25000 }; return; }
  B.sink = { t0: now }; B.v = 0; B.thr = 0; if (B.hullId) hint("Hai affondato la tua barca: torna nel magazzino", 2600);
  if (B.hullId) setTimeout(() => { try{ sinkMine(B); }catch(e){} }, 4000);
}
/* ogni fotogramma: pistola in prima persona (posa dal fianco ↔ mira, passo, rinculo, carrello, ricarica), effetti, rinculo del mirino */
function gunTick(dt, now){
  gunFxTick(dt); cashTick(now); briNight(now); FP.rec = (FP.rec || 0) * Math.exp(-dt * 6);
  handAim(dt);
  // raffica: si tiene premuto lo schermo (fermi per 0,18 s), un secondo dito a destra, X o il tasto del mouse
  GUN.bloom = Math.max(0, GUN.bloom - dt * 1.6);
  if (S.gun && (S.drv || (!S.boat && !S.car)) && ARM().auto){ const L = T.look; if (L && !L.chk && now - L.t0 > 180){ L.chk = true; L.fire = Math.hypot(L.x - L.x0, L.y - L.y0) < 12; } if ((L && L.fire) || T.fire || GUN.keyF) shoot(); }
  if (rig) rig.aiming = !!S.gun && !ARM().melee && !FP.on && !S.boat && !S.swim && !S.cl && (S.v < 4.5 || now - GUN.last < 2500);
  if (GUN.rl > 0){ GUN.rl -= dt; if (GUN.rl <= 0){ const n = Math.min(GUN.cap - GUN.mag, GUN.res); GUN.mag += n; GUN.res -= n; GUN.rl = 0; } gunHud(); }
  const on = FP.on && S.gun; document.documentElement.classList.toggle("gtvAds", on && GUN.adsOn);
  const sn = snipOn();
  GUN.ads += ((on && GUN.adsOn && (sn || GUN.rl <= 0) ? 1 : 0) - GUN.ads) * Math.min(1, dt * (sn ? 7 : 12));
  { const f = sn && FP.on ? 60 + (60 / SNIPE.zoom - 60) * GUN.ads : 60 - 20 * GUN.ads; if (Math.abs(f - FP.fov) > .02){ FP.fov = f; if (FP.on) try{ map.transform.fov = f; }catch(e){} } }
  snipeTick(dt, now, on && sn);
  if (GUN.vm) GUN.vm.root.visible = !sn;
  if (!on || sn) return; const V = gunVM(); if (!V) return;
  const cv = map.getCanvas(), W = cv.clientWidth || innerWidth, Hh = cv.clientHeight || innerHeight;
  VM.cam.aspect = W / Hh; VM.cam.fov = 54 - 8 * GUN.ads; VM.cam.setViewOffset(W, Hh, 0, (.5 - (FP.yS ?? .45)) * Hh, W, Hh); VM.cam.updateProjectionMatrix();
  GUN.kick *= Math.exp(-dt * 14); GUN.slide = Math.max(0, GUN.slide - dt * 14);
  const a = GUN.ads, mv = Math.min(1, S.v / 2.5) * (1 - a * .8), ph = now / 1000 * (5 + S.v * 1.2);
  const dy = angDiff(GUN.yaw0 ?? S.yaw, S.yaw); GUN.yaw0 = S.yaw; GUN.sw = ((GUN.sw || 0) + dy * .004) * Math.exp(-dt * 9);
  let rl = 0; if (GUN.rl > 0){ const t = 1 - GUN.rl / GUN.RL; rl = Math.sin(Math.min(1, t * 1.15) * Math.PI); }
  const R = V.root;
  R.position.set(.13 * (1 - a) - GUN.sw * (1 - a) + Math.sin(ph) * .006 * mv, -.165 * (1 - a) - .107 * a - Math.abs(Math.cos(ph)) * .006 * mv - rl * .07, -.36 * (1 - a) - .44 * a + GUN.kick * .045);
  R.rotation.set(GUN.kick * (.22 - a * .1) + rl * .35, .06 * (1 - a) + GUN.sw * 2, rl * .55 + Math.sin(ph * .5) * .01 * mv);
  // carrello: arretra a ogni colpo; resta aperto a caricatore vuoto finché non ricarichi
  const sl = GUN.mag <= 0 && GUN.rl <= 0 ? 1 : GUN.rl > 0 ? (1 - GUN.rl / GUN.RL < .8 ? 1 : 0) : GUN.slide;
  for (const n of ["Pistol_Slide", "Pistol_Slide4"]){ const p = V.P[n]; if (p) p.o.position.x = p.x - sl * .032; }
  const B = V.P["Pistol_Barrel"]; if (B) B.o.position.x = B.x - sl * .008;
  const M = V.P["Pistol_Magazine.001"]; if (M){ let off = 0, vis = true; if (GUN.rl > 0){ const t = 1 - GUN.rl / GUN.RL; if (t > .18 && t < .42) off = (t - .18) / .24 * .25; else if (t >= .42 && t < .55) vis = false; else if (t >= .55 && t < .75) off = (1 - (t - .55) / .2) * .2; }
    M.o.position.y = M.y - off; M.o.visible = vis; }
  // bossolo che vola a destra
  if (V.sh){ V.sh.t += dt; const t = V.sh.t, S0 = new THREE.Vector3(.012, .11, -.06).applyMatrix4(R.matrixWorld);
    V.shell.position.set(S0.x + t * 1.4, S0.y + t * 1.6 - 4.9 * t * t, S0.z + t * .3); V.shell.rotation.set(t * 30, 0, t * 22); if (t > .5){ V.sh = null; V.shell.visible = false; } }
}
/* ---------- telecamera "silenziosa" ----------
   map.jumpTo avvisa a ogni chiamata tutti gli ascoltatori di movestart/move/moveend (in Naviga una decina: 3D, zone, ricerche…)
   e a 60 fotogrammi al secondo teneva il processore sempre pieno, anche da fermi. Qui si sposta la telecamera senza eventi
   e solo ogni 1,5 s (se ci si è mossi) si fa un jumpTo vero, così Naviga costruisce lo stesso i 3D dove arrivi. */
let camEvT = 0, camEvAt = null;
const CAM_P0 = { top: 0, bottom: 0, left: 0, right: 0 }, TP = { yS: .5 };
/* telecamera alle spalle (richiesta di Pietro): a piedi corpo intero come Fortnite, in barca/macchina vicina come GTA o più lontana (tasto occhio).
   La telecamera gira attorno a un punto sopra il personaggio (th m) a R m di distanza, inclinata di S.pitch (trascinando in su/giù si cambia).
   La mappa non va oltre zoom 21: la distanza vera si ottiene col campo visivo (fov 40-75°); se servirebbe più stretto si scende di zoom,
   se servirebbe più largo di ~84° in orizzontale (max 95° in verticale) si allontana un po' tutto. Il centro della mappa è dove lo sguardo tocca terra, davanti al personaggio. */
const CHASE = { foot: { th: 1.25, R: () => 2.8, p: 81 },   // a piedi come lo screenshot di Fortnite: testa a ~40% dall'alto, piedi al bordo in basso (in orizzontale)
  near: { th: 1.4, R: L => 3.4 + 1.1 * L, p: 78 }, far: { th: 2.4, R: L => 8 + 2.1 * L, p: 72 } };
function chaseCam(){
  const veh = S.boat || S.car, mode = veh || S.pass ? (S.bview ? "far" : "near") : "foot", C = CHASE[mode];
  if (S.chMode !== mode){ S.chMode = mode; S.pitch = C.p; S.zoom = 21; }
  const L = Math.max(3, Math.min(12, (veh && veh.L) || (S.pass ? 6 : 5)));
  let R = C.R(L) * 2 ** Math.max(-.6, Math.min(1.6, 21 - S.zoom)) * 2 ** (-S.cam.z), th = C.th + (veh ? (S.boat && S.boat.croY) || 0 : S.camE || 0);
  const foot = mode === "foot", tpA = S.tpA ?? -2;   // a piedi: tpA = gradi sopra l'orizzonte del mirino
  if (foot && GUN.adsOn && S.gun) R *= .62;   // Mira con la pistola: la telecamera si avvicina alla spalla
  if (foot) return footCam(CAS.in ? casCam(R, tpA) : CMP.in ? cmpCam(R) : MIC.in ? micCam(R, tpA) : TAB.in ? tabCam(R, tpA) : squR(cavR(R)), th + (CMP.in && S.fl > CMP.Y - .5 ? .3 : 0), tpA);
  R = Math.max(2, cavR(R));
  if (!S.drv && S.pitch > 82) S.pitch = 82;
  const e = Math.max(S.drv ? 10 : 5.2, 90 - S.pitch) * Math.PI / 180, H = map.transform.height || innerHeight, cl = Math.cos(S.lat * Math.PI / 180);
  const ppm = zz => 512 * 2 ** zz / (40075016.7 * cl);
  let hc = th + R * Math.sin(e), Dc = hc / Math.sin(e), z = 21, fov = 2 * Math.atan(H / 2 / (Dc * ppm(21))) * 180 / Math.PI;
  const W = map.transform.width || innerWidth, fMax = Math.min(95, Math.max(60, 2 * Math.atan(Math.tan(42 * Math.PI / 180) * H / W) * 180 / Math.PI));   // in verticale si allarga di più (campo orizzontale ≤ ~84°)
  if (fov > fMax){ const Dn = H / 2 / (Math.tan(fMax / 2 * Math.PI / 180) * ppm(21)), k = Dn / Dc; R *= k; th *= k; hc *= k; Dc = Dn; fov = fMax; }
  else if (fov < 40){ fov = 40; z = Math.log2(H / 2 / (Math.tan(20 * Math.PI / 180) * Dc) * 40075016.7 * cl / 512); }
  if (Math.abs((S.chF || 0) - fov) > .05){ S.chF = fov; try{ const tr = map.transform; tr._fov = fov * Math.PI / 180; tr._calcMatrices(); }catch(e2){} }   // MapLibre ferma `fov` a 60°: si scrive quello interno
  if (S.drv && S.pitch > 80) return driveCam(R, th, S.pitch - 90, fov, H, cl);
  if (S.drv && TP.yS !== .5){ TP.yS = .5; $("#xhair").style.top = "50%"; }
  const q = gmOff(S.cam, S.yaw, hc / Math.tan(e) - R * Math.cos(e));
  const o = { center: [q.lng, q.lat], bearing: S.yaw, pitch: 90 - e * 180 / Math.PI, zoom: z };
  return o;
}
/* alla guida con un'arma, mirando sopra i −10°: la mappa resta inclinata a 80° (il massimo di Naviga) e il resto della mira si fa spostando
   il centro prospettico, come a piedi; la telecamera scende piano dietro la barca. Sotto i −10° è la visuale di guida normale (stesso punto a −10°). */
function driveCam(R, th, a, fov, H, cl){ const d2r = Math.PI / 180, eC = (10 - .6 * (a + 10)) * d2r, base = (S.boat && S.boat.croY) || 0;
  const camH = Math.max(base + 1.2, th + R * Math.sin(eC)), eA = 10 * d2r, tf = Math.tan(fov / 2 * d2r), z = Math.min(24, Math.log2(H / 2 / (tf * camH / Math.sin(eA)) * 40075016.7 * cl / 512));
  if (z > map.getMaxZoom()) try{ map.setMaxZoom(24); }catch(e){}
  const q = gmOff(S.cam, S.yaw, camH / Math.tan(eA) - R * Math.cos(eC)), f = H / 2 / tf, t = f * Math.tan((10 + a) * d2r), off = Math.max(0, Math.min(H / 2 - 1, t)), y = (H / 2 + off - t) / H;
  if (Math.abs(y - (TP.yS ?? -1)) > .001){ TP.yS = y; $("#xhair").style.top = (y * 100).toFixed(2) + "%"; }
  return { center: [q.lng, q.lat], bearing: S.yaw, pitch: 80, zoom: z, padding: { top: 2 * off, bottom: 0, left: 0, right: 0 } }; }
/* a piedi come Fortnite (richiesta di Pietro): la telecamera resta sempre alla stessa distanza dal personaggio. Prima, col campo visivo fermo a fMax,
   mirando in basso la distanza dal centro della mappa restava fissa e la telecamera si allontanava e saliva. Ora:
   - posizione: orbita attorno al punto sopra il personaggio a distanza fissa (R, th presi com'erano a mira −2°); mirando in basso sale solo un po' (40% della mira);
   - sguardo: l'asse della mappa guarda dove sta il mirino (inclinazione = mira, al massimo 85° di MapLibre); sopra, il resto con lo spostamento del centro prospettico;
   - la distanza col centro della mappa cambia, quindi lo zoom si ricalcola (anche oltre 21) a campo visivo fisso. */
const SHOULDER = .5;   // metri a destra (con la telecamera a distanza normale)
function footCam(R, th, tpA){
  const H = map.transform.height || innerHeight, W = map.transform.width || innerWidth, cl = Math.cos(S.lat * Math.PI / 180), d2r = Math.PI / 180;
  const F = Math.min(95, Math.max(60, 2 * Math.atan(Math.tan(42 * d2r) * H / W) / d2r)), ppm21 = 512 * 2 ** 21 / (40075016.7 * cl);
  const up = S.camE || 0; th -= up;   // la quota dei piedi non entra nel calcolo della distanza (in alto la telecamera finiva addosso al personaggio)
  { const e0 = 8 * d2r, Dc0 = (th + R * Math.sin(e0)) / Math.sin(e0), Dn = H / 2 / (Math.tan(F / 2 * d2r) * ppm21); if (Dc0 > Dn){ const k = Dn / Dc0; R *= k; th *= k; } } th += up;
  const kS = 1 + SK.w * (GUN.adsOn ? .5 : 1.05); R *= kS;   // in skate più lontana: si vedono i piedi e la tavola
    // stessa inquadratura di prima a mira normale
  // mirando in basso la telecamera sale un poco; mirando in alto scende dietro il personaggio (come Fortnite), così lui resta tutto nell'inquadratura
  // invece di scivolare in fondo allo schermo (Pietro: sopra l'altezza delle spalle sembrava che la visuale salisse). La distanza non cambia.
  const eC = (tpA <= -2 ? Math.min(30, 8 + .4 * (-2 - tpA)) : Math.max(-22, 8 - 1.6 * (tpA + 2))) * d2r;
  const eA = Math.max(5, -tpA) * d2r;   // asse della mappa verso il mirino (MapLibre: inclinazione ≤ 85°)
  // sotto i 3 m di quota Naviga ferma l'inclinazione a 80° e l'altezza vera viene × sin 10°/sin eA: la quota dei piedi non deve raddoppiare
  // (sui ponticelli e sulle passerelle la telecamera saliva troppo e il personaggio usciva in basso)
  const kE = EMB && up <= 3 && !MIC.in && !TAB.in && !CAS.in && eA < 10 * d2r ? Math.sin(eA) / Math.sin(10 * d2r) : 1;
  const camH = Math.max(.35 + up, th + R * Math.sin(eC)) - up * (1 - kE), back = R * Math.cos(eC), Dc = camH / Math.sin(eA);
  const z = Math.min(24, Math.log2(H / 2 / (Math.tan(F / 2 * d2r) * Dc) * 40075016.7 * cl / 512));
  if (z > map.getMaxZoom()) try{ map.setMaxZoom(24); }catch(e){}
  if (Math.abs((S.chF || 0) - F) > .05){ S.chF = F; try{ const tr = map.transform; tr._fov = F * d2r; tr._calcMatrices(); }catch(e2){} }
  // sopra la spalla come Fortnite: telecamera spostata di lato a destra, così il personaggio sta a sinistra e non copre il mirino
  const q = gmOff(gmOff(S.cam, (S.yaw + 90) % 360, SHOULDER * R / kS / 2.1 * (CMP.in ? CMP.sh : MIC.in ? MIC.sh : TAB.in ? TAB.sh : CAS.in ? CAS.sh : 1)), S.yaw, camH / Math.tan(eA) - back);
  const o = { center: [q.lng, q.lat], bearing: S.yaw, pitch: 90 - eA / d2r, zoom: z };
  const f = H / 2 / Math.tan(F / 2 * d2r), tp = (eA / d2r + tpA) * d2r, off = Math.max(-(H / 2 - 1), Math.min(H / 2 - 1, f * Math.tan(tp)));
  o.padding = off >= 0 ? { top: 2 * off, bottom: 0, left: 0, right: 0 } : { top: 0, bottom: -2 * off, left: 0, right: 0 };
  const y = (H / 2 + off - f * Math.tan(tp)) / H; if (Math.abs(y - (TP.yS ?? -1)) > .001){ TP.yS = y; if (!FP.on) $("#xhair").style.top = (y * 100).toFixed(2) + "%"; }
  return o;
}
function camSet(o, now){
  const tr = map.transform;
  try{ window.GTV_UP = !SKY.on && ((S.camE || 0) > 3 || MIC.in || TAB.in || CAS.in || !!(S.boat && S.boat.croY > 3));
    // in quota serve l'inclinazione vera (85°): con gli 80° di Naviga la telecamera finiva al doppio dell'altezza e il personaggio spariva. A terra resta com'è
    if (EMB){ const mp = window.GTV_UP ? 85 : 80; if (map.getMaxPitch() !== mp) map.setMaxPitch(mp); }
    tr.center = maplibregl.LngLat.convert(o.center); tr.zoom = o.zoom; tr.bearing = o.bearing; tr.pitch = o.pitch;
    { const P = o.padding || CAM_P0, q = tr.padding; if (Math.abs((q.top || 0) - P.top) > .5 || Math.abs((q.bottom || 0) - P.bottom) > .5){ tr.padding = P; if (!o.padding) FP.xT = 0; } }
    // ricalcolare quali tessere servono costa: si fa al massimo ogni 150 ms, negli altri fotogrammi si ridisegna e basta
    if (now - (camSet.u || 0) > Q.upd){ camSet.u = now; map._update(); } else map.triggerRepaint();
  }catch(e){ map.jumpTo(o); return; }
  if (now - camEvT > 3000){
    const moved = !camEvAt || Math.abs(camEvAt[0] - o.center[0]) + Math.abs(camEvAt[1] - o.center[1]) > 4e-5;
    if (moved){ camEvT = now; camEvAt = o.center.slice(); map.jumpTo(o); }
  }
}

/* ---------- gioco ---------- */
const angDiff = (a, b) => ((b - a + 540) % 360) - 180;
let last = performance.now(), saveT = 0, bumpT = 0;
function frame(now){
  requestAnimationFrame(frame);
  if (Q.cap && now - last < 1000 / Q.cap - 4) return;   // livello 3: 30 fotogrammi fissi, più regolari e il telefono scalda meno
  const jsT0 = performance.now(); frameNote(jsT0); try{ step(now); }finally{ PERF.js += performance.now() - jsT0; }
}
function step(now){
  const dt = Math.min(.05, (now - last) / 1000); last = now;
  if (!model || !rig) return;
  if (CRO.g && playing) try{ croTick(Math.min(.25, CRO.last ? (now - CRO.last) / 1000 : 0)); }catch(e){ console.warn("traghetto", e); } CRO.last = now;
  // ingresso: levetta o tasti, relativo alla visuale
  let ix = S.jx, iy = S.jy;
  if (S.keys.f || S.keys.b || S.keys.l || S.keys.r){ ix = (S.keys.r ? 1 : 0) - (S.keys.l ? 1 : 0); iy = (S.keys.f ? 1 : 0) - (S.keys.b ? 1 : 0); const d = Math.hypot(ix, iy) || 1; ix /= d; iy /= d; }
  if (DU){ DU.tick(performance.now()); DUG.p0 = { lat: S.lat, lng: S.lng }; if (DU.fermo){ ix = iy = 0; S.cruise = null; S.fwdT = 0; } }
  // avanti da solo: levetta tutta avanti per 0,8 s → lasciandola si continua dritti (a piedi, a nuoto e in barca) finché non la tocchi di nuovo
  { const held = !!(T.move || S.keys.f || S.keys.b || S.keys.l || S.keys.r);
    if (S.cl || !playing) S.cruise = null;
    if (S.cruise){ if (!S.cruise.rel && !held) S.cruise.rel = true; else if (S.cruise.rel && held){ S.cruise = null; } }
    if (S.cruise && S.cruise.rel){ ix = 0; iy = S.cruise.v; }
    else if (held && iy > .85 && Math.abs(ix) < .4){ S.fwdT = (S.fwdT || 0) + dt;
      if (S.fwdT > .8 && !S.cruise){ S.cruise = { v: 1, rel: false }; if (navigator.vibrate) try{ navigator.vibrate([8, 30, 8]); }catch(e){} } }
    else if (!S.cruise) S.fwdT = 0;
    const on = !!(S.cruise && S.cruise.rel); if (on !== S.cruiseOn){ S.cruiseOn = on; $("#cruise").classList.toggle("on", on); } }
  if (VITA.ko){ ix = iy = 0; S.cruise = null; }
  const mag = playing && !SKY.on && !S.boat && !S.car && !S.pass ? Math.min(1, Math.hypot(ix, iy)) : 0, running = (S.runBtn || S.keys.run) && mag > .2;
  // levetta poco spinta = cammina, tutta spinta = corsa, tasto Corri = scatto (tastiera: cammina, Maiusc = scatto)
  const keyb = S.keys.f || S.keys.b || S.keys.l || S.keys.r;
  const h0 = S.hdg;
  if (SK.on) skMove(dt, ix, iy, mag, running); else {
  let want = mag < .12 ? 0 : running ? rig.VS * 1.2 : keyb ? rig.VJ : mag < .6 ? rig.VW * Math.max(.5, mag / .6) : rig.VW + (rig.VJ - rig.VW) * Math.min(1, (mag - .6) / .3);
  want *= SPD * (1 - .4 * Math.min(1, (S.folla || 0) * 1.4));   // tra la gente si va più piano, mai fermi
  if (S.swim) want = mag < .12 ? 0 : running ? SWIM_FAST : SWIM_V * Math.max(.45, Math.min(1, mag / .8));   // a nuoto: levetta = bracciata, Corri = crawl veloce
  if (rig.punchT < .8) want = Math.min(want, rig.VW * .6);
  const acc = want > S.v ? (S.v < rig.VW * SPD ? 16 : 10) : 18;   // partenza decisa, frenata ancora più decisa
  S.v = want > S.v ? Math.min(want, S.v + acc * dt) : Math.max(want, S.v - acc * dt);
  if (mag >= .12 && FP.on && !S.swim) S.hdg = (S.yaw + Math.atan2(ix, iy) * 180 / Math.PI + 360) % 360;
  else if (mag >= .12){ const dir = (S.yaw + Math.atan2(ix, iy) * 180 / Math.PI + 360) % 360, d = angDiff(S.hdg, dir), maxT = (S.v > rig.VJ ? 300 : 620) * dt;
    S.hdg = (S.hdg + Math.max(-maxT, Math.min(maxT, d * Math.min(1, dt * 12))) + 360) % 360; } }
  S.turn = (S.turn || 0) + ((angDiff(h0, S.hdg) / Math.max(dt, 1e-3)) - (S.turn || 0)) * Math.min(1, dt * 8);
  const Zf = feetZ(), air = S.y > .02 || S.vy > 0, go = q => !blockedAt(q, Zf);
  if (S.cl){ S.v = 0; climbTick(dt, ix, iy); }
  else if (S.v > .05){
    const step = S.v * dt, nx = gmOff(S, S.hdg, step), look = gmOff(S, S.hdg, step + .5);
    // con le piante vere degli edifici: passo e poi il cerchio del corpo spinto fuori dai muri (scivola lungo i muri, entra nelle calli strette)
    const vm = !air && !CRO.on && !HOUSE.in && !BIA.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in && bldReady(S) ? vecMove(nx, Zf) : null, vd = vm ? distOf(S, vm) : 0;
    if (vm && vd > step * .15){ S.lat = vm.lat; S.lng = vm.lng; if (SK.on && vd < step * .8) S.v = Math.max(1, S.v - 16 * dt); }
    else if (go(nx) && go(look)){ S.lat = nx.lat; S.lng = nx.lng; }
    else if ((air || S.swim) && tryGrab(S.swim)){}   // saltando (o nuotando verso un palo) contro una superficie: ci si aggrappa da soli
    else {   // scivola lungo il muro o la riva
      let ok = false;
      for (const a of [35, -35, 70, -70]){ const h = S.hdg + a, q = gmOff(S, h, step * Math.cos(a * Math.PI / 180)); if (go(q) && go(gmOff(q, h, .3))){ S.lat = q.lat; S.lng = q.lng; ok = true; break; } }
      if (!ok){ if (S.v > 6.5 && !S.swim) hurt((S.v * 3.6 - 22) / (SK.on ? 60 : 30), "muro"); S.v *= .3; if (now - bumpT > 2500 && !air && !CRO.on && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in){ bumpT = now; hint(S.fl > .5 ? "Salta per arrampicarti" : "Di qua non si passa · salta per arrampicarti"); } }
    }
  }
  if (!S.cl && air && S.grabT > now) tryGrab(false);   // salto da fermo davanti al muro
  // il piano sotto i piedi (tetti, gru, bricole): se manca si cade, se è più su si sale
  if (!S.cl && !S.boat && !S.car && !S.pass){ const Z = feetZ(), f = floorAt(S, Z);
    if (SK.on && f !== undefined && Math.abs(f - S.fl) > 1e-3 && Math.abs(f - S.fl) < .5 && S.y <= 0 && S.vy <= 0){ SK.dy += S.fl - f; S.fl = f; }   // in skate: su e giù per i ponti senza saltellare
    else if (f !== undefined && f < S.fl && S.fl - f < .3 && S.y <= 0 && S.vy <= 0 && (f > 2 || CMP.in || MIC.in || TAB.in || CAS.in)) S.fl = f;   // giù per le tegole senza saltellare
    else if (f !== undefined && Math.abs(f - S.fl) > 1e-3){ S.y = Math.max(0, (Z - f) / MAN_K); S.fl = f; } }
  // telecamera sempre alle spalle: segue la direzione del personaggio (più svelta quando ti muovi); se trascini la visuale, dopo 0,8 s torna dietro
  if (!FP.on && !T.look && now - (S.camT || 0) > (S.drv ? 1500 : 800) && !(S.drv && now - GUN.last < 2500)) S.yaw = (S.yaw + angDiff(S.yaw, S.hdg) * Math.min(1, dt * (S.v > .3 ? 4.5 : 2.5)) + 360) % 360;
  // in acqua si nuota (non sulle passerelle, sui ponti o a bordo)
  { const was = S.swim; S.swim = !SKY.on && !CRO.on && !S.boat && !S.car && !S.pass && !S.cl && S.y <= 0 && S.fl < .2 && inWater(S);
    if (S.swim !== was){ GUN.adsOn = false; try{ wpnVis(); gunHud(); }catch(e){} }
    if (S.swim && !was){ S.swimY = S.swimY ?? 0; if (!S.swimHint){ S.swimHint = true; hint("Stai nuotando: avvicinati a una barca per salire a bordo", 3200); } if (navigator.vibrate) try{ navigator.vibrate(15); }catch(e){} } }
  // salto
  if (S.y > 0 || S.vy > 0){ S.vy -= GRAV * dt; S.y = Math.max(0, S.y + S.vy * dt); S.fallTop = Math.max(S.fallTop ?? -1e9, feetZ());
    if (S.y === 0){ S.vy = 0; rig.landed(); const drop = (S.fallTop ?? S.fl) - S.fl; S.fallTop = null;
      if (drop > 4) hurt(S.fl < .2 && inWater(S) ? (drop - 12) / 30 : (drop - 4) / 14, "caduta"); } }
  else S.fallTop = null;
  if (S.boat && !S.boat.croL){ boatDrive(S.boat, dt, ix, iy); S.v = 0; try{ SND.tick(dt, S.boat); }catch(e){} }
  if (S.car){ carDrive(S.car, dt, ix, iy); try{ SND.tick(dt, S.car); }catch(e){} }
  if (!DU) try{ roadTick(); carTick(dt); }catch(e){ console.warn("auto", e); }
  if (S.boat || WAKE.pts.length) wakeTick(dt);
  if (!NOST){ try{ waveTick(dt, now); }catch(e){ console.warn("onde", e); } }
  if (S.boat || ROO.mesh) rooTick(dt);
  routeTick(now);
  // personaggio: si inclina in curva come in un gioco vero
  if (!S.boat && !S.car) man.rotation.y = Math.PI - S.hdg * Math.PI / 180;
  S.lean = (S.lean || 0) + (Math.max(-.22, Math.min(.22, S.turn * S.v * .00055)) - (S.lean || 0)) * Math.min(1, dt * 6);
  model.rotation.z = S.boat ? 0 : S.lean;
  if (SKY.on) rig.update(dt, 0, SKY.chute < .5, SPD, false, SKY.chute >= .5 ? "manetta" : null, null); else rig.update(dt, S.cl || SK.on ? 0 : S.y > 0 ? S.v * .5 : S.v, !S.cl && !SK.on && S.y > .05, SPD, S.swim, S.boat ? (S.boat.helm && S.boat.helm.type === "volante" ? "volante" : "manetta") : null, S.cl ? (S.cl.st === "vault" ? "vault" : "ik") : null);
  model.position.y = S.y + rig.lift;
  S.swimY = (S.swimY || 0) + ((S.swim ? WL + SWIM_Y : 0) - (S.swimY || 0)) * Math.min(1, dt * 6);
  if (!S.boat){ const gy = S.cl ? 0 : S.fl > .2 ? .04 : onPier(S) ? .1 : S.swimY + (S.swim ? Math.sin(now / 420) * .03 : 0); man.position.y = S.fl + gy;
    blob.position.y = .03 + Math.max(0, gy) + (S.cl ? floorAt(S, S.fl) || 0 : S.fl); }
  if (!DU) skTick(dt);
  drvTick(); fpSet(fpActive()); document.documentElement.classList.toggle("gtvArmed", !!S.gun); wbarUpd();
  blob.visible = !SKY.on && !FP.on && !S.boat && !S.car && !S.swim && !(S.cl && S.cl.st !== "vault");
  if (DU){ if (model) climbPose(dt); stepTick(); shopTick(dt, now); occTick(now); occPos(); bloodTick(dt); gunTick(dt, now); caseTick(); try{ ambTick(dt, now); duFrame(dt, now); }catch(e){ console.warn("duello", e); } }
  else {
  if (model) climbPose(dt); craneTick(); lodTick(now); lodPos(); try{ parkTick(now); }catch(e){ console.warn("ormeggi", e); } if (BR.on) brTick(dt, now); stepTick(); try{ ambTick(dt, now); }catch(e){} taxiTick(dt, now); lootTick(); sinkTick(now); shopTick(dt, now); if (RADIO.track && (!S.boat || !SND.on)) radioStop(); if (now - (S.fuelT || 0) > 400){ S.fuelT = now; fuelShow(); }
  { const T0 = performance.now(); wlTick(now); npcTick(dt, now); const T1 = performance.now(); npcBoatTick(dt, now); const T2 = performance.now(); occTick(now); occPos(); const T3 = performance.now();
    const tm = TM; tm.n++; tm.npc += T1 - T0; tm.nb += T2 - T1; tm.occ += T3 - T2; } briTick(); rispTick(dt, now); try{ ricTick(dt, now); }catch(e){ console.warn('limite', e); } sirTick(now); try{ navLightsTick(now); targaTick(now); }catch(e){} txTick(dt, now); bloodTick(dt); gunTick(dt, now); caseTick(); misTick(dt, now); rescTick(dt, now); aliTick(dt, now); }
  blob.scale.setScalar(MAN_K * Math.max(.5, 1 - S.y * .3));
  // telecamera
  // telecamera a molla: segue con un filo di ritardo e si allarga quando corri
  if (!S.cam) S.cam = { lat: S.lat, lng: S.lng, z: 0 };
  const kc = Math.min(1, dt * 9); S.cam.lat += (S.lat - S.cam.lat) * kc; S.cam.lng += (S.lng - S.cam.lng) * kc;
  S.cam.z += ((S.boat ? -.4 - .3 * Math.min(1, Math.abs(S.boat.v) / S.boat.vmax) : S.car ? -.35 - .45 * Math.min(1, Math.abs(S.car.v) / 60) : SK.on ? -.5 * Math.min(1, S.v / 12) : -.16 * rig.jogW - .38 * rig.sprintW) - S.cam.z) * Math.min(1, dt * 2.5);
  { const fz = feetZ(), falling = !S.boat && !S.car && !S.cl && S.y * MAN_K > 2, tgt = S.boat || S.car ? 0 : falling ? fz : S.fl;   // cadendo dall'alto la telecamera scende insieme al personaggio
    S.camE = (S.camE || 0) + (tgt - (S.camE || 0)) * Math.min(1, dt * (falling ? 14 : 4)); }
  { const tp = !SKY.on && !FP.on && !HOUSE.in && !BIA.in && !SHIP.in && !PON.in && !S.pass && !S.cl && (S.drv || (!S.boat && !S.car)); { const am = !!(GUN.adsOn && S.gun && !FP.on); if (am !== !!S.amOn){ S.amOn = am; document.documentElement.classList.toggle("gtvAimTP", am); } }
    if (tp !== !!S.tpOn){ S.tpOn = tp; document.documentElement.classList.toggle("gtvTP", tp); if (tp) $("#xhair").style.top = ((TP.yS ?? .5) * 100).toFixed(2) + "%"; } }
  if (SKY.on){ skyTick(dt, ix, iy); if (SKY.on) camSet(skyCam(), now); else camSet(chaseCam(), now); }
  else if (FP.on) camSet(fpCam(), now);
  else if (!HOUSE.in && !BIA.in && !SHIP.in && !PON.in) camSet(chaseCam(), now);
  else { let c = [S.cam.lng, S.cam.lat], z = S.zoom + S.cam.z;   // dentro casa e nel Biasin: visuale dall'alto di prima
    if (S.chF !== 36.87){ S.chF = 36.87; S.chMode = null; try{ map.transform.fov = 36.87; }catch(e){} }
    if (S.camE > .05){ const pr = S.pitch * Math.PI / 180, q = gmOff(S.cam, S.yaw, S.camE * Math.tan(pr)); c = [q.lng, q.lat];
      const tr = map.transform, ppm = 512 * 2 ** z / (40075016.7 * Math.cos(S.lat * Math.PI / 180)), D0 = (tr.cameraToCenterDistance || 1000) / ppm;
      z -= Math.log2(1 + S.camE / (Math.cos(pr) * D0)); }
    camSet({ center: c, bearing: S.yaw, pitch: S.pitch, zoom: z }, now); }
  map.triggerRepaint();
  if (DU) waterTick(); else { boatsTick(now / 1000); waterTick(); boardTick(); }
  // destinazione: colonna viola nel mondo e distanza
  if (S.wp){ const k = gmM(S.lat), e = (S.wp.lng - S.lng) * k.x, n = (S.wp.lat - S.lat) * k.y, d = Math.hypot(e, n);
    beam.visible = d > 6 && !S.wp.taxi; beam.position.set(e, 0, -n);
    if (d < 6){ S.wp = null; S.route = null; store.set("ln_gtv_wp", null); radarWp(); hint("Sei arrivato a destinazione"); }
    else if (now - S.wpT > 400){ S.wpT = now; $("#wpd").textContent = d < 1000 ? Math.round(d) + " m" : (d / 1000).toFixed(1) + " km"; } }
  else beam.visible = false;
  if (now - S.radT > 250){ S.radT = now; radarTick(); }
  // indicatori
  let kmh = Math.round(S.v * 3.6);
  if (S.boat) kmh = Math.round(Math.abs(S.boat.v) * 3.6);
  if (S.car) kmh = Math.round(Math.abs(S.car.v) * 3.6);
  if (kmh !== S.kmh){ S.kmh = kmh; $("#sp").firstChild.nodeValue = kmh + " km/h"; }
  { const md = S.boat ? "A BORDO" : S.car ? "IN AUTO" : S.cl ? CL_LBL[S.cl.st] : S.swim ? (kmh < 1 ? "A GALLA" : "NUOTA") : SK.on ? (kmh < 1 ? "FERMO" : "SKATE") : S.y > 0 ? (S.vy < -6 ? "CADUTA" : "SALTO") : kmh < 1 ? "FERMO" : S.v > rig.VS * SPD ? "SCATTO" : S.v > 3 ? "CORSA" : "CAMMINA"; if (md !== S.md){ S.md = md; $("#mode").textContent = md; } }
  // fotogrammi al secondo (per misurare la fluidità)
  S.fpsN = (S.fpsN || 0) + 1; if (now - (S.fpsT || 0) > 1000){ const fps = Math.round(S.fpsN * 1000 / (now - (S.fpsT || now - 1000))), q = v => Math.round(v / Math.max(1, S.fpsN));
    $("#fps").textContent = fps + " fps"; $("#perf").textContent = `mappa ${q(PERF.map - PERF.me - PERF.d3)} · 3D ${q(PERF.d3)} · tu ${q(PERF.me)} · gioco ${q(PERF.js)} · app ${Math.round(PERF.long)} ms` + (SLOW.ms && now - SLOW.t < 10000 ? ` · lento: ${SLOW.n} ${Math.round(SLOW.ms)}` : "");
    S.fpsLast = fps; LOG.acc = LOG.acc || { n: 0, f: 0, min: 999, map: 0, d3: 0, me: 0, js: 0, app: 0 }; const A = LOG.acc;
    A.n++; A.f += fps; A.min = Math.min(A.min, fps); A.map += q(PERF.map - PERF.me - PERF.d3); A.d3 += q(PERF.d3); A.me += q(PERF.me); A.js += q(PERF.js); A.app += PERF.long;
    if (A.n >= 10){ logRow("riassunto 10 s", A.app / A.n, { fps: Math.round(A.f / A.n), fpsMin: A.min, mappa: Math.round(A.map / A.n), d3: Math.round(A.d3 / A.n), tu: Math.round(A.me / A.n), gioco: Math.round(A.js / A.n), pr: PR, q: Q.l, gpu: gpuName(), cpu: navigator.hardwareConcurrency || null, ua: /Android[^;)]*/.exec(navigator.userAgent)?.[0] }); LOG.acc = null; }
    for (const k in PERF) PERF[k] = 0; S.fpsN = 0; S.fpsT = now; perfWrap3d(); slowWrap();
    if (playing && now - (S.resT || 0) > 2500){ S.resT = now; autoRes(fps); } }
}
// scheda grafica nel registro: «SwiftShader» = Chrome sta disegnando col processore (accelerazione hardware spenta)
function gpuName(){ if (gpuName.v === undefined){ gpuName.v = null; try{ const gl = renderer.getContext(), x = gl.getExtension("WEBGL_debug_renderer_info"); gpuName.v = String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)).slice(0, 80); }catch(e){} } return gpuName.v; }
requestAnimationFrame(frame);
window.GTV = { S, map, walkable, bits };   // per le prove

/* ---------- radar e mappa grande (come GTA) ----------
   Il radar piccolo è disegnato a mano su un canvas con le stesse tessere delle collisioni (acqua, case, ponti): costa quasi niente.
   La mappa grande (MapLibre) si crea solo la prima volta che la apri e quando è chiusa non disegna. */
const RAD = $("#radar"), RCV = $("#rcv"), RG = RCV.getContext("2d", { willReadFrequently: true }), RN = 96, RR = 210;   // 96×96 campioni, raggio 210 m (richiesta di Pietro: mappa più lontana, come Fortnite)
// il radar è un rettangolo (come la mappa di Fortnite): si disegna il quadrato e se ne vede la fascia centrale (altezza/larghezza = RV)
const RV = () => Math.min(1, (RAD.clientHeight || 1) / (RAD.clientWidth || 1));
const rOut = (u, v) => Math.abs(u) > .9 || Math.abs(v) > .9 * RV();
function rClamp(u, v){ const f = Math.min(1, .9 / Math.max(1e-6, Math.abs(u)), .9 * RV() / Math.max(1e-6, Math.abs(v))); return [u * f, v * f]; }
const RIMG = RG.createImageData(RN, RN), RTMP = document.createElement("canvas"); RTMP.width = RTMP.height = RN; const RTG = RTMP.getContext("2d", { willReadFrequently: true });
let RLAST = null;
const RCOL = { u: [44, 47, 52], g: [61, 65, 72], b: [108, 114, 124], w: [59, 111, 166], p: [154, 160, 168] };
function drawRadar(){ const _t0 = performance.now(); try{ return drawRadar_(); }finally{ const ms = performance.now() - _t0; slowNote("gioco:drawRadar", ms); } }
function drawRadar_(){
  const W = RCV.clientWidth || 122, dpr = Math.min(2, devicePixelRatio || 1);
  if (RCV.width !== Math.round(W * dpr)){ RCV.width = RCV.height = Math.round(W * dpr); }
  const k = gmM(S.lat), yr = S.yaw * Math.PI / 180, cy = Math.cos(yr), sy = Math.sin(yr), D = RIMG.data;
  // il fondo (acqua, case, ponti) si ricalcola solo se ti sei spostato di 2 m, hai girato la visuale di 2° o sono arrivate tessere nuove
  const moved = !RLAST || Math.hypot((S.lat - RLAST.lat) * k.y, (S.lng - RLAST.lng) * k.x) > 2 || Math.abs(((S.yaw - RLAST.yaw) % 360 + 540) % 360 - 180) > 2 || RLAST.n !== GMT.size;
  if (moved){ RLAST = { lat: S.lat, lng: S.lng, yaw: S.yaw, n: GMT.size };
  // conversione locale (piana) dei metri in pixel di tessera: niente log e tan per ogni campione
  const t0 = tileOf(S.lat, S.lng), n2 = 1 << GMT_Z, dfx = n2 / 360 / k.x, dfy = -n2 / 360 / k.x;
  let key = "", m = null;
  const BB0 = BASIN ? { e: (S.lng - BASIN.lng) * BASIN.kx, n: (S.lat - BASIN.lat) * BASIN.ky } : null;
  for (let j = 0; j < RN; j++) for (let i = 0; i < RN; i++){
    const u = (i + .5) / RN * 2 - 1, v = 1 - (j + .5) / RN * 2;   // u a destra, v in avanti (verso dove guarda la telecamera)
    const e = (u * cy + v * sy) * RR, nn = (v * cy - u * sy) * RR;
    const fx = t0.fx + e * dfx, fy = t0.fy + nn * dfy, tx = Math.floor(fx), ty = Math.floor(fy), kk = tx + "/" + ty;
    if (kk !== key){ key = kk; m = GMT.get(kk) || null; }
    let b = m ? m[Math.min(GMT_S - 1, Math.floor((fy - ty) * GMT_S)) * GMT_S + Math.min(GMT_S - 1, Math.floor((fx - tx) * GMT_S))] : null;
    if (BB0){ const x = e + BB0.e, y = nn + BB0.n, bb = BASIN.bb; if (x >= bb[0] && x <= bb[2] && y >= bb[1] && y <= bb[3] && pip([BASIN.P], x, y)) b = 1; }
    const c = b === null ? RCOL.u : (b & 4) ? RCOL.p : (b & 1) ? RCOL.w : (b & 2) ? RCOL.b : RCOL.g, o = (j * RN + i) * 4;
    D[o] = c[0]; D[o + 1] = c[1]; D[o + 2] = c[2]; D[o + 3] = 255;
  }
  RTG.putImageData(RIMG, 0, 0); }
  const s = RCV.width; RG.imageSmoothingEnabled = true; RG.drawImage(RTMP, 0, 0, s, s);
  // percorso del navigatore: linea viola (come il GPS di GTA)
  if (S.route && S.route.length > 1){ RG.save(); RG.strokeStyle = "#c13cff"; RG.lineWidth = s / 26; RG.lineJoin = RG.lineCap = "round"; RG.globalAlpha = .95; RG.beginPath();
    let on = false; for (let i = Math.max(0, (S.routeI || 0) - 1); i < S.route.length; i++){ const p = i === Math.max(0, (S.routeI || 0) - 1) ? S : S.route[i];
      const e = (p.lng - S.lng) * k.x, n = (p.lat - S.lat) * k.y; if (Math.hypot(e, n) > RR * 1.6 && on) break;
      const u = (e * cy - n * sy) / RR, v = (e * sy + n * cy) / RR, x = (u + 1) / 2 * s, y = (1 - v) / 2 * s; on ? RG.lineTo(x, y) : RG.moveTo(x, y); on = true; }
    RG.stroke(); RG.restore(); }
  if (BR.on) brRadar(s, k, cy, sy); if (DU) duRadar(s, k, cy, sy);
  // destinazione: dentro il radar la bandierina, fuori una freccia sul bordo (come GTA)
  if (S.wp){ const e = (S.wp.lng - S.lng) * k.x, n = (S.wp.lat - S.lat) * k.y;
    let u = (e * cy - n * sy) / RR, v = (e * sy + n * cy) / RR; const edge = rOut(u, v); if (edge) [u, v] = rClamp(u, v);
    const x = (u + 1) / 2 * s, y = (1 - v) / 2 * s; RG.fillStyle = "#c13cff"; RG.strokeStyle = "#fff"; RG.lineWidth = s / 60;
    RG.beginPath(); RG.arc(x, y, s / (edge ? 22 : 18), 0, 7); RG.fill(); RG.stroke(); }
  // cantieri: quadratino giallo con la C (sul bordo se lontani)
  for (const sh of DU ? [] : SHOPS){ const e = (sh.lng - S.lng) * k.x, n = (sh.lat - S.lat) * k.y; if (Math.hypot(e, n) > 3000) continue;
    let u = (e * cy - n * sy) / RR, v = (e * sy + n * cy) / RR; [u, v] = rClamp(u, v);
    const x = (u + 1) / 2 * s, y = (1 - v) / 2 * s, z = s / 14; RG.fillStyle = "#ffc400"; RG.strokeStyle = "#111"; RG.lineWidth = s / 90; RG.fillRect(x - z, y - z, 2 * z, 2 * z); RG.strokeRect(x - z, y - z, 2 * z, 2 * z);
    RG.fillStyle = "#111"; RG.font = `900 ${Math.round(z * 1.5)}px system-ui`; RG.textAlign = "center"; RG.textBaseline = "middle"; RG.fillText("C", x, y + z * .1); }
  // distributori: goccia verde con la pompa (solo entro 1,5 km; sul bordo se fuori dal radar)
  for (const P of (PUMP.L || [])){ const e = (P.lng - S.lng) * k.x, n = (P.lat - S.lat) * k.y; if (Math.hypot(e, n) > 1500) continue;
    let u = (e * cy - n * sy) / RR, v = (e * sy + n * cy) / RR; [u, v] = rClamp(u, v);
    const x = (u + 1) / 2 * s, y = (1 - v) / 2 * s, z = s / 16; RG.fillStyle = "#12A361"; RG.strokeStyle = "#111"; RG.lineWidth = s / 90; RG.beginPath(); RG.arc(x, y, z, 0, 7); RG.fill(); RG.stroke();
    RG.fillStyle = "#111"; RG.fillRect(x - z * .38, y - z * .45, z * .5, z * .9); RG.fillRect(x + z * .12, y - z * .2, z * .32, z * .12); }
  for (const t of (TAB.L || [])){ const e = (t.lng - S.lng) * k.x, n = (t.lat - S.lat) * k.y; if (Math.hypot(e, n) > RR) continue; let u = (e * cy - n * sy) / RR, v = (e * sy + n * cy) / RR; const c = rClamp(u, v); if (Math.abs(c[0] - u) + Math.abs(c[1] - v) > .01) continue;
    const x = (u + 1) / 2 * s, y = (1 - v) / 2 * s, z = s / 22; RG.fillStyle = "#103a8c"; RG.fillRect(x - z, y - z, 2 * z, 2 * z); RG.fillStyle = "#fff"; RG.font = `900 ${Math.round(z * 1.7)}px system-ui`; RG.textAlign = "center"; RG.textBaseline = "middle"; RG.fillText("T", x, y + z * .1); }   // tabaccherie
  // armi sparse: puntini del colore dell'arma dentro il radar; col bordo bianco quelle sui tetti
  for (const w of WLOOT.list){ if (performance.now() < w.back) continue; const e = (w.lng - S.lng) * k.x, n = (w.lat - S.lat) * k.y; if (Math.abs(e) > RR || Math.abs(n) > RR) continue;
    const u = (e * cy - n * sy) / RR, v = (e * sy + n * cy) / RR; if (rOut(u, v)) continue; RG.fillStyle = "#" + ARMI[w.kind].col.toString(16).padStart(6, "0"); RG.strokeStyle = w.where === "tetto" ? "#fff" : "#111"; RG.lineWidth = s / 80; RG.beginPath(); RG.arc((u + 1) / 2 * s, (1 - v) / 2 * s, s / 42, 0, 7); RG.fill(); RG.stroke(); }
  // casa (livello 2): casetta bianca
  if (!DU){ const e = (HOME.lng - S.lng) * k.x, n = (HOME.lat - S.lat) * k.y; let u = (e * cy - n * sy) / RR, v = (e * sy + n * cy) / RR; [u, v] = rClamp(u, v);
    const x = (u + 1) / 2 * s, y = (1 - v) / 2 * s, z = s / 15; RG.fillStyle = "#fff"; RG.strokeStyle = "#111"; RG.lineWidth = s / 90; RG.beginPath(); RG.moveTo(x, y - z); RG.lineTo(x + z, y); RG.lineTo(x + z * .7, y); RG.lineTo(x + z * .7, y + z); RG.lineTo(x - z * .7, y + z); RG.lineTo(x - z * .7, y); RG.lineTo(x - z, y); RG.closePath(); RG.fill(); RG.stroke(); }
  // io al centro: freccia bianca nella direzione del personaggio rispetto alla visuale
  RG.save(); RG.translate(s / 2, s / 2); RG.rotate((S.hdg - S.yaw) * Math.PI / 180); const a = s / 13;
  RG.fillStyle = "#fff"; RG.strokeStyle = "#111"; RG.lineWidth = s / 90; RG.beginPath(); RG.moveTo(0, -a); RG.lineTo(a * .7, a * .8); RG.lineTo(0, a * .4); RG.lineTo(-a * .7, a * .8); RG.closePath(); RG.fill(); RG.stroke(); RG.restore();
}
let radar = null, meMk = null, wpMk = null, big = false;
const wpEl = document.createElement("div"); wpEl.className = "wp"; wpEl.innerHTML = '<svg viewBox="0 0 24 24"><path d="M6 21V4M6 4h11l-3 4 3 4H6"/></svg>';
function radarPaint(){
  const set = (id, k, v) => { try{ if (radar.getLayer(id)) radar.setPaintProperty(id, k, v); }catch(e){} };
  let ids = []; try{ ids = radar.getLayersOrder(); }catch(e){}
  ids.forEach(id => { const l = radar.getLayer(id); if (!l) return;
    if (l.type === "symbol" || /^(road_|tunnel_)/.test(id) || id === "building-3d" || /casing$/.test(id)) try{ radar.setLayoutProperty(id, "visibility", "none"); }catch(e){}
    if (/^bridge_/.test(id)) set(id, "line-color", "#9aa0a8");
    if (l.type === "fill" && /^(landuse|landcover|park)/.test(id)) set(id, "fill-color", /park|grass|wood/.test(id) ? "#4d6b45" : "#3d4148");
  });
  set("background", "background-color", "#3d4148"); set("water", "fill-color", "#3b6fa6");
  if (radar.getLayer("building")) radar.setLayerZoomRange("building", 13, 24);
  set("building", "fill-color", "#6c727c"); set("building", "fill-outline-color", "#575c65");
}
function bigMap(){
  if (radar) return radar;
  radar = new maplibregl.Map({ container: "rmap", style: STYLE_VECTOR, center: [S.lng, S.lat], zoom: 15.2, bearing: 0, pitch: 0, pixelRatio: 1,
    maxBounds: [[11.95, 45.12], [12.80, 45.68]], attributionControl: false, fadeDuration: 0, dragRotate: false, pitchWithRotate: false });
  radar.on("style.load", radarPaint);
  try{ radar.touchZoomRotate.disableRotation(); }catch(e){}
  const meEl = document.createElement("div"); meEl.className = "me"; meEl.innerHTML = '<svg viewBox="0 0 24 24"><path d="M12 2l7 19-7-4-7 4z"/></svg>';
  meMk = new maplibregl.Marker({ element: meEl, rotationAlignment: "map" }).setLngLat([S.lng, S.lat]).addTo(radar);
  SHOPS.forEach(sh => { const el = document.createElement("div"); el.className = "shopMk"; el.innerHTML = "<b>C</b><span>" + sh.name + "</span>"; sh.mk = new maplibregl.Marker({ element: el }).setLngLat([sh.lng, sh.lat]).addTo(radar);
    el.addEventListener("click", ev => { ev.stopPropagation(); setDest({ lat: sh.lat, lng: sh.lng, name: sh.name }); setTimeout(closeBig, 350); }); });
  { const el = document.createElement("div"); el.className = "shopMk homeMk"; el.innerHTML = "<b>⌂</b><span>Casa · " + HOME.civ + "</span>"; HOMEM.mk = new maplibregl.Marker({ element: el }).setLngLat([HOME.lng, HOME.lat]).addTo(radar);
    el.addEventListener("click", ev => { ev.stopPropagation(); setDest({ lat: HOME.lat, lng: HOME.lng, name: "Casa" }); setTimeout(closeBig, 350); }); }
  (TAB.L || []).forEach(t => { const el = document.createElement("div"); el.className = "shopMk tabMk"; el.innerHTML = "<b>T</b><span>Tabaccheria</span>"; new maplibregl.Marker({ element: el }).setLngLat([t.lng, t.lat]).addTo(radar);
    el.addEventListener("click", ev => { ev.stopPropagation(); const p = t.f ? gmOff(t.f.C, t.f.out, 1) : t; setDest({ lat: p.lat, lng: p.lng, name: "Tabaccheria" }); setTimeout(closeBig, 350); }); });
  // distributori sulla mappa grande (tocco = navigatore fin lì)
  pumpList().forEach(P => { const el = document.createElement("div"); el.className = "shopMk pumpMk"; el.innerHTML = "<b>⛽</b><span>" + esc2(P.nome) + "</span>"; new maplibregl.Marker({ element: el }).setLngLat([P.lng, P.lat]).addTo(radar);
    el.addEventListener("click", ev => { ev.stopPropagation(); setDest({ lat: P.lat, lng: P.lng, name: P.nome }); setTimeout(closeBig, 350); }); });
  radar.on("click", e => {
    setDest({ lat: e.lngLat.lat, lng: e.lngLat.lng, name: "" });
    setTimeout(closeBig, 350);
  });
  radarWp();
  return radar;
}
function radarWp(){
  if (radar){ if (S.wp){ if (!wpMk) wpMk = new maplibregl.Marker({ element: wpEl, anchor: "bottom-left" }); wpMk.setLngLat([S.wp.lng, S.wp.lat]).addTo(radar); } else if (wpMk) wpMk.remove(); }
  $("#wpbox").style.display = S.wp ? "flex" : "none";
}
radarWp();
function radarTick(){
  if (big){ if (meMk){ meMk.setLngLat([S.lng, S.lat]); meMk.setRotation(S.hdg); } return; }
  drawRadar(); $("#rnorth").style.transform = `rotate(${-S.yaw}deg)`;
}
function openBig(){ document.documentElement.classList.add("gtvBig"); hint("Tocca la mappa per segnare la destinazione", 2600);
  big = true; RAD.classList.add("big"); S.jx = S.jy = 0; S.keys = {};
  const r = bigMap(); requestAnimationFrame(() => { r.resize(); r.jumpTo({ center: [S.lng, S.lat], bearing: 0, zoom: 15.2 }); meMk.setLngLat([S.lng, S.lat]); meMk.setRotation(S.hdg); });
}
function closeBig(){ big = false; RAD.classList.remove("big"); document.documentElement.classList.remove("gtvBig"); radarTick(); }
$("#rtap").addEventListener("click", () => { if (!big && playing && !DU) openBig(); });
$("#rclose").addEventListener("click", e => { e.stopPropagation(); closeBig(); });
$("#rme").addEventListener("click", e => { e.stopPropagation(); if (radar) radar.easeTo({ center: [S.lng, S.lat], zoom: 16, duration: 500 }); });
$("#rwpx").addEventListener("click", e => { e.stopPropagation(); S.wp = null; S.route = null; store.set("ln_gtv_wp", null); radarWp(); RLAST = null; });
addEventListener("keydown", e => { if (e.code === "KeyM" && !DU){ big ? closeBig() : openBig(); } if (e.code === "Escape" && big) closeBig(); });

/* ---------- 3D di Naviga solo vicino al personaggio (distanza visiva) ---------- */
function cull3d(){
  if (!EMB) return;
  try{
    if (typeof SAL === "undefined" || !SAL.site || typeof salAll !== "function") return;
    const k = gmM(S.lat);
    salAll().forEach(z => { const st = SAL.site[z.id]; if (!st || !st.group || !z.box) return;
      const cx = (z.box[0] + z.box[2]) / 2, cy = (z.box[1] + z.box[3]) / 2, rx = (z.box[2] - z.box[0]) / 2 * k.x, ry = (z.box[3] - z.box[1]) / 2 * k.y;
      const d = Math.max(0, Math.hypot((cx - S.lng) * k.x, (cy - S.lat) * k.y) - Math.hypot(rx, ry));
      st.group.visible = d < Q.cull; });
  }catch(e){}
}
if (EMB) setInterval(cull3d, 700);

/* ---------- la darsena della Misericordia con le barche 3D di meBarca ---------- */
const FLEET_NPC = [
  { noAvatar: true, name: "Cofano MT 530", bbCat: "Cofani", bbBrand: "Mardegan / Cantiere MT", model: "Cofano MT 530", colorHull: "#ffffff", colorStripe: "#1fb5a8", colorDeck: "#c89b62", engType: "Fuoribordo", engBrand: "Yamaha", engModel: "F70", hp: 70, parts: { deck: true, pl: true, ws: false }, liftType: "Manuale" },
  { noAvatar: true, name: "Tullio Abbate Ritmo Mare", bbBrand: "Tullio Abbate", model: "Ritmo Mare", colorHull: "#1d3f8a", colorStripe: "#ffffff", engType: "Fuoribordo", engBrand: "Mercury", engModel: "90 2 tempi", hp: 90, parts: {} },
  { noAvatar: true, name: "Taxi Vizianello", bbCat: "Taxi veneziano", bbBrand: "Cantiere Vizianello", model: "Taxi Vizianello", parts: {} },
  { noAvatar: true, name: "Patana Studioplast", bbCat: "Barche da lavoro e trasporto (targa RV)", bbBrand: "Patente / Patana / Patantone", model: "Patana Studioplast", colorHull: "#1f4fbf", colorStripe: "#141516", engType: "Fuoribordo", engBrand: "Yamaha", engModel: "F40", hp: 40, parts: {} },
  { noAvatar: true, name: "Cofano MT 530", bbCat: "Cofani", bbBrand: "Mardegan / Cantiere MT", model: "Cofano MT 530", colorHull: "#f4efe6", colorStripe: "#8c2d19", colorDeck: "#c89b62", engType: "Fuoribordo", engBrand: "Yamaha", engModel: "F40", hp: 40, parts: { deck: true, pl: false, ws: false }, liftType: "Manuale" }
];
// barche da lavoro e di servizio dalle foto di Pietro (modelli mbMototopo, mbFinanza, mbSpazzatura in app.js). `disl` = scafo dislocante:
// niente trim, planata né salti di prua, spunto e virata lenti. Pesi, CV e velocità stimati (~22, ~20 e ~95 km/h)
const SND_DIESEL = { t: 4, cyl: 6, idle: 650, max: 6000, rough: .55, dark: .95 };
const LAVORO = {
  topo: { noAvatar: true, name: "Mototopo veneziano", bbCat: "Barche da lavoro e trasporto (targa RV)", bbBrand: "Mototopo / Topone (8-14 m)", model: "Mototopo veneziano", engType: "Entrobordo diesel", hp: 130, tank0: 150, fuel0: 150, drive: { kg: 5500, C: 145, hp: 130, trim: 1, disl: true, snd: SND_DIESEL }, parts: {} },
  spazz: { noAvatar: true, name: "Barca della spazzatura", bbCat: "Barche da lavoro e trasporto (targa RV)", bbBrand: "Mezzi di servizio / tecnici", model: "Barca della spazzatura", engType: "Entrobordo diesel", hp: 160, tank0: 200, fuel0: 200, drive: { kg: 11000, C: 168, hp: 160, trim: 1, disl: true, snd: SND_DIESEL }, parts: {} },
  gdf: { noAvatar: true, name: "Guardia di Finanza", bbCat: "Motoscafetti, Lancini e Barchini", bbBrand: "Tullio Abbate", model: "Guardia di Finanza", engType: "Fuoribordo", engBrand: "Mercury", engModel: "Verado 275", hp: 275, tank0: 150, fuel0: 150, drive: { kg: 1750, C: 245, hp: 275, trim: 6, snd: { t: 4, cyl: 6, idle: 650, max: 6000, rough: .25, dark: .6 } }, parts: {} },
  vvf: { noAvatar: true, name: "Vigili del Fuoco", bbCat: "Barche da lavoro e trasporto (targa RV)", bbBrand: "Mezzi di servizio / tecnici", model: "Barca dei Vigili del Fuoco", engType: "Entrobordo diesel", hp: 370, tank0: 200, fuel0: 200, drive: { kg: 4800, C: 230, hp: 370, trim: 3, snd: SND_DIESEL }, parts: {} }
};
// dove stanno (richiesta di Pietro): i mototopi al Tronchetto e allo scalo fluviale, la Finanza davanti alle sue caserme, la spazzatura anche all'isola
// ecologica di Sacca Fisola, disposta come nella foto dall'alto. Ormeggi [lat, lng, rotta] calcolati sulle rive vere di OpenStreetMap.
LAVORO.topo.zona = { R: 200, p: [[45.4411, 12.3079], [45.4415, 12.3138]] };
LAVORO.gdf.zona = { R: 170, p: [[45.4279, 12.3421], [45.4421, 12.3307], [45.4377, 12.3287], [45.4389, 12.3361]] };
const PARK = { T: 0, tpl: {}, mt: null, mtD: {}, sp: {
  spazz: [[45.425898, 12.312916, 346.0], [45.425907, 12.312954, 345.5], [45.425754, 12.313033, 339.9], [45.425761, 12.313075, 341.6], [45.425643, 12.313088, 344.1], [45.42565, 12.31313, 342.2], [45.425529, 12.313143, 66.0], [45.425256, 12.313246, 165.3], [45.425076, 12.313119, 3.4], [45.424999, 12.312848, 82.0], [45.424956, 12.312796, 268.5], [45.424928, 12.312793, 268.5], [45.4249, 12.312793, 268.5], [45.424873, 12.312794, 268.5], [45.424846, 12.312795, 268.5], [45.424923, 12.31259, 252.9], [45.426016, 12.312846, 337.8]],
  topo: [[45.441095, 12.307054, 120.1], [45.441052, 12.307018, 120.1], [45.441244, 12.30718, 120.8], [45.441201, 12.307144, 120.8], [45.441396, 12.30731, 120.2], [45.441353, 12.307274, 120.2], [45.441527, 12.30735, 119.9], [45.441484, 12.307315, 119.9], [45.441266, 12.313857, 83.0], [45.441291, 12.313852, 83.0], [45.441255, 12.31373, 83.0], [45.44128, 12.313725, 83.0], [45.441277, 12.313984, 83.0], [45.441302, 12.313979, 83.0]],
  vvf: [[45.434882, 12.326152, 177.4], [45.434884, 12.326237, 177.4], [45.434891, 12.326448, 177.4]],
  gdf: [[45.4279, 12.341858, 359.8], [45.427981, 12.341858, 359.8], [45.4422, 12.330808, 109.4], [45.442227, 12.330699, 109.4], [45.437628, 12.328792, 152.0], [45.438934, 12.3363, 169.0]] } };
// caserme, commissariati e comandi (OpenStreetMap, amenity=police): i vigili stanno solo qui attorno
const POLIZIA = [[45.440295, 12.304471], [45.427176, 12.31712], [45.442875, 12.309645], [45.42409, 12.324931], [45.433994, 12.323673], [45.438198, 12.318051], [45.437788, 12.320977], [45.443238, 12.321704],
  [45.445512, 12.326568], [45.43161, 12.331886], [45.43778, 12.329337], [45.442431, 12.330913], [45.432519, 12.337421], [45.42777, 12.341703], [45.436836, 12.344219], [45.438966, 12.336894], [45.434361, 12.343105],
  [45.442675, 12.338456], [45.426544, 12.361415], [45.456301, 12.352744], [45.455989, 12.351745], [45.428457, 12.380794]];
/* barche ormeggiate di PARK: si aggiungono la prima volta che passi entro 450 m, una ogni 0,25 s. Vicino il modello vero (cloni che dividono la stessa
   geometria), lontano una copia leggera; si rubano come quelle della darsena e affondate tornano al loro posto. */
function parkTick(now){
  if (NOST || !EMB || !LOD.im || now - PARK.T < 250) return; PARK.T = now; const k = gmM(S.lat);
  for (const t in PARK.sp){ const L = PARK.sp[t], i = L.findIndex(q => Math.hypot((q[0] - S.lat) * k.y, (q[1] - S.lng) * k.x) < 450); if (i < 0) continue;
    let P = PARK.tpl[t]; if (!P){ const m = boatModel(LAVORO[t]); P = PARK.tpl[t] = { m, geo: m && lodGeo(m, .16) }; return; } if (!P.m){ PARK.sp[t] = []; return; }
    const [lat, lng, h] = L.splice(i, 1)[0]; parkAdd(P, LAVORO[t], lat, lng, h); return; }
  parkMT(now); }
function parkAdd(P, sp, lat, lng, h){
    const g = new THREE.Group(), u = P.m.userData, dv = Object.assign({}, u.drive), Bw = u.beam * BOAT_K; g.visible = false; WGRP.add(g);
    const B = { g, m: null, tpl: P.m, lat, lng, h, ph: (lat * 1e5 + lng * 3e4) % 6, L: u.len * BOAT_K, Bw, name: sp.name, pier: null, deck: (u.hy || .5) * BOAT_K, helm: u.helm, eng: null, home: { lat, lng, h }, spec: sp, spec0: sp, dv, dv0: Object.assign({}, dv),
      vmax: dv.C * Math.sqrt(dv.hp / dv.kg) / 3.6, v: 0, thr: 0, steer: 0, trim: 0, pitch: 0, roll: 0, porp: 0, full: true, noSave: true, tank: sp.tank0, fuel: sp.fuel0 };
    B.pier = [90, -90].map(a => gmOff(B, h + a, Bw / 2 + 1)).find(q => !waterOk(q)) || gmOff(B, h + 90, Bw / 2 + 1);
    if (P.geo){ B.far = new THREE.Mesh(P.geo, FAR_M); B.far.scale.setScalar(BOAT_K); B.far.visible = false; B.farR = Q.l ? FAR_R : 60; g.add(B.far); }
    boats.push(B); return B; }
/* un Cofano MT per ogni imbarcadero ACTV (richiesta di Pietro): ormeggiato lungo la riva subito oltre un capo del pontone, a portata di chi è a piedi. Il posto si
   cerca quando passi (tessere vere: acqua sotto tutto lo scafo, niente pontili, passerelle, ponti o altre barche); gli stessi modelli dei cofani della darsena. */
function mtPosto(o, L, Bw){
  const k0 = gmM(SAL_O.lat), kx = 111320 * Math.cos(SAL_O.lat * Math.PI / 180), ll = (e, n) => ({ lat: SAL_O.lat + n / 111320, lng: SAL_O.lng + e / kx }), b = (o.P ? 90 - o.P.rotation.y * 180 / Math.PI : o.b) * Math.PI / 180, ax = [Math.sin(b), Math.cos(b)];
  const altri = Object.values(ACTV_P).map(q => [q, 90 - q.P.rotation.y * 180 / Math.PI]).concat(Object.values(ACTV_PX).map(q => [q, q.b])).filter(([q]) => Math.hypot(q.c[0] - o.c[0], q.c[1] - o.c[1]) < 80);
  let buio = false;
  const libero = (e, n, h, u) => { const v = [u[1], -u[0]];
    for (let i = -4; i <= 4; i++) for (const j of [-1, 0, 1]){ const x = e + u[0] * i * (L / 2 + .3) / 4 + v[0] * j * (Bw / 2 + .15), y = n + u[1] * i * (L / 2 + .3) / 4 + v[1] * j * (Bw / 2 + .15), p = ll(x, y), q = bits(p); if (q === null){ buio = true; return false; } if (!(q & 1) || (q & 6)) return false;
      for (const [w, wb] of altri){ const r = wb * Math.PI / 180, dx = x - w.c[0], dy = y - w.c[1]; if (Math.abs(dx * Math.sin(r) + dy * Math.cos(r)) < w.lw / 2 + .4 && Math.abs(dx * Math.cos(r) - dy * Math.sin(r)) < 3.1) return false;
        if (w.pas){ const A = w.pas.A, B = w.pas.B, ux = B[0] - A[0], uy = B[1] - A[1], t = Math.max(0, Math.min(1, ((x - A[0]) * ux + (y - A[1]) * uy) / (ux * ux + uy * uy || 1))); if (Math.hypot(x - A[0] - ux * t, y - A[1] - uy * t) < 1.8) return false; } }
      if (i % 2 === 0 && (boats.some(B => Math.abs(B.lat - p.lat) < 3e-4 && !B.gone && boatDistP(B, p) < .9) || SLABS.some(s => s.hard && !s.pas && Math.abs(s.lat - p.lat) < 5e-4 && Math.abs(s.lng - p.lng) < 7e-4 && (() => { const r = (s.out || 0) * Math.PI / 180, K = gmM(p.lat), dx = (p.lng - s.lng) * K.x, dy = (p.lat - s.lat) * K.y; return Math.abs(dx * Math.sin(r) + dy * Math.cos(r)) < s.hl + .4 && Math.abs(dx * Math.cos(r) - dy * Math.sin(r)) < s.hw + .4; })()))) return false; }
    return true; };
  const sh = o.shore; if (sh && !sh.none && sh.d < 45){ const u = sh.u, n = sh.n, h = (Math.atan2(u[0], u[1]) * 180 / Math.PI + 360) % 360;
    for (let t = o.lw / 2 + L / 2 + 1.2; t < o.lw / 2 + 26; t += 1.2) for (const s of [1, -1]){ let best = null;
      for (let w = -7; w <= 5; w += .4){ const e = sh.p[0] + u[0] * t * s + n[0] * w, y = sh.p[1] + u[1] * t * s + n[1] * w; if (libero(e, y, h, u)) best = [e, y]; else if (best) break; if (buio) return null; }
      if (!best) continue; const q = ll(best[0] + n[0] * (Bw / 2 + 1.25), best[1] + n[1] * (Bw / 2 + 1.25)), f = ll(best[0] - n[0] * (Bw / 2 + 2.2), best[1] - n[1] * (Bw / 2 + 2.2)); if (!landOk(q) || !waterOk(f)) continue;
      return Object.assign(ll(best[0], best[1]), { h: s > 0 ? h : (h + 180) % 360, pier: q }); } }
  // niente riva comoda: in fila col pontone, si sale dal pontone
  for (const s of [1, -1]){ const d = o.lw / 2 + L / 2 + .75, e = o.c[0] + ax[0] * d * s, y = o.c[1] + ax[1] * d * s; if (libero(e, y, 0, ax)) return Object.assign(ll(e, y), { h: ((b * 180 / Math.PI) + (s > 0 ? 0 : 180) + 360) % 360, pier: ll(o.c[0] + ax[0] * (o.lw / 2 - .8) * s, o.c[1] + ax[1] * (o.lw / 2 - .8) * s) }); if (buio) return null; }
  return false; }
function parkMT(now){
  if (!PARK.mt || typeof ACTV_P === "undefined" || typeof SAL_O === "undefined") return; const D = PARK.mtD, kx = 111320 * Math.cos(SAL_O.lat * Math.PI / 180), e = (S.lng - SAL_O.lng) * kx, n = (S.lat - SAL_O.lat) * 111320;
  const T = [ACTV_P, ACTV_PX]; for (const X of T) for (const id in X){ if (D[id] === 1 || D[id] > now) continue; const o = X[id]; if (!o.pas || Math.hypot(o.c[0] - e, o.c[1] - n) > 210) continue;
    const i = [...id].reduce((a, c) => a * 31 + c.charCodeAt(0) | 0, 7) >>> 0, j = i % PARK.mt.length, m = PARK.mt[j]; if (!m){ D[id] = 1; return; }
    const q = mtPosto(o, m.userData.len * BOAT_K, m.userData.beam * BOAT_K); if (q === null){ D[id] = now + 3000; continue; } D[id] = 1; if (!q) return;
    parkAdd({ m, geo: LOD.geo && LOD.geo[j] }, FLEET[j], q.lat, q.lng, q.h).mt = id; boats[boats.length - 1].pier = q.pier; return; } }
const TAXI_SPEC = Object.assign({}, FLEET_NPC.find(b => /Taxi/.test(b.name)) || { name: "Taxi Vizianello", bbCat: "Taxi veneziano", bbBrand: "Cantiere Vizianello", model: "Taxi Vizianello", parts: {} }, { noAvatar: true });
// darsena: solo Cofani MT 530 con Yamaha F40, di colori diversi
const FLEET = [["#ffffff", "#1fb5a8"], ["#f4efe6", "#8c2d19"], ["#1d3f8a", "#ffffff"], ["#2a6a46", "#f2efe6"], ["#141516", "#d23a2a"], ["#b8182a", "#ffffff"]].map(([h, s], i) =>
  ({ noAvatar: true, name: "Cofano MT 530", bbCat: "Cofani", bbBrand: "Mardegan / Cantiere MT", model: "Cofano MT 530", colorHull: h, colorStripe: s, colorDeck: "#c89b62", engType: "Fuoribordo", engBrand: "Selva Marine", engModel: "Amberjack 25 E.F.I.", hp: 25, parts: { deck: true, pl: false, ws: false }, liftType: "Manuale" }));
/* Guida: velocità massima con la formula di Crouch per le carene plananti, V = C · √(CV / peso):
   C calibrato perché il Tullio Abbate Ritmo Mare con 60 CV faccia 70 km/h (C = 221 con 610 kg); i cofani e la patana hanno carene
   meno plananti (C più basso). Pesi in ordine di marcia con motore e pilota, valori stimati: si cambiano qui. */
const DRIVE = {
  "Cofano MT 530|70": { kg: 750, C: 282, hp: 70, trim: 6, snd: { t: 4, cyl: 4, idle: 750, max: 6000, rough: .25, dark: .5 } },        // Yamaha F70 4 tempi
  "Tullio Abbate Ritmo Mare|90": { kg: 640, C: 221, hp: 90, trim: 6, snd: { t: 2, cyl: 3, idle: 800, max: 6000, rough: .85, dark: .25 } }, // Mercury 90 2 tempi
  "Taxi Vizianello|": { kg: 2600, C: 190, hp: 220, trim: 5, snd: { t: 4, cyl: 6, idle: 650, max: 6000, rough: .45, dark: .9 } },          // entrobordo diesel
  "Patana Studioplast|40": { kg: 650, C: 140, hp: 40, trim: 5, snd: { t: 4, cyl: 3, idle: 850, max: 6000, rough: .3, dark: .45 } },      // Yamaha F40 4 tempi
  "Cofano MT 530|40": { kg: 700, C: 227, hp: 40, trim: 6, snd: { t: 4, cyl: 3, idle: 850, max: 6000, rough: .3, dark: .45 } },
  "Cofano MT 530|25": { kg: 672, C: 200, hp: 25, trim: 6, snd: { t: 4, cyl: 2, idle: 750, max: 6000, rough: .25, dark: .5 } }          // Selva Amberjack 25 (darsena)
};
const driveOf = b => b.drive || DRIVE[b.name + "|" + (b.hp || "")] || { kg: 700, C: 170, hp: +b.hp || 40, trim: 6 };
const boats = [];   // { g, lat, lng, h, ph, L, Bw, pier, deck, helm, eng, vmax, ... }
let PRE_BOATS = null;
// ancora della darsena: la fondamenta vicina a START (dove ti mette unstick all'inizio); la partita salvata si riprende dopo l'ormeggio
let DOCK_A = null; const SAVE0 = !!store.get("ln_gtv_save", null);
const DOCK = { g: null, lat: 0, lng: 0 };
const WOOD = [0x7a5a3a, 0x6e5034, 0x86643f, 0x5f452c], wm = c => new THREE.MeshStandardMaterial({ color: c });
// passerella di legno: tavole di traverso, due travi ai lati, pali sotto e bitte ogni 2,5 m (tutto si fonde poi in un pezzo)
function darsenaPier([x, z], out, len, w){
  const g = new THREE.Group(), r = out * Math.PI / 180, top = .1;
  g.position.set(x, 0, z); g.rotation.y = -r;   // lunghezza lungo -z locale = verso il largo
  const pl = .2 * MAN_K, n = Math.floor(len / pl);
  for (let i = 0; i < n; i++){ const b = new THREE.Mesh(new THREE.BoxGeometry(w, .05, pl * .86), wm(WOOD[(i * 7) % 4])); b.position.set(0, top - .025, len / 2 - (i + .5) * pl); g.add(b); }
  [-1, 1].forEach(s => { const t = new THREE.Mesh(new THREE.BoxGeometry(.12 * MAN_K, .14, len), wm(0x4a3622)); t.position.set(s * (w / 2 - .06 * MAN_K), top - .1, 0); g.add(t); });
  for (let d = -len / 2 + .3; d <= len / 2; d += 2.5) [-1, 1].forEach(s => {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(.09 * MAN_K, .1 * MAN_K, 1.6, 8), wm(0x3d2c1c)); p.position.set(s * (w / 2 - .02), top - .6 - .2, d); g.add(p);
    if (d > -len / 2 + 2){ const bt = new THREE.Mesh(new THREE.CylinderGeometry(.07 * MAN_K, .09 * MAN_K, .25 * MAN_K, 8), wm(0x2e2a26)); bt.position.set(s * (w / 2 - .06 * MAN_K), top + .12 * MAN_K, d); g.add(bt); } });
  return g;
}
// bricola veneziana: tre pali di rovere legati in cima con la fascia di ferro, la punta a diamante
// bricola come quelle di Naviga (richiesta di Pietro): tre pali di legno grossi, dritti e legati, con la testa colorata (`BRIC_P`, testa a parte in `bricCaps`)
const BRIC_P = [[0, .48, 0], [.41, -.24, .6], [-.41, -.24, .6]], BRIC_R = .28, BRIC_TOP = .6;   // [x, z, quanto è più basso del palo centrale]
function darsenaBricola([x, z], seed, noTop){
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = seed * 1.3;
  const H = BRIC_H, R = BRIC_R;
  for (const [px, pz, dn] of BRIC_P){ const h = H - dn - BRIC_TOP;
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(R, R, h + 1.5, 10), wm(0x7a5230)); pole.position.set(px, (h + 1.5) / 2 - 1.5, pz); g.add(pole);
    const wet = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.03, R * 1.03, .5, 10), wm(0x3a3a2a)); wet.position.set(px, .15, pz); g.add(wet);   // alghe sul pelo dell'acqua
    if (!noTop){ const top = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.05, R * 1.05, BRIC_TOP, 10), wm(0x4a1410)); top.position.set(px, h + BRIC_TOP / 2, pz); g.add(top); } }
  const band = new THREE.Mesh(new THREE.CylinderGeometry(.8, .8, .3, 16), wm(0x2b2b2b)); band.position.y = H * .63; g.add(band);   // legatura di ferro
  return g;
}
// le tre teste in un solo disegno bianco: il colore (testa scura o colore del segnale) arriva per ogni bricola dalle copie
function bricCaps(){ const parts = BRIC_P.map(([px, pz, dn]) => new THREE.CylinderGeometry(BRIC_R * 1.05, BRIC_R * 1.05, BRIC_TOP, 10).translate(px, BRIC_H - dn - BRIC_TOP / 2, pz));
  const pos = [], nor = [], idx = []; let off = 0;
  parts.forEach(gm => { const P = gm.attributes.position, N = gm.attributes.normal, I = gm.index;
    for (let k = 0; k < P.count; k++){ pos.push(P.getX(k), P.getY(k), P.getZ(k)); nor.push(N.getX(k), N.getY(k), N.getZ(k)); }
    for (let k = 0; k < I.count; k++) idx.push(I.getX(k) + off); off += P.count; });
  const G = new THREE.BufferGeometry(); G.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); G.setIndex(idx); return G; }
function boatModel(b){
  if (typeof mbModel !== "function") return null;
  const keep = (typeof MB !== "undefined") ? MB.env : null;
  try{ if (typeof MB !== "undefined") MB.env = null;
    const gen = b.engBrand === "Selva Marine" && !/ritmo|vizianello|taxi/i.test((b.model || "") + " " + (b.name || ""));
    const bb = gen ? Object.assign({}, b, { engBrand: "Yamaha", engModel: "", hp: Math.max(30, Math.min(90, +b.hp || 40)) }) : b;
    const m = mbModel(THREE, Object.assign({ id: "gtv" + Math.random(), bb: 1 }, bb)); if (gen) selvaCowl(m);
    // sulla mappa niente riflessi né vernice lucida (venivano neri), come in Naviga
    m.traverse(o => { const mt = o.material; if (!mt || o.isSprite) return; (Array.isArray(mt) ? mt : [mt]).forEach(x => { x.envMap = null; if ("clearcoat" in x) x.clearcoat = 0;
      if (x.metalness > .5){ x.metalness = .5; x.roughness = Math.max(x.roughness, .3); } x.needsUpdate = true; }); });
    const box = new THREE.Box3().setFromObject(m), helm = m.userData.helm || null;
    // il fuoribordo si stacca e si fonde a parte, appeso al suo perno sullo specchio di poppa: così si inclina col trim e gira con lo sterzo
    let E = null; m.traverse(o => { if (!E && o.userData && o.userData.ob) E = o; });
    let piv = null;
    if (E && E.parent){ const par = E.parent; m.updateMatrixWorld(true); const M0 = E.matrix.clone(); par.remove(E);
      piv = new THREE.Group(); piv.name = "engPiv"; piv.position.copy(E.position); piv.quaternion.copy(E.quaternion); E.position.set(0, 0, 0); E.quaternion.identity(); E.updateMatrixWorld(true);
      const eb = bake(E); piv.add(eb); piv.userData.grip = E.userData.grip ? E.userData.grip.clone() : null; }
    // il pilota (avatar di meBarca) si stacca e si fonde a parte: così si può colpire e, ucciso, sparisce dalla barca
    let pil = null; { const av = []; m.traverse(o => { if (o.isMesh && o.userData && o.userData.part === "avatar") av.push(o); });
      if (av.length){ m.updateMatrixWorld(true); const pg = new THREE.Group(); m.add(pg); av.forEach(o => pg.attach(o)); m.remove(pg); pg.updateMatrixWorld(true);
        const pb = new THREE.Box3().setFromObject(pg); pil = bake(pg); pil.name = "pilot"; pil.userData.box = pb; } }
    let lamp = null; m.updateMatrixWorld(true); m.traverse(o => { if (o.userData && o.userData.lampB){ const v = m.worldToLocal(o.getWorldPosition(new THREE.Vector3())); lamp = [v.x, v.y, v.z]; } });   // lampeggiante blu della sirena
    const via = viaTake(m), out = bake(m); out.add(via); if (piv) out.add(piv); if (pil) out.add(pil);
    out.userData.len = box.max.x - box.min.x; out.userData.beam = box.max.z - box.min.z; out.userData.hy = Math.max(.35, box.min.y + (box.max.y - box.min.y) * .5);
    out.userData.lamp = lamp; out.userData.helm = helm; out.userData.eng = piv; out.userData.drive = driveOf(b);
    return out;
  }catch(e){ console.warn("barca", b.name, e); return null; }
  finally{ if (typeof MB !== "undefined") MB.env = keep; }
}
// una barca ferma è fatta di centinaia di pezzi: si fondono in un pezzo per materiale (da centinaia di disegni a pochi per fotogramma)
function bake(root){
  // tutti i pezzi a tinta unita diventano una sola geometria con il colore nei vertici e un solo materiale leggero (Lambert);
  // i pezzi con immagine o trasparenti si fondono per immagine/opacità
  root.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), groups = new Map(), keep = [], cc = new THREE.Color();
  root.traverse(o => {
    if (o.isSprite || o.isPoints || o.isLine){ keep.push(o); return; }
    if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || !o.visible) return;
    const mt = Array.isArray(o.material) ? o.material[0] : o.material; if (!mt || mt.visible === false) return;
    let geo = o.geometry.clone(); geo.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld));
    if (geo.index) geo = geo.toNonIndexed();
    if (!geo.attributes.normal) geo.computeVertexNormals();
    const tex = mt.map || null, tr = !!mt.transparent && (mt.opacity ?? 1) < .99;
    const key = tex ? "t" + tex.uuid + (tr ? "a" + mt.opacity : "") : tr ? "a" + (mt.opacity).toFixed(2) + (mt.color ? mt.color.getHexString() : "") : "vc";
    Object.keys(geo.attributes).forEach(a => { if (!(a === "position" || a === "normal" || (tex && a === "uv"))) geo.deleteAttribute(a); });
    if (tex && !geo.attributes.uv) return;
    if (key === "vc"){ cc.copy(mt.color || cc.set(0xffffff)); if (mt.emissive && mt.emissiveIntensity) cc.add(mt.emissive.clone().multiplyScalar(Math.min(1, mt.emissiveIntensity) * .6));
      const n = geo.attributes.position.count, a = new Float32Array(n * 3); for (let k = 0; k < n; k++){ a[k * 3] = cc.r; a[k * 3 + 1] = cc.g; a[k * 3 + 2] = cc.b; }
      geo.setAttribute("color", new THREE.BufferAttribute(a, 3)); }
    if (!groups.has(key)) groups.set(key, { mt, tex, tr, geos: [] }); groups.get(key).geos.push(geo);
  });
  const G = new THREE.Group();
  groups.forEach(({ mt, tex, tr, geos }, key) => {
    const mat = key === "vc" ? new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })
      : new THREE.MeshLambertMaterial({ map: tex, color: mt.color ? mt.color.clone() : 0xffffff, transparent: tr, opacity: tr ? mt.opacity : 1, side: THREE.DoubleSide, depthWrite: !tr });
    const merged = mergeGeometries(geos, false);
    if (merged) G.add(new THREE.Mesh(merged, mat)); else geos.forEach(x => G.add(new THREE.Mesh(x, mat)));
  });
  keep.forEach(o => { const c = o.clone(); c.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld)); G.add(c); });
  return G;
}
// trova la riva vicino al personaggio e ormeggia le barche in fila nell'acqua, parallele alla fondamenta
function moorBoats(){ const _t0 = performance.now(); try{ return moorBoats_(); }finally{ const ms = performance.now() - _t0; slowNote("gioco:moorBoats", ms); } }
/* Darsena della Misericordia com'è davvero (foto e OpenStreetMap): tre pontili galleggianti paralleli (way 234555251, 234555248, 234555249)
   che vanno dalla fondamenta verso nord-ovest, il pontile di bordo a est e a nord (way 234555253), il chiosco ottagonale sulla fondamenta.
   Barche: solo Cofani MT 530 con Yamaha F40 di colori diversi, di poppa al pontile, ai due lati, con una fila di pali d'ormeggio oltre la prua.
   Le barche lontane sono una sola copia leggera per colore (InstancedMesh, ~1/10 dei triangoli, meshoptimizer); vicino a te quella vera. */
const DARS_FINGERS = [[[45.444647, 12.335718], [45.445203, 12.334607]], [[45.444872, 12.335926], [45.445418, 12.334823]], [[45.445287, 12.335895], [45.445685, 12.335089]]];
const DARS_EDGE = [[45.444927, 12.336224], [45.445299, 12.336433], [45.445928, 12.335333], [45.445685, 12.335089], [45.445418, 12.334823], [45.445203, 12.334607], [45.445122, 12.334526], [45.445194, 12.334389]];
const DARS_SHORE = [[45.444564, 12.335567], [45.444647, 12.335718], [45.444872, 12.335926], [45.444927, 12.336224]];
const DARS_O = { lat: 45.4452, lng: 12.3354 }, DARS_K = gmM(45.4452);
const dxy = ([la, lo]) => [(lo - DARS_O.lng) * DARS_K.x, (la - DARS_O.lat) * DARS_K.y];
const LOD = { lists: [], g: null, geo: [], T: 0 };
function basinHas(p){ if (!BASIN) return false; const x = (p.lng - BASIN.lng) * BASIN.kx, y = (p.lat - BASIN.lat) * BASIN.ky, b = BASIN.bb;
  if (x < b[0] || x > b[2] || y < b[1] || y > b[3]) return false; return pip([BASIN.P], x, y); }
const bearOf = (a, b) => { const k = gmM(a.lat); return (Math.atan2((b.lng - a.lng) * k.x, (b.lat - a.lat) * k.y) * 180 / Math.PI + 360) % 360; };
const distOf = (a, b) => { const k = gmM(a.lat); return Math.hypot((b.lng - a.lng) * k.x, (b.lat - a.lat) * k.y); };
// copia leggera di un modello di barca: tutte le parti a tinta unita fuse e semplificate
function lodGeo(tpl, q){
  try{ if (!MeshoptSimplifier.supported) return null; tpl.updateMatrixWorld(true); const inv = tpl.matrixWorld.clone().invert(), parts = [];
    tpl.traverse(o => { if (!o.isMesh || !o.geometry.attributes.color) return; const g = o.geometry.clone(); g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld));
      Object.keys(g.attributes).forEach(a => { if (a !== "position" && a !== "color") g.deleteAttribute(a); }); parts.push(g.index ? g.toNonIndexed() : g); });
    if (!parts.length) return null; let g = mergeGeometries(parts, false); g = mergeVertices(g, 1e-3);
    const idx = new Uint32Array(g.index.array), pos = new Float32Array(g.attributes.position.array);
    const tgt = Math.min(idx.length, 3 * Math.round(Math.max(450, idx.length * (q || .045)) / 3));
    const [out] = MeshoptSimplifier.simplifySloppy(idx, pos, 3, null, tgt, .06);
    g.setIndex(new THREE.BufferAttribute(out, 1)); g.computeVertexNormals(); g.computeBoundingSphere(); return g;
  }catch(e){ console.warn("lod", e); return null; }
}
// barche lontane (NPC, gondole, taxi) come copia leggera, solo coi livelli Android: il modello pieno (17-40 mila triangoli) solo entro FAR_R
const FAR_R = 34, FAR_M = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
function farMake(B, geo){ if (!Q.l || !B || !B.m || B.far) return geo; geo = geo || lodGeo(B.m); if (!geo) return null;
  B.far = new THREE.Mesh(geo, FAR_M); B.far.scale.setScalar(BOAT_K); B.far.visible = false; B.g.add(B.far); return geo; }
function farShow(B, d){ if (!B.far) return; const R = B.farR || FAR_R, f = d > (B.isFar ? R - 4 : R) && !B.dead && !B.sink && B !== S.boat && !FP.on; B.isFar = f; B.far.visible = f; if (B.m) B.m.visible = !f; }
function darsenaKiosk(){   // chiosco ottagonale col tetto a punta, come quello sulla fondamenta della darsena
  const g = new THREE.Group(), R = 2.1, W = wm(0xeae4d8), D = wm(0x4a3a2c), T = wm(0x5b4636);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(R + .25, R + .25, .25, 8), wm(0xb9b2a5)); base.position.y = .12; g.add(base);
  for (let i = 0; i < 8; i++){ const a = i / 8 * Math.PI * 2 + Math.PI / 8, p = new THREE.Mesh(new THREE.BoxGeometry(.14, 2.3, .14), D); p.position.set(Math.cos(a) * R, 1.4, Math.sin(a) * R); g.add(p); }
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(R - .05, R - .05, 1.05, 8, 1, true), W); wall.position.y = .78; g.add(wall);
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(R - .08, R - .08, 1.1, 8, 1, true), wm(0x8fb3c0)); glass.position.y = 1.85; g.add(glass);
  const eave = new THREE.Mesh(new THREE.CylinderGeometry(R + .45, R + .45, .16, 8), D); eave.position.y = 2.6; g.add(eave);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(R + .45, 1.5, 8), T); roof.position.y = 3.43; g.add(roof);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(.13, 8, 6), wm(0xc9a646)); tip.position.y = 4.25; g.add(tip);
  return g;
}
function moorBoats_(){
  if (DU) return true; if (BR.on) return brPlace();
  const cro = boats.filter(B => B.cro); if (boats.length > cro.length || !EMB) return true;
  cro.forEach(B => boats.splice(boats.indexOf(B), 1));   // il tender del traghetto va in fondo: i posti della darsena (chiavi `d:`) restano gli stessi
  try{ return moorDars_(); }finally{ boats.push(...cro); }
}
function moorDars_(){
  const tpls = (PRE_BOATS || FLEET.map(boatModel)); PRE_BOATS = null; PARK.mt = tpls; if (!tpls.some(Boolean)) return true;
  // acqua forzata: dentro il pontile di bordo e fino alla fondamenta (allargata di 6 m verso il largo)
  { const pts = DARS_SHORE.map(dxy).concat(DARS_EDGE.slice(1).map(dxy)); const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cy = pts.reduce((s, p) => s + p[1], 0) / pts.length;
    const P = pts.map((p, i) => { if (i < DARS_SHORE.length) return p; const dx = p[0] - cx, dy = p[1] - cy, d = Math.hypot(dx, dy) || 1; return [p[0] + dx / d * 6, p[1] + dy / d * 6]; });
    const bb = [1e9, 1e9, -1e9, -1e9]; P.forEach(([x, y]) => { bb[0] = Math.min(bb[0], x); bb[1] = Math.min(bb[1], y); bb[2] = Math.max(bb[2], x); bb[3] = Math.max(bb[3], y); });
    BASIN = { lat: DARS_O.lat, lng: DARS_O.lng, kx: DARS_K.x, ky: DARS_K.y, P, bb }; WATER.lat = 1e3; WATER.tried = false; RLAST = null; }
  const D = new THREE.Group(), A = DARS_O, loc = q => [(q.lng - A.lng) * DARS_K.x, -(q.lat - A.lat) * DARS_K.y];
  const pierSeg = (a, b, w) => { const pa = { lat: a[0], lng: a[1] }, pb = { lat: b[0], lng: b[1] }, len = distOf(pa, pb), out = bearOf(pa, pb), c = gmOff(pa, out, len / 2);
    PIERS.push({ lat: c.lat, lng: c.lng, out, hl: len / 2 + .3, hw: w / 2 }); D.add(darsenaPier(loc(c), out, len + .6, w)); return { pa, pb, len, out }; };
  // pontile di bordo (più largo) e i tre pontili delle barche
  for (let i = 0; i + 1 < DARS_EDGE.length; i++) pierSeg(DARS_EDGE[i], DARS_EDGE[i + 1], 2.4);
  const fingers = DARS_FINGERS.map(([a, b]) => pierSeg(a, b, 2));
  // chiosco sulla fondamenta, accanto all'inizio del pontile di bordo
  { const q = gmOff({ lat: DARS_EDGE[0][0], lng: DARS_EDGE[0][1] }, 230, 4); const kz = darsenaKiosk(); const [x, z] = loc(q); kz.position.set(x, 0, z); D.add(kz); }
  const dk = bake(D); scene.add(dk); DOCK.g = dk; DOCK.lat = A.lat; DOCK.lng = A.lng;
  // posti barca: ogni 2,6 m sui due lati, di poppa al pontile; pali d'ormeggio oltre la prua tra un posto e l'altro
  const TL = tpls.find(Boolean), L = TL.userData.len * BOAT_K, Bw = TL.userData.beam * BOAT_K, PITCH = Math.max(2.6, Bw + .9);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const poles = [];
  fingers.forEach((F, fi) => {
    for (let s = 5; s <= F.len - 4; s += PITCH) for (const side of [-1, 1]){
      const ax = gmOff(F.pa, F.out, s), h = (F.out + 90 * side + 360) % 360, gap = 1 + .45;
      if (s + PITCH <= F.len - 4) poles.push(gmOff(gmOff(F.pa, F.out, s + PITCH / 2), h, gap + L + .7));
      if (rnd() > .66) continue;
      const v = Math.floor(rnd() * tpls.length) % tpls.length, tpl = tpls[v] || TL, c = gmOff(ax, h, gap + L / 2);
      // il modello vero si clona solo quando la barca ti è vicina (`boatEnsure`): clonarle tutte all'avvio costava 3-15 s sul telefono
      const g = new THREE.Group(); g.visible = false; WGRP.add(g);
      const dv = Object.assign({}, tpl.userData.drive || { kg: 700, C: 227, hp: 40, trim: 6 });
      boats.push({ g, m: null, tpl, eng: null, lat: c.lat, lng: c.lng, h, ph: rnd() * 6, L, Bw, name: "Cofano MT 530", pier: ax, deck: (tpl.userData.hy || .5) * BOAT_K,
        helm: tpl.userData.helm, home: { lat: c.lat, lng: c.lng, h }, spec: FLEET[v], spec0: FLEET[v], dv, dv0: Object.assign({}, dv), vmax: dv.C * Math.sqrt(dv.hp / dv.kg) / 3.6,
        v: 0, thr: 0, steer: 0, trim: 0, pitch: 0, roll: 0, porp: 0, lodV: v, full: false });
    } });
  // pali d'ormeggio (un solo disegno)
  // due taxi da rubare: ormeggiati di fianco al pontile di bordo, lato interno della darsena (tratto lungo a nord-est)
  { const tt = PRE_TAXI || boatModel(TAXI_SPEC); PRE_TAXI = null;
    if (tt){ const a = { lat: DARS_EDGE[1][0], lng: DARS_EDGE[1][1] }, b = { lat: DARS_EDGE[2][0], lng: DARS_EDGE[2][1] }, out = bearOf(a, b), inn = (out + 270) % 360;
      const TL = tt.userData.len * BOAT_K, TB = tt.userData.beam * BOAT_K, dv0 = Object.assign({}, tt.userData.drive || driveOf(TAXI_SPEC));
      [22, 22 + TL + 6].forEach((s, i) => { const ax = gmOff(a, out, s + TL / 2), c = gmOff(ax, inn, 1.2 + TB / 2 + .35);
        const m = i ? tt.clone(true) : tt; m.scale.setScalar(BOAT_K); const g = new THREE.Group(); g.add(m); g.visible = false; WGRP.add(g);
        const eng = m.getObjectByName("engPiv"), h = (out + 180) % 360;
        boats.push({ g, m, lat: c.lat, lng: c.lng, h, ph: rnd() * 6, L: TL, Bw: TB, name: "Taxi Vizianello", pier: gmOff(ax, inn, .3), deck: (tt.userData.hy || .5) * BOAT_K,
          helm: tt.userData.helm, eng, home: { lat: c.lat, lng: c.lng, h }, spec: TAXI_SPEC, spec0: TAXI_SPEC, dv: Object.assign({}, dv0), dv0, vmax: dv0.C * Math.sqrt(dv0.hp / dv0.kg) / 3.6,
          v: 0, thr: 0, steer: 0, trim: 0, pitch: 0, roll: 0, porp: 0, full: true, tank: 150, fuel: 150 }); }); } }
  { const pm = new THREE.InstancedMesh(new THREE.CylinderGeometry(.09, .11, 4.4, 6), wm(0x3a2d22), poles.length), M = new THREE.Matrix4();
    poles.forEach((q, i) => { const [x, z] = loc(q); M.makeTranslation(x, .9, z); pm.setMatrixAt(i, M); }); pm.frustumCulled = false; dk.add(pm); }
  // copie leggere per colore
  LOD.g = new THREE.Group(); WGRP.add(LOD.g); LOD.lists = tpls.map(() => []);
  boats.forEach(B => { if (B.lodV != null) LOD.lists[B.lodV].push(B); });   // i taxi non hanno copie leggere
  LOD.im = tpls.map((tpl, v) => { const geo = LOD.geo[v] || (tpl && lodGeo(tpl)); const n = LOD.lists[v].length; if (!geo || !n) return null;
    const im = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true }), n); im.frustumCulled = false; LOD.g.add(im); LOD.lists[v].forEach((B, i) => { B.lodI = i; }); return im; });
  DARS = { lat: DARS_SHORE[2][0], lng: DARS_SHORE[2][1], out: fingers[1].out };
  // partita nuova: si parte sul pontile centrale, guardando lungo il pontile (anche punto d'arrivo del tasto DARSENA)
  { const F = fingers[1], p = gmOff(F.pa, F.out, 14); DARS_P = { lat: p.lat, lng: p.lng, h: F.out }; }
  // ogni partita (anche con un salvataggio) comincia qui, nello stesso punto e con la stessa visuale del tasto DARSENA (richiesta di Pietro)
  if (!BR.on && !CRO.on && !CRO.done){ S.lat = DARS_P.lat; S.lng = DARS_P.lng; S.hdg = S.yaw = DARS_P.h; S.fl = 0; S.y = S.vy = 0; S.camT = 0; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } WATER.lat = 1e3; WATER.tried = false; }
  try{ gondDarsena(); let a = null, c = null; boats.forEach(B => { if (B.gond) a = farMake(B, a); else if (B.lodI == null && /taxi/i.test(B.name || "")) c = farMake(B, c); }); }catch(e){ console.warn(e); }
  return true;
}
// barche vere vicino a te (al massimo 12 entro 26 m, più quella che guidi), le altre copie leggere ferme al loro posto
function boatEnsure(B){
  if (!B || B.m || !B.tpl) return; const tpl = B.tpl, m = tpl.clone(true); m.scale.setScalar(BOAT_K); B.g.add(m); B.m = m;
  const eng = m.getObjectByName("engPiv"); if (eng && tpl.userData.eng && tpl.userData.eng.userData.grip) eng.userData.grip = tpl.userData.eng.userData.grip.clone(); B.eng = eng;
}
function lodTick(now){
  if (!LOD.im || now - LOD.T < 300) return; LOD.T = now; const k = gmM(S.lat);
  const near = boats.map(B => [Math.hypot((B.lat - S.lat) * k.y, (B.lng - S.lng) * k.x), B]).filter(([d]) => d < 26).sort((a, b) => a[0] - b[0]).slice(0, Q.lod).map(x => x[1]);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), sc = new THREE.Vector3(BOAT_K, BOAT_K, BOAT_K), z0 = new THREE.Vector3(0, 0, 0), P = new THREE.Vector3();
  let mk = 0; boats.forEach(B => { B.full = B === S.boat || !!B.sink || near.includes(B) || B.lodI == null || !LOD.im[B.lodV];
    if (B.full && !B.m && B.tpl && (B === S.boat || mk++ < 2)) boatEnsure(B); if (B.full && !B.m) B.full = false;
    if (B.lodI == null || !LOD.im[B.lodV]) return;
    const kk = DARS_K, x = (B.lng - DARS_O.lng) * kk.x, y = (B.lat - DARS_O.lat) * kk.y;
    q.setFromAxisAngle(up, (90 - B.h) * Math.PI / 180); P.set(x, .02, -y); M.compose(P, q, B.full || B.gone ? z0 : sc); LOD.im[B.lodV].setMatrixAt(B.lodI, M); });
  LOD.im.forEach(im => { if (im) im.instanceMatrix.needsUpdate = true; });
}
function lodPos(){ if (!LOD.g) return; const k = gmM(S.lat); LOD.g.position.set((DARS_O.lng - S.lng) * k.x, 0, -(DARS_O.lat - S.lat) * k.y); }
const WATER = { g: null, lat: 0, lng: 0, mat: new THREE.MeshLambertMaterial({ color: 0x2f7d86, transparent: true, opacity: .93, depthWrite: false }),
  occ: new THREE.MeshBasicMaterial({ colorWrite: false }), wall: new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }) };
WATER.mat.polygonOffset = true; WATER.mat.polygonOffsetFactor = -1;
// per i ponticelli di app.js: c'è acqua qui? (null = tessera non ancora pronta); i ponti contano come acqua
window.GTV_WET = (lat, lng) => { const p = { lat, lng }, b = bits(p); if (b === null) return null; return !!(b & 1) || basinHas(p); };
/* ---------- terra e acqua vettoriali (richiesta di Pietro: niente quadrati di griglia, rive e calli non seghettate) ----------
   I contorni veri: poligoni dell'acqua delle tessere z14 (OpenStreetMap, gli stessi che la mappa disegna), più la darsena (BASIN) e la darsena
   interna del Biasin, uniti e ritagliati al riquadro di 200 m con polygon-clipping (MIT). Terra = riquadro − acqua; prati (zone verdi di app.js)
   tolti dal pavimento. Triangolati (earcut di three.js); l'ombra di contatto sta in una piccola tela del materiale del pavimento (`WATER.aoU`).
   Le rive: muro lungo il contorno dell'acqua e cordolo di pietra chiara di 0,5 m sulla terra. Stessi poligoni per sapere se si nuota (`inWater`).
   Se le tessere non ci sono tutte → null e si usa la griglia (marching squares smussato, come prima). */
function vecGather(k, B){
  if (!map.getSource("openmaptiles")) return null;
  const need = new Set(); for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]]){ const t = tileOf(S.lat + dy * (B + 4) / k.y, S.lng + dx * (B + 4) / k.x); need.add(t.tx + "/" + t.ty); }
  const tk = f => { const v = f._vectorTileFeature || {}, z = f._z ?? v._z, x = f._x ?? v._x, y = f._y ?? v._y; return z === GMT_Z && x !== undefined ? x + "/" + y : null; };
  const lat0 = S.lat, lng0 = S.lng, loc = ([lo, la]) => [(lo - lng0) * k.x, (la - lat0) * k.y], M = B + 2;
  const seen = new Set(), polys = [], inBox = R => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of R[0]){ if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return !(x1 < -M || x0 > M || y1 < -M || y0 > M); };
  for (const sl of ["water", "building"]){ if (sl === "building" && [...need].every(t => seen.has(t))) break; let F = []; try{ F = map.querySourceFeatures("openmaptiles", { sourceLayer: sl }); }catch(e){ return null; }
    for (const f of F){ const key = tk(f); if (!key || !need.has(key)) continue; seen.add(key); if (sl !== "water") continue;
      const g = f.geometry, P = g && (g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : null); if (!P) continue;
      for (const rings of P){ if (!rings[0] || rings[0].length < 4) continue; const R = rings.map(r => r.map(loc)); if (inBox(R)) polys.push(R); } } }
  if ([...need].some(t => !seen.has(t))) return null;   // tessere non ancora caricate
  if (BASIN) polys.push([BASIN.P.map(([x, y]) => loc([BASIN.lng + x / BASIN.kx, BASIN.lat + y / BASIN.ky])).concat([loc([BASIN.lng + BASIN.P[0][0] / BASIN.kx, BASIN.lat + BASIN.P[0][1] / BASIN.ky])])]);
  if (cavBits({ lng: 12.3264, lat: 45.4348 }) !== null && CAV.o && VVF.det){ const Q = (a, b, c, d) => polys.push([[[a, c], [b, c], [b, d], [a, d], [a, c]].map(([x, z]) => loc(vvfLL(x, z)))]); Q(2.6, 32.7, -10.6, -1); VVF.arc.forEach(c => Q(c - 2.55, c + 2.55, -1.2, 1.2)); }
  if (BIA.A && BIA.g){ const c = [[3.6, -3], [9.4, -3], [9.4, 19.5], [3.6, 19.5], [3.6, -3]].map(([x, d]) => { const q = biaWorld(x, d); return loc([q.lng, q.lat]); }); polys.push([c]); }
  const VN = typeof window.VERDE_NEAR === "function" ? window.VERDE_NEAR(lat0, lng0, M + 30) : null;
  const greens = VN ? VN.map(rs => rs.map(r => r.map(loc))).filter(inBox) : [];
  return { polys, greens, M, lat: lat0, lng: lng0 };
}
// unione e differenza nel lavoratore (acqua-worker.js); senza lavoratore, qui
const AQW = { w: null, id: 0, pend: null, res: null, fail: false };
function vecRequest(gq){
  if (!AQW.w && !AQW.fail){ try{ AQW.w = new Worker(new URL("./acqua-worker.js?v=1", import.meta.url), { type: "module" });
      AQW.w.onmessage = e => { const d = e.data; if (!AQW.pend || d.id !== AQW.pend.id) return; const gq = AQW.pend.gq; AQW.pend = null;
        if (d.r){ AQW.res = { gq, r: d.r }; WATER.lat = 1e3; WATER.tried = false; } else console.warn("acqua vettoriale", d.err); };
      AQW.w.onerror = () => { AQW.fail = true; AQW.w = null; AQW.pend = null; }; }catch(e){ AQW.fail = true; } }
  if (AQW.w){ if (AQW.pend && performance.now() - AQW.pend.t < 4000) return; const id = ++AQW.id; AQW.pend = { id, gq, t: performance.now() }; AQW.w.postMessage({ id, polys: gq.polys, greens: gq.greens, M: gq.M }); return; }
  try{ AQW.res = { gq, r: vecClip(gq.polys, gq.greens, gq.M) }; }catch(e){ console.warn("acqua vettoriale", e); }
}
function vecMesh(gq, r){
  const { W, L, Gn } = r, M = gq.M;
  // triangoli in coordinate della scena (x = est, z = −nord), sempre con la faccia in su
  const tri = (MP, out) => { for (const poly of MP){ const rings = poly.map(rr => rr.slice(0, -1).map(([x, y]) => new THREE.Vector2(x, y))); if (rings[0].length < 3) continue;
      let faces; try{ faces = THREE.ShapeUtils.triangulateShape(rings[0], rings.slice(1)); }catch(e){ continue; } const all = [].concat(...rings);
      for (const [a, b, c] of faces){ const A = all[a], Bv = all[b], Cv = all[c]; if (!A || !Bv || !Cv) continue;
        const ar = (Bv.x - A.x) * (Cv.y - A.y) - (Bv.y - A.y) * (Cv.x - A.x);
        if (ar > 0) out.push(A.x, 0, -A.y, Bv.x, 0, -Bv.y, Cv.x, 0, -Cv.y); else out.push(A.x, 0, -A.y, Cv.x, 0, -Cv.y, Bv.x, 0, -Bv.y); } } };
  const Wp = [], Lp = [], Gp = []; tri(W, Wp); tri(L, Lp); tri(Gn, Gp);
  // contorni dell'acqua senza i lati sul bordo del riquadro: per muri e cordolo; lato dell'acqua dall'orientamento dell'anello
  const shore = [], onBox = (a, b) => (Math.abs(a[0]) > M - .01 && Math.abs(b[0]) > M - .01 && Math.sign(a[0]) === Math.sign(b[0])) || (Math.abs(a[1]) > M - .01 && Math.abs(b[1]) > M - .01 && Math.sign(a[1]) === Math.sign(b[1]));
  for (const poly of W) poly.forEach((rr, ri) => { const p = rr.slice(0, -1), n = p.length; if (n < 3) return; let A2 = 0; for (let i = 0, j = n - 1; i < n; j = i++) A2 += p[j][0] * p[i][1] - p[i][0] * p[j][1];
    const left = (ri === 0) === (A2 > 0);   // l'acqua sta a sinistra del verso dell'anello?
    shore.push({ p, left, skip: p.map((a, i) => onBox(a, p[(i + 1) % n])) }); });
  return { Wp, Lp, Gp, W, shore, M };
}
// i contorni veri per questo punto: pronti (dal lavoratore, per un punto entro 20 m da qui) o null (si chiedono e intanto si usa la griglia)
function waterVec(k, B){
  if (AQW.pend && performance.now() - AQW.pend.t < 4000 && !AQW.res) return null;
  const R = AQW.res; if (R && Math.abs((R.gq.lat - S.lat) * k.y) < 20 && Math.abs((R.gq.lng - S.lng) * k.x) < 20){ AQW.res = null; const v = vecMesh(R.gq, R.r); v.lat = R.gq.lat; v.lng = R.gq.lng; return v; }
  const gq = vecGather(k, B); if (gq) vecRequest(gq);
  if (AQW.res){ const R2 = AQW.res; AQW.res = null; const v = vecMesh(R2.gq, R2.r); v.lat = R2.gq.lat; v.lng = R2.gq.lng; return v; }   // fatto subito qui (senza lavoratore)
  return null;
}
function waterBuild(){ const _t0 = performance.now(); try{ return waterBuild_(); }finally{ const ms = performance.now() - _t0; slowNote("gioco:waterBuild", ms); } }
function waterBuild_(){
  const N = 100, C = 2, half = N * C / 2, P = [];   // 200 × 200 m a celle di 2 m
  // prima i contorni veri (poligoni); il riquadro si centra dove sono stati presi (al massimo 20 m da qui)
  const VEC = waterVec(gmM(S.lat), half), O = VEC ? { lat: VEC.lat, lng: VEC.lng } : { lat: S.lat, lng: S.lng }, k = gmM(O.lat);
  // in attesa dei poligoni dal lavoratore: si tiene la maglia di prima se copre ancora (niente griglia rifatta per niente)
  if (!VEC && AQW.pend && WATER.g && Math.hypot((WATER.lng - S.lng) * k.x, (WATER.lat - S.lat) * k.y) < 70) return;
  // lettura veloce delle tessere attorno: la longitudine è lineare, la latitudine lo è a meno di pochi cm su 200 m (prima un logaritmo e una tangente per ognuno dei ~120 mila campioni)
  const T0 = tileOf(O.lat, O.lng), dX = (1 << GMT_Z) / 360 / k.x, dY = tileOf(O.lat + 1e-3, O.lng).fy - T0.fy, dYm = dY / (1e-3 * k.y); let mx = null, my = null, mt = null;
  const nearB = !!BASIN && Math.hypot((BASIN.lng - O.lng) * k.x, (BASIN.lat - O.lat) * k.y) < 700, q = { lat: 0, lng: 0 };
  const bitF = (e, n) => { if (nearB){ q.lat = O.lat + n / k.y; q.lng = O.lng + e / k.x; if (basinHas(q)) return 1; }
    const fx = T0.fx + e * dX, fy = T0.fy + n * dYm, tx = Math.floor(fx), ty = Math.floor(fy); if (tx !== mx || ty !== my){ mx = tx; my = ty; mt = GMT.get(tx + "/" + ty) || null; } if (!mt) return null;
    return mt[Math.min(GMT_S - 1, Math.floor((fy - ty) * GMT_S)) * GMT_S + Math.min(GMT_S - 1, Math.floor((fx - tx) * GMT_S))]; };
  if (!LAG.off){   // onde di laguna (spente): apertura di ogni cella
  const WET = new Uint8Array(N * N), D = new Float32Array(N * N).fill(1e9), Q = [];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ const b = bitF(-half + (i + .5) * C, half - (j + .5) * C);
    const w = b !== null && (b & 1) && !(b & 4); WET[j * N + i] = w ? 1 : 0; if (b !== null && !(b & 1)){ D[j * N + i] = 0; Q.push(j * N + i); } }
  for (let q = 0; q < Q.length; q++){ const c = Q[q], i = c % N, j = (c / N) | 0, dv = D[c] + C;   // distanza a passi di 2 m (4 direzioni, poi un po' corretta)
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= N || jj >= N) continue; const cc = jj * N + ii; if (D[cc] > dv){ D[cc] = dv; Q.push(cc); } } }
  const OPEN = new Float32Array(N * N); for (let c = 0; c < N * N; c++) if (WET[c]) OPEN[c] = Math.max(0, Math.min(1, (D[c] * .85 - LAG.d0) / LAG.d1));
  WATER.open = OPEN; WATER.N = N; WATER.C = C;
  // le onde stanno su quadrati di 4 m (2 × 2 celle) tutti aperti; quelle celle escono dal piano piatto
  const SW = new Uint8Array(N * N);
  for (let j = 0; j < N; j += 2) for (let i = 0; i < N; i += 2){ const c = j * N + i; if (OPEN[c] && OPEN[c + 1] && OPEN[c + N] && OPEN[c + N + 1]) SW[c] = SW[c + 1] = SW[c + N] = SW[c + N + 1] = 1; }
  lagBuild(N, C, half, OPEN, SW); }
  // rive dritte: campo «acqua» ai vertici (media di 3 × 3 campioni a ±0,9 m, i ponti contano come acqua) e quadrati che marciano a quota 0,5
  const V = N + 1, F = VEC ? null : new Float32Array(V * V);
  const wetAt = (e, n) => { const b = bitF(e, n); if (b !== null && (b & 1)) return 1;
    if (BIA.A && BIA.g){ q.lat = O.lat + n / k.y; q.lng = O.lng + e / k.x; const Lb = biaLocal(q); if (Lb.x > 3.6 && Lb.x < 9.4 && Lb.d > -3 && Lb.d < 19.5) return 1; } return 0; };
  if (!VEC) for (let j = 0; j < V; j++) for (let i = 0; i < V; i++){ const e = -half + i * C, n = half - j * C; let a = 0; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) a += wetAt(e + di * .9, n + dj * .9); F[j * V + i] = a / 9; }
  const Wp = [], Lp = [], Gp = [], SG = [], X = i => -half + i * C, Z = j => -(half - j * C);
  // prati (aree verdi di app.js): lì niente masegni, resta l'erba della mappa
  const GT = !VEC && typeof window.VERDE_TEST === "function" ? window.VERDE_TEST(O.lat, O.lng, half + 20) : null, GR = new Uint8Array(N * N), BL = new Uint8Array(N * N);
  // e niente masegni sopra gli edifici (né dove la tessera non c'è ancora): lì si vede quello che disegna la mappa, così il pavimento non copre mai una casa
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ const e = -half + (i + .5) * C, n = half - (j + .5) * C, la = O.lat + n / k.y, lo = O.lng + e / k.x;
    const b = bitF(e, n), bld = b !== null && (b & 2) && !(b & 5); BL[j * N + i] = bld ? 1 : 0;
    GR[j * N + i] = GT && GT(la, lo) ? 2 : (b === null || bld) ? 1 : 0; }   // 2 = prato, 1 = edificio o tessera non pronta
  const fan = (pp, out) => { for (let t = 1; t + 1 < pp.length; t++){ const A = pp[0], B = pp[t], D = pp[t + 1];
    // sempre con la faccia in su (come i rettangoli pieni): prima i triangoli delle celle sulla riva giravano al contrario, non si disegnavano e restava il fondo scuro della mappa
            if ((B[1] - A[1]) * (D[0] - A[0]) - (B[0] - A[0]) * (D[1] - A[1]) >= 0) out.push(A[0], 0, A[1], B[0], 0, B[1], D[0], 0, D[1]); else out.push(A[0], 0, A[1], D[0], 0, D[1], B[0], 0, B[1]); } };
  // contorni veri se pronti, se no la griglia di 2 m qui sotto (marching squares smussato)
  if (VEC){ for (const [src, dst] of [[VEC.Wp, Wp], [VEC.Lp, Lp], [VEC.Gp, Gp]]) for (let t = 0; t < src.length; t++) dst.push(src[t]); }
  WATER.vec = VEC ? { lat: O.lat, lng: O.lng, kx: k.x, ky: k.y, M: VEC.M, W: VEC.W.map(poly => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of poly[0]){ if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return { R: poly, bb: [x0, y0, x1, y1] }; }) } : null;
  WATER.F = VEC ? null : { F, V, C, half, lat: O.lat, lng: O.lng, kx: k.x, ky: k.y };   // senza poligoni: si nuota dove la griglia disegna l'acqua
  if (!VEC) for (let j = 0; j < N; j++){
    let rw = -1, rg = -1;   // file di quadrati tutti acqua / tutti prato unite in un rettangolo; la terra va a quadrati (servono i vertici per l'ombra di contatto)
    for (let i = 0; i <= N; i++){
      let full = 0; if (i < N){ const c = [F[j * V + i], F[j * V + i + 1], F[(j + 1) * V + i + 1], F[(j + 1) * V + i]]; full = c.every(v => v >= .5) ? 1 : c.every(v => v < .5) ? -1 : 0;
        if (!full){ const P4 = [[X(i), Z(j), c[0]], [X(i + 1), Z(j), c[1]], [X(i + 1), Z(j + 1), c[2]], [X(i), Z(j + 1), c[3]]], wp = [], lp = [], cut = [];
          for (let t = 0; t < 4; t++){ const A = P4[t], B = P4[(t + 1) % 4]; (A[2] >= .5 ? wp : lp).push([A[0], A[1]]);
            if ((A[2] >= .5) !== (B[2] >= .5)){ const f = (.5 - A[2]) / (B[2] - A[2]), m = [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]; wp.push(m); lp.push(m); cut.push(m); } }
          // a filo d'acqua sempre pavimento (solo i prati restano erba): prima le celle «edificio» del bordo lasciavano triangoli scuri tra pavimento e cordolo
          fan(wp, Wp); fan(lp, GR[j * N + i] === 2 ? Gp : Lp);
          const fb = (px, pz) => { const u = Math.max(0, Math.min(1, (px - X(i)) / C)), v = Math.max(0, Math.min(1, (pz - Z(j)) / C)); return (c[0] * (1 - u) + c[1] * u) * (1 - v) + (c[3] * (1 - u) + c[2] * u) * v; };
          for (let t = 0; t + 1 < cut.length; t += 2){ const a = cut[t], b = cut[t + 1], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz) || 1, px = -dz / L, pz = dx / L, mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2;
            const land = fb(mx + px * .3, mz + pz * .3) < fb(mx - px * .3, mz - pz * .3) ? 1 : -1; SG.push({ a, b, lx: px * land, lz: pz * land }); } }
        else if (full === -1 && !GR[j * N + i]) fan([[X(i), Z(j)], [X(i + 1), Z(j)], [X(i + 1), Z(j + 1)], [X(i), Z(j + 1)]], Lp); }
      if (full === 1 && rw < 0) rw = i; if (full !== 1 && rw >= 0){ Wp.push(X(rw), 0, Z(j), X(rw), 0, Z(j + 1), X(i), 0, Z(j + 1), X(rw), 0, Z(j), X(i), 0, Z(j + 1), X(i), 0, Z(j)); rw = -1; }
      const g = i < N && GR[j * N + i], fg = full === -1 && g;
      if (fg && rg < 0) rg = i; if (!fg && rg >= 0){ Gp.push(X(rg), 0, Z(j), X(rg), 0, Z(j + 1), X(i), 0, Z(j + 1), X(rg), 0, Z(j), X(i), 0, Z(j + 1), X(i), 0, Z(j)); rg = -1; }
    }
  }
  // riva lisciata: i punti del taglio seguono la griglia di 2 m e fanno zig-zag; due passate di media coi vicini (0,5 sé + 0,25 per vicino),
  // applicate allo stesso punto in pavimento, acqua, prati, muro e cordolo, così non si aprono fessure
  const KEY = (x, z) => Math.round((x + half + 10) * 1000) * 1e6 + Math.round((z + half + 10) * 1000), PT = new Map();
  for (const sg of SG){ sg.ka = KEY(sg.a[0], sg.a[1]); sg.kb = KEY(sg.b[0], sg.b[1]); if (sg.ka === sg.kb) continue;
    let A = PT.get(sg.ka); if (!A) PT.set(sg.ka, A = { x: sg.a[0], z: sg.a[1], nb: [], nx: 0, nz: 0 }); let B = PT.get(sg.kb); if (!B) PT.set(sg.kb, B = { x: sg.b[0], z: sg.b[1], nb: [], nx: 0, nz: 0 });
    A.nb.push(sg.kb); B.nb.push(sg.ka); }
  for (let it = 0; it < 2; it++){ const nx = []; for (const P of PT.values()){ if (P.nb.length !== 2){ nx.push(P, P.x, P.z); continue; } const A = PT.get(P.nb[0]), B = PT.get(P.nb[1]); nx.push(P, P.x * .5 + (A.x + B.x) * .25, P.z * .5 + (A.z + B.z) * .25); }
    for (let t = 0; t < nx.length; t += 3){ nx[t].x = nx[t + 1]; nx[t].z = nx[t + 2]; } }
  if (PT.size) for (const arr of [Lp, Wp, Gp]) for (let t = 0; t < arr.length; t += 3){ const P = PT.get(KEY(arr[t], arr[t + 2])); if (P){ arr[t] = P.x; arr[t + 2] = P.z; } }
  if (WATER.g){ scene.remove(WATER.g); WATER.g.traverse(o => o.geometry && o.geometry.dispose()); WATER.g = null; }
  WATER.lat = O.lat; WATER.lng = O.lng; if (!Wp.length && !Lp.length) return;
  const G = new THREE.Group(), mk = (arr, mat, ro, y) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(arr, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = ro; m.position.y = y; G.add(m); return m; };
  // terra: pavimento in masegni (la stessa trachite del distributore delle Fondamente Nove) su fondamenta, campi e calli; nasconde anche l'acqua bassa
  // che passerebbe sotto la fondamenta. UV in metri assoluti (da 12,33/45,43), così rifacendo la maglia il disegno non salta
  { if (!WATER.pav){ const t = fnTex("mas"); WATER.pav = new THREE.MeshLambertMaterial({ map: t });
      // ombra di contatto da una piccola tela (un valore ogni 2 m, filtrata): vale anche sui triangoli grandi dei poligoni veri
      WATER.aoU = { aoTex: { value: null }, aoH: { value: 100 }, aoC: { value: 2 }, aoV: { value: 101 } };
      WATER.pav.onBeforeCompile = sh => { Object.assign(sh.uniforms, WATER.aoU);
        sh.vertexShader = "uniform float aoH, aoC, aoV;\nvarying vec2 vAoUv;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\n  vAoUv = (vec2(position.x, position.z) + aoH) / aoC / aoV + .5 / aoV;");
        sh.fragmentShader = "uniform sampler2D aoTex;\nvarying vec2 vAoUv;\n" + sh.fragmentShader.replace("#include <map_fragment>", "#include <map_fragment>\n  diffuseColor.rgb *= texture2D(aoTex, vAoUv).r;"); };
      WATER.pav.customProgramCacheKey = () => "pavAO"; }
    // ombra di contatto: ai vertici della griglia la quota di celle-edificio attorno, poi interpolata (sfuma su ~2 m dal muro)
    const AO = new Float32Array(V * V);
    for (let j = 0; j < V; j++) for (let i = 0; i < V; i++){ let a = 0, n = 0; for (let dj = -1; dj <= 0; dj++) for (let di = -1; di <= 0; di++){ const ii = i + di, jj = j + dj; if (ii < 0 || jj < 0 || ii >= N || jj >= N) continue; n++; a += BL[jj * N + ii]; } AO[j * V + i] = n ? a / n : 0; }
    { const T = new Float32Array(V * V);   // sfumatura (due passate di 1-2-1 per riga e per colonna): niente gradini a triangoli della griglia di 2 m
      for (let pass = 0; pass < 2; pass++){
        for (let j = 0; j < V; j++) for (let i = 0; i < V; i++){ const l = AO[j * V + Math.max(0, i - 1)], r = AO[j * V + Math.min(V - 1, i + 1)]; T[j * V + i] = (l + 2 * AO[j * V + i] + r) / 4; }
        for (let j = 0; j < V; j++) for (let i = 0; i < V; i++){ const u = T[Math.max(0, j - 1) * V + i], d = T[Math.min(V - 1, j + 1) * V + i]; AO[j * V + i] = (u + 2 * T[j * V + i] + d) / 4; } } }
    const aoAt = (x, z) => { const fi = Math.max(0, Math.min(N - 1e-6, (x + half) / C)), fj = Math.max(0, Math.min(N - 1e-6, (z + half) / C)), i = fi | 0, j = fj | 0, u = fi - i, v = fj - j;
      return (AO[j * V + i] * (1 - u) + AO[j * V + i + 1] * u) * (1 - v) + (AO[(j + 1) * V + i] * (1 - u) + AO[(j + 1) * V + i + 1] * u) * v; };
    const lm = mk(Lp, WATER.pav, -3, .005), ox = (O.lng - 12.33) * k.x, oz = -(O.lat - 45.43) * k.y, nv = Lp.length / 3, uv = new Float32Array(nv * 2);
    for (let i = 0, j = 0; i < Lp.length; i += 3, j += 2){ uv[j] = (Lp[i] + ox) / 2.4; uv[j + 1] = (Lp[i + 2] + oz) / 2.4; }
    lm.geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    { const d8 = new Uint8Array(V * V * 4); for (let c = 0; c < V * V; c++){ const ao = Math.min(1, AO[c] * 2.2), v = Math.round((1 - .26 * ao * ao * (3 - 2 * ao)) * 255); d8[c * 4] = d8[c * 4 + 1] = d8[c * 4 + 2] = v; d8[c * 4 + 3] = 255; }   // ombra morbida, al massimo −26% contro il muro
      const at = new THREE.DataTexture(d8, V, V); at.magFilter = at.minFilter = THREE.LinearFilter; at.needsUpdate = true;
      if (WATER.aoT) WATER.aoT.dispose(); WATER.aoT = at; WATER.aoU.aoTex.value = at; WATER.aoU.aoH.value = half; WATER.aoU.aoC.value = C; WATER.aoU.aoV.value = V; } }
  if (Gp.length) mk(Gp, WATER.occ, -3, -.03);   // prati: invisibili (si vede l'erba della mappa), nascondono solo l'acqua bassa
  mk(Wp, WATER.mat, -1, WL + .04);       // acqua
  // muro della riva: una sola parete continua (vertici condivisi tra i tratti, ombreggiatura liscia), pietra chiara che scurisce poco verso il basso,
  // fascia umida sottile e continua a filo d'acqua (12 cm), alghe sotto; sopra il cordolo di pietra d'Istria largo 30 cm sul pavimento
  if (PT.size){ const ROWS = [[.02, [.9, .88, .83]], [-.06, [.84, .82, .77]], [WL + .17, [.72, .7, .65]], [WL + .155, [.42, .42, .37]], [WL + .04, [.3, .32, .27]], [WL - .3, [.17, .22, .18]]];
    const pos = [], col = [], idx = [], base = new Map(); let nv = 0;
    const segs = SG.filter(sg => sg.ka !== sg.kb && PT.has(sg.ka) && PT.has(sg.kb));
    for (const sg of segs){ const A = PT.get(sg.ka), B = PT.get(sg.kb), dx = B.x - A.x, dz = B.z - A.z, L = Math.hypot(dx, dz) || 1;
      let lx = -dz / L, lz = dx / L; if (lx * sg.lx + lz * sg.lz < 0){ lx = -lx; lz = -lz; } sg.nx = lx; sg.nz = lz;
      A.nx += lx; A.nz += lz; B.nx += lx; B.nz += lz; }
    const colOf = P => { let b = base.get(P); if (b === undefined){ b = nv; base.set(P, b); for (const [y, c] of ROWS){ pos.push(P.x, y, P.z); col.push(c[0], c[1], c[2]); nv++; } } return b; };
    for (const sg of segs){ let A = PT.get(sg.ka), B = PT.get(sg.kb);
      // la faccia guarda l'acqua: (B − A) × su = verso della terra → si scambiano i capi
      if ((-(B.z - A.z)) * sg.nx + (B.x - A.x) * sg.nz > 0){ const T = A; A = B; B = T; }
      const a = colOf(A), b = colOf(B); for (let r = 0; r + 1 < ROWS.length; r++) idx.push(a + r, a + r + 1, b + r + 1, a + r, b + r + 1, b + r); }
    const wallN = nv;
    // cordolo: dal filo della riva verso terra, con la giunzione a mitra nei vertici (niente fessure né sovrapposizioni a dente di sega)
    const CW = .3, cb = new Map(), cIdx = P => { let b = cb.get(P); if (b !== undefined) return b;
      const l = Math.hypot(P.nx, P.nz) || 1, ux = P.nx / l, uz = P.nz / l; let m = 1; for (const kb of P.nb){ const Q = PT.get(kb); if (!Q) continue; const sx = Q.x - P.x, sz = Q.z - P.z, sl = Math.hypot(sx, sz) || 1; m = Math.min(m, Math.sqrt(Math.max(.25, 1 - Math.pow((ux * sx + uz * sz) / sl, 2)))); }
      const w = CW / m; b = nv; cb.set(P, b); pos.push(P.x, .02, P.z, P.x + ux * w, .02, P.z + uz * w); col.push(.93, .91, .87, .9, .88, .84); nv += 2; return b; };
    for (const sg of segs){ let A = PT.get(sg.ka), B = PT.get(sg.kb); if (sg.nz * (B.x - A.x) - sg.nx * (B.z - A.z) < 0){ const T = A; A = B; B = T; }   // faccia in su
      const a = cIdx(A), b = cIdx(B); idx.push(a, a + 1, b + 1, a, b + 1, b); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
    { const nn = g.attributes.normal.array; for (let v = wallN; v < nv; v++){ nn[v * 3] = 0; nn[v * 3 + 1] = 1; nn[v * 3 + 2] = 0; } }   // cordolo: piano, illuminato dall'alto
    const m = new THREE.Mesh(g, WATER.wall); m.frustumCulled = false; G.add(m); }
  if (VEC) try{ vecShore(VEC, G); }catch(e){ console.warn("rive", e); }
  WATER.g = G; scene.add(G);
}
// rive dai poligoni: muro dal pavimento a sotto il filo d'acqua lungo ogni lato del contorno dell'acqua (vertici condivisi: ombreggiatura liscia)
// e cordolo piano di pietra chiara largo 0,5 m sulla terra, con le giunzioni a mitra
function vecShore(VEC, G){
  const ROWS = [[.02, [.9, .88, .83]], [-.06, [.84, .82, .77]], [WL + .17, [.72, .7, .65]], [WL + .155, [.42, .42, .37]], [WL + .04, [.3, .32, .27]], [WL - .3, [.17, .22, .18]]];
  const pos = [], col = [], idx = [], cpos = [], ccol = [], cidx = []; let nv = 0, cv = 0; const CW = .5;
  const tri = (I, a, b, c, P, want) => {   // indici con la faccia verso want (vettore della scena)
    const ax = P[a * 3], ay = P[a * 3 + 1], az = P[a * 3 + 2], ux = P[b * 3] - ax, uy = P[b * 3 + 1] - ay, uz = P[b * 3 + 2] - az, vx = P[c * 3] - ax, vy = P[c * 3 + 1] - ay, vz = P[c * 3 + 2] - az;
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; if (nx * want[0] + ny * want[1] + nz * want[2] >= 0) I.push(a, b, c); else I.push(a, c, b); };
  for (const sh of VEC.shore){ const p = sh.p, n = p.length, s = sh.left ? 1 : -1;
    // normale verso l'acqua di ogni lato (x, y del piano) e di ogni vertice (media dei lati veri)
    const en = p.map((a, i) => { const b = p[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1; return [-dy / L * s, dx / L * s]; });
    const vn = p.map((a, i) => { const j = (i - 1 + n) % n; let x = 0, y = 0; if (!sh.skip[i]){ x += en[i][0]; y += en[i][1]; } if (!sh.skip[j]){ x += en[j][0]; y += en[j][1]; } const L = Math.hypot(x, y); return L ? [x / L, y / L] : null; });
    const wb = new Int32Array(n).fill(-1), cb = new Int32Array(n).fill(-1);
    const wallV = i => { if (wb[i] >= 0) return wb[i]; wb[i] = nv; for (const [y, c] of ROWS){ pos.push(p[i][0], y, -p[i][1]); col.push(c[0], c[1], c[2]); nv++; } return wb[i]; };
    const curbV = i => { if (cb[i] >= 0) return cb[i]; const v = vn[i] || [0, 0]; let m = 1; const j = (i - 1 + n) % n;
      for (const e of [sh.skip[i] ? null : en[i], sh.skip[j] ? null : en[j]]) if (e) m = Math.min(m, Math.max(.35, v[0] * e[0] + v[1] * e[1]));
      const w = CW / m; cb[i] = cv; cpos.push(p[i][0], .02, -p[i][1], p[i][0] - v[0] * w, .02, -(p[i][1] - v[1] * w)); ccol.push(.93, .91, .87, .89, .87, .82); cv += 2; return cb[i]; };
    for (let i = 0; i < n; i++){ if (sh.skip[i]) continue; const j = (i + 1) % n, a = wallV(i), b = wallV(j), want = [en[i][0], 0, -en[i][1]];
      for (let r = 0; r + 1 < ROWS.length; r++){ tri(idx, a + r, b + r, b + r + 1, pos, want); tri(idx, a + r, b + r + 1, a + r + 1, pos, want); }
      const ca = curbV(i), cbb = curbV(j); tri(cidx, ca, cbb, cbb + 1, cpos, [0, 1, 0]); tri(cidx, ca, cbb + 1, ca + 1, cpos, [0, 1, 0]); } }
  if (nv){ const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, WATER.wall); m.frustumCulled = false; G.add(m); }
  if (cv){ const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(cpos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(ccol, 3)); g.setIndex(cidx);
    const nn = new Float32Array(cv * 3); for (let v = 0; v < cv; v++) nn[v * 3 + 1] = 1; g.setAttribute("normal", new THREE.BufferAttribute(nn, 3));
    const m = new THREE.Mesh(g, WATER.wall); m.frustumCulled = false; G.add(m); }
}
/* ---------- onde di laguna (moto ondoso di fondo, non delle barche): solo dove l'acqua è lontana dalle rive ----------
   apertura 0 entro ~45 m dalla riva (rii, Canal Grande), 1 da ~95 m; onde da bora (nord-est) di 14, 9 e 6 m, ~25 cm.
   Disegno: maglia di 2 m sulle celle aperte (vertici mossi a ogni fotogramma, cresta più chiara); le barche le sentono con waveAt. */
const LAG = { off: true, d0: 45, d1: 50, A: .24, g: null, geo: null, amp: null, t0: performance.now(),
  W: [[.6, 34, 225], [.28, 22, 250], [.12, 15, 200]].map(([a, L, dir]) => { const k = 2 * Math.PI / L, r = dir * Math.PI / 180; return { a, kx: k * Math.sin(r), kn: k * Math.cos(r), w: Math.sqrt(9.81 * k) }; }) };
const LAG_KX = 78150, LAG_KY = 111320;
function lagSwell(E, Nn, t){ let h = 0; for (const W of LAG.W) h += W.a * Math.sin(W.kx * E + W.kn * Nn - W.w * t); return h; }
function lagOpenAt(lat, lng){ const O = WATER.open; if (!O) return 0; const k = gmM(WATER.lat), N = WATER.N, C = WATER.C, half = N * C / 2;
  const i = Math.floor(((lng - WATER.lng) * k.x + half) / C), j = Math.floor((half - (lat - WATER.lat) * k.y) / C); return i < 0 || j < 0 || i >= N || j >= N ? 0 : O[j * N + i]; }
function lagAt(lat, lng){ if (BR.on || LAG.off) return 0; const o = lagOpenAt(lat, lng); if (!o) return 0; return LAG.A * o * lagSwell((lng - 12.33) * LAG_KX, (lat - 45.43) * LAG_KY, (performance.now() - LAG.t0) / 1000); }
function lagBuild(N, C, half, OPEN, SW){
  if (LAG.g){ scene.remove(LAG.g); LAG.g.geometry.dispose(); LAG.g = null; }
  const M = N / 2, V = M + 1, C2 = C * 2, pos = new Float32Array(V * V * 3), amp = new Float32Array(V * V), col = new Float32Array(V * V * 3), idx = []; let any = false;   // maglia di 4 m
  for (let j = 0; j < V; j++) for (let i = 0; i < V; i++){ const v = j * V + i; pos[v * 3] = -half + i * C2; pos[v * 3 + 2] = -(half - j * C2);
    const ci = Math.min(N - 1, i * 2), cj = Math.min(N - 1, j * 2); let a = 1; for (const [di, dj] of [[-1, -1], [0, -1], [-1, 0], [0, 0]]){ const ii = ci + di, jj = cj + dj; if (ii < 0 || jj < 0) { a = 0; continue; } a = Math.min(a, SW[jj * N + ii] ? OPEN[jj * N + ii] : 0); }
    amp[v] = a; }   // sul bordo della maglia l'ampiezza è 0: si attacca piatta all'acqua ferma
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++){ if (!SW[j * 2 * N + i * 2]) continue; const a = j * V + i, b = a + 1, c = a + V, d = c + 1; idx.push(a, c, d, a, d, b); any = true; }
  if (!any) return;
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.setIndex(idx);
  LAG.mat = LAG.mat || new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, transparent: true, opacity: .93, depthWrite: false });
  LAG.g = new THREE.Mesh(geo, LAG.mat); LAG.g.frustumCulled = false; LAG.g.renderOrder = -1; LAG.geo = geo; LAG.amp = amp; LAG.lat = S.lat; LAG.lng = S.lng; scene.add(LAG.g);
}
function lagTick(){
  if (!LAG.g) return; const k = gmM(S.lat), t = (performance.now() - LAG.t0) / 1000;
  LAG.g.position.set((LAG.lng - S.lng) * k.x, .04, -(LAG.lat - S.lat) * k.y);
  if ((LAG.n = (LAG.n || 0) + 1) % 3) return;   // vertici mossi un fotogramma su tre
  const p = LAG.geo.attributes.position.array, c = LAG.geo.attributes.color.array, A = LAG.amp, E0 = (LAG.lng - 12.33) * LAG_KX, N0 = (LAG.lat - 45.43) * LAG_KY, kx = LAG_KX / k.x, ky = LAG_KY / k.y;
  const base = [.184, .49, .525];   // il verde laguna dell'acqua del gioco
  for (let v = 0, n = A.length; v < n; v++){ const a = A[v]; if (!a){ p[v * 3 + 1] = 0; c[v * 3] = base[0]; c[v * 3 + 1] = base[1]; c[v * 3 + 2] = base[2]; continue; }
    const h = LAG.A * a * lagSwell(E0 + p[v * 3] * kx, N0 - p[v * 3 + 2] * ky, t); p[v * 3 + 1] = h;
    const f = Math.max(0, h / (LAG.A * .9)); c[v * 3] = base[0] + f * .45; c[v * 3 + 1] = base[1] + f * .32; c[v * 3 + 2] = base[2] + f * .3; }
  LAG.geo.attributes.position.needsUpdate = true; LAG.geo.attributes.color.needsUpdate = true;
}
function waterTick(){
  if (!S.placed) return;
  const k = gmM(S.lat), e = (WATER.lng - S.lng) * k.x, n = (WATER.lat - S.lat) * k.y;
  const cv = !!(EMB && typeof VVF !== "undefined" && VVF.det && cavBits(S) + 1 && Math.hypot((S.lng - CAV.o[0]) * k.x, (S.lat - CAV.o[1]) * k.y) < 150);   // la cavana si apre quando arriva il suo modello
  if (!WATER.g && !WATER.tried || Math.hypot(e, n) > 35 || cv && !WATER.cav){ WATER.cav = cv; WATER.tried = true; waterBuild(); return; }
  // maglia fatta con la griglia (tessere non pronte): ogni 3 s si riprova coi contorni veri
  if (WATER.g && !WATER.vec && !WATER.tried && !AQW.pend){ WATER.tried = true; const gq = vecGather(k, 100); if (gq) vecRequest(gq); }
  if (WATER.g) WATER.g.position.set((WATER.lng - S.lng) * k.x, 0, -(WATER.lat - S.lat) * k.y);
  lagTick();
}
setInterval(() => { WATER.tried = false; }, 3000);   // tessere arrivate dopo: si riprova
/* ---------- salire e scendere dalla barca (la guida della barca arriva dopo: per ora si sta a bordo) ---------- */
const BB = $("#bBoard");
function boatDist(B){ return boatDistP(B, S); }
function boatDistP(B, p){ const k = gmM(p.lat), e = (p.lng - B.lng) * k.x, n = (p.lat - B.lat) * k.y, far = Math.max(Math.abs(e), Math.abs(n)) - B.L; if (far > 25) return far;   // lontana: basta una stima
  const r = B.h * Math.PI / 180,
  u = e * Math.sin(r) + n * Math.cos(r), w = e * Math.cos(r) - n * Math.sin(r);
  return Math.hypot(Math.max(0, Math.abs(u) - B.L / 2), Math.max(0, Math.abs(w) - B.Bw / 2)); }
let boardNear = null, boardShown = "";
function boardTick(){
  if (CRO.on){ const lab = playing && !CRO.low ? "Scendi dalla nave" : "";
    if (boardShown !== "cro" + lab){ boardShown = "cro" + lab; boardNear = null; BB.classList.remove("off"); BB.querySelector("span").textContent = lab; BB.style.display = lab ? "flex" : "none"; } return; }
  if (S.car){ const lab = Math.abs(S.car.v) < 2 ? "Scendi dalla macchina" : "";
    if (boardShown !== "carOff" + lab){ boardShown = "carOff" + lab; BB.classList.add("off"); BB.querySelector("span").textContent = lab; BB.style.display = lab ? "flex" : "none"; } return; }
  if (S.boat){ const B = S.boat; S.lat = B.lat; S.lng = B.lng; S.hdg = B.h; S.v = 0;
    const lab = Math.abs(B.v) < 1.5 ? "Scendi dalla barca" : "";
    if (boardShown !== "off" + lab){ boardShown = "off" + lab; BB.classList.add("off"); BB.querySelector("span").textContent = lab; BB.style.display = lab ? "flex" : "none"; } return; }
  boardNear = null; let bd = 2;   // a 2 metri dalla barca compare il tasto
  if (playing && !S.cl && S.fl < .5 && !BR.out && !BIA.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in) boats.forEach(B => { if (B.sink || B.gone) return; const d = boatDist(B); if (d <= bd){ bd = d; boardNear = B; } });
  if (playing && !S.cl && S.fl < .5 && !BR.on && !BIA.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in) [...NPC.boats, ...copAttive()].forEach(B => { if (!B.dead || !B.placed || B.sink || B.gond) return; const d = boatDist(B); if (d <= bd){ bd = d; boardNear = B; } });
  if (playing && !S.cl && S.fl < .5 && !BIA.in && !HOUSE.in && !SHIP.in && !PON.in && !CHI.in && !CMP.in && !MIC.in && !TAB.in && !CAS.in) CARS.list.forEach(C => { if (!C.g.visible) return; const d = boatDist(C); if (d <= Math.max(bd, 1.5)){ bd = d; boardNear = C; } });
  const want = boardNear ? (boardNear.car ? "car:" + CARS.list.indexOf(boardNear) : boardNear.cop ? "cop:" + boardNear.i : boardNear.npc ? "npc:" + NPC.boats.indexOf(boardNear) : "on:" + boats.indexOf(boardNear)) : "";
  if (want === boardShown) return; boardShown = want;
  BB.classList.remove("off"); BB.querySelector("span").textContent = boardNear && boardNear.car ? "Sali in macchina" : "Sali a bordo"; BB.style.display = boardNear ? "flex" : "none";
}
function boardToggle(){ if (CRO.on) return croDown(); S.cruise = null; if (S.car) return carExit(); if (boardNear && boardNear.car && !S.boat) return carEnter(boardNear);
  if (boardNear && boardNear.npc && !S.boat){ const NB = npcSteal(boardNear); boardNear = NB; if (NB) hint("Barca rubata", 1800); }
  if (boardNear) boatEnsure(boardNear);
  if (S.boat){ const B = S.boat; if (Math.abs(B.v) >= 1.5) return;
    try{ SND.stop(); }catch(e){} seatMan(null); S.boat = null; radioBoard(false); try{ engHome(B); liftHome(B); }catch(e){} B.thr = 0; B.v = 0; B.lift = 0; B.planed = false; if (!B.cap){ B.wy = B.wvy = B.wp = B.wwp = B.wr = B.wwr = 0; B.air = false; } B.pitch = 0; B.roll = 0; document.documentElement.classList.remove("gtvBoat");
    // all'ormeggio: sulla sua passerella; altrove: sulla riva più vicina (entro 25 m), se no in acqua di fianco alla barca
    const k = gmM(B.lat), home = Math.hypot((B.lat - B.home.lat) * k.y, (B.lng - B.home.lng) * k.x) < 6;
    let to = home ? B.pier : null;
    if (!to) for (let r = 1; r <= 25 && !to; r += 1) for (let a = 0; a < 360; a += 15){ const q = gmOff(B, a, r); if (bits(q) !== null && walkable(q) && !inWater(q)){ to = q; break; } }
    if (!to){ to = gmOff(B, (B.h + 90) % 360, B.Bw / 2 + 1.2); }
    S.lat = to.lat; S.lng = to.lng; S.hdg = S.yaw = home ? (B.h + 180) % 360 : B.h; S.y = S.vy = 0;
    if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
    hint(inWater(S) ? "Ti sei tuffato dalla barca" : "Sei sceso dalla barca"); boardShown = ""; boardTick(); saveGame(); return; }
  if (!boardNear) return;
  if (!boardNear.hullId) try{ autoEngine(boardNear); autoLift(boardNear); }catch(e){ console.warn(e); }
  S.boat = boardNear; S.myBoat = boats.indexOf(boardNear); S.myKey = boatKey(boardNear); if (boardNear.noEng) hint("Questa barca non ha motore: montane uno dal magazzino (mappa grande → MAGAZZINO)", 4000); S.y = S.vy = 0; S.v = 0; S.swim = false; S.hdg = S.yaw = S.boat.h;
  if (S.cam){ S.cam.lat = S.boat.lat; S.cam.lng = S.boat.lng; }
  seatMan(S.boat); document.documentElement.classList.add("gtvBoat"); try{ SND.start(S.boat).catch(() => {}); }catch(e){} trimShow(); radioBoard(true);
  if (navigator.vibrate) try{ navigator.vibrate(20); }catch(e){}
  document.documentElement.classList.toggle("gtvOar", !!S.boat.gond); document.documentElement.classList.toggle("gtvDisl", !!(S.boat.dv && S.boat.dv.disl));
  if (S.boat.gond) hint("Ai remi della gondola: levetta su per vogare, ai lati per girare", 3400); else hint((S.boat.helm && S.boat.helm.type === "volante" ? "Al volante" : "Alla manetta") + " della " + (S.boat.name || "barca") + ": levetta su per accelerare, ai lati per girare", 3000); boardShown = ""; boardTick();
}
// il personaggio si siede al posto di guida: diventa parte della barca (segue dondolio, beccheggio e virate)
function seatMan(B){ boatEnsure(B);
  if (B){ B.g.add(man); const H = B.helm;
    // manetta: sedile come in meBarca, di fianco al motore; volante: mezzo metro dietro il volante, in asse con lui
    const st = !H ? new THREE.Vector3(-B.L / BOAT_K * .25, .3, 0) : H.type === "volante" && H.wheel ? new THREE.Vector3(H.hand.x - .5, H.floor + .36, H.wheel.z) : H.seat;
    man.scale.setScalar(BOAT_K); man.position.set(st.x * BOAT_K, (st.y - .5) * BOAT_K, st.z * BOAT_K); man.rotation.set(0, Math.PI / 2, 0); model.rotation.z = 0; }
  else { scene.add(man); man.scale.setScalar(MAN_K); man.position.set(0, 0, 0); man.rotation.set(0, Math.PI - S.hdg * Math.PI / 180, 0); }
}
/* ---------- suoni del motore, sintetizzati dal vivo con Web Audio (niente file) ----------
   Giri: minimo → massimo con gas e velocità (sotto carico salgono piano, a vuoto di colpo); frequenza di scoppio = giri/60 × cilindri / 2 (4 tempi)
   o × cilindri (2 tempi). Voce: dente di sega + sub-armonica + armonica, distorsione (ruvido: 2 tempi), filtro passa-basso che si apre coi giri,
   pulsazione dei cilindri, sibilo di scarico e acqua sullo scafo. Avviamento: motorino 0,9 s, scoppio a ~2200 giri, poi minimo. Elica fuori
   dall'acqua: giri al 112% e limitatore che taglia a scatti. Volume e carattere dal profilo (`snd` in DRIVE) e dai CV. */
const SND_WORKLET = `
/* motore a scoppi: ogni scoppio eccita due risonatori (corpo del motore e scarico) con un colpo + soffio, i cilindri hanno forza un po'
   diversa (il minimo "zoppica" come un motore vero); a parte (canale 2, non smorzato dall'acqua): ticchettio delle valvole, getto
   dell'acqua di raffreddamento e bolle dello scarico sott'acqua (piccoli "blop" che salgono di tono) */
class Motore extends AudioWorkletProcessor {
  static get parameterDescriptors(){ return [
    { name: "fire", defaultValue: 20, minValue: 1, maxValue: 800 }, { name: "amp", defaultValue: 0 }, { name: "rough", defaultValue: .3 },
    { name: "dark", defaultValue: .5 }, { name: "idle", defaultValue: 1 }, { name: "vent", defaultValue: 0 }, { name: "two", defaultValue: 0 },
    { name: "cyl", defaultValue: 4 }, { name: "rn", defaultValue: 0 } ]; }
  constructor(){ super(); this.ph = 0; this.f = 20; this.ci = 0; this.imb = Array.from({ length: 8 }, () => .8 + Math.random() * .4);
    this.r1 = [0, 0]; this.r2 = [0, 0]; this.nenv = 0; this.tick = 0; this.tl = 0; this.tl2 = 0; this.tlA = .5; this.hp = 0; this.bubs = []; this.dc = 0; this.mx = 0; }
  res(st, x, f, tau){ const sr = sampleRate, w = 6.2832 * f / sr, r = Math.exp(-1 / (tau * sr)), y = 2 * r * Math.cos(w) * st[0] - r * r * st[1] + x * Math.sin(w); st[1] = st[0]; st[0] = y; return y; }
  process(_, outs, P){
    const A = outs[0][0], B = outs[0][1] || outs[0][0], sr = sampleRate;
    const fire = P.fire[0], amp = P.amp[0], rough = P.rough[0], dark = P.dark[0], idle = P.idle[0], vent = P.vent[0], two = P.two[0], cyl = Math.max(1, Math.round(P.cyl[0])), rn = P.rn[0];
    const f1 = (62 + 45 * (1 - dark)) * (1 + .7 * rn), f2 = (170 + 150 * (1 - dark)) * (1 + .5 * rn) * (1 + .25 * two);
    for (let i = 0; i < A.length; i++){
      let x = 0;
      this.ph += this.f / sr;
      if (this.ph >= 1){ this.ph -= 1; this.ci = (this.ci + 1) % cyl;
        const jit = .02 + .07 * idle; this.f = fire * (1 + (Math.random() - .5) * jit);
        const k = this.imb[this.ci] * (1 - .55 * idle + .55 * idle * this.imb[this.ci]) * (.9 + Math.random() * .2);
        x = k; this.nenv = k * (.7 + .5 * rough + .6 * vent); this.tick = 1; }
      this.nenv *= Math.exp(-1 / (.006 * sr));
      const nz = Math.random() * 2 - 1;
      const xin = x + nz * this.nenv * 3;
      // corpo che "tonfa" e si spegne subito (niente tono continuo), scarico più acuto e soffio dello scoppio
      let s = this.res(this.r1, xin, f1, .011 + .007 * dark) * .55 * (1 - .5 * vent) + this.res(this.r2, xin, f2, .006) * .4 + nz * this.nenv * (.22 + .3 * vent + .15 * two);
      // canale 2: dettagli meccanici e acqua (non passano dal filtro che smorza)
      this.tick *= Math.exp(-1 / (.0012 * sr)); this.hp += (nz - this.hp) * .25;
      let d = (nz - this.hp) * this.tick * .16 * (1 - .4 * rn);                                     // ticchettio valvole/iniettori
      this.tl += (nz - this.tl) * .45; this.tl2 += (this.tl - this.tl2) * .12; if (Math.random() < .0004) this.tlA = .35 + Math.random() * .65;
      d += (this.tl - this.tl2) * .16 * this.tlA * (1 - .6 * rn);                                     // getto dell'acqua di raffreddamento
      if (Math.random() < (28 * idle + 2) * (1 - vent) / sr && this.bubs.length < 8)                  // bolle dello scarico
        this.bubs.push({ f: 160 + Math.random() * 380, t: 0, d: .012 + Math.random() * .03, a: .25 + Math.random() * .5, p: 0 });
      for (let j = this.bubs.length - 1; j >= 0; j--){ const b = this.bubs[j]; b.t += 1 / sr; if (b.t > b.d * 5){ this.bubs.splice(j, 1); continue; }
        b.p += 6.2832 * b.f * (1 + 1.2 * b.t / b.d) / sr; d += Math.sin(b.p) * b.a * Math.exp(-b.t / b.d) * .22 * (.5 + .5 * idle); }
      this.dc += (s - this.dc) * .003; s -= this.dc; A[i] = s * amp * .07; B[i] = d * amp * .07;
    }
    return true;
  }
}
registerProcessor("motore", Motore);`;
const SND = { on: store.get("ln_gtv_audio", true) !== false, ctx: null, n: null, B: null, rpm: 0, t0: 0, state: "off", wk: null,
  ensure(){ if (this.ctx) return this.ctx; const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
    this.ctx = new AC(); this.master = this.ctx.createGain(); this.master.gain.value = 0;
    const comp = this.ctx.createDynamicsCompressor(); comp.threshold.value = -20; comp.knee.value = 8; comp.ratio.value = 3; comp.attack.value = .005; comp.release.value = .2;
    this.engOut = this.ctx.createGain(); this.engOut.gain.value = .95; this.master.connect(comp); comp.connect(this.engOut);   // il compressore alza da solo il volume: qui si riabbassa
    this.bus = this.ctx.createGain(); this.bus.gain.value = 1; this.engOut.connect(this.bus);
    // limitatore finale: tutto quello che suona (motore, onde, motori che passano, radio, passi, monete) passa di qui, così la somma non supera mai il massimo e non distorce
    this.pre = this.ctx.createGain(); this.pre.gain.value = .8;
    this.lim = this.ctx.createDynamicsCompressor(); this.lim.threshold.value = -4; this.lim.knee.value = 0; this.lim.ratio.value = 20; this.lim.attack.value = .001; this.lim.release.value = .12;
    this.out = this.ctx.createGain(); this.out.gain.value = .95; this.bus.connect(this.pre); this.pre.connect(this.lim); this.lim.connect(this.out); this.out.connect(this.ctx.destination);
    const len = this.ctx.sampleRate * 2, buf = this.ctx.createBuffer(1, len, this.ctx.sampleRate), d = buf.getChannelData(0); let b = 0;
    for (let i = 0; i < len; i++){ const w = Math.random() * 2 - 1; b = (b + .02 * w) / 1.02; d[i] = w * .6 + b * 3; } this.noise = buf;
    // il generatore degli scoppi gira nel canale audio (AudioWorklet); se il browser non lo ha, si usa il suono semplice
    this.wk = this.ctx.audioWorklet ? this.ctx.audioWorklet.addModule(URL.createObjectURL(new Blob([SND_WORKLET], { type: "text/javascript" }))).then(() => true).catch(() => false) : Promise.resolve(false);
    return this.ctx; },
  mute(m){ if (this.master) this.master.gain.setTargetAtTime(m ? 0 : (this.go || 0), this.ctx.currentTime, .05); },
  async start(B){
    const ctx = this.ensure(); if (!ctx) return; if (ctx.state === "suspended") ctx.resume(); this.stop(true);
    const tok = this.tok = (this.tok || 0) + 1;   // ogni avvio annulla quelli ancora in attesa: mai due motori insieme
    if (B && (B.gond || (B.spec && B.spec.oar))) return;   // gondola: a remi, niente motore
    const okW = await this.wk; if (tok !== this.tok || (S.boat !== B && S.car !== B)) return; this.stop(true);
    const P = (B.dv && B.dv.snd) || { t: 4, cyl: 3, idle: 850, max: 6000, rough: .3, dark: .5 }, hp = (B.dv && B.dv.hp) || 40;
    const n = { P, vol: (.55 + .35 * Math.log10(hp / 30 + 1)) * .16 }, t = ctx.currentTime;
    // voce del motore: scoppi → passa-basso (smorzato dall'acqua, si apre coi giri) → corpo dello scarico (~120 Hz) → taglio dei bassissimi
    n.lp = ctx.createBiquadFilter(); n.lp.type = "lowpass"; n.lp.Q.value = .7;
    n.body = ctx.createBiquadFilter(); n.body.type = "peaking"; n.body.frequency.value = 95 + 60 * (1 - P.dark); n.body.Q.value = 1.1; n.body.gain.value = 7;
    n.hp = ctx.createBiquadFilter(); n.hp.type = "highpass"; n.hp.frequency.value = 32;
    n.eng = ctx.createGain(); n.eng.gain.value = 1;
    n.lp.connect(n.body); n.body.connect(n.hp); n.hp.connect(n.eng); n.eng.connect(this.master);
    if (okW){ n.w = new AudioWorkletNode(ctx, "motore", { numberOfOutputs: 1, outputChannelCount: [2] });
      const sp = ctx.createChannelSplitter(2); n.w.connect(sp); sp.connect(n.lp, 0);
      n.dry = ctx.createBiquadFilter(); n.dry.type = "lowpass"; n.dry.frequency.value = 5200; n.dryG = ctx.createGain(); n.dryG.gain.value = 1; sp.connect(n.dry, 1); n.dry.connect(n.dryG); n.dryG.connect(this.master);
      const W = n.w.parameters; W.get("rough").value = P.rough; W.get("dark").value = P.dark; W.get("two").value = P.t === 2 ? 1 : 0; W.get("cyl").value = P.cyl; }
    else { // senza worklet: onda a impulsi morbida, niente distorsione
      n.o = ctx.createOscillator(); const re = new Float32Array(24), im = new Float32Array(24); for (let k = 1; k < 24; k++) im[k] = Math.pow(.72, k);
      n.o.setPeriodicWave(ctx.createPeriodicWave(re, im)); n.og = ctx.createGain(); n.og.gain.value = 0; n.o.connect(n.og); n.og.connect(n.lp); n.o.start(); }
    // acqua sullo scafo e sibilo d'aria (rumore filtrato)
    const nz = (f, type, q) => { const s = ctx.createBufferSource(); s.buffer = this.noise; s.loop = true; const fl = ctx.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const a = ctx.createGain(); a.gain.value = 0; s.connect(fl); fl.connect(a); a.connect(this.master); s.start(); return [s, fl, a]; };
    [n.ws, n.wf, n.wg] = nz(380, "lowpass", .7);
    // motorino d'avviamento: ronzio elettrico a scatti, filtrato
    n.st = ctx.createOscillator(); n.st.type = "sawtooth"; n.st.frequency.value = 140; n.stg = ctx.createGain(); n.stg.gain.value = 0;
    const stf = ctx.createBiquadFilter(); stf.type = "bandpass"; stf.frequency.value = 520; stf.Q.value = 1.4; n.st.connect(stf); stf.connect(n.stg); n.stg.connect(this.master);
    n.stl = ctx.createOscillator(); n.stl.type = "triangle"; n.stl.frequency.value = 6.5; n.stlg = ctx.createGain(); n.stlg.gain.value = .06; n.stl.connect(n.stlg); n.stlg.connect(n.stg.gain);
    n.st.start(); n.stl.start(); n.stg.gain.setValueAtTime(0, t); n.stg.gain.linearRampToValueAtTime(.08, t + .06);
    this.n = n; this.B = B; this.rpm = 0; this.t0 = t; this.state = "crank";
  },
  stop(now){ if (!now) this.tok = (this.tok || 0) + 1; const n = this.n; if (!n) return; this.n = null; this.state = "off"; const ctx = this.ctx, t = ctx.currentTime, d = now ? .05 : 1.1;
    [n.eng, n.wg, n.stg, n.dryG].filter(Boolean).forEach(a => { try{ a.gain.cancelScheduledValues(t); a.gain.setTargetAtTime(0, t, d / 4); }catch(e){} });
    if (n.w && !now){ const fp = n.w.parameters.get("fire"); fp.setTargetAtTime(4, t, .35); }   // spegnendo gli ultimi scoppi rallentano
    setTimeout(() => { [n.o, n.st, n.stl, n.ws].forEach(o => { try{ o && o.stop(); }catch(e){} }); [n.w, n.o, n.og, n.st, n.stl, n.ws, n.eng].forEach(o => { try{ o && o.disconnect(); }catch(e){} }); }, d * 1000 + 400); },
  tick(dt, B){
    const n = this.n; if (!n || this.B !== B) return; const ctx = this.ctx, t = ctx.currentTime, P = n.P, el = t - this.t0;
    // da fermi non si sente niente: il motore si sente solo quando la barca va (o dai gas)
    const go = Math.min(1, Math.max(Math.abs(B.thr) * 1.3, (Math.abs(B.v) - .3) / 2.2));
    this.master.gain.setTargetAtTime(this.on ? Math.max(0, go) : 0, t, go > (this.go || 0) ? .12 : .4); this.go = go;
    let target, load = 1;
    if (this.state === "crank"){ target = 260; if (el > 1.0){ this.state = "catch"; n.stg.gain.setTargetAtTime(0, t, .04); this.rpm = 1100; } }
    else if (this.state === "catch"){ target = 1900; if (el > 1.55) this.state = "run"; }
    else { const thr = Math.max(0, Math.abs(B.thr)), vr = Math.min(1.1, Math.abs(B.v) / B.vmax);
      target = P.idle + (P.max - P.idle) * Math.min(1, .3 * thr + .72 * vr * (B.thr >= -.02 ? 1 : .4) + (thr > .05 ? .08 : 0));
      if (B.vent > 0){ target = P.max * (1 + .12 * B.vent); load = .25; } }
    this.rpm += (target - this.rpm) * Math.min(1, dt * (target > this.rpm ? (load < 1 ? 12 : 3) : 2.2));
    const rpm = this.rpm, rn = Math.max(0, Math.min(1.15, (rpm - P.idle) / (P.max - P.idle))), vent = B.vent || 0;
    const fire = Math.max(3, rpm / 60 * (P.t === 2 ? P.cyl : P.cyl / 2));
    const crank = this.state === "crank";
    // limitatore a scatti quando va fuori giri
    let gate = 1; if (vent > 0 && rpm > P.max * 1.05) gate = (Math.floor(t * 14) % 2) ? .3 : 1;
    const amp = n.vol * gate * (crank ? .35 : (.55 + .6 * rn)) * (this.state === "catch" ? 1.25 : 1);
    if (n.w){ const W = n.w.parameters; W.get("fire").setTargetAtTime(fire, t, .02); W.get("amp").setTargetAtTime(amp, t, .03);
      W.get("idle").setTargetAtTime(Math.max(0, 1 - rn * 2.2), t, .1); W.get("vent").setTargetAtTime(vent, t, .05); W.get("rn").setTargetAtTime(Math.min(1, rn), t, .05); }
    else { n.o.frequency.setTargetAtTime(fire, t, .02); n.og.gain.setTargetAtTime(amp * .5, t, .03); }
    // l'acqua smorza: al minimo il motore si sente cupo, coi giri il suono si apre; con l'elica fuori diventa secco e acuto
    n.lp.frequency.setTargetAtTime(380 + (1 - P.dark) * 300 + rn * (900 + 1500 * (1 - P.dark)) + vent * 2200, t, .06);
    const vr2 = Math.min(1, Math.abs(B.v) / Math.max(1, B.vmax)); n.wf.frequency.setTargetAtTime(250 + 900 * vr2, t, .1); n.wg.gain.setTargetAtTime(.03 + .3 * vr2 * (1 - .7 * vent), t, .1);
  } };
document.addEventListener("visibilitychange", () => { if (SND.ctx) document.hidden ? SND.ctx.suspend() : SND.ctx.resume(); });

/* ---------- guida della barca: stessa levetta (su = gas, giù = retro, lati = timone), trim per l'assetto ---------- */
const TRIM_MAX = 10;
function trimShow(){ const B = S.boat; if (!B) return; $("#trimV").textContent = B.trim; $("#trimL").style.setProperty("--tp", (B.trim / TRIM_MAX * 100) + "%"); liftShow(); }
// trim massimo per partire: più su la prua si alza troppo e la barca non entra in planata (s'ingavona)
function TRIM_GO(opt){ return Math.max(2, Math.ceil(opt / 2)); }
function liftShow(){ const B = S.boat, L = B ? liftOf(B) : null; document.documentElement.classList.toggle("gtvLift", !!L); if (!L) return;
  $("#liftV").textContent = B.jpH || 0; $("#liftL").style.setProperty("--lp", ((B.jpH || 0) / LIFT_MAX * 100) + "%"); $("#lift").classList.toggle("cav", (B.jpH || 0) > LIFT_OPT); }
function liftStep(d){ const B = S.boat; if (!B || !liftOf(B)) return; const h = Math.max(0, Math.min(LIFT_MAX, (B.jpH || 0) + d)); if (h === (B.jpH || 0)) return; B.jpH = h; liftShow(); if (navigator.vibrate) try{ navigator.vibrate(8); }catch(e){} }
function trimStep(d){ const B = S.boat; if (!B) return; const t = Math.max(0, Math.min(TRIM_MAX, B.trim + d)); if (t === B.trim) return; B.trim = t; trimShow(); if (navigator.vibrate) try{ navigator.vibrate(8); }catch(e){} }
function boatDrive(B, dt, ix, iy){
  if (B.sink){ ix = 0; iy = 0; }
  fuelTick(B, dt); if (B.fuel <= 0 || B.noEng) iy = 0;   // a secco (o senza motore) non tira
  const D = B.dv, vmax = B.vmax, opt = D.trim, disl = !!D.disl; if (disl) B.trim = opt;
  // trim: sotto l'ottimo la prua è giù e frena (al minimo -10%), all'ottimo velocità piena, sopra la prua sale troppo e la barca saltella
  const tf = B.trim <= opt ? .9 + .1 * B.trim / opt : 1 - .035 * (B.trim - opt);
  // planata con isteresi: si entra sopra il 52% della massima, si esce sotto il 40%
  const vr = Math.min(vmax, 16), sv0 = Math.abs(B.v); if (disl) B.planed = false; else if (!B.planed && sv0 > vr * .52) B.planed = true; else if (B.planed && sv0 < vr * .4) B.planed = false;   // le barche veloci planano comunque verso i 30 km/h
  // trim alto in partenza: la prua si alza, la poppa affonda e la barca non sale sull'onda (s'ingavona). Il trim si alza solo in planata
  const tGo = TRIM_GO(opt), ing = !B.planed && B.thr > .3 && B.trim > tGo ? Math.min(1, (B.trim - tGo) / 3) : 0; B.ing = ing;
  if (ing > 0 && B === S.boat){ B.ingT = (B.ingT || 0) + dt; } else B.ingT = 0;
  // power lift: fino a +10% all'altezza giusta, sopra l'elica pesca aria e cavita (la barca rallenta); in partenza il lift alto fa slittare l'elica
  const JP = B.gond ? null : liftOf(B), jh = JP ? (B.jpH || 0) : 0, jd = jh - LIFT_OPT;
  const EL = B.gond ? null : eliOf(B); let lf = 1, jVent = 0, jAcc = 1;
  if (JP){ if (B.planed){ lf = jd <= 0 ? 1 + .1 * jh / LIFT_OPT : Math.max(.45, 1.1 - .04 * jd - .025 * jd * jd); jVent = jd > 0 ? Math.min(1, jd / 3) : 0; }
    else if (jh > 3){ jAcc = Math.max(.3, 1 - .12 * (jh - 3)); jVent = B.thr > .3 ? Math.min(1, (jh - 3) / 5) : 0; } }
  if (EL){ lf *= EL.v; jAcc *= EL.a; }   // elica comprata
  B.thr += ((iy > .08 ? iy : iy < -.08 ? iy : 0) - B.thr) * Math.min(1, dt * (Math.abs(iy) > .08 ? 2.2 : 4.4));   // la manetta si apre e si chiude con dolcezza
  const acc = 1.3 * (.8 + 12 * D.hp / (B.kgNow || D.kg)) * jAcc * (1 - .35 * ing) * (B.air ? 0 : 1) * (disl ? .5 : 1);   // in volo l'elica non spinge   // m/s² a tutto gas (+30% richiesto da Pietro): più CV e meno peso = più spunto
  let vt = B.thr >= 0 ? vmax * B.thr * tf * lf : 2.2 * B.thr;
  if (ing > 0) vt = Math.min(vt, vr * (.45 - .1 * ing));   // ingavonata: resta sotto la velocità di planata   // in retro al massimo ~8 km/h
  if (B.thr > .02 && B.v < vt) B.v += acc * Math.max(.3, 1 - B.v / Math.max(vt, .1)) * dt;
  else if (B.thr < -.02 && B.v > vt) B.v -= 1.6 * dt;
  // lasciando il gas la barca frena al doppio di prima (richiesta di Pietro)
  else if (!B.air) B.v -= Math.sign(B.v) * Math.min(Math.abs(B.v), (.35 + .045 * Math.abs(B.v)) * dt * 4.4);   // senza gas l'acqua frena
  if (B.thr >= 0 && B.v > vt && vt >= 0) B.v -= (B.v - vt) * Math.min(1, dt * (iy > .08 ? .8 : 1.6));
  // timone: gira di più in velocità, poco da fermo
  B.steer += (Math.max(-1, Math.min(1, ix)) - B.steer) * Math.min(1, dt * 5);
  // virata come un fuoribordo vero: da ferma col gas il getto dell'elica gira la barca quasi sul posto (fino a ~80°/s),
  // in velocità gira solo l'acqua che scorre sullo scafo e la virata si allarga (~18°/s a tutta)
  const sv = Math.abs(B.v), thrA = Math.abs(B.thr), slow = Math.max(0, 1 - sv / (.4 * vmax));
  const wash = 80 * thrA * slow * slow, flow = 42 * Math.min(1, sv / 3.5) * (1 - .58 * Math.min(1, sv / vmax));
  // in retro la poppa va dalla parte della levetta (levetta a sinistra = poppa a sinistra, prua a destra): getto dell'elica secondo il gas, acqua secondo il moto
  const rate = B.steer * (wash * Math.sign(B.thr) + flow * (B.v < 0 ? -1 : 1)) * (B.air ? .1 : 1) * (disl ? .5 : 1);
  B.h = (B.h + rate * dt + 360) % 360;
  // avanti, ma solo in acqua: contro riva, ponti bassi o altre barche si urta
  if (sv > .01){ const step = B.v * dt, nx = gmOff(B, B.h, step), tip = gmOff(nx, B.h, Math.sign(B.v) * B.L / 2), sides = [90, -90].map(a => gmOff(nx, B.h + a, B.Bw / 2));
    const wet = q => { if (biaMouth(q)) return true; const b = bits(q); return b === null || !!(b & 1); }, hitBoat = q => boats.some(o => o !== B && boatDistP(o, q) < .05) || NPC.boats.some(o => o.placed && boatDistP(o, q) < .05) || copAttive().some(o => !o.sink && boatDistP(o, q) < .05) || (BR.on && brHit(q)) || SLABS.some(s => (s.climb === "pole" || s.hard) && inRect(s, q));
    const nb = B === S.boat && !B.sink ? NPC.boats.find(o => o.placed && !o.sink && boatDistP(o, tip) < .3) : null;
    if (nb && (B.gond || nb.gond) && !(B.gond && nb.gond) && (sv + Math.abs(nb.v) * .6) * 3.6 > 4) gondCrash(B, nb);   // la gondola è la più fragile: qualsiasi barca la affonda
    else if (nb && (sv + Math.abs(nb.v) * .6) * 3.6 > 18) boatCrash(B, nb, sv + Math.abs(nb.v) * .6);
    if (wet(tip) && sides.every(wet) && !hitBoat(tip)){ B.lat = nx.lat; B.lng = nx.lng; }
    else { if (sv > 3){ hint("Hai urtato! Piano con le manovre"); if (navigator.vibrate) try{ navigator.vibrate(60); }catch(e){} } if (B === S.boat) hurt((sv * 3.6 - 12) / 45, "barca"); B.v *= -.15; } }
  // assetto: da fermo piatta, in partenza la prua si alza (scalino), planando l'angolo lo decide il trim
  const pl = disl ? 0 : Math.min(1, Math.max(0, (sv / vr - .35) / .25)), hump = (disl ? .25 : 1) * Math.exp(-Math.pow((sv / vr - .28) / .13, 2)) * Math.max(0, B.thr) * 6 + ing * 7 * Math.min(1, sv / 2);   // ingavonata: prua alta
  const trimDeg = B.trim <= opt ? -1.2 + 5.6 * B.trim / opt : 4.4 + .7 * (B.trim - opt);
  B.vent = B.trim >= opt + 2 && pl > .5 && Math.sin(B.porp) < -.35 ? Math.min(1, (B.trim - opt - 1) / 3) : 0;   // elica fuori dall'acqua
  if (jVent > 0 && B.thr > .2) B.vent = Math.max(B.vent, jVent * (.75 + .25 * Math.sin(B.porp * 2.3)));   // lift troppo alto: l'elica cavita
  B.porp += dt * 8.2; const porp = B.trim > opt ? Math.sin(B.porp) * .9 * (B.trim - opt) * pl : 0;   // sopra l'ottimo: la prua sale e scende (delfinamento)
  const pt = (hump + trimDeg * pl + porp) * Math.PI / 180;
  B.pitch += (pt - B.pitch) * Math.min(1, dt * (B.trim > opt ? 9 : 3));
  // a velocità alta la barca perde stabilità: oscilla da un lato all'altro (sopra il 70% della massima, di più con trim alto)
  B.wob = (B.wob || 0) + dt * (8.5 + Math.sin(B.porp * .37) * 2); const shake = disl ? 0 : Math.pow(Math.max(0, (sv / vmax - .7) / .3), 1.4) * (.05 + .012 * Math.max(0, B.trim - opt));
  B.roll += ((-B.steer * Math.min(1, sv / vmax) * (disl ? .05 : .14) + Math.sin(B.wob) * shake + Math.sin(B.wob * 2.7) * shake * .3) - B.roll) * Math.min(1, dt * 4);
  // planando lo scafo si alza: tocca l'acqua solo la parte di poppa (la barca ruota attorno alla poppa, non al centro)
  B.lift = pl * .14 * BOAT_K + Math.max(0, Math.sin(B.pitch)) * B.L * .48;
  // motore: si inclina col trim e gira col timone
  if (B.eng){ B.eng.rotation.set(0, B.steer * (disl ? .7 : .45), disl ? 0 : -B.trim * 1.6 * Math.PI / 180, "YZX"); if (B.engY0 == null || B.engM !== B.eng){ B.engM = B.eng; B.engY0 = B.eng.position.y; } B.eng.position.y = B.engY0 + jh * .012; }   // il lift alza il motore (12 cm in tutto)
  // in assetto: trim giusto e barca in planata
  const ok = B.trim === opt && B.planed && sv > vmax * .55 && (!JP || jd === 0);
  if (B === S.boat) assettoBanner(B, ok, ing, jd, JP, opt, jVent);
}
/* stato della barca, piccolo sopra trim e lift (nessuna istruzione): FUORI GIRI (trim o lift troppo alti), INGAVONATO (non sale in planata),
   IN ASSETTO, PLANATA (per 2,5 s appena entra in planata) */
function assettoBanner(B, ok, ing, jd, JP, opt, jVent){ const now = performance.now();
  if (B.planed && !B.wasPl) B.plT = now; B.wasPl = B.planed;
  const fg = (B.planed && (B.trim > opt || (JP && jd > 0))) || jVent > .2, st = fg ? "fg" : ing > 0 && B.thr > .3 && (B.ingT || 0) > .8 ? "ing" : ok ? "ass" : B.planed && now - (B.plT || 0) < 2500 ? "pla" : "";
  if (st === B.bnr) return; B.bnr = st; const el = $("#assetto"); el.className = st ? "on " + st : "";
  if (st) el.textContent = { fg: "Fuori giri", ing: "Ingavonato", ass: "In assetto", pla: "Planata" }[st];
  if (st === "ass" && navigator.vibrate) try{ navigator.vibrate([10, 40, 10]); }catch(e){} }
// mano sulla manetta: braccio sinistro (due ossa) puntato sulla manopola, ricalcolato a ogni fotogramma dopo l'animazione
const IK = { v: [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], q: new THREE.Quaternion(), q2: new THREE.Quaternion() };
function armIK(target){
  if (!IK.b){ IK.b = {}; model.traverse(o => { if (!o.isBone) return; if (/L_Upperarm_\d+$/.test(o.name)) IK.b.u = o; else if (/L_Forearm_\d+$/.test(o.name)) IK.b.f = o; else if (/L_Hand_\d+$/.test(o.name)) IK.b.h = o; }); }
  const { u, f, h } = IK.b; if (!u || !f || !h) return;
  const [U, F, H, E, t] = IK.v; u.getWorldPosition(U); f.getWorldPosition(F); h.getWorldPosition(H);
  const a = U.distanceTo(F), b = F.distanceTo(H), T = target.clone(), d = Math.min(a + b - 1e-3, Math.max(.05, U.distanceTo(T)));
  const dir = T.clone().sub(U).normalize(), cosA = (a * a + d * d - b * b) / (2 * a * d), sinA = Math.sqrt(Math.max(0, 1 - cosA * cosA));
  // gomito verso il basso e un po' in fuori
  const pole = new THREE.Vector3(0, -1, 0).add(F.clone().sub(U).normalize().multiplyScalar(.3)); const perp = pole.sub(dir.clone().multiplyScalar(pole.dot(dir))).normalize();
  E.copy(U).add(dir.multiplyScalar(cosA * a)).add(perp.multiplyScalar(sinA * a));
  const rot = (bone, from, to) => { IK.q.setFromUnitVectors(from.normalize(), to.normalize()); bone.getWorldQuaternion(IK.q2);
    const pq = new THREE.Quaternion(); bone.parent.getWorldQuaternion(pq); bone.quaternion.copy(pq.invert().multiply(IK.q.multiply(IK.q2))); bone.updateMatrixWorld(true); };
  rot(u, F.clone().sub(U), E.clone().sub(U));
  f.getWorldPosition(F); h.getWorldPosition(H); rot(f, H.clone().sub(F), T.clone().sub(F));
}
BB.addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); boardToggle(); });
$("#bGun").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); takeGun(); });
$("#bLoot").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); takeLoot(); });
$("#bTalk").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); if (SHOP_NEAR && SHOP_NEAR.cas){ casTalk(SHOP_NEAR); return; } if (SHOP_NEAR && SHOP_NEAR.squ){ squOpen(); return; } if (SHOP_NEAR && SHOP_NEAR.tab){ SHOP_NEAR.tab === "in" ? tabEnter(TAB.near) : SHOP_NEAR.tab === "out" ? tabExit() : tabOpen(); return; } if (SHOP_NEAR && SHOP_NEAR.mic){ SHOP_NEAR.mic === "in" ? micEnter() : micExit(); return; } if (SHOP_NEAR && SHOP_NEAR.cmp){ SHOP_NEAR.cmp === "in" ? cmpEnter() : SHOP_NEAR.cmp === "out" ? cmpExit() : cmpLift(); return; } if (SHOP_NEAR && SHOP_NEAR.chi){ SHOP_NEAR.chi === "in" ? chiEnter() : chiExit(); return; } if (SHOP_NEAR && SHOP_NEAR.pon){ SHOP_NEAR.pon === "in" ? ponEnter(PON.near, true) : SHOP_NEAR.pon === "out" ? ponExit() : ponOpen(); return; } if (SHOP_NEAR && SHOP_NEAR.ship){ SHOP_NEAR.ship === "in" ? shipEnter() : SHOP_NEAR.ship === "out" ? shipExit() : shipLiftOpen(); return; } if (SHOP_NEAR && SHOP_NEAR.house){ SHOP_NEAR.house === "in" ? houseEnter() : houseExit(); return; } if (SHOP_NEAR && SHOP_NEAR.bia){ SHOP_NEAR.bia === "shop" ? shopOpen(BIA_SHOP) : SHOP_NEAR.bia === "out" ? biaExit() : SHOP_NEAR.bia === "board" ? biaBoard() : biaEnter(SHOP_NEAR.bia); return; } if (SHOP_NEAR === SELVA) selvaEnter(); else if (SHOP_NEAR && SHOP_NEAR.pump) pumpOpen(SHOP_NEAR.P); else if (SHOP_NEAR) shopOpen(SHOP_NEAR); });
$("#shopX").addEventListener("click", e => { e.stopPropagation(); shopClose(); });
$("#shop").addEventListener("pointerdown", e => { e.stopPropagation(); if (e.target.id === "shop") shopClose(); });
addEventListener("keydown", e => { if (e.code === "KeyG") takeGun(); });
$("#trimUp").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); trimStep(1); });
$("#trimDn").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); trimStep(-1); });
$("#liftUp").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); liftStep(1); });
$("#liftDn").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); liftStep(-1); });
addEventListener("keydown", e => { if (!S.boat || (e.target && /INPUT|TEXTAREA/.test(e.target.tagName))) return; if (e.code === "KeyU") liftStep(1); if (e.code === "KeyJ") liftStep(-1); });
addEventListener("keydown", e => { if (!S.boat) return; if (e.code === "KeyR" || e.key === "+" || e.code === "PageUp") trimStep(1); if (e.code === "KeyV" || e.key === "-" || e.code === "PageDown") trimStep(-1); });
addEventListener("keydown", e => { if (e.code === "KeyB" || e.code === "Enter") boardToggle(); });
addEventListener("keydown", e => { if (e.code === "KeyT" && !/INPUT|TEXTAREA/.test((e.target || {}).tagName || "")) radioNext(); });
$("#radio").addEventListener("pointerdown", e => { e.preventDefault(); e.stopPropagation(); radioNext(); });
/* ---------- colonna d'acqua dietro il motore (rooster tail): più alta col trim su e con la velocità ----------
   Gocce (punti con trasparenza) lanciate dall'elica indietro e in alto, che ricadono; spostate in metri come il mondo. 220 punti, un solo disegno. */
const ROO = { N: 220, mesh: null, i: 0, acc: 0, last: null };
function rooInit(){
  const N = ROO.N; ROO.p = new Float32Array(N * 3); ROO.v = new Float32Array(N * 3); ROO.life = new Float32Array(N); ROO.max = new Float32Array(N);
  // gocce: piccole sfere bianche, tutte in un solo disegno (InstancedMesh); sbiadiscono rimpicciolendosi
  ROO.mesh = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.16 * MAN_K, 0), new THREE.MeshBasicMaterial({ color: 0xeef8ff, transparent: true, opacity: .8, depthWrite: false }), N);
  ROO.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); ROO.mesh.frustumCulled = false; ROO.mesh.renderOrder = 3; ROO.mesh.count = N; ROO.m4 = new THREE.Matrix4(); for (let i = 0; i < N; i++){ ROO.max[i] = -1; ROO.mesh.setMatrixAt(i, ROO.m4.makeScale(0, 0, 0)); } WGRP.add(ROO.mesh);
}
function rooTick(dt){
  const B = S.boat;
  // il mondo si sposta col personaggio: le gocce già lanciate restano dove sono
  const k = gmM(S.lat); let dx = 0, dz = 0; if (ROO.last){ dx = (S.lng - ROO.last.lng) * k.x; dz = -(S.lat - ROO.last.lat) * k.y; } ROO.last = { lat: S.lat, lng: S.lng };
  // forza: da trim 3 in su, cresce col trim (motore inclinato) e con la velocità
  const kT = B ? Math.max(0, Math.min(1, (B.trim - 2) / 8)) : 0, kV = B ? Math.max(0, Math.min(1, (Math.abs(B.v) - 3) / (B.vmax * .5))) : 0, pow = kT * kV * (B && B.v > 0 ? 1 : 0);
  if (!ROO.mesh){ if (pow <= 0) return; rooInit(); }
  if (pow > 0){ ROO.acc += dt * (60 + 260 * pow);
    const r = B.h * Math.PI / 180, fx = Math.sin(r), fz = -Math.cos(r), st = B.L / 2 + .25 * MAN_K;
    const up = Math.sqrt(2 * 9.8 * (.35 + 2.6 * Math.pow(pow, 1.2)) * MAN_K), back = 1.5 + Math.abs(B.v) * .18;
    while (ROO.acc >= 1){ ROO.acc -= 1; const i = ROO.i = (ROO.i + 1) % ROO.N, o = i * 3, sp = (Math.random() - .5);
      ROO.p[o] = -fx * st + fz * sp * .25; ROO.p[o + 1] = .05; ROO.p[o + 2] = -fz * st - fx * sp * .25;
      const u = up * (.75 + Math.random() * .4), b2 = back * (.7 + Math.random() * .6) + Math.abs(B.v) * .6;   // gocce che seguono la barca un po' e poi restano indietro
      ROO.v[o] = -fx * b2 + fx * B.v * .55 + (Math.random() - .5) * .9; ROO.v[o + 1] = u; ROO.v[o + 2] = -fz * b2 + fz * B.v * .55 + (Math.random() - .5) * .9;
      ROO.life[i] = 0; ROO.max[i] = .7 + Math.random() * .7; } }
  let any = false;
  const hide = () => ROO.m4.makeScale(0, 0, 0);
  for (let i = 0; i < ROO.N; i++){ const o = i * 3; if (ROO.max[i] <= 0) { if (ROO.max[i] === 0){ ROO.mesh.setMatrixAt(i, hide()); ROO.max[i] = -1; } continue; }
    ROO.life[i] += dt; if (ROO.life[i] > ROO.max[i] || ROO.p[o + 1] < -.1){ ROO.max[i] = 0; ROO.mesh.setMatrixAt(i, hide()); ROO.max[i] = -1; continue; }
    any = true; ROO.v[o + 1] -= 9.8 * MAN_K * dt * .9; ROO.v[o] *= .985; ROO.v[o + 2] *= .985;
    ROO.p[o] += ROO.v[o] * dt - dx; ROO.p[o + 1] += ROO.v[o + 1] * dt; ROO.p[o + 2] += ROO.v[o + 2] * dt - dz;
    const a = 1 - ROO.life[i] / ROO.max[i], sc = .35 + .9 * a * (1 + ROO.life[i]);   // si allarga un po' salendo e sparisce alla fine
    ROO.m4.makeScale(sc, sc, sc).setPosition(ROO.p[o], ROO.p[o + 1], ROO.p[o + 2]); ROO.mesh.setMatrixAt(i, ROO.m4); }
  ROO.mesh.visible = any; ROO.mesh.instanceMatrix.needsUpdate = true;
}
/* ---------- scia della barca: un nastro di schiuma dietro la poppa (40 punti × 5 vertici, un solo disegno) ----------
   ogni 0,1 s si ricorda dov'era la poppa; il nastro si allarga con l'età (le due onde della scia che si aprono) e sbiadisce in 4 s */
const WAKE = { N: 40, T: 4, pts: [], acc: 0, mesh: null };
function wakeInit(){
  const N = WAKE.N, geo = new THREE.BufferGeometry(), idx = [];
  geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(N * 5 * 3), 3).setUsage(THREE.DynamicDrawUsage));
  geo.setAttribute("color", new THREE.BufferAttribute(new Float32Array(N * 5 * 4), 4).setUsage(THREE.DynamicDrawUsage));
  for (let i = 0; i < N - 1; i++) for (let j = 0; j < 4; j++){ const a = i * 5 + j, b = a + 1, c = a + 5, d = c + 1; idx.push(a, c, b, b, c, d); }
  geo.setIndex(idx);
  WAKE.mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
  WAKE.mesh.frustumCulled = false; WAKE.mesh.renderOrder = 1; WGRP.add(WAKE.mesh);
}
const WAKE_PROF = [[-1, 0], [-.55, 1], [0, .55], [.55, 1], [1, 0]];   // da sinistra a destra: bordo, cresta, schiuma dell'elica, cresta, bordo
function wakeTick(dt){
  const B = S.boat;
  // nuovi punti solo con la barca che corre; senza barca la scia finisce di sbiadire
  if (B && Math.abs(B.v) > 1){ WAKE.acc += dt; if (WAKE.acc > .1){ WAKE.acc = 0; const st = gmOff(B, (B.h + 180) % 360, B.L / 2 * .95);
    WAKE.pts.unshift({ lat: st.lat, lng: st.lng, h: B.h, w: B.Bw * .45, v: Math.abs(B.v), age: 0 }); if (WAKE.pts.length > WAKE.N) WAKE.pts.length = WAKE.N; } }
  WAKE.pts.forEach(p => p.age += dt); while (WAKE.pts.length && WAKE.pts[WAKE.pts.length - 1].age > WAKE.T) WAKE.pts.pop();
  if (!WAKE.pts.length){ if (WAKE.mesh) WAKE.mesh.visible = false; return; }
  if (!WAKE.mesh) wakeInit();
  const P = WAKE.mesh.geometry.attributes.position, C = WAKE.mesh.geometry.attributes.color, k = gmM(S.lat), n = WAKE.pts.length;
  // il primo punto è sempre attaccato alla poppa di adesso
  const pts = B && Math.abs(B.v) > 1 ? [Object.assign({}, WAKE.pts[0], gmOff(B, (B.h + 180) % 360, B.L / 2 * .95), { h: B.h, age: 0 })].concat(WAKE.pts) : WAKE.pts;
  const m = Math.min(WAKE.N, pts.length);
  for (let i = 0; i < m; i++){ const p = pts[i], e = (p.lng - S.lng) * k.x, nn = (p.lat - S.lat) * k.y, r = p.h * Math.PI / 180;
    const hw = p.w + p.age * p.v * .32, fade = Math.pow(Math.max(0, 1 - p.age / WAKE.T), 1.6) * Math.min(1, p.v / 6), px = Math.cos(r), pz = Math.sin(r);   // perpendicolare alla rotta
    WAKE_PROF.forEach(([u, a], j) => { const o = i * 5 + j, cc = j === 2 ? Math.max(0, 1 - p.age / 1.6) : 1;
      P.array[o * 3] = e + u * hw * px; P.array[o * 3 + 1] = .07; P.array[o * 3 + 2] = -(nn - u * hw * pz);
      C.array[o * 4] = .93; C.array[o * 4 + 1] = .97; C.array[o * 4 + 2] = 1; C.array[o * 4 + 3] = a * cc * fade * .85; }); }
  WAKE.mesh.geometry.setDrawRange(0, Math.max(0, m - 1) * 24); P.needsUpdate = true; C.needsUpdate = true; WAKE.mesh.visible = m > 1;
}
/* ---------- onde dei taxi ----------
   Ogni taxi (NPC o guidato) che va sopra ~5 km/h lascia a poppa, ogni 0,3 s, un punto d'onda. Da ogni punto partono due creste (dritta e sinistra)
   che si allontanano dalla rotta a c = 0,35 × velocità del taxi (angolo di Kelvin ~19°: la V della scia nasce da sola unendo i punti), fino a 30 m,
   con l'altezza che cala: A = A0 × (1 − r/30)^1,3, A0 = 0,006 × (km/h)^1,5 (max 0,6 m: ~0,5 m a 20 km/h in laguna). Una cresta che tocca la riva si spegne.
   La tua barca galleggia su 4 punti (prua/poppa × dritta/sinistra) come un corpo rigido: ogni punto è una molla che spinge ma non tira (l'acqua non trattiene).
   Se la superficie scende più in fretta della gravità la barca si stacca e vola (rampa); presa storta, un lato si alza prima dell'altro e la barca ruota;
   oltre ~75° di sbandamento (o 70° di beccheggio) si ribalta. Atterraggi duri: danni e velocità persa. */
const WAVE = { src: new Map(), mesh: null, R: 30, EMIT: .3, MAXV: 6000, chk: 0 };
const WAVE_RAMP = 1;   // l'onda fa da rampa: velocità verticale = velocità della barca × pendenza (max ~20°)
const WAVE_G = 9.81, WAVE_K = 80, WAVE_C = 9, WAVE_Q = 4, WAVE_T = 1.3;   // T = urto sullo spigolo della carena presa storta (fa rollare, cresce con la velocità)
const isTaxiBoat = B => !!B && !B.gond && /taxi|vizianello/i.test(B.name || "");
const waveMaker = B => !!B && !B.gond && !(B.dv && B.dv.oar);
// onda in proporzione al peso: il taxi (~2,2 t) pieno, un cofano (~0,7 t) poco più della metà, una barchetta meno
const waveK = B => { if (B.wk) return B.wk; if (isTaxiBoat(B)) return 1; const kg = (B.dv && B.dv.kg) || 800; return Math.max(.35, Math.min(1, Math.sqrt(kg / 2200))); };
/* a piedi le onde si ricalcolano 20 volte al secondo; in barca le creste servono a ogni fotogramma (la barca ci salta sopra) ma il disegno si rifà 30 volte al secondo.
   In mezzo il disegno si sposta soltanto. Prima si rifaceva tutto a ogni fotogramma (più di metà dei calcoli del gioco) e si rimandavano ~330 KB alla scheda grafica. */
function waveTick(dt, now){
  const me = S.boat && !S.boat.croL; WAVE.ac = (WAVE.ac || 0) + dt;
  if (me || now - (WAVE.eT || 0) > 48){ WAVE.eT = now; waveEmit(WAVE.ac, now); WAVE.ac = 0; }
  if (me) waveBoat(S.boat, dt, now);
  if (now - (WAVE.dT || 0) > (me ? 30 : 48)){ WAVE.dT = now; waveDraw(); WAVE.at = { lat: S.lat, lng: S.lng }; if (WAVE.mesh) WAVE.mesh.position.set(0, 0, 0); }
  else if (WAVE.mesh && WAVE.at){ const k = gmM(S.lat); WAVE.mesh.position.set((WAVE.at.lng - S.lng) * k.x, 0, -(WAVE.at.lat - S.lat) * k.y); } }
function waveEmit(dt, now){
  const t = now / 1000, list = [];
  // tutte le barche a motore fanno onda (non le gondole): NPC, quelle della darsena/tue e gli Alilaguna
  for (const B of NPC.boats) if (B.placed && !B.sink && waveMaker(B)) list.push(B);
  for (const B of boats) if (!B.sink && !B.gone && waveMaker(B) && Math.abs(B.v || 0) > .1) list.push(B);
  for (const A of ALI.list) if (A.lat){ A.v = ALI.V; A.wk = 1; list.push(A); }
  const k = gmM(S.lat);
  for (const B of list){ const v = Math.abs(B.v || 0), d = Math.hypot((B.lat - S.lat) * k.y, (B.lng - S.lng) * k.x);
    let W = WAVE.src.get(B); if (!W){ if (v < 1.5 || d > 600) continue; W = { pts: [], acc: 0 }; WAVE.src.set(B, W); }
    W.acc += dt; if (v >= 1.5 && d < 600 && W.acc >= WAVE.EMIT){ W.acc = 0; const kmh = v * 3.6, st = gmOff(B, (B.h + 180) % 360, B.L / 2);
      W.pts.unshift({ lat: st.lat, lng: st.lng, h: B.h, t, A0: Math.min(1.2, .012 * Math.pow(kmh, 1.5)) * waveK(B), w: .6 + .05 * kmh, c: Math.max(.6, .35 * v), dead: [0, 0] }); } }
  // via le creste arrivate a 30 m (o vecchie), e i taxi senza più onde
  for (const [B, W] of WAVE.src){ while (W.pts.length){ const p = W.pts[W.pts.length - 1], age = t - p.t; if (p.c * age > WAVE.R || age > 40) W.pts.pop(); else break; }
    if (!W.pts.length && (Math.abs(B.v || 0) < 1.5 || !B.placed && NPC.boats.includes(B))) WAVE.src.delete(B); }
  // le creste che arrivano sulla riva si rompono (una volta ogni 0,2 s)
  WAVE.chk += dt; if (WAVE.chk > .2){ WAVE.chk = 0;
    for (const W of WAVE.src.values()) for (const p of W.pts){ const r = Math.min(WAVE.R, p.c * (t - p.t)); if (r < 1) continue;
      [1, -1].forEach((sd, j) => { if (p.dead[j]) return; const q = gmOff(p, (p.h + 90 * sd + 360) % 360, r), b = bits(q); if (b !== null && !(b & 1)) p.dead[j] = 1; }); } }
  // creste di adesso in metri locali (attorno a te)
  WAVE.cr = [];
  for (const [B, W] of WAVE.src){ const own = B === S.boat; for (const [j, sd] of [[0, 1], [1, -1]]){ const L = [];
    for (const p of W.pts){ const age = t - p.t, r = Math.min(WAVE.R, p.c * age), A = p.dead[j] ? 0 : p.A0 * Math.pow(Math.max(0, 1 - r / WAVE.R), 1.3) * Math.min(1, age / .4);
      const a = (p.h + 90 * sd) * Math.PI / 180, e = (p.lng - S.lng) * k.x + Math.sin(a) * r, n = (p.lat - S.lat) * k.y + Math.cos(a) * r;
      L.push({ e, n, A, w: p.w, dx: Math.sin(a), dn: Math.cos(a) }); }
    if (L.length > 1) WAVE.cr.push({ L, own }); } }
}
// altezza dell'acqua (m) in un punto locale (e, n): la cresta più alta che lo copre, profilo cos² largo 2w
function waveAt(e, n){
  const kk = gmM(S.lat); let h = 0;
  if (!BR.on){ const lt = S.lat + n / kk.y, lg = S.lng + e / kk.x; h = Math.max(0, lagAt(lt, lg)); }   // onde di laguna (solo le creste: le molle spingono e non tirano)
  const cr = WAVE.cr; if (!cr) return h; const hb = h; h = 0;
  for (const C of cr){ if (C.own) continue; const L = C.L;
    for (let i = 0; i < L.length - 1; i++){ const a = L[i], b = L[i + 1]; if (a.A < .015 && b.A < .015) continue;
      const wm = Math.max(a.w, b.w); if (Math.min(a.e, b.e) - wm > e || Math.max(a.e, b.e) + wm < e || Math.min(a.n, b.n) - wm > n || Math.max(a.n, b.n) + wm < n) continue;
      const ux = b.e - a.e, un = b.n - a.n, l2 = ux * ux + un * un; if (l2 > 150) continue;   // pezzo troppo lungo (il taxi ha girato): niente cresta
      const u = l2 ? Math.max(0, Math.min(1, ((e - a.e) * ux + (n - a.n) * un) / l2)) : 0, d = Math.hypot(e - a.e - u * ux, n - a.n - u * un);
      const w = a.w + (b.w - a.w) * u; if (d >= w) continue; const A = a.A + (b.A - a.A) * u, c = Math.cos(Math.PI / 2 * d / w), hh = A * c * c; if (hh > h) h = hh; } }
  return hb + h;
}
// la tua barca sulle onde: corpo rigido su 4 molle (spingono ma non tirano)
function waveBoat(B, dt, now){
  if (!B || B.gone){ return; }
  if (B.cap){ const ct = (now - B.cap.t0) / 1000; B.wr += (B.cap.sd * Math.PI - B.wr) * Math.min(1, dt * 3.2); B.wp *= .95; B.wy += (-.35 - B.wy) * Math.min(1, dt * 1.5); B.air = false; if (!B.sink && ct > 2) B.cap = null; return; }
  if (B.sink){ B.wy *= .9; B.wp *= .9; B.wr *= .9; B.air = false; return; }
  const k = gmM(S.lat), e0 = (B.lng - S.lng) * k.x, n0 = (B.lat - S.lat) * k.y, r = B.h * Math.PI / 180, fx = Math.sin(r), fn = Math.cos(r), sx = Math.cos(r), sn = -Math.sin(r);
  const X = B.L * .42, Z = B.Bw * .42, P = [[X, Z], [X, -Z], [-X, Z], [-X, -Z]];   // [avanti, a dritta]
  const hNow = P.map(([x, z]) => waveAt(e0 + fx * x + sx * z, n0 + fn * x + sn * z));
  const hPrev = B.wh || hNow; B.wh = hNow;
  if (B.wy == null){ B.wy = B.wvy = B.wp = B.wwp = B.wr = B.wwr = 0; }
  const quiet = hNow.every(h => h < .005) && Math.abs(B.wy) < .004 && Math.abs(B.wvy) < .02 && Math.abs(B.wp) < .002 && Math.abs(B.wr) < .002 && Math.abs(B.wwp) < .02 && Math.abs(B.wwr) < .02;
  if (quiet){ B.wy = B.wvy = B.wp = B.wwp = B.wr = B.wwr = 0; B.air = false; return; }
  // rampa: la faccia dell'onda che sale davanti è una rampa; finché lo scafo la tocca sale con la sua pendenza (vy = velocità × pendenza),
  // e in cima, dove l'acqua scende, continua per conto suo: esce dall'acqua e vola (le molle spingono ma non tirano)
  const hMax = Math.max(...hNow), vCap = 3 + 6 * hMax;   // il salto dipende dall'onda: ~0,2 m → ~4 m/s (0,8 m), 0,5 m → 6 m/s (1,8 m), 1 m → 9 m/s (4 m)
  { const hb = (hNow[0] + hNow[1]) / 2, bx = e0 + fx * X, bn = n0 + fn * X, sp = B.v || 0;
    // pendenza della faccia dell'onda proprio sotto la prua (±0,4 m lungo la rotta), massimo ~20°
    const slope = Math.min(.35, (waveAt(bx + fx * .4, bn + fn * .4) - waveAt(bx - fx * .4, bn - fn * .4)) / .8);
    const touching = hNow.some((v, c) => v + WAVE_G / WAVE_K - (B.wy + P[c][0] * Math.sin(B.wp) - P[c][1] * Math.sin(B.wr)) > 0);
    if (touching && sp > 3 && slope > .04){ const vr = Math.min(vCap, sp * slope * WAVE_RAMP); if (vr > B.wvy) B.wvy = vr; } }   // rampa di ~20° al massimo; più alta l'onda, più alto il salto (fino a ~7 m/s ≈ 2,5 m)
  const N = 6, h = Math.min(dt, .05) / N, s0 = WAVE_G / WAVE_K, Ip = (2 * X) * (2 * X) / 12 * 2.5, Ir = (2 * Z) * (2 * Z) / 12 * 3.2, wasAir = B.air, vyIn = B.wvy;
  let wet = 0, minVy = 0; const vy0 = B.wvy;
  for (let st = 1; st <= N; st++){ const f = st / N; let Fy = 0, Tp = 0, Tr = 0; wet = 0;
    for (let c = 0; c < 4; c++){ const [x, z] = P[c], hs = hPrev[c] + (hNow[c] - hPrev[c]) * f, dhs = (hNow[c] - hPrev[c]) / Math.max(dt, 1e-3);
      const zc = B.wy + x * Math.sin(B.wp) - z * Math.sin(B.wr), vz = B.wvy + x * Math.cos(B.wp) * B.wwp - z * Math.cos(B.wr) * B.wwr, sub = hs + s0 - zc;
      if (sub <= 0) continue; wet++; const rv = dhs - vz, F = Math.max(0, WAVE_K * sub + WAVE_C * rv + (rv > 0 ? WAVE_Q * rv * rv : 0)) / 4; Fy += F; Tp += F * x; Tr -= F * z + (rv > 0 ? WAVE_T * Math.abs(B.v) * rv * z / 4 : 0); }   // + spinta da impatto della carena planante (col quadrato della velocità relativa)
    B.wvy += (Fy - WAVE_G) * h; B.wwp += (Tp / Ip - (wet ? 5 * B.wwp : 0)) * h;   /* in acqua lo scafo lungo frena il beccheggio */ B.wwr += (Tr / Ir - (B.wr * 4.5 + B.wwr * 2.2) * (wet ? 1 : 0)) * h;   // stabilità di forma: lo scafo raddrizza in acqua
    if (!wet){ B.wwp *= 1 - 2 * h; B.wwr *= 1 - .8 * h;
      // in volo la levetta raddrizza la barca: di lato fa rollare (contro lo sbandamento), indietro alza la prua, avanti l'abbassa solo se è alta
      if (B === S.boat){ const st = B.steer || 0, th = B.thr || 0;
        B.wwr += st * 7 * h; if (st * B.wr < 0) B.wwr *= 1 - 2.5 * Math.abs(st) * h;
        if (th < 0) B.wwp += -th * 4 * h; else if (B.wp > .05) B.wwp -= th * 4 * h; } }
    if (wet) B.wwp = Math.max(-1.6, Math.min(1.6, B.wwp));
    B.wwr = Math.max(-.7, Math.min(.7, B.wwr));   // la barca rolla al massimo di ~40°/s (richiesta di Pietro: prima si ribaltava troppo facilmente)   // l'urto sulla cresta alza la prua ma non fa fare il giro della morte
    if (wet && B.wvy > Math.max(vCap, vy0)) B.wvy = Math.max(vCap, vy0);   // le spinte della carena non lanciano più in alto della rampa (in volo niente limiti)
    B.wy += B.wvy * h; B.wp += B.wwp * h; B.wr += B.wwr * h; minVy = Math.min(minVy, B.wvy); }
  B.air = wet === 0;
  // atterraggio
  if (wasAir && !B.air && B === S.boat){ const imp = -vyIn;
    if (imp > 6){ hurt((imp - 6) / 9, "barca"); B.v *= 1 - Math.min(.3, .03 * imp); if (navigator.vibrate) try{ navigator.vibrate(Math.round(30 + imp * 25)); }catch(e){} }
    if (B.wp < -.4 && B.v > 12){ B.v *= .55; hint("Atterrato di prua: la barca pianta il muso!", 2200); }
    if (Math.abs(B.wr) > 1.15) waveCapsize(B, now); }
  if (B.air && B.thr > .2) B.vent = 1;   // in volo l'elica gira a vuoto
  if (Math.abs(B.wr) > 1.5 || Math.abs(B.wp) > 1.3) waveCapsize(B, now);
}
function waveCapsize(B, now){
  if (B.cap || B.sink) return; B.cap = { t0: now, sd: Math.sign(B.wr || 1) }; B.v *= .2; B.thr = 0;
  B.sink = { t0: now + 1500 };   // si rovescia, poi va giù come un'affondata
  hint("Onda presa storta a tutta velocità: la barca si è ribaltata!", 3800); if (navigator.vibrate) try{ navigator.vibrate([120, 60, 200]); }catch(e){}
  if (B === S.boat && !BR.on) setTimeout(() => { try{ sinkMine(B); }catch(e){} }, 4000);
}
// creste disegnate: nastri bianchi rialzati lungo le creste (fino a 250 m da te)
function waveDraw(){
  const cr = WAVE.cr || []; if (!cr.length){ if (WAVE.mesh) WAVE.mesh.visible = false; return; }
  if (!WAVE.mesh){ const g = new THREE.BufferGeometry(), M = WAVE.MAXV;
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(M * 3), 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(M * 4), 4).setUsage(THREE.DynamicDrawUsage));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(M * 4), 1).setUsage(THREE.DynamicDrawUsage));
    WAVE.mesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
    WAVE.mesh.frustumCulled = false; WAVE.mesh.renderOrder = 1; WGRP.add(WAVE.mesh); }
  const g = WAVE.mesh.geometry, P = g.attributes.position.array, C = g.attributes.color.array, I = g.index.array; let v = 0, ii = 0;
  for (const cr0 of cr){ let run = -1;
    for (let i = 0; i < cr0.L.length; i++){ const q = cr0.L[i], far = Math.abs(q.e) > 250 || Math.abs(q.n) > 250;
      const prev = i ? cr0.L[i - 1] : null, gap = prev && ((q.e - prev.e) ** 2 + (q.n - prev.n) ** 2 > 150);
      if (q.A < .015 || far || gap){ run = -1; if (q.A < .015 || far) continue; }
      if (v + 3 > WAVE.MAXV) break;
      const w = q.w * .9, y0 = .06, y1 = .06 + q.A * .85, al = Math.min(.8, q.A * 1.9);
      [[-w, y0, 0], [0, y1, al], [w, y0, 0]].forEach(([o, y, a], j) => { const b = (v + j) * 3, c4 = (v + j) * 4;
        P[b] = q.e + q.dx * o; P[b + 1] = y; P[b + 2] = -(q.n + q.dn * o); const wht = j === 1;
        C[c4] = wht ? .95 : .55; C[c4 + 1] = wht ? .98 : .75; C[c4 + 2] = wht ? 1 : .78; C[c4 + 3] = a; });
      if (run >= 0 && ii + 12 <= I.length) for (let j = 0; j < 2; j++){ const a = run + j, b2 = a + 1, c2 = v + j, d2 = c2 + 1; I[ii++] = a; I[ii++] = c2; I[ii++] = b2; I[ii++] = b2; I[ii++] = c2; I[ii++] = d2; }
      run = v; v += 3; } }
  g.setDrawRange(0, ii); WAVE.mesh.visible = ii > 0; if (!ii) return;
  for (const [a, n] of [[g.attributes.position, v * 3], [g.attributes.color, v * 4], [g.index, ii]]){ a.clearUpdateRanges(); a.addUpdateRange(0, n); a.needsUpdate = true; }
}
/* ---------- navigatore: cerca la destinazione (stesse ricerche di Naviga: posti, civici veneziani, indirizzi) e indica la strada ---------- */
const GS = { t: 0, seq: 0, list: [] };
const gsIn = $("#gsIn"), gsRes = $("#gsRes"), gsF = $("#gs");
const fmtM = m => m < 1000 ? Math.round(m) + " m" : (m / 1000).toFixed(1).replace(".", ",") + " km";
const distTo = p => { const k = gmM(S.lat); return Math.hypot((p.lat - S.lat) * k.y, (p.lng - S.lng) * k.x); };
async function gsSearch(q){ return;   // ricerca tolta: niente ricerche (pesanti) nel gioco
  const my = ++GS.seq, out = [], add = L => (L || []).forEach(r => { if (r && isFinite(r.lat) && !out.some(o => distTo(o) >= 0 && Math.abs(o.lat - r.lat) < 3e-4 && Math.abs(o.lng - r.lng) < 3e-4)) out.push(r); });
  try{ if (typeof civicoSearch === "function") add(await civicoSearch(q)); }catch(e){}
  try{ if (typeof localSearch === "function") add(localSearch(q)); }catch(e){}
  if (my !== GS.seq) return; gsShow(out, true);
  try{ if (typeof photon === "function") add(await photon(q));
    else { const j = await fetch("https://photon.komoot.io/api/?limit=8&lat=45.437&lon=12.333&bbox=12.10,45.18,12.65,45.62&q=" + encodeURIComponent(q)).then(r => r.json());
      add((j.features || []).map(f => ({ name: (f.properties || {}).name || q, sub: [(f.properties || {}).street, (f.properties || {}).city].filter(Boolean).join(", "), lat: f.geometry.coordinates[1], lng: f.geometry.coordinates[0] }))); } }catch(e){}
  if (my !== GS.seq) return; gsShow(out, false);
}
function gsShow(L, busy){
  GS.list = L.slice(0, 8);
  gsRes.innerHTML = GS.list.length ? GS.list.map((r, i) => `<button data-i="${i}">${String(r.name || "").replace(/</g, "&lt;")}<small>${String((r.sub || "").split(" · ")[0] || "").replace(/</g, "&lt;")}${r.sub ? " · " : ""}${fmtM(distTo(r))}</small></button>`).join("")
    : `<p>${busy ? "Cerco…" : "Nessun posto trovato in laguna"}</p>`;
  gsRes.classList.add("on");
}
gsIn.addEventListener("input", () => { gsF.classList.toggle("full", !!gsIn.value); clearTimeout(GS.t); const q = gsIn.value.trim();
  if (q.length < 2){ gsRes.classList.remove("on"); return; } GS.t = setTimeout(() => gsSearch(q), 350); });
gsF.addEventListener("submit", e => { e.preventDefault(); if (GS.list[0]) pick(GS.list[0]); else if (gsIn.value.trim().length >= 2) gsSearch(gsIn.value.trim()); });
gsRes.addEventListener("click", e => { const b = e.target.closest("button[data-i]"); if (b) pick(GS.list[+b.dataset.i]); });
$("#gsX").addEventListener("click", () => { gsIn.value = ""; gsF.classList.remove("full"); gsRes.classList.remove("on"); S.wp = null; S.route = null; store.set("ln_gtv_wp", null); radarWp(); RLAST = null; });
["pointerdown", "touchstart"].forEach(ev => { $("#top").addEventListener(ev, e => e.stopPropagation()); });
function pick(r){ gsRes.classList.remove("on"); gsIn.value = r.name || ""; gsF.classList.add("full"); gsIn.blur(); setDest({ lat: r.lat, lng: r.lng, name: r.name || "" }); }
function setDest(p){
  S.wp = { lat: p.lat, lng: p.lng, name: p.name || "" }; S.wpT = 0; store.set("ln_gtv_wp", S.wp); radarWp();
  if (rescDest(p)) return;   // soccorso: la barca che ti ha raccolto ti porta lì
  hint(p.name ? "Destinazione: " + p.name + " · la vedi sul radar" : "Destinazione segnata: la vedi sul radar", 3200); routeTo();
}
// percorso: a piedi sulla rete delle calli e dei ponti di Naviga, in barca sulla rete dei canali; se non c'è, linea d'aria
async function routeTo(){
  // niente calcolo del percorso: la destinazione si vede solo sul radar, sulla mappa grande e con la colonna nel mondo
  S.route = null; if (ROUTE.mesh) ROUTE.mesh.visible = false; return;
  if (!S.wp || S.wp.taxi) return; const my = (GS.rq = (GS.rq || 0) + 1), from = { lat: S.lat, lng: S.lng }, to = { lat: S.wp.lat, lng: S.wp.lng };
  GS.rt = performance.now(); GS.mode = S.boat ? "barca" : "piedi";
  let R = null;
  try{ if (S.boat && typeof computeRoute === "function") R = computeRoute(from, to); else if (!S.boat && typeof walkRoute === "function") R = await walkRoute(from, to); }catch(e){ R = null; }
  if (my !== GS.rq || !S.wp) return;
  const pts = (R && R.pts || []).map(q => Array.isArray(q) ? { lat: q[0], lng: q[1] } : { lat: q.lat, lng: q.lng }).filter(q => isFinite(q.lat) && isFinite(q.lng));
  S.route = pts.length > 1 ? pts.concat([to]) : [from, to]; S.routeI = 0; RLAST = null; routeMeshBuild(true);
}
// avanzamento lungo il percorso e ricalcolo se ti allontani più di 35 m (al massimo ogni 6 s)
function routeTick(now){
  if (!S.wp || !S.route) { if (ROUTE.mesh) ROUTE.mesh.visible = false; return; }
  const R = S.route; let best = S.routeI || 0, bd = 1e9;
  for (let i = Math.max(0, best - 2); i < Math.min(R.length, best + 40); i++){ const d = distTo(R[i]); if (d < bd){ bd = d; best = i; } }
  S.routeI = best;
  // fuori strada: si ricalcola, ma se il percorso nuovo non si aggancia si riprova sempre più di rado (6 s → 60 s)
  const off = bd > 35 || GS.mode !== (S.boat ? "barca" : "piedi");
  if (!off) GS.fail = 0;
  else if (now - (GS.rt || 0) > Math.min(60000, 6000 * 2 ** (GS.fail || 0))){ GS.fail = (GS.fail || 0) + 1; routeTo(); }
  if (now - (ROUTE.t || 0) > 250){ ROUTE.t = now; routeMeshBuild(); }
}
// la strada da seguire disegnata per terra (o sull'acqua): nastro viola semitrasparente per i prossimi 220 m
const ROUTE = { mesh: null, t: 0, N: 90 };
function routeMeshBuild(){
  if (!S.route) return;
  if (!ROUTE.mesh){ const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(ROUTE.N * 2 * 3), 3).setUsage(THREE.DynamicDrawUsage));
    const idx = []; for (let i = 0; i < ROUTE.N - 1; i++){ const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } geo.setIndex(idx);
    ROUTE.mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0xc13cff, transparent: true, opacity: .55, depthWrite: false, side: THREE.DoubleSide }));
    ROUTE.mesh.frustumCulled = false; ROUTE.mesh.renderOrder = 2; scene.add(ROUTE.mesh); }
  // punti ogni ~3 m dal personaggio in avanti
  const k = gmM(S.lat), P = [{ e: 0, n: 0 }], R = S.route; let len = 0;
  for (let i = (S.routeI || 0) + 1; i < R.length && len < 220 && P.length < ROUTE.N; i++){ const e = (R[i].lng - S.lng) * k.x, n = (R[i].lat - S.lat) * k.y, l = P[P.length - 1], d = Math.hypot(e - l.e, n - l.n);
    const st = Math.max(1, Math.ceil(d / 3)); for (let j = 1; j <= st && P.length < ROUTE.N; j++) P.push({ e: l.e + (e - l.e) * j / st, n: l.n + (n - l.n) * j / st }); len += d; }
  const A = ROUTE.mesh.geometry.attributes.position.array, w = (S.boat ? 1.6 : .55) * MAN_K, y = S.boat ? .09 : .12;
  for (let i = 0; i < P.length; i++){ const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], dx = b.e - a.e, dn = b.n - a.n, L = Math.hypot(dx, dn) || 1, px = -dn / L * w / 2, pn = dx / L * w / 2;
    A.set([P[i].e + px, y, -(P[i].n + pn), P[i].e - px, y, -(P[i].n - pn)], i * 6); }
  ROUTE.mesh.geometry.setDrawRange(0, Math.max(0, P.length - 1) * 6); ROUTE.mesh.geometry.attributes.position.needsUpdate = true; ROUTE.mesh.visible = P.length > 1;
}

/* ---------- salvataggio: ogni 30 s e quando esci (posizione, barche spostate, a bordo, trim, destinazione) ---------- */
let NOSAVE = false;
function saveGame(){
  if (!S.moored || NOSAVE || MIS.on || NOST) return;
  const sv = { t: Date.now(), lat: S.lat, lng: S.lng, fl: S.cl ? floorAt(S, S.fl) || 0 : S.fl, hdg: S.hdg, boat: S.boat && !S.boat.noSave ? boats.indexOf(S.boat) : -1,
    v: 3, boats: boats.filter(B => !B.hullId && !B.noSave).map(B => ({ lat: B.lat, lng: B.lng, h: B.h, trim: B.trim, fuel: B.fuel, tank: B.tank })), my: S.myBoat ?? -1, myKey: S.myKey || null, wp: S.wp || null };
  store.set("ln_gtv_save", sv);
  // le barche comprate: posizione, benzina e tanica nel magazzino
  boats.forEach(B => { if (!B.hullId || B.sink) return; const H = INV.hulls.find(h => h.id === B.hullId); if (H){ H.at = { lat: B.lat, lng: B.lng, h: B.h }; H.fuel = B.fuel; H.tank = B.tank; } }); invSave();
  const el = $("#saved"); el.classList.add("on"); setTimeout(() => el.classList.remove("on"), 1600);
}
function loadGame(){
  const sv = store.get("ln_gtv_save", null); if (!sv || !isFinite(sv.lat)) return false;
  ownedRestore();
  const dars = boats.filter(B => !B.hullId && !B.noSave);
  (sv.v >= 2 ? sv.boats || [] : []).forEach((b, i) => { const B = dars[i]; if (!B || !isFinite(b.lat)) return; B.lat = b.lat; B.lng = b.lng; B.h = b.h; B.trim = b.trim || 0;
    // salvataggi vecchi: il motore comprato diventa un motore del magazzino, montato su questa barca
    if (typeof b.eng === "string" && !INV.engs.some(e => e.on === "d:" + i)){ const m = MERC.find(x => x.name === b.eng) || SELVA_ENG.find(x => x.name === b.eng);
      if (m){ const E = engItem(Object.assign({ brand: SELVA_ENG.includes(m) ? "Selva Marine" : "Mercury / Mariner" }, m)); E.on = "d:" + i; INV.engs.push(E); invSave(); } }
    if (b.tank){ B.tank = b.tank; B.fuel = Math.min(b.tank, b.fuel ?? b.tank); } });
  INV.lifts.forEach(L => { if (L.on && L.on[0] !== "h") L.on = null; }); LIFT_V++;
  INV.engs.forEach(E => { if (E.on && E.on[0] === "n" && !boatByKey(E.on)) E.on = null; if (E.on && E.on[0] === "d"){ const B = boatByKey(E.on); if (B) try{ rebuildBoat(B); }catch(e){} else E.on = null; } });
  if (sv.my != null) S.myBoat = sv.my; if (sv.myKey) S.myKey = sv.myKey;
  return true;   // ogni partita comincia in darsena (richiesta di Pietro), anche con la casa: la posizione salvata non si riprende
  S.lat = sv.lat; S.lng = sv.lng; S.fl = sv.fl || 0; S.cl = null; S.hdg = S.yaw = sv.hdg || 0; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
  if (sv.boat >= 0 && boats[sv.boat]){ boardNear = boats[sv.boat]; boardToggle(); }
  WATER.lat = 1e3; WATER.tried = false; RLAST = null;
  try{ map.jumpTo({ center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw }); }catch(e){}
  hint("Partita ripresa da dove l'avevi lasciata", 3000); return true;
}
setInterval(() => { if (playing) saveGame(); }, 30000);
addEventListener("pagehide", () => { try{ saveGame(); }catch(e){} });
document.addEventListener("visibilitychange", () => { if (document.hidden) try{ saveGame(); }catch(e){} });

if (/[?&]dbg=1/.test(location.search)) window.GTV_DBG = { V3: THREE.Vector3, T3: THREE, copMake, TES, TESG, TESP, CHI, chiPut, chiEnter, chiExit, chiLocal, chiBlocked, scafi, copAttive, hitTarget, gunTrace, boatShot, pilotKill, pilotOf, NPCB: NPC, ALI, RIC, polDist, ricStart, ricEnd, boardToggle, addBoat, casC, casCompra, casMia, casMuroVicino, casDock, casPri, SHOP: () => SHOP_NEAR, SK, skSet, skNo, jump, PARK, mtPosto, CAS, CAS_L, CAS_S, CAS_PT, AFF, HOME, HOMEM, casW, casUV, casEnter, casExit, casOpen, casAffitta, casDisdici, casMese, casBlocked, casH, magOpen, engItem, SQS, squLocal, squLLp, squOpen, squBuy, squBits, INV, boats, TAB, tabFace, tabTick, ZAI, tabLocal, tabWorld, tabEnter, tabExit, tabOpen, tabBuy, tabBlocked, tabPut, PON, ponEnter, ponOpen, MIC, micLocal, micWorld, micEnter, micExit, micBlocked, micPut, croLeave, SIR, seatMan, LAVORO, COP_SPEC, copLivrea, npcSteal, sirSet, sirBoat, sirCede, VITA, rispondi, colpito, CMP, cmpLocal, cmpWorld, cmpEnter, cmpExit, cmpLift, cmpBlocked, cmpFloor, cmpPut, CHI, CHI_W, CHI_S, chiLocal, chiWorld, chiEnter, chiExit, chiBlocked, IMP, presa, dita, impugna, model: () => model, rig: () => rig, DU, DUG, bldReady, blockedAt, inWater, floorAt, duRound, duStato, BLD, SLABS, shoot, TM, hitTarget, gunTrace, vecMove, bldEdge, CASH, man, PER, PS, perMix, perTarget, perSpawn, perDrop, npcPunch, npcDamage, brSlabY, landOk, gmOff, aperto, renderer: () => renderer, targaOf, driveC, shopOpen, BIA_SHOP, TX, tapWorld, boatRect, bInfoOpen, INV, liftOf, eliOf, boatOpt, addSchei, PON, ponGo, ponLand, ponPos, ponDist, PARK, POLIZIA, npcBoatSpawn, DRV, GUN, drvLimb, tapAction, CARS, carEnter, carExit, WLOOT, wlTake, wlCell, SNIPE, wslot, BRX: () => BR, CRO, croTop, croLocal, croDown, croTick, brLaunch, ARMI, curW, owns, armTake, armModel, dmgNum, DNUM, RKT, gunTrace, dmgAt, SKY, skyStart, skyLand, SHIP, shipEnter, shipExit, shipGo, shipBuildDeck, shipLocal, shipBlocked, fpSet, BIA, biaEnter, biaExit, biaLocal, biaWorld, biaBlocked, ALI, aliStart, gondModel, TAXI, taxiShore, RESC, rescStart, rescDest, rescPunch, rescSkip, MIS, misStart, misSetup, misTick, CASE, caseBuild, BLDL: () => BLD, npcDamage, FP, shoot, fpCam, gunScreenRay, gunTrace, GUN, HOUSE, houseEnter, houseExit, houseLocal, houseBlocked, buyHull, hullLaunch, INV, HOME, magOpen, buyEngine, sinkMine, hullKg, hullKgOf, boatKey, rebuildBoat, homeStart, PUMP, pumpList, pumpOpen, isDiesel, board: b => { boardNear = b; boardToggle(); }, RADIO, radioNext, radioLoad, addBoat, selvaTick, isPlaying: () => playing, SELVA, SELVA_ENG, SELVA_BOATS, selvaEnter, buyBoatAt, LOD, lodGeo, SHOPS, shopOpen, installEngine, myBoat, MERC, addSchei, TAXI, boatCrash, takeLoot, TM, NPC, npcPunch, takeGun, hurt, gmOff, bits, jump, S, boats, SND, BLD, SLABS, CRANE, bldScan, obstacle, tryGrab, floorAt, blockedAt, bldH, save: () => saveGame(), setDest: p => setDest(p), board: B => { boardNear = B; boardToggle(); } };
function boatsTick(t){
  if (!boats.length) return;
  const k = gmM(S.lat);
  if (DOCK.g){ const e = (DOCK.lng - S.lng) * k.x, n = (DOCK.lat - S.lat) * k.y; DOCK.g.visible = Math.hypot(e, n) < 450; DOCK.g.position.set(e, 0, -n); }
  boats.forEach(B => { const e = (B.lng - S.lng) * k.x, n = (B.lat - S.lat) * k.y, d = Math.hypot(e, n);
    B.g.visible = d < 400 && B.full !== false && !B.gone; if (!B.g.visible) return; farShow(B, d);
    const calm = 1 / (1 + Math.abs(B.v) * .6);   // in planata dondola meno
    const sk = B.sink ? Math.min(1, Math.max(0, (performance.now() - B.sink.t0) / 6000)) : 0;
    const cap = !!B.cap; if (cap) B.roll = 0;   // ribaltata: comanda la rotazione dell'onda
    B.bob = Math.sin(t * 1.1 + B.ph) * .05 * calm + (B.lift || 0) - sk * 2.6 + (B.wy || 0) + (B.croY || 0); B.g.position.set(e, B.bob, -n); if (sk && !cap) B.roll = sk * .5;   // dondolano sull'acqua (+ onde dei taxi)
    B.g.rotation.set(Math.sin(t * .9 + B.ph) * .02 * calm + (B.roll || 0) + (B.wr || 0), (90 - B.h) * Math.PI / 180, Math.sin(t * 1.3 + B.ph) * .025 * calm + (B.pitch || 0) + (B.wp || 0), "YXZ"); });
  // la mano sulla manetta segue il motore (trim e timone) e la barca
  const B = S.boat; if (B && B.helm && B.helm.type === "manetta" && B.eng && B.eng.userData.grip && model){ B.g.updateMatrixWorld(true); armIK(B.eng.localToWorld(B.eng.userData.grip.clone())); }
  if (B && S.drv && model) drvArm(performance.now());
}

if (EMB){
  try{ map.jumpTo({ center: [S.lng, S.lat], zoom: S.zoom, pitch: S.pitch, bearing: S.yaw }); }catch(e){}
  if (!map.getLayer("gtv-man")) map.addLayer(layer);
  lite();
  requestAnimationFrame(() => { try{ map.resize(); }catch(e){} });
}

/* ---------- Duello 1 contro 1 (regole e rete in duello.js): avversario, armi della partita, confine, Bora ----------
   L'avversario è una copia leggera del personaggio (npc.glb) coi vestiti rossi, con lo stesso `makeRig` del tuo: cammina, corre, salta, nuota e mira
   allo stesso modo. Sta in `NPC.peds` (unico elemento, `du`) così `gunTrace`, mira e pugni lo vedono come una persona qualsiasi; il danno però va a
   `DU.colpisci`. Non si disegna mai sul radar né attraverso i muri. */
function duAvv(){
  const root = new THREE.Group(), body = cloneSkinned(NPC.src.scene); root.add(body); root.scale.setScalar(MAN_K);
  body.traverse(o => { if (!o.isMesh) return; const mn = (o.material && o.material.name) || ""; if (/eyelash|LACRIMAL|Eye1|MOUTH/i.test(mn)){ o.visible = false; return; }
    o.frustumCulled = false; o.material = o.material.clone(); if (/Cloth|shoe|pant|shirt/i.test(mn)){ o.material.color.setHex(0xff2a2a); if (o.material.emissive) o.material.emissive.setHex(0x5a0505); } });
  scene.add(root); root.visible = false; DUG.rig = makeRig(body, NPC.src.idle, NPC.src.A);
  DUG.n = { du: true, kind: "duello", root, body, placed: false, alive: true, hp: 100, lat: 0, lng: 0, y: 0, hdg: 0, acts: {}, w: {}, st: "du" };
  try{ duGiacca(body); }catch(e){ console.warn("maglietta", e); } NPC.peds.push(DUG.n);
  const f = re => { let b = null; body.traverse(o => { if (o.isBone && re.test(o.name)) b = o; }); return b; }, L = s => ({ u: f(new RegExp("CC_Base_" + s + "_Upperarm_\\d*$")), f: f(new RegExp("CC_Base_" + s + "_Forearm_\\d*$")), h: f(new RegExp("CC_Base_" + s + "_Hand_\\d*$")) }), G = s => ({ u: f(new RegExp("CC_Base_" + s + "_Thigh_\\d*$")), f: f(new RegExp("CC_Base_" + s + "_Calf_\\d*$")), h: f(new RegExp("CC_Base_" + s + "_Foot_\\d*$")) });
  DUG.limb = [L("L"), L("R"), G("L"), G("R")];
}
// maglietta rossa (colore nei vertici del busto e delle braccia fino al gomito) e fascia in testa: si riconosce da ogni lato
function duGiacca(body){ body.updateMatrixWorld(true); const P = new THREE.Vector3(), M = new THREE.MeshLambertMaterial({ color: 0xe01b1b, emissive: 0x3a0404 }), put = (o, b, y, z) => { if (!b) return; b.getWorldPosition(P); body.worldToLocal(P); o.position.set(P.x, P.y + y, P.z + z); body.add(o); body.updateMatrixWorld(true); b.attach(o); };
  body.traverse(o => { if (!o.isSkinnedMesh || !/Body/i.test((o.material && o.material.name) || "")) return; const g = o.geometry = o.geometry.clone(), I = g.attributes.skinIndex, W = g.attributes.skinWeight, B = o.skeleton.bones, c = new Float32Array(I.count * 3);
    for (let v = 0; v < I.count; v++){ let k = 0, m = -1; for (const q of ["getX", "getY", "getZ", "getW"]){ const w = W[q](v); if (w > m){ m = w; k = I[q](v); } } const s = /Spine|Waist|Hip|Pelvis|Clavicle|Upperarm|Rib|Breast|ElbowShare/i.test(B[k] ? B[k].name : ""); c.set(s ? [1, .02, .02] : [1, 1, 1], v * 3); }
    g.setAttribute("color", new THREE.BufferAttribute(c, 3)); o.material.vertexColors = true; o.material.needsUpdate = true; });
  const h = new THREE.Mesh(new THREE.CylinderGeometry(.098, .1, .035, 16, 1, true), M); M.side = THREE.DoubleSide; put(h, npcBone(body, /CC_Base_Head_?\d*$/), .115, .015); }
// tutto pronto: tessere delle collisioni, edifici, case e armi. Prima di allora non si può partire (i ripari devono esserci per tutti e due)
function duPronto(){
  S.pist = true; armPistol(pistolMesh()); const t0 = performance.now(); $("#load").style.display = "none"; document.documentElement.classList.add("gtvDU");
  const st = document.createElement("style"); st.textContent = `html.gtvDU :is(#schei,#lvl,#fuel,#bNew,#bMag,#wpbox,#taxiBox,#radio,#bTalk,#bGun,#bBoard,#bLoot,#misCard,#sp,#perf,#saved){display:none!important} html.gtvDU:not(.duGioca) .hud{visibility:hidden}`; document.head.appendChild(st);
  DU.collega({ dove: () => ({ x: (S.lng - DU.F.lng) * DU.KX, y: (S.lat - DU.F.lat) * DU.KY }), stato: duStato, round: duRound, tocco: () => { try{ const c = SND.ensure(); if (c && c.state === "suspended") c.resume(); }catch(e){} },
    ferito: (d, da, ko) => { hurt(Math.min(1, .12 + d / 90), "duello"); if (ko){ rig.cade(true); S.v = 0; GUN.adsOn = false; if (S.cl) clDrop(); } } });
  const w = setInterval(() => { const giu = GUN.armi || performance.now() - t0 > 20000;
    if (!(BLD.list.length && bits(DU.F) !== null && giu && (CASE.walls || /[?&]nocase=1/.test(location.search) || performance.now() - t0 > 25000))) return;
    clearInterval(w); for (const a of ["pompa", "fucile"]){ ARMI[a].own = true; armHand(a); } duArmi(); playing = true; DU.caricato(duImpronta()); }, 300);
}
// impronta degli edifici della zona: se i due telefoni hanno una mappa diversa (es. una vecchia salvata) la sala d'attesa lo dice
function duImpronta(){ let h = 7, n = 0; for (const b of BLD.list){ const c = [(b.bb[0] + b.bb[2]) / 2, (b.bb[1] + b.bb[3]) / 2]; if (Math.hypot(c[0], c[1]) > 100) continue; n++; h = (h + (Math.round(c[0]) * 31 + Math.round(c[1]) * 17 + Math.round(b.h) * 7) % 100003 + 100003) % 100003; } return n * 100003 + h; }
function duArmi(){ GUN.inf = false; GUN.rl = 0; GUN.bloom = 0; GUN.adsOn = false; for (const w of ["pistola", "pompa", "fucile"]){ const A = ARMI[w]; A.mag = A.cap; A.res = A.res0; } S.pist = S.gun = S.gunOwn = true; wpnSet("fucile", true); gunHud(); }
function duRound(p){
  const F = DU.F; S.lat = F.lat + p.y / DU.KY; S.lng = F.lng + p.x / DU.KX; S.cl = null; S.fl = 0; S.y = S.vy = S.v = 0; S.swim = false; S.fallTop = null; S.cruise = null; S.jx = S.jy = 0;
  if (blockedAt(S, 0) || inWater(S)) unstick(); S.hdg = S.yaw = (Math.atan2(-p.x, -p.y) * 180 / Math.PI + 360) % 360; S.tpA = -2; S.camE = 0; if (S.view){ S.view = 0; S.zoom = VIEWS[0].z; S.pitch = VIEWS[0].p; }
  if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } rig.cade(false); duArmi(); GUN.shotT = 0; BLOOD.A = Math.min(BLOOD.A, .01); RLAST = null;
  DUG.n.placed = false; DUG.n.root.visible = false; DUG.rig.cade(false); DUG.sh = null; }
const DU_W = ["pistola", "pompa", "fucile"];
function duStato(){ const i = S.gun ? DU_W.indexOf(curW()) : 3; return [Math.round((S.lng - DU.F.lng) * DU.KX * 100), Math.round((S.lat - DU.F.lat) * DU.KY * 100), Math.round(feetZ() * 100), Math.round(S.hdg * 10), Math.round(S.yaw * 10), Math.round((S.tpA ?? -2) * 10),
  (S.y > .05 && !S.cl ? 1 : 0) | (S.swim ? 2 : 0) | (S.cl ? 4 : 0) | (rig && rig.aiming ? 8 : 0) | (rig && rig.punchT < .5 ? 16 : 0), i < 0 ? 3 : i, Math.round(S.v * 10), DU.spari]; }
// non si esce dal confine, nemmeno arrampicandosi o a nuoto: si scivola lungo il bordo
function duConfine(){ const F = DU.F, x = (S.lng - F.lng) * DU.KX, y = (S.lat - F.lat) * DU.KY, r = Math.hypot(x, y), M = DU.R0 - .5; if (r <= M || !DUG.p0) return;
  const q = { lat: F.lat + y * M / r / DU.KY, lng: F.lng + x * M / r / DU.KX }; if (!S.cl && !blockedAt(q, feetZ()) && distOf(DUG.p0, q) < 1){ S.lat = q.lat; S.lng = q.lng; } else { S.lat = DUG.p0.lat; S.lng = DUG.p0.lng; S.v = 0; } }
// suoni dell'avversario: gli stessi dei tuoi, più piano e dal lato giusto con la distanza (i passi solo da vicino)
function duSuono(f, vol, e, n){ const c = SND.ctx, F0 = stepFx(); if (!c || !F0 || vol < .02) return; if (!DUG.fx){ DUG.fx = c.createGain(); DUG.pan = c.createStereoPanner ? c.createStereoPanner() : null; if (DUG.pan){ DUG.fx.connect(DUG.pan); DUG.pan.connect(SND.bus || c.destination); } else DUG.fx.connect(SND.bus || c.destination); }
  DUG.fx.gain.value = STEP_VOL * vol; if (DUG.pan) DUG.pan.pan.value = Math.max(-.8, Math.min(.8, Math.sin((Math.atan2(e, n) * 180 / Math.PI - S.yaw) * Math.PI / 180) * .8)); STEPS.fx = DUG.fx; try{ f(); }finally{ STEPS.fx = F0; } }
function duFrame(dt, now0){
  const now = performance.now(), n = DUG.n, R = DUG.rig; duConfine(); duMuri(); if (!n || !R) return;
  const V = DU.ph !== DU.FASI.ATTESA ? DU.vista(now, dt) : null, o = DU.op; if (!V || !o){ n.placed = false; n.root.visible = false; return; }
  const ko = o.hp <= 0; n.placed = true; n.alive = !ko; n.lat = DU.F.lat + V.y / DU.KY; n.lng = DU.F.lng + V.x / DU.KX; n.hdg = V.d; if (ko !== R.morto) R.cade(ko);
  const sw = !!(V.b & 2), cl = !!(V.b & 4), k = gmM(S.lat), e = (n.lng - S.lng) * k.x, nn = (n.lat - S.lat) * k.y, d = Math.hypot(e, nn);
  n.y = sw ? WL - .9 * MAN_K : V.h;                                       // dove si colpisce: a nuoto spunta solo la testa
  DUG.sy = (DUG.sy || 0) + ((sw ? WL + SWIM_Y : 0) - (DUG.sy || 0)) * Math.min(1, dt * 6);
  n.root.visible = !duCoperto(e, nn, n.y + .8, now); const g = V.h > .2 && !cl ? .04 : 0;
  n.root.position.set(e, V.h + g + DUG.sy + R.lift * MAN_K, -nn); n.root.rotation.y = Math.PI - V.d * Math.PI / 180;
  if ((V.b & 16) && !DUG.pu) R.doPunch(); DUG.pu = !!(V.b & 16);
  R.aiming = !!(V.b & 8) && !ko; const ph0 = R.ph; R.update(dt, ko || cl ? 0 : V.v, !!(V.b & 1), SPD, sw, null, cl ? "ik" : null);
  if (cl && !ko) duArrampica(V);
  // arma in mano, puntata dove guarda lui
  const w = ko ? "" : DU_W[V.arma] || "", A = DUG.arms; if (w && !A[w]) duMano(w); for (const x in A) A[x].visible = x === w && !cl && !sw; const H = w && A[w];
  if (H){ const a = (R.aiming ? V.a : -32) * Math.PI / 180; DUG.ha = (DUG.ha ?? a) + (a - (DUG.ha ?? a)) * Math.min(1, dt * 10); n.root.updateMatrixWorld(true); H.parent.getWorldQuaternion(HQ[0]).invert(); n.root.getWorldQuaternion(HQ[1]); H.quaternion.copy(HQ[0]).multiply(HQ[1]);
    if (w !== "pistola") H.quaternion.multiply(HQ[2].set(0, 1, 0, 0)).multiply(HQ[2].setFromAxisAngle(HX, DUG.ha)); else H.quaternion.multiply(HQ[2].setFromAxisAngle(HX, -DUG.ha));
    if (!cl && !sw){ const q = Math.min(1, R.aimW * 1.15); impugna(DUG.n.body, H, w, q); appoggio(DUG.n.body, DUG.limb[0], H, w, q * (1 - R.punch)); } }
  if (!w || cl || sw){ dita(presa(DUG.n.body), ""); dita(presa(DUG.n.body, "L"), ""); }
  // spari: suono, vampata e scia; passi quando il piede tocca terra
  if (DUG.sh === null || DUG.sh === undefined) DUG.sh = V.sh; let m = (V.sh - DUG.sh + 100000) % 100000; if (m > 6) m = 1; DUG.sh = V.sh; if (m && w) duSparo(w, V, H, e, nn, d);
  if (V.v > .5 && d < 26 && !sw && !cl && !(V.b & 1)) for (const p of [.08, .58]) if ((ph0 < p && R.ph >= p) || (R.ph < ph0 && (ph0 < p || R.ph >= p))) duSuono(() => footstep(V.v > 3, false), Math.pow(1 - d / 26, 1.5) * .9, e, nn);
}
// un edificio reso trasparente perché copre la telecamera non deve far vedere l'avversario che ci sta dietro: si disegna solo se dal tuo personaggio non c'è quell'edificio in mezzo
function duCoperto(e, n, y, now){ if (now - (DUG.copT || 0) < 80) return DUG.cop; DUG.copT = now; DUG.cop = false; const id = OCC.key ? OCC.key.split("@")[0] : ""; if (!id) return false; const set = new Set(id.split(",").map(i => BLD.list[+i])), d = Math.hypot(e, n), k = gmM(S.lat), y0 = feetZ() + 1.5 * MAN_K;
  for (let t = .4; t < d; t += .4){ const b = bldFind({ lat: S.lat + n * t / d / k.y, lng: S.lng + e * t / d / k.x }); if (b && set.has(b) && b.h > y0 + (y - y0) * t / d) return DUG.cop = true; } return false; }
function duMano(w){ const g = w === "pistola" ? pistolMesh() : armModel(w), h = npcBone(DUG.n.body, /CC_Base_R_Hand_?\d*$/); if (!g || !h) return; g.rotation.y = Math.PI; const root = DUG.n.root; root.updateMatrixWorld(true); const P = new THREE.Vector3(); h.getWorldPosition(P); root.worldToLocal(P); g.position.set(P.x - .02, P.y - .02, P.z + .05); root.add(g); root.updateMatrixWorld(true); h.attach(g); DUG.arms[w] = g; }
function duSparo(w, V, H, e, n, d){
  const y = V.w * Math.PI / 180, a = V.a * Math.PI / 180, dir = new THREE.Vector3(Math.sin(y) * Math.cos(a), Math.sin(a), -Math.cos(y) * Math.cos(a)), mz = new THREE.Vector3(e, V.h + 1.3 * MAN_K, -n), q = H && H.getObjectByName("muzzle"); if (q) q.getWorldPosition(mz); else mz.addScaledVector(dir, .5);
  duSuono(() => wpnSnd(w), Math.max(.1, Math.pow(1 - Math.min(1, d / 170), 2)), e, n);
  gunWFlash.position.copy(mz); gunWFlash.visible = true; gunLight.position.copy(mz); gunLight.intensity = 25; GUN.flashT = .055;
  const p0 = DUG.n.placed; DUG.n.placed = false; const h = gunTrace(mz, dir, 170); DUG.n.placed = p0; if (h.t > 1){ GUN.tr = { a: { lat: S.lat, lng: S.lng }, o: mz.clone(), d: dir, len: h.t, t: 0 }; if (h.kind) gunBurst(mz.clone().addScaledVector(dir, h.t - .05), h.kind, dir.clone().negate()); } }
// arrampicata: mani e piedi sul muro davanti, a turno con l'altezza
function duArrampica(V){ const r = V.d * Math.PI / 180, F = new THREE.Vector3(Math.sin(r), 0, -Math.cos(r)), Rt = new THREE.Vector3(Math.cos(r), 0, Math.sin(r)), P = DUG.n.root.position, dn = new THREE.Vector3(0, -1, 0), u = V.h / .7; DUG.n.root.updateMatrixWorld(true);
  DUG.limb.forEach((L, i) => { const s = i % 2 ? 1 : -1, br = i < 2, f = ((u + (i === 0 || i === 3 ? 0 : .5)) % 1 + 1) % 1, y = P.y + ((br ? 2.75 : .35) + (f < .5 ? f : 1 - f) * .7) * CK;
    limbIK(L, P.clone().addScaledVector(F, DW - .08 * CK).addScaledVector(Rt, s * (br ? .3 : .2) * CK).setY(y), br ? dn.clone().addScaledVector(Rt, s * .9).addScaledVector(F, -.4) : F.clone().addScaledVector(Rt, s * .35), 1); }); }
// confine (reticolo rosso, sempre lì) e muro della Bora che si stringe
function duMuri(){ const k = gmM(S.lat), x = (DU.F.lng - S.lng) * k.x, z = -(DU.F.lat - S.lat) * k.y;
  if (!DUG.muro){ const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d"); g.fillStyle = "rgba(255,70,60,.16)"; g.fillRect(0, 0, 64, 64); g.strokeStyle = "rgba(255,90,70,.95)"; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 64); g.lineTo(64, 0); g.moveTo(-8, 8); g.lineTo(8, -8); g.moveTo(56, 72); g.lineTo(72, 56); g.stroke();
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(Math.round(2 * Math.PI * DU.R0 / 2), 6); t.colorSpace = THREE.SRGBColorSpace;
    const cil = (h, m) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, h, 128, 1, true).translate(0, h / 2 - 1, 0), m); o.frustumCulled = false; o.renderOrder = 5; scene.add(o); return o; };
    DUG.muro = cil(12, new THREE.MeshBasicMaterial({ map: t, transparent: true, side: THREE.DoubleSide, depthWrite: false })); DUG.muro.scale.set(DU.R0, 1, DU.R0); DUG.bora = cil(60, new THREE.MeshBasicMaterial({ color: 0x9fb3c6, transparent: true, opacity: .42, side: THREE.DoubleSide, depthWrite: false })); }
  DUG.muro.position.set(x, 0, z); const st = DU.R < DU.R0 - .05; DUG.bora.visible = st; if (st){ DUG.bora.position.set(x, 0, z); DUG.bora.scale.set(DU.R, 1, DU.R); } }
// radar: solo confine e Bora, mai l'avversario
function duRadar(s, k, cy, sy){ const e = (DU.F.lng - S.lng) * k.x, n = (DU.F.lat - S.lat) * k.y, x = ((e * cy - n * sy) / RR + 1) / 2 * s, y = (1 - (e * sy + n * cy) / RR) / 2 * s; const c = (r, col) => { RG.strokeStyle = col; RG.lineWidth = s / 60; RG.beginPath(); RG.arc(x, y, r / RR * s / 2, 0, 7); RG.stroke(); };
  c(DU.R0, "#ff5a46"); if (DU.R < DU.R0 - .05) c(DU.R, "#7fd0ff"); }

/* ---------- Battle Royale (clickvenice.com/battle → ?modo=gtv&br=1) ----------
   100 partecipanti (tu + 99 NPC) in patana Yamaha 40/60 (60 km/h) da punti diversi della laguna, 60 cofani MT Yamaha 40/70 (80 km/h) ormeggiati
   da rubare (affiancati sotto ~9 km/h e tieni premuto «Ruba il cofano» 2 s). Partenze, cofani e centri della Bora sui nodi della rete dei canali (`G`).
   Urti: vince la barca più pesante (patana 800 kg, cofano 600 kg); tra uguali vince chi colpisce la poppa (terzo di poppa, rotte entro 75°),
   altrimenti rimbalzo; sotto 11 km/h di avvicinamento solo una botta. Chi perde: barca affondata, −50 salute, a nuoto fino a una barca libera.
   NPC intelligenti (tappa 3): ogni NPC ha un'abilità `sk` (0,25-1: raggio di vista, velocità, riflessi) e decide ogni 0,6-1,6 s:
   Bora (torna nel cerchio) > scappa (da chi è più pesante e gli viene incontro, o da chi lo punta di poppa) > ruba un cofano (metà degli NPC in patana)
   > caccia (il più vicino che può battere: più leggero, o uguale ma più lento) > giro libero. Si muovono sulla rete dei canali con A* (`brPath`,
   budget di nodi); vicino a te (tessere pronte) l'ultimo tratto della caccia è libero, dritto sulla poppa della preda (`o.free`).
   Bora (tappa 4): cerchio che si stringe in 5 fasi (`BR_ZT`: attesa + chiusura, 10 minuti), raggi `BR_ZR`, centri `BR.zones` su nodi d'acqua;
   fuori si perde salute (`BR_DPS` per fase), nebbia a schermo e vento da nord-est che spinge. Muro di nebbia in 3D, cerchio attuale e prossimo
   sul radar, fase e tempo sotto la salute. */
const BR_C = { lat: 45.4372, lng: 12.3346 }, BR_R0 = 2600, BR_N = 100, BR_COFN = 60, BR_K = gmM(45.4372);
const BR_PAT = Object.assign({}, FLEET_NPC[3], { name: "Patana Studioplast", colorHull: "#1f4fbf", colorStripe: "#141516", engModel: "F40", hp: 60,
  drive: { kg: 650, C: 197, hp: 60, trim: 5, snd: DRIVE["Patana Studioplast|40"].snd } });   // Yamaha 40/60: C·√(60/650) = 60 km/h
const BR_COF = Object.assign({}, FLEET_NPC[4], { name: "Cofano MT 530", colorHull: "#f4efe6", colorStripe: "#8c2d19", engModel: "F40", hp: 70,
  drive: { kg: 700, C: 269, hp: 70, trim: 6, snd: DRIVE["Cofano MT 530|70"].snd } });          // Yamaha 40/70: C·√(70/700) = 85 km/h
const BR_KG = { pat: 800, cof: 600 };   // peso negli urti: la patana vince sul cofano
const BR_VMAX = { pat: 16.6, cof: 23.6 };   // m/s: 60 e 85 km/h
// spunto degli NPC = quello della tua barca (boatDrive): 0,8 + 12·CV/kg m/s² a tutto gas, che cala avvicinandosi alla velocità voluta;
// per rallentare chiudono il gas (l'acqua frena) e al massimo danno retromarcia come te: niente scatti né frenate impossibili
const BR_ACC = { pat: 1.3 * (.8 + 12 * BR_PAT.drive.hp / BR_PAT.drive.kg), cof: 1.3 * (.8 + 12 * BR_COF.drive.hp / BR_COF.drive.kg) };
// virata come la tua barca a tutto gas (boatDrive): da ferma il getto dell'elica gira quasi sul posto, in velocità solo ~18°/s
function brSteer(o, want, dt){ const sv = Math.abs(o.v), vm = BR_VMAX[o.kind] || 16.6, slow = Math.max(0, 1 - sv / (.4 * vm));
  const rate = (80 * slow * slow + 42 * Math.min(1, sv / 3.5) * (1 - .58 * Math.min(1, sv / vm))) * dt, d = angDiff(o.h, want);
  o.h = (o.h + Math.max(-rate, Math.min(rate, d)) + 360) % 360; o.herr = Math.abs(angDiff(o.h, want)); }
function brAccel(o, vt, dt){ const a = BR_ACC[o.kind] || 1.9, v = o.v;
  if (v < vt) o.v = Math.min(vt, v + a * Math.max(.3, 1 - v / Math.max(vt, .1)) * dt);
  else if (v > vt) o.v = Math.max(vt, v - (1.6 + (.35 + .045 * v) * 2.2) * dt); }
const BR_ZR = [2600, 1700, 1000, 550, 250, 0];           // raggi della Bora: partenza e fine di ogni fase (m); alla fine 0: tutti nella Bora, vince chi resiste
const BR_ZT = [[60, 60], [60, 60], [60, 60], [60, 60], [50, 70]];   // per fase: secondi di attesa, secondi di chiusura (10 minuti)
const BR_DPS = [1, 2, 3, 5, 8, 12];                     // salute persa al secondo fuori dal cerchio, per fase
const BR_NPC_COL = [["#c9c9c4", "#d0302a"], ["#2a6a46", "#f2efe6"], ["#8c2d19", "#f2b738"], ["#141516", "#ffffff"]];
const brXY = p => [(p.lng - BR_C.lng) * BR_K.x, (p.lat - BR_C.lat) * BR_K.y];
const brNode = i => ({ lat: G.la[i], lng: G.lo[i] });
const brWet = p => { const b = bits(p); return b === null || !!(b & 1); };   // tessera non pronta = acqua (lontano non si sa)
function brSetKind(o, kind){ o.kind = kind; o.L = BR.dim[kind].L; o.Bw = BR.dim[kind].Bw; o.vmax = BR_VMAX[kind] * (.78 + .14 * o.sk); o.cruise = o.vmax * (.6 + .15 * Math.random()); }
async function brPrep(){
  document.documentElement.classList.add("gtvBR");
  const h1 = $("#load h1"); if (h1) h1.innerHTML = "Battle<b>Royale</b>";
  $("#lt").textContent = "Carico i canali della laguna…";
  if (typeof loadGraph === "function"){ try{ await loadGraph(); }catch(e){ console.warn(e); } }
  for (let t = 0; t < 80 && !(G.la && G.la.length); t++) await new Promise(r => setTimeout(r, 250));
  if (!G.la || !G.la.length) throw new Error("rete dei canali non disponibile");
  // candidati: nodi con almeno un collegamento dentro il cerchio iniziale (un po' più stretto, così nessuno parte sul bordo)
  const cand = []; for (let i = 0; i < G.la.length; i++){ if (!G.adj[i] || !G.adj[i].length) continue; const [x, y] = brXY(brNode(i)); if (Math.hypot(x, y) < BR_R0 * .9) cand.push([i, x, y]); }
  for (let i = cand.length - 1; i > 0; i--){ const j = Math.floor(Math.random() * (i + 1)); [cand[i], cand[j]] = [cand[j], cand[i]]; }
  // partenze solo in laguna, mai nei canali del centro: fuori dai riquadri dei centri (ZTL di Naviga: centro storico con Giudecca, Murano, Burano, Lido)
  // e delle isole con le darsene (Certosa, Vignole, Sant'Elena); se in laguna i nodi non bastano, i più lontani dal centro
  const boxes = (typeof ZTL_AREAS !== "undefined" ? ZTL_AREAS : []).concat(typeof SPD_ISOLE !== "undefined" ? SPD_ISOLE : []);
  const inside = c => { const q = brNode(c[0]); let m = -1e9; for (const b of boxes) if (q.lat > b[0] && q.lat < b[1] && q.lng > b[2] && q.lng < b[3]) m = Math.max(m, Math.min(q.lat - b[0], b[1] - q.lat, (q.lng - b[2]) * .7, (b[3] - q.lng) * .7)); return m; };
  const lag = cand.filter(c => inside(c) < 0); let spPool = lag;
  if (lag.length < BR_N * 2) spPool = lag.concat(cand.filter(c => inside(c) >= 0).sort((a, b) => inside(a) - inside(b)).slice(0, BR_N * 2 - lag.length));
  const pick = [];
  const take = (src, n) => { const pool = src.slice(0, 4000), md = pool.map(() => 1e12), got = [];
    for (let c = 0; c < n && pool.length; c++){ let bi = 0; if (pick.length) for (let i = 1; i < pool.length; i++) if (md[i] > md[bi]) bi = i;
      if (pick.length && got.length === 0) for (let i = 0; i < pool.length; i++) for (const p of pick){ const d = (pool[i][1] - p[1]) ** 2 + (pool[i][2] - p[2]) ** 2; if (d < md[i]) md[i] = d; }
      if (pick.length && got.length === 0){ bi = 0; for (let i = 1; i < pool.length; i++) if (md[i] > md[bi]) bi = i; }
      const p = pool[bi]; pick.push(p); got.push(p); pool.splice(bi, 1); md.splice(bi, 1); for (let i = 0; i < pool.length; i++){ const d = (pool[i][1] - p[1]) ** 2 + (pool[i][2] - p[2]) ** 2; if (d < md[i]) md[i] = d; } }
    return got; };
  const spawns = take(spPool, BR_N), cofs = take(cand, BR_COFN);   // i cofani da rubare restano ovunque nel cerchio
  if (spawns.length < 10) throw new Error("pochi canali");
  // centri della Bora: ogni cerchio nuovo sta tutto dentro il precedente, centrato su un nodo d'acqua (nodi con almeno 2 collegamenti: canali veri)
  BR.zones = [{ lat: BR_C.lat, lng: BR_C.lng }];
  const good = cand.filter(c => G.adj[c[0]].length >= 2);
  for (let i = 1; i < BR_ZR.length; i++){ const prev = BR.zones[i - 1], maxd = (BR_ZR[i - 1] - BR_ZR[i]) * .85;
    const ok = good.filter(c => distOf(prev, brNode(c[0])) < maxd); const c = ok.length ? ok[Math.floor(Math.random() * ok.length)] : null; BR.zones.push(c ? brNode(c[0]) : prev); }
  const hdgOf = i => { const e = G.adj[i][0]; return e ? bearOf(brNode(i), brNode(e[0])) : Math.random() * 360; };
  BR.me = { i: spawns[0][0], h: hdgOf(spawns[0][0]), kind: Math.random() < .5 ? "cof" : "pat" };   // metà dei giocatori parte in patana, metà in cofano (tu a sorte)
  BR.cofAt = cofs.map(s => ({ i: s[0], h: hdgOf(s[0]) }));
  $("#lt").textContent = "Preparo patane e cofani…"; await new Promise(r => setTimeout(r, 30));
  BR.patT = boatModel(BR_PAT); BR.cofT = boatModel(BR_COF);
  BR.npcT = BR_NPC_COL.map(([h, s]) => boatModel(Object.assign({}, BR_PAT, { noAvatar: false, colorHull: h, colorStripe: s })));
  BR.npcCofT = boatModel(Object.assign({}, BR_COF, { noAvatar: false }));
  if (!BR.patT || !BR.cofT) throw new Error("modelli");
  try{ await MeshoptSimplifier.ready; }catch(e){}
  BR.geo = { pat: lodGeo(BR.patT), cof: lodGeo(BR.cofT), npc: BR.npcT.map(t => t ? lodGeo(t) : null), npcCof: BR.npcCofT ? lodGeo(BR.npcCofT) : null };
  const dim = t => ({ L: t.userData.len * BOAT_K, Bw: t.userData.beam * BOAT_K });
  BR.dim = { pat: dim(BR.patT), cof: dim(BR.cofT) };
  // NPC: partono dal loro nodo verso un vicino; abilità e carattere a caso
  BR.npcs = spawns.slice(1).map((sp, n) => { const i = sp[0], e = G.adj[i][Math.floor(Math.random() * G.adj[i].length)];
    const o = { id: n, a: i, b: e[0], s: 0, len: Math.max(.5, e[4] || distOf(brNode(i), brNode(e[0]))), lat: G.la[i], lng: G.lo[i], h: bearOf(brNode(i), brNode(e[0])),
      v: 0, col: n % BR_NPC_COL.length, ph: Math.random() * 6, g: null, m: null, st: "boat", hp: 100, alive: true, hitT: 0,
      sk: .1 + .55 * Math.random(), wantCof: Math.random() < .5, mode: "roam", thinkT: Math.random() * 1500 };   // NPC meno forti: abilità 0,1-0,65
    brSetKind(o, (n + (BR.me.kind === "cof" ? 1 : 0)) % 2 ? "cof" : "pat"); return o; });
  BR.alive = BR_N; BR.hp = 100; BR.ready = true; BR.wrecks = [];
  BR.Z = { c: BR.zones[0], R: BR_ZR[0], nc: BR.zones[1], nR: BR_ZR[1], ph: 0, shr: false, left: BR_ZT[0][0] };
  // la telecamera va subito alla tua partenza, così la mappa carica le tessere giuste
  const p = brNode(BR.me.i); S.lat = p.lat; S.lng = p.lng; S.hdg = S.yaw = BR.me.h; S.placed = false; S.moored = false; S.wp = null;
  if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; } try{ map.jumpTo({ center: [S.lng, S.lat], bearing: S.yaw }); }catch(e){}
  brUI();
}
// punto d'acqua libero vicino (la rete dei canali passa a volte sulla riva): serve un po' d'acqua attorno per lo scafo
function brWater(p, rmax){ const ok = q => waterOk(q) && [0, 90, 180, 270].every(a => waterOk(gmOff(q, a, 2.2)));
  if (ok(p)) return p; for (let r = 2; r <= (rmax || 40); r += 2) for (let a = 0; a < 360; a += 20){ const q = gmOff(p, a, r); if (ok(q)) return q; } return p; }
function brBoat(tpl, spec, v, p, h, kind){
  const g = new THREE.Group(); g.visible = false; WGRP.add(g); const dv = Object.assign({}, tpl.userData.drive);
  const B = { g, m: null, tpl, eng: null, lat: p.lat, lng: p.lng, h, ph: Math.random() * 6, L: tpl.userData.len * BOAT_K, Bw: tpl.userData.beam * BOAT_K, name: spec.name, pier: null,
    deck: (tpl.userData.hy || .5) * BOAT_K, helm: tpl.userData.helm, home: { lat: p.lat, lng: p.lng, h }, spec, spec0: spec, dv, dv0: Object.assign({}, dv), vmax: dv.C * Math.sqrt(dv.hp / dv.kg) / 3.6,
    v: 0, thr: 0, steer: 0, trim: dv.trim, pitch: 0, roll: 0, porp: 0, lodV: v, full: false, tank: 22, fuel: 22, br: kind, noSave: true };
  boats.push(B); return B;
}
const brIM = (geo, n) => { if (!geo) return null; const im = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true }), n); im.frustumCulled = false; BR.ng.add(im); return im; };
function brPlace(){
  if (!BR.ready) return false; if (BR.placed) return true; BR.placed = true;
  const me = brWater(brNode(BR.me.i), 60);
  const P = BR.me.kind === "cof" ? brBoat(BR.cofT, BR_COF, 0, me, BR.me.h, "cof") : brBoat(BR.patT, BR_PAT, 1, me, BR.me.h, "pat");
  BR.cof = BR.cofAt.map(c => brBoat(BR.cofT, BR_COF, 0, brNode(c.i), c.h, "cof"));
  // copie leggere: 0 = cofani, 1 = patane libere (la tua + 120 posti per quelle che verranno lasciate)
  LOD.g = new THREE.Group(); WGRP.add(LOD.g); LOD.lists = [[], []];
  boats.forEach(B => { if (B.lodV != null) LOD.lists[B.lodV].push(B); });
  LOD.im = [BR.geo.cof, BR.geo.pat].map((geo, v) => { const n = LOD.lists[v].length; if (!geo || !n) return null;
    const im = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true }), n + (v ? 120 : 0)); im.frustumCulled = false; LOD.g.add(im);
    LOD.lists[v].forEach((B, i) => { B.lodI = i; }); im.count = n; return im; });
  // NPC: patane per colore, cofani, teste di chi nuota (un posto per NPC in ognuno, scala 0 = nascosto)
  BR.ng = new THREE.Group(); WGRP.add(BR.ng); const N = BR.npcs.length;
  BR.nim = BR.geo.npc.map(geo => brIM(geo, N)); BR.ncof = brIM(BR.geo.npcCof, N);
  { const hg = new THREE.SphereGeometry(.16, 8, 6), cols = new Float32Array(hg.attributes.position.count * 3); for (let i = 0; i < cols.length; i += 3){ cols[i] = 1; cols[i + 1] = .45; cols[i + 2] = .1; }
    hg.setAttribute("color", new THREE.BufferAttribute(cols, 3)); BR.nswim = brIM(hg, N); }
  // Bora: muro di nebbia (cilindro aperto) e anello del prossimo cerchio sull'acqua
  BR.wall = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 160, 1, true), new THREE.MeshBasicMaterial({ color: 0x9fb3c6, transparent: true, opacity: .34, side: THREE.DoubleSide, depthWrite: false }));
  BR.wall.frustumCulled = false; BR.wall.renderOrder = 5; scene.add(BR.wall);
  BR.ring = new THREE.Mesh(new THREE.RingGeometry(.994, 1, 160), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .55, side: THREE.DoubleSide, depthWrite: false }));
  BR.ring.rotation.x = -Math.PI / 2; BR.ring.frustumCulled = false; WGRP.add(BR.ring);
  // a bordo della tua patana, assetto già giusto
  S.lat = P.lat; S.lng = P.lng; S.hdg = S.yaw = P.h; if (S.cam){ S.cam.lat = S.lat; S.cam.lng = S.lng; }
  boardNear = P; boardToggle(); P.trim = Math.min(P.dv.trim, TRIM_GO(P.dv.trim)); try{ trimShow(); }catch(e){}
  brHud(); if (playing) try{ brLaunch(); }catch(e){ console.warn("lancio", e); }
  setTimeout(() => hint(BR.me.kind === "cof" ? "BATTLE ROYALE: 100 in gara, metà in patana e metà in cofano. Sei in cofano 40/70 (80 km/h, leggero: scappa dalle patane, colpisci le poppe). Fra un minuto la Bora comincia a stringersi"
    : "BATTLE ROYALE: 100 in gara, metà in patana e metà in cofano. Sei in patana 40/60 (60 km/h, pesante: vince gli urti). I cofani liberi sono gialli sul radar. Fra un minuto la Bora comincia a stringersi", 7500), 600);
  return true;
}
// lancio col paracadute sopra la tua barca: resta tua (`claim` "me": nessun NPC la prende) finché non ci sali
function brLaunch(){ if (!BR.placed || SKY.on || BR.sky) return; const P = S.boat; if (!P) return; BR.sky = P; P.claim = "me";
  try{ SND.stop(); }catch(e){} seatMan(null); S.boat = null; radioBoard(false); document.documentElement.classList.remove("gtvBoat"); boardShown = ""; skyStart({ lat: P.lat, lng: P.lng });
  if (!SKY.on){ boardNear = P; boardToggle(); } }
function brLanded(){ const P = BR.sky; if (!P || P.gone || P.sink) return false; if (distOf(S, P) < 60){ S.fl = 0; boardNear = P; boardToggle(); return true; }
  try{ setDest({ lat: P.lat, lng: P.lng }); }catch(e){} hint("La tua barca è segnata sul radar: raggiungila", 4000); return true; }
// una patana lasciata libera entra nelle copie leggere
function brFreeLod(B){ if (B.lodI != null) return; const im = LOD.im && LOD.im[1]; if (!im || im.count >= im.instanceMatrix.count) return; B.lodV = 1; B.lodI = im.count++; LOD.lists[1].push(B); }
// cofano ormeggiato: quando le tessere attorno ci sono, si sposta in acqua accanto alla riva più vicina (entro 16 m), parallelo a lei
function brSnap(B){
  if (bits(B) === null) return false; let q = B;
  if (!waterOk(q)){ q = brWater(q, 30); if (!waterOk(q)) return true; }
  let best = null; for (let r = 2; r <= 16 && !best; r += 1) for (let a = 0; a < 360; a += 15){ const t = gmOff(q, a, r), b = bits(t); if (b !== null && !(b & 1) && !(b & 4)){ best = { a, r }; break; } }
  if (best){ const c = gmOff(q, best.a, Math.max(0, best.r - B.Bw / 2 - .6)); if (waterOk(c) && waterOk(gmOff(c, best.a + 180, B.Bw / 2))){ q = c; B.h = (best.a + 90) % 360; } }
  B.lat = q.lat; B.lng = q.lng; B.home = { lat: q.lat, lng: q.lng, h: B.h }; return true;
}
/* ---------- Bora ---------- */
function brZoneAt(t){
  let t0 = 0;
  for (let i = 0; i < BR_ZT.length; i++){ const [w, s] = BR_ZT[i], a = BR.zones[i], b = BR.zones[i + 1];
    if (t < t0 + w) return { c: a, R: BR_ZR[i], nc: b, nR: BR_ZR[i + 1], ph: i, shr: false, left: t0 + w - t };
    if (t < t0 + w + s){ const f = (t - t0 - w) / s; return { c: { lat: a.lat + (b.lat - a.lat) * f, lng: a.lng + (b.lng - a.lng) * f }, R: BR_ZR[i] + (BR_ZR[i + 1] - BR_ZR[i]) * f, nc: b, nR: BR_ZR[i + 1], ph: i, shr: true, left: t0 + w + s - t }; }
    t0 += w + s; }
  const L = BR.zones[BR.zones.length - 1], R = BR_ZR[BR_ZR.length - 1]; return { c: L, R, nc: L, nR: R, ph: BR_ZT.length, shr: false, left: 0, end: true };
}
const brOutside = p => distOf(p, BR.Z.c) > BR.Z.R;
/* ---------- percorsi sulla rete dei canali: A* con un massimo di nodi; se non arriva, il pezzo che avvicina di più ---------- */
function brPath(from, to, budget){
  if (from === to) return [from];
  const tla = G.la[to], tlo = G.lo[to], ky = 111320, kx = BR_K.x, h = i => Math.hypot((G.la[i] - tla) * ky, (G.lo[i] - tlo) * kx);
  const g = new Map([[from, 0]]), par = new Map(), closed = new Set(), H = [[h(from), from]];
  const push = x => { H.push(x); let i = H.length - 1; while (i){ const p = (i - 1) >> 1; if (H[p][0] <= H[i][0]) break; [H[p], H[i]] = [H[i], H[p]]; i = p; } };
  const pop = () => { const top = H[0], last = H.pop(); if (H.length){ H[0] = last; let i = 0; for (;;){ const l = 2 * i + 1, r = l + 1; let m = i; if (l < H.length && H[l][0] < H[m][0]) m = l; if (r < H.length && H[r][0] < H[m][0]) m = r; if (m === i) break; [H[m], H[i]] = [H[i], H[m]]; i = m; } } return top; };
  let n = 0, best = from, bh = h(from), end = null;
  while (H.length && n++ < budget){ const [, u] = pop(); if (closed.has(u)) continue; closed.add(u); if (u === to){ end = u; break; }
    const hu = h(u); if (hu < bh){ bh = hu; best = u; }
    for (const e of G.adj[u]){ const v = e[0], ng = g.get(u) + (e[4] || 1); if (ng < (g.get(v) ?? 1e18)){ g.set(v, ng); par.set(v, u); push([ng + h(v), v]); } } }
  let u = end ?? best; if (u === from) return null; const out = [u]; while (par.has(u) && u !== from){ u = par.get(u); out.push(u); } return out.reverse();
}
// prossimo tratto per un NPC: segue il percorso se ce l'ha, altrimenti sceglie (scappa: lontano dal pericolo; Bora: verso il centro; giro: a caso senza inversioni)
function brNext(o){
  const a = o.a, b = o.b, E = G.adj[b] || []; if (!E.length){ [o.a, o.b] = [b, a]; o.s = 0; return; }
  const set = e => { o.a = b; o.b = e[0]; o.s = 0; o.len = Math.max(.5, e[4] || distOf(brNode(b), brNode(e[0]))); };
  if (o.path && o.pi < o.path.length && o.path[o.pi - 1] === b){ const nx = o.path[o.pi], e = E.find(x => x[0] === nx); if (e){ o.pi++; set(e); return; } }
  o.path = null;
  const hIn = bearOf(brNode(a), brNode(b)), out = distOf(brNode(b), BR.Z.c) > BR.Z.R * .97, noise = 2.2 * (1.2 - o.sk);
  let best = null, bs = -1e9;
  for (const e of E){ const n = e[0]; if (n === a && E.length > 1) continue;
    const mid = { lat: (G.la[b] + G.la[n]) / 2, lng: (G.lo[b] + G.lo[n]) / 2 }; if (!brWet(mid)) continue;
    const q = brNode(n), turn = Math.abs(angDiff(hIn, bearOf(brNode(b), q)));
    let sc;
    if (out || o.mode === "zone") sc = -distOf(q, out ? BR.Z.c : BR.Z.nc) / 10 + Math.random() * noise;
    else if (o.mode === "flee" && o.away) sc = distOf(q, o.away) / 10 + Math.random() * noise;
    else sc = -turn * .02 + Math.random() * 2.2;
    if (sc > bs){ bs = sc; best = e; } }
  if (!best) best = E.find(e => e[0] === a) || E[0];
  set(best);
}
// torna sulla rete dei canali dal nodo più vicino (dopo il tratto libero o salendo su una barca nuova)
function brRejoin(o){ o.free = false; o.path = null;
  const nb = typeof gNear === "function" ? gNear(o.lat, o.lng, 400) : null; if (!nb) return;
  const e = G.adj[nb.n][Math.floor(Math.random() * G.adj[nb.n].length)]; o.a = nb.n; o.b = e ? e[0] : nb.n; o.s = 0; o.len = Math.max(.5, e ? (e[4] || 1) : 1);
  o.pre = { a: { lat: o.lat, lng: o.lng }, s: 0, len: Math.max(.5, nb.d) }; }
/* ---------- cervello degli NPC ---------- */
// tutti gli altri in barca (te compreso), con la loro barca e velocità
function brOthers(o){ const L = []; for (const t of BR.npcs){ if (t !== o && t.alive && t.st === "boat") L.push({ lat: t.lat, lng: t.lng, h: t.h, v: t.v, kind: t.kind, L: t.L, ref: t }); }
  const me = brMe(); if (me && !BR.out && !me.B.sink) L.push(Object.assign(me, { ref: "me" })); return L; }
function brTarget(o){ if (o.prey === "me"){ const m = brMe(); return m && !BR.out && !m.B.sink ? m : null; } const t = o.prey; return t && t.alive && t.st === "boat" ? t : null; }
function brGoal(o, mode, tgt, now){
  const ch = o.mode !== mode; o.mode = mode; if (mode !== "hunt") o.free = false;
  if (o.free || o.pre) return;
  if (!ch && o.path && now - (o.planT || 0) < (mode === "hunt" ? 2500 : 5000)) return;
  if (BR.planF !== now){ BR.planF = now; BR.planN = 0; } if (BR.planN >= 2) return; BR.planN++;   // al massimo 2 percorsi per fotogramma
  o.planT = now; const tn = typeof gNear === "function" ? gNear(tgt.lat, tgt.lng, 350) : null; if (!tn) { o.path = null; return; }
  const P = brPath(o.b, tn.n, 1200 + 1800 * o.sk); if (P && P.length > 1){ o.path = P; o.pi = 1; } else o.path = null;
}
function brThink(o, now){
  const Z = BR.Z, sk = o.sk;
  // 1) Bora: fuori dal cerchio, o vicino alla chiusura e fuori dal prossimo
  if (distOf(o, Z.c) > Z.R * .97 || (distOf(o, Z.nc) > Z.nR * .85 && (Z.shr || Z.left < 15 + 40 * sk))){ o.prey = null; return brGoal(o, "zone", Z.nc, now); }
  const others = brOthers(o);
  // 2) pericoli: chi è più pesante e mi viene incontro, o una barca uguale e più veloce che mi punta la poppa
  let threat = null, td = 60 + 100 * sk;
  for (const t of others){ const d = distOf(o, t); if (d > td) continue; const toMe = Math.abs(angDiff(t.h, bearOf(t, o))) < 45;
    const heavier = BR_KG[t.kind] > BR_KG[o.kind], stern = BR_KG[t.kind] === BR_KG[o.kind] && d < 60 && toMe && Math.abs(angDiff(t.h, o.h)) < 70 && t.v > o.v + .5;
    if ((heavier && toMe) || stern){ td = d; threat = t; } }
  if (threat){ o.mode = "flee"; o.away = { lat: threat.lat, lng: threat.lng }; o.path = null; o.free = false; o.prey = null; return; }
  // 3) rubare un cofano (metà degli NPC in patana)
  if (o.kind === "pat" && o.wantCof){ let best = null, bd = 300 + 350 * sk;
    for (const B of boats){ if (B.br !== "cof" || !brFree(B) || (B.claim && B.claim !== o)) continue; const d = distOf(o, B); if (d < bd){ bd = d; best = B; } }
    if (best){ if (o.tgtB && o.tgtB !== best && o.tgtB.claim === o) o.tgtB.claim = null; o.tgtB = best; best.claim = o; o.prey = null; return brGoal(o, "steal", best, now); } }
  if (o.tgtB && o.tgtB.claim === o){ o.tgtB.claim = null; o.tgtB = null; }
  // 4) caccia: il più vicino che posso battere (più leggero, o uguale ma più lento di me)
  let prey = null, pd = Math.random() < .35 + .5 * sk ? 100 + 220 * sk : 0;   // cacciano meno spesso e da meno lontano
  for (const t of others){ const d = distOf(o, t); if (d > pd) continue; const kw = BR_KG[o.kind], tw = BR_KG[t.kind]; if (kw < tw) continue;
    if (kw === tw && !(t.v < o.vmax - 1.5 || t.v < 2)) continue; pd = d; prey = t; }
  if (prey){ o.prey = prey.ref; return brGoal(o, "hunt", prey, now); }
  // 5) giro libero
  o.prey = null; o.mode = "roam"; o.path = null; o.free = false;
}
// l'NPC ruba il cofano: lascia lì la sua patana (libera per tutti) e riparte col cofano
function brNpcSteal(o, B){
  const P = brBoat(BR.patT, BR_PAT, 1, { lat: o.lat, lng: o.lng }, o.h, "pat"); brFreeLod(P);
  o.lat = B.lat; o.lng = B.lng; o.h = B.h; B.claim = null; B.gone = true; B.g.visible = false; B.lat = 0; B.lng = 0; o.tgtB = null;
  if (o.g){ scene.remove(o.g); o.g = null; o.m = null; } brSetKind(o, "cof"); o.v = 0; o.mode = "roam"; brRejoin(o);
}
// barche libere: cofani e patane lasciate, non affondate e non guidate da te
const brFree = B => B.br && !B.gone && !B.sink && B !== S.boat;
function brTick(dt, now){
  if (!BR.placed) return; const k = gmM(S.lat), t = now / 1000, me = S.boat;
  const live = playing && !BR.over;
  if (live && !BR.t0) BR.t0 = now;
  BR.Z = BR.t0 ? brZoneAt((now - BR.t0) / 1000) : BR.Z;
  // cofani da sistemare vicino alla riva
  if (now - (BR.snapT || 0) > 700){ BR.snapT = now; let n = 0;
    for (const B of BR.cof){ if (B.snapped || n > 3 || B.gone) continue; if (distOf(S, B) > 260) continue; if (brSnap(B)){ B.snapped = true; n++; } } }
  if (live){
    for (const o of BR.npcs){ if (!o.alive) continue;
      brStorm(o, dt); if (!o.alive) continue;
      if (o.st === "swim"){ brSwimTick(o, dt, now); continue; }
      if (now >= o.thinkT){ o.thinkT = now + 1100 + 1600 * (1 - o.sk) + Math.random() * 500; brThink(o, now); }   // NPC più lenti a decidere
      if (o.mode === "steal" && o.tgtB && brFree(o.tgtB)){ const B = o.tgtB, d = distOf(o, B);
        if (d < 40 && !o.pre && bits(o) !== null && bits(B) !== null){   // vicino a te (tessere pronte): guida libera fino ad affiancarsi
          const want = bearOf(o, B); brSteer(o, want, dt); brAccel(o, Math.min(o.vmax, Math.max(1, (d - 3) * .45)) * Math.max(.08, 1 - (o.herr || 0) / 75), dt);
          if (d < B.L * .5 + 2.2 && o.v < 3){ brNpcSteal(o, B); continue; }
          const nx = gmOff(o, o.h, o.v * dt); if (brWet(gmOff(nx, o.h, o.L / 2 + .8))){ o.lat = nx.lat; o.lng = nx.lng; } else o.v *= .3;
          o.sfree = true; continue; }
        if (o.sfree){ o.sfree = false; brRejoin(o); }
        if (d < 22 && bits(o) === null){ brNpcSteal(o, B); continue; } }   // lontano da te (niente tessere) come prima
      else if (o.sfree){ o.sfree = false; brRejoin(o); }
      const vt = (o.mode === "roam" ? o.cruise : o.vmax) * Math.max(.08, 1 - (o.herr || 0) / 75); brAccel(o, vt, dt);   // per girare stretto si rallenta
      // ultimo tratto della caccia, libero sull'acqua (solo dove ci sono le tessere): dritto sulla poppa della preda
      if (o.mode === "hunt" && !o.pre){ const T = brTarget(o), d = T ? distOf(o, T) : 1e9;
        if (!o.free && T && d < 45 && bits(o) !== null){ o.free = true; o.path = null; }
        if (o.free && (!T || d > 80)){ brRejoin(o); } }
      if (o.free){ const T = brTarget(o); if (!T || o.mode !== "hunt"){ brRejoin(o); continue; }
        const aim = BR_KG[T.kind] === BR_KG[o.kind] ? gmOff(T, T.h + 180, T.L * .35) : T, want = bearOf(o, aim);
        brSteer(o, want, dt);
        const nx = gmOff(o, o.h, o.v * dt); if (!brWet(gmOff(nx, o.h, o.L / 2 + 1.5))){ o.v *= .3; brRejoin(o); continue; } o.lat = nx.lat; o.lng = nx.lng; continue; }
      if (o.pre){ const P = o.pre; P.s += o.v * dt; const f = Math.min(1, P.s / P.len); o.lat = P.a.lat + (G.la[o.a] - P.a.lat) * f; o.lng = P.a.lng + (G.lo[o.a] - P.a.lng) * f;
        brSteer(o, bearOf(P.a, brNode(o.a)), dt); if (f >= 1) o.pre = null; continue; }
      o.s += o.v * dt; let guard = 0; while (o.s >= o.len && guard++ < 6){ const r = o.s - o.len; brNext(o); o.s = r; }
      const f = Math.min(1, o.s / o.len); o.lat = G.la[o.a] + (G.la[o.b] - G.la[o.a]) * f; o.lng = G.lo[o.a] + (G.lo[o.b] - G.lo[o.a]) * f;
      brSteer(o, bearOf(brNode(o.a), brNode(o.b)), dt); }
    brCrashes(now); brStormMe(dt);
    if (!BR.out && BR.alive <= 1) brCheckWin();
  }
  // i più vicini (al massimo 6 entro 140 m) col modello vero e il pilota
  if (now - (BR.nearT || 0) > 300){ BR.nearT = now;
    const near = BR.npcs.filter(o => o.alive && o.st === "boat").map(o => [Math.hypot((o.lng - S.lng) * k.x, (o.lat - S.lat) * k.y), o]).filter(x => x[0] < 140).sort((a, b) => a[0] - b[0]).slice(0, 6).map(x => x[1]);
    BR.npcs.forEach(o => { const f = near.includes(o); if (f && o.g && o.gk !== o.kind){ scene.remove(o.g); o.g = null; o.m = null; }
      if (f && !o.g){ const tp = o.kind === "cof" ? BR.npcCofT || BR.cofT : BR.npcT[o.col] || BR.patT; o.m = tp.clone(true); o.m.scale.setScalar(BOAT_K); o.g = new THREE.Group(); o.g.add(o.m); WGRP.add(o.g); o.gk = o.kind; }
      if (!f && o.g){ scene.remove(o.g); o.g = null; o.m = null; } o.full = f; }); BR.near = near; }
  // disegno: modelli veri e copie leggere (posizioni rispetto a BR_C; il gruppo segue te)
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), sc = new THREE.Vector3(BOAT_K, BOAT_K, BOAT_K), z0 = new THREE.Vector3(0, 0, 0), one = new THREE.Vector3(1, 1, 1), Pv = new THREE.Vector3();
  BR.ng.position.set((BR_C.lng - S.lng) * k.x, 0, -(BR_C.lat - S.lat) * k.y);
  const hide = (im, i) => { if (im){ M.compose(Pv.set(0, -50, 0), q.identity(), z0); im.setMatrixAt(i, M); } };
  for (const o of BR.npcs){ const e = (o.lng - S.lng) * k.x, n = (o.lat - S.lat) * k.y, d = Math.hypot(e, n), pl = Math.min(1, Math.max(0, (o.v - 5) / 5));
    if (o.g){ o.g.position.set(e, Math.sin(t * 1.1 + o.ph) * .04 + pl * .1, -n); o.g.rotation.set(Math.sin(t * .9 + o.ph) * .02, (90 - o.h) * Math.PI / 180, pl * .06 + Math.sin(t * 1.3 + o.ph) * .02, "YXZ"); }
    const [x, y] = brXY(o), boat = o.alive && o.st === "boat" && !o.full && d < 900;
    BR.nim.forEach((im, c) => { if (!im) return; if (boat && o.kind === "pat" && o.col === c){ q.setFromAxisAngle(up, (90 - o.h) * Math.PI / 180); M.compose(Pv.set(x, .02 + pl * .1, -y), q, sc); im.setMatrixAt(o.id, M); } else hide(im, o.id); });
    if (BR.ncof){ if (boat && o.kind === "cof"){ q.setFromAxisAngle(up, (90 - o.h) * Math.PI / 180); M.compose(Pv.set(x, .02 + pl * .1, -y), q, sc); BR.ncof.setMatrixAt(o.id, M); } else hide(BR.ncof, o.id); }
    if (BR.nswim){ if (o.alive && o.st === "swim" && d < 200 && brWet(o)){ M.compose(Pv.set(x, .08 + Math.sin(t * 2 + o.ph) * .03, -y), q.identity(), one); BR.nswim.setMatrixAt(o.id, M); } else hide(BR.nswim, o.id); } }
  BR.nim.concat([BR.ncof, BR.nswim]).forEach(im => { if (im) im.instanceMatrix.needsUpdate = true; });
  // relitti che affondano (modelli veri degli NPC battuti vicino a te)
  BR.wrecks = BR.wrecks.filter(W => { const st = (now - W.t0) / 1000, sk = Math.min(1, st / 6); if (st > 8){ scene.remove(W.g); return false; }
    W.g.position.set((W.lng - S.lng) * k.x, -sk * 2.6, -(W.lat - S.lat) * k.y); W.g.rotation.set(sk * .55, (90 - W.h) * Math.PI / 180, sk * .25, "YXZ"); return true; });
  // Bora: muro e prossimo cerchio
  { const Z = BR.Z; BR.wall.position.set((Z.c.lng - S.lng) * k.x, 60, -(Z.c.lat - S.lat) * k.y); BR.wall.scale.set(Math.max(1, Z.R), 160, Math.max(1, Z.R));
    BR.ring.position.set((Z.nc.lng - S.lng) * k.x, .25, -(Z.nc.lat - S.lat) * k.y); BR.ring.scale.set(Math.max(1, Z.nR), Math.max(1, Z.nR), 1); BR.ring.visible = !Z.end; }
  brStealTick(dt, now); brClaimTick();
  if (now - (BR.hudT || 0) > 250){ BR.hudT = now; brZoneHud(); }
  if (me) BR.meV = Math.max(0, me.v);
}
// fuori dalla Bora si perde salute (NPC)
function brStorm(o, dt){ if (!brOutside(o)) return; o.hp -= 1.5 * BR_DPS[Math.min(BR.Z.ph, BR_DPS.length - 1)] * dt; if (o.hp > 0) return;
  o.alive = false; if (o.g){ scene.remove(o.g); o.g = null; o.m = null; } if (o.tgtB && o.tgtB.claim === o) o.tgtB.claim = null; if (o.tgt && o.tgt.claim === o) o.tgt.claim = null;
  BR.alive--; brHud(); }
// fuori dalla Bora: tu perdi salute, nebbia a schermo, il vento da nord-est ti spinge verso sud-ovest
function brStormMe(dt){
  const p = S.boat || S, out = !BR.out && brOutside(p), fog = $("#brFog"); if (fog) fog.classList.toggle("on", out);
  if (!out) return;
  BR.hp -= BR_DPS[Math.min(BR.Z.ph, BR_DPS.length - 1)] * dt; brHpShow();
  const w = S.boat ? 1.6 : (S.swim ? .6 : 0); if (w){ const q = gmOff(p, 225, w * dt); if (brWet(q) && (!S.boat || brWet(gmOff(q, 225, S.boat.L / 2)))){ p.lat = q.lat; p.lng = q.lng; if (S.boat){ S.lat = q.lat; S.lng = q.lng; } } }
  if (BR.hp <= 0 && !BR.out){ BR.out = true; const pos = BR.alive; BR.alive--; brHud(); hint("La Bora ti ha preso: sei stato eliminato", 3000);
    if (S.boat){ S.boat.thr = 0; S.boat.v = 0; } setTimeout(() => brEnd(false, pos), 1800); }
}
// NPC a nuoto: dritto verso la barca libera più vicina (entro 500 m), se non c'è verso il centro della Bora; sale e riparte
function brSwimTick(o, dt, now){
  if (now - (o.tgtT || 0) > 1500){ o.tgtT = now; let best = null, bd = 500; for (const B of boats){ if (!brFree(B) || (B.claim && B.claim !== o)) continue; const d = distOf(o, B); if (d < bd){ bd = d; best = B; } }
    if (o.tgt && o.tgt !== best && o.tgt.claim === o) o.tgt.claim = null; o.tgt = best; if (best) best.claim = o; }
  const B = o.tgt;
  if (!B || !brFree(B)){ o.tgt = null; if (distOf(o, BR.Z.nc) > 20){ o.h = bearOf(o, BR.Z.nc); const q = gmOff(o, o.h, 1.7 * dt); o.lat = q.lat; o.lng = q.lng; } return; }
  const d = distOf(o, B); o.h = bearOf(o, B);
  if (d > 1.5){ const q = gmOff(o, o.h, Math.min(d, 1.7 * dt)); o.lat = q.lat; o.lng = q.lng; return; }
  // sale: la barca libera sparisce dal mondo e diventa la sua
  o.lat = B.lat; o.lng = B.lng; o.h = B.h; B.claim = null; B.gone = true; B.g.visible = false; B.lat = 0; B.lng = 0;
  brSetKind(o, B.br); o.st = "boat"; o.v = 0; o.tgt = null; o.mode = "roam"; o.thinkT = 0; brRejoin(o);
}
// le barche NPC vicine fermano la tua (l'urto vero si decide in brCrashes un attimo prima)
function brHit(q){ for (const o of (BR.near || [])) if (o.alive && o.st === "boat" && boatDistP(o, q) < .05) return true; return false; }
/* ---------- urti ----------
   att colpisce def con la prua. Più pesante vince; uguali: poppa colpita = affonda def, altrimenti si rimbalza. */
function brHitSide(att, def){ const tip = gmOff(att, att.h, att.L / 2), k = gmM(def.lat), e = (tip.lng - def.lng) * k.x, n = (tip.lat - def.lat) * k.y, r = def.h * Math.PI / 180;
  const u = e * Math.sin(r) + n * Math.cos(r); return u < -def.L / 6 && Math.abs(angDiff(att.h, def.h)) < 75 ? "poppa" : "altro"; }
function brResolve(att, def, rel){
  if (rel < 3){ return "botta"; }
  const ka = BR_KG[att.kind], kd = BR_KG[def.kind];
  if (ka > kd) return "def"; if (ka < kd) return "att";
  return brHitSide(att, def) === "poppa" ? "def" : "rimbalzo";
}
// partecipante per il calcolo: tu (con la barca che guidi)
const brMe = () => { const B = S.boat; return B ? { lat: B.lat, lng: B.lng, h: B.h, L: B.L, Bw: B.Bw, v: Math.max(B.v, BR.meV || 0), kind: B.br || "pat", me: true, B } : null; };
function brCrashes(now){
  const me = brMe(), list = BR.npcs.filter(o => o.alive && o.st === "boat"), cell = new Map(), C = 25, key = (x, y) => x + "," + y;
  list.forEach(o => { const [x, y] = brXY(o), kk = key(Math.floor(x / C), Math.floor(y / C)); let a = cell.get(kk); if (!a) cell.set(kk, a = []); a.push(o); });
  const around = p => { const [x, y] = brXY(p), cx = Math.floor(x / C), cy = Math.floor(y / C), out = []; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) (cell.get(key(cx + i, cy + j)) || []).forEach(o => out.push(o)); return out; };
  const tipHits = (a, b) => boatDistP(b, gmOff(a, a.h, a.L / 2 + .6)) < .3;
  const closing = (a, b) => a.v - b.v * Math.cos(angDiff(a.h, b.h) * Math.PI / 180);
  // tu contro gli NPC
  if (me && !me.B.sink && !BR.out) for (const o of around(me)){
    if (now - (o.hitT || 0) < 1500) continue;
    let att = null, def = null; if (tipHits(me, o) && me.v > .5){ att = me; def = o; } else if (tipHits(o, me)){ att = o; def = me; } if (!att) continue;
    o.hitT = now; const res = brResolve(att, def, closing(att, def));
    if (res === "botta" || res === "rimbalzo"){ if (att === me) brBounce(o, me); else brBounce(o); if (res === "rimbalzo") hint("Urto alla pari: nessuno affonda. Per vincere tra barche uguali colpisci la poppa", 2600); continue; }
    const loser = res === "def" ? def : att;
    if (loser.me) brSinkMe(o);
    else { const nm = brKindName(o.kind); brSinkNpc(o, now); hint(nm + " affondata! " + (o.alive ? "Il pilota è in acqua con metà salute" : "Pilota eliminato: ora siete " + BR.alive), 2800); if (navigator.vibrate) try{ navigator.vibrate([40, 30, 80]); }catch(e){} } }
  // NPC contro NPC
  for (const a of list){ if (!a.alive || a.st !== "boat") continue;
    for (const b of around(a)){ if (b === a || !b.alive || b.st !== "boat" || now - (a.hitT || 0) < 1500 || now - (b.hitT || 0) < 1500) continue; if (!tipHits(a, b)) continue;
      a.hitT = b.hitT = now; const res = brResolve(a, b, closing(a, b));
      if (res === "botta" || res === "rimbalzo"){ const va = { h: a.h, v: a.v }; brBounce(b, va); brBounce(a); continue; }
      brSinkNpc(res === "def" ? b : a, now); } }
}
const brKindName = k => k === "cof" ? "Cofano" : "Patana";
// rimbalzo: l'NPC torna indietro (sul suo tratto, o girandosi se era fuori rete) e riparte piano
// urto senza affondare, come in acqua vera: niente inversioni né salti di posizione. Preso da dietro da chi va più forte = spinto avanti;
// preso di fianco o di fronte = frenato quasi del tutto, poi riparte col suo spunto
function brBounce(o, by){ if (by && Math.abs(angDiff(by.h, o.h)) < 60 && by.v > o.v) o.v = Math.max(o.v, by.v * .7); else o.v *= .25; o.path = null; o.planT = 0; }
function brSinkNpc(o, now){
  o.hp -= 100; o.st = "swim";   // NPC: un affondamento e sono fuori o.v = 0; o.pre = null; o.tgt = null; o.tgtT = 0; o.free = false; o.path = null; o.mode = "roam"; o.prey = null;
  if (o.tgtB && o.tgtB.claim === o) o.tgtB.claim = null; o.tgtB = null;
  if (o.g){ BR.wrecks.push({ g: o.g, lat: o.lat, lng: o.lng, h: o.h, t0: now }); o.g = null; o.m = null; o.full = false; }
  if (o.hp <= 0){ o.alive = false; BR.alive--; brHud(); }
  BR.npcs.forEach(t => { if (t.prey === o) t.prey = null; });
}
function brSinkMe(o){
  const B = S.boat; if (!B || B.sink) return; BR.hp -= 50; B.sink = { t0: performance.now() }; B.v = 0; B.thr = 0;
  brBounce(o); hurt(.6, "barca"); if (navigator.vibrate) try{ navigator.vibrate([80, 40, 160]); }catch(e){}
  BR.npcs.forEach(t => { if (t.prey === "me") t.prey = null; });
  const why = BR_KG[o.kind] > BR_KG[B.br] ? "La " + brKindName(o.kind).toLowerCase() + " è più pesante" : "Ti hanno preso di poppa";
  if (BR.hp <= 0){ BR.out = true; hint(why + ": sei stato eliminato", 3000); const pos = BR.alive; BR.alive--; brHud(); setTimeout(() => brEnd(false, pos), 2200); }
  else hint(why + ": la tua barca affonda! Ti resta metà salute", 3400);
  brHpShow();
}
function brCheckWin(){ if (BR.over) return; BR.over = true; setTimeout(() => brEnd(true, 1), 800); }
/* ---------- rubare un cofano: affiancato (entro ~2,5 m dallo scafo), sotto ~9 km/h, tieni premuto 2 s ---------- */
function brStealTick(dt, now){
  const me = S.boat; let C = null;
  if (me && Math.abs(me.v) < 2.5 && !me.sink && !BR.out){ let bd = me.Bw / 2 + 2.5; for (const B of BR.cof){ if (B === me || B.sink || B.gone) continue; const d = boatDistP(B, me); if (d < bd){ bd = d; C = B; } } }
  BR.stealC = C; const el = $("#bSteal"); if (!el) return;
  if (!C){ BR.hold = 0; if (el.style.display !== "none") el.style.display = "none"; return; }
  if (el.style.display !== "flex") el.style.display = "flex";
  if (BR.holding){ BR.hold += dt; if (navigator.vibrate && BR.hold < dt * 1.5) try{ navigator.vibrate(15); }catch(e){} } else BR.hold = Math.max(0, BR.hold - dt * 3);
  el.style.setProperty("--p", Math.min(100, BR.hold / 2 * 100) + "%");
  if (BR.hold >= 2){ BR.hold = 0; BR.holding = false; brSwap(C); }
}
function brSwap(C){
  const old = S.boat; if (!old) return;
  try{ SND.stop(); }catch(e){} seatMan(null); S.boat = null; old.thr = 0; old.v = 0; old.lift = 0; old.pitch = 0; old.roll = 0; document.documentElement.classList.remove("gtvBoat");
  brFreeLod(old);
  S.lat = C.lat; S.lng = C.lng; boardNear = C; boardShown = ""; boardToggle(); C.trim = Math.min(C.dv.trim, TRIM_GO(C.dv.trim)); try{ trimShow(); }catch(e){}
  hint(C.br === "cof" ? "Cofano rubato! 80 km/h, ma negli urti perde contro le patane. La tua patana resta lì: chiunque può prenderla" : "Sei a bordo", 4500);
  if (navigator.vibrate) try{ navigator.vibrate([30, 40, 60]); }catch(e){}
}
// la barca su cui sali tu non è più prenotata da nessun NPC
function brClaimTick(){ const B = S.boat; if (!B || !B.claim) return; const o = B.claim; B.claim = null; if (o.tgtB === B){ o.tgtB = null; o.thinkT = 0; } if (o.tgt === B) o.tgt = null; }
/* ---------- interfaccia della Battle Royale ---------- */
function brUI(){
  if ($("#brHud")) return;
  const st = document.createElement("style"); st.textContent = `
  html.gtvBR #gs, html.gtvBR #gsRes, html.gtvBR #schei, html.gtvBR #lvl, html.gtvBR #fuel, html.gtvBR #bMis, html.gtvBR #bNew{display:none!important}
  #brHud{position:fixed;z-index:6;top:calc(14px + var(--safe-t));left:calc(150px + var(--safe-l));right:calc(10px + var(--safe-r));display:flex;flex-direction:column;align-items:center;gap:6px;pointer-events:none}
  #brHud b{display:flex;align-items:center;gap:10px;height:40px;padding:0 16px;border-radius:20px;background:rgba(5,7,6,.68);border:2px solid rgba(255,255,255,.85);color:#fff;font:italic 900 14px/1 system-ui;letter-spacing:.05em;text-transform:uppercase;white-space:nowrap}
  #brHud i{font-style:normal;color:#ffd54a}
  #brHp{display:flex;align-items:center;gap:7px;padding:4px 10px 4px 7px;border-radius:99px;background:rgba(5,7,6,.6)}
  #brHp svg{width:15px;height:15px;fill:#ff4d4d;flex:none}
  #brHp u{display:block;width:110px;height:8px;border-radius:4px;background:rgba(255,255,255,.22);overflow:hidden}
  #brHp u s{display:block;height:100%;width:100%;background:#12A361;transition:width .4s,background .4s}
  #brHp em{font:italic 900 12px/1 system-ui;color:#fff;min-width:26px}
  /* salute in basso al centro, come Fortnite */
  #brHp{position:fixed;left:50%;bottom:calc(16px + var(--safe-b));transform:translateX(-50%);padding:6px 12px 6px 9px;background:rgba(10,14,22,.6);border:1px solid rgba(255,255,255,.25)}
  #brHp u{width:190px;height:12px;border-radius:3px} #brHp svg{width:17px;height:17px} #brHp em{font-size:14px}
  #brZone{padding:4px 10px;border-radius:99px;background:rgba(5,7,6,.6);color:#cfe3f3;font:italic 800 11px/1 system-ui;letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
  #brZone.shr{color:#ffd54a} #brZone.out{background:#c81e1e;color:#fff}
  #brFog{position:fixed;inset:0;z-index:2;pointer-events:none;opacity:0;transition:opacity .8s;background:radial-gradient(ellipse at center,rgba(180,195,210,.25) 0%,rgba(150,168,186,.75) 70%,rgba(120,140,160,.9) 100%)}
  #brFog.on{opacity:1}
  #bSteal{position:fixed;z-index:4;left:50%;bottom:calc(215px + var(--safe-b));transform:translateX(-50%);display:none;align-items:center;gap:10px;min-height:56px;padding:0 22px 0 8px;border-radius:99px;border:3px solid #fff;
    background:linear-gradient(90deg,#ffc400 var(--p,0%),#c99a06 var(--p,0%));color:#111;font:italic 900 16px/1 system-ui;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap;box-shadow:0 6px 18px rgba(0,0,0,.4);touch-action:none;user-select:none;-webkit-user-select:none}
  #bSteal i{width:38px;height:38px;border-radius:50%;background:rgba(0,0,0,.18);display:grid;place-items:center}
  #bSteal svg{width:22px;height:22px;stroke:#111;fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
  #bSteal small{display:block;font:700 10px/1 system-ui;letter-spacing:.06em;margin-top:3px;opacity:.75;font-style:normal}
  #brEnd{position:fixed;inset:0;z-index:40;display:none;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:rgba(5,7,6,.78);color:#fff;text-align:center;padding:24px}
  #brEnd h2{margin:0;font:italic 900 44px/1 system-ui;letter-spacing:.02em;text-transform:uppercase}
  #brEnd h2.win{color:#ffd54a}
  #brEnd p{margin:0;font:italic 900 22px/1.2 system-ui}
  #brEnd small{opacity:.75;font:600 13px/1.4 system-ui}
  #brEnd div{display:flex;gap:10px;margin-top:8px}
  #brEnd button{min-width:130px;height:50px;border-radius:25px;border:2px solid #fff;background:#fff;color:#111;font:italic 900 16px/1 system-ui;text-transform:uppercase}
  #brEnd button+button{background:transparent;color:#fff}`;
  document.head.appendChild(st);
  const box = document.querySelector(".gtvUI") || document.body;
  box.insertAdjacentHTML("beforeend", `<div id="brFog"></div><div id="brHud" class="hud"><b>Battle Royale · <i id="brAlive">100</i> vivi</b>
    <span id="brHp"><svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.2C1 8.6 3 5 6.6 5c2.1 0 3.6 1.2 5.4 3.2C13.8 6.2 15.3 5 17.4 5 21 5 23 8.6 21.6 11.8 19.5 16.4 12 21 12 21z"/></svg><u><s id="brHpBar"></s></u><em id="brHpV">100</em></span>
    <span id="brZone">Bora · fase 1/5</span></div>
  <button id="bSteal" class="hud"><i><svg viewBox="0 0 24 24"><path d="M3 17h13l4-5H7z"/><path d="M16 17l2 3M8 12V8h5"/></svg></i><span>Ruba il cofano<small>Tieni premuto</small></span></button>
  <div id="brEnd"><h2 id="brEndT">Eliminato</h2><p id="brEndP"></p><small id="brEndS"></small><div><button id="brAgain">Rigioca</button><button id="brExit">Esci</button></div></div>`);
  const b = $("#bSteal"), on = e => { e.preventDefault(); e.stopPropagation(); try{ b.setPointerCapture(e.pointerId); }catch(_){} BR.holding = true; }, off = e => { if (e) e.stopPropagation(); BR.holding = false; };
  b.addEventListener("pointerdown", on); ["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => b.addEventListener(ev, off));
  addEventListener("keydown", e => { if (e.code === "KeyY" && BR.stealC && !e.repeat) BR.holding = true; });   // da computer: tieni premuto Y
  addEventListener("keyup", e => { if (e.code === "KeyY") BR.holding = false; });
  $("#brAgain").addEventListener("click", () => location.reload());
  $("#brExit").addEventListener("click", () => { location.href = "./"; });
}
function brHud(){ const a = $("#brAlive"); if (a) a.textContent = Math.max(1, BR.alive); }
function brHpShow(){ const v = Math.max(0, Math.round(BR.hp)), bar = $("#brHpBar"); if (!bar) return; bar.style.width = v + "%"; bar.style.background = v > 60 ? "#12A361" : v > 25 ? "#ffc400" : "#ff4d4d"; $("#brHpV").textContent = v; }
const brMMSS = s => Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0");
function brZoneHud(){ const el = $("#brZone"), Z = BR.Z; if (!el || !Z) return; const p = S.boat || S, out = !BR.out && brOutside(p);
  el.className = out ? "out" : Z.shr ? "shr" : "";
  el.textContent = out ? "Sei nella Bora! Torna nel cerchio" : Z.end ? "Bora chiusa · ultimo cerchio" : !BR.t0 ? "Bora · fase 1/5" : (Z.shr ? "La Bora si stringe · " : "Bora · fase " + (Z.ph + 1) + "/5 · si stringe tra ") + brMMSS(Z.left); }
function brEnd(win, pos){
  BR.over = true; const el = $("#brEnd"); if (!el || el.style.display === "flex") return; el.style.display = "flex";
  $("#brEndT").textContent = win ? "Vittoria!" : "Eliminato"; $("#brEndT").classList.toggle("win", win);
  $("#brEndP").textContent = "#" + pos + " su " + BR_N;
  const m = Math.round((performance.now() - (BR.t0 || performance.now())) / 1000); $("#brEndS").textContent = "Partita di " + Math.floor(m / 60) + " min " + (m % 60) + " s";
  try{ SND.stop(); }catch(e){}
}
// radar: Bora (cerchio attuale azzurro, prossimo bianco tratteggiato, freccia verso il centro se sei fuori), cofani liberi gialli, patane libere azzurre,
// patane NPC rosse, cofani NPC arancioni, chi nuota bianco
function brRadar(s, k, cy, sy){
  const toR = p => { const e = (p.lng - S.lng) * k.x, n = (p.lat - S.lat) * k.y; return [(e * cy - n * sy) / RR, (e * sy + n * cy) / RR]; }, px = ([u, v]) => [(u + 1) / 2 * s, (1 - v) / 2 * s];
  const Z = BR.Z; if (Z){ RG.save(); RG.beginPath(); RG.rect(0, 0, s, s); RG.clip();
    const [cx, cyy] = px(toR(Z.c)); RG.strokeStyle = "#7fd0ff"; RG.lineWidth = s / 40; RG.beginPath(); RG.arc(cx, cyy, Z.R / RR * s / 2, 0, 7); RG.stroke();
    if (!Z.end){ const [nx, ny] = px(toR(Z.nc)); RG.strokeStyle = "rgba(255,255,255,.9)"; RG.lineWidth = s / 70; RG.setLineDash([s / 30, s / 40]); RG.beginPath(); RG.arc(nx, ny, Z.nR / RR * s / 2, 0, 7); RG.stroke(); RG.setLineDash([]); }
    RG.restore(); }
  const dot = (p, col, r, edge) => { let [u, v] = toR(p); const rr = Math.hypot(u, v);
    if (rOut(u, v)){ if (!edge) return; [u, v] = rClamp(u, v); } const [x, y] = px([u, v]); RG.fillStyle = col; RG.strokeStyle = "#111"; RG.lineWidth = s / 110; RG.beginPath(); RG.arc(x, y, r, 0, 7); RG.fill(); RG.stroke(); };
  for (const o of BR.npcs) if (o.alive) dot(o, o.st === "swim" ? "#ffffff" : o.kind === "cof" ? "#ff9500" : "#ff3b30", s / (o.st === "swim" ? 44 : 34), false);
  let best = null, bd = 1e9;
  for (const B of boats){ if (!brFree(B)) continue; const d = distOf(S, B); dot(B, B.br === "cof" ? "#ffc400" : "#5bc0eb", s / 26, false); if (B.br === "cof" && d < bd){ bd = d; best = B; } }
  if (best && bd > RR * .9) dot(best, "#ffc400", s / 30, true);
  if (Z && brOutside(S.boat || S)) dot(Z.nc, "#7fd0ff", s / 24, true);
}
