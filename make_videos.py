# -*- coding: utf-8 -*-
"""make_videos.py — crée video.mp4 (slideshow pro 1080x1920) pour chaque post."""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOC = ROOT/"social"

def make(post: Path):
    slides = sorted(post.glob("*.png"))
    if len(slides) < 3:
        return False
    out = post/"video.mp4"
    if out.exists() and out.stat().st_size > 10000:
        return True
    D = 4.0      # durée par slide
    XF = 0.5     # crossfade
    inputs = []
    for s in slides:
        inputs += ["-loop","1","-t",str(D),"-i",str(s)]
    fc = []
    for i in range(len(slides)):
        fc.append(f"[{i}:v]scale=1080:1920,setsar=1,fps=30[v{i}]")
    prev = "v0"
    off = D - XF
    for i in range(1, len(slides)):
        outl = f"x{i}"
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.2f}[{outl}]")
        prev = outl
        off += D - XF
    total = D + (len(slides)-1)*(D-XF)
    filt = ";".join(fc)
    cmd = ["ffmpeg","-y"] + inputs + ["-filter_complex",filt,"-map",f"[{prev}]",
           "-c:v","libx264","-pix_fmt","yuv420p","-r","30","-t",f"{total:.2f}",str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    return r.returncode == 0 and out.exists()

def main():
    posts = sorted([p for p in SOC.glob("post-*") if p.is_dir()])
    ok = 0
    for p in posts:
        if make(p):
            ok += 1
            print(f"[{p.name}] ✅ video.mp4")
        else:
            print(f"[{p.name}] ❌")
    print(f"{ok}/{len(posts)} vidéos créées.")

if __name__ == "__main__":
    main()