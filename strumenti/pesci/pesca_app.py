# Genera dati/pesca.json per la sezione Pesca: catalogo della guida Click & Fish (CC BY-SA 3.0)
# + regole di pesca, nomi veneziani, stagioni, esche, riconoscimento e cucina.
# Uso: python3 strumenti/pesci/pesca_app.py
import json, re, os

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
CAT = json.load(open(os.path.join(ROOT, "dati/pesci-laguna.json")))

# ---------- regole (verificate il 5/12/2026) ----------
# Taglie minime: Reg. (UE) 2019/1241 all. IX (ex Reg. CE 1967/2006 all. III), valgono anche per la pesca sportiva.
# Veneto: Reg. regionale 1/2023 art. 29 (specie sempre protette, anguilla) e art. 11 (5 kg al giorno).
# Anguilla: Reg. (UE) 2026/266 e DM MASAF 4/3/2026, pesca ricreativa vietata nel 2026.
TAGLIA = {"dicentrarchus-labrax": 25, "sparus-aurata": 20, "lithognathus-mormyrus": 20, "diplodus-annularis": 12, "diplodus-puntazzo": 18,
          "diplodus-sargus-sargus": 23, "diplodus-vulgaris": 18, "pagellus-erythrinus": 15, "pagrus-pagrus": 18, "engraulis-encrasicolus": 9,
          "sardina-pilchardus": 11, "scomber-scombrus": 18, "scomber-colias": 18, "trachurus-trachurus": 15, "mullus-barbatus": 11,
          "mullus-surmuletus": 11, "solea-solea": 20}
PROTETTE = {   # rosso: non si può trattenere
    "alosa-fallax": "Specie protetta in Veneto (Reg. reg. 1/2023, art. 29): va sempre rilasciata.",
    "gasterosteus-aculeatus": "Specie protetta in Veneto (Reg. reg. 1/2023, art. 29): va sempre rilasciata.",
    "knipowitschia-panizzae": "Specie protetta in Veneto (Reg. reg. 1/2023, art. 29): va sempre rilasciata.",
    "aphanius-fasciatus": "Specie protetta in Veneto (Reg. reg. 1/2023, art. 29) e dalla Convenzione di Berna: va sempre rilasciata.",
    "anguilla-anguilla": "Pesca sportiva dell'anguilla vietata nel 2026 (Reg. UE 2026/266, DM MASAF 4/3/2026). Specie in pericolo critico: rilasciala subito.",
}
RILASCIO = {   # arancione: nessun divieto specifico, ma va rimesso in acqua
    "hippocampus-guttulatus": "Cavalluccio: specie tutelata (CITES, Lista Rossa). Non si tocca e non si porta a casa.",
    "hippocampus-hippocampus": "Cavalluccio: specie tutelata (CITES, Lista Rossa). Non si tocca e non si porta a casa.",
    "pteromylaeus-bovinus": "Razza rarissima in Adriatico e in Lista Rossa: rilasciala con cura.",
    "syngnathus-abaster": "Pesce ago in Lista Rossa: rimettilo in acqua.",
    "syngnathus-taenionotus": "Pesce ago in Lista Rossa: rimettilo in acqua.",
    "syngnathus-tenuirostris": "Pesce ago in Lista Rossa: rimettilo in acqua.",
    "labrus-viridis": "In forte calo in Adriatico (Lista Rossa): meglio rilasciarlo.",
    "pagrus-pagrus": None,   # ha la taglia, resta giallo
    "pomatoschistus-sp": "Ghiozzetti: una delle specie è protetta in Veneto. Rimettili in acqua.",
}
ALIENE = {"gambusia-sp", "carassius-carassius", "lepomis-gibbosus", "pseudorasbora-parva", "rhodeus-amarus"}

# ---------- nomi veneziani (quelli di cui siamo sicuri; gli altri li aggiunge tropss dall'app) ----------
VEN = {"dicentrarchus-labrax": "Branzin", "sparus-aurata": "Orada", "chelon-labrosus": "Bosega", "mugil-cephalus": "Volpina",
       "liza-aurata": "Otregan", "liza-saliens": "Verzelata", "liza-ramada": "Caustelo", "zosterisessor-ophiocephalus": "Go",
       "platichthys-flesus": "Passera", "solea-solea": "Sfogio", "pegusa-impar": "Sfogio", "scophthalmus-maximus": "Rombo",
       "scophthalmus-rhombus": "Soaso", "anguilla-anguilla": "Bisato", "conger-conger": "Grongo", "diplodus-annularis": "Sparo",
       "diplodus-sargus-sargus": "Sargo", "diplodus-vulgaris": "Sargo", "sardina-pilchardus": "Sardela", "engraulis-encrasicolus": "Sardon",
       "sprattus-sprattus": "Papalina", "scomber-scombrus": "Scombro", "scomber-colias": "Lanzardo", "trachurus-trachurus": "Suro",
       "belone-belone": "Bisigola", "atherina-boyeri": "Anguela", "mullus-barbatus": "Barbon", "lithognathus-mormyrus": "Mormora",
       "umbrina-cirrosa": "Ombrina", "sciaena-umbra": "Corbo", "scorpaena-porcus": "Scarpena", "aphanius-fasciatus": "Nono",
       "merlangius-merlangus": "Molo", "echiichthys-vipera": "Ragno", "pagellus-erythrinus": "Arboro", "boops-boops": "Boba",
       "oblada-melanura": "Ociada", "sarpa-salpa": "Sarpa", "pomatoschistus-sp": "Marsion", "knipowitschia-panizzae": "Marsion",
       "arnoglossus-laterna": "Suacia"}

# ---------- forma, segni, ambienti (per l'identificatore) ----------
# forma: fuso (affusolato), alto (ovale, schiacciato ai lati), piatto (sul fondo), serpente, ago (pesci ago, cavallucci), tozzo (testa grossa, sul fondo), razza
G_FORMA = [(r"^(liza|mugil|chelon|dicentrarchus|scomber|trachurus|sardina|engraulis|sprattus|alosa|atherina|belone|hyporhamphus|sphyraena|pomatomus|seriola|coryphaena|lichia|merlangius|salmo|rutilus|pseudorasbora|gambusia|aphanius|spicara|boops|mullus|labrus|symphodus|serranus)", "fuso"),
           (r"^(sparus|diplodus|pagellus|pagrus|oblada|sarpa|spondyliosoma|lithognathus|chromis|lepomis|carassius|rhodeus|trachinotus|balistes|umbrina|sciaena)", "alto"),
           (r"^(solea|pegusa|platichthys|scophthalmus|arnoglossus|bothus)", "piatto"), (r"^(anguilla|conger)", "serpente"),
           (r"^(syngnathus|nerophis|hippocampus)", "ago"), (r"^(pteromylaeus)", "razza"),
           (r"^(gobius|zosterisessor|knipowitschia|pomatoschistus|zebrus|aidablennius|lipophrys|microlipophrys|parablennius|salaria|scorpaena|echiichthys|callionymus|chelidonichthys|phycis|gasterosteus)", "tozzo")]
