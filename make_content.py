"""Banque de contenu: génère N posts (visuels verticaux + légende) + un calendrier.
Chaque post = dossier social/<id>/ avec 3 slides + un fichier caption.txt.
Sortie: social/ + content_calendar.json
"""
import json
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
SOC = ROOT / "social"
SOC.mkdir(exist_ok=True)
FB = "C:/Windows/Fonts/arialbd.ttf"; FR = "C:/Windows/Fonts/arial.ttf"

def font(s, b=True):
    try: return ImageFont.truetype(FB if b else FR, s)
    except Exception: return ImageFont.load_default()

def grad(w, h, c1, c2):
    img = Image.new("RGB", (w, h), c1); d = ImageDraw.Draw(img)
    for y in range(h):
        t = y/h; d.line([(0,y),(w,y)], fill=tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3)))
    return img

def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in t.split():
        x = (cur+" "+w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def slide(path, title, sub, accent, footer):
    W,H=1080,1920; img=grad(W,H,(11,14,23),(27,36,64)); d=ImageDraw.Draw(img)
    d.rectangle([80,300,220,318], fill=accent); y=360
    for ln in wrap(d,title,font(92),W-160): d.text((80,y),ln,font=font(92),fill=(238,241,248)); y+=116
    y+=28
    for ln in wrap(d,sub,font(50,False),W-160): d.text((80,y),ln,font=font(50,False),fill=(154,166,196)); y+=68
    d.rounded_rectangle([80,H-260,80+560,H-160],radius=50,fill=accent)
    d.text((120,H-236),footer,font=font(46),fill=(255,255,255)); img.save(path)

products = json.loads((ROOT/"data/products.json").read_text(encoding="utf-8"))
ACCENTS=[(91,140,255),(139,92,255),(55,214,122),(255,159,90)]
THEMES=["télétravail","petit budget","étudiant","setup gaming","bureau debout"]

calendar=[]
n_posts = 12
for i in range(n_posts):
    p = products[i % len(products)]
    aud = THEMES[i % len(THEMES)]
    pid = f"post-{i+1:02d}"
    d = SOC/pid; d.mkdir(exist_ok=True)
    acc = ACCENTS[i % len(ACCENTS)]
    slide(d/"01.png", f"Meilleur {p['title'].lower()} pour {aud}", f"Budget {p['price']} €", acc, "Lien en bio 👆")
    slide(d/"02.png", p["title"], f"{p['blurb']} + {', '.join(p['pros'][:2])}", acc, "Voir les offres → bio")
    slide(d/"03.png", "Comparatifs + prix à jour", "Setup, ergonomie, laptop, télétravail.", acc, "Lien en bio 👆")
    caption = (f"{p['title']} pour {aud} 🔥 {p['blurb']} "
               f"Comparatifs et prix à jour sur mon site (lien en bio).\n"
               f"#teletravail #setup #{aud.replace(' ','')} #accessoires #informatique #productivite #bureau")
    (d/"caption.txt").write_text(caption, encoding="utf-8")
    calendar.append({"id": pid, "folder": str(d.relative_to(ROOT)).replace("\\","/"),
                     "caption": caption, "slides": [f"{d/'01.png'}",f"{d/'02.png'}",f"{d/'03.png'}"]})

(ROOT/"content_calendar.json").write_text(json.dumps(calendar,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"{n_posts} posts générés dans social/ + content_calendar.json")