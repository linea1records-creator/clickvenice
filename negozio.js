/* Aspetto di tutti i negozi, del magazzino, dei distributori e della scheda barca (dalla foto di Pietro, 24/12/2026): vetro scuro sopra il gioco sfocato.
   I negozi continuano a scrivere le stesse righe in `#shopB` (`.shRow` > `.shN` b + small «dato · dato · dato» e `.shBuy`); qui `veste` le trasforma: icona, dati con la loro
   iconcina, prezzo in oro. I bottoni restano gli stessi elementi, quindi chi compra non cambia. Titoletti `.shH` (3 o più) = filtri: si vede un gruppo per volta.
   Sfondo = un solo fotogramma del gioco rimpicciolito e sfocato all'apertura: niente sfocatura dal vivo. */
const P = d => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`, p = (...a) => P(a.map(x => `<path d="${x}"/>`).join(""));
const ICO = {
  barca: p("M2 14l3 5h12.500c2.200 0 4-2 4.500-5z", "M6 14l2.500-4.500h5L17 14", "M10.500 9.500V14"), gondola: p("M2 8c1 6 4 9 10 9s9-3 10-10", "M2 8l2 .5M22 7l-1.800-1.500", "M9 14h6M12 14v3"),
  motore: p("M7 3h8l2 3v5H6V6z", "M9 11v6l-3 3h7v-9", "M17 7h3"), elica: P('<circle cx="12" cy="12" r="2"/><path d="M12 10c-3-2-3-7 0-8 3 1 3 6 0 8zM13.700 13c3.300-1.600 7.600 1 7 4-2.400 2-6.700-1-7-4zM10.300 13c-3.300-1.600-7.600 1-7 4 2.400 2 6.700-1 7-4z"/>'),
  lift: p("M5 3v18M19 3v18M5 8h14M5 14h14", "M12 11.500V5M9.500 7L12 4.500 14.500 7"), tanica: p("M5 8h9l5 4v9H5z", "M7 8V4h6v4", "M9 13l5 5M14 13l-5 5"), pompa: p("M5 21V4h9v17M3 21h13M7 7h5v4H7z", "M14 12h2.500v5a1.700 1.700 0 0 0 3.500 0V9l-3-3"),
  pesce: P('<path d="M3 12c3-5 9-6 14-1l4-3v8l-4-3c-5 5-11 4-14-1z"/><circle cx="7.500" cy="11.300" r=".6"/>'), canna: p("M4 21L19 3", "M19 3c2 5 1 9 0 12a2 2 0 1 1-3-1.500", "M7 14l3 2.500"), esca: p("M5 17c0-5 5-2 5-7s6-5 6 0-5 3-5 7 6 3 8 0"),
  frutta: p("M12 8c-4-3-8 0-7 6 1 5 4 7 7 5.500 3 1.500 6-.5 7-5.500 1-6-3-9-7-6z", "M12 8c0-2.500 1-4 3-5"), pane: p("M4 10c-2-4 2-6 8-6s10 2 8 6l-1 10H5z", "M9 9l1 3M14 9l1 3"), dolce: p("M8.500 8.500a5 5 0 1 0 7 7 5 5 0 0 0-7-7z", "M8.500 8.500L4 7l3-3zM15.500 15.500L20 17l-3 3z"),
  piatto: p("M3 12h18a9 9 0 0 1-18 0z", "M8 8c-1-2 1-2 0-4M12 8c-1-2 1-2 0-4M16 8c-1-2 1-2 0-4"), carne: p("M4 13c0-6 6-9 11-7s7 8 3 11-14 3-14-4z", "M13 10.500a2 2 0 1 1 .1 0"), bibita: p("M7 7h10l-1 14H8z", "M6 7h12M12 7l1-5h3", "M8 12h8"), tazza: p("M5 9h12v6a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5z", "M17 10h2a2 2 0 0 1 0 5h-2", "M9 6V3M13 6V3"),
  uova: p("M12 3c4 0 7 7 7 11a7 7 0 0 1-14 0c0-4 3-11 7-11z"), fumo: p("M2 14h15v4H2zM13 14v4M20 14v4", "M20 11c0-3-3-2-3-5"), biglietto: p("M3 7h18v3.500a1.500 1.500 0 0 0 0 3V17H3v-3.500a1.500 1.500 0 0 0 0-3z", "M15 7v10"),
  pistola: p("M3 7h17v5h-8l-1 2H9l-1 6H4l1.500-8H3z", "M12 12v2.500"), fucile: p("M1 10h14l1-2h3v2h4", "M15 10v3h-4l-1 4H8l1-4H5l-4 3v-6"), coltello: p("M3 21l5-5", "M7 13L18 3c3 5 0 10-7 14z"), colpi: p("M5 20V10c0-3 1.500-5 2.500-6C8.500 5 10 7 10 10v10zM14 20V10c0-3 1.500-5 2.500-6 1 1 2.500 3 2.500 6v10z", "M5 16h5M14 16h5"),
  collana: p("M4 3c0 9 3 14 8 14s8-5 8-14", "M12 17l2.500 2.500L12 22l-2.500-2.500z"), casa: p("M3 11l9-8 9 8", "M5 10v11h14V10", "M10 21v-6h4v6"), borsa: p("M5 8h14l1 13H4z", "M8.500 8a3.500 3.500 0 0 1 7 0"),
  peso: p("M6 9h12l2 11H4z", "M9.500 9a2.500 2.500 0 1 1 5 0"), ore: P('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'), fulmine: p("M13 2L5 14h6l-1 8 8-12h-6z"), ingr: P('<circle cx="12" cy="12" r="3"/><path d="M12 2.500v3M12 18.500v3M2.500 12h3M18.500 12h3M5.300 5.300l2.100 2.100M16.600 16.600l2.100 2.100M18.700 5.300l-2.100 2.100M7.400 16.600l-2.100 2.100"/><circle cx="12" cy="12" r="6.500"/>'),
  misura: p("M2 8h20v8H2z", "M6 8v3M10 8v4M14 8v3M18 8v4"), mira: P('<circle cx="12" cy="12" r="7"/><path d="M12 2v5M12 17v5M2 12h5M17 12h5"/>'), posto: p("M12 21s7-6.500 7-12a7 7 0 0 0-14 0c0 5.500 7 12 7 12z", "M12 11.500a2.500 2.500 0 1 0-.1 0"), zaino: p("M6 10a6 6 0 0 1 12 0v11H6z", "M9 4.500a3 3 0 0 1 6 0M9 14h6v4H9z"), scheo: P('<circle cx="12" cy="12" r="9"/><path d="M14.800 9c-.6-1-1.600-1.400-2.800-1.400-1.600 0-2.800.8-2.800 2.100 0 3 5.700 1.500 5.700 4.500 0 1.400-1.300 2.200-2.900 2.200-1.400 0-2.500-.6-3-1.700M12 6v12"/>') };
// che cosa vende la riga: dal nome, poi dal titolo del negozio
const REGOLE = [[/spaghetti|bigoli|risotto|sarde|baccal|fritto/i, "piatto"], [/fegato|polpette/i, "carne"], [/tiramis|brioche/i, "dolce"], [/spritz|ombra de|birra/i, "bibita"], [/cappuccino/i, "tazza"], [/tramezzino|cicchett/i, "pane"], [/collan/i, "collana"], [/gondola/i, "gondola"], [/^cofano|^elite \d/i, "barca"], [/power lift|jack|PL-65|atlas/i, "lift"], [/^elica|elica /i, "elica"], [/tanica/i, "tanica"], [/canna/i, "canna"], [/esche/i, "esca"], [/tutto il pescato/i, "pesce"], [/carnet|bigliett/i, "biglietto"], [/cartine|sigarette/i, "fumo"],
  [/coltello/i, "coltello"], [/pistola/i, "pistola"], [/fucile|mitra|cecchino|razzi|pompa$/i, "fucile"], [/casa|affitto|acquisto/i, "casa"], [/gasolio|benzina|il pieno|\+ \d+ litri/i, "pompa"], [/totale/i, "borsa"],
  [/frutta|verdura|legumi/i, "frutta"], [/pane/i, "pane"], [/carne/i, "carne"], [/\bpesce$/i, "pesce"], [/uova/i, "uova"], [/latte|yogurt|formaggio/i, "bibita"], [/caff|^tè /i, "tazza"], [/cola|bevanda|bibita/i, "bibita"], [/pasta|riso/i, "piatto"], [/caramelle|cioccolato|merend|biscotti|dolc/i, "dolce"]];
const TITOLI = [[/^trattoria/i, "piatto"], [/^bar$/i, "tazza"], [/gioieller/i, "collana"], [/pesca/i, "canna"], [/armeria/i, "pistola"], [/tabacch/i, "fumo"], [/zaino/i, "zaino"], [/cassa|dolci|frutta|pane|pasta|latte|carne|bibite/i, "borsa"], [/casa popolare|affitta|magazzino/i, "casa"], [/squero/i, "gondola"]];
// iconcina di ogni dato
const DATI = [[/km\/h ?$|velocità|^max|^corsa \+|^skateboard \+/i, "fulmine"], [/^spunto/i, "motore"], [/^\d+ sche[io]$/i, "scheo"], [/^\s*0-40|\bore\b|ricarica|^autonomia|\d min\b|pagata fino/i, "ore"], [/\bkg\b/i, "peso"], [/\bCV\b|cil\.|motore|a remi/i, "ingr"], [/ × .*\bm\b/i, "misura"], [/danno/i, "mira"], [/colp[oi]\b/i, "colpi"], [/in acqua|in casa|magazzino|montato|ora sulla/i, "posto"]];
const CSS = `
#shop{background:#15130f;align-items:stretch!important;z-index:20}
#shopBg{position:absolute;inset:-24px;width:calc(100% + 48px);height:calc(100% + 48px);object-fit:cover;filter:blur(9px);opacity:0} #shop.foto #shopBg{opacity:1}
#shop::before{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(rgba(22,19,15,.66),rgba(22,19,15,.56));pointer-events:none}
#shop .shBox{position:relative;z-index:2;width:min(1180px,100%);max-height:none;height:100%;box-sizing:border-box;background:none;border-radius:0;color:#fff;font:400 14px/1.35 "Plus Jakarta Sans",system-ui,-apple-system,sans-serif;padding:calc(14px + var(--safe-t,0px)) calc(18px + var(--safe-r,0px)) 0 calc(18px + var(--safe-l,0px));pointer-events:none}
#shop .shBox>*{pointer-events:auto} #shop svg{fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
#shop .shHead{align-items:center;flex:none} #shop .shHead>div:first-child{flex:1;min-width:0} #shop .shHead b{display:flex;align-items:center;gap:9px;font:700 clamp(20px,3vw,30px)/1.1 "Plus Jakarta Sans",system-ui;text-transform:uppercase;letter-spacing:-.01em}
#shop #shopI{display:contents} #shop #shopI svg{width:28px;height:28px;flex:none;opacity:.9} #shop .shHead small{opacity:1;color:#cfcac2;font-size:13.5px;margin-top:4px} #shop .shHead small:empty{display:none}
#shopC{flex:none;display:flex;align-items:center;gap:7px;height:38px;padding:0 13px 0 10px;border-radius:99px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.2);font-weight:700;font-size:16px;font-variant-numeric:tabular-nums} #shopC svg{width:19px;height:19px;color:#f3cd7c} #shopC small{all:unset;font-size:11px;font-weight:500;color:#dcd6cc;letter-spacing:.04em}
#shop #shopX{flex:none;width:44px;height:44px;margin:-3px;border:3px solid transparent;background-clip:padding-box;background-color:rgba(255,255,255,.16);font-size:15px}
#shop #shopTabs,#shop .shF{display:flex;flex-wrap:nowrap;gap:8px;margin:0;padding:10px 0 2px;overflow-x:auto;scrollbar-width:none;flex:none} #shop #shopTabs:empty{display:none} #shop #shopTabs::-webkit-scrollbar,#shop .shF::-webkit-scrollbar{display:none}
#shop #shopTabs button,#shop .shF button{flex:none;min-height:38px;padding:0 15px;border-radius:99px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.1);color:#f4f1ec;font:600 14px/1 "Plus Jakarta Sans",system-ui}
#shop #shopTabs button.on,#shop .shF button.on{background:rgba(255,255,255,.26);border-color:rgba(255,255,255,.5);color:#fff} #shop #shopTabs button.on::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:#fff;margin-right:8px;vertical-align:1px}
#shop .shF{padding:0 0 10px} #shop .shF button{min-height:36px;font-size:13px;padding:0 13px}
#shop #shopB{flex:1;min-height:0;padding:12px 0 calc(18px + var(--safe-b,0px));scrollbar-width:none} #shop #shopB::-webkit-scrollbar{display:none}
#shop .shNote,#shop .shMine{opacity:1;margin:0 0 10px;padding:0 4px;background:none;font-size:13px;color:#d3cec6} #shop .shNote b,#shop .shMine b{color:#fff;font-weight:600}
#shop .shInfo{padding:12px 16px;border-radius:14px;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.18)} #shop .shInfo b{display:block;font-size:14.5px;margin-bottom:2px}
#shop .shH{margin:14px 4px 8px;font:600 13px/1.2 "Plus Jakarta Sans",system-ui;letter-spacing:0;color:#e9e4dc;opacity:1}
#shop .shRow{display:flex;gap:14px;align-items:center;margin:0 0 9px;padding:10px 14px;border:1px solid rgba(255,255,255,.17);border-radius:14px;background:rgba(255,255,255,.085)}
#shop .shMine .shRow{margin:8px 0 0} #shop .shT{flex:none;width:44px;height:44px;border-radius:9px;display:grid;place-items:center;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.2);color:#f1ece4;overflow:hidden} #shop .shT svg{width:27px;height:27px;stroke-width:1.5} #shop .shT img{width:100%;height:100%;object-fit:contain;background:#fff}
#shop .shDot{flex:none;width:12px;height:12px;border-radius:50%;box-shadow:0 0 0 1px rgba(255,255,255,.45)}
#shop .shN>b{font:600 15.5px/1.25 "Plus Jakarta Sans",system-ui;display:block} #shop .shN>small{display:flex;flex-wrap:wrap;gap:3px 0;margin:3px 0 0 -24px;clip-path:inset(0 0 0 24px);opacity:1;color:#d0cbc3;font-size:13px;line-height:1.35}
#shop .shN>small>span{display:inline-flex;align-items:center;gap:5px} #shop .shN>small>span::before{content:"";width:1px;height:12px;background:rgba(255,255,255,.28);margin:0 9px 0 9px;flex:none} #shop .shN>small svg{width:15px;height:15px;flex:none;opacity:.85} #shop .shN>small b{display:inline;font-weight:600;color:#fff;margin-left:3px}
#shop .shBuy{flex:none;min-height:40px;padding:0 16px;border-radius:99px;font:700 14.5px/1 "Plus Jakarta Sans",system-ui;font-variant-numeric:tabular-nums;background:rgba(255,255,255,.15);border:1px solid rgba(255,255,255,.32);color:#fff}
#shop .shBuy.oro{background:#eec06a;border-color:#eec06a;color:#241a08} #shop .shBuy:active{transform:scale(.96)} #shop .shBuy:disabled{opacity:1;background:none;border-color:rgba(255,255,255,.24);color:#aaa49b} #shop .shBuy.fin{text-transform:uppercase;font-weight:600;font-size:13px}
#shop .shRow.via{background:rgba(255,255,255,.03);border-color:rgba(255,255,255,.1)} #shop .shRow.via .shN,#shop .shRow.via .shT,#shop .shRow.via .shDot{opacity:.5}
#shop .shRow>b{font-weight:700;font-size:15px} #shop .shCol{gap:10px;margin-top:8px} #shop .shCol i{width:26px;height:26px;box-sizing:border-box} #shop .shCol i.on{outline:2px solid #eec06a;outline-offset:2px}
#shop .supP button{width:42px;height:42px;background:rgba(255,255,255,.16)} #shop .supP button.p{background:#eec06a;color:#241a08} #shop .lvs button{width:38px;height:32px}
#shop .biG{gap:0 14px} #shop .biG>div{padding:2px 14px 8px;border:1px solid rgba(255,255,255,.17);border-radius:14px;background:rgba(255,255,255,.085)} #shop .biG>div .shH{margin:10px 0 4px} #shop .biG+.biG{margin-top:0} #shop .biSw{border:1px solid rgba(255,255,255,.17)}
@media (max-width:560px){ #shop .shBox{padding-left:12px;padding-right:12px} #shop .shRow{gap:10px;padding:10px 11px;flex-wrap:wrap} #shop .shRow .shT~.shN{flex:1 1 calc(100% - 90px)} #shop .shBuy,#shop .supP{margin-left:auto} #shop .shBuy~.shBuy{margin-left:0} #shop .shDot{width:10px;height:10px} #shop #shopI{display:none} #shop .biG{gap:10px 0} #shopC small{display:none} }`;
const min = s => { s = s.trim().toLowerCase(); if (/^(vetroresina|pneumatiche) · /.test(s)) return s.split(" · ")[1].replace(/(^| )[a-z]/g, q => q.toUpperCase()); return (s.charAt(0).toUpperCase() + s.slice(1)).replace(/xsr/i, "XSR").replace(/mt 530/i, "MT 530"); };

export function negozio({ $, map, schei, pesci }){
  const box = $("#shop"), B = $("#shopB"), T = $("#shopTabs"); if (!box) return;
  const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
  const bg = document.createElement("canvas"); bg.id = "shopBg"; box.prepend(bg);
  const ic = document.createElement("span"); ic.id = "shopI"; $("#shopT").before(ic);
  const riga = document.createElement("b"); $("#shopT").before(riga); const tt = document.createElement("span"); tt.id = "shopT"; $("#shopT").remove(); riga.append(ic, tt);
  const C = document.createElement("div"); C.id = "shopC"; $("#shopX").before(C);
  const soldi = () => { C.innerHTML = ICO.scheo + "<span></span><small>SCHEI</small>"; C.children[1].textContent = schei().toLocaleString("it-IT", { useGrouping: "always" }); };
  const scelti = {}; let ob = null;
  function rigaVeste(r, tit, tab){
    if (r.dataset.v) return; r.dataset.v = 1; const N = r.querySelector(".shN"); if (!N) return; const nome = N.querySelector("b"), sm = N.querySelector("small"), t = nome ? nome.textContent : "", tx = sm ? sm.textContent : "";
    // icona (per i pesci la foto, per le barche il colore dello scafo e dei sedili)
    const casella = r.closest(".shMine"), f = pesci(t); let k = (REGOLE.find(q => q[0].test(t)) || [])[1]; const col = N.querySelector(".shCol i:not([data-c])");
    if (!k){ if (/scafo|× .* m · |cofano|elite|^selva .*\d/i.test(t + " " + tx) && !/^\d+ CV/.test(tx)) k = "barca"; else if (/\bCV\b/.test(tx)) k = "motore"; else if (/barca|cofan/i.test(tab)) k = "barca"; else if (casella) k = "casa"; }
    if (t && !casella || f){ const e = document.createElement("div"); e.className = "shT"; if (f){ const i = new Image(); i.src = f; i.alt = ""; i.loading = "lazy"; e.append(i); } else e.innerHTML = ICO[k] || ICO.borsa;
      if (col){ const d = document.createElement("span"), c = col.style.borderColor; d.className = "shDot"; d.style.background = c; e.style.color = `color-mix(in srgb, ${c} 62%, white)`; col.parentNode.remove(); r.prepend(d, e); } else r.prepend(e); }
    // dati: quelli con un'iconcina restano separati, gli altri si uniscono nella descrizione
    if (sm){ const L = sm.innerHTML.split(" · ").filter(Boolean), des = [], dati = []; const sp = r.querySelector(".shSp"); if (sp){ [...sp.children].forEach(x => L.push(x.innerHTML)); sp.remove(); }
      for (const x of L){ const pul = x.replace(/<[^>]*>/g, ""), d = DATI.find(q => q[0].test(pul)); if (d && pul.length < 46){ let y = x.replace(/ ore motore/, " ore").replace(/^max/, "Max"); if (/^[\d.]+ (CV|×)/.test(y)) y = y.replace(/(\d)\.(\d)/g, "$1,$2"); dati.push(`<span>${ICO[d[1]]}<i style="font-style:normal">${y}</i></span>`); } else des.push(x); }
      sm.innerHTML = (des.length ? `<span><i style="font-style:normal">${des.join(" · ").replace(/^[a-zà-ù]/, q => q.toUpperCase())}</i></span>` : "") + dati.join(""); if (!sm.innerHTML) sm.remove(); }
    r.querySelectorAll(".shBuy").forEach(b => { const s = b.textContent; if (/venduta|ce l'hai|^piena$|è qui/i.test(s)){ b.classList.add("fin"); if (/venduta/i.test(s)) r.classList.add("via"); } else if (/\d|paga|affitta|trasloca|^compra/i.test(s)) b.classList.add("oro"); b.textContent = s.replace(/\b(\d{4,})\b/g, n => (+n).toLocaleString("it-IT", { useGrouping: "always" })); });
  }
  // titoletti: con tre gruppi o più diventano filtri in alto
  function gruppi(tit, tab){ const H = [...B.children].filter(x => x.classList.contains("shH")); H.forEach(h => { h.textContent = min(h.textContent); }); if (H.length < 3) return;
    const G = [], pre = []; let c = null; [...B.children].forEach(x => { if (H.includes(x)){ c = { n: x.textContent, L: [] }; G.push(c); x.style.display = "none"; } else if (c) c.L.push(x); else pre.push(x); });
    const rp = pre.filter(x => x.classList.contains("shRow")); if (rp.length) G.unshift({ n: "Case", L: rp });
    const key = tit + "|" + tab, base = n => n.replace(/ \(\d+\)$/, ""); let sel = G.find(g => base(g.n) === scelti[key]) || G.find(g => /barche/i.test(g.n)) || G[0];
    const F = document.createElement("div"); F.className = "shF"; const vedi = () => { G.forEach(g => g.L.forEach(x => { x.style.display = g === sel ? "" : "none"; })); [...F.children].forEach((b, i) => b.classList.toggle("on", G[i] === sel)); };
    G.forEach(g => { const b = document.createElement("button"); b.textContent = g.n.replace(/ \((\d+)\)$/, " $1"); b.onclick = () => { sel = g; scelti[key] = base(g.n); vedi(); B.scrollTop = 0; ob.takeRecords(); }; F.append(b); });
    const old = B._fx || 0; B.prepend(F); vedi(); F.scrollLeft = old; const on = F.querySelector(".on"); if (on && (on.offsetLeft < F.scrollLeft || on.offsetLeft + on.offsetWidth > F.scrollLeft + F.clientWidth)) F.scrollLeft = on.offsetLeft - 20; F.onscroll = () => { B._fx = F.scrollLeft; }; }
  function veste(){ const tit = tt.textContent, on = T.querySelector(".on"), tab = on ? on.textContent : ""; soldi(); ic.innerHTML = ICO[(TITOLI.find(q => q[0].test(tit)) || [])[1]] || (/€/.test($("#shopS").textContent) ? ICO.pompa : ICO.barca);
    B.querySelectorAll(".shRow").forEach(r => rigaVeste(r, tit, tab)); if (!B.querySelector(".shF")) gruppi(tit, tab); ob.takeRecords(); }
  // un fotogramma del gioco, piccolo, preso subito dopo il disegno (dopo, la tela della scheda grafica è già vuota)
  function foto(){ box.classList.remove("foto"); try{ map.once("render", () => { try{ const c = map.getCanvas(), w = 200, h = Math.max(1, Math.round(w * c.height / c.width)); bg.width = w; bg.height = h; bg.getContext("2d").drawImage(c, 0, 0, w, h); box.classList.add("foto"); }catch(e){} }); map.triggerRepaint(); }catch(e){} }
  let aperto = false, tito = "";
  ob = new MutationObserver(() => veste()); ob.observe(B, { childList: true }); ob.observe(T, { childList: true }); ob.observe(tt, { childList: true });
  new MutationObserver(() => { const a = box.style.display === "flex"; if (a && !aperto){ foto(); B.scrollTop = 0; veste(); } aperto = a; }).observe(box, { attributes: true, attributeFilter: ["style"] });
  T.addEventListener("click", () => { B.scrollTop = 0; });
}
