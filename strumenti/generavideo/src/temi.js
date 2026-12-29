/* ---------- i temi della prima fase: aperture e spiegazioni che si combinano tra loro ---------- */
// @nome | mondo | parole chiave, poi 6 aperture (A testo | scena) e 6 spiegazioni (S testo | scena): ogni apertura deve stare bene con ogni spiegazione
const TEMI_T = String.raw`@Quanta acqua hai sotto|b|ecoscandaglio profondità acqua sotto fondale secca secche sonar basso incaglio
A Sai quanta acqua hai sotto la barca, adesso?|fondale {}
A Motore giù, marea bassa, e la secca non si vede.|fondale {}
A Hai presente il motore che tocca il fondo? Ecco, meglio di no.|fondale {"m":"assetto"}
A Prima di tagliare per la laguna, guarda quanta acqua c'è.|app mappal
A Stesso canale: la mattina ci passi, la sera ti incagli.|fondale {}
A Basta tirare a indovinare dove sono le secche.|app secca
S clickVenice mette insieme fondale, marea e misure della tua barca. E ti dà un numero solo.|app eco
S Su clickVenice le zone basse sono colorate, con la marea di questo momento.|app secca
S Quando l'acqua sta per finire, clickVenice ti avvisa e il telefono vibra.|fondale {}
S clickVenice disegna il fondale mentre navighi: vedi se sale o se scende.|fondale {}
S Tieni premuto sull'acqua, e clickVenice ti dice quant'è profondo in quel punto.|fondale {"m":"fermo"}
S Motore giù o motore alzato: clickVenice rifà il conto dell'acqua che ti resta.|fondale {"m":"assetto"}
@Previsioni della marea|b|marea previsione acqua alta massima minima sale scende domani
A A che ora conviene uscire, con la marea di oggi?|citta {"chi":"tel","b":"Sale o scende?"}
A Esci con l'acqua alta, torni con l'acqua bassa.|marea {}
A Con questa marea, sotto quel ponte ci passi?|ponte {}
A Prima di mollare gli ormeggi, guarda la marea.|app mappal
A A Venezia l'acqua sale e scende tutti i giorni.|marea {}
A La marea si guarda prima. Dopo è tardi.|ponte {}
S clickVenice ti mostra le prossime ventiquattro ore, in una curva sola.|app mareag
S clickVenice ti dà ora e altezza di ogni massima e di ogni minima.|app mareamm
S clickVenice ti dice quanto è alta la marea adesso, col dato di Punta della Salute.|app marea
S Una freccia su clickVenice, e sai subito se la marea sale o scende.|app marea
S clickVenice usa la marea per dirti quanto spazio resta sotto il ponte.|ponte {}
S Se vedi una marea diversa, la scrivi tu. E clickVenice rifà tutti i conti.|marea {}
@Correnti in laguna|b|corrente correnti marea acqua forte tira
A Perché vai piano, se il motore spinge come sempre?|rotta {}
A La corrente non si vede. Ma la barca la sente.|correnti {}
A Due canali vicini, e la corrente cambia.|correnti {}
A Prima di uscire, guarda da che parte tira l'acqua.|app mappal
A In laguna l'acqua non sta mai ferma.|correnti {}
A Con la corrente o contro? Cambia tutto.|rotta {"m":"alt"}
S clickVenice simula le correnti di marea su tutta la laguna, e le vedi muoversi.|correnti {}
S Dove l'acqua tira di più, clickVenice te lo colora sulla mappa.|app correnti
S Su clickVenice scegli l'ora: adesso, oppure tra una, due o tre ore.|app correntio
S Apri clickVenice, accendi le correnti, e decidi da dove passare.|app correnti
S clickVenice calcola le correnti insieme alla marea: cambia lei, cambia la mappa.|correnti {}
S Con clickVenice guardi anche le prossime ore, e parti al momento giusto.|app correntio
@Battelli in diretta|c|battello battelli vaporetto actv ritardo orari fermata diretta linea
A Il battello arriva, o no?|citta {"chi":"tel","b":"Arriva o no?"}
A Dieci minuti fermo al pontile, e non sai niente.|citta {"chi":"tel","b":"Ma dov'è?"}
A Corri, corri, corri. E il battello era in ritardo.|citta {"chi":"passa","b":"Lo perdo!"}
A Prima di correre alla fermata, guarda dov'è il battello.|rotta {"battello":1,"t1":"Linea 2","t2":"in arrivo"}
A A Venezia l'autobus è una barca.|rotta {"battello":1,"t1":"Linea 1","t2":"in arrivo"}
A Smetti di aspettare al freddo.|citta {"chi":"tel","b":"Quanto manca?"}
S Su clickVenice vedi i battelli muoversi sulla mappa, in diretta.|rotta {"battello":1,"t1":"Linea 1","t2":"in arrivo"}
S clickVenice ti fa vedere il ritardo, prima che tu esca di casa.|tabellone {"r":[["Battello","Linea 1","Rialto","+4 min"],["Battello","Linea 2","Zattere","puntuale"],["Battello","Linea 4.1","Murano","+7 min"],["Battello","Linea 5.1","Lido","puntuale"]],"t":"BATTELLI"}
S Tocca la fermata: clickVenice ti dà le prossime partenze.|app fermata
S Tocca un battello, e la mappa di clickVenice lo segue per te.|rotta {"battello":1,"segui":1,"t1":"Segui la Linea 1","t2":"la mappa lo accompagna"}
S clickVenice ti mostra tutte le fermate che mancano, con gli orari.|telefono {"t":"Linea 1","b":0,"r":[["Ferrovia","10:12"],["San Marcuola","10:18"],["Ca' d'Oro","10:23"],["Rialto","10:27"],["San Marco","10:41"]]}
S clickVenice unisce battello e strada a piedi. Un viaggio solo, spiegato bene.|telefono {"t":"Il tuo viaggio","r":[["A piedi","4 minuti alla fermata"],["Linea 1","parte tra 6 minuti"],["Scendi a Rialto","dopo 5 fermate"],["A piedi","2 minuti, sei arrivato"]]}
@Navigatore intelligente|b|navigatore navigare percorso strada rotta gps canale sensi unici intelligente
A Il navigatore della macchina, in canale, non serve a niente.|auto {"m":"ponte"}
A Contromano in un rio, con la barca. Succede.|rotta {"m":"sensi"}
A Devi attraversare Venezia in barca. Da dove passi?|app mappa
A Prima volta in barca a Venezia? Non partire senza guardare questo.|app mappal
A A Venezia anche i canali hanno il senso unico.|rotta {"m":"sensi"}
A Due canali davanti a te. Destra o sinistra?|citta {"chi":"tel","b":"E adesso?"}
S clickVenice ti porta canale per canale, fino a destinazione.|app nav
S clickVenice conosce sensi unici e rii vietati al motore, e sceglie la strada giusta.|rotta {"m":"vietati"}
S clickVenice guarda le misure della tua barca, e ti fa passare dove ci stai.|rotta {"m":"largo"}
S Sbagli canale? clickVenice trova subito una strada nuova.|rotta {"m":"ricalcolo"}
S Quando ci sono più strade, clickVenice te le mostra tutte. E scegli tu.|rotta {"m":"alt"}
S clickVenice trova la riva più vicina, e poi ti accompagna a piedi.|rotta {"m":"riva"}
@Venezia in 3D|c|3d tre dimensioni mappa mappe monumenti ponti palazzi rialto san marco
A Venezia così non l'hai mai vista.|mon {"k":["smarco"]}
A No, questa non è una foto.|mon {"k":["rialto"]}
A Una mappa piatta, a Venezia, ti fa perdere.|app mappa
A Lo riconosci, questo ponte?|mon {"k":["rialto2"]}
A Cupole, statue, gradini. Su una mappa.|mon {"k":["smarco2"]}
A La città più bella del mondo meritava una mappa così.|mon {"k":["foscari"]}
S Su clickVenice trovi Rialto, San Marco e tanti altri luoghi in tre dimensioni.|mon {"k":["rialto","smarco"]}
S Giri la mappa col dito, ti avvicini, e capisci subito dove sei. È clickVenice.|mon {"k":["smarco2","smarco"]}
S Chiese, palazzi, ponti: su clickVenice sono rifatti in tre dimensioni.|mon {"k":["gesuiti","foscari","rialto2"]}
S clickVenice ha ricostruito i monumenti partendo da foto e mappe vere.|mon {"k":["foscari","gesuiti"]}
S Dal ponte di Rialto allo squero delle gondole: con clickVenice li vedi in tre dimensioni.|mon {"k":["rialto","squero"]}
S Sulla stessa mappa di clickVenice hai anche battelli, velox e benzinai.|app impost
@Benzinai e prezzi|b|benzina benzinaio benzinai distributore gasolio prezzo prezzi carburante pieno costa
A Sei in riserva, in mezzo alla laguna?|benzina {}
A Quanto costa oggi la benzina, in laguna?|benzina {}
A Arrivi al distributore, e scopri che l'altro costava meno.|benzina {"m":"mio"}
A Prima di uscire, guarda dove fare il pieno.|app mappal
A A Venezia il benzinaio ha il pontile.|benzina {}
A Il pieno, fallo dove ti conviene.|benzina {"m":"mio"}
S clickVenice ti mostra i distributori sull'acqua, con i prezzi del Ministero.|app benz
S clickVenice sa se vai a benzina o a gasolio, e ti fa vedere il prezzo che ti serve.|app benzs
S Su clickVenice confronti i prezzi direttamente sulla mappa.|app benz
S Tocchi un distributore, e clickVenice ti porta lì, canale per canale.|rotta {"v":"il distributore"}
S I prezzi si aggiornano ogni giorno. Su clickVenice li guardi prima di partire.|app benzs
S Manca un distributore? Lo segnali su clickVenice in un momento.|app segnala`;
const TEMIV = [], COMB = {}; let CUR = {};
const leggiS = s => { const i = s.indexOf(" "), k = s.slice(0, i), v = s.slice(i + 1); return k === "app" ? { sc: "app", a: { k: v } } : { sc: k, a: JSON.parse(v) }; };
TEMI_T.split("\n").forEach(r => { if (r[0] === "@"){ const a = r.slice(1).split("|"), n = 801 + TEMIV.length; TEMIV.push({ n, tema: 1, t: a[0], m: a[1], k: a[2], g: -1, A: [], S: [], get v(){ return CUR[this.n] || [0, 0]; }, get h(){ return this.A[this.v[0]].x; }, get s1(){ return this.A[this.v[0]].s; }, get d(){ return this.S[this.v[1]].x; }, get s2(){ return this.S[this.v[1]].s; } }); return; } const T = TEMIV[TEMIV.length - 1], i = r.lastIndexOf("|", r.search(/\|(app |[a-z]+ \{)/)); T[r[0]].push({ x: r.slice(2, i), s: leggiS(r.slice(i + 1)) }); });
const FINI = ["Provalo. clickVenice è gratis.", "Cercalo: clickvenice punto com.", "clickVenice. La laguna in tasca.", "Mettilo sulla schermata Home, e parti.", "La prossima volta, apri clickVenice.", "Mandalo a un amico a cui serve.", "Si apre dal telefono, senza passare dallo store.", "clickVenice, per chi Venezia la vive davvero."];
const kH = f => f.n + "h" + (f.tema && f.v[0] ? f.v[0] : ""), kD = f => f.n + "d" + (f.tema && f.v[1] ? f.v[1] : ""), kF = P => "fineclickvenice" + (P.fin || "");
const COMBI = 6 * 6 * FINI.length;
/* monumenti dell'app, fotografati dai modelli 3D veri */
SCENE.mon = { n: "Monumenti in 3D", imm: A => (A.k || ["rialto"]).map(k => "m3_" + k), f(g, h, p, t, C, A){ const w = 900, L = A.k || ["rialto"], n = L.length, q = cl(p, 0, .9999) * n, i = Math.floor(q), u = q - i; const uno = (k, u, al, j) => { const I = SCH["m3_" + k] && SCH["m3_" + k].img; if (!I) return; const z = 1.06 + .2 * u, s = Math.max(w, h) * z, dx = (j % 2 ? -1 : 1) * (u - .5) * (s - w) * .5; g.globalAlpha = al; g.drawImage(I, (w - s) / 2 + dx, (h - s) / 2, s, s); g.globalAlpha = 1; }; g.fillStyle = "#4f9fd0"; g.fillRect(0, 0, w, h); uno(L[i], u, 1, i); if (u > .86 && i < n - 1) uno(L[i + 1], 0, (u - .86) / .14, i + 1); } };
