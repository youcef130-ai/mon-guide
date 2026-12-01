"""Publication automatique TikTok (API officielle Content Posting).
- Lit content_calendar.json, publie le prochain post (photo carrousel).
- SANS token: n'envoie rien et l'indique (mode préparation).
- Token via variable d'env TIKTOK_ACCESS_TOKEN (OAuth à faire une fois).

NOTE: à tester une fois le compte connecté (app développeur TikTok + OAuth).
"""
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent
CAL = ROOT / "content_calendar.json"
STATE = ROOT / ".post_state.json"
API = "https://open.tiktokapis.com/v2"
TOKEN = os.environ.get("TIKTOK_ACCESS_TOKEN", "")


def next_item():
    cal = json.loads(CAL.read_text(encoding="utf-8"))
    idx = json.loads(STATE.read_text()).get("idx", 0) if STATE.exists() else 0
    if idx >= len(cal):
        return None
    return cal[idx], idx


def save_idx(i):
    STATE.write_text(json.dumps({"idx": i}))


def _req(method, url, **kw):
    import requests
    for attempt in range(5):
        r = requests.request(method, url, **kw)
        if r.status_code == 429:  # rate limit -> backoff exponentiel
            wait = 60 * (attempt + 1)
            print(f"[429] limite atteinte, pause {wait}s...")
            time.sleep(wait)
            continue
        return r
    return r


def upload_photo(token, path):
    # 1) init
    init = _req("POST", f"{API}/post/publish/file/upload",
                headers={"Authorization": f"Bearer {token}"},
                files={"file": open(path, "rb")}).json()
    return init


def post_photo(token, item):
    # Flux photo: uploader chaque image puis publier (content/init, FILE_SOURCE).
    for p in item["slides"]:
        upload_photo(token, p)
    body = {
        "post_info": {
            "title": item["caption"][:150],
            "description": item["caption"],
            "privacy_level": "PUBLIC_TO_EVERYONE",
            "disable_comment": False,
            "disable_duet": False,
            "disable_stitch": False,
        },
        "source_info": {
            "source": "FILE_SOURCE",
            "photo_cover_index": 0,
            "photo_images": item["slides"],
        },
    }
    r = _req("POST", f"{API}/post/publish/content/init/",
               headers={"Authorization": f"Bearer {token}",
                        "Content-Type": "application/json; charset=UTF-8"},
               json=body)
    return r.json()


def main():
    if not TOKEN:
        print("[prep] TIKTOK_ACCESS_TOKEN absent -> aucun post envoyé (mode préparation).")
        print("       Connecte le compte (OAuth) puis relance.")
        return
    nxt = next_item()
    if not nxt:
        print("[done] tous les posts du calendrier ont été publiés.")
        return
    item, idx = nxt
    res = post_photo(TOKEN, item)
    print("[tiktok]", json.dumps(res)[:300])
    if res.get("data", {}).get("publish_id") or res.get("publish_id"):
        save_idx(idx + 1)
        print(f"[ok] post {item['id']} publié.")


if __name__ == "__main__":
    main()