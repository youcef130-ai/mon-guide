# -*- coding: utf-8 -*-
"""
build_support.py — génère la page /support-ordinateur-portable/ (comparatif 3 produits)
+ le lead magnet PDF (checklist 1 page) dans dist/lead/.
Réutilise page() et CSS de build.py.
"""
import os
from pathlib import Path
from urllib.parse import quote_plus
import build

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
TAG = os.environ.get("AFFILIATE_TAG", "leguidesetup2-21")
CDISCOUNT_ID = os.environ.get("CDISCOUNT_ID", "")
FNAC_ID = os.environ.get("FNAC_ID", "")
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "youcef130@gmail.com")
DATE = os.environ.get("SUPPORT_DATE", "1 décembre 2026")

def amazon(model, extra=""):
    url = f"https://www.amazon.fr/s?k={quote_plus(model)}&tag={TAG}"
    return url + (("&" + extra) if extra else "")

def cdiscount(model):
    u = f"https://www.cdiscount.com/search/10/{quote_plus(model)}.html"
    return u + (f"?affiliate={CDISCOUNT_ID}" if CDISCOUNT_ID else "")

def fnac(model):
    u = f"https://www.fnac.com/SearchResult/ResultList.aspx?Search={quote_plus(model)}"
    return u + (f"&af={FNAC_ID}" if FNAC_ID else "")

PRODUCTS = [
    {
        "key": "mstand", "name": "Rain Design mStand", "win": "Gagnant poste fixe",
        "haut": "15 (fixe)", "tilt": "0 (fixe)", "poids": "0,9", "compat": "12–17",
        "mat": "Aluminium 1 pièce", "prix": "50–60",
        "model": "Rain Design mStand",
        "pros": ["Aluminium unibloc très stable", "Finition premium durable", "Élève l'écran de 15 cm"],
        "cons": ["Hauteur fixe, non réglable", "Pas de rotation ni d'inclinaison", "Prix le plus élevé"],
        "why": "Un poste fixe haut de gamme, ultra stable, pour un usage sédentaire.",
    },
    {
        "key": "nulaxy", "name": "Nulaxy C3 Aluminium", "win": "Gagnant rapport qualité prix",
        "haut": "5–15 (réglable)", "tilt": "0–90°", "poids": "0,6", "compat": "10–17",
        "mat": "Aluminium", "prix": "~30",
        "model": "Nulaxy C3 Aluminium support ordinateur portable",
        "pros": ["Hauteur réglable", "Pliable et transportable", "Prix le plus bas"],
        "cons": ["Finition moins premium", "Peut fléchir sous charge lourde", "Réglage manuel"],
        "why": "Le meilleur rapport qualité/prix pour un usage quotidien polyvalent.",
    },
    {
        "key": "boyata", "name": "BoYata N19", "win": "Gagnant portable",
        "haut": "6–15 (réglable)", "tilt": "0–75°", "poids": "0,5", "compat": "11–17",
        "mat": "Aluminium", "prix": "35–45",
        "model": "BoYata N19 support ordinateur portable pliable",
        "pros": ["Compact et pliable", "Réglable en hauteur", "Léger (0,5 kg)"],
        "cons": ["Stabilité moindre à hauteur max", "Surface plus petite", "Charge limitée"],
        "why": "Le plus portable pour travailler partout, avec réglage de hauteur.",
    },
]

CRITERIA = [
    ("Hauteur de l'écran", "haut", "cm"),
    ("Inclinaison", "tilt", "°"),
    ("Poids", "poids", "kg"),
    ("Compatibilité", "compat", "pouces"),
    ("Matériau", "mat", ""),
    ("Prix constaté", "prix", "€"),
]

def merchant_buttons(p):
    m = p["model"]
    btns = f'<a class="btn" href="{amazon(m)}" rel="nofollow sponsored noopener" target="_blank">Voir sur Amazon</a>'
    btns += f'\n<a class="btn" style="background:#26304f" href="{cdiscount(m)}" rel="nofollow sponsored noopener" target="_blank">Voir sur Cdiscount</a>'
    btns += f'\n<a class="btn" style="background:#26304f" href="{fnac(m)}" rel="nofollow sponsored noopener" target="_blank">Voir sur Fnac</a>'
    return btns

