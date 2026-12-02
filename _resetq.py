import json
from pathlib import Path
ROOT = Path(r"C:/Users/PC/affiliate-site")
for q in ["post_queue.json","video_queue.json"]:
    p = ROOT/q
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        d["index"] = 0
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        print(q, "reset -> 0")
