# -*- coding: utf-8 -*-
"""
motion.py — Moteur de motion design (vraies vidéos animées, 1080x1920).
Typographie cinétique, easing, formes flottantes, transitions, barre de progression.
Rendu frame par frame (PIL) -> ffmpeg (rawvideo) -> mp4 + voix off.
"""
import math, subprocess, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FPS = 30
FONTS = Path(r"C:/Users/PC/tiktok-carousel-generator/fonts")
F_TITLE = FONTS/"LeagueSpartan"/"LeagueSpartan-Black.ttf"
F_BODY = FONTS/"Poppins"/"Poppins-SemiBold.ttf"
F_BODY_R = FONTS/"Poppins"/"Poppins-Medium.ttf"

def font(path, size):
    try: return ImageFont.truetype(str(path), size)
    except: return ImageFont.load_default()

# ---------- easing ----------
def clamp(x): return max(0.0, min(1.0, x))
def ease_out_cubic(t): t=clamp(t); return 1-(1-t)**3
def ease_in_out_cubic(t):
    t=clamp(t)
    return 4*t*t*t if t<0.5 else 1-((-2*t+2)**3)/2
def spring(t):
    t=clamp(t)
    return 1 - math.cos(t*math.pi*1.5) * math.exp(-t*4)

def lerp(a,b,t): return a+(b-a)*t

# ---------- background ----------
def bg_frame(t, c1=(11,14,23), c2=(27,36,64)):
    img = Image.new("RGB",(W,H),c1)
    d = ImageDraw.Draw(img)
    for y in range(0,H,4):
        tt=y/H
        col=tuple(int(c1[i]+(c2[i]-c1[i])*tt) for i in range(3))
        d.rectangle([0,y,W,y+4],fill=col)
    # floating blurred shapes
    shapes = Image.new("RGBA",(W,H),(0,0,0,0))
    sd = ImageDraw.Draw(shapes)
    for k in range(5):
        px = (W*0.2 + k*W*0.18 + math.sin(t*0.7+k)*60) % W
        py = (H*0.15 + k*H*0.16 + math.cos(t*0.5+k)*80) % H
        r = 120 + k*30
        a = 16 + k*4
        sd.ellipse([px-r,py-r,px+r,py+r], fill=(91,140,255,a))
    shapes = shapes.filter(ImageFilter.GaussianBlur(60))
    img = Image.alpha_composite(img.convert("RGBA"), shapes)
    return img

def vignette(img):
    m = Image.new("L",(W,H),0)
    d=ImageDraw.Draw(m)
    d.ellipse([-W*0.25,-H*0.15,W*1.25,H*1.15], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(200))
    dark = Image.new("RGBA",(W,H),(0,0,0,150))
    return Image.composite(img, Image.alpha_composite(img,dark), m)

# ---------- text helpers ----------
def text_layer(size, text, fnt, fill, alpha=255, stroke=0, stroke_fill=(0,0,0,255)):
    layer = Image.new("RGBA", size, (0,0,0,0))
    d = ImageDraw.Draw(layer)
    d.text((0,0), text, font=fnt, fill=fill+(alpha,), stroke_width=stroke, stroke_fill=stroke_fill)
    return layer

def wrap(d, text, fnt, maxw):
    out, cur = [], ""
    for w in text.split():
        t=(cur+" "+w).strip()
        if d.textlength(t,font=fnt)<=maxw: cur=t
        else:
            if cur: out.append(cur)
            cur=w
    if cur: out.append(cur)
    return out

def paste_center(base, layer, cx, cy, scale=1.0, alpha=1.0):
    if scale!=1.0:
        nw,nh=int(layer.width*scale),int(layer.height*scale)
        layer=layer.resize((max(1,nw),max(1,nh)), Image.Resampling.BILINEAR)
    if alpha<1.0:
        a=layer.split()[3].point(lambda p:int(p*alpha))
        layer.putalpha(a)
    base.alpha_composite(layer, (int(cx-layer.width/2), int(cy-layer.height/2)))

def draw_text_block(base, lines, fnt, x, y, fill, alpha=255, lh=None, stroke=0):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    asc,desc=fnt.getmetrics(); lh=lh or (asc+desc+8)
    for i,ln in enumerate(lines):
        d.text((x,y+i*lh), ln, font=fnt, fill=fill+(alpha,), stroke_width=stroke, stroke_fill=(0,0,0,255))
    base.alpha_composite(layer)

