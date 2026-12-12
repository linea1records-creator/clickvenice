// Officina della mia barca: tabelle e calcoli dell'impianto elettrico, condivisi da app.js e manutenzione.html
/* ================= OFFICINA DELLA MIA BARCA · impianto elettrico 12/24 V =================
   Calcolatore del cavo secondo ABYC E-11: sezione = la più grande tra quella per la portata (Table IV, isolamento 105 °C,
   ridotta in sala motore e nei fasci) e quella per la caduta di tensione (3% circuiti critici, 10% gli altri), lunghezza di
   andata e ritorno. Fusibile: almeno 125% della corrente, al massimo 150% della portata del cavo, entro 175 mm dalla batteria
   (1 m se il cavo è in guaina). Le correnti tipiche degli apparecchi sono indicative: vince l'etichetta o il manuale. */
const OFC_RHO = 0.0179;   // Ω·mm²/m del rame (la costante 10,75 di ABYC in unità metriche)
const OFC_AMP = [[0.82, 20], [1.31, 25], [2.08, 35], [3.31, 45], [5.26, 60], [8.39, 80], [13.3, 120], [21.2, 160], [26.6, 180], [33.6, 210], [42.4, 245], [53.5, 285], [67.7, 330], [85.2, 385], [107, 445]];
const OFC_AWG = [["18", 0.82], ["16", 1.31], ["14", 2.08], ["12", 3.31], ["10", 5.26], ["8", 8.39], ["6", 13.3], ["4", 21.2], ["3", 26.6], ["2", 33.6], ["1", 42.4], ["1/0", 53.5], ["2/0", 67.7], ["3/0", 85.2], ["4/0", 107]];
const OFC_MM = [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120];   // sezioni che si trovano in Italia (sotto 1,5 mm² ABYC non va: minimo AWG 16 = 1,31 mm²)
const OFC_FUSE = [1, 2, 3, 5, 7.5, 10, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 500];
const OFC_BUND = [["1-2", "1 o 2", 1], ["3", "3", 0.7], ["4-6", "da 4 a 6", 0.6], ["7-24", "da 7 a 24", 0.5], ["25+", "25 o più", 0.4]];
// ampere ammessi per una sezione in mm² (tra i valori della tabella, in scala logaritmica)
function ofcAmp(mm){ const T = OFC_AMP; if (mm <= T[0][0]) return T[0][1] * mm / T[0][0];
  for (let i = 1; i < T.length; i++) if (mm <= T[i][0]){ const [a, x] = T[i - 1], [b, y] = T[i]; return x * Math.pow(y / x, Math.log(mm / a) / Math.log(b / a)); }
  const [a, x] = T[T.length - 2], [b, y] = T[T.length - 1]; return y * Math.pow(y / x, Math.log(mm / b) / Math.log(b / a)); }