SEGNI = {  # argento, fasce (verticali), righe (orizzontali), macchia (macchia nera), maculato, rosso, oro, verde, scuro
    "dicentrarchus-labrax": "argento", "sparus-aurata": "argento oro macchia", "chelon-labrosus": "argento righe", "mugil-cephalus": "argento righe",
    "liza-aurata": "argento righe oro", "liza-saliens": "argento righe", "liza-ramada": "argento righe macchia", "zosterisessor-ophiocephalus": "maculato scuro macchia",
    "gobius-niger": "scuro maculato", "gobius-cobitis": "maculato", "gobius-paganellus": "maculato", "platichthys-flesus": "maculato", "solea-solea": "maculato macchia",
    "pegusa-impar": "maculato macchia", "scophthalmus-maximus": "maculato", "scophthalmus-rhombus": "maculato", "arnoglossus-laterna": "maculato", "bothus-podas": "maculato",
    "anguilla-anguilla": "scuro", "conger-conger": "scuro", "diplodus-annularis": "argento macchia oro", "diplodus-sargus-sargus": "argento fasce macchia",
    "diplodus-vulgaris": "argento fasce macchia", "diplodus-puntazzo": "argento fasce macchia", "sardina-pilchardus": "argento", "engraulis-encrasicolus": "argento",
    "sprattus-sprattus": "argento", "alosa-fallax": "argento macchia", "scomber-scombrus": "argento righe verde", "scomber-colias": "argento righe maculato",
    "trachurus-trachurus": "argento", "belone-belone": "argento verde", "hyporhamphus-picarti": "argento", "atherina-boyeri": "argento righe",
    "mullus-barbatus": "rosso", "mullus-surmuletus": "rosso righe", "lithognathus-mormyrus": "argento fasce", "umbrina-cirrosa": "argento righe oro",
    "sciaena-umbra": "scuro oro", "scorpaena-porcus": "scuro maculato", "scorpaena-notata": "rosso maculato macchia", "merlangius-merlangus": "argento macchia",
    "echiichthys-vipera": "maculato", "pagellus-erythrinus": "rosso", "pagrus-pagrus": "rosso", "boops-boops": "argento righe oro", "oblada-melanura": "argento macchia",
    "sarpa-salpa": "argento righe oro", "pomatomus-saltatrix": "argento verde", "lichia-amia": "argento", "trachinotus-ovatus": "argento macchia",
    "seriola-dumerilii": "argento oro", "coryphaena-hipporus": "verde oro", "sphyraena-sphyraena": "argento", "sphyraena-viridensis": "argento fasce",
    "spicara-smaris": "argento macchia", "spondyliosoma-cantharus": "argento righe scuro", "chromis-chromis": "scuro", "balistes-capriscus": "scuro",
    "chelidonichthys-lucerna": "rosso", "phycis-phycis": "scuro", "callionymus-risso": "maculato", "serranus-hepatus": "fasce macchia", "serranus-scriba": "fasce rosso",
    "labrus-viridis": "verde", "symphodus-cinereus": "maculato macchia", "symphodus-doderleini": "righe", "symphodus-mediterraneus": "rosso macchia",
    "symphodus-melops": "verde macchia", "symphodus-ocellatus": "verde macchia", "symphodus-roissali": "verde maculato", "symphodus-rostratus": "verde",
    "symphodus-tinca": "verde righe maculato", "hippocampus-guttulatus": "scuro", "hippocampus-hippocampus": "scuro", "nerophis-maculatus": "verde maculato",
    "nerophis-ophidion": "verde", "syngnathus-abaster": "verde", "syngnathus-acus": "scuro fasce", "syngnathus-taenionotus": "verde", "syngnathus-tenuirostris": "verde",
    "syngnathus-typhle": "verde", "aphanius-fasciatus": "fasce argento", "gambusia-sp": "argento", "gasterosteus-aculeatus": "argento", "knipowitschia-panizzae": "maculato",
    "pomatoschistus-sp": "maculato", "zebrus-zebrus": "fasce", "pteromylaeus-bovinus": "scuro", "carassius-carassius": "oro", "lepomis-gibbosus": "oro macchia",
    "pseudorasbora-parva": "argento righe", "rhodeus-amarus": "argento", "rutilus-aula": "argento rosso", "salmo-trutta-trutta": "maculato rosso",
}
AMB = {   # bocche (dighe e moli), canali, barene (bassi fondali, velme), briccole (pali, rive), mare, valli (acque interne, dolci)
    "dicentrarchus-labrax": "bocche canali briccole", "sparus-aurata": "canali barene briccole bocche", "chelon-labrosus": "canali briccole rive",
    "mugil-cephalus": "canali barene rive", "liza-aurata": "canali barene", "liza-saliens": "barene canali", "liza-ramada": "canali rive valli",
    "zosterisessor-ophiocephalus": "barene", "gobius-niger": "barene canali", "platichthys-flesus": "barene canali", "solea-solea": "canali barene bocche",
    "scophthalmus-maximus": "bocche mare", "scophthalmus-rhombus": "bocche canali", "anguilla-anguilla": "canali valli barene", "conger-conger": "bocche",
    "sardina-pilchardus": "bocche mare", "engraulis-encrasicolus": "bocche mare", "sprattus-sprattus": "bocche mare", "scomber-scombrus": "bocche mare",
    "scomber-colias": "bocche mare", "trachurus-trachurus": "bocche mare", "belone-belone": "bocche canali", "atherina-boyeri": "barene canali rive",
    "mullus-barbatus": "canali bocche", "lithognathus-mormyrus": "bocche mare canali", "umbrina-cirrosa": "bocche mare", "sciaena-umbra": "bocche",
    "scorpaena-porcus": "bocche briccole", "pomatomus-saltatrix": "bocche canali", "lichia-amia": "bocche canali", "trachinotus-ovatus": "bocche mare",
    "seriola-dumerilii": "bocche mare", "boops-boops": "bocche mare", "oblada-melanura": "bocche", "sarpa-salpa": "bocche", "pagellus-erythrinus": "bocche mare",
    "merlangius-merlangus": "bocche mare", "echiichthys-vipera": "bocche mare", "knipowitschia-panizzae": "barene valli", "pomatoschistus-sp": "barene canali",
    "aphanius-fasciatus": "barene valli", "gambusia-sp": "valli", "carassius-carassius": "valli", "lepomis-gibbosus": "valli", "pseudorasbora-parva": "valli",
    "rhodeus-amarus": "valli", "rutilus-aula": "valli", "salmo-trutta-trutta": "valli", "gasterosteus-aculeatus": "valli barene", "alosa-fallax": "bocche canali",
}
def amb_def(id_, sci):
    if id_ in AMB: return AMB[id_].split()
    if re.match(r"^(aidablennius|lipophrys|microlipophrys|parablennius|salaria|symphodus|labrus|serranus|gobius|scorpaena|spondyliosoma|chromis|balistes|phycis|diplodus|pagrus)", id_): return ["bocche", "briccole"]
    if re.match(r"^(syngnathus|nerophis|hippocampus|zebrus|callionymus)", id_): return ["barene", "canali"]
    return ["bocche", "mare"]

