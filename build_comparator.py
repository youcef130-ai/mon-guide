# -*- coding: utf-8 -*-
"""
build_comparator.py — Vrai comparateur de niche (data-driven).
- data/categories/<slug>.json : 1 fichier par catégorie
- Génère: accueil (20 catégories + recherche), pages catégories (filtres/tri/recherche/Comparer),
  fiches produits, mentions légales, confidentialité, contact, newsletter, sitemap.
Sortie: dist/
"""
import json, shutil, html, glob
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
CATS = ROOT / "data" / "categories"
SITE = "https://mon-guide.pages.dev"
EMAIL = "youcef130@gmail.com"
BRAND = "Le Guide Setup"

def esc(s):
    return html.escape(str(s), quote=True)

def load_cats():
    cats = []
    for f in sorted(CATS.glob("*.json")):
        cats.append(json.loads(f.read_text(encoding="utf-8")))
    return cats

# ---------------- CSS ----------------
CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#0b0e17;--muted:#5f6b7a;--line:#e5e8ee;--blue:#2563eb;--blue2:#1d4ed8;--good:#16a34a;--warn:#ea580c;--gold:#f59e0b;--shadow:0 1px 2px rgba(16,24,40,.05),0 8px 24px rgba(16,24,40,.06)}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header.site{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.hbar{display:flex;align-items:center;gap:16px;height:66px}
.logo{font-weight:800;font-size:19px;color:var(--ink);letter-spacing:-.3px;white-space:nowrap}
.logo span{color:var(--blue)}
.hsearch{flex:1;display:flex;align-items:center;gap:8px;background:#f1f3f7;border:1px solid var(--line);border-radius:12px;padding:9px 14px;min-width:120px}
.hsearch input{border:0;background:transparent;outline:0;width:100%;font-size:15px;color:var(--ink)}
.hnav{display:flex;gap:6px;align-items:center}
.hnav a{color:var(--muted);font-size:14px;padding:8px 10px;border-radius:9px}
.hnav a:hover{background:#f1f3f7;color:var(--ink);text-decoration:none}
.burger{display:none;background:none;border:0;font-size:24px;cursor:pointer}
.hero{padding:54px 0 26px;text-align:center}
.hero h1{font-size:44px;line-height:1.1;margin:0 0 14px;letter-spacing:-1.2px}
.hero p{color:var(--muted);font-size:19px;max-width:680px;margin:0 auto 26px}
.bigsearch{display:flex;gap:10px;max-width:620px;margin:0 auto;background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px;box-shadow:var(--shadow)}
.bigsearch input{flex:1;border:0;outline:0;padding:10px 12px;font-size:16px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:var(--blue);color:#fff;border:0;border-radius:12px;padding:12px 20px;font-weight:600;font-size:15px;cursor:pointer;transition:.15s}
.btn:hover{background:var(--blue2);text-decoration:none;transform:translateY(-1px)}
.btn.ghost{background:#fff;color:var(--ink);border:1px solid var(--line)}
.btn.ghost:hover{background:#f1f3f7}
.btn.sm{padding:8px 12px;font-size:13px;border-radius:9px}
.section{padding:34px 0}
.section h2{font-size:26px;margin:0 0 6px;letter-spacing:-.5px}
.section .sub{color:var(--muted);margin:0 0 22px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);overflow:hidden;transition:.18s;display:flex;flex-direction:column}
.card:hover{transform:translateY(-3px);box-shadow:0 12px 32px rgba(16,24,40,.12)}
.catcard{padding:22px;display:block;color:inherit}
.catcard:hover{text-decoration:none}
.catcard .ic{font-size:30px;margin-bottom:10px}
.catcard h3{margin:0 0 6px;font-size:18px}
.catcard p{margin:0;color:var(--muted);font-size:14px}
.catcard .more{margin-top:14px;color:var(--blue);font-weight:600;font-size:14px}
.crumb{font-size:14px;color:var(--muted);padding:18px 0 0}
.crumb a{color:var(--muted)}
.pill{display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:700}
.badge{background:#eef4ff;color:var(--blue2)}
.badge.gold{background:#fff7e6;color:#b45309}
.badge.good{background:#e9f9ef;color:#15803d}
.rating{font-weight:800;font-size:15px}
.rating small{color:var(--muted);font-weight:500}
.filters{display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px;box-shadow:var(--shadow);margin:18px 0}
.filters input,.filters select{border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:14px;background:#fff;color:var(--ink)}
.filters .grow{flex:1;min-width:180px}
.filters label{font-size:13px;color:var(--muted)}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px}
.pcard{background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow);overflow:hidden;display:flex;flex-direction:column}
.pcard .img{height:190px;background:#eef1f6 center/cover no-repeat;position:relative}
.pcard .img .pill{position:absolute;top:12px;left:12px}
.pcard .body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
.pcard h3{margin:0;font-size:18px;line-height:1.25}
.pcard .meta{display:flex;justify-content:space-between;align-items:center;color:var(--muted);font-size:14px}
.pcard .price{font-size:22px;font-weight:800;color:var(--ink)}
.pcard .price small{font-size:12px;color:var(--muted);font-weight:500}
.pcard .actions{display:flex;gap:8px;margin-top:auto;flex-wrap:wrap}
.cmp-check{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--muted)}
table.cmp{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:var(--shadow);font-size:14px}
table.cmp th,table.cmp td{padding:12px 14px;border-bottom:1px solid var(--line);text-align:left}
table.cmp thead th{background:#f9fafb;font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:.4px}
table.cmp td:first-child{font-weight:600;color:var(--muted);width:150px}
table.cmp tr:last-child td{border-bottom:0}
table.cmp .diff{background:#fff7e6}
.cmpbar{position:fixed;left:0;right:0;bottom:0;z-index:60;background:#0b0e17;color:#fff;display:none;align-items:center;justify-content:center;gap:14px;padding:14px}
.cmpbar.show{display:flex}
.cmpbar .btn{background:var(--blue)}
.modal{position:fixed;inset:0;z-index:80;background:rgba(11,14,23,.55);display:none;align-items:center;justify-content:center;padding:20px}
.modal.show{display:flex}
.modal .box{background:#fff;border-radius:18px;max-width:960px;width:100%;max-height:88vh;overflow:auto;padding:22px}
.modal h2{margin:0 0 14px;font-size:22px}
.pros{color:#15803d}.cons{color:#b91c1c}
ul.clean{margin:8px 0 0;padding-left:20px}ul.clean li{margin:4px 0}
footer.site{background:#0b0e17;color:#c7d0e0;margin-top:50px;padding:40px 0;font-size:14px}
footer.site a{color:#9db8ff}
footer.site .cols{display:flex;flex-wrap:wrap;gap:30px;justify-content:space-between}
footer.site h4{color:#fff;margin:0 0 10px;font-size:15px}
.news{background:#fff;border:1px solid var(--line);border-radius:18px;box-shadow:var(--shadow);padding:26px;max-width:720px;margin:30px auto;text-align:center}
.news h2{margin:0 0 6px}.news p{color:var(--muted);margin:0 0 16px}
.news form{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}
.news input{border:1px solid var(--line);border-radius:11px;padding:12px 14px;font-size:15px;min-width:240px}
.news .consent{display:flex;gap:8px;align-items:flex-start;text-align:left;font-size:13px;color:var(--muted);margin:14px auto 0;max-width:520px}
.note{font-size:12px;color:var(--muted)}
@media(max-width:720px){.hero h1{font-size:32px}.hnav{display:none}.burger{display:block}.hbar{height:58px}.hsearch{display:none}.hero{padding:34px 0 18px}.pcard .img{height:160px}}
"""

# ---------------- JS ----------------
JS = """
function $(s,r){return (r||document).querySelector(s)}
function $all(s,r){return Array.from((r||document).querySelectorAll(s))}
// ---- Header search -> homepage ----
function headerSearch(e){if(e.key==='Enter'){location.href='/search?q='+encodeURIComponent(e.target.value)}}
// ---- Category page ----
function initCat(){
  var dataEl=$('#catdata'); if(!dataEl) return;
  var CATS=JSON.parse(dataEl.textContent);
  var state={q:'',price:'all',type:'all',sort:'prix'};
  var grid=$('#pgrid'), count=$('#count'), cmpbar=$('#cmpbar'), modal=$('#cmpmodal');
  var selected=new Set();
  function fmtPrice(p){return p+' €'}
  function render(){
    var list=CATS.products.filter(function(p){
      if(state.q){var q=state.q.toLowerCase(); if((p.name+' '+p.brand+' '+p.material).toLowerCase().indexOf(q)<0) return false;}
      if(state.price==='lt30' && !(p.price<30)) return false;
      if(state.price==='30-50' && !(p.price>=30&&p.price<=50)) return false;
      if(state.price==='gt50' && !(p.price>50)) return false;
      if(state.type!=='all' && p.type!==state.type) return false;
      return true;
    });
    if(state.sort==='prix') list.sort(function(a,b){return a.price-b.price});
    if(state.sort==='note') list.sort(function(a,b){return b.rating-a.rating});
    if(state.sort==='pop') list.sort(function(a,b){return b.rating-a.rating});
    count.textContent=list.length+' produit'+(list.length>1?'s':'');
    grid.innerHTML=list.map(function(p){
      var badgeCls=p.badge==='Gagnant'?'gold':(p.badge==='Petit budget'?'good':'');
      return '<div class="pcard" data-id="'+p.id+'">'+
        '<div class="img" style="background-image:url(\\''+p.image+'\\')"><span class="pill badge '+badgeCls+'">'+p.badge+'</span></div>'+
        '<div class="body">'+
          '<h3>'+p.name+'</h3>'+
          '<div class="meta"><span class="rating">'+p.rating.toFixed(1)+'<small>/10</small></span><span>'+p.type+'</span></div>'+
          '<div class="price">'+fmtPrice(p.price)+' <small>'+p.price_note+'</small></div>'+
          '<div class="actions">'+
            '<a class="btn sm" href="/'+CATS.slug+'/'+p.id+'/">Voir</a>'+
            '<a class="btn sm ghost" href="'+p.affiliate.amazon+'" target="_blank" rel="nofollow sponsored">Acheter</a>'+
            '<label class="cmp-check"><input type="checkbox" class="cmpck" '+(selected.has(p.id)?'checked':'')+'> Comparer</label>'+
          '</div>'+
        '</div></div>';
    }).join('');
    $all('.cmpck',grid).forEach(function(c){c.addEventListener('change',function(){
      var id=c.closest('.pcard').dataset.id;
      if(c.checked) selected.add(id); else selected.delete(id);
      updateBar();
    })});
    updateBar();
  }
  function updateBar(){
    if(selected.size>=1){cmpbar.classList.add('show'); $('#cmpcount').textContent=selected.size;}
    else cmpbar.classList.remove('show');
    $('#cmpgo').disabled=selected.size<2;
  }
  function openCmp(){
    var ids=Array.from(selected); var ps=CATS.products.filter(function(p){return ids.indexOf(p.id)>=0});
    if(ps.length<2) return;
    var crit=[['Prix',function(p){return p.price+' €'}],['Note',function(p){return p.rating.toFixed(1)+'/10'}],['Type',function(p){return p.type}],['Poids',function(p){return p.weight+' kg'}],['Hauteur max',function(p){return p.height_max+' cm'}],['Taille max',function(p){return p.size_max+'″'}],['Matière',function(p){return p.material}]];
    var head='<tr><th>Critère</th>'+ps.map(function(p){return '<th>'+p.name+'</th>'}).join('')+'</tr>';
    var rows=crit.map(function(c){
      var vals=ps.map(c[1]); var diff=new Set(vals).size>1;
      return '<tr><td>'+c[0]+'</td>'+ps.map(function(p,i){return '<td class="'+(diff?'diff':'')+'">'+vals[i]+'</td>'}).join('')+'</tr>';
    }).join('');
    modal.querySelector('.box').innerHTML='<h2>Comparateur côte à côte</h2><table class="cmp"><thead>'+head+'</thead><tbody>'+rows+'</tbody></table><p class="note">Les différences sont surlignées en jaune.</p><div style="margin-top:14px;text-align:right"><button class="btn ghost" onclick="document.getElementById(\\'cmpmodal\\').classList.remove(\\'show\\')">Fermer</button></div>';
    modal.classList.add('show');
  }
  $('#catsearch').addEventListener('input',function(e){state.q=e.target.value;render()});
  $('#fprice').addEventListener('change',function(e){state.price=e.target.value;render()});
  $('#ftype').addEventListener('change',function(e){state.type=e.target.value;render()});
  $('#fsort').addEventListener('change',function(e){state.sort=e.target.value;render()});
  $('#cmpgo').addEventListener('click',openCmp);
  render();
}
// ---- Homepage category filter ----
function initHome(){
  var s=$('#globalsearch'); if(!s) return;
  s.addEventListener('input',function(){
    var q=s.value.toLowerCase();
    $all('.catcard').forEach(function(c){c.style.display=c.textContent.toLowerCase().indexOf(q)>=0?'':'none'});
  });
}
document.addEventListener('DOMContentLoaded',function(){initCat();initHome()});
"""

# ---------------- layout ----------------
def head(title, desc):
    return f"""<!doctype html><html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>"""

def header():
    return f"""<header class="site"><div class="wrap hbar">
<a class="logo" href="/">{BRAND.replace(' ',' ')}</a>
<div class="hsearch"><span>🔍</span><input id="hsearch" placeholder="Rechercher un accessoire…" onkeydown="headerSearch(event)"></div>
<nav class="hnav"><a href="/support-ordinateur-portable/">Supports</a><a href="/hub-usb-c/">Hubs</a><a href="/chaise-ergonomique/">Chaises</a><a href="/#categories">Toutes les catégories</a></nav>
<button class="burger" onclick="document.getElementById('mobilemenu').classList.toggle('open')">☰</button>
</div><div id="mobilemenu" class="wrap" style="display:none;padding-bottom:10px"><a href="/#categories">Toutes les catégories</a></div></header>"""

def footer():
    return f"""<footer class="site"><div class="wrap cols">
<div><h4>{BRAND}</h4><p>Comparatifs d'accessoires laptop & télétravail.<br>Indépendant, prix à jour, liens affiliés.</p></div>
<div><h4>Navigation</h4><p><a href="/#categories">Catégories</a> · <a href="/newsletter">Newsletter</a> · <a href="/contact">Contact</a></p></div>
<div><h4>Légal</h4><p><a href="/mentions-legales">Mentions légales</a> · <a href="/confidentialite">Confidentialité</a></p></div>
<div><h4>Contact</h4><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
</div><div class="wrap" style="margin-top:26px;border-top:1px solid #1e2742;padding-top:16px">© 2026 {BRAND}. Certains liens sont affiliés : nous pouvons percevoir une commission, sans surcoût pour vous.</div></footer>"""

def newsletter():
    return f"""<section class="news" id="newsletter">
<h2>🎁 Checklist Setup Télétravail (PDF gratuit)</h2>
<p>1 page pour un bureau plus confortable. Gratuit, sans spam.</p>
<form id="nl-form" action="mailto:{EMAIL}" method="POST" enctype="text/plain" accept-charset="UTF-8">
<input type="email" name="EMAIL" placeholder="Votre email" required>
<button class="btn" type="submit">Recevoir la checklist</button>
</form>
<script>document.getElementById('nl-form').addEventListener('submit',function(e){{e.preventDefault();var em=this.EMAIL.value;var body="Email: "+em+"\\nJ'accepte de recevoir les mails du Guide Setup.";window.location.href="mailto:{EMAIL}?subject="+encodeURIComponent("Checklist Setup Teletravail")+"&body="+encodeURIComponent(body);}});</script>
<label class="consent"><input type="checkbox" required> J'accepte de recevoir les mails du Guide Setup (RGPD).</label>
<p class="note">Vos données sont envoyées par email à {EMAIL}. Désinscription à tout moment.</p>
<p><a class="btn ghost" href="/lead/checklist-setup-teletravail.pdf" download>⬇️ Télécharger le PDF</a></p>
</section>"""

def script():
    return f"<script>{JS}</script>"

# ---------------- pages ----------------
def home(cats):
    cards = "".join(f"""<a class="card catcard" href="/{c['slug']}/"><div class="ic">{c.get('icon','🔌')}</div><h3>{esc(c['name'])}</h3><p>{esc(c.get('tagline',''))}</p><div class="more">Voir le comparatif →</div></a>""" for c in cats)
    return head(f"{BRAND} — Comparatifs accessoires laptop & télétravail", "Comparatifs indépendants d'accessoires laptop et télétravail : supports, hubs, chaises, claviers. Prix, notes et avis.") + header() + f"""
<main class="wrap">
<section class="hero">
<h1>Le meilleur accessoire laptop, au meilleur prix.</h1>
<p>Comparatifs indépendants, 6 critères chiffrés, prix à jour. {len(cats)} catégories pour un setup plus confortable.</p>
<div class="bigsearch"><input id="globalsearch" placeholder="Rechercher une catégorie (support, hub, chaise…)"><button class="btn" onclick="document.getElementById('globalsearch').focus()">Rechercher</button></div>
</section>
<section class="section" id="categories"><h2>Toutes les catégories</h2><p class="sub">Choisis une catégorie pour voir le comparatif détaillé.</p><div class="grid">{cards}</div></section>
{newsletter()}
</main>""" + footer() + script() + "</body></html>"

def category(c):
    prods = c["products"]
    # table rows
    crit = [("Prix", lambda p: f"{p['price']} €"), ("Note /10", lambda p: f"{p['rating']}"),
            ("Type", lambda p: p["type"]), ("Poids", lambda p: f"{p['weight']} kg"),
            ("Hauteur max", lambda p: f"{p['height_max']} cm"), ("Taille max", lambda p: f"{p['size_max']}″"),
            ("Matière", lambda p: p["material"])]
    thead = "".join(f"<th>{esc(p['name'])}</th>" for p in prods)
    rows = "".join(f"<tr><td>{esc(name)}</td>" + "".join(f"<td>{esc(fn(p))}</td>" for p in prods) + "</tr>" for name, fn in crit)
    cards = "".join(f"""<div class="pcard" data-id="{p['id']}">
<div class="img" style="background-image:url('{p['image']}')"><span class="pill badge {('gold' if p['badge']=='Gagnant' else ('good' if p['badge']=='Petit budget' else ''))}">{esc(p['badge'])}</span></div>
<div class="body"><h3>{esc(p['name'])}</h3>
<div class="meta"><span class="rating">{p['rating']}<small>/10</small></span><span>{esc(p['type'])}</span></div>
<div class="price">{p['price']} € <small>{esc(p['price_note'])}</small></div>
<div class="actions"><a class="btn sm" href="/{c['slug']}/{p['id']}/">Voir</a>
<a class="btn sm ghost" href="{p['affiliate']['amazon']}" target="_blank" rel="nofollow sponsored">Acheter</a>
<label class="cmp-check"><input type="checkbox" class="cmpck"> Comparer</label></div></div></div>""" for p in prods)
    data = json.dumps(c, ensure_ascii=False)
    return head(f"{c['name']} — Comparatif 2026 | {BRAND}", c.get("intro","Comparatif")) + header() + f"""
<main class="wrap">
<div class="crumb"><a href="/">Accueil</a> › {esc(c['name'])}</div>
<section class="hero" style="padding-top:26px">
<h1>{esc(c['name'])} : le comparatif 2026</h1>
<p>{esc(c.get('intro',''))}</p>
<p class="note">Mis à jour le {esc(c.get('updated',''))} · <b>Disclosure :</b> liens affiliés, sans surcoût pour vous.</p>
</section>
<div class="filters">
<input class="grow" id="catsearch" placeholder="Rechercher dans cette catégorie…">
<label>Prix <select id="fprice"><option value="all">Tous</option><option value="lt30">Moins de 30 €</option><option value="30-50">30 à 50 €</option><option value="gt50">Plus de 50 €</option></select></label>
<label>Type <select id="ftype"><option value="all">Tous</option><option value="fixe">Fixe</option><option value="réglable">Réglable</option><option value="pliable">Pliable</option></select></label>
<label>Tri <select id="fsort"><option value="prix">Prix croissant</option><option value="note">Mieux notés</option><option value="pop">Popularité</option></select></label>
<span class="note" id="count"></span>
</div>
<div class="pgrid" id="pgrid">{cards}</div>
<section class="section"><h2>Tableau comparatif</h2><p class="sub">6 critères chiffrés, identiques pour les 3 produits.</p>
<table class="cmp"><thead><tr><th>Critère</th>{thead}</tr></thead><tbody>{rows}</tbody></table></section>
{newsletter()}
</main>
<div class="cmpbar" id="cmpbar"><span><b id="cmpcount">0</b> sélectionné(s)</span><button class="btn" id="cmpgo" disabled>Comparer côte à côte</button><button class="btn ghost" onclick="document.getElementById('cmpbar').classList.remove('show')">Fermer</button></div>
<div class="modal" id="cmpmodal"><div class="box"></div></div>
<script id="catdata" type="application/json">{data}</script>
""" + footer() + script() + "</body></html>"

def product(c, p):
    pros = "".join(f"<li>{esc(x)}</li>" for x in p.get("pros", []))
    cons = "".join(f"<li>{esc(x)}</li>" for x in p.get("cons", []))
    specs = [("Prix", f"{p['price']} €"), ("Note", f"{p['rating']}/10"), ("Type", p["type"]),
             ("Poids", f"{p['weight']} kg"), ("Hauteur max", f"{p['height_max']} cm"),
             ("Taille max", f"{p['size_max']}″"), ("Matière", p["material"])]
    srows = "".join(f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in specs)
    buy = "".join(f'<a class="btn {"ghost" if k!="amazon" else ""}" href="{v}" target="_blank" rel="nofollow sponsored">{k.title()}</a>' for k, v in p["affiliate"].items())
    return head(f"{p['name']} — Test & avis | {BRAND}", p.get("verdict","")) + header() + f"""
<main class="wrap">
<div class="crumb"><a href="/">Accueil</a> › <a href="/{c['slug']}/">{esc(c['name'])}</a> › {esc(p['name'])}</div>
<section class="hero" style="padding-top:26px;text-align:left">
<h1>{esc(p['name'])}</h1>
<p>{esc(p.get('verdict',''))}</p>
<p class="note">Mis à jour le {esc(c.get('updated',''))} · Disclosure affilié · Prix à vérifier le jour de l'achat.</p>
</section>
<div class="grid" style="grid-template-columns:1.2fr 1fr;align-items:start">
<div class="card" style="padding:0"><div style="height:420px;background:url('{p['image']}') center/cover"></div></div>
<div class="card" style="padding:22px">
<span class="pill badge gold">{esc(p['badge'])}</span>
<div class="rating" style="font-size:30px;margin:10px 0">{p['rating']}<small>/10</small></div>
<div class="price" style="font-size:28px;font-weight:800">{p['price']} € <small class="note">{esc(p['price_note'])}</small></div>
<p style="margin:14px 0"><b>Pour qui :</b> {esc(p.get('for_whom',''))}</p>
<div style="display:flex;gap:8px;flex-wrap:wrap">{buy}</div>
</div></div>
<div class="grid" style="margin-top:22px;grid-template-columns:1fr 1fr">
<div class="card" style="padding:22px"><h3 class="pros">Avantages</h3><ul class="clean">{pros}</ul></div>
<div class="card" style="padding:22px"><h3 class="cons">Inconvénients</h3><ul class="clean">{cons}</ul></div>
</div>
<section class="section"><h2>Fiche technique</h2><table class="cmp"><tbody>{srows}</tbody></table></section>
<section class="section"><h2>Méthodologie</h2><p class="sub">Comparatif indépendant. Critères : prix, poids, hauteur, taille, matière, note. Prix relevés à la publication, à revérifier le jour de l'achat.</p></section>
{newsletter()}
</main>""" + footer() + script() + "</body></html>"

def legal(kind):
    if kind == "mentions":
        title = "Mentions légales"; body = f"""<h1>Mentions légales</h1>
<p>Éditeur : {BRAND} — site de comparatifs d'accessoires informatiques et de télétravail.</p>
<p>Contact : <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p>Hébergement : Cloudflare Pages.</p>
<p><b>Affiliation :</b> le site ne vend aucun produit directement. Il compare des produits et renvoie vers des marchands (Amazon, Cdiscount, Fnac). Certains liens sont affiliés : nous pouvons percevoir une commission, sans surcoût pour vous.</p>
<p><b>Prix :</b> les prix sont indicatifs et relevés à la publication. Vérifiez le prix le jour de l'achat.</p>"""
    else:
        title = "Confidentialité"; body = f"""<h1>Confidentialité</h1>
<p>Nous collectons uniquement l'email que vous fournissez via le formulaire de newsletter, avec votre consentement (case RGPD).</p>
<p>Finalité : envoi de la checklist et d'informations sur les comparatifs. Vous pouvez vous désinscrire à tout moment en écrivant à <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p>Cookies : ce site n'utilise pas de cookies publicitaires. Les liens affiliés peuvent poser des cookies chez le marchand concerné.</p>
<p>Vos droits (accès, rectification, suppression) : contactez <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    return head(f"{title} | {BRAND}", title) + header() + f'<main class="wrap section"><div class="card" style="padding:30px">{body}</div></main>' + footer() + "</body></html>"

def contact():
    return head(f"Contact | {BRAND}", "Contact") + header() + f"""<main class="wrap section"><div class="card" style="padding:30px;max-width:640px">
<h1>Contact</h1><p>Une question, une correction de prix, une demande de suppression ?</p>
<p><a class="btn" href="mailto:{EMAIL}">{EMAIL}</a></p><p class="note">Expéditeur affiché : {BRAND}.</p></div></main>""" + footer() + "</body></html>"

def newsletter_page():
    return head(f"Newsletter | {BRAND}", "Newsletter") + header() + f'<main class="wrap section">{newsletter()}</main>' + footer() + "</body></html>"

# ---------------- build ----------------
def copy_assets():
    dst = DIST / "assets" / "ai"
    dst.mkdir(parents=True, exist_ok=True)
    # map slug -> post image
    imgs = sorted(glob.glob(str(ROOT / "assets" / "ai" / "post-*.jpg")))
    base = json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))
    for i, p in enumerate(base):
        if i < len(imgs):
            shutil.copy(imgs[i], dst / f"{p['slug']}.jpg")
    # lead pdf
    lead = ROOT / "dist" / "lead"
    if lead.exists():
        (DIST / "lead").mkdir(parents=True, exist_ok=True)
        for f in lead.glob("*"):
            shutil.copy(f, DIST / "lead" / f.name)

def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    cats = load_cats()
    (DIST / "index.html").write_text(home(cats), encoding="utf-8")
    for c in cats:
        d = DIST / c["slug"]; d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(category(c), encoding="utf-8")
        for p in c["products"]:
            pd = d / p["id"]; pd.mkdir(parents=True, exist_ok=True)
            (pd / "index.html").write_text(product(c, p), encoding="utf-8")
    (DIST / "mentions-legales.html").write_text(legal("mentions"), encoding="utf-8")
    (DIST / "confidentialite.html").write_text(legal("conf"), encoding="utf-8")
    (DIST / "contact.html").write_text(contact(), encoding="utf-8")
    (DIST / "newsletter.html").write_text(newsletter_page(), encoding="utf-8")
    copy_assets()
    # robots + sitemap
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    urls = [SITE + "/"] + [f"{SITE}/{c['slug']}/" for c in cats] + [f"{SITE}/{c['slug']}/{p['id']}/" for c in cats for p in c["products"]]
    sm = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>"
    (DIST / "sitemap.xml").write_text(sm, encoding="utf-8")
    print(f"Site comparateur généré: {len(cats)} catégories, {sum(len(c['products']) for c in cats)} produits.")

if __name__ == "__main__":
    main()