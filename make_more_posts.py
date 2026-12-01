# -*- coding: utf-8 -*-
"""make_more_posts.py — génère post-21..post-40 (20 carrousels de plus)."""
import json
from pathlib import Path
import make_pro_carousel as mpc

ROOT = Path(__file__).resolve().parent
base = json.loads((ROOT/"data/products.json").read_text(encoding="utf-8"))
AUD = ["télétravail", "petit budget", "étudiant", "setup gaming", "bureau debout"]
HOOKS = [
    ("{n} erreurs qui ruinent ton {p}", "Évite-les et gagne en confort."),
    ("Le {p} parfait pour {a}", "Comparatif, prix et avis 2026."),
    ("Pourquoi tout le monde parle du {p}", "On a testé pour toi."),
    ("{p} : à lire avant d'acheter", "6 critères chiffrés, prix à jour."),
]

def main():
    mpc._load_env()
    n = 0
    for i in range(20, 40):
        p = base[i % 20]
        aud = AUD[i % len(AUD)]
        accent = mpc.accent_for(i)
        pid = f"post-{i+1:02d}"
        outdir = ROOT/"social"/pid
        outdir.mkdir(exist_ok=True)
        # image cache du produit de base
        base_idx = (i % 20) + 1
        imgs = sorted(mpc.ASSETS.glob(f"post-{base_idx:02d}_*.jpg"))
        bg = mpc.Image.open(imgs[0]) if imgs else mpc.Image.new("RGB",(1080,1920),(20,26,46))
        hook_t, hook_s = HOOKS[i % len(HOOKS)]
        title1 = hook_t.format(n=3, p=p["title"].lower(), a=aud)
        total = 4
        s1 = mpc.slide_hook(bg, accent, 1, total, title1, hook_s)
        s1.save(outdir/"01.png")
        s2 = mpc.slide_product(bg, accent, 2, total, p["title"], p["blurb"],
                               f"Budget {p['price']} €", p.get("pros"), p.get("cons"))
        s2.save(outdir/"02.png")
        s3 = mpc.slide_product(bg, accent, 3, total, "Pourquoi on le recommande",
                               " + ".join(p.get("pros", [])[:3]) or p["blurb"],
                               None, p.get("pros"), p.get("cons"))
        s3.save(outdir/"03.png")
        s4 = mpc.slide_recap(bg, accent, 4, total, "Comparatifs + prix à jour",
                             "Setup, ergonomie, laptop, télétravail.")
        s4.save(outdir/"04.png")
        cap = (f"{p['title']} pour {aud} 🔥 {p['blurb']} "
               f"Comparatifs et prix à jour sur mon site (lien en bio).\n"
               f"#teletravail #setup #{aud.replace(' ','')} #accessoires #informatique #productivite #bureau\n"
               f"👉 Abonne-toi pour plus de comparatifs setup chaque jour.")
        (outdir/"caption.txt").write_text(cap, encoding="utf-8")
        n += 1
        print(f"[{pid}] ✅")
    print(f"{n} posts supplémentaires générés (total {len(list((ROOT/'social').glob('post-*')))}).")

if __name__ == "__main__":
    main()