import json, re
from pathlib import Path
ROOT = Path(r"C:/Users/PC/affiliate-site")
DIST = ROOT/"dist"
BASE = "https://mon-guide.pages.dev"
# sitemap
urls = []
for f in DIST.rglob("*.html"):
    rel = f.relative_to(DIST).as_posix()
    if rel == "index.html": urls.append(BASE+"/")
    else: urls.append(BASE+"/"+rel)
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in urls:
    sitemap += f"  <url><loc>{u}</loc></url>\n"
sitemap += "</urlset>\n"
(DIST/"sitemap.xml").write_text(sitemap, encoding="utf-8")
(DIST/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+BASE+"/sitemap.xml\n", encoding="utf-8")
# JSON-LD WebSite sur l'accueil
idx = DIST/"index.html"
if idx.exists():
    html = idx.read_text(encoding="utf-8")
    if 'application/ld+json' not in html:
        ld = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite","name":"Le Guide Setup","url":"'+BASE+'"}</script>'
        html = html.replace("</head>", ld+"\n</head>")
        idx.write_text(html, encoding="utf-8")
print("SEO OK:", len(urls), "urls")
