# -*- coding: utf-8 -*-
"""
make_pro_carousel.py — Carrousels TikTok photo PROFESSIONNELS.
Images de fond générées par IA (Agnes image), composition éditoriale soignée (Pillow).
Sortie: social/post-XX/01..04.png (1080x1920) + caption.txt
Usage: python make_pro_carousel.py [--only post-01] [--slides 4]
"""
import os, sys, json, time, urllib.request, argparse, hashlib
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parent
SOC = ROOT / "social"
ASSETS = ROOT / "assets" / "ai"
ASSETS.mkdir(parents=True, exist_ok=True)

FONTS = Path(r"C:/Users/PC/tiktok-carousel-generator/fonts")
F_TITLE = FONTS / "LeagueSpartan" / "LeagueSpartan-Black.ttf"
F_TITLE_B = FONTS / "LeagueSpartan" / "LeagueSpartan-Bold.ttf"
F_BODY = FONTS / "Poppins" / "Poppins-Medium.ttf"
F_BODY_SB = FONTS / "Poppins" / "Poppins-SemiBold.ttf"
F_BRAND = FONTS / "Montserrat" / "Montserrat-ExtraBold.ttf"

# ---- Agnes image (OpenAI-compatible) ----
BASE = os.getenv("OPENAI_BASE_URL", "https://apihub.agnes-ai.com/v1").rstrip("/")
AGNES_KEY = os.getenv("AGNES_API_KEY") or os.getenv("OPENAI_API_KEY", "")

def _load_env():
    for p in [ROOT / ".env", Path(r"C:/Users/PC/.youtube-ai-agent/.env")]:
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"'))

def ai_image(prompt: str, out: Path) -> bool:
    if out.exists() and out.stat().st_size > 5000:
        return True
    body = {"model": "agnes-image-2.5-flash", "prompt": prompt,
            "size": "1024x1792", "n": 1}
    req = urllib.request.Request(BASE + "/images/generations",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + AGNES_KEY, "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=120))
            item = d["data"][0]
            if item.get("b64_json"):
                import base64
                out.write_bytes(base64.b64decode(item["b64_json"]))
            else:
                url = item["url"]
                r2 = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                out.write_bytes(urllib.request.urlopen(r2, timeout=120).read())
            return out.stat().st_size > 5000
        except Exception as e:
            print(f"   ⚠️ image attempt {attempt+1}: {str(e)[:100]}")
            time.sleep(3)
    return False

# ---- helpers ----
def font(path, size):
    try:
        return ImageFont.truetype(str(path), size)
    except Exception:
        return ImageFont.load_default()

def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    img = img.convert("RGB")
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s + 0.5), int(img.height * s + 0.5)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))

def wrap(d, text, fnt, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out

def vgrad(w, h, top_a, bottom_a, color=(11, 14, 23)):
    """Vertical alpha gradient overlay (top alpha -> bottom alpha)."""
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(h):
        t = y / h
        a = int(top_a + (bottom_a - top_a) * t)
        d.line([(0, y), (w, y)], fill=color + (a,))
    return ov

def pill(d, x, y, text, fnt, bg, fg=(255, 255, 255), padx=28, pady=16, radius=999):
    tw = d.textlength(text, font=fnt)
    asc, desc = fnt.getmetrics()
    th = asc + desc
    box = [x, y, x + tw + padx * 2, y + th + pady * 2]
    d.rounded_rectangle(box, radius=radius, fill=bg)
    d.text((x + padx, y + pady), text, font=fnt, fill=fg)
    return box[2] - box[0], box[3] - box[1]

def accent_for(i):
    return [(91, 140, 255), (139, 92, 255), (55, 214, 122), (255, 159, 90)][i % 4]

# ---- slide composition ----
def base_canvas(bg: Image.Image, accent, progress, total, brand="LE GUIDE SETUP"):
    W, H = 1080, 1920
    img = cover(bg, W, H)
    # subtle darken + bottom gradient for legibility
    img = Image.blend(img, Image.new("RGB", (W, H), (8, 10, 18)), 0.18)
    img = img.convert("RGBA")
    img = Image.alpha_composite(img, vgrad(W, H, 90, 250))
    # top bar gradient for the brand pill
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(top)
    for y in range(300):
        a = int(150 * (1 - y / 300))
        td.line([(0, y), (W, y)], fill=(8, 10, 18, a))
    img = Image.alpha_composite(img, top)
    d = ImageDraw.Draw(img)
    # brand pill
    fb = font(F_BRAND, 30)
    pill(d, 70, 70, brand, fb, accent + (235,), padx=22, pady=12, radius=40)
    # progress
    fp = font(F_BODY_SB, 30)
    ptxt = f"{progress}/{total}"
    pw = d.textlength(ptxt, font=fp)
    pill(d, W - 70 - pw - 44, 74, ptxt, fp, (255, 255, 255, 40), padx=22, pady=12, radius=40)
    return img, d

def draw_progress_bar(d, W, H, progress, total, accent):
    n = total
    gap = 10
    bw = (W - 140 - gap * (n - 1)) / n
    x = 70
    y = H - 60
    for i in range(n):
        col = accent if i < progress else (255, 255, 255, 60)
        d.rounded_rectangle([x, y, x + bw, y + 10], radius=5, fill=col)
        x += bw + gap

def cta_button(d, W, H, text, accent, y_off=0):
    f = font(F_BODY_SB, 40)
    tw = d.textlength(text, font=f)
    bw = min(W - 140, tw + 120)
    bh = 96
    x = (W - bw) / 2
    y = H - 210 + y_off
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=48, fill=accent)
    d.text((x + (bw - tw) / 2, y + (bh - 50) / 2 - 4), text, font=f, fill=(255, 255, 255))
    return y + bh

