"""Alfabeto di Pietro (27/12/2026, png 864x1152 trasparente, righe ABCDE FGHIJ KLMNO PQRST UVWX YZ) -> lettere.webp: griglia 7 x 4 di quadri da 128 px, A-Z.
E nomi dei loghi: clickvenice-nome.webp e gtvenice/menu-logo-g.webp (logo del gioco coi suoi colori, per il menu di giorno).
Uso, dalla radice del repo: python3 strumenti/loghi/lettere.py alfabeto.png venice.png game.png"""
import sys
from PIL import Image
import numpy as np
from scipy import ndimage
def pul(f):
    i = Image.open(f).convert("RGBA"); i.putalpha(i.getchannel("A").point(lambda a: 0 if a < 12 else a)); return i
A = pul(sys.argv[1]); lab, n = ndimage.label(np.array(A.getchannel("A")) > 60, structure=np.ones((3, 3)))
B = [(s[1].start, s[0].start, s[1].stop, s[0].stop) for s in ndimage.find_objects(lab) if s[0].stop - s[0].start > 60]
B.sort(key=lambda b: (round(((b[1] + b[3]) / 2 - 150) / 170), b[0])); assert len(B) == 26, len(B)
S = Image.new("RGBA", (896, 512), (255, 255, 255, 0)); K = 104 / 132      # stessa scala per tutte; le più larghe si stringono un po'
for k, b in enumerate(B):
    c = A.crop((b[0] - 2, b[1] - 2, b[2] + 2, b[3] + 2)); q = min(K, 122 / c.width, 116 / c.height); c = c.resize((round(c.width * q), round(c.height * q)), Image.LANCZOS)
    S.alpha_composite(c, (k % 7 * 128 + (128 - c.width) // 2, k // 7 * 128 + (128 - c.height) // 2))
S.save("lettere.webp", quality=88, method=6)
def nome(f, y):
    t = pul(f).crop((0, y, 1024, 1024)); return t.crop(t.getchannel("A").getbbox())
t = nome(sys.argv[2], 825); t.resize((round(t.width * 88 / t.height), 88), Image.LANCZOS).save("clickvenice-nome.webp", quality=92, method=6)
g = pul(sys.argv[3]); g = g.crop(g.getchannel("A").getbbox()); g.save("gtvenice/menu-logo-g.webp", quality=90, method=6); print(t.size, g.size)
