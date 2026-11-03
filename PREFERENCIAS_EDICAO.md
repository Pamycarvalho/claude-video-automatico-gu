# Preferências de edição — Pamy (Musa Editz)

Memória do editor autônomo. Ao receber um vídeo novo, pular o briefing e ir direto para a análise (Fase 3), assumindo isto:

| Item | Preferência |
|---|---|
| Formato | Reels 9:16, 1080×1920, 30fps |
| Duração | Manter a original (compensar os cortes de silêncio com cold open) |
| Ritmo | Dinâmico, com cortes cinematográficos (alternar aberto / médio / close / push-in) |
| Estética | Cinema vintage, pegada Lana Del Rey: grade quente de película, pretos lavados, halation, grão, gate weave, poeira, queima de filme nas viradas, fade para preto |
| Legenda | Karaokê palavra por palavra, fonte **Story Script**, minúsculas, 2–3 palavras por tela |
| Cores | Creme `#F3E9DC` com palavra ativa em vermelho cereja `#C21E3A` |
| Silêncios | Cortar (0,08s de padding) |
| Trilha | Original procedural (piano, cordas e vinil), −22 LUFS com ducking. Nunca usar música da Lana no arquivo: adicionar pelo app |
| SFX | Mínimos: projetor e sopro de luz nas transições |
| Headline | Nos 5 primeiros segundos: serifada DM Serif Display, creme com a frase-chave em cereja, entrando linha a linha sobre degradê escuro no topo |
| Assinatura | Título "um café comigo" e fecho "continua..." quando o vídeo termina em aberto |
| Entrega | MP4 H.264 CRF 18 + versão leve, .srt e .ass |

## Pipeline (`pipeline/cafe-comigo/`)
1. `asr.mjs` / `asr2.mjs`: transcrição palavra por palavra (Whisper small ONNX via transformers.js, offline)
2. `edl.py`: silêncios, planos, enquadramentos, correções da transcrição
3. `render_audio.py <video>`: voz −16 LUFS, trilha, SFX
4. `captions.py`: `.ass` karaokê + `.srt`
5. `render_video.py <video> <saida>`: imagem com look de película
6. ffmpeg: `ass` + mux (CRF 18, AAC 320k, faststart)

Observação: se o vídeo já vier com legenda queimada, `cover_old_caption()` apaga a legenda antiga e a nova fica ancorada em cima (`BAND_Y` em `edl.py`).
