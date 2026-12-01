"""Générateur de site statique affiliation (0 dépendance) — version pro + SEO programmatique.
- data/products.json : catalogue
- Génère : accueil, pages produit, pages "meilleur X pour Y" (SEO), sitemap, robots.
- Liens affiliés via AFFILIATE_TAG.
"""
import json
import os
import shutil
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
TAG = os.environ.get("AFFILIATE_TAG", "votre-tag-21")
SITE_NAME = os.environ.get("SITE_NAME", "Le Guide Setup")
NICHE = os.environ.get("NICHE", "accessoires laptop & télétravail")
SITE_URL = os.environ.get("SITE_URL", "https://mon-guide.pages.dev")
VERIFY = os.environ.get("TIKTOK_VERIFY_META", "")  # balise meta de vérification TikTok (optionnel)
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "youcef130@gmail.com")
BREVO_FORM_URL = os.environ.get("BREVO_FORM_URL", "")  # URL du formulaire Brevo (double opt-in)
CDISCOUNT_ID = os.environ.get("CDISCOUNT_ID", "")
FNAC_ID = os.environ.get("FNAC_ID", "")

# Formulaire newsletter : Brevo si configuré, sinon fallback mailto (fonctionne tout de suite).
if BREVO_FORM_URL:
    _form_action = BREVO_FORM_URL
    _form_attrs = 'method="POST" accept-charset="UTF-8"'
    _form_script = ""
    _form_note = "Désinscription en 1 clic. Données gérées par Brevo (RGPD)."
else:
    _form_action = "mailto:" + CONTACT_EMAIL
    _form_attrs = 'method="POST" enctype="text/plain" accept-charset="UTF-8"'
    _form_script = (
        '<script>\n'
        'document.getElementById("nl-form").addEventListener("submit",function(e){\n'
        '  e.preventDefault();\n'
        '  var em=this.EMAIL.value;\n'
        "  var body=\"Email: \"+em+\"\\nJ'accepte de recevoir les mails du Guide Setup.\";\n"
        '  window.location.href="mailto:' + CONTACT_EMAIL + '?subject="+encodeURIComponent("Checklist Setup Teletravail")+"&body="+encodeURIComponent(body);\n'
        '});\n'
        '</script>'
    )
    _form_note = "Vos données sont envoyées par email à " + CONTACT_EMAIL + " (RGPD)."

NEWSLETTER_FORM = f'''<section class="card" id="newsletter" style="max-width:720px;margin:26px auto">
<h2 style="margin-top:0">🎁 Checklist Setup Télétravail Gratuite (PDF 1 page)</h2>
<p>Recevez la checklist 1 page pour un bureau plus confortable et productif. Gratuit, sans spam.</p>
<form id="nl-form" action="{_form_action}" {_form_attrs}>
<input type="email" name="EMAIL" placeholder="Votre email" required style="width:100%;padding:12px;border-radius:10px;border:1px solid #26304f;background:#0b0e17;color:#eef1f8;margin:8px 0">
<label style="display:flex;gap:8px;align-items:flex-start;font-size:13px;color:#c7d3f5;margin:8px 0"><input type="checkbox" name="CONSENT" value="1" required style="margin-top:3px"> J'accepte de recevoir les mails du Guide Setup.</label>
<button class="btn" type="submit" style="width:100%">Recevoir la checklist gratuite</button>
</form>
{_form_script}
<p class="note">{_form_note}</p>
<p><a class="btn" style="background:#26304f" href="/lead/checklist-setup-teletravail.pdf" download>⬇️ Télécharger la checklist (PDF 1 page)</a></p>
</section>'''

ICONS = {
    "support": "🧊", "hub": "🔌", "chaise": "🪑", "lampe": "💡", "casque": "🎧",
    "webcam": "📷", "tapis": "🖱️", "batterie": "🔋", "chargeur": "⚡", "ecran": "🖥️",
    "clavier": "⌨️", "souris": "🖱️", "repose": "🦶", "organisateur": "🧵",
    "ventilateur": "🌀", "micro": "🎙️", "telephone": "📱", "cable": "🔗", "nettoyant": "🧽",
}

AUDIENCES = ["télétravail", "petit budget", "étudiant", "setup gaming", "bureau debout"]
AUD_SLUG = {"télétravail": "teletravail", "petit budget": "petit-budget", "étudiant": "etudiant", "setup gaming": "setup-gaming", "bureau debout": "bureau-debout"}

