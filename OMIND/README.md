# 🧠 OMIND — Base de connaissances autonome

Système complet pour faire tourner **Le Guide Setup** (TikTok + réseaux) en autonomie.

## Structure
- `skills/` — savoir-faire (comment publier, agent IA, réseaux)
- `notebooklm/` — ingestion de contenus NotebookLM (podcasts, vidéos)
- `social/` — comptes réseaux + cookies
- `WORK_LOG.md` — liste du travail fini

## Mode d'emploi rapide
1. **PC allumé** (les tâches planifiées sont locales).
2. Publier : `python auto_post.py` (carrousel) / `python auto_video.py` (vidéo).
3. Régénérer un post avec l'IA : `python run_agent.py 11 15`.
4. Vérifier avant publication : `python verify_post.py` (automatique).
5. Ajouter un réseau : voir `skills/social-accounts/SKILL.md`.

## Rotation 3 clés Agnes (anti-429)
`.env` contient `AGNES_API_KEY`, `AGNES_API_KEY2`, `AGNES_API_KEY3`.
L'agent tourne automatiquement sur la clé suivante en cas de 429.

## NotebookLM
Voir `notebooklm/README.md`. Alimente TikTok avec des podcasts/vidéos courts.

## Planning
10 posts/jour (alternance carrousel/vidéo) : 00:00 → 22:30.
Montée progressive vers 20/jour.

## Réseaux
TikTok ✅ · Pinterest (à connecter) · Instagram · X · YouTube.
