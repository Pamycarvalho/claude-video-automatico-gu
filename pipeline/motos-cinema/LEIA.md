# 3 motos que roubaram a cena no cinema

- Narração: Magnific (ElevenLabs v4, voz Duarte Fonseca), 52s. Os tempos de cada palavra estão em `words.json`.
- Efeitos de motor: Magnific SFX. Trilha: gerada por código (pulso em ré menor a 120 BPM, riser e impacto a cada bloco).
- Para finalizar, coloque as cenas em `clips/ducati.mp4`, `clips/bmw.mp4` e `clips/triumph.mp4`. Os pontos de entrada ficam em `clip_in.json`, por exemplo `{"ducati": 12.0, "ducati_teaser": 30.5, "ducati_final": 41.0, ...}`.
- Para renderizar: `python3 motos_ass_audio.py && python3 motos.py video_noass.mp4`, depois ffmpeg com `ass=motos.ass` e `mix.wav`.