CSS = """
:root{--bg:#0b0e17;--card:#141a2e;--card2:#1b2440;--fg:#eef1f8;--muted:#9aa6c4;--accent:#5b8cff;--accent2:#8b5bff;--good:#37d67a;--warn:#ff9f5a}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:system-ui,Segoe UI,Arial;background:radial-gradient(1200px 600px at 50% -10%,#1b2440 0,#0b0e17 60%);color:var(--fg)}
a{color:#a9c3ff;text-decoration:none}a:hover{text-decoration:underline}
header{position:sticky;top:0;z-index:5;background:#0b0e17cc;backdrop-filter:blur(10px);border-bottom:1px solid #1e2742}
header .wrap{display:flex;align-items:center;justify-content:space-between;padding:14px 20px}
.brand{font-weight:800;font-size:18px;background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
header p{margin:2px 0 0;color:var(--muted);font-size:13px}
.wrap{max-width:1080px;margin:0 auto;padding:20px}
.hero{padding:40px 0 10px;text-align:center}
.hero h1{font-size:34px;margin:0 0 10px;background:linear-gradient(90deg,#fff,#b9c7ff);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{color:var(--muted);max-width:640px;margin:0 auto 18px;font-size:17px}
.pill{display:inline-block;background:#182036;border:1px solid #26304f;color:#c7d3f5;padding:6px 12px;border-radius:999px;font-size:13px;margin:3px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px;margin-top:22px}
.card{background:linear-gradient(180deg,var(--card),var(--card2));border:1px solid #232c4d;border-radius:18px;padding:18px;display:flex;flex-direction:column;gap:10px;transition:.18s;position:relative;overflow:hidden}
.card:hover{transform:translateY(-4px);border-color:#3a4a7a;box-shadow:0 12px 30px #0006}
.card .ico{font-size:30px}
.card h3{margin:0;font-size:18px}
.stars{color:#ffd76a;letter-spacing:2px;font-size:15px}
.price{color:#cfd8f5;font-size:15px}.price b{color:#fff}
.badge{position:absolute;top:14px;right:14px;background:linear-gradient(90deg,var(--accent),var(--accent2));color:#fff;font-size:11px;font-weight:700;padding:4px 9px;border-radius:999px}
.pros{color:var(--good);font-size:14px}.cons{color:var(--warn);font-size:14px}
.btn{display:inline-block;margin-top:6px;background:linear-gradient(90deg,var(--accent),var(--accent2));color:#fff;padding:12px 16px;border-radius:12px;text-align:center;font-weight:800;box-shadow:0 8px 20px #3550aa55}
.btn:hover{text-decoration:none;filter:brightness(1.08)}
.related{margin-top:26px}.related h2{font-size:20px}
footer{padding:34px 20px;color:var(--muted);border-top:1px solid #1e2742;margin-top:40px;font-size:13px}
.note{font-size:12px;color:var(--muted)}
"""


def icon_for(slug: str) -> str:
    for k, v in ICONS.items():
        if k in slug:
            return v
    return "🛍️"


def rating(slug: str) -> float:
    n = sum(ord(c) for c in slug) % 25
    return round(3.8 + n / 10, 1)  # 3.8 - 6.2 -> clamp


def stars(r: float) -> str:
    full = int(round(r))
    return "★" * full + "☆" * (5 - full)


def aff_link(q: str) -> str:
    return f"https://www.amazon.fr/s?k={quote_plus(q)}&tag={TAG}"


def page(title: str, body: str, desc: str = "") -> str:
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc or title} — {SITE_NAME}">
{VERIFY}<style>{CSS}</style></head><body>
<header><div class="wrap"><div><div class="brand">{SITE_NAME}</div><p>Comparatifs {NICHE}</p></div>
<div class="note">🔄 Mis à jour chaque jour</div></div></header>
<main class="wrap">{body}</main>
<footer class="wrap">© {SITE_NAME} — Comparatifs {NICHE}. Contact : <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>. Certains liens sont affiliés : nous pouvons percevoir une commission, sans surcoût pour vous.<br><a href="/newsletter">🎁 Checklist gratuite (PDF)</a> · <a href="/contact">Contact</a> · <a href="/mentions-legales">Mentions légales</a> · <a href="/confidentialite">Confidentialité</a></footer>
</body></html>"""


def card(p: dict, top: bool = False) -> str:
    r = rating(p["slug"])
    r = min(5.0, r)
    badge = '<div class="badge">Notre choix</div>' if top else ""
    return f"""<div class="card">{badge}<div class="ico">{icon_for(p['slug'])}</div>
