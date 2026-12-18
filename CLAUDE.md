
## App separate sotto lo stesso dominio
- clickvenice.com (index.html) = Naviga, l'unica con la mappa, che contiene anche meBarca e meClick (passaggio fluido tra i tasti); /servizi, /food e /barketplace sono app a sé senza mappa.
- Barra in basso: meBarca (o Barketplace sulla sua pagina), Naviga, Servizi (+ Food sulla sua pagina). meClick non è più nella barra: è il tasto tondo bianco "MyClick" `#mcRound` in alto a destra accanto alla ricerca (e `#sv5Me` nell'intestazione di Servizi). Servizi si apre dentro index.html (niente cambio pagina: `ship` non è più in `CV_PAGES`); servizi.html resta per chi arriva da /servizi.
- Servizi (`paintSrv`): riquadri bianchi piccoli con icona colorata (4 per riga, tutti in una schermata, senza filtri): Mobilità & Logistica, Vivi la Città, Casa & Esperti, Business e per ultima "Professionisti di Venezia" (`proSecHtml`: un riquadro per macro-categoria con professionisti attivi, per ora tutte COMING SOON; tocco → `proMacro` sceglie il servizio; colore per macro-categoria `PRO_MCOL`, tocco → `srvPros` → profilo `proPage` con video, brani, bio); Trasporto merci e traslochi: `merciPick()` (schede grandi animate, senza prezzi); le richieste di ClickVenice per aziende vanno in `aziende_contatti` (RPC `azienda_contatto`, lista per tropss `aziende_contatti`).
- Nella barra, fuori da Barketplace, al posto del tasto Barketplace c'è meBarca (la barca 3D dell'utente, three.js in vendor/; modelli dettagliati: Cofano MT con power lift, Tullio Abbate Ritmo Mare, Patana Studioplast, taxi Cantiere Vizianello (mbVizianello, catalogo: Taxi veneziano → Cantiere Vizianello), Yamaha F40/F70, Mercury 2 tempi).
- Barche di partenza (chi non ha costruito la sua): Cofano MT 530 (Yamaha 40/70, predefinita) o Patana Studioplast; `STARTERS`/`starterBoat()` in app.js, personalizzazioni in ln_starter. Valori 0-100 (stabilità, velocità, consumo, guapparia) nella tabella `barche_valori`, li cambia tropss con l'RPC `barche_valori_set`; nel gioco la velocità della barca di partenza è in km/h.
- /myclick è solo un rimando a ?modo=my (anche il service worker lo apre con index.html).
- Dalle pagine senza mappa, ciò che serve la mappa torna a Naviga con parametri: ?modo=, ?azione=taxi|vai|amici|merci (&tipo=)|tr (&t=battelli|bus|treni|taxi|aerei &s=stazione). Mezzi pubblici: `trSel()` (prima il tipo di mezzo, poi la stazione); trasporti e traslochi: A e B toccati sulla mappa, domande nel riquadro `#wz.onMap` sopra la mappa.
- servizi.html, food.html, barketplace.html (e il rimando myclick.html) si generano da index.html: dopo ogni modifica a index.html lanciare `python3 strumenti/pagine.py`.
- Il codice è unico (app.js, app.css); `window.CV_PAGE` dice quale app è; `CV_PAGES` in app.js elenca le sezioni con pagina propria.
- Nuova pagina: aggiungerla a PAGINE in strumenti/pagine.py, a CV_PAGES in app.js e all'elenco delle pagine in sw.js (SHELL e navigazione).

## Pesci (sezione pesca)
- Catalogo dei pesci della laguna in dati/pesci-laguna.json (107 specie, chiave di riconoscimento, glossario), immagini in pesci/; dettagli in pesci/LEGGIMI.md.
- Fonte: guida Click & Fish (E. Cenci, EUT 2015), licenza CC BY-SA 3.0: nella sezione pesca mostrare sempre la fonte e la licenza.

## Dati dell'utente sull'account
- Barche, barca di partenza, avatar e impostazioni (chiavi `SYNC_KEYS` in app.js) si salvano anche sul server: tabella `utente_sync` (per clickname), RPC `utente_sync_get` / `utente_sync_set` con l'owner_token; solo per chi ha un account. Nuova impostazione da portare su altri telefoni: aggiungerla a `SYNC_KEYS`.

