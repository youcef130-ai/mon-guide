# Skill — Comptes réseaux sociaux

## Principe
- Création manuelle (captcha/téléphone) puis stockage des cookies.
- Publication automatique via Playwright + cookies.

## Comptes cibles
| Réseau | Statut | Cookies |
|---|---|---|
| TikTok | ✅ | tiktok_cookies.json |
| Pinterest | à connecter | pinterest_cookies.json |
| Instagram | à connecter | instagram_cookies.json |
| X / Twitter | à connecter | x_cookies.json |
| YouTube | à connecter | youtube_cookies.json |

## Ajouter un compte
1. Ouvrir la page d'inscription (Playwright).
2. L'utilisateur fait le captcha/vérification.
3. Sauvegarder les cookies.
4. Créer un `auto_<reseau>.py` sur le modèle de `auto_post.py`.

## Email pro
`leguidesetup@hotmail.com` · mot de passe à garder privé.