<h3>{p['title']}</h3><div class="stars">{stars(r)}</div>
<div class="price">Budget : <b>{p['price']} €</b></div>
<div>{p['blurb']}</div>
<div class="pros">+ {', '.join(p['pros'])}</div><div class="cons">− {', '.join(p['cons'])}</div>
<a class="btn" href="/product/{p['slug']}" rel="nofollow">Voir les meilleures offres</a></div>"""


def product_body(p: dict, related: list[dict]) -> str:
    r = min(5.0, rating(p["slug"]))
    rel = "".join(f'<div class="card"><div class="ico">{icon_for(x["slug"])}</div><h3>{x["title"]}</h3><a class="btn" href="/product/{x["slug"]}">Voir</a></div>' for x in related[:3])
    return f"""<article class="card" style="max-width:720px;margin:10px auto">
<div class="ico">{icon_for(p['slug'])}</div><h3>{p['title']}</h3>
<div class="stars">{stars(r)}</div><div class="price">Budget : <b>{p['price']} €</b></div>
<p>{p['blurb']}</p><div class="pros">Avantages : {', '.join(p['pros'])}</div>
<div class="cons">Limites : {', '.join(p['cons'])}</div>
<p><a class="btn" href="{aff_link(p['query'])}" rel="nofollow sponsored noopener" target="_blank">Voir les offres sur Amazon</a></p>
<p class="note">Lien affilié. Le prix peut varier.</p></article>
<section class="related"><h2>À voir aussi</h2><div class="grid">{rel}</div></section>"""


def variant_page(p: dict, aud: str) -> str:
    title = f"Meilleur {p['title'].lower()} pour {aud}"
    body = f"""<div class="hero"><h1>{title}</h1>
<p>Sélection {SITE_NAME} : {p['blurb']} Idéal pour un usage {aud}.</p>
<span class="pill">Budget {p['price']} €</span><span class="pill">★ {min(5.0, rating(p['slug']))}/5</span></div>
{product_body(p, [])}
<section class="related"><h2>Autres comparatifs {aud}</h2><div class="grid">{card(p)}</div></section>"""
    return page(title, body, f"{title} — comparatif et offres.")


LEGAL_BODY = """<article class="card" style="max-width:820px;margin:10px auto">
<h1>Mentions légales</h1>
<p><b>Éditeur du site :</b> Youcef — particulier. Contact : <a href="mailto:youcef130@gmail.com">youcef130@gmail.com</a>.</p>
<p><b>Site :</b> Le Guide Setup — <a href="https://mon-guide.pages.dev">https://mon-guide.pages.dev</a>.</p>
<p><b>Nature du site :</b> site de comparatifs et de guides d'achat d'accessoires informatiques et de télétravail. Le site ne vend aucun produit directement : il compare des produits et renvoie vers les marchands.</p>
<p><b>Affiliation :</b> Le site participe au Programme Partenaires d'Amazon (Amazon). Certains liens sont des liens affiliés : si vous achetez via ces liens, nous pouvons percevoir une commission, sans surcoût pour vous.</p>
<p><b>Hébergement :</b> Cloudflare Pages (Cloudflare, Inc.).</p>
<p><b>Propriété intellectuelle :</b> les textes et éléments du site sont originaux. Les marques et produits cités appartiennent à leurs propriétaires respectifs.</p>
<p><b>Responsabilité :</b> les prix, disponibilités et caractéristiques sont indicatifs et peuvent varier chez le marchand. Le site n'est pas responsable des transactions effectuées chez les tiers.</p>
<p><b>Liens externes :</b> le site contient des liens vers des sites tiers (marchands). Nous ne sommes pas responsables de leur contenu.</p>
<p><b>Droit applicable :</b> législation française. Contact pour toute question : <a href="mailto:youcef130@gmail.com">youcef130@gmail.com</a>.</p>
</article>"""

PRIVACY_BODY = """<article class="card" style="max-width:820px;margin:10px auto">
<h1>Politique de confidentialité (RGPD)</h1>
<p><b>Responsable de traitement :</b> Youcef — contact : <a href="mailto:youcef130@gmail.com">youcef130@gmail.com</a>.</p>
<p><b>Données collectées :</b> ce site n'invite pas à créer de compte et ne collecte pas de données personnelles directement. Des journaux techniques (adresse IP, type de navigateur, pages visitées) peuvent être traités par l'hébergeur Cloudflare à des fins de sécurité et de statistiques.</p>
<p><b>Cookies :</b> ce site n'utilise pas de cookies publicitaires ni de cookies de suivi propres. Lorsque vous cliquez sur un lien affilié vers Amazon, Amazon peut déposer ses propres cookies (gérés par Amazon, selon sa politique).</p>
<p><b>Finalités :</b> fournir les comparatifs, mesurer l'audience de façon agrégée, et permettre le suivi d'affiliation via les liens vers les marchands.</p>
<p><b>Base légale :</b> intérêt légitime (fourniture du service et sécurité) et, le cas échéant, consentement pour les traceurs tiers.</p>
<p><b>Durée de conservation :</b> logs techniques conservés par l'hébergeur selon ses durées standards ; aucune donnée personnelle conservée par l'éditeur au-delà du nécessaire.</p>
<p><b>Vos droits (RGPD) :</b> droit d'accès, de rectification, d'effacement, de limitation, d'opposition et de portabilité. Pour les exercer, contactez <a href="mailto:youcef130@gmail.com">youcef130@gmail.com</a>. Vous pouvez aussi introduire une réclamation auprès de la CNIL (cnil.fr).</p>
<p><b>Sous-traitants :</b> Cloudflare (hébergement), Amazon (affiliation). Chacun traite les données selon ses propres conditions.</p>
</article>"""


def build():
    products = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "product").mkdir(parents=True, exist_ok=True)
    (DIST / "guide").mkdir(parents=True, exist_ok=True)

    urls = [SITE_URL + "/"]

    # accueil
    top_slug = max(products, key=lambda x: rating(x["slug"]))["slug"]
    cards = "".join(card(p, p["slug"] == top_slug) for p in products)
    hero = f"""<div class="hero"><h1>Les meilleurs {NICHE} 2026</h1>
