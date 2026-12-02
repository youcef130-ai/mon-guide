# -*- coding: utf-8 -*-
"""
run_agent.py — Agent autonome: pour chaque post, génère brief IA + voix off,
reconstruit le carrousel (hook humain) et la vidéo (slides + voix off).
Usage: python run_agent.py 6 8   (posts 06..08)
"""
import sys, json, subprocess
from pathlib import Path
import make_pro_carousel as mpc
import agent
import motion

ROOT = Path(__file__).resolve().parent
SOC = ROOT/"social"
BASE = json.loads((ROOT/"data/products.json").read_text(encoding="utf-8"))
AUD = ["télétravail","petit budget","étudiant","setup gaming","bureau debout"]

def ctx_for(idx):
    p = BASE[idx % 20]
    aud = AUD[idx % len(AUD)]
    return p, aud

def process(idx, make_video=True):
    p, aud = ctx_for(idx)
    pid = f"post-{idx+1:02d}"
    outdir = SOC/pid
    if not outdir.is_dir():
        print(f"[{pid}] absent"); return
    print(f"[{pid}] brief IA…")
    brief = agent.generate_brief(p["title"], p["price"], aud)
    accent = mpc.accent_for(idx)
    # image de fond (cache)
    imgs = sorted(mpc.ASSETS.glob(f"post-{(idx%20)+1:02d}_*.jpg"))
    bg = mpc.Image.open(imgs[0]) if imgs else mpc.Image.new("RGB",(1080,1920),(20,26,46))
    total = 4
    # 1 hook IA
    mpc.slide_hook(bg, accent, 1, total, brief["hook"], brief["human_note"]).save(outdir/"01.png")
    # 2 produit
    mpc.slide_product(bg, accent, 2, total, p["title"], p["blurb"],
                      f"Budget {p['price']} €", p.get("pros"), p.get("cons")).save(outdir/"02.png")
    # 3 touche humaine
    mpc.slide_product(bg, accent, 3, total, brief["human_note"],
                      " + ".join(p.get("pros",[])[:2]) or p["blurb"],
                      None, p.get("pros"), None).save(outdir/"03.png")
    # 4 recap
    mpc.slide_recap(bg, accent, 4, total, "Comparatifs + prix à jour",
                    "Setup, ergonomie, laptop, télétravail.").save(outdir/"04.png")
    # caption
    tags = " ".join(brief.get("hashtags",[])[:6])
    cap = f"{brief['caption']} {p['blurb']}\n{tags}\n👉 Abonne-toi pour plus de comparatifs setup chaque jour."
    (outdir/"caption.txt").write_text(cap, encoding="utf-8")
    # voix off + vidéo (uniquement si demandé)
    if make_video:
        print(f"[{pid}] voix off…")
        wav = outdir/"voice.wav"
        agent.tts(brief["script"], wav, voice_idx=idx)
        print(f"[{pid}] montage motion…")
        ok = motion.render(brief, p, wav, outdir/"video.mp4")
        print(f"[{pid}] ✅ {'vidéo OK' if ok else 'échec vidéo'}")
    print(f"[{pid}] ✅ carrousel prêt")
    print(f"    hook: {brief['hook']}")

def main():
    a = int(sys.argv[1]) if len(sys.argv)>1 else 1
    b = int(sys.argv[2]) if len(sys.argv)>2 else a
    for i in range(a-1, b):
        try:
            process(i)
        except Exception as e:
            print(f"[post-{i+1:02d}] ❌ {e}")

if __name__ == "__main__":
    main()