# ---------- pesca: mesi in laguna, quota, esche, tecnica, marea, consigliere ----------
# esche (consigliere): verme, crostaceo, pane, artificiale, sabiki, pesce, cozza · posti: bocche, canali, barene, briccole, spiaggia · acqua: sale, cala, stanca, torbida
P = {
 "dicentrarchus-labrax": dict(m="1-12", b="10-3", q="fondo e mezz'acqua", e=["Gamberetto vivo", "Verme coreano", "Minnow e siliconi"], t="Spinning all'alba e al tramonto, oppure a fondo con esca viva dove l'acqua gira.",
   s="Sulle punte delle dighe e allo sbocco dei canali, dove la corrente fa i vortici. Esca vicino al fondo o a mezz'acqua.", i="Gamberetto innescato dalla coda, l'amo esce sul dorso; verme intero a calza.",
   mar="Mangia quando la marea corre forte e quando gira; acqua torbida dopo la pioggia lo rende meno sospettoso.", ce=["crostaceo", "verme", "artificiale", "pesce"], cp=["bocche", "canali", "briccole"], ca=["sale", "cala", "torbida"]),
 "sparus-aurata": dict(m="4-11", b="9-11", q="fondo", e=["Granchio", "Cozza", "Bibi"], t="A fondo con piombo scorrevole, vicino a pali e allevamenti di cozze.",
   s="Vicino alle briccole, ai pali delle cozze e sui fondali di conchiglie. Esca ferma sul fondo.", i="Granchio vivo infilato dal lato della coda; cozza legata con filo elastico.",
   mar="Entra sui bassi fondali con la marea che sale; in autunno esce verso le bocche.", ce=["crostaceo", "cozza", "verme"], cp=["briccole", "canali", "barene"], ca=["sale", "cala"]),
 "chelon-labrosus": dict(m="3-11", b="5-9", q="galla", e=["Pane", "Pastella di pane e formaggio", "Bigattino"], t="Galleggiante leggero o bombarda con pasturazione di pane.",
   s="Lungo le rive e i canali di Venezia, dove arrivano scarti e pane. Esca a galla o pochi cm sotto.", i="Mollica di pane schiacciata sull'amo piccolo; pastella a goccia.",
   mar="Si avvicina alle rive con la marea che sale.", ce=["pane"], cp=["canali", "briccole"], ca=["sale", "stanca"]),
 "mugil-cephalus": dict(m="3-11", b="5-9", q="galla", e=["Pane", "Pastella", "Bigattino"], t="Galleggiante leggero con pasturazione; d'estate anche a fondo con pastella.",
   s="Canali con poca corrente e rive. Esca a galla o a mezz'acqua.", i="Mollica pressata, amo piccolo.", mar="Più attivo con l'acqua che si muove poco.", ce=["pane"], cp=["canali", "barene"], ca=["stanca", "sale"]),
 "liza-aurata": dict(m="3-11", b="5-9", q="galla", e=["Pane", "Pastella", "Bigattino"], t="Galleggiante leggero o bombarda.", s="Canali e bassi fondali.", i="Pane pressato su amo piccolo.",
   mar="Segue la marea che sale sulle velme.", ce=["pane"], cp=["canali", "barene"], ca=["sale"]),
 "liza-saliens": dict(m="3-11", b="5-9", q="galla", e=["Pane", "Pastella", "Bigattino"], t="Galleggiante leggero.", s="Bassi fondali e canali secondari.", i="Pane pressato, amo piccolo.",
   mar="Entra sulle velme con la marea che sale.", ce=["pane"], cp=["barene", "canali"], ca=["sale"]),
 "liza-ramada": dict(m="1-12", b="4-10", q="galla", e=["Pane", "Pastella", "Bigattino"], t="Galleggiante e pasturazione; tollera anche l'acqua dolce.", s="Rive, canali interni e foci.", i="Pane pressato.",
   mar="Poco legato alla marea.", ce=["pane"], cp=["canali", "briccole"], ca=["stanca", "torbida"]),
 "zosterisessor-ophiocephalus": dict(m="3-10", b="4-6,9-10", q="fondo", e=["Verme", "Gamberetto", "Pezzetto di pesce"], t="A fondo con amo piccolo, quasi fermo; tradizionalmente con le chebe da go.",
   s="Fondali fangosi e di alghe vicino alle barene e alle velme. Esca appoggiata sul fondo.", i="Pezzetto di verme che copre tutto l'amo.", mar="Abbocca bene con la marea che cala.",
   ce=["verme", "crostaceo"], cp=["barene"], ca=["cala", "stanca"]),
 "platichthys-flesus": dict(m="11-4", b="12-3", q="fondo", e=["Verme", "Cozza", "Gamberetto"], t="A fondo con terminale lungo, recuperando piano ogni tanto.", s="Fondali sabbiosi e fangosi nei canali e vicino alle bocche.",
   i="Verme intero a calza.", mar="Meglio con la marea che entra.", ce=["verme", "cozza"], cp=["canali", "barene", "bocche"], ca=["sale"]),
 "solea-solea": dict(m="10-4", b="11-2", q="fondo", e=["Verme", "Verme coreano", "Cozza"], t="A fondo con piombo, di notte, esca ferma.", s="Fondali sabbiosi verso le bocche e i canali grandi.",
   i="Verme a calza su amo fine.", mar="Si muove di notte con la marea che sale.", ce=["verme"], cp=["canali", "bocche", "spiaggia"], ca=["sale", "torbida"]),
 "pegusa-impar": dict(m="10-4", b="11-2", q="fondo", e=["Verme", "Cozza", "Gamberetto"], t="A fondo di notte.", s="Fondali sabbiosi vicino alle bocche.", i="Verme a calza.", mar="Notte, marea che sale.",
   ce=["verme"], cp=["bocche", "spiaggia"], ca=["sale"]),
 "scophthalmus-rhombus": dict(m="4-10", b="5-7", q="fondo", e=["Pesciolino vivo", "Striscia di pesce", "Gamberetto"], t="A fondo o con esca viva trascinata piano.", s="Fondali sabbiosi alle bocche.",
   i="Pesciolino agganciato dalle labbra.", mar="Caccia con la marea che corre.", ce=["pesce", "crostaceo"], cp=["bocche", "spiaggia"], ca=["sale", "cala"]),
 "scophthalmus-maximus": dict(m="4-10", b="5-7", q="fondo", e=["Pesciolino vivo", "Striscia di pesce", "Calamaro"], t="Esca viva sul fondo.", s="Sabbia e ghiaia fuori dalle bocche.",
   i="Pesciolino dalle labbra.", mar="Marea che corre.", ce=["pesce"], cp=["bocche", "spiaggia"], ca=["sale", "cala"]),
 "anguilla-anguilla": dict(m="5-10", b="", q="fondo", e=["—", "—", "—"], t="Pesca vietata nel 2026: se abbocca, slama in acqua e rilascia.", s="Canali e fondali fangosi.", i="—",
   mar="Di notte.", ce=[], cp=[], ca=[]),
 "conger-conger": dict(m="1-12", b="10-3", q="fondo", e=["Sardina", "Calamaro", "Seppia"], t="A fondo di notte tra i massi, terminale robusto.", s="Massi delle dighe alle bocche di porto.",
   i="Trancio di sardina o striscia di calamaro.", mar="Notte, marea stanca o che inizia a girare.", ce=["pesce"], cp=["bocche"], ca=["stanca"]),
 "diplodus-annularis": dict(m="4-11", b="6-9", q="fondo e mezz'acqua", e=["Cozza", "Verme", "Gamberetto"], t="Bolognese o fondo leggero vicino ai massi e ai pali.", s="Dighe, pali e fondali con alghe.",
   i="Pezzetto di cozza o verme su amo piccolo.", mar="Marea che si muove.", ce=["cozza", "verme", "crostaceo"], cp=["bocche", "briccole"], ca=["sale", "cala"]),
 "diplodus-sargus-sargus": dict(m="1-12", b="9-12", q="fondo tra i massi", e=["Cozza", "Granchio", "Verme"], t="Bolognese o a fondo tra i massi, alba e tramonto.", s="Massi delle dighe con acqua mossa.",
   i="Granchietto o cozza.", mar="Mare un po' mosso che smuove il fondo.", ce=["cozza", "crostaceo", "verme"], cp=["bocche"], ca=["sale", "cala", "torbida"]),
 "diplodus-vulgaris": dict(m="4-11", b="9-11", q="fondo tra i massi", e=["Cozza", "Verme", "Gamberetto"], t="Bolognese vicino alle dighe.", s="Dighe e massi.", i="Cozza o verme.",
   mar="Acqua che si muove.", ce=["cozza", "verme", "crostaceo"], cp=["bocche"], ca=["sale", "cala"]),
 "diplodus-puntazzo": dict(m="4-11", b="9-11", q="fondo tra i massi", e=["Cozza", "Granchio", "Alghe"], t="Fondo leggero tra i massi.", s="Dighe con alghe.", i="Cozza.", mar="Acqua mossa.",
   ce=["cozza", "crostaceo"], cp=["bocche"], ca=["sale", "cala"]),
 "sardina-pilchardus": dict(m="4-10", b="5-8", q="mezz'acqua", e=["Sabiki", "—", "—"], t="Sabiki dalle dighe, di notte o all'alba.", s="Bocche di porto e mare vicino.", i="Sabiki senza esca.",
   mar="Entra con la marea che sale.", ce=["sabiki"], cp=["bocche", "spiaggia"], ca=["sale"]),
 "engraulis-encrasicolus": dict(m="4-9", b="5-7", q="mezz'acqua", e=["Sabiki", "—", "—"], t="Sabiki.", s="Davanti alle bocche.", i="Sabiki.", mar="Notte e alba.", ce=["sabiki"], cp=["bocche"], ca=["sale"]),
 "sprattus-sprattus": dict(m="11-3", b="12-2", q="mezz'acqua", e=["Sabiki", "—", "—"], t="Sabiki.", s="Bocche e mare vicino d'inverno.", i="Sabiki.", mar="Marea che sale.", ce=["sabiki"], cp=["bocche"], ca=["sale"]),
 "scomber-scombrus": dict(m="5-10", b="6-9", q="mezz'acqua", e=["Piume (sabiki)", "Striscia di pesce", "Ondulante piccolo"], t="Canna con le piume o traina lenta.", s="Fuori dalle bocche, sui branchi che cacciano.",
   i="Striscia di sgombro o sardina.", mar="Alba e tramonto.", ce=["sabiki", "artificiale", "pesce"], cp=["bocche"], ca=["sale", "cala"]),
 "scomber-colias": dict(m="6-10", b="7-9", q="mezz'acqua", e=["Piume (sabiki)", "Striscia di pesce", "Ondulante piccolo"], t="Piume o traina lenta.", s="Fuori dalle bocche.", i="Striscia di pesce.",
   mar="Alba e tramonto.", ce=["sabiki", "artificiale", "pesce"], cp=["bocche"], ca=["sale"]),
 "trachurus-trachurus": dict(m="5-10", b="7-9", q="mezz'acqua", e=["Sabiki", "Striscia di pesce", "Piccoli artificiali"], t="Sabiki dalle dighe.", s="Dighe e moli delle bocche, anche di notte sotto le luci.",
   i="Sabiki o pezzetto di pesce.", mar="Alba e tramonto.", ce=["sabiki", "artificiale", "pesce"], cp=["bocche"], ca=["sale", "cala"]),
 "belone-belone": dict(m="3-6", b="3-4", q="galla", e=["Striscia di pesce", "Ondulante sottile", "Galleggiante con filetto"], t="Galleggiante a pelo d'acqua o spinning veloce in superficie.", s="Bocche e canali grandi, a galla.",
   i="Striscia sottile di sardina.", mar="Marea che entra; di notte attirata dalle luci.", ce=["pesce", "artificiale"], cp=["bocche", "canali"], ca=["sale"]),
 "atherina-boyeri": dict(m="1-12", b="3-6", q="galla", e=["Pastella", "Bigattino", "—"], t="Canna fissa con amo piccolissimo, o bilancia.", s="Rive e canali, a pelo d'acqua.", i="Pastella piccola.",
   mar="Sempre presente.", ce=["pane"], cp=["canali", "briccole", "barene"], ca=["stanca", "sale"]),
 "mullus-barbatus": dict(m="6-11", b="8-10", q="fondo", e=["Verme", "Gamberetto", "—"], t="A fondo con amo piccolo.", s="Fondali sabbiosi e fangosi nei canali e verso le bocche.", i="Pezzetto di verme.",
   mar="Di giorno, acqua che si muove.", ce=["verme"], cp=["canali", "bocche"], ca=["sale", "cala"]),
 "mullus-surmuletus": dict(m="6-11", b="8-10", q="fondo", e=["Verme", "Gamberetto", "—"], t="A fondo vicino ai massi.", s="Fondali misti vicino alle dighe.", i="Verme.", mar="Di giorno.",
   ce=["verme"], cp=["bocche"], ca=["sale"]),
 "lithognathus-mormyrus": dict(m="5-10", b="6-9", q="fondo", e=["Verme", "Bibi", "Cannolicchio"], t="Surfcasting dalla spiaggia, al tramonto e di notte.", s="Spiagge del Lido e di Pellestrina, canali sabbiosi.",
   i="Verme intero.", mar="Un po' di onda e marea che sale.", ce=["verme"], cp=["spiaggia", "bocche"], ca=["sale", "torbida"]),
 "umbrina-cirrosa": dict(m="5-11", b="9-11", q="fondo", e=["Granchio", "Bibi", "Verme"], t="A fondo o surfcasting, di notte.", s="Dighe e spiagge vicino alle bocche, acqua mossa.", i="Granchio intero o bibi.",
   mar="Mareggiate e acqua torbida.", ce=["crostaceo", "verme"], cp=["bocche", "spiaggia"], ca=["torbida", "sale"]),
 "sciaena-umbra": dict(m="5-10", b="6-9", q="fondo tra i massi", e=["Gamberetto vivo", "Granchio", "Verme"], t="Fondo tra i massi al tramonto.", s="Anfratti delle dighe.", i="Gamberetto vivo.",
   mar="Tramonto e notte.", ce=["crostaceo", "verme"], cp=["bocche"], ca=["stanca", "cala"]),
 "scorpaena-porcus": dict(m="1-12", b="4-9", q="fondo tra i massi", e=["Gamberetto", "Pezzo di pesce", "Verme"], t="A fondo tra i sassi, amo robusto.", s="Massi delle dighe e pali.", i="Pezzo di pesce.",
   mar="Notte o crepuscolo.", ce=["crostaceo", "pesce"], cp=["bocche", "briccole"], ca=["stanca"]),
 "merlangius-merlangus": dict(m="11-3", b="12-2", q="fondo", e=["Striscia di pesce", "Verme", "Gamberetto"], t="Bolentino o fondo dalle dighe.", s="Bocche e mare vicino d'inverno.", i="Striscia di pesce.",
   mar="Marea che sale.", ce=["pesce", "verme"], cp=["bocche"], ca=["sale"]),
 "pagellus-erythrinus": dict(m="5-10", b="6-9", q="fondo", e=["Verme", "Gamberetto", "Calamaro"], t="Bolentino leggero.", s="Fuori dalle bocche su fondali misti.", i="Verme o striscia di calamaro.",
   mar="Di giorno.", ce=["verme", "crostaceo"], cp=["bocche"], ca=["sale", "cala"]),
 "boops-boops": dict(m="4-10", b="6-9", q="mezz'acqua", e=["Bigattino", "Pastella", "Pezzetto di gamberetto"], t="Bolognese leggera con pasturazione.", s="Dighe e moli delle bocche.", i="Bigattino su amo piccolo.",
   mar="Di giorno, acqua limpida.", ce=["pane", "crostaceo"], cp=["bocche"], ca=["sale", "stanca"]),
 "oblada-melanura": dict(m="5-10", b="6-9", q="galla e mezz'acqua", e=["Pane", "Bigattino", "Gamberetto"], t="Bolognese leggera a galla, con pasturazione.", s="Dighe con acqua limpida e mossa.", i="Mollica o bigattino.",
   mar="Tramonto, mare un po' mosso.", ce=["pane", "crostaceo"], cp=["bocche"], ca=["sale", "cala"]),
 "sarpa-salpa": dict(m="5-10", b="6-9", q="mezz'acqua", e=["Alghe", "Pane", "Pastella"], t="Galleggiante con alga o pane vicino ai massi.", s="Massi delle dighe con alghe.", i="Ciuffo d'alga verde legato sull'amo.",
   mar="Di giorno.", ce=["pane"], cp=["bocche"], ca=["stanca", "sale"]),
 "pomatomus-saltatrix": dict(m="7-11", b="9-10", q="galla e mezz'acqua", e=["Artificiali di superficie", "Pesce vivo", "Ondulante"], t="Spinning veloce con cavetto d'acciaio.", s="Bocche di porto, dove inseguono cefali e acciughe.",
   i="Cefaletto vivo con cavetto.", mar="Alba e tramonto, marea che corre.", ce=["artificiale", "pesce"], cp=["bocche", "canali"], ca=["sale", "cala"]),
 "lichia-amia": dict(m="7-10", b="8-9", q="mezz'acqua", e=["Pesce vivo", "Minnow", "Ondulante"], t="Esca viva o spinning.", s="Bocche e canali grandi.", i="Cefaletto vivo.", mar="Marea che corre.",
   ce=["pesce", "artificiale"], cp=["bocche", "canali"], ca=["sale", "cala"]),
 "trachinotus-ovatus": dict(m="7-10", b="8-9", q="galla", e=["Piccoli artificiali", "Striscia di pesce", "Gamberetto"], t="Spinning leggero.", s="Bocche e spiagge.", i="Striscia di pesce.", mar="Di giorno.",
   ce=["artificiale", "pesce"], cp=["bocche", "spiaggia"], ca=["sale"]),
 "seriola-dumerilii": dict(m="7-10", b="8-9", q="mezz'acqua", e=["Pesce vivo", "Jig", "Minnow"], t="Esca viva o jig fuori dalle bocche.", s="Mare aperto davanti alle dighe.", i="Sugarello vivo.", mar="Corrente forte.",
   ce=["pesce", "artificiale"], cp=["bocche"], ca=["sale", "cala"]),
 "echiichthys-vipera": dict(m="5-9", b="", q="fondo", e=["—", "—", "—"], t="Non si cerca: abbocca per caso a fondo. Spine velenose sulla prima dorsale e sull'opercolo: maneggiala con la pinza.", s="Fondali sabbiosi.", i="—",
   mar="—", ce=[], cp=[], ca=[]),
 "gobius-niger": dict(m="3-10", b="4-6", q="fondo", e=["Verme", "Gamberetto", "—"], t="A fondo con amo piccolo.", s="Fondali fangosi e di alghe.", i="Pezzetto di verme.", mar="Marea che cala.",
   ce=["verme"], cp=["barene", "canali"], ca=["cala"]),
 "spondyliosoma-cantharus": dict(m="5-10", b="6-9", q="mezz'acqua", e=["Verme", "Gamberetto", "Pastella"], t="Bolognese vicino ai massi.", s="Dighe.", i="Verme.", mar="Di giorno.", ce=["verme", "crostaceo"], cp=["bocche"], ca=["sale"]),
 "chelidonichthys-lucerna": dict(m="10-4", b="11-2", q="fondo", e=["Verme", "Gamberetto", "Striscia di pesce"], t="A fondo o bolentino.", s="Fondali sabbiosi fuori dalle bocche.", i="Verme o gamberetto.", mar="Marea che si muove.",
   ce=["verme", "crostaceo"], cp=["bocche"], ca=["sale"]),
}
def rng(s):
    out = set()
    for part in (s or "").split(","):
        if not part: continue
        a, b = (part.split("-") + [part])[:2]; a, b = int(a), int(b)
        k = a
        while True:
            out.add(k)
            if k == b: break
            k = k % 12 + 1
    return sorted(out)

