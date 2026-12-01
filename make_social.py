"""Génère des visuels verticaux (1080x1920) pour un post TikTok photo (carrousel)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
OUT = ROOT / "social"
OUT.mkdir(exist_ok=True)

FB = "C:/Windows/Fonts/arialbd.ttf"
FR = "C:/Windows/Fonts/arial.ttf"

def font(size, bold=True):
    try:
        return ImageFont.truetype(FB if bold else FR, size)
    except Exception:
        return ImageFont.load_default()

def grad(w, h, c1, c2):
    img = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(c1[i] + (c2[i]-c1[i])*t) for i in range(3)))
    return img

def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def slide(path, title, subtitle, accent, footer="Lien en bio 👆"):
    W, H = 1080, 1920
    img = grad(W, H, (11, 14, 23), (27, 36, 64))
    d = ImageDraw.Draw(img)
    # accent bar
    d.rectangle([80, 300, 80+140, 300+18], fill=accent)
    y = 360
    for line in wrap(d, title, font(96), W-160):
        d.text((80, y), line, font=font(96), fill=(238, 241, 248)); y += 118
    y += 30
    for line in wrap(d, subtitle, font(52, False), W-160):
        d.text((80, y), line, font=font(52, False), fill=(154, 166, 196)); y += 70
    # footer pill
    d.rounded_rectangle([80, H-260, 80+520, H-160], radius=50, fill=accent)
    d.text((120, H-238), footer, font=font(48), fill=(255, 255, 255))
    img.save(path)

products = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
picks = products[:5]
slide(OUT / "01.png", "5 accessoires qui changent ton setup télétravail (pas chers)",
      "Comparatifs à jour, avantages, limites et budgets.", (91, 140, 255))
for i, p in enumerate(picks, start=2):
    slide(OUT / f"{i:02d}.png", p["title"], f"Budget {p['price']} € — {p['blurb']}",
          (139, 92, 255), footer="Voir les offres → bio")
slide(OUT / "07.png", "Tous les comparatifs + prix à jour", "Setup, ergonomie, laptop, télétravail.",
      (55, 214, 122), footer="Lien en bio 👆")
print("Visuels générés dans", OUT, ":", len(list(OUT.glob('*.png'))))