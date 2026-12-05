
## App separate sotto lo stesso dominio
- clickvenice.com (index.html) = Naviga, l'unica con la mappa; /servizi, /food, /barketplace, /myclick sono app a sé senza mappa.
- Dalle pagine senza mappa, ciò che serve la mappa torna a Naviga con parametri: ?modo=, ?azione=taxi|vai|amici.
- servizi.html, food.html, barketplace.html, myclick.html si generano da index.html: dopo ogni modifica a index.html lanciare `python3 strumenti/pagine.py`.
- Il codice è unico (app.js, app.css); `window.CV_PAGE` dice quale app è; `CV_PAGES` in app.js elenca le sezioni con pagina propria.
- Nuova pagina: aggiungerla a PAGINE in strumenti/pagine.py, a CV_PAGES in app.js e all'elenco delle pagine in sw.js (SHELL e navigazione).
