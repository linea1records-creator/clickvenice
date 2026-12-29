"""Loghi di Pietro (27/12/2026, png 1024x1024 trasparenti col nome sotto) -> file dell'app.
Uso: python3 loghi.py nome=file.png ... (maps apps move fish venice business meteo market game), dalla radice del repo."""
import sys
from PIL import Image, ImageFilter, ImageChops
S = dict(a.split("=", 1) for a in sys.argv[1:])
TAGLIO = {"venice": 825, "market": 722}      # sotto comincia il nome
def pulisci(i):                               # via i pixel quasi trasparenti attorno
    i = i.convert("RGBA"); i.putalpha(i.getchannel("A").point(lambda a: 0 if a < 12 else a)); return i
def simbolo(k):
    i = pulisci(Image.open(S[k])); i = i.crop((0, 0, 1024, TAGLIO.get(k, 712))); return i.crop(i.getchannel("A").getbbox())
def quadro(i, n, m, fondo=None):              # simbolo centrato in un quadrato n, che ne occupa la parte m
    k = n * m / max(i.size); j = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)
    q = Image.new("RGBA", (n, n), fondo or (255, 255, 255, 0)); q.alpha_composite(j, ((n - j.width) // 2, (n - j.height) // 2)); return q
def bordo(i, r):                              # contorno bianco, per i fondi scuri
    p = r + 4; b = Image.new("RGBA", (i.width + 2 * p, i.height + 2 * p)); b.paste(i, (p, p)); a = b.getchannel("A")
    d = a.filter(ImageFilter.MaxFilter(3))
    for _ in range(r - 1): d = d.filter(ImageFilter.MaxFilter(3) if _ % 2 else ImageFilter.GaussianBlur(1)).point(lambda v: min(255, int(v * 1.6)))
    o = Image.new("RGBA", b.size, (255, 255, 255, 0)); o.putalpha(d.filter(ImageFilter.GaussianBlur(1))); o.alpha_composite(b); return o
for k in S:
    if k != "venice": quadro(simbolo(k), 288, .96).save(f"app-{k}.webp", quality=90, method=6)
if "venice" in S:
    v = simbolo("venice")
    for f, h in (("logo.webp", 720), ("logo-mark.webp", 440), ("logo-tab.png", 232), ("logo.png", 720), ("logo-mark.png", 440)):
        j = v.resize((round(v.width * h / v.height), h), Image.LANCZOS); j.save(f, **({"quality": 90} if f.endswith("webp") else {}))
    W = (255, 255, 255, 255)
    for f, n, m in (("icon-512.png", 512, .82), ("icon-192.png", 192, .82), ("icon-maskable.png", 512, .62), ("apple-touch-icon.png", 180, .8), ("favicon.png", 64, .94), ("mark.png", 96, .88)):
        quadro(v, n, m, W).convert("RGB").save(f)
if "game" in S:
    g = simbolo("game"); W = (255, 255, 255, 255)
    for f, n, m in (("gtvenice-512.png", 512, .8), ("gtvenice-192.png", 192, .8), ("gtvenice-maskable.png", 512, .6), ("gtvenice-apple.png", 180, .78)):
        quadro(g, n, m, W).convert("RGB").save(f)
    i = pulisci(Image.open(S["game"])); t = i.crop((0, 712, 1024, 1024)); t = t.crop(t.getchannel("A").getbbox())
    b = Image.new("RGBA", t.size, W); b.putalpha(t.getchannel("A")); s = bordo(g, 9)     # menu scuro: nome in bianco, simbolo col contorno
    w = max(b.width, s.width); o = Image.new("RGBA", (w, s.height + 34 + b.height), (255, 255, 255, 0))
    o.alpha_composite(s, ((w - s.width) // 2, 0)); o.alpha_composite(b, ((w - b.width) // 2, s.height + 34)); print("menu-logo", o.size)
    o.save("gtvenice/menu-logo.webp", quality=90, method=6)
