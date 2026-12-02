import sys
from pathlib import Path
sys.path.insert(0, r"C:/Users/PC/affiliate-site")
import agent, motion
ROOT = Path(r"C:/Users/PC/affiliate-site")
for arg in sys.argv[1:]:
    idx = f"{int(arg):02d}"
    d = ROOT/"social"/f"post-{idx}"
    if not d.exists():
        print(idx, "skip"); continue
    cap = (d/"caption.txt").read_text(encoding="utf-8")
    first = cap.splitlines()[0]
    name = first.split("—")[0].split("(")[0].strip()
    script = f"Honnêtement, {name} à ce prix, c'est une évidence. C'est pratique, ça tient la route et ça rend ton setup plus clean. Vérifie la compatibilité. Mais pour le prix, c'est le bon plan. Lien en bio."
    brief = {"hook": f"{name}, petit prix gros impact.","script":script,"caption":first,"human_note":"Franchement, ça change tout."}
    p = {"title":name,"price":"50","pros":["Pratique","Utile","Tendance"]}
    wav = d/"voice.wav"
    agent.tts(script, wav, voice_idx=int(idx))
    ok = motion.render(brief, p, wav, d/"video.mp4")
    print(idx, "OK" if ok else "FAIL", name)
