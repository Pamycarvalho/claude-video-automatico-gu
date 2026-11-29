# Processo criativo: vídeo com personagem de IA

**Musa Editz AI · método de produção cena a cena**
Ferramentas: Pinterest (referências) → GPT/Claude (roteiro) → Magnific + Nano Banana 2.1 (personagem e keyframes) → Magnific Seedance 2.5 (vídeo) → pipeline de edição deste repositório (montagem, trilha, legenda).

---

## 1. O processo como ele aconteceu

| # | Etapa | O que você fez | Saída |
|---|---|---|---|
| 1 | Conceito | Definiu a ideia e a duração do vídeo | Ideia + tempo total |
| 2 | Marca | Aplicou o personagem e o branding da marca | Restrições de marca |
| 3 | Referências | Pinterest, a partir das referências da contratante | Moodboard |
| 4 | Roteiro | Ideia geral → GPT → storytelling | Narrativa |
| 5 | Prompts | Prompt por imagem a partir do roteiro | Prompts v1 |
| 6 | Decomposição | Extraiu JSON das imagens de referência | JSON por referência |
| 7 | Personagem | Criação do personagem e dos figurinos | Personagem travado |
| 8 | Cenas | Personagem no cenário, executando as ações | Keyframes |
| 9 | Vídeo | Vídeo a vídeo (próximo passo) | Clipes |

### O que está fora de ordem

As etapas 5, 6 e 7 estão invertidas. Os prompts por imagem foram escritos **antes** de existir o JSON das referências e o personagem travado. Isso quer dizer que os prompts v1 são rascunho: eles descrevem a cena com palavras soltas, enquanto o JSON e o personagem são o que dá precisão e consistência. Não é um erro grave (você chegou ao lugar certo), mas se repetir essa ordem no próximo projeto vai reescrever prompt duas vezes.

**Ordem correta:** decompor as referências e travar o personagem **antes** de escrever qualquer prompt de cena. O prompt de cena deixa de ser escrito à mão e passa a ser **montado** a partir de peças que já existem.

---

## 2. O padrão (por que isso vira uma skill)

Tirando a camada criativa (ideia, roteiro, escolha de referência), toda cena do vídeo segue **a mesma fórmula**:

```
CENA = PERSONAGEM (fixo)  +  FIGURINO (troca por cena)
     + REFERÊNCIA (só o que é transferível: luz, lente, composição, paleta, textura)
     + CENÁRIO
     + AÇÃO (pose inicial para a imagem · movimento para o vídeo)
     + MARCA (paleta, mood, proibições, formato)
```

Três observações sustentam a criação de uma skill:

1. **Repetição alta.** A fórmula roda uma vez por cena e duas vezes por cena (imagem e vídeo). Um Reels de 60s com cortes de 4–6s tem de 10 a 15 cenas, ou seja, 20 a 30 prompts por projeto, todos com a mesma estrutura.
2. **A parte repetida é a que mais quebra.** Consistência de personagem morre quando o bloco de identidade é reescrito com palavras diferentes em cada prompt. Se o texto do personagem é colado sempre igual, o modelo recebe sempre o mesmo sinal.
3. **Existem regras técnicas que não mudam entre projetos**, e que você não deveria ter que lembrar toda vez (seção 4).

O que **não** vai para a skill: a ideia, o storytelling, a escolha de qual referência serve qual momento. Isso é direção criativa, e é o que a contratante está pagando. A skill automatiza a montagem, não o julgamento.

---

## 3. O processo padronizado (8 fases)

Cada projeto vive em `projetos/<nome>/` com esta estrutura:

```
projetos/<nome>/
├── 00_brief.md              ideia, duração, formato, cliente, entregáveis
├── marca.json               paleta, mood, proibições, formato
├── 01_referencias/          ref-01.json, ref-02.json ... (+ imagens)
├── 02_roteiro.md            storytelling dividido em beats com tempo
├── 03_personagem/           personagem.json + character sheet
├── 04_cenas/                cena-01.json ... e os prompts gerados
├── 05_keyframes/            imagens aprovadas (Nano Banana 2.1)
├── 06_videos/               clipes aprovados (Seedance 2.5)
└── 07_edicao/               montagem final (pipeline do repositório)
```

### Fase 0 · Brief
Ideia, duração total, formato (9:16, 1080×1920), cliente, entregáveis, prazo. Uma página.

### Fase 1 · Marca
Paleta em hex, mood em 3–5 palavras, o que é proibido (cores, cenários, tipo de pose), personagem oficial da marca se houver. Vai para `marca.json`.

### Fase 2 · Referências decompostas
Cada imagem do Pinterest vira um JSON. A regra que mais importa aqui: **separar o que é transferível do que é conteúdo.**

- **Transferível:** câmera (plano, ângulo, lente, profundidade de campo), composição, luz (tipo, direção, temperatura), paleta, textura (grão, película), mood.
- **Não transferível:** a pessoa da referência (rosto, corpo, cabelo), a roupa dela, texto e logos.

Se o JSON descreve a modelo da referência, o Nano Banana mistura a identidade dela com a do seu personagem. O campo `ignorar` existe para isso.