# ---------- riconoscimento: 3 tratti e sosia ----------
TR = {
 "dicentrarchus-labrax": (["Corpo argento slanciato, dorso grigio-azzurro", "Due pinne dorsali ben separate", "Macchia scura sull'opercolo"], [("sparus-aurata", "l'orata è alta e ha la fascia d'oro tra gli occhi")]),
 "sparus-aurata": (["Corpo alto e compresso", "Fascia dorata tra gli occhi", "Macchia nera all'inizio della linea laterale"], [("diplodus-sargus-sargus", "il sarago ha fasce verticali scure e la macchia sulla coda")]),
 "chelon-labrosus": (["Labbro superiore molto spesso, con papille", "Righe grigie lungo i fianchi", "Bocca piccola e larga"], [("mugil-cephalus", "la volpina ha la palpebra adiposa che copre l'occhio"), ("liza-aurata", "l'otregan ha una macchia dorata sull'opercolo")]),
 "mugil-cephalus": (["Palpebra adiposa trasparente che copre gran parte dell'occhio", "Testa larga e piatta", "È il cefalo più grande"], [("chelon-labrosus", "la bosega ha il labbro spesso")]),
 "liza-aurata": (["Macchia dorata sull'opercolo", "Pinne pettorali lunghe", "Righe grigie sui fianchi"], [("liza-saliens", "la verzelata ha più macchie dorate e muso più appuntito")]),
 "liza-saliens": (["Muso appuntito", "Piccole macchie dorate sul capo", "Taglia più piccola degli altri cefali"], [("liza-aurata", "l'otregan ha una macchia dorata grande sull'opercolo")]),
 "liza-ramada": (["Labbra sottili", "Macchia nera alla base della pinna pettorale", "Fianchi argentei con righe grigie"], [("mugil-cephalus", "la volpina ha la palpebra adiposa")]),
 "zosterisessor-ophiocephalus": (["Testa grossa e larga", "Due macchie scure: coda e base della pettorale", "Pinne ventrali unite a ventosa"], [("gobius-niger", "il ghiozzo nero è più piccolo e scuro, senza le due macchie")]),
 "platichthys-flesus": (["Occhi sul lato destro", "Fila di tubercoli ruvidi lungo la linea laterale", "Puntini arancioni sul dorso"], [("solea-solea", "la sogliola ha il muso arrotondato e la macchia nera sulla pettorale")]),
 "solea-solea": (["Corpo ovale, occhi sul lato destro", "Muso arrotondato", "Macchia nera sulla punta della pinna pettorale"], [("pegusa-impar", "la sogliola adriatica ha la macchia al centro della pettorale")]),
 "pegusa-impar": (["Occhi sul lato destro", "Macchia nera al centro della pettorale destra", "Narice del lato cieco dilatata"], [("solea-solea", "la sogliola comune ha la macchia sulla punta della pettorale")]),
 "scophthalmus-maximus": (["Pesce piatto molto largo, occhi a sinistra", "Tubercoli ossei sul dorso (si sentono al tatto)", "Colore sabbia mimetico"], [("scophthalmus-rhombus", "il soaso è liscio e ha la 'barba' di raggi davanti")]),
 "scophthalmus-rhombus": (["Pesce piatto con occhi a sinistra", "Pelle liscia, senza tubercoli", "Primi raggi della dorsale liberi (la 'barba')"], [("scophthalmus-maximus", "il rombo ha i tubercoli ossei")]),
 "anguilla-anguilla": (["Corpo a serpente, pelle viscida", "Mandibola più lunga della mascella", "Pinna dorsale che inizia lontano dalla testa"], [("conger-conger", "il grongo ha la dorsale che inizia sopra le pettorali e la mascella più lunga")]),
 "conger-conger": (["Corpo a serpente grosso, grigio scuro", "Dorsale che inizia quasi sopra le pettorali", "Mascella superiore più lunga"], [("anguilla-anguilla", "il bisato ha la dorsale che parte più indietro")]),
 "diplodus-annularis": (["Piccolo sarago con anello nero sulla coda", "Pinne ventrali gialle", "Corpo argento con riflessi dorati"], [("diplodus-vulgaris", "il sarago fasciato ha due fasce nere, una sulla nuca")]),
 "diplodus-sargus-sargus": (["Fasce verticali scure sottili", "Macchia nera sul peduncolo della coda", "Corpo alto argentato"], [("diplodus-vulgaris", "il fasciato ha una banda nera larga sulla nuca"), ("diplodus-puntazzo", "il pizzuto ha il muso appuntito")]),
 "diplodus-vulgaris": (["Fascia nera larga sulla nuca", "Fascia nera sulla coda", "Corpo argento con righe sottili"], [("diplodus-sargus-sargus", "il sarago maggiore ha molte fasce sottili")]),
 "diplodus-puntazzo": (["Muso appuntito con denti a incisivo", "Fasce verticali scure alternate", "Macchia scura sulla coda"], [("diplodus-sargus-sargus", "il sarago maggiore ha il muso più corto")]),
 "sardina-pilchardus": (["Pesce azzurro con puntini scuri sui fianchi", "Opercolo con striature", "Ventre con carena"], [("sprattus-sprattus", "la papalina è più piccola e ha la carena tagliente"), ("engraulis-encrasicolus", "il sardon ha la bocca enorme che arriva oltre l'occhio")]),
 "engraulis-encrasicolus": (["Bocca grandissima che arriva oltre l'occhio", "Muso sporgente", "Fascia argentea sui fianchi"], [("sardina-pilchardus", "la sardela ha la bocca piccola")]),
 "sprattus-sprattus": (["Piccolo pesce azzurro", "Carena tagliente sul ventre", "Senza puntini sui fianchi"], [("sardina-pilchardus", "la sardela ha i puntini scuri")]),
 "scomber-scombrus": (["Dorso verde-blu con righe ondulate nere", "Ventre bianco senza macchie", "Pinnule dietro dorsale e anale"], [("scomber-colias", "il lanzardo ha il ventre con puntini grigi")]),
 "scomber-colias": (["Righe ondulate sul dorso", "Ventre con piccole macchie grigie", "Occhio grande"], [("scomber-scombrus", "lo scombro ha il ventre pulito")]),
 "trachurus-trachurus": (["Fila di scudetti duri lungo il fianco", "Occhio grande", "Macchia scura sull'opercolo"], [("scomber-scombrus", "lo scombro non ha gli scudetti e ha righe sul dorso")]),
 "belone-belone": (["Becco lunghissimo pieno di denti", "Corpo sottile verde-azzurro", "Lisca verde (si vede cucinandola)"], [("hyporhamphus-picarti", "il mezzobecco ha solo la mandibola lunga")]),
 "atherina-boyeri": (["Pesciolino trasparente", "Striscia argentea lungo il fianco", "Occhio grande, bocca rivolta in alto"], [("sardina-pilchardus", "la sardela è più alta e senza la striscia")]),
 "mullus-barbatus": (["Due barbigli sotto il mento", "Profilo della testa quasi verticale", "Colore rosa senza righe"], [("mullus-surmuletus", "la triglia di scoglio ha righe gialle e il muso meno ripido")]),
 "mullus-surmuletus": (["Due barbigli lunghi", "Righe gialle lungo il fianco", "Prima dorsale con striature"], [("mullus-barbatus", "il barbon è rosa uniforme")]),
 "lithognathus-mormyrus": (["Muso appuntito", "10–12 strisce verticali grigie sottili", "Fianchi argentei"], [("diplodus-sargus-sargus", "il sargo ha la macchia nera sulla coda")]),
 "umbrina-cirrosa": (["Barbiglio corto sotto il mento", "Linee oblique dorate sui fianchi", "Corpo argento alto"], [("sciaena-umbra", "il corbo è scuro e senza barbiglio")]),
 "sciaena-umbra": (["Corpo bruno scuro con riflessi dorati", "Pinne ventrali e anale nere con bordo bianco", "Senza barbiglio"], [("umbrina-cirrosa", "l'ombrina ha il barbiglio")]),
 "scorpaena-porcus": (["Testa con spine e tentacoli sopra gli occhi", "Colore mimetico bruno", "Spine velenose: usa la pinza"], [("scorpaena-notata", "lo scorfanotto ha la macchia scura sulla dorsale e tentacoli piccoli")]),
 "echiichthys-vipera": (["Piccola, color sabbia, occhi in alto", "Prima dorsale nera con spine velenose", "Bocca rivolta in alto"], [("callionymus-risso", "il dragoncello è piatto e senza dorsale nera")]),
 "pagellus-erythrinus": (["Corpo rosato", "Muso appuntito", "Piccola macchia rossa sull'opercolo"], [("pagrus-pagrus", "il pagro è più alto e con la coda con punte bianche")]),
 "boops-boops": (["Occhio grandissimo", "3–4 righe dorate lungo il fianco", "Corpo affusolato"], [("sarpa-salpa", "la sarpa ha righe dorate più nette e muso più corto")]),
 "oblada-melanura": (["Grande macchia nera bordata di bianco sulla coda", "Occhio grande", "Corpo argento"], [("diplodus-annularis", "lo sparo ha l'anello nero ma pinne ventrali gialle")]),
 "sarpa-salpa": (["Righe dorate lungo i fianchi", "Occhio giallo", "Bocca piccola"], [("boops-boops", "la boba ha l'occhio molto più grande")]),
 "merlangius-merlangus": (["Tre pinne dorsali", "Macchia scura alla base della pettorale", "Corpo allungato argento"], [("phycis-phycis", "la musdea è bruna con barbiglio")]),
 "pomatomus-saltatrix": (["Dorso verde-azzurro, ventre argento", "Denti taglienti", "Coda forcuta grande"], [("lichia-amia", "la leccia ha la linea laterale a S")]),
 "lichia-amia": (["Linea laterale a forma di S", "Corpo alto e compresso argentato", "Coda forcuta"], [("trachinotus-ovatus", "la leccia stella ha macchie nere sui fianchi")]),
}
GRP_TR = [
 (r"^(aidablennius|lipophrys|microlipophrys|parablennius|salaria)", (["Corpo nudo senza scaglie, viscido", "Testa con tentacoli sopra gli occhi", "Una sola dorsale lunga"], "le altre bavose: guarda i tentacoli e i colori della testa")),
 (r"^(symphodus|labrus)", (["Labbra carnose", "Colori vivaci che cambiano tra maschio e femmina", "Dorsale lunga con spine"], "gli altri tordi: guarda le macchie su coda e pettorali")),
 (r"^(syngnathus|nerophis)", (["Corpo a bastoncino con anelli ossei", "Muso a tubo", "Nuota dritto tra le alghe"], "gli altri pesci ago: guarda la lunghezza del muso")),
 (r"^(hippocampus)", (["Testa piegata come un cavallo", "Coda prensile", "Corpo con anelli ossei"], "l'altro cavalluccio: guarda il muso corto o lungo")),
 (r"^(gobius|pomatoschistus|knipowitschia|zebrus)", (["Pinne ventrali unite a ventosa", "Due dorsali separate", "Vive appoggiato sul fondo"], "gli altri ghiozzi: guarda macchie e bande sulla prima dorsale")),
]