function ofcAwg(mm){ let best = OFC_AWG[0], d = 1e9; OFC_AWG.forEach(r => { const x = Math.abs(Math.log(r[1] / mm)); if (x < d){ d = x; best = r; } }); return best[0]; }
/* apparecchi: q = come si inserisce il carico (w = watt, a = ampere), d = valore tipico a 12 V, crit = circuito critico (3%) */
const OFC_DEV = {
  amp:    { e: "🔊", n: "Amplificatore", q: "w", d: 600, crit: true, lab: "Watt RMS totali (tutti i canali)",
    tips: ["Positivo diretto dalla batteria (o dal sezionatore) con il suo fusibile vicino alla batteria: non dal quadro delle luci.", "Negativo della stessa sezione del positivo, sul negativo comune o sulla batteria: mai sul motore o su parti metalliche.", "Cavo audio (RCA) lontano dai cavi di potenza, sull'altro lato della barca se puoi: evita il ronzio.", "Il fusibile sull'amplificatore non basta: protegge l'amplificatore, non il cavo."] },
  sentina:{ e: "💧", n: "Pompa di sentina", q: "a", d: 6, crit: true, lab: "Ampere (sull'etichetta: piccola ~3 A, media ~6 A, grande ~10 A)",
    tips: ["Il galleggiante va alimentato direttamente dalla batteria, sempre acceso anche con lo staccabatterie aperto, con il suo fusibile.", "Interruttore a tre posizioni sul quadro (auto / spento / manuale) e una spia che dice quando gira.", "Giunte sopra il livello dell'acqua di sentina, con guaina termorestringente con colla: in sentina i contatti si mangiano in un anno.", "Prova il galleggiante ogni mese alzandolo a mano."] },
  nav:    { e: "🚦", n: "Luci di navigazione", q: "w", d: 10, crit: true, lab: "Watt totali delle luci accese insieme",
    tips: ["Sono un circuito di sicurezza: caduta massima 3%, una luce che arriva con poca tensione si vede meno.", "Con le luci LED la corrente è piccola: la sezione la decide quasi sempre il minimo di 1,5 mm².", "Connettori della fanaleria di prua stagni e ingrassati: è il punto che si guasta di più."] },
  luci:   { e: "💡", n: "Luci di coperta / cabina", q: "w", d: 20, crit: false, lab: "Watt totali delle luci",
    tips: ["Circuito non critico: caduta fino al 10%. Se sono LED dimmerabili, meglio tenerla bassa lo stesso o sfarfallano.", "Più luci in parallelo: somma i watt e usa un solo fusibile per tutta la linea."] },
  faro:   { e: "🔦", n: "Faro di profondità / da coperta", q: "w", d: 50, crit: false, lab: "Watt del faro",
    tips: ["Se è alogeno consuma molto più di un LED che fa la stessa luce: valuta il cambio.", "Interruttore con spia: è facile dimenticarlo acceso."] },
  frigo:  { e: "🧊", n: "Frigo a compressore", q: "a", d: 5, crit: true, lab: "Ampere (spesso 3–6 A)",
    tips: ["I compressori si fermano se la tensione scende: chi li costruisce chiede cavi grossi, segui la tabella del manuale se è più severa.", "Linea dedicata dalla batteria di servizio, non insieme ad altre utenze."] },
  salpa:  { e: "⚓", n: "Salpancora / verricello", q: "a", d: 80, crit: false, lab: "Ampere massimi dal manuale (es. 700 W ≈ 80 A a 12 V)",
    tips: ["Il costruttore indica il magnetotermico o il fusibile giusto per il motore: usa quello, non uno più grande.", "Comando con il teleruttore (relè) vicino al salpancora: i pulsanti portano solo la corrente del relè.", "Si usa a motore acceso: la batteria si ricarica intanto e la tensione regge meglio."] },
  tromba: { e: "📯", n: "Tromba elettrica", q: "a", d: 12, crit: true, lab: "Ampere (spesso 8–15 A)",
    tips: ["Segnale di sicurezza: caduta al 3%, con poca tensione il suono si abbassa.", "Pulsante con relè se la tromba assorbe più di 10 A."] },
  vhf:    { e: "📻", n: "VHF fisso", q: "a", d: 6, crit: true, lab: "Ampere in trasmissione (25 W ≈ 5–6 A)",
    tips: ["Si calcola sulla corrente in trasmissione, non in ascolto.", "Il cavo d'antenna è un'altra cosa: non va mai nel fascio dei cavi di potenza."] },
  plotter:{ e: "🗺️", n: "Plotter / ecoscandaglio", q: "a", d: 2, crit: true, lab: "Ampere (spesso 1–3 A)",
    tips: ["Elettronica: caduta al 3%, con la tensione bassa si spegne all'avviamento del motore.", "Alimentalo dalla batteria di servizio, non da quella del motore."] },
  usb:    { e: "🔌", n: "Prese USB / 12 V", q: "a", d: 10, crit: false, lab: "Ampere massimi delle prese",
    tips: ["Le prese da accendisigari prendono umidità: in coperta usa quelle con il tappo stagno.", "Un fusibile per ogni linea di prese."] },
  inv:    { e: "🔋", n: "Inverter 12/24 → 230 V", q: "w", d: 1000, crit: true, lab: "Watt dell'inverter (potenza continua)",
    tips: ["Corrente = watt / tensione / rendimento (~90%): un 1000 W a 12 V tira quasi 100 A.", "Cavi più corti possibile: mettilo vicino alla batteria e porta il 230 V lontano.", "Il lato 230 V ha regole sue (salvavita, messa a terra): falla controllare a un elettricista."] },
  acqua:  { e: "🚿", n: "Pompa acqua dolce (autoclave)", q: "a", d: 7, crit: false, lab: "Ampere (spesso 5–8 A)",
    tips: ["Se parte e si ferma da sola a rubinetti chiusi c'è una perdita o aria nel circuito."] },
  blower: { e: "🌬️", n: "Aspiratore vano motore", q: "a", d: 4, crit: true, lab: "Ampere (spesso 2–5 A)",
    tips: ["Con motori a benzina entrobordo va acceso qualche minuto prima dell'avviamento: è un circuito di sicurezza."] },
  flaps:  { e: "🛞", n: "Flaps / correttori d'assetto", q: "a", d: 10, crit: false, lab: "Ampere della pompa dei flaps",
    tips: ["La centralina va protetta con il fusibile indicato dal costruttore."] },
  altro:  { e: "⚙️", n: "Altro apparecchio", q: "w", d: 60, crit: false, lab: "Watt (o passa ad ampere)",
    tips: [] } };
