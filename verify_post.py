# -*- coding: utf-8 -*-
"""
verify_post.py — Vérificateur AVANT publication TikTok.
Contrôle chaque post (dossier social/post-XX) :
  - au moins 3 slides
  - chaque slide = 1080x1920
  - image non vide (écart-type des pixels suffisant)
  - caption.txt présent, non vide, avec hashtags et lien bio
  - pas de détection basique de texte manquant
Code retour: 0 = OK, 1 = échec.
Usage: python verify_post.py post-01
"""
import sys, json
from pathlib import Path
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parent
SOC = ROOT / "social"

def check(pid: str) -> bool:
    d = SOC / pid
    ok = True
    if not d.is_dir():
        print(f"❌ {pid}: dossier introuvable"); return False
    slides = sorted(d.glob("*.png"))
    if len(slides) < 3:
        print(f"❌ {pid}: {len(slides)} slides (min 3)"); ok = False
    for s in slides:
        try:
            im = Image.open(s).convert("RGB")
            if im.size != (1080, 1920):
                print(f"❌ {s.name}: {im.size} != 1080x1920"); ok = False
            stat = ImageStat.Stat(im.resize((64, 64)))
            if max(stat.stddev) < 6:
                print(f"❌ {s.name}: image quasi vide (std={max(stat.stddev):.1f})"); ok = False
        except Exception as e:
            print(f"❌ {s.name}: illisible ({e})"); ok = False
    capf = d / "caption.txt"
    if not capf.exists():
        print(f"❌ {pid}: caption.txt manquant"); ok = False
    else:
        cap = capf.read_text(encoding="utf-8").strip()
        if len(cap) < 40:
            print(f"❌ {pid}: caption trop courte"); ok = False
        if "#" not in cap:
            print(f"❌ {pid}: aucun hashtag"); ok = False
        if "bio" not in cap.lower():
            print(f"⚠️ {pid}: pas de mention 'bio' dans la caption")
    if ok:
        print(f"✅ {pid}: {len(slides)} slides 1080x1920 + caption OK")
    return ok

if __name__ == "__main__":
    pid = sys.argv[1] if len(sys.argv) > 1 else None
    if pid:
        sys.exit(0 if check(pid) else 1)
    # all posts
    posts = sorted([p.name for p in SOC.glob("post-*") if p.is_dir()])
    allok = all(check(p) for p in posts)
    print(f"\n{len(posts)} posts vérifiés — {'TOUT OK' if allok else 'DES ERREURS'}")
    sys.exit(0 if allok else 1)