# Skill — Agent de contenu IA

## Pipeline
1. `agent.generate_brief(name, price, aud)` → hook, script, légende, hashtags, touche humaine (Agnes).
2. `agent.tts(script, voice.wav)` → voix off (Gemini TTS, voix Kore).
3. `agent.build_video(slides, audio, video.mp4)` → montage ffmpeg.
4. `run_agent.process(idx, make_video)` → carrousel + vidéo.

## Rotation clés
`AGNES_KEYS` = [AGNES_API_KEY, AGNES_API_KEY2, AGNES_API_KEY3].
En cas de 429, passage automatique à la clé suivante.

## Touche humaine
Le prompt impose : ton "je/te", mini-anecdote, zéro robotique, "Lien en bio".

## Personnalisation
Modifier `PROMPT` dans `agent.py` pour changer le ton/la niche.