function ofcFuseType(f){ return f <= 30 ? "fusibile a lama (tipo ATO) in un portafusibili stagno, o su una scatola fusibili" : f <= 80 ? "fusibile MIDI o MAXI in un portafusibili stagno" : f <= 300 ? "fusibile MRBF sul morsetto della batteria, o ANL in un portafusibili" : "fusibile ANL o Classe T (per batterie al litio)"; }
function ofcLug(mm){ return mm <= 2.5 ? "capicorda preisolati (rossi fino a 1,5 mm², blu fino a 2,5 mm²) con pinza a cricchetto" : mm <= 6 ? "capicorda preisolati gialli (4–6 mm²) o capicorda in rame stagnato" : "capicorda tubolari in rame stagnato da " + String(mm).replace(".", ",") + " mm², crimpati con la pressa (non con la pinza) e coperti con guaina termorestringente con colla"; }
const ofcN = (x, d = 1) => String(Math.round(x * Math.pow(10, d)) / Math.pow(10, d)).replace(".", ",");

function ofcCalc(o){
  const D = OFC_DEV[o.dev], V = o.V, eff = o.dev === "amp" ? (o.cls === "ab" ? 0.55 : 0.85) : o.dev === "inv" ? 0.9 : 1;
  const I = o.unit === "a" ? +o.val : +o.val / V / eff;
  const crit = o.crit === null ? D.crit : o.crit, pct = crit ? 3 : 10, dVmax = V * pct / 100, L2 = Math.max(0.1, +o.len) * 2;
  const k = (o.eng ? 0.85 : 1) * (OFC_BUND.find(b => b[0] === o.bund) || OFC_BUND[0])[2];
  const fuseMin = I * 1.25, rows = OFC_MM.map(mm => { const amp = ofcAmp(mm) * k, drop = OFC_RHO * L2 * I / mm, dp = drop / V * 100;
    return { mm, amp, drop, dp, okA: amp >= I, okV: dp <= pct, okF: amp * 1.5 >= fuseMin }; });
  const pick = rows.find(r => r.okA && r.okV && r.okF) || null;
  const byA = rows.find(r => r.okA && r.okF), byV = rows.find(r => r.okV);
  let fuse = null; if (pick){ fuse = OFC_FUSE.find(f => f >= fuseMin && f <= pick.amp * 1.5) || OFC_FUSE.find(f => f >= fuseMin); }
  const why = !pick ? "" : byA && byV && byA.mm >= byV.mm ? "la portata (quanta corrente regge senza scaldarsi)" : "la caduta di tensione (" + pct + "% sulla lunghezza)";
  return { D, I, crit, pct, L2, k, rows, pick, fuse, why };
}