def content_block(img, d, accent, title, subtitle, price=None, pros=None, cons=None, cta="Voir les offres » bio"):
    W, H = 1080, 1920
    # accent bar
    d.rounded_rectangle([70, 1180, 70 + 130, 1180 + 14], radius=7, fill=accent)
    y = 1230
    ft = font(F_TITLE, 92)
    for line in wrap(d, title, ft, W - 140)[:3]:
        d.text((70, y), line, font=ft, fill=(255, 255, 255))
        y += 100
    y += 8
    fs = font(F_BODY, 46)
    for line in wrap(d, subtitle, fs, W - 140)[:3]:
        d.text((70, y), line, font=fs, fill=(199, 211, 245))
        y += 60
    y += 18
    # price chip
    if price:
        fp = font(F_BODY_SB, 40)
        pill(d, 70, y, price, fp, accent + (235,), padx=26, pady=14, radius=40)
        y += 86
    # pros / cons pills
    fpill = font(F_BODY_SB, 30)
    items = []
    if pros:
        items += [("+ " + p) for p in pros[:3]]
    if cons:
        items += [("- " + c) for c in cons[:1]]
    x = 70
    for it in items:
        tw = d.textlength(it, font=fpill)
        if x + tw + 56 > W - 70:
            break
        col = (55, 214, 122) if it.startswith("+") else (255, 159, 90)
        pill(d, x, y, it, fpill, (255, 255, 255, 26), fg=(235, 240, 255), padx=20, pady=12, radius=30)
        x += tw + 56 + 20
    cta_button(d, W, H, cta, accent)

def slide_hook(bg, accent, progress, total, title, subtitle):
    img, d = base_canvas(bg, accent, progress, total)
    W, H = 1080, 1920
    d.rounded_rectangle([70, 1210, 200, 1224], radius=7, fill=accent)
    y = 1260
    ft = font(F_TITLE, 104)
    for line in wrap(d, title, ft, W - 140)[:3]:
        d.text((70, y), line, font=ft, fill=(255, 255, 255))
        y += 112
    y += 10
    fs = font(F_BODY, 48)
    for line in wrap(d, subtitle, fs, W - 140)[:3]:
        d.text((70, y), line, font=fs, fill=(199, 211, 245))
        y += 62
    cta_button(d, W, H, "Lien en bio", accent)
    draw_progress_bar(d, W, H, progress, total, accent)
    return img

def slide_product(bg, accent, progress, total, title, subtitle, price, pros, cons):
    img, d = base_canvas(bg, accent, progress, total)
    content_block(img, d, accent, title, subtitle, price, pros, cons)
    draw_progress_bar(d, 1080, 1920, progress, total, accent)
    return img