def pill(base, x, y, text, fnt, bg, fg=(255,255,255,255), padx=28, pady=14, alpha=255):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    bg3=tuple(bg[:3])
    tw=d.textlength(text,font=fnt); asc,desc=fnt.getmetrics(); th=asc+desc
    box=[x,y,x+tw+padx*2,y+th+pady*2]
    d.rounded_rectangle(box, radius=(box[3]-box[1])//2, fill=bg3+(alpha,))
    d.text((x+padx,y+pady), text, font=fnt, fill=fg)
    base.alpha_composite(layer)
    return box[2]-box[0]

# ---------- scenes ----------
def scene_hook(base, t, brief, accent):
    # t 0..1
    a1 = ease_out_cubic((t-0.05)/0.35)
    a2 = ease_out_cubic((t-0.30)/0.40)
    # accent bar
    bw = int(140*a1)
    d=ImageDraw.Draw(base)
    d.rounded_rectangle([70,1150,70+bw,1150+16], radius=8, fill=accent+(255,))
    ft=font(F_TITLE, 100)
    lines=wrap(d, brief["hook"], ft, W-140)[:3]
    y=1210
    for i,ln in enumerate(lines):
        aa=ease_out_cubic((t-0.10-i*0.08)/0.35)
        layer=text_layer((W,200), ln, ft, (255,255,255), alpha=int(255*aa))
        paste_center(base, layer, W//2, y+60, scale=lerp(0.85,1.0,aa), alpha=aa)
        y+=118
    fs=font(F_BODY_R, 46)
    sl=wrap(d, brief["human_note"], fs, W-160)[:2]
    for i,ln in enumerate(sl):
        aa=ease_out_cubic((t-0.45-i*0.08)/0.35)
        layer=text_layer((W,120), ln, fs, (199,211,245), alpha=int(255*aa))
        paste_center(base, layer, W//2, y+30+i*58, alpha=aa)
    return base

def scene_product(base, t, p, accent):
    a1=ease_out_cubic(t/0.4)
    d=ImageDraw.Draw(base)
    d.rounded_rectangle([70,1120,70+int(140*a1),1120+16], radius=8, fill=accent+(255,))
    ft=font(F_TITLE, 92)
    lines=wrap(d, p["title"], ft, W-140)[:2]
    y=1180
    for i,ln in enumerate(lines):
        aa=ease_out_cubic((t-0.05-i*0.08)/0.4)
        layer=text_layer((W,200), ln, ft, (255,255,255), alpha=int(255*aa))
        paste_center(base, layer, W//2, y+50, scale=lerp(0.9,1.0,aa), alpha=aa); y+=104
    # price chip
    aa=ease_out_cubic((t-0.35)/0.4)
    if aa>0:
        fp=font(F_BODY, 44)
        pill(base, 70, y+10, f"Budget {p['price']} €", fp, accent+(int(235*aa),), alpha=int(255*aa))
    # pros
    fp=font(F_BODY, 32)
    x=70; yy=y+110
    for i,pr in enumerate(p.get("pros",[])[:3]):
        aa=ease_out_cubic((t-0.5-i*0.1)/0.35)
        if aa<=0: continue
        tw=d.textlength("+ "+pr, font=fp)
        if x+tw+60>W-70: x=70; yy+=70
        pill(base, x, yy, "+ "+pr, fp, (255,255,255), fg=(235,240,255,int(255*aa)), padx=20, pady=12, alpha=int(26*aa))
        x+=tw+80
    return base

def scene_benefits(base, t, p, accent):
    ft=font(F_TITLE, 88)
    d=ImageDraw.Draw(base)
    head="Pourquoi on le recommande"
    aa=ease_out_cubic(t/0.3)
    layer=text_layer((W,200), head, ft, (255,255,255), alpha=int(255*aa))
    paste_center(base, layer, W//2, 1180, scale=lerp(0.9,1.0,aa), alpha=aa)
    fb=font(F_BODY, 44)
    items=p.get("pros",[])[:3] or [p.get("blurb","")]
    y=1320
    for i,it in enumerate(items):
        aa=ease_out_cubic((t-0.25-i*0.15)/0.4)
        if aa<=0: continue
        layer=text_layer((W,120), f"•  {it}", fb, (235,240,255), alpha=int(255*aa))
        paste_center(base, layer, W//2, y, alpha=aa); y+=90
    return base

def scene_cta(base, t, accent):
    d=ImageDraw.Draw(base)
    ft=font(F_TITLE, 96)
    aa=ease_out_cubic(t/0.35)
    layer=text_layer((W,220), "Lien en bio", ft, (255,255,255), alpha=int(255*aa))
    paste_center(base, layer, W//2, 1200, scale=lerp(0.85,1.0,aa), alpha=aa)
    # pulsing button
    pulse=1.0+0.04*math.sin(t*math.pi*4)
    fb=font(F_BODY, 42)
    txt="Voir les offres"
    tw=fb.getlength(txt)
    bw=(tw+120)*pulse; bh=110*pulse
    x=(W-bw)/2; y=1360
    d.rounded_rectangle([x,y,x+bw,y+bh], radius=bh/2, fill=accent+(255,))
    d.text((x+(bw-tw)/2, y+(bh-60)/2), txt, font=fb, fill=(255,255,255,255))
    return base

SCENES=[scene_hook, scene_product, scene_benefits, scene_cta]

# ---------- render ----------
def render(brief, p, audio_path, out_path, accent=(91,140,255)):
    # audio duration
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(audio_path)],capture_output=True,text=True)
    total=float((r.stdout or "14").strip() or 14)
    n=len(SCENES)
    per=total/n
    frames=int(total*FPS)
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
         "-i",str(audio_path),"-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","20",
         "-c:a","aac","-shortest",str(out_path)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for f in range(frames):
        t=f/FPS
        si=min(n-1, int(t/per))
        lt=(t-si*per)/per
        img=bg_frame(t)
        img=SCENES[si](img, clamp(lt), brief, accent) if si==0 else (
            SCENES[si](img, clamp(lt), p, accent) if si in (1,2) else SCENES[si](img, clamp(lt), accent))
        img=vignette(img).convert("RGB")
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()
    return Path(out_path).exists()

if __name__=="__main__":
    import agent
    b=agent.generate_brief("Support ordinateur portable","55","télétravail")
    p={"title":"Support ordinateur portable","price":"55","pros":["Stable","Aluminium","Design"]}
    agent.tts(b["script"],"/tmp/v.wav")
    render(b,p,"/tmp/v.wav","/tmp/motion.mp4")
    print("OK /tmp/motion.mp4")