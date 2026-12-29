"""Disegni dei mezzi di Pietro (27/12/2026) -> mezzi/*.webp. Uso: python3 mezzi.py tavola.png taxi-acqueo.png [nave.png nave-piccola+stadio.png] (dalla radice del repo).
tavola.png = 4 x 2: battello bus treno aereo / taxi auto barca camion."""
import sys, os
from PIL import Image
os.makedirs("mezzi", exist_ok=True)
def salva(i, nome):
    i = i.convert("RGBA"); i.putalpha(i.getchannel("A").point(lambda a: 0 if a < 12 else a)); i = i.crop(i.getchannel("A").getbbox())
    k = 200 / max(i.size); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)
    q = Image.new("RGBA", (208, 208), (255, 255, 255, 0)); q.alpha_composite(i, ((208 - i.width) // 2, (208 - i.height) // 2)); q.save(f"mezzi/{nome}.webp", quality=88, method=6)
if sys.argv[1] != "-":
    T = Image.open(sys.argv[1]).convert("RGBA")
    X = [0, 270, 510, 755, 1024]          # tagli tra una colonna e l'altra
    for r, riga in enumerate(("battello bus treno aereo", "taxi auto barca camion")):
        for c, n in enumerate(riga.split()): salva(T.crop((X[c], 512 * r, X[c + 1], 512 * (r + 1))), n)
    salva(Image.open(sys.argv[2]), "taxi-acqueo")
if len(sys.argv) > 4:      # 1024 x 1024: nave da crociera; nave piccola a sinistra, stadio a destra (27/12/2026). Solo questi: python3 mezzi.py - - nave.png due.png
    salva(Image.open(sys.argv[3]), "nave-grande"); D = Image.open(sys.argv[4]).convert("RGBA")
    salva(D.crop((0, 0, 512, 1024)), "nave-piccola"); salva(D.crop((512, 0, 1024, 1024)), "stadio")
