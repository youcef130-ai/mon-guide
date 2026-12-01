# -*- coding: utf-8 -*-
"""
auto_post.py — publie automatiquement des posts photo TikTok via le navigateur
(Playwright), en réutilisant les cookies TikTok. SANS API développeur.

Flux: vérifie le post (verify_post.py) -> upload des PNG -> légende -> Publier.
La progression est suivie dans post_queue.json.
"""
import json, os, sys, time, glob, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
COOKIES = ROOT / "tiktok_cookies.json"
QUEUE = ROOT / "post_queue.json"
LOG = ROOT / "auto_post.log"
UPLOAD_URL = "https://www.tiktok.com/tiktokstudio/upload?item_type=photo&lang=fr&tab=photo"
FOLLOW_CTA = "👉 Abonne-toi pour plus de comparatifs setup chaque jour."

def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def load_queue():
    if QUEUE.exists():
        return json.loads(QUEUE.read_text(encoding="utf-8"))
    return {"index": 0}

def save_queue(q):
    QUEUE.write_text(json.dumps(q), encoding="utf-8")

def next_post(q):
    posts = sorted([p for p in (ROOT / "social").glob("post-*") if p.is_dir()])
    if not posts:
        return None
    return posts[q["index"] % len(posts)]

def verify(pid: str) -> bool:
    """Vérificateur AVANT publication."""
    r = subprocess.run([sys.executable, str(ROOT / "verify_post.py"), pid],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for ln in (r.stdout or "").splitlines():
        log("  verify: " + ln)
    return r.returncode == 0

def main():
    q = load_queue()
    post = next_post(q)
    if not post:
        log("Aucun dossier social/post-* trouvé."); return 1
    # Agent IA: régénère brief + carrousel avant publication
    try:
        import run_agent
        idx = int(post.name.split("-")[1]) - 1
        log(f"Agent IA: brief + carrousel pour {post.name}…")
        run_agent.process(idx, make_video=False)
    except Exception as e:
        log(f"Agent IA indisponible: {e}")
    imgs = sorted(glob.glob(str(post / "*.png")))
    capf = post / "caption.txt"
    caption = capf.read_text(encoding="utf-8").strip() if capf.exists() else ""
    if FOLLOW_CTA not in caption:
        caption = (caption + "\n" + FOLLOW_CTA).strip()
    if not imgs:
        log(f"Pas d'images dans {post}"); return 1
    if not COOKIES.exists():
        log("tiktok_cookies.json manquant — connecte-toi d'abord."); return 2

    # 1) Vérificateur
    log(f"Vérification de {post.name}…")
    if not verify(post.name):
        log("❌ Vérification échouée — publication annulée."); return 10

    cookies = json.loads(COOKIES.read_text(encoding="utf-8"))
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(locale="fr-FR")
        ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
        ctx.add_cookies(cookies)
        page = ctx.new_page()
        log(f"Publication de {post.name} ({len(imgs)} images)")
        page.goto(UPLOAD_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)
        if "login" in page.url or page.get_by_text("Se connecter").count() > 0:
            log("Non connecté (cookies expirés)."); browser.close(); return 2
        # upload
        try:
            with page.expect_file_chooser(timeout=15000) as fc:
                page.get_by_role("button", name="Sélectionner des photos").click()
            fc.value.set_files(imgs)
        except Exception as e:
            log(f"Erreur upload: {e}"); browser.close(); return 3
        page.wait_for_timeout(6000)
        # caption: contenteditable + clavier (fiable)
        try:
            target = None
            for _ in range(12):
                eds = page.locator('div[contenteditable="true"]')
                for i in range(eds.count()):
                    el = eds.nth(i)
                    if el.is_visible():
                        target = el; break
                if target: break
                page.wait_for_timeout(1000)
            if target is None:
                raise RuntimeError("aucun éditeur de légende visible")
            target.click()
            page.wait_for_timeout(300)
            page.keyboard.press("Control+A"); page.keyboard.press("Delete")
            page.wait_for_timeout(200)
            page.keyboard.insert_text(caption)
            page.wait_for_timeout(1200)
            got = target.inner_text()
            log(f"Légende appliquée ({len(got)} car.) — {'OK' if got.strip() == caption.strip() else 'À vérifier'}")
        except Exception as e:
            log(f"Erreur légende: {e}")
        page.wait_for_timeout(1500)
        # publier
        try:
            page.get_by_role("button", name="Publier").click()
        except Exception as e:
            log(f"Erreur clic Publier: {e}"); browser.close(); return 4
        page.wait_for_timeout(8000)
        ok = "Publications" in page.content()
        log(f"Résultat: {'publié' if ok else 'à vérifier'} (page={page.url})")
        browser.close()
    q["index"] = (q["index"] + 1) % 999
    save_queue(q)
    log(f"Prochaine index={q['index']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())