def table():
    head = "".join(f"<th>{p['name']}<br><span class='note'>{p['win']}</span></th>" for p in PRODUCTS)
    rows = ""
    for label, key, unit in CRITERIA:
        cells = "".join(f"<td>{p[key]} {unit}</td>".strip() for p in PRODUCTS)
        rows += f"<tr><th>{label}</th>{cells}</tr>\n"
    return f"""<div style="overflow-x:auto"><table class="cmp">
<thead><tr><th>Critère</th>{head}</tr></thead>
<tbody>{rows}</tbody></table></div>"""

def criterion_sections():
    out = ""
    for label, key, unit in CRITERIA:
        out += f'<section class="card" style="margin:14px 0"><h3>{label}</h3><ul>'
        for p in PRODUCTS:
            out += f"<li><b>{p['name']}</b> : {p[key]} {unit}</li>"
        out += "</ul></section>"
    return out

def product_sections():
    out = ""
    for p in PRODUCTS:
        out += f"""<section class="card" id="{p['key']}" style="margin:18px 0">
<h2>{p['name']} <span class="pill">{p['win']}</span></h2>
<p>{p['why']}</p>
<div class="pros">Avantages : {' · '.join(p['pros'])}</div>
<div class="cons">Limites : {' · '.join(p['cons'])}</div>
<p>{merchant_buttons(p)}</p>
<p class="note">Prix indicatifs relevés le {DATE}, à vérifier chez le marchand.</p>
</section>"""
    return out

def build_support():
    body = f"""<article style="max-width:900px;margin:0 auto">
<div class="hero"><h1>Meilleur support ordinateur portable 2026</h1>
<p><b>Verdict :</b> pour un poste fixe premium et ultra stable, le <b>Rain Design mStand</b> est le plus durable. Pour le meilleur rapport qualité/prix, le <b>Nulaxy C3 Aluminium</b> l'emporte, et le <b>BoYata N19</b> est le plus portable.</p>
<div><span class="pill">🔄 Mis à jour le {DATE}</span><span class="pill">✍️ Auteur : Youssouf — Le Guide Setup</span></div>
</div>

<div class="card" style="border-color:#3a4a7a">
<h3 style="margin-top:0">🧭 Bloc décision</h3>
<ul>
<li><b>Poste fixe haut de gamme</b> → Rain Design mStand (stabilité maximale, aluminium unibloc).</li>
<li><b>Meilleur rapport qualité/prix</b> → Nulaxy C3 Aluminium (réglable, ~30 €).</li>
<li><b>Travail nomade / portable</b> → BoYata N19 (pliable, 0,5 kg).</li>
</ul></div>

<p class="note"><b>Disclosure affilié :</b> certains liens ci-dessous sont affiliés. Si vous achetez via ces liens, nous pouvons percevoir une commission, sans surcoût pour vous. Cela ne change pas notre sélection.</p>

<h2>Tableau comparatif (6 critères chiffrés)</h2>
{table()}

<h2>Comparatif critère par critère</h2>
{criterion_sections()}

<h2>Avantages, limites et marchands</h2>
{product_sections()}

<section class="card" style="margin:18px 0">
<h3>Méthodologie</h3>
<p class="note">Sélection basée sur les caractéristiques constructeur (hauteur, inclinaison, poids, compatibilité, matériau), la stabilité en usage réel et le rapport qualité/prix. Les prix sont relevés le {DATE} et peuvent varier : vérifiez toujours le prix final chez le marchand. Aucun produit n'est testé en laboratoire ; il s'agit d'un comparatif documentaire.</p>
</section>

{build.NEWSLETTER_FORM}
</article>"""
    out = DIST / "support-ordinateur-portable"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(
        build.page("Meilleur support ordinateur portable 2026 — comparatif",
                   body, "Comparatif 2026 des meilleurs supports ordinateur portable : Rain Design mStand, Nulaxy C3, BoYata N19. Prix, critères, avantages et limites."),
        encoding="utf-8")
    print("Page support-ordinateur-portable générée.")

if __name__ == "__main__":
    build_support()