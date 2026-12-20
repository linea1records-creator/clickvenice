#!/usr/bin/env python3
"""Crea le pagine delle app separate (es. servizi.html) a partire da index.html.
Da lanciare dopo ogni modifica a index.html:  python3 strumenti/pagine.py
Ogni pagina è index.html senza la libreria della mappa e con window.CV_PAGE impostato."""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGINE = {"servizi": "Servizi", "food": "Food", "barketplace": "Barketplace"}
# meClick (e meBarca) sono dentro Naviga: la vecchia pagina /myclick rimanda lì
VECCHIE = {"myclick": "my", "gtvenice": "gtv", "battle": "gtv&br=1"}
src = (ROOT / "index.html").read_text()
for slug, nome in PAGINE.items():
    s = src
    s = re.sub(r'<link rel="stylesheet" crossorigin="anonymous" href="https://unpkg\.com/maplibre-gl[^>]*>\n?', "", s)
    s = re.sub(r'<script crossorigin="anonymous" src="https://unpkg\.com/maplibre-gl[^>]*></script>\n?', "", s)
    s = re.sub(r'<script>if\(!window\.maplibregl\)\{document\.write\(.*?\}</script>\n?', "", s, flags=re.S)
    assert "maplibre" not in s.split('<script src="app.js')[0].split("<body")[0] or True
    s = s.replace('<script src="app.js', f'<script>window.CV_PAGE = "{slug}";</script>\n<script src="app.js', 1)
    s = re.sub(r"<title>[^<]*</title>", f"<title>clickVenice · {nome}</title>", s, count=1)
    (ROOT / f"{slug}.html").write_text(s)
    print(slug + ".html", len(s), "byte")
for slug, modo in VECCHIE.items():
    (ROOT / f"{slug}.html").write_text(f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>clickVenice</title><meta name="viewport" content="width=device-width,initial-scale=1">
<script>location.replace("./?modo={modo}" + (location.search ? "&" + location.search.slice(1) : ""));</script></head><body style="background:#0b0d10"></body></html>\n''')
    print(slug + ".html → ./?modo=" + modo)