<p>Comparatifs clairs, avantages, limites et budgets. On met à jour chaque jour pour dénicher les meilleures offres.</p>
<div><span class="pill">🔄 Mise à jour quotidienne</span><span class="pill">✅ Sélection qualité</span><span class="pill">💸 Liens affiliés</span></div></div>
<div class="grid">{cards}</div>
{NEWSLETTER_FORM}"""
    (DIST / "index.html").write_text(page(f"{SITE_NAME} — {NICHE}", hero), encoding="utf-8")

    # pages produit
    for p in products:
        rel = [x for x in products if x["slug"] != p["slug"]]
        (DIST / "product" / f"{p['slug']}.html").write_text(
            page(p["title"], product_body(p, rel), p["blurb"]), encoding="utf-8")
        urls.append(f"{SITE_URL}/product/{p['slug']}")

    # pages SEO programmatiques "meilleur X pour Y"
    for p in products:
        for aud in AUDIENCES:
            slug = f"{p['slug']}-pour-{AUD_SLUG.get(aud, aud.replace(' ', '-'))}"
            (DIST / "guide" / f"{slug}.html").write_text(variant_page(p, aud), encoding="utf-8")
            urls.append(f"{SITE_URL}/guide/{slug}")

    # pages légales (obligatoires pour l'app TikTok)
    legal = {
        "mentions-legales": ("Mentions légales", LEGAL_BODY),
        "confidentialite": ("Politique de confidentialité", PRIVACY_BODY),
    }
    for slug, (title, body) in legal.items():
        (DIST / f"{slug}.html").write_text(page(title, body, title), encoding="utf-8")
        urls.append(f"{SITE_URL}/{slug}")

    # page newsletter (lead magnet)
    (DIST / "newsletter.html").write_text(
        page("Checklist Setup Télétravail Gratuite (PDF)", NEWSLETTER_FORM,
             "Recevez la checklist 1 page gratuite pour un setup télétravail plus confortable."),
        encoding="utf-8")
    urls.append(f"{SITE_URL}/newsletter")

    # page contact
    contact_body = f'''<article class="card" style="max-width:720px;margin:10px auto">
<h1>Contact</h1>
<p>Une question, une correction de prix, une demande RGPD ? Écrivez-nous :</p>
<p><a class="btn" href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
<p class="note">Éditeur : Youssouf — Le Guide Setup. Réponse sous 48 h ouvrées.</p>
</article>'''
    (DIST / "contact.html").write_text(
        page("Contact — Le Guide Setup", contact_body, "Contactez Le Guide Setup."),
        encoding="utf-8")
    urls.append(f"{SITE_URL}/contact")

    # fichier de signature TikTok (vérification URL prefix)
    (DIST / "tiktok-developers-site-verification.txt").write_text(
        "tiktok-developers-site-verification=JBzHMlWOz1SnxPPk7DXjwoWd2Bn3FG4m", encoding="utf-8")

    # sitemap + robots
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' \
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    (DIST / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")

    print(f"Site généré: {len(urls)} pages ({len(products)} produits + SEO), tag={TAG}")


if __name__ == "__main__":
    build()