## Velox
- Collegamenti tra velox nella tabella `velox_link` (a<b, limite v, manuale); lettura `velox_links()`, modifica solo tropss con `velox_link_set` (dal popup del velox → "Collegamenti"). velox.json resta come riserva.
- Misura a catena (`VXCH` in app.js): se A-B e B-C sono collegati si misura AB, BC e AC; un velox grigio (rotto) non misura ma la catena passa da lui (AC vale lo stesso).

## Limiti di velocità in laguna
- `dati/velocita-laguna.png`: classi 7/11/14/20 km/h ricavate dalla mappa dell'ordinanza MAV 93/2007 (restoVenezia.it), georeferenziata (parametri in `VLAG` in app.js). `vlagWay()` dà a ogni canale il colore lungo cui passa per almeno metà del tracciato; centro storico e paesi delle isole (ZTL_AREAS) e i rii restano con le regole del Comune (`wayKmh`).
- Canali senza colore sulla mappa 2007: limite per nome dall'ordinanza del Commissario 09/2002 (archeosub.it/legislaz/ord09_02.htm), tabella `ORD02` / `ord02Kmh()`; ordine: `vlagWay` → `ord02Kmh` → `wayKmh`. Solo canali nominati interi con un limite solo.
- Correzioni a mano di tropss (Impostazioni → Modifica mappa → "Limiti di velocità"): tabella `limiti_canali` (chiave `n:<nome canale>` = tutto il canale, `w:<lat0,lon0,lat1,lon1>` = un tratto OSM, vince il tratto), RPC `limiti_canali_list()` / `limiti_canale_set`. Si applicano sopra mappa e regole (`limApplyAll`, `G.ways`). Forbici: tagli in `limiti_tagli` (way, lat, lng in µ°), RPC `limiti_tagli_list()` / `limiti_taglio_set`; i pezzi hanno chiave `<tratto>|<da>><a>` (s/e = inizio/fine) e `base` = tratto intero (`limCutsApply`, `gSplitEdge`).

