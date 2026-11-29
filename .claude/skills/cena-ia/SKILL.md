---
name: cena-ia
description: Produção de vídeo com personagem de IA, cena a cena, no método Musa Editz. Use quando a Pamy for criar um projeto de vídeo com personagem, decompor referências do Pinterest em JSON, travar personagem e figurinos, montar prompts de keyframe para o Nano Banana 2.1 ou de vídeo para o Seedance 2.5 no Magnific, ou validar a consistência das cenas antes de gerar.
---

# cena-ia · personagem + referência + ação → keyframe → vídeo

Processo completo e justificativa: `processos/PROCESSO_VIDEO_IA.md`. Leia antes da primeira execução em uma sessão.

## Fórmula

```
CENA = personagem (fixo) + figurino + referência (só o transferível) + cenário + ação + marca
```

A parte criativa (ideia, roteiro, qual referência vai em qual beat) é da Pamy. Esta skill **monta, valida e gera**; não decide a narrativa.

## Estrutura do projeto

`projetos/<nome>/`: `00_brief.md`, `marca.json`, `01_referencias/ref-XX.json`, `02_roteiro/`, `03_personagem/personagem.json`, `04_cenas/cena-XX.json`, `05_keyframes/`, `06_videos/`, `07_edicao/`. Templates comentados em `templates/`.

## Comandos

```bash
python3 .claude/skills/cena-ia/scripts/montar_prompts.py init  projetos/<nome>
python3 .claude/skills/cena-ia/scripts/montar_prompts.py check projetos/<nome>
python3 .claude/skills/cena-ia/scripts/montar_prompts.py cena  projetos/<nome> [cena-XX]
```

`cena` gera `04_cenas/<id>.prompts.md` com prompt de imagem, prompt de vídeo, referências a subir e checklist.

## Fluxo de trabalho

1. **Projeto novo**: rode `init`, preencha `00_brief.md` e `marca.json` com a Pamy.
2. **Referências**: a Pamy traz o JSON extraído da imagem (formato livre). Converta para o formato de `templates/referencia.json`. Regra inegociável: a pessoa, a roupa e o texto da foto vão para `ignorar`, nunca para `camera`/`luz`/`composicao`. Valores de prompt em inglês.
3. **Roteiro → cenas**: divida o storytelling em beats de 4–8s, um `cena-XX.json` por beat, **uma ação por cena**. Se um beat tem três ações, proponha dividir e diga por quê.
4. **Personagem**: o campo `identidade` é escrito uma vez e nunca reescrito. Se a Pamy pedir para mudar o rosto, isso é um personagem novo: avise que todos os keyframes aprovados ficam inválidos.
5. **Gerar prompts**: `check` primeiro, depois `cena`. Mostre os avisos do `check` (duração, ações encadeadas) mesmo quando não bloqueiam.
6. **Gerar no Magnific** (se ela pedir para gerar por aqui, com as ferramentas `mcp__Magnific__*`):
   - Chame `magnific_start` uma vez por sessão.
   - Keyframe: modelo `imagen-nano-banana-2-1`, sheet do personagem como referência `character`, imagem do Pinterest como `style`. 2–4 variações. Confira com `creations_read` e passe pelo checklist antes de mostrar.
   - Vídeo: `bytedance-seedance-pro-2.5`. Antes, `simulate_cost` e confirme com a Pamy (vídeo consome crédito). Rota A: keyframe aprovado em `keyframes.start`, **sem** referências (o modelo proíbe combinar). Rota B: sem start frame, sheet como `character` e Pinterest como `style`. Confira com `video_view_frames`.
7. **Edição**: os clipes de `06_videos/` seguem para o pipeline do repositório conforme `PREFERENCIAS_EDICAO.md`.

## Regras que a skill sempre aplica

- Prompts em inglês; conversa e comentários em português.
- Bloco de identidade colado palavra por palavra em toda cena.
- Prompt de imagem descreve **pose inicial**; prompt de vídeo descreve **só movimento**.
- Um movimento de câmera por clipe. Clipes de 4–8s.
- Nunca avance para vídeo sem keyframe aprovado (rota A).
- Se a Pamy pular etapa (escrever prompt antes de travar personagem ou decompor referência), aponte e diga o custo: retrabalho nos prompts.
