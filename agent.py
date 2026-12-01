# -*- coding: utf-8 -*-
"""
agent.py — Agent IA autonome pour TikTok (niche setup/télétravail).
1) Génère un brief (hook, script, légende, hashtags, touche humaine) via Agnes.
2) Génère la voix off via Gemini TTS.
3) Assemble la vidéo (slides + voix off) et le carrousel.
"""
import os, json, base64, subprocess, re, time
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
BASE = os.getenv("OPENAI_BASE_URL", "https://apihub.agnes-ai.com/v1").rstrip("/")
AGNES = os.getenv("AGNES_API_KEY") or os.getenv("OPENAI_API_KEY", "")
GOOGLE = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY", "")

def _load_env():
    for p in [ROOT/".env", Path(r"C:/Users/PC/.youtube-ai-agent/.env")]:
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                line=line.strip()
                if "=" in line and not line.startswith("#"):
                    k,v=line.split("=",1); os.environ.setdefault(k.strip(), v.strip().strip('"'))

_load_env()
BASE = os.getenv("OPENAI_BASE_URL", BASE).rstrip("/")
AGNES = os.getenv("AGNES_API_KEY") or os.getenv("OPENAI_API_KEY", AGNES)
GOOGLE = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY", GOOGLE)

# ---------- 1) Brief IA ----------
PROMPT = """Tu es un créateur TikTok francophone, expert accessoires laptop & télétravail.
Rédige UN brief pour le produit "{name}" (budget {price} €), audience "{aud}".
Style HUMAN: ton "je/te", une mini-anecdote réelle, zéro ton robotique.
Retourne STRICTEMENT un objet JSON valide avec ces clés:
{{
 "hook": "accroche 3s qui arrête le scroll (max 12 mots)",
 "script": "script voix off 70-85 mots, ton humain, explique le produit + 1 avantage + 1 limite, finit par 'Lien en bio.'",
 "caption": "légende TikTok, 1 emoji, ton humain, contient 'Lien en bio'",
 "hashtags": ["#setup","#teletravail"],
 "human_note": "1 phrase touchante/humaine à afficher à l'écran (max 10 mots)"
}}"""

def chat_agnes(prompt, retries=6):
    body={"model":"agnes-3.0-flash","messages":[{"role":"user","content":prompt}],"temperature":0.9}
    for attempt in range(retries):
        try:
            req=urllib.request.Request(BASE+"/chat/completions",data=json.dumps(body).encode(),
                headers={"Authorization":"Bearer "+AGNES,"Content-Type":"application/json"})
            d=json.load(urllib.request.urlopen(req,timeout=60))
            return d["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code==429 and attempt<retries-1:
                time.sleep(4*(attempt+1)); continue
            raise
    raise RuntimeError("429 persistant")

def generate_brief(name, price, aud):
    txt=chat_agnes(PROMPT.format(name=name,price=price,aud=aud))
    m=re.search(r"\{[\s\S]*\}", txt)
    if not m:
        raise ValueError("Pas de JSON: "+txt[:120])
    return json.loads(m.group(0))

# ---------- 2) Voix off (Gemini TTS) ----------
def tts(text, out_wav, retries=6):
    body={"contents":[{"parts":[{"text":text}]}],
          "generationConfig":{"responseModalities":["AUDIO"],
          "speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Kore"}}}}}
    for attempt in range(retries):
        try:
            req=urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={GOOGLE}",
                data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
            d=json.load(urllib.request.urlopen(req,timeout=90))
            data=d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
            raw=base64.b64decode(data)
            import wave
            with wave.open(str(out_wav),"wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(raw)
            return out_wav
        except urllib.error.HTTPError as e:
            if e.code==429 and attempt<retries-1:
                time.sleep(4*(attempt+1)); continue
            raise
    raise RuntimeError("429 TTS")

# ---------- 3) Vidéo ----------
def build_video(slides, audio, out_mp4, per_slide=None):
    slides=[str(s) for s in slides]
    # durée audio
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(audio)],
                     capture_output=True,text=True)
    total=float((r.stdout or "8").strip() or 8)
    n=len(slides)
    d=per_slide or max(2.5, total/n)
    XF=0.4
    inputs=[]
    for s in slides: inputs+=["-loop","1","-t",str(d),"-i",s]
    fc=[f"[{i}:v]scale=1080:1920,setsar=1,fps=30[v{i}]" for i in range(n)]
    prev="v0"; off=d-XF
    for i in range(1,n):
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.2f}[x{i}]")
        prev=f"x{i}"; off+=d-XF
    vtotal=d+(n-1)*(d-XF)
    cmd=["ffmpeg","-y"]+inputs+["-i",str(audio),
        "-filter_complex",";".join(fc),"-map",f"[{prev}]","-map",f"{n}:a",
        "-c:v","libx264","-pix_fmt","yuv420p","-r","30","-c:a","aac","-shortest","-t",f"{vtotal:.2f}",str(out_mp4)]
    subprocess.run(cmd,capture_output=True)
    return out_mp4.exists()

if __name__=="__main__":
    import sys
    b=generate_brief("Support ordinateur portable","55","télétravail")
    print(json.dumps(b,ensure_ascii=False,indent=2))