## Feste e discoteche
- Locali in `DISCO` (app.js), serate nella tabella `events` (kind `disco`, place = nome del locale). Ordine: prima i locali con serate nei 7 giorni, dalla più vicina.
- La colonna `img` (e `created_by`) va concessa in lettura ad anon: la tabella events ha permessi per colonna, senza grant la lettura delle serate fallisce tutta.
- Ogni serata ha un banner (`evBanner`): foto della locandina in `events.img` (percorso in eventi/ o jpeg data-URL dal telefono), altrimenti colori generati dal titolo.
- tropss aggiunge le serate dai post Instagram (screenshot + link) con "📸 Aggiungi serata da Instagram" (`evIgForm`): RPC `event_add` + `event_extra_set` (foto e link; solo tropss o chi l'ha creata). 📷/🗑 sul banner per cambiare foto o eliminare.

## Clickplace (scheda del punto premuto a lungo)
- `placeCard()`: scheda compatta (✕ in alto, tre tasti piccoli in riga: Indicazioni, Segnaposto nero con la bandierina di San Marco, Segnala). Se il punto è in acqua `pcDepth()` mostra la profondità: fondale (`fondaleAt`) + marea (`tideNow`) e quanto resta sotto la barca attiva. In acqua niente sottotitolo e tempo in barca (`computeRoute` + `boatMin`) invece che a piedi.

## Calcolo della rotta in barca (velocità)
- `planBoat`: prima tutte le prove e i confronti (ZTL, regole, più corta, remi) con `ROUTE_QUICK = true` (solo rete dei canali, niente `gridRoute` né "filo teso") e si mostra subito; poi in sottofondo `aqEnsure` + un solo `computeRoute` preciso per la strada scelta, che sostituisce la rapida se il piano è lo stesso e non si sta navigando.
- Partenza (`#rbGo` → `startNav`): usa la rotta già pronta del piano (`PLAN.Rb`), niente ricalcolo che blocca; se era rapida (`R.quick`) la rifinisce 2,5 s dopo. A 1,8 s dalla partenza, se la prima persona non è attiva, si rimette.
- Tessere della mappa dell'acqua salvate sul telefono (IndexedDB `cv-acqua`, chiave `x/y@AQ_V`, valide 3 giorni).

## Rive pubbliche
- Oltre a rive-diporto.json (Comune), tropss segnala "⚓ Riva pubblica" dal modulo Segnala (`lagForm`, tipo `riva`, solo admin in `seg_send`, non scade in `seg_pubbliche`). `rivaSeg()` le aggiunge a `RIVE` (con `u` = id segnalazione), così `nearestRiva` le usa come arrivo in barca. Le rive non si vedono mai sulla mappa (layer `rive` sempre spento, niente marker): servono solo al calcolo. Il tratto a piedi dopo la barca parte da `walkFrom(R)`: la riva (`R.riva`) se la rotta finisce lì, altrimenti la sponda del canale verso la destinazione (non il centro del canale).

## Residenti e ZTL
- `isResident()`: ultima risposta "Sì" alla domanda ZTL (barca attiva, altrimenti l'ultima barca che l'ha data). Per i residenti `planBoat` usa subito `ZTL_SCELTA = "ztl"` senza chiedere le strade alternative; se la strada dalla ZTL è più veloce di quella "legale" compare per 2 s il banner verde `resBanner()`.
- Canale di San Cristoforo riservato ai mezzi pubblici (`PUB_ONLY`, `edgeBanned` → "pubblico"): il navigatore non ci fa passare; anche `gridRoute` chiude l'acqua a ~30 m dalla sua linea (la griglia non guarda i nomi), tranne vicino a partenza e arrivo.
- `gridRoute` nei centri (ZTL_AREAS): nell'acqua stretta (meno di ~30 m dalla riva, `dL` < 10) la rotta precisa resta entro ~35 m dalla rotta dei canali, così non prende rii paralleli contromano (la griglia non conosce sensi unici); i bacini larghi restano liberi.
- `gridRoute`: le secche bloccano solo le celle a più di ~20 m (6 px) dalla rotta dei canali, perché la carta dei fondali è a blocchi e chiudeva i canali stretti (es. verso Burano).
- Tasto «Entra» dei luoghi (barbiere, tabacchi, cantiere, squero): raggio 15 m (`LUOGO_T`).

## Rete dei canali (area)
- La rete arriva fino a Pellestrina, Chioggia e Sottomarina: bbox `45.18,12.15,45.53,12.48` sia nella funzione `dati` (CB) sia in app.js (`CAN_BBOX`, cache sul telefono `ln_canali_v2`).
- Overpass dal server a volte non risponde: il pezzo a sud di 45.36 è stato aggiunto al pacchetto `canali` con la funzione `osmprobe?f=canali&bbox=…&key=probe_can…` (API OSM a riquadri, max 50000 nodi) e unito in SQL. Se la funzione `dati` riesce a riscaricare da Overpass, il pacchetto si rifà intero con la bbox nuova.

## Battelli sulla mappa (actvPaint)
- Con il GPS (funzione `actv-live`, ogni 10 s) i battelli ACTV sono quelli veri. Il feed spesso manda battelli senza linea: si abbinano alla corsa dell'orario più vicina entro 400 m; quelli senza linea e senza corsa vicina non si mostrano (fuori servizio/deposito). Le corse dell'orario senza nessun GPS entro 500 m restano stimate (prima sparivano: si vedevano solo i battelli con la linea nel feed).
- Ritardi: per ogni battello GPS abbinato a una corsa, `gpsDelay()` trova dove si trova lungo le fermate della corsa e confronta con l'orario (minuti, media mobile) → `ACTV_DELAY` (per `boatKey`). In `openFermata` `stopDelay(linea, ora, lat, lng)` trova la corsa che passa da lì a quell'ora: se il ritardo è ≥ 2 min la riga mostra "+N min · ora prevista" (rosso, in anticipo verde) e l'ora dell'orario barrata.

## Officina della mia barca (meBarca → `#mbOff` → `openOfficina()`)
- Impianto elettrico 12/24 V. Calcolatore del cavo (`ofcCalc`): ABYC E-11, portata Table IV isolamento 105 °C (`OFC_AMP`, ×0,85 nel vano motore, fasci `OFC_BUND` 70/60/50/40%), caduta di tensione 3% (critici) / 10% su andata+ritorno con ρ = 0,0179 Ω·mm²/m, sezioni italiane `OFC_MM` (minimo 1,5 mm²); vince la più grande. Fusibile ≥ 125% della corrente e ≤ 150% della portata, entro 18 cm dalla batteria (1 m in guaina).
- Apparecchi in `OFC_DEV` (correnti tipiche indicative + consigli). Calcoli salvati in `ln_officina` (in `SYNC_KEYS`). Variabili con prefisso `ofc`/`OFC_` (`OFF`/`offPaint` sono già delle mappe offline).
- Tabelle e calcoli (`OFC_*`, `ofcCalc`, `ofcAmp`, `ofcAwg`, `ofcFuseType`, `ofcLug`, `ofcN`) stanno in `officina.js`, caricato da index.html prima di app.js e da `manutenzione.html`; in app.js resta solo l'interfaccia del foglio in meBarca.
- `manutenzione.html` (clickvenice.com/manutenzione): pagina autonoma, cruscotto in fibra di carbonio come la plancia Tullio Abbate (`#swp`) ma con luci e tasti gialli; mostra solo gli strumenti già pronti: Impianto stereo (primo), Calcolo cavo, Il mio impianto. Stessi dati in localStorage (`ln_officina`, `ln_off_last`). Dal foglio dell'Officina c'è il tasto giallo "Apri il cruscotto Manutenzione". A ogni versione aggiornare anche `officina.js?v=` in manutenzione.html (la sostituzione di versione va fatta su index.html e manutenzione.html). È in SHELL e nella navigazione di sw.js.
- Da fare: bilancio energetico, guasti col tester (tasti già presenti come "in arrivo" nel foglio; nel cruscotto si aggiungono solo quando sono pronti).
- Impianto stereo (solo in manutenzione.html, `stereo()`, stato in `ln_stereo`): quattro pannelli. Alimentazione dell'ampli (`ofcCalc` con dev amp, critico 3%), Cavi casse (`spWire`: perdita ≤ 0,5 dB, minimo 1,5 mm², niente CCA; coincide con la tabella Garmin/Fusion), Collegamenti (`spLoads`: serie/parallelo, bobine DVC, carico minimo dell'ampli, abbinamento watt RMS), Regolazioni (HPF 80–100 Hz, LPF sub ~80 Hz, subsonico, procedura del gain, coassiali/componenti/tweeter/woofer/sub, casse marine).
- App "Officina": manutenzione.html ha il suo manifest `officina.webmanifest` (nome Officina, id/scope `./manutenzione`, start_url manutenzione.html) e le icone gialle `officina-192/512/maskable/apple.png` (logo col campanile, sfondo giallo #ffc400 al posto del bianco). Installata da clickvenice.com/manutenzione è un'app separata da clickVenice.

## Pagina d'installazione (clickvenice.com/installa → `installa.html`)
- Pagina autonoma, non collegata dall'app (si manda il link): riconosce iPhone/iPad/Android/computer, il browser (Safari, Chrome, Edge, Firefox, Samsung Internet, Opera) e le app con browser interno (Instagram, Facebook, WhatsApp… → "apri nel browser"), e mostra solo i passi per quel dispositivo e browser (niente selettore di altri dispositivi né banner "hai iPhone con Safari"): pagina pulita a tutto schermo con le etichette "Versione beta" e "Ci vuole 1 minuto" e il riquadro verde "100% gratis per sempre — per chi installa adesso". Su Chrome/Edge usa `beforeinstallprompt` per il tasto "Installa adesso". Usa il manifest principale (installa clickVenice, non l'Officina). Stile del sito: token di app.css (sv5 chiaro/scuro, Plus Jakarta Sans), nero per tasto e selezione, verde dell'app (#12A361, scuro #1FB874) per numeri dei passi, riquadro "gratis", "in arrivo" e link, turchese delle onde per il dispositivo riconosciuto; icone SVG a tratto, niente emoji. In fondo "Presto su Google Play / App Store" senza loghi ufficiali. È in SHELL e nella navigazione di sw.js.