# ---------- tavola ----------
# indice gastronomico 0–5 e preparazione tipica veneziana
CU = {
 "dicentrarchus-labrax": (5, "Branzin al forno con patate o al sale; crudo se freschissimo."),
 "sparus-aurata": (5, "Orada al forno o ai ferri con olio e limone."),
 "chelon-labrosus": (3, "Bosega ai ferri, appena pescata in acque pulite."),
 "mugil-cephalus": (3, "Volpina ai ferri; le uova diventano bottarga."),
 "liza-aurata": (3, "Otregan ai ferri o in saor."), "liza-saliens": (3, "Verzelata ai ferri."), "liza-ramada": (2, "Caustelo ai ferri, solo se pescato in acqua pulita."),
 "zosterisessor-ophiocephalus": (4, "Il risotto de go di Burano: il brodo si fa con i go, poi si filtra."),
 "platichthys-flesus": (4, "Passera fritta o in tecia."), "solea-solea": (5, "Sfogi in saor, oppure alla mugnaia."), "pegusa-impar": (4, "Sfogi fritti o in saor."),
 "scophthalmus-maximus": (5, "Rombo al forno con patate."), "scophthalmus-rhombus": (5, "Soaso al forno."),
 "anguilla-anguilla": (0, "Tradizione: bisato sull'ara a Murano e in tecia. Oggi la pesca sportiva è vietata."),
 "conger-conger": (2, "In brodetto o in umido."),
 "diplodus-annularis": (3, "Sparetti fritti."), "diplodus-sargus-sargus": (4, "Sargo ai ferri o al forno."), "diplodus-vulgaris": (4, "Ai ferri."), "diplodus-puntazzo": (4, "Ai ferri."),
 "sardina-pilchardus": (5, "Sarde in saor: fritte, poi con cipolla, aceto, uvetta e pinoli. Piatto del Redentore."),
 "engraulis-encrasicolus": (5, "Sardoni fritti o marinati."), "sprattus-sprattus": (4, "Papaline fritte."),
 "scomber-scombrus": (4, "Scombro ai ferri o in saor."), "scomber-colias": (4, "Ai ferri."), "trachurus-trachurus": (3, "Suri fritti o in saor."),
 "belone-belone": (3, "Bisigola fritta o in umido: la lisca verde non è un problema."),
 "atherina-boyeri": (4, "Anguele fritte, tutte intere."), "mullus-barbatus": (5, "Barboni fritti o in tecia."), "mullus-surmuletus": (5, "Fritte o alla livornese."),
 "lithognathus-mormyrus": (4, "Ai ferri o in guazzetto."), "umbrina-cirrosa": (5, "Al forno o al cartoccio."), "sciaena-umbra": (4, "Al forno."),
 "scorpaena-porcus": (4, "In brodetto o per la zuppa di pesce."), "merlangius-merlangus": (3, "Fritto o lesso."),
 "pagellus-erythrinus": (4, "Arbori al forno o fritti."), "boops-boops": (2, "Fritta."), "oblada-melanura": (3, "Ai ferri."), "sarpa-salpa": (1, "Poco pregiata: a volte ha un sapore forte."),
 "pomatomus-saltatrix": (3, "Da mangiare freschissimo, al forno o ai ferri."), "lichia-amia": (4, "In tranci ai ferri."), "trachinotus-ovatus": (3, "Ai ferri."),
 "seriola-dumerilii": (5, "Crudo o in tranci."), "echiichthys-vipera": (2, "Si usa in zuppa, togliendo le spine."), "gobius-niger": (3, "Nel brodo per il risotto, come il go."),
 "pomatoschistus-sp": (0, "Ghiozzetti protetti: non si mangiano."), "spondyliosoma-cantharus": (3, "Ai ferri."), "chelidonichthys-lucerna": (4, "In brodetto o al forno."),
 "pagrus-pagrus": (5, "Al forno."), "phycis-phycis": (3, "In umido."), "coryphaena-hipporus": (4, "In tranci."), "sphyraena-sphyraena": (3, "In tranci ai ferri."),
}
CUR = {   # curiosità dialettali e storiche (dove le conosciamo)
 "zosterisessor-ophiocephalus": "Il go è il pesce del risotto di Burano: i pescatori lo prendevano con le chebe, piccole nasse di rete.",
 "anguilla-anguilla": "Il bisato sull'ara era il piatto della vigilia di Natale a Murano: si cuoceva sul piano caldo delle fornaci del vetro.",
 "sardina-pilchardus": "Le sarde in saor nascono come cibo dei marinai: cipolla e aceto conservavano il pesce durante i viaggi.",
 "solea-solea": "Gli sfogi in saor sono la versione più fine del saor veneziano.",
 "belone-belone": "La guida la chiama col nome locale bisigola: ha la lisca verde per un pigmento naturale, la biliverdina.",
 "mugil-cephalus": "Volpina è il nome lagunare riportato anche dalla guida dell'Università di Padova.",
 "liza-aurata": "Otregan è il nome lagunare riportato dalla guida dell'Università di Padova.",
 "liza-saliens": "Verzelata è il nome lagunare riportato dalla guida dell'Università di Padova.",
 "liza-ramada": "Caustelo è il nome lagunare riportato dalla guida dell'Università di Padova.",
 "platichthys-flesus": "Le passere si pescavano anche con la 'canna da passarini', uno degli attrezzi tradizionali ancora ammessi in laguna.",
 "pomatoschistus-sp": "Marsion è il nome veneziano dei ghiozzetti, piccoli pesci delle velme.",
 "atherina-boyeri": "Le anguele erano il fritto povero della laguna, pescate con la bilancia lungo le rive.",
}