def slide_recap(bg, accent, progress, total, title, subtitle):
    img, d = base_canvas(bg, accent, progress, total)
    W, H = 1080, 1920
    d.rounded_rectangle([70, 1210, 200, 1224], radius=7, fill=accent)
    y = 1260
    ft = font(F_TITLE, 100)
    for line in wrap(d, title, ft, W - 140)[:3]:
        d.text((70, y), line, font=ft, fill=(255, 255, 255))
        y += 108
    y += 10
    fs = font(F_BODY, 48)
    for line in wrap(d, subtitle, fs, W - 140)[:3]:
        d.text((70, y), line, font=fs, fill=(199, 211, 245))
        y += 62
    cta_button(d, W, H, "Tous les comparatifs » bio", accent)
    draw_progress_bar(d, W, H, progress, total, accent)
    return img

# ---- content ----
PROMPTS = {
    "support-ordinateur-portable": "a sleek silver aluminum laptop stand raising a laptop on a clean minimalist desk",
    "hub-usb-c": "a compact multiport USB-C hub adapter with HDMI and USB ports on a clean desk",
    "chaise-ergonomique": "an ergonomic mesh office chair in a bright modern workspace",
    "lampe-bureau": "a modern LED desk lamp with warm light on a minimalist desk",
    "casque-audio": "premium over-ear headphones resting on a clean desk",
    "webcam-hd": "a high-definition webcam mounted on a laptop",
    "tapis-souris-xl": "a large XL desk mat with a keyboard and mouse on a clean desk",
    "batterie-externe": "a portable USB-C power bank charger on a clean desk",
    "chargeur-universel": "a universal USB-C laptop charger adapter on a clean desk",
    "ecran-portable": "a portable USB-C monitor screen on a clean desk",
    "clavier-mecanique": "a compact mechanical keyboard with subtle backlight on a clean desk",
    "souris-ergonomique": "an ergonomic wireless mouse on a clean desk",
}
AUD = ["télétravail", "petit budget", "étudiant", "setup gaming", "bureau debout"]

def build(only=None, nslides=4):
    _load_env()
    products = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
    for i, p in enumerate(products):
        pid = f"post-{i+1:02d}"
        if only and pid != only:
            continue
        outdir = SOC / pid
        outdir.mkdir(exist_ok=True)
        aud = AUD[i % len(AUD)]
        accent = accent_for(i)
        desc = PROMPTS.get(p["slug"], p["title"])
        prompt = (f"Professional high-end commercial product photograph of {desc}, "
                  f"minimalist clean studio background, soft natural lighting, shallow depth of field, "
                  f"ultra detailed, vertical 9:16 composition, no text, no watermark, no logo")
        h = hashlib.md5(prompt.encode()).hexdigest()[:10]
        img_path = ASSETS / f"{pid}_{h}.jpg"
        print(f"[{pid}] image IA…")
        ok = ai_image(prompt, img_path)
        if not ok:
            print(f"   ⚠️ IA indisponible, fallback gradient pour {pid}")
            bg = Image.new("RGB", (1080, 1920), (20, 26, 46))
        else:
            bg = Image.open(img_path)
        total = nslides
        # 1 hook
        s1 = slide_hook(bg, accent, 1, total,
                        f"Meilleur {p['title'].lower()} pour {aud}",
                        f"Comparatifs, prix et avis. {p['blurb']}")
        s1.save(outdir / "01.png")
        # 2 product
        s2 = slide_product(bg, accent, 2, total, p["title"],
                           p["blurb"], f"Budget {p['price']} €",
                           p.get("pros"), p.get("cons"))
        s2.save(outdir / "02.png")
        # 3 why / details
        s3 = slide_product(bg, accent, 3, total,
                           f"Pourquoi on le recommande",
                           " + ".join(p.get("pros", [])[:3]) or p["blurb"],
                           None, p.get("pros"), p.get("cons"))
        s3.save(outdir / "03.png")
        # 4 recap
        s4 = slide_recap(bg, accent, 4, total,
                         "Comparatifs + prix à jour",
                         "Setup, ergonomie, laptop, télétravail.")
        s4.save(outdir / "04.png")
        # caption (fix: always write a real caption)
        caption = (f"{p['title']} pour {aud} 🔥 {p['blurb']} "
                   f"Comparatifs et prix à jour sur mon site (lien en bio).\n"
                   f"#teletravail #setup #{aud.replace(' ', '')} #accessoires #informatique #productivite #bureau")
        (outdir / "caption.txt").write_text(caption, encoding="utf-8")
        print(f"[{pid}] ✅ 4 slides pro + caption")
    print("Terminé.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    ap.add_argument("--slides", type=int, default=4)
    a = ap.parse_args()
    build(a.only, a.slides)