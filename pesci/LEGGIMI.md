# Pesci della Laguna di Venezia

Catalogo per la sezione pesca di clickVenice: 107 specie con schede, foto, chiave per riconoscerle e glossario.

## Fonte e licenza

Testi, foto e disegni vengono da:

**Click & Fish – Guida ai pesci della Laguna di Venezia – Alto Adriatico**
Elisa Cenci (Università di Padova). Foto di AA.VV.: Luca Boscain, Francesco Chiaromonte, Alessandro Duci, Steve Huskey, Laguna Project, Sacha Lobenstein, Gianfranco Mazza, Roberto Pillon, Federica Poli, Ferdinando Quaranta, Alessandro Raho, Emilio Riginella, Giancarlo Sambo, Sub Rimini “Gianni Neri”.
EUT – Edizioni Università di Trieste, 2015 · ISBN 978-88-8303-629-3 · progetto SiiT (Università di Padova e di Trieste).

La guida è pubblicata con licenza [Creative Commons BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Questo catalogo è un'opera derivata: va distribuito con la stessa licenza e la fonte va sempre citata. Nella sezione pesca dell'app serve una riga visibile con la fonte e la licenza.

## File

- `dati/pesci-laguna.json`: il catalogo.
  - `fonte`: autore, editore, licenza.
  - `specie`: per ogni pesce:
    - `id`, `sci`, `autore`;
    - `nome`, `altri_nomi` e `ven` (nome veneziano, dove lo usa già l'app);
    - le sei voci della guida: `dimensioni`, `distribuzione`, `habitat`, `riproduzione`, `alimentazione`, `tutela`;
    - i campi ricavati dal testo: `taglia_max_cm`, `in_laguna` (abbondante, comune, presente, occasionale o rara) e `stato` (alloctona, lista_rossa, protetta, cites);
    - `foto`.
  - `chiave`: la chiave per riconoscere il pesce a domande. Si parte dalla coppia `inizio`; ogni scelta ha un testo e dei disegni, e porta a un'altra coppia (`vai`) o a una specie (`specie`). Sono 106 coppie, che arrivano a tutte le 107 specie.
  - `glossario`: 56 termini (pinne, bocca, opercolo, barbigli…).
- `pesci/foto/<id>.webp`: una foto per specie.
- `pesci/chiave/NNNa.webp`, `NNNb.webp`: i disegni delle due scelte di ogni coppia della chiave.
- `strumenti/pesci/`: gli script che hanno estratto i dati dal PDF. Leggono i file da `/tmp`: da rilanciare solo se esce una nuova edizione della guida.