## Punta della Dogana in 3D (`SAL`, `salInit`, `salBuild` in app.js)
- Livello three.js `sal3d` (aggiunto da `addLayers`). Le piante vere vengono dalla mappa di base (`querySourceFeatures`, strato `building`, con la zona in vista: si riprova a fine spostamento e ogni 1,5 s, perché la mappa dell'app non arriva quasi mai a `idle`): la Salute (`salSalute`) si mette al centro dell'ottagono trovato (cercato entro 55 m da `SAL_O`) con la distanza dal bordo su griglia di 1 m, con l'abside verso il costruito a sud; Seminario e Dogana (tutto quello a est del rio della Salute; un pezzo è "Salute" solo se più del 60% della sua superficie sta nella zona della chiesa, perché il Seminario è un anello attorno al cortile attaccato alla chiesa) sono le piante vere alzate (`salBlock`, muri a finestre, cornicione, tetto in coppi); torre con la palla d'oro sulla punta (`salTower`).
- Gli edifici 3D della mappa di base sostituiti si nascondono con un filtro `distance` sui loro punti interni (`salHideBase`). Si vede con il 3D acceso, fuori dal satellitare, da zoom 14,3; gli edifici 3D della mappa restano accesi anche con «Acqua adesso» (si spengono solo in 2D).
