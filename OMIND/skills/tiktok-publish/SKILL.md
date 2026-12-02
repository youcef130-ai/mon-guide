# Skill — Publication TikTok

## Scripts
- `auto_post.py` : carrousel photo (Playwright + cookies).
- `auto_video.py` : vidéo (slideshow + voix off).
- `verify_post.py` : vérificateur (slides 1080x1920, non vide, légende).
- `post_queue.json` / `video_queue.json` : progression.

## Flux
1. L'agent IA régénère le brief + slides (+ voix off).
2. Vérificateur.
3. Upload + légende + Publier.
4. Index incrémenté.

## Anti-429 / ban
- 10/jour max, montée progressive.
- 1 post à la fois, pas de rafale.
- Légende humaine + CTA abonnement.

## Comptes
Cookies dans `tiktok_cookies.json`. Recréer via Playwright si expirés.