### Fase 3 · Roteiro em beats
O storytelling do GPT é dividido em beats com tempo. Cada beat = uma cena = um clipe de 4–8s. Regra: **um beat, uma ação.** Se o beat tem "ela entra, pega a xícara e sorri para a câmera", são três clipes ou um clipe com uma ação só.

### Fase 4 · Personagem travado
- Gere um character sheet (frente, 3/4, perfil, corpo inteiro) com fundo neutro e luz plana.
- Escreva o **bloco de identidade** em inglês: idade aparente, etnia, formato de rosto, olhos, cabelo, marcas distintivas. Esse texto nunca mais muda.
- Figurinos são uma camada separada, com nome (`casual`, `trabalho`, `noite`). Trocar a roupa não pode reescrever o rosto.
- As imagens do sheet são subidas no Magnific como referência do tipo **character** em toda geração.

### Fase 5 · Montagem da cena
Para cada beat, um `cena.json`: qual referência, quais aspectos dela usar, qual figurino, cenário, pose inicial, ação do vídeo, movimento de câmera, duração. O script monta os prompts.

### Fase 6 · Keyframe (Nano Banana 2.1)
Gere o primeiro quadro da cena: personagem já posicionado, no cenário, com a luz da referência. Gere 2–4 variações, aprove uma, salve em `05_keyframes/cena-XX.png`. **Não avance para o vídeo sem o keyframe aprovado:** corrigir na imagem custa segundos, corrigir no vídeo custa uma geração inteira.

### Fase 7 · Vídeo (Seedance 2.5)
O keyframe aprovado entra como **start frame**. O prompt de vídeo descreve só movimento: a ação, o movimento de câmera e o ritmo. Aparência não, porque ela já está na imagem.

### Fase 8 · Edição
Os clipes entram no pipeline do repositório (look de película, trilha, legenda karaokê, entrega), seguindo `PREFERENCIAS_EDICAO.md`.

---

## 4. Regras técnicas fixas (o que a skill aplica sozinha)

| Regra | Por quê |
|---|---|
| Prompts em inglês, comentários em português | Os modelos respondem melhor em inglês; você documenta em português |
| Bloco de identidade colado sempre igual, palavra por palavra | Consistência vem de sinal repetido, não de descrição criativa |
| Referência de **estilo** = imagem do Pinterest; referência de **personagem** = character sheet | Se a foto do Pinterest entra como "character", ela vira o rosto |
| Prompt de imagem descreve a **pose inicial**, não a ação inteira | A imagem é um quadro congelado |
| Prompt de vídeo descreve **só movimento** | A aparência já está no start frame; repetir gera conflito |
| Um movimento de câmera por clipe | Duas instruções de câmera no mesmo clipe geram tremor ou ignoram uma |
| Clipes de 4–8s | Acima disso o personagem começa a deformar e o ritmo do Reels cai |
| No Seedance, **start frame e referência de personagem não se combinam** | Limitação da ferramenta: ou você usa o keyframe, ou usa as referências |

### As duas rotas de vídeo no Magnific

- **Rota A · keyframe (padrão).** Nano Banana 2.1 gera o quadro → Seedance 2.5 anima a partir dele (start frame). Mais controle de composição e de personagem. Use em quase tudo.
- **Rota B · referências.** Seedance 2.5 sem start frame, com o character sheet como referência de personagem e a imagem do Pinterest como referência de estilo. Mais liberdade de movimento e câmera, menos controle do enquadramento. Use em planos de movimento grande (caminhada, plano aberto em deslocamento), onde o primeiro quadro importa pouco.

---

## 5. Checklist de qualidade por cena

Antes de aprovar o keyframe:
- [ ] O rosto é o do personagem (compare lado a lado com o sheet)
- [ ] O figurino é o da cena
- [ ] A luz e o enquadramento são os da referência escolhida
- [ ] Nenhum traço da pessoa da referência vazou
- [ ] A paleta está dentro da marca
- [ ] Tem espaço para legenda e headline (terço superior e faixa inferior livres no 9:16)

Antes de aprovar o vídeo:
- [ ] A ação é a do beat, e só ela
- [ ] O rosto não deforma no meio do clipe
- [ ] As mãos e os objetos se mantêm íntegros
- [ ] O último quadro funciona como corte para a próxima cena

---

## 6. Como usar a skill

No Claude Code, dentro deste repositório:

- "cria um projeto novo chamado X" → monta a estrutura de pastas com os templates
- "transforma esse JSON da referência no formato do projeto" → normaliza o JSON que você extraiu
- "monta os prompts da cena 3" → gera o prompt de imagem, o prompt de vídeo e a lista de referências para subir no Magnific
- "monta todas as cenas" → gera tudo em lote

Por baixo, ela roda `python3 .claude/skills/cena-ia/scripts/montar_prompts.py`, que você também pode rodar direto:

```bash
python3 .claude/skills/cena-ia/scripts/montar_prompts.py init projetos/meu-projeto
```

```bash
python3 .claude/skills/cena-ia/scripts/montar_prompts.py cena projetos/meu-projeto
```
