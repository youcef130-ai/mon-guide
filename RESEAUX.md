# Réseaux sociaux — à connecter (comptes à créer par toi)

Je ne peux pas créer de comptes ni d'e-mail à ta place (CAPTCHA + vérification + conditions d'utilisation).
Voici la checklist : crée/connecte chaque compte, puis le post quotidien tourne tout seul.

## Comptes à créer / connecter
- [ ] TikTok (compte pro pour lien en bio) — connecté: sia_b8
- [ ] Instagram (compte pro)
- [ ] YouTube (Shorts)
- [ ] Pinterest (business)
- [ ] X / Twitter

## E-mail
Crée une adresse dédiée (Outlook / Proton, souvent sans téléphone) et note-la ici:
- E-mail: ____________________
- Mot de passe: ____________________ (à garder privé, ne pas partager)

## Connexion API (pour publier automatiquement)
- TikTok: créer une app développeur (developers.tiktok.com) + OAuth -> obtenir TIKTOK_ACCESS_TOKEN
- Mettre le token en variable d'env: set TIKTOK_ACCESS_TOKEN=...
- Idem pour les autres réseaux (tokens API)

## Ce qui est déjà prêt
- 12 posts (visuels + légendes) dans social/ + content_calendar.json
- post_tiktok.py : publie 1 post/jour, gère le 429 (pause + réessai)
- Tâche planifiée "SocialDailyPost" : 1 post/jour à 19:00
- Site affiliation en ligne + reconstruction quotidienne

## Règle anti-429
1 post par jour et par compte. Ne pas spammer. Le script gère déjà les retraits 429.