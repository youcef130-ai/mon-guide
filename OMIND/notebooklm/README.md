# 📓 NotebookLM → TikTok

## But
Alimenter TikTok avec des **podcasts courts** et **vidéos** générés à partir de tes sources NotebookLM.

## Utilisation
1. Exporte depuis NotebookLM : texte, audio (podcast), ou vidéo.
2. Dépose les fichiers dans `OMIND/notebooklm/inbox/`.
3. Lance : `python OMIND/notebooklm/ingest_notebooklm.py`.
4. Le script crée un post (slides + voix off) dans `social/post-XX`.

## Formats acceptés
- `.txt` / `.md` : script/texte → brief + slides.
- `.mp3` / `.wav` : audio → vidéo avec fond + sous-titres.
- `.mp4` : découpe en Shorts.

## Automatisation
Un dossier `inbox/` surveillé peut être ajouté (tâche planifiée).
