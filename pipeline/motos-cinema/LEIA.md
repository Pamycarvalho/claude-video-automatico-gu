# 3 motos que roubaram a cena no cinema

- Narração v2: Magnific (ElevenLabs v4, voz masculina Duarte Fonseca), 88s. Blocos: abertura 0–8,3 · Ducati 8,3–32,4 · BMW 32,4–54,1 · Triumph 54,1–80,3 · fechamento 80,3–88,2. Os tempos de cada palavra estão em `words.json`.
- Efeitos de motor: Magnific SFX. Trilha: gerada por código (pulso em ré menor a 120 BPM, riser e impacto a cada bloco).
- Para finalizar, coloque as cenas em `clips/ducati.mp4`, `clips/bmw.mp4` e `clips/triumph.mp4`. Os pontos de entrada ficam em `clip_in.json`, por exemplo `{"ducati": 12.0, "ducati_teaser": 30.5, "ducati_final": 41.0, ...}`.
- Para renderizar: `python3 motos_ass_audio.py && python3 motos.py video_noass.mp4`, depois ffmpeg com `ass=motos.ass` e `mix.wav`.
