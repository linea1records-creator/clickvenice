// mondo: b barca, c città, l lavoro, g gioco. Righe: n | titolo | mondo | frase d'inizio | scena | spiegazione | scena | parole chiave
const FUNZ_T = String.raw`#Rotte
1|Rotta in barca|b|Devi andare in barca dall'altra parte di Venezia?|rotta {}|clickVenice ti porta canale per canale, fino a destinazione.|app nav|navigatore navigare percorso strada tragitto canale mappa gps
2|Rotta a piedi|c|Ti perdi tra le calli?|citta {"chi":"tel","b":"E adesso dove vado?"}|Scrivi dove vuoi andare: clickVenice ti guida per calli e ponti.|piedi {}|camminare calli ponti perdersi strada
3|Rotta con ACTV|c|Vaporetto, e poi? Quanto devi camminare?|citta {"chi":"tel","b":"Quale prendo?"}|clickVenice mette insieme orari, fermate e pezzi a piedi. Un viaggio solo, spiegato bene.|telefono {"t":"Il tuo viaggio","r":[["A piedi","4 minuti alla fermata"],["Linea 1","parte tra 6 minuti"],["Scendi a Rialto","dopo 5 fermate"],["A piedi","2 minuti, sei arrivato"]]}|vaporetto battello mezzi pubblici viaggio
4|Rotta in taxi acqueo|c|Quanto ci mette il taxi?|taxi {}|Lo sai prima di partire: strada, tempo e stima del prezzo.|app plantx|taxi tempo prezzo
5|Percorso in auto|c|Devi andare in macchina in terraferma?|auto {"m":"ponte"}|clickVenice ti dice quanto ci metti, anche in taxi.|laguna {"p":["Piazzale Roma","Mestre"],"auto":1}|macchina auto mestre terraferma guidare
6|Confronto dei mezzi|c|A piedi, in barca o in vaporetto?|citta {"chi":"tel","b":"Come faccio prima?"}|clickVenice ti mette tutti i tempi vicini. Scegli tu.|app plan|tempi confronto piedi barca vaporetto taxi
7|Strade alternative|b|C'è una strada migliore?|rotta {"m":"alt"}|Quando ci sono strade davvero diverse, clickVenice te le mostra tutte. E decidi tu.|rotta {"m":"alt"}|alternative scelta percorso strade
8|Sensi unici|b|A Venezia anche i canali hanno il senso unico.|rotta {"m":"sensi"}|clickVenice li conosce, e ti fa passare dalla parte giusta.|rotta {"m":"sensi"}|senso unico contromano canali
9|Rii vietati ai motori|b|In certi rii il motore non può entrare.|rotta {"m":"vietati"}|clickVenice lo sa, e ti porta da un'altra parte.|rotta {"m":"vietati"}|divieto vietato motore rio multa
10|ZTL e residenti|b|Sei residente? La tua strada cambia.|rotta {"m":"ztl"}|Lo dici una volta sola a clickVenice, e il percorso segue i tuoi permessi.|rotta {"m":"ztl"}|ztl residente permesso traffico limitato
11|Canal Grande a orari|b|In Canal Grande non si passa sempre.|rotta {"m":"ore"}|clickVenice guarda l'ora, e sceglie la strada adatta.|rotta {"m":"ore"}|canal grande orario fascia
12|Larghezza e scafo|b|La tua barca ci passa, in quel rio?|barca {"l":["Lunghezza","Larghezza","Altezza","Pescaggio"]}|clickVenice usa le misure vere della tua barca, e sceglie dove farti passare.|rotta {"m":"largo"}|larghezza misure scafo barca larga
13|Occhio alle secche|b|Marea bassa, e la secca è lì sotto.|fondale {}|clickVenice tiene conto dei fondali quando calcola la strada.|app secca|secca secche basso fondale incagliare
14|Passaggi chiusi|b|Canale chiuso per lavori?|rotta {"m":"chiuso"}|Se qualcuno lo segnala, clickVenice ti fa passare da un'altra parte.|rotta {"m":"chiuso"}|chiuso lavori passaggio canale
15|Rive per la sosta|b|Dove lasci la barca quando arrivi?|citta {"chi":"tel","b":"Dove ormeggio?"}|clickVenice conosce novantadue rive pubbliche, e ti porta alla più vicina.|rotta {"m":"riva"}|riva sosta ormeggio parcheggio barca attracco
16|Ultimo tratto a piedi|b|Sei arrivato in barca. E adesso?|rotta {"m":"riva"}|clickVenice ti accompagna anche a piedi, dalla riva fino alla porta.|piedi {}|piedi riva porta ultimo
17|Ricalcolo|b|Hai sbagliato canale? Capita.|rotta {"m":"ricalcolo"}|clickVenice trova subito una strada nuova, senza fermarti.|rotta {"m":"ricalcolo"}|sbagliato ricalcola nuova strada
18|Arrivo aggiornato|b|A che ora arrivi?|rotta {}|clickVenice ti dice minuti, distanza e ora di arrivo. E si aggiorna mentre vai.|app navbasso|arrivo ora minuti distanza tempo
19|Schema delle tappe|c|Barca, vaporetto, calli. Troppe cose da ricordare?|citta {"chi":"trolley","b":"E poi?"}|Con un tocco vedi tutto il viaggio, tappa per tappa.|telefono {"t":"Le tue tappe","r":[["Parti da casa","9:10"],["Cammina 5 minuti","fino alla fermata"],["Sali sul battello","9:18"],["Scendi a San Marco","9:41"]]}|tappe viaggio schema
20|Prima persona|b|La mappa dall'alto ti confonde?|rotta {}|Tocca un tasto, e la mappa si muove con te. Come se guardassi dalla barca.|app nav|prima persona visuale 3d davanti
21|Tragitti imparati|b|Le strade migliori? Le conosce chi va in barca ogni giorno.|rotta {"m":"impara"}|clickVenice impara dai tragitti veri delle barche, e te li propone.|rotta {"m":"impara"}|impara tragitti barche vere
22|Insegna un tragitto|b|Conosci una strada migliore?|rotta {"m":"rec"}|Falla una volta con clickVenice acceso: lui la registra e la impara.|rotta {"m":"rec"}|registra insegna tragitto strada
#Ponti e velocità
23|Ci passo sotto?|b|Ci passi, sotto quel ponte?|ponte {}|clickVenice calcola lo spazio che resta con la marea di adesso. Lo sai prima di provarci.|ponte {}|ponte alto altezza passare sotto marea
24|Avviso ponte basso|b|Ponte basso davanti a te.|ponte {}|clickVenice ti avvisa prima che ci arrivi, così hai il tempo di fermarti.|ponte {}|avviso ponte basso allarme
25|Tettuccio abbattibile|b|Col tettuccio su non ci passi. E se lo abbassi?|ponte {"m":"tetto"}|clickVenice ricorda due altezze per la stessa barca, e rifà il conto.|ponte {"m":"tetto"}|tettuccio capottina abbattibile altezza
26|Velocità GPS|b|Quanto stai andando?|velox {"m":"vel"}|clickVenice ti mostra la velocità in chilometri orari e in nodi.|app dash|velocità nodi chilometri tachimetro
27|Velocità massima|b|Quanto fa davvero la tua barca?|velox {"m":"vel","x":1}|clickVenice segna la velocità più alta della tua uscita.|app dashmax|massima record velocità
28|Limite del canale|b|Che limite c'è in questo canale?|velox {"m":"lim"}|Lo vedi sempre sullo schermo. Se lo superi, te ne accorgi subito.|velox {"m":"lim"}|limite velocità canale multa
29|Velox sulla mappa|b|Sai dove sono i velox in laguna?|velox {}|Su clickVenice li vedi tutti sulla mappa, uno per uno.|app velox|autovelox antivelox velox multa telecamera controllo
30|Media della tratta|b|I velox di Venezia controllano la velocità media.|velox {}|clickVenice la calcola mentre navighi, così sai se devi rallentare.|velox {}|media tratta velox autovelox antivelox
31|Velox in catena|b|Un velox, poi un altro, poi un altro ancora.|app velox|clickVenice segue tutta la catena, e ti dice la media giusta.|velox {}|catena velox tratte autovelox antivelox
32|Bussola|b|Dov'è il nord?|bussola {}|clickVenice ti fa da bussola, col telefono o col GPS.|app bussola|bussola nord direzione rotta
#Ecoscandaglio
33|Quanta acqua hai sotto?|b|Quanta acqua hai sotto la barca?|fondale {}|clickVenice mette insieme fondale, marea e pescaggio, e ti dà un numero solo.|app eco|ecoscandaglio profondità acqua sotto fondale sonar
34|Grafico del fondale|b|Il fondo sale o scende?|fondale {}|clickVenice disegna il fondale mentre navighi: vedi gli ultimi tre minuti.|fondale {}|grafico fondale ecoscandaglio
35|Allarme poca acqua|b|Poca acqua sotto lo scafo.|fondale {}|Il telefono vibra e ti avvisa, prima che tocchi il fondo.|fondale {}|allarme vibra poca acqua secca
36|Pescaggio per assetto|b|Motore giù o motore alzato? Cambia tutto.|fondale {"m":"assetto"}|clickVenice ricalcola l'acqua che ti resta, secondo come tieni il motore.|fondale {"m":"assetto"}|pescaggio motore trim assetto
37|Mappa di profondità|b|Dove sono le secche, adesso?|fondale {}|clickVenice le colora sulla mappa, con la marea di questo momento.|app secca|mappa profondità secche colori fondali
38|Profondità in un punto|b|Quant'è profondo, là?|app mappal|Tieni premuto sull'acqua: clickVenice ti dice la profondità in quel punto.|fondale {"m":"fermo"}|profondità punto toccare
39|Fondale misurato|b|Hai misurato tu il fondale?|fondale {"m":"fermo"}|Aggiungilo su clickVenice, e la mappa diventa più precisa.|fondale {"m":"fermo"}|misura fondale aggiungi
40|Misure sempre valide|b|Una misura presa con l'alta marea vale anche con la bassa?|fondale {}|Con clickVenice sì: corregge ogni misura con la marea.|fondale {}|misure marea corrette
#Marea e correnti
41|Marea adesso|b|Quanto è alta la marea, adesso?|marea {}|clickVenice te lo dice subito, col dato di Punta della Salute.|app marea|marea acqua alta adesso livello
42|Sale o scende?|b|La marea sale o scende?|marea {}|Lo vedi con un'occhiata: una freccia, e sai cosa ti aspetta.|app marea|sale scende marea tendenza
43|Marea nelle prossime 24 ore|b|Esci adesso, ma quando torni?|marea {}|clickVenice ti mostra la marea delle prossime ventiquattro ore.|app mareag|previsione marea domani ventiquattro
44|Massimi e minimi|b|A che ora è la massima?|marea {}|clickVenice ti dà ora e altezza di ogni massima e ogni minima.|app mareamm|massima minima marea ora
45|Marea a mano|b|Vedi una marea diversa da quella segnata?|marea {}|La scrivi tu, e clickVenice rifà tutti i conti.|marea {}|marea manuale inserire
46|Correnti di marea|b|Dove ti porta la corrente?|correnti {}|clickVenice simula le correnti di marea su tutta la laguna.|app correnti|corrente correnti marea laguna
47|Dove corre l'acqua|b|In certi punti la corrente tira forte.|correnti {}|clickVenice te li colora sulla mappa, così ci arrivi preparato.|app correnti|corrente forte punti
48|Orari dei picchi|b|Quando tira di più la corrente?|correnti {}|clickVenice ti mostra adesso, tra una, due e tre ore.|app correntio|corrente ore picco quando
#Meteo
49|Temperatura|b|Che temperatura c'è, lì dove sei?|meteo {}|clickVenice ti dice quella vera e quella che senti.|app meteo|temperatura caldo freddo gradi
50|Meteo ora per ora|b|Tra due ore che tempo farà?|meteo {}|Su clickVenice vedi le prossime ventiquattro ore, una per una.|app meteoo|meteo ore tempo previsione
51|Meteo a 7 giorni|b|Quando conviene uscire in barca?|meteo {"m":"sette"}|clickVenice ti fa vedere il tempo dei prossimi sette giorni.|app meteo7|settimana giorni meteo previsione
52|Pioverà?|b|Prendo l'ombrello?|meteo {"m":"pioggia"}|clickVenice ti dà la probabilità di pioggia, ora per ora.|app meteoo|pioggia ombrello piove
53|Umidità|b|Senti l'umidità?|meteo {"m":"umid"}|clickVenice te la misura, adesso e per i prossimi giorni.|app umid|umidità umido
54|Rischio nebbia|b|La nebbia in laguna arriva in fretta.|meteo {"m":"nebbia"}|clickVenice stima il rischio, così lo sai prima di mollare gli ormeggi.|meteo {"m":"nebbia"}|nebbia visibilità foschia
55|Pressione|b|La pressione scende?|meteo {"m":"press"}|Su clickVenice la trovi insieme al meteo, sempre aggiornata.|app meteo|pressione barometro
56|Che vento tira?|b|Bora o scirocco?|meteo {"m":"vento"}|clickVenice ti dice il nome del vento, da dove viene e quanto tira.|app vento|vento bora scirocco maestrale
57|Raffiche|b|Il vento è una cosa, le raffiche un'altra.|meteo {"m":"raff"}|clickVenice ti dice quanto possono essere forti.|app ventor|raffiche vento forte
58|Vento sulla laguna|b|A Chioggia tira vento. E a Burano?|laguna {"vento":1}|clickVenice ti mostra il vento in venticinque punti della laguna.|app vento|vento laguna punti chioggia burano
59|Meteo sulla mappa|b|Fuori piove? Piove anche sulla mappa.|meteo {}|Pioggia, neve e nebbia: clickVenice te le fa vedere mentre navighi.|meteo {"m":"nebbia"}|meteo mappa pioggia neve
60|Mappa di notte|b|Di notte uno schermo chiaro ti acceca.|stile {"m":"notte"}|clickVenice si scurisce da solo, quando finisce il crepuscolo.|app notte|notte scuro buio schermo
#SOS e segnalazioni
61|Chiamata di emergenza|b|Un'emergenza in laguna.|sos {}|Con clickVenice chiami la Guardia Costiera o il centododici con un tocco.|app soschiama|emergenza 1530 112 guardia costiera chiamare
62|Assistente guasti|b|Il motore si è spento, e sei in mezzo alla laguna.|sos {}|clickVenice ti fa le domande giuste, e ti guida passo per passo.|app sos|guasto motore non parte assistente avaria
63|Assistente senza rete|b|Niente segnale, e la barca non va.|sos {}|L'assistente di clickVenice funziona lo stesso, anche senza rete.|app sos|senza rete offline assistente
64|SOS alle barche vicine|b|Sei fermo in laguna, e hai bisogno di aiuto.|sos {}|Con clickVenice avvisi le barche vicine. E chi può, viene da te.|app sosmanda|sos aiuto soccorso barche vicine
65|Che emergenza è?|b|Motore, acqua a bordo, incaglio?|sos {}|Scegli il problema su clickVenice: chi arriva sa già cosa serve.|app sos|tipo emergenza problema
66|Chi sta arrivando|b|Hai chiesto aiuto. Arriva qualcuno?|sos {}|clickVenice ti dice quante barche stanno venendo da te.|sos {}|arrivo soccorso barche
67|Bricola rotta?|b|Una bricola rotta è un pericolo per tutti.|bricola {}|Segnalala su clickVenice: chi passa dopo di te lo sa.|app segnala|bricola rotta segnalare palo
68|Ostacoli in acqua|b|Un tronco in mezzo al canale.|bricola {"m":"ostacolo"}|Lo segnali su clickVenice in pochi secondi, e avvisi chi arriva dopo.|app segnala|ostacolo tronco rete relitto pericolo
69|Canale chiuso?|b|Il canale è chiuso, e lo scopri solo adesso?|rotta {"m":"chiuso"}|Dillo su clickVenice: chi viene dopo prende un'altra strada.|app segnala|canale chiuso segnalare lavori
70|Velox e benzinai|b|Hai visto un velox nuovo?|app velox|Aggiungilo tu: clickVenice cresce con chi naviga.|app segnala|segnalare aggiungere velox benzinaio
#Taxi e mezzi pubblici
71|Chiama un taxi acqueo|c|Ti serve un taxi acqueo?|taxi {}|Tocca il tasto, scegli dove vai, e la tua richiesta parte.|app taxi|taxi acqueo chiamare motoscafo
72|Quanto costa la corsa?|c|Quanto costa un taxi a Venezia?|citta {"chi":"trolley","b":"Quanto mi costerà?"}|clickVenice ti dà una stima prima di chiamare.|app plantx|prezzo taxi costo tariffa stima
73|Taxi in arrivo|c|Chi viene a prenderti?|taxi {}|clickVenice ti dice nome, barca e telefono di chi accetta.|telefono {"t":"Taxi in arrivo","r":[["Il tuo tassista","nome di chi accetta"],["La sua barca","la riconosci subito"],["Telefono","lo chiami con un tocco"]],"s":0}|taxi tassista arrivo nome
74|Sei un tassista?|l|Sei un tassista acqueo?|taxi {}|Con clickVenice ricevi le richieste sul telefono. Accetti, e parti.|telefono {"t":"Nuova richiesta","r":[["Da Fondamente Nove","a San Marco"],["4 persone","2 valigie"],["Accetta","la corsa è tua"]],"s":2}|tassista corse ricevere lavoro taxi
75|Diventa tassista|l|Hai la licenza di taxi?|taxi {}|Candidati su clickVenice, e ricevi le corse.|telefono {"t":"Diventa tassista","r":[["Nome e telefono","fatto"],["La tua licenza","fatto"],["La tua barca","fatto"],["Invia la candidatura",""]],"s":3}|tassista licenza candidatura
76|Taxi e transfer in auto|c|Dall'aeroporto a Mestre, con le valigie?|auto {"l":"Aeroporto"}|Su clickVenice vedi anche i taxi e i transfer in auto.|laguna {"p":["Aeroporto Marco Polo","Mestre"],"auto":1}|taxi auto transfer aeroporto mestre macchina
77|Orari dei battelli|c|A che ora passa il battello?|citta {"chi":"tel","b":"Quanto manca?"}|Scegli la fermata: clickVenice ti dà le prossime partenze.|app fermata|battello vaporetto orari fermata actv alilaguna
78|Dov'è il battello?|c|Il battello dov'è?|citta {"chi":"tel","b":"Arriva o no?"}|Lo vedi muoversi sulla mappa di clickVenice.|rotta {"battello":1,"t1":"Linea 1","t2":"in arrivo"}|battello posizione mappa vaporetto
79|Il battello è in ritardo?|c|Il battello non arriva?|citta {"chi":"tel","b":"È in ritardo?"}|clickVenice ti fa vedere il ritardo, prima che tu esca di casa.|tabellone {"r":[["Battello","Linea 1","Rialto","+4 min"],["Battello","Linea 2","Zattere","puntuale"],["Battello","Linea 4.1","Murano","+7 min"],["Battello","Linea 5.1","Lido","puntuale"]],"t":"BATTELLI"}|ritardo battello vaporetto
80|Segui un battello|c|Aspetti qualcuno che arriva in battello?|citta {"chi":"tel","b":"Dove sarà?"}|Toccalo sulla mappa: clickVenice lo segue per te.|rotta {"battello":1,"segui":1,"t1":"Segui la Linea 1","t2":"la mappa lo accompagna"}|seguire battello
81|Fermate rimaste|c|Quante fermate mancano?|citta {"chi":"trolley","b":"Dove scendo?"}|clickVenice ti mostra tutta la corsa, fino al capolinea.|telefono {"t":"Linea 1","b":0,"r":[["Ferrovia","10:12"],["San Marcuola","10:18"],["Ca' d'Oro","10:23"],["Rialto","10:27"],["San Marco","10:41"]]}|fermate capolinea corsa
82|Bus e tram|c|Il tram è già partito?|auto {"m":"ponte"}|clickVenice ti dà bus e tram, col conto alla rovescia.|tabellone {"t":"BUS E TRAM","d":"Piazzale Roma","r":[["Tram","T1","Mestre","3 min"],["Bus","Linea 2","Mestre","6 min"],["Bus","Linea 5","Aeroporto","9 min"],["Bus","Linea 4L","Mestre","12 min"]]}|bus tram autobus piazzale roma mestre
83|Treni|c|Hai un treno da prendere?|citta {"chi":"trolley","b":"Faccio in tempo?"}|Su clickVenice vedi partenze, ritardi e binari.|tabellone {"t":"PARTENZE","d":"Venezia S. Lucia","r":[["Treno","Regionale","Padova","bin. 4"],["Treno","Frecciarossa","Milano","+5 min"],["Treno","Regionale","Trieste","bin. 9"],["Treno","Italo","Roma","bin. 12"]]}|treno treni binario stazione ferrovia
84|Voli|c|Hai un aereo da prendere?|citta {"chi":"trolley","b":"È in orario?"}|Su clickVenice trovi le partenze e gli arrivi del Marco Polo.|tabellone {"t":"PARTENZE","d":"Marco Polo","r":[["Volo","mattina","Parigi","in orario"],["Volo","mattina","Londra","+20 min"],["Volo","pomeriggio","Madrid","in orario"],["Volo","sera","Roma","imbarco"]]}|volo aereo aeroporto marco polo partenze
85|Dov'è il tuo aereo?|c|Il tuo aereo dov'è, in questo momento?|laguna {"p":["Aeroporto Marco Polo"],"aereo":1}|Scrivi il numero del volo: clickVenice te lo trova.|telefono {"t":"Cerca il tuo volo","q":"Numero di volo","r":[["In viaggio","verso Venezia"],["Arrivo previsto","in orario"]]}|aereo volo numero posizione
86|Navi del porto|c|Che nave sta entrando?|nave {}|clickVenice ti mostra gli arrivi e le partenze del porto.|tabellone {"t":"PORTO","d":"Venezia","r":[["Nave","traghetto","Grecia","arrivo"],["Nave","crociera","Croazia","partenza"],["Nave","merci","Turchia","in attesa"]]}|nave navi porto crociera traghetto
87|Scioperi|c|Sciopero dei battelli, e nessuno te l'ha detto?|citta {"chi":"trolley","b":"E adesso?"}|clickVenice ti avvisa prima, con giorno e orari.|telefono {"t":"Scioperi in arrivo","r":[["Trasporto locale","giorno e fascia oraria"],["Ferrovie","giorno e fascia oraria"]],"n":["Sciopero in arrivo","Organizzati per tempo"]}|sciopero scioperi avviso
88|Gondole e traghetti|c|Vuoi salire su una gondola?|gondola {}|clickVenice ti mostra gli stazi, e i traghetti che attraversano il Canal Grande.|app gondole|gondola gondole traghetto stazio
#Mappa e luoghi
89|Venezia in 3D|c|Venezia così non l'hai mai vista.|citta {"chi":"passa"}|Su clickVenice ci sono i monumenti, i ponti e gli imbarcaderi in tre dimensioni.|app nav|3d tre dimensioni monumenti ponti
90|Satellite|c|Vuoi vedere Venezia dall'alto?|stile {"m":"sat"}|Con un tocco clickVenice passa alla foto dal satellite.|app imposts|satellite foto alto
91|Cerca tutto|c|Un locale, una fermata, un campo.|citta {"chi":"tel","b":"Dov'è?"}|Scrivilo una volta sola: clickVenice cerca dappertutto.|telefono {"t":"clickVenice","q":"Campo San Polo","r":[["Campo San Polo","San Polo"],["Fermata San Tomà","ACTV, a 4 minuti"],["Farmacia","qui vicino"]],"s":0}|cercare ricerca trovare
92|Numeri civici|c|Cannaregio quattromilacentodiciannove. E dov'è?|citta {"chi":"tel","b":"Cannaregio 4119?"}|clickVenice conosce i numeri civici di Venezia, e ti porta davanti alla porta.|telefono {"t":"clickVenice","q":"Cannaregio 4119","r":[["Cannaregio 4119","numero civico"]],"s":0}|civico indirizzo numero casa porta cannaregio
93|Tocca un punto|c|Che posto è, quello?|app mappa|Tieni premuto sulla mappa: clickVenice ti dice cosa c'è e quanto ci metti.|telefono {"t":"Punto scelto","r":[["Indirizzo","il più vicino"],["Canale","il suo nome"],["Per arrivare","tempo a piedi o in barca"]]}|punto indirizzo toccare mappa
94|I tuoi luoghi|c|Un posto che non vuoi dimenticare?|citta {"chi":"tel","b":"Qui ci torno!"}|Salvalo su clickVenice con un segnaposto, e lo ritrovi sempre.|luoghi {"p":["Cannaregio","Rialto","Zattere"],"l":["Casa","Bacaro","Tramonto"]}|salvare luoghi preferiti segnaposto
95|12 webcam in diretta|c|C'è gente a Rialto, adesso?|webcam {}|Su clickVenice hai dodici webcam in diretta, da Rialto a Chioggia.|app webcam|webcam telecamera diretta live
96|Distributori in acqua|b|Sei in riserva, in laguna?|benzina {}|clickVenice ti mostra i distributori sull'acqua, con i prezzi del Ministero.|app benz|benzina distributore gasolio carburante prezzo costa benzinaio
97|Il prezzo giusto|b|Benzina o gasolio?|benzina {"m":"mio"}|clickVenice sa che motore hai, e ti fa vedere il prezzo che ti serve.|app benzs|prezzo benzina gasolio costa
98|Cantieri nautici|b|Ti serve un cantiere?|cantiere {}|Su clickVenice li vedi sulla mappa, con le loro specialità.|app cantieri|cantiere cantieri riparare alaggio barca
99|Bricole in 3D|b|Le bricole ti dicono dove passare.|bricola {"m":"tutte"}|clickVenice te le mette sulla mappa, per seguire il canale.|app bricv|bricole pali canale segnali
100|Pontili pubblici|b|Dove puoi fermarti con la barca?|citta {"chi":"tel","b":"Dove mi fermo?"}|clickVenice ti mostra i pontili pubblici.|luoghi {"p":["Zattere","Fondamente Nove","Sant'Elena"],"l":["Pontile","Pontile","Pontile"]}|pontile pontili fermarsi
101|Ospedale|c|Devi andare in ospedale, e non sai dov'è il reparto?|app ospcerca|clickVenice ti accompagna anche dentro, fino alla porta giusta.|ospedale {}|ospedale reparto civile medico
102|Stadio Penzo|c|Domenica gioca il Venezia?|stadio {}|Su clickVenice trovi le prossime partite in casa, e i biglietti.|app stadio|stadio penzo venezia calcio partita biglietti
103|Amici sulla mappa|c|Dove sono i tuoi amici?|citta {"chi":"tel","b":"Dove siete?"}|Se vogliono, li vedi sulla mappa di clickVenice. Decidono loro.|amici {}|amici posizione mappa
104|Ristoranti e negozi|c|Dove si mangia, qui vicino?|citta {"chi":"passa","b":"Ho fame!"}|Su clickVenice trovi i locali, le recensioni, e puoi prenotare.|telefono {"t":"Food","r":[["Trattoria","a 3 minuti"],["Pizzeria","a 5 minuti"],["Bacaro","a 6 minuti"],["Gelateria","a 8 minuti"]],"s":0}|ristorante mangiare negozio cibo food locali
105|Feste e discoteche|c|Che si fa, questo fine settimana?|festa {}|clickVenice ti dice dove si balla e cosa succede in città.|festa {}|festa discoteca serata ballare eventi
106|Mappa senza rete|b|In mezzo alla laguna il telefono non prende?|sos {}|La mappa di clickVenice resta salvata sul telefono, e funziona lo stesso.|app mappal|offline senza rete internet scaricare
#La tua barca
107|La scheda della tua barca|b|Conosci tutte le misure della tua barca?|barca {"l":["Motore","Elica","Larghezza","Pescaggio"]}|Scrivile su clickVenice una volta, e il navigatore le usa sempre.|barca {"l":["Motore","Elica","Larghezza","Pescaggio"]}|scheda barca misure motore
108|Più barche|b|Hai più di una barca?|barca {"piu":1,"l":["Laguna","Lavoro","Pesca"]}|Su clickVenice scegli quella di oggi, e le misure cambiano da sole.|app barche|barche due tre scegliere
109|La tua barca in 3D|b|Vuoi vedere la tua barca in tre dimensioni?|barca {"l":["Scafo","Motore","Colori"]}|Su clickVenice la costruisci tu, coi tuoi colori e col tuo motore.|app mebarca|barca 3d costruire colori catalogo
110|Documenti e scadenze|b|Quando scade l'assicurazione della barca?|barca {"l":["Assicurazione","Patente","Licenza","Posto barca"]}|clickVenice ti avvisa trenta giorni prima.|telefono {"t":"Documenti","r":[["Assicurazione","scade tra 30 giorni"],["Patente nautica","in regola"],["Licenza","in regola"],["Posto barca","in regola"]],"n":["Assicurazione in scadenza","Mancano 30 giorni"]}|documenti scadenza assicurazione patente
111|Il cruscotto|b|Tutti gli strumenti della barca, in un posto solo.|cruscotto {}|Velocità, marea, fondale e vento: con clickVenice basta un telefono.|app cruscotto|cruscotto strumenti schermo
112|Cruscotto a colori|b|Rosso, blu, verde: di che colore lo vuoi?|cruscotto {"m":"colori"}|Il cruscotto di clickVenice ha sette colori tra cui scegliere.|app blu|colore cruscotto
113|Giro delle consegne*|l|Tante consegne, tante fermate.|trasporto {}|clickVenice passa da solo alla prossima, senza toccare niente.|telefono {"t":"Giro di oggi","r":[["Prima consegna","fatta"],["Seconda consegna","ci stai andando"],["Terza consegna","dopo"],["Quarta consegna","dopo"]],"s":1}|consegne giro fermate corriere
114|Pannello Bluetooth*|b|Accendere le luci della barca dal telefono?|pannello {}|Con clickVenice si può: gli interruttori di bordo sono sullo schermo.|pannello {}|bluetooth pannello interruttori
115|Si ricollega da solo*|b|Sali in barca, e il telefono è già collegato.|pannello {}|clickVenice ritrova il pannello da solo, quando è acceso e vicino.|pannello {}|ricollega bluetooth
116|Quadro motore*|b|Il quadro del motore, sul telefono.|pannello {}|Lo accendi e lo spegni da clickVenice, con un tocco.|pannello {}|quadro motore bluetooth
117|Avviamento*|b|Metti in moto dal telefono?|pannello {}|Tieni premuto START su clickVenice, e il motore parte.|pannello {}|avviamento start motore bluetooth
118|Luci di bordo*|b|Si fa buio? Luci di via.|pannello {}|Le accendi da clickVenice, senza alzarti.|pannello {}|luci via led bluetooth
119|Pompa di sentina*|b|Acqua in sentina?|pannello {}|Accendi la pompa da clickVenice, e la spegni quando hai finito.|pannello {}|pompa sentina bluetooth
120|Clacson e stereo*|b|Clacson, musica: tutto dal telefono.|pannello {}|clickVenice comanda anche quelli, senza cercare l'interruttore.|pannello {}|clacson stereo musica bluetooth
121|12 canali*|b|Hai altri accessori a bordo?|pannello {}|Il pannello ha dodici canali: a ognuno dai il nome e l'icona che vuoi.|pannello {}|canali accessori bluetooth
129|Officina della barca|b|Che cavo ti serve, per quell'impianto?|officina {}|L'officina di clickVenice calcola cavo, fusibile e caduta di tensione.|app offcalc|officina cavo fusibile impianto elettrico stereo batteria
#Pesca
122|Che pesce è?|b|Hai preso un pesce, ma non sai qual è?|pesca {}|Dimmi com'è fatto: clickVenice lo riconosce con te, tra centosette specie.|app pescaS2|pesce riconoscere specie pesca
123|Consigliere di uscita|b|Oggi si pesca?|pesca {}|clickVenice ti dice dove andare, con che esca e con che acqua.|app pescaB|consiglio pesca esca posto
124|Calendario della pesca|b|Cosa si pesca, questo mese?|pesca {}|clickVenice ti fa vedere le specie giuste per la stagione.|app pescaTA|calendario mese stagione pesca
125|Album della laguna|b|Quanti pesci della laguna conosci?|album {}|Su clickVenice ce ne sono centosette. Riempi il tuo album.|album {}|album specie pesci collezione
126|In cucina|b|L'hai pescato. E adesso come lo cucini?|piatto {}|clickVenice ti dà un'idea per ogni pesce della laguna.|app pescaC|cucina ricetta cucinare pesce
127|Misure e regole|b|È abbastanza grande per tenerlo?|pesca {}|Con clickVenice controlli la taglia minima e le specie protette.|app pescaR|misura taglia minima regole righello
128|Il momento del branzino|b|Quando abbocca il branzino?|pesca {}|clickVenice guarda marea, ora e meteo, e ti dice quanto è buono il momento.|app pescaB|branzino momento pesca quando
#Servizi
130|Noleggio auto|c|Ti serve una macchina per uscire da Venezia?|auto {"m":"ponte"}|Su clickVenice confronti le offerte: ritiri a Piazzale Roma o all'aeroporto.|laguna {"p":["Piazzale Roma","Aeroporto Marco Polo"],"auto":1}|noleggio auto macchina macchine noleggiare affittare
131|Trasporto merci|l|Devi spostare qualcosa di grosso a Venezia?|trasporto {}|Lo chiedi su clickVenice: scegli da dove a dove, e cosa trasportare.|app merci|trasporto merci barca consegna
132|Traslochi|l|Un trasloco a Venezia, tra ponti e canali?|trasporto {}|Su clickVenice racconti cosa devi spostare, e chiedi il trasloco.|app merci|trasloco traslocare mobili facchino
133|Consegne a piedi|c|Un pacco da portare dall'altra parte della città?|citta {"chi":"passa","b":"Ci vuole un'ora!"}|Su clickVenice chiedi una consegna veloce, a piedi.|app mercip|consegna pacco fattorino commissioni
134|clickVenice per aziende|l|Hai un'azienda che lavora in laguna?|lavoro {}|Navigatore e velox per le tue barche: scrivici da clickVenice.|app aziende|azienda aziende flotta barche lavoro
135|Trova personale|l|Cerchi personale a Venezia?|lavoro {}|Pubblica l'offerta su clickVenice, e ricevi i candidati.|telefono {"t":"Lavoratori","r":[["Barista","disponibile subito"],["Marinaio","con patente nautica"],["Magazziniere","esperienza a Venezia"],["Autista","patente B e C"]],"s":1}|personale lavoro assumere candidati offerta
136|Cerca lavoro|l|Cerchi lavoro a Venezia?|citta {"chi":"tel","b":"Da dove comincio?"}|Su clickVenice guardi le offerte, e ti candidi dal telefono.|telefono {"t":"Offerte di lavoro","r":[["Cameriere","centro storico"],["Conduttore barca","laguna"],["Commesso","San Marco"],["Aiuto cuoco","Cannaregio"]],"s":1}|lavoro cercare offerte candidarsi
137|Professionisti|l|Sei un professionista di Venezia?|lavoro {}|Fatti trovare su clickVenice: candidati, e crea il tuo profilo.|telefono {"t":"Professionisti","r":[["Fotografo","con i suoi lavori"],["Idraulico","chiedi un preventivo"],["Musicista","ascolta i brani"],["Elettricista","chiedi un preventivo"]],"s":0}|professionista idraulico fotografo artigiano
138|Venice Card|c|Ti piace pagare meno?|citta {"chi":"passa","b":"C'è lo sconto?"}|Con la Venice Card di clickVenice hai sconti e vantaggi in città.|telefono {"t":"Venice Card","r":[["Sconti nei locali","mostra la carta"],["Vantaggi in città","sempre con te"]],"s":0}|venice card sconto sconti tessera
139|Barketplace|b|Vuoi vendere la barca?|barca {"piu":1,"l":["Open","Cabinato","Lavoro"]}|Su Barketplace, dentro clickVenice, metti l'annuncio e trovi barche usate.|telefono {"t":"Barketplace","r":[["Cofano 5,30","motore 40 CV"],["Open 6 metri","appena tagliandata"],["Patana","pronta a lavorare"]],"s":0}|vendere comprare barca usata annuncio marketplace
#The Venice Game
140|The Venice Game|g|Venezia, ma è un videogioco.|gioco {}|Corri tra le calli, salti sui tetti e guidi le barche. Si chiama The Venice Game.|gioco {}|gioco videogioco giocare game venezia
141|Giochi dal telefono|g|Niente da scaricare dallo store.|gioco {}|Apri The Venice Game dal telefono, e sei già a Venezia.|gioco {}|gioco telefono gratis scaricare
142|Con gli amici|g|Quanti amici hai per una partita?|gioco {}|In The Venice Game giocate a squadre, dentro la vera Venezia.|gioco {}|gioco amici online squadra multigiocatore`;
const FUNZ = [], GRUPPI = []; FUNZ_T.split("\n").forEach(r => { if (r[0] === "#"){ GRUPPI.push(r.slice(1)); return; } const a = r.split("|"), S = s => { const i = s.indexOf(" "), k = s.slice(0, i), v = s.slice(i + 1); return k === "app" ? { sc: "app", a: { k: v } } : { sc: k, a: JSON.parse(v) }; }; FUNZ.push({ n: +a[0], t: a[1].replace("*", ""), tr: /\*$/.test(a[1]), m: a[2], h: a[3], s1: S(a[4]), d: a[5], s2: S(a[6]), k: a[7] || "", g: GRUPPI.length - 1 }); });
const FZ = n => FUNZ.find(f => f.n === n);
const MONDI = { b: ["In barca", "in barca"], c: ["In città", "a Venezia"], l: ["Per lavoro", "per il tuo lavoro"], g: ["Il gioco", "in The Venice Game"] };
const QUANTI = ["", "Una", "Due", "Tre", "Quattro", "Cinque"];
const introTxt = (m, n) => m === "g" ? `${QUANTI[n]} cose da sapere su The Venice Game.` : `${QUANTI[n]} cose che clickVenice fa per te ${MONDI[m][1]}.`;
const FINE = { clickvenice: "Provalo. clickVenice è gratis.", gioco: "Ci vediamo in The Venice Game." };
// gruppi che stanno bene insieme, già pronti
const INSIEME = [["Prima di uscire in barca", [802, 803, 801]], ["In laguna senza pensieri", [805, 801, 807]], ["Girare Venezia", [804, 806]], ["Senza prendere multe", [29, 30, 28]], ["Arrivi a Venezia", [84, 71, 88]], ["Se succede qualcosa", [62, 64, 61]], ["Fuori a pescare", [128, 122, 126]], ["Da un posto all'altro", [6, 77, 92]], ["Weekend a Venezia", [105, 104, 102]], ["Lavorare in laguna", [131, 135, 134]]];
const PRIMI = [29, 23, 130, 71, 64, 122, 131, 95, 140];
