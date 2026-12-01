# Le Guide Setup — Comparateur

Vrai comparateur d'accessoires laptop & télétravail (data-driven, 20 catégories).

## Structure
- `data/categories/<slug>.json` — 1 fichier par catégorie (produits, prix, notes, critères).
- `build_comparator.py` — génère le site dans `dist/`.
- `make_categories.py` — (re)génère les fichiers de catégories.
- `make_lead.py` — génère le PDF newsletter.
- `make_pro_carousel.py` — carrousels TikTok pro (images IA Agnes).
- `auto_post.py` + `verify_post.py` — publication TikTok automatique avec vérificateur.
- `dist/` — site statique prêt à déployer.

## Build
```bash
python make_categories.py
python build_comparator.py
python make_lead.py
```

## Déploiement
Cloudflare Pages, projet `mon-guide`, branche `main`.
```bash
npx wrangler pages deploy dist --project-name mon-guide --branch main --commit-dirty=true
```

## Ajouter une catégorie
Créer `data/categories/<slug>.json` puis relancer `build_comparator.py`.
Aucun code à modifier.