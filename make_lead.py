# -*- coding: utf-8 -*-
"""make_lead.py — génère le lead magnet PDF 1 page (checklist télétravail) dans dist/lead/."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "dist" / "lead"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1240, 1754  # A4 à ~150 dpi
img = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(img)

def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)
    except Exception:
        return ImageFont.load_default()

# Bandeau
d.rectangle([0, 0, W, 200], fill=(27, 36, 64))
d.text((60, 55), "Le Guide Setup", font=font(52, True), fill=(255, 255, 255))
d.text((60, 125), "Checklist Setup Télétravail — 1 page", font=font(30), fill=(185, 199, 255))

y = 250
d.text((60, y), "✅ Checklist confort & productivité", font=font(38, True), fill=(11, 14, 23)); y += 70

items = [
    ("Écran", "Écran à hauteur des yeux (top ~15 cm) — support ou bras."),
    ("Clavier", "Clavier + souris externes, coudes à 90°."),
    ("Chaise", "Chaise réglable, pieds à plat, dos soutenu."),
    ("Éclairage", "Lampe de bureau + lumière indirecte, sans reflet."),
    ("Refroidissement", "PC portable surélevé pour l'aération."),
    ("Câbles", "Gestion des câbles (gaines, supports)."),
    ("Audio", "Casque/micro pour les appels."),
    ("Pauses", "Pause debout toutes les 45–60 min."),
    ("Hydratation", "Bouteille d'eau à portée."),
    ("Sauvegarde", "Sauvegarde auto + mot de passe robuste."),
]
for i, (t, s) in enumerate(items, 1):
    d.rectangle([60, y, 90, y + 30], outline=(91, 140, 255), width=3)
    d.text((110, y - 4), f"{i}. {t}", font=font(30, True), fill=(11, 14, 23))
    d.text((110, y + 34), s, font=font(24), fill=(60, 70, 95))
    y += 95

y += 10
d.line([60, y, W - 60, y], fill=(220, 225, 235), width=2); y += 30
d.text((60, y), "Comparatifs & prix à jour :", font=font(28, True), fill=(11, 14, 23)); y += 45
d.text((60, y), "https://mon-guide.pages.dev/support-ordinateur-portable/", font=font(26), fill=(91, 140, 255)); y += 55
d.text((60, y), "Contact : youcef130@gmail.com", font=font(24), fill=(60, 70, 95))

img.save(OUT / "checklist-setup-teletravail.pdf", "PDF", resolution=150)
print("Lead magnet PDF généré:", OUT / "checklist-setup-teletravail.pdf")