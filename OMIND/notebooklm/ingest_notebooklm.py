# -*- coding: utf-8 -*-
"""ingest_notebooklm.py — transforme les exports NotebookLM en posts TikTok."""
import sys, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent
INBOX = ROOT/"inbox"; DONE = ROOT/"done"
INBOX.mkdir(exist_ok=True); DONE.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT.parents[1]))
import agent, make_pro_carousel as mpc

def next_index():
    posts = sorted((ROOT.parents[1]/"social").glob("post-*"))
    return len(posts)

def from_text(txt, idx):
    brief = agent.generate_brief("Guide Setup", "50", "télétravail")
    # reutilise le brief mais force le hook depuis le texte
    brief["hook"] = txt.strip().splitlines()[0][:70] or brief["hook"]
    outdir = ROOT.parents[1]/"social"/f"post-{idx+1:02d}"
    outdir.mkdir(exist_ok=True)
    bg = mpc.Image.new("RGB",(1080,1920),(20,26,46))
    mpc.slide_hook(bg,(91,140,255),1,4,brief["hook"],brief["human_note"]).save(outdir/"01.png")
    mpc.slide_recap(bg,(91,140,255),4,4,"Comparatifs + prix à jour","Lien en bio.").save(outdir/"04.png")
    (outdir/"caption.txt").write_text(brief["caption"]+" Lien en bio",encoding="utf-8")
    agent.tts(brief["script"], outdir/"voice.wav")
    agent.build_video(sorted(outdir.glob("*.png")), outdir/"voice.wav", outdir/"video.mp4")
    return outdir

def main():
    n = next_index()
    for f in sorted(INBOX.iterdir()):
        if f.suffix.lower() in (".txt",".md"):
            out = from_text(f.read_text(encoding="utf-8",errors="replace"), n)
            print("POST", out.name)
            n += 1
        elif f.suffix.lower() in (".mp3",".wav",".m4a"):
            out = ROOT.parents[1]/"social"/f"post-{n+1:02d}"; out.mkdir(exist_ok=True)
            shutil.copy(f, out/"audio"+f.suffix)
            print("AUDIO à monter:", out.name)
            n += 1
        elif f.suffix.lower()==".mp4":
            out = ROOT.parents[1]/"social"/f"post-{n+1:02d}"; out.mkdir(exist_ok=True)
            shutil.copy(f, out/"video.mp4")
            (out/"caption.txt").write_text("Podcast setup 🔥 Lien en bio",encoding="utf-8")
            print("VIDEO", out.name)
            n += 1
        shutil.move(str(f), str(DONE/f.name))
    print("Ingestion terminée.")

if __name__=="__main__":
    main()