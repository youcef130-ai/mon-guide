# -*- coding: utf-8 -*-
"""
auto_video.py — publie une vidéo TikTok (video.mp4) via Playwright + cookies.
Vérifie le post avant (verify_post.py), puis upload vidéo -> légende -> Publier.
"""
import json, sys, time, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
COOKIES = ROOT/"tiktok_cookies.json"
QUEUE = ROOT/"video_queue.json"
LOG = ROOT/"auto_video.log"
UPLOAD_URL = "https://www.tiktok.com/tiktokstudio/upload?item_type=video&lang=fr&tab=video"
FOLLOW_CTA = "👉 Abonne-toi pour plus de comparatifs setup chaque jour."

def log(m):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {m}"
    print(line)
    with open(LOG,"a",encoding="utf-8") as f: f.write(line+"\n")

def load_queue():
    return json.loads(QUEUE.read_text(encoding="utf-8")) if QUEUE.exists() else {"index":0}
def save_queue(q): QUEUE.write_text(json.dumps(q),encoding="utf-8")

def next_post(q):
    posts = sorted([p for p in (ROOT/"social").glob("post-*") if p.is_dir() and (p/"video.mp4").exists()])
    return posts[q["index"] % len(posts)] if posts else None

def verify(pid):
    r = subprocess.run([sys.executable,str(ROOT/"verify_post.py"),pid],capture_output=True,text=True,encoding="utf-8",errors="replace")
    for ln in (r.stdout or "").splitlines(): log("  verify: "+ln)
    return r.returncode == 0

def main():
    q = load_queue()
    post = next_post(q)
    if not post:
        log("Aucune vidéo (video.mp4) trouvée."); return 1
    # Agent IA: régénère brief + carrousel + voix off + vidéo
    try:
        import run_agent
        idx = int(post.name.split("-")[1]) - 1
        log(f"Agent IA: brief + voix off + vidéo pour {post.name}…")
        run_agent.process(idx, make_video=True)
    except Exception as e:
        log(f"Agent IA indisponible: {e}")
    video = post/"video.mp4"
    capf = post/"caption.txt"
    caption = capf.read_text(encoding="utf-8").strip() if capf.exists() else ""
    if FOLLOW_CTA not in caption: caption = (caption+"\n"+FOLLOW_CTA).strip()
    if not COOKIES.exists():
        log("tiktok_cookies.json manquant."); return 2
    log(f"Vérification de {post.name}…")
    if not verify(post.name):
        log("❌ Vérification échouée — annulé."); return 10

    cookies = json.loads(COOKIES.read_text(encoding="utf-8"))
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        ctx = b.new_context(locale="fr-FR")
        ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
        ctx.add_cookies(cookies)
        pg = ctx.new_page()
        log(f"Publication vidéo {post.name}")
        pg.goto(UPLOAD_URL, wait_until="domcontentloaded", timeout=60000)
        pg.wait_for_timeout(4000)
        if "login" in pg.url or pg.get_by_text("Se connecter").count()>0:
            log("Non connecté."); b.close(); return 2
        try:
            with pg.expect_file_chooser(timeout=15000) as fc:
                pg.locator('button[data-e2e="select_video_button"]').click()
            fc.value.set_files(str(video))
        except Exception as e:
            log(f"Erreur upload: {e}"); b.close(); return 3
        pg.wait_for_timeout(15000)
        # fermer les modaux TikTok (nouveautés + vérification contenu)
        for name in ["J'ai compris", "Annuler"]:
            try:
                btn = pg.get_by_role("button", name=name)
                if btn.count() > 0 and btn.first.is_visible():
                    btn.first.click(timeout=3000)
                    pg.wait_for_timeout(800)
                    log(f"Modal fermé: {name}")
            except Exception:
                pass
        # fermer le tour produit (joyride) qui bloque les clics
        try:
            pg.keyboard.press("Escape"); pg.wait_for_timeout(400)
        except Exception:
            pass
        for name in ["Passer", "Ignorer", "Skip"]:
            try:
                btn = pg.get_by_role("button", name=name)
                if btn.count() > 0 and btn.first.is_visible():
                    btn.first.click(timeout=2500); pg.wait_for_timeout(500)
                    log(f"Tour fermé: {name}")
            except Exception:
                pass
        # légende
        try:
            eds = pg.locator('div[contenteditable="true"]')
            target=None
            for i in range(eds.count()):
                el=eds.nth(i)
                if el.is_visible(): target=el; break
            if target is None and eds.count()>0: target=eds.first
            target.click(); pg.wait_for_timeout(300)
            pg.keyboard.press("Control+A"); pg.keyboard.press("Delete"); pg.wait_for_timeout(200)
            pg.keyboard.insert_text(caption); pg.wait_for_timeout(1200)
            got=target.inner_text()
            log(f"Légende appliquée ({len(got)} car.) — {'OK' if got.strip()==caption.strip() else 'À vérifier'}")
        except Exception as e:
            log(f"Erreur légende: {e}")
        pg.wait_for_timeout(2000)
        # re-fermer un éventuel modal apparu entre-temps
        for name in ["J'ai compris", "Annuler"]:
            try:
                btn = pg.get_by_role("button", name=name)
                if btn.count() > 0 and btn.first.is_visible():
                    btn.first.click(timeout=2500)
                    pg.wait_for_timeout(600)
            except Exception:
                pass
        try:
            pg.get_by_role("button", name="Publier").click()
        except Exception as e:
            log(f"Erreur Publier: {e}"); b.close(); return 4
        pg.wait_for_timeout(9000)
        ok = "Publications" in pg.content()
        log(f"Résultat: {'publié' if ok else 'à vérifier'} (page={pg.url})")
        b.close()
    q["index"]=(q["index"]+1)%999; save_queue(q)
    log(f"Prochaine index={q['index']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())