def nome_cap(s): return s[:1].upper() + s[1:] if s else s

out = []
for s in CAT["specie"]:
    i = s["id"]; sci = s["sci"]
    forma = next((f for r, f in G_FORMA if re.match(r, i)), "fuso")
    if i.startswith("hippocampus"): forma = "ago"
    d = {"id": i, "sci": sci, "it": s["nome"], "alt": s.get("altri_nomi", []), "ven": VEN.get(i, ""), "foto": s["foto"],
         "forma": forma, "segni": SEGNI.get(i, "").split(), "amb": amb_def(i, sci), "lag": {"dicentrarchus-labrax": "comune"}.get(i) or s.get("in_laguna") or "presente", "max": s.get("taglia_max_cm")}
    # semaforo legale
    if i in PROTETTE: d["leg"] = {"c": "rosso", "t": PROTETTE[i]}
    elif RILASCIO.get(i): d["leg"] = {"c": "arancio", "t": RILASCIO[i]}
    elif i in TAGLIA: d["leg"] = {"c": "giallo", "min": TAGLIA[i], "t": f"Taglia minima {TAGLIA[i]} cm (Reg. UE 2019/1241). Sotto misura va rilasciato subito."}
    elif i in ALIENE: d["leg"] = {"c": "verde", "t": "Specie aliena: non va mai liberata in altre acque. Non concorre ai limiti di cattura."}
    else: d["leg"] = {"c": "verde", "t": "Nessuna taglia minima. Rispetta il limite di 5 kg di pesce al giorno (Veneto)."}
    p = P.get(i)
    if p:
        d.update(mesi=rng(p["m"]), best=rng(p["b"]), q=p["q"], esche=[x for x in p["e"] if x != "—"], tec=p["t"], dove=p["s"], inn=p["i"], marea=p["mar"],
                 ce=p["ce"], cp=p["cp"], ca=p["ca"])
    else:
        resid = d["lag"] in ("abbondante", "comune")
        d.update(mesi=list(range(1, 13)) if resid else [5, 6, 7, 8, 9, 10], best=[], tec="Non è una preda della pesca sportiva: se capita, rimettilo in acqua.")
    t = TR.get(i)
    if t: d["tratti"] = t[0]; d["sosia"] = [{"id": a, "t": b} for a, b in t[1]]
    else:
        g = next((v for r, v in GRP_TR if re.match(r, i)), None)
        if g: d["tratti"] = g[0]; d["sosiaG"] = g[1]
    cu = CU.get(i)
    d["cu"] = cu[0] if cu else 0
    d["piatto"] = cu[1] if cu else ("Non si mangia: è piccolo o tutelato." if d["leg"]["c"] in ("rosso", "arancio") or (d["max"] or 99) < 15 else "Non fa parte della cucina tradizionale.")
    if i in CUR: d["cur"] = CUR[i]
    # testi della guida (per la scheda)
    d["guida"] = {k: s[k] for k in ("dimensioni", "distribuzione", "habitat", "riproduzione", "alimentazione", "tutela") if s.get(k)}
    out.append(d)

res = {"fonte": CAT["fonte"], "regole": {"verificate": "2026-12-05", "fonti": ["Reg. (UE) 2019/1241, all. IX: taglie minime nel Mediterraneo", "Reg. regionale Veneto 1/2023, artt. 11 e 29", "Reg. (UE) 2026/266 e DM MASAF 4/3/2026: anguilla"],
       "giorno": "Massimo 5 kg di pesce al giorno a pescatore (Veneto). Il pesce si misura dalla punta del muso alla fine della coda."},
       "specie": out, "chiave": CAT["chiave"], "glossario": CAT["glossario"]}
json.dump(res, open(os.path.join(ROOT, "dati/pesca.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "specie ·", sum(1 for x in out if x["ven"]), "con nome veneziano ·", sum(1 for x in out if "esche" in x), "con esche")
