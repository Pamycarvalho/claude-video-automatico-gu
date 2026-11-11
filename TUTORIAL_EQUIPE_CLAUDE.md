# Como montar uma equipe de conteúdo com o Claude

> Tradução comentada do carrossel do @mobileeditingclub ("How brands build an entire content team with Claude") + o passo a passo para montar a sua versão, que já está implementada neste repositório.

---

## Parte 1 — A tradução

### Capa
**"Como montar uma equipe de conteúdo com o Claude"**
Etiquetas na imagem: *Estratégia · Copywriting · Edição*. Botão: *Nossos workflows →*

### Legenda do post
> **Como marcas estão montando uma equipe de conteúdo inteira com o Claude ↓**
>
> Se você ainda pensa no Claude como *um* assistente fazendo *uma* tarefa, para um segundo.
> Marcas estão usando ele para rodar uma equipe de conteúdo completa: cada função é executada por um agente Claude próprio, e todos trabalham dentro do mesmo projeto, então tudo fica consistente da estratégia ao post final.
>
> → **Pessoa 1 é a Estrategista de Conteúdo.** Puxa dados atuais, tendências e performance da marca para identificar o que criar em seguida, e transforma isso num conceito de conteúdo pronto para ser repassado.
>
> → **Pessoa 2 é a Diretora Criativa.** Pega esse conceito e constrói a direção visual em torno dele, consultando suas diretrizes de marca, produto e serviço, para dar à equipe um enquadramento criativo claro.
>
> → **Pessoa 3 é o Copywriter.** Recebe o conceito e a direção e escreve tudo o que o post precisa: legendas, ganchos, texto na tela, tudo na voz da marca.
>
> → **Pessoa 4 é a Diretora de IA.** Pega o conceito criativo e escreve os prompts de cada imagem e vídeo, manda para os modelos de IA certos, gerencia a geração e salva os assets prontos nas pastas corretas, nomeados e organizados.
>
> → **Pessoa 5 é a Editora.** Pega os assets gerados e a copy escrita e monta o post final, com legendas, cortes e sequência, entregando uma peça pronta para publicar, para você revisar.
>
> Assim você não gerencia cinco pessoas ou ferramentas separadas. Cada função constrói em cima da anterior e o contexto passa por todas elas, então você produz conteúdo pronto em escala, sem os gargalos de sempre.

### Slides (texto de cada um)

| Slide | Função | Texto traduzido | Anotação visual |
|---|---|---|---|
| 2 | **Pessoa 1: Estrategista de Conteúdo** | "Puxa dados atuais, tendências e performance da marca para identificar *que conteúdo criar em seguida*. Analisa o que está funcionando, encontra lacunas e transforma isso num conceito de conteúdo, com **tema, formato e objetivo**, pronto para entregar à Diretora Criativa." | "Analisa o conteúdo": print do Insights do Instagram + dashboard (alcance, engajamento, visitas, cliques, divisão por plataforma, tópicos em alta, interesse de busca) |
| 3 | **Pessoa 2: Diretora Criativa** | "Recebe o *conceito como input* e constrói a direção visual em torno dele. Consulta *suas diretrizes de marca, produto e serviço para criar um moodboard* com a estética e o estilo visual certos, dando ao resto da equipe um enquadramento criativo claro." | "O mood": moodboard de 6 imagens do produto (creme verde da marca MEC) |
| 4 | **Pessoa 3: Copywriter** | "Recebe o conceito e a direção criativa e *escreve tudo o que o post precisa*. Copy, legendas, ganchos e texto na tela saem daqui, **na voz da marca e formatados exatamente como a Editora vai precisar depois**." | "Roteiro & copy": tabela de roteiro de Reels de 15s (tempo / texto / direção visual) + legenda do post |
| 5 | **Pessoa 4: Diretora de IA** | "Recebe o conceito criativo e o moodboard como input, e então *escreve os prompts de cada imagem e vídeo*. Manda esses prompts *para os modelos de IA certos, gerencia a geração e salva os assets prontos* na estrutura de pastas correta, nomeados e organizados." | Grade com as fotos de produto geradas |
| (6) | **Pessoa 5: Editora** | (você não mandou o print; o texto vem da legenda) | — |

Na barra de progresso, embaixo de todos os slides: **Content Strategy → Creative Direction → Copywriting → Asset Generation → Editing**. Ela é a ideia central do post: **uma esteira, não cinco ferramentas.**

---

## Parte 2 — O que o post não conta

O post está correto no conceito e generoso na execução. Antes de montar a sua, é bom saber onde estão os buracos.

### 1. "O contexto passa por todas elas" não acontece sozinho
Cada agente (subagente, no Claude Code) começa **com a memória zerada**. Ele não vê a conversa dos outros. O que faz o contexto passar de um para o outro são **arquivos**: a estrategista grava `01-conceito.md`, a diretora criativa lê esse arquivo e grava `02-direcao-criativa.md`, e assim por diante.
É o mesmo princípio de uma agência bem gerida: o que não está no briefing não existe.

### 2. "Puxa dados atuais" depende de você dar os dados
O Claude não entra no seu Instagram Insights. A estrategista precisa de um destes caminhos:
- **Manual (comece por aqui):** exportar o CSV do Meta Business Suite, Metricool ou mLabs e soltar em `marcas/<marca>/dados/`
- **Automático:** um fluxo no n8n/Make que puxa a API da Meta toda semana e grava o CSV na mesma pasta
- **Tendências:** ela pode usar busca na web, mas trate isso como sinal, não como verdade. Para o nicho de saúde, tendência de busca diz pouco sobre conversão.

### 3. "Manda para os modelos de IA" exige integração
O Claude escreve o prompt, mas não gera a imagem. A Diretora de IA precisa de uma ponte:
- **Nível 1:** ela escreve os prompts e você cola no Midjourney / Higgsfield / Freepik / Canva
- **Nível 2:** ela chama a API por script (fal.ai, Replicate, OpenAI Images, Google Imagen/Veo), com a chave guardada como variável de ambiente
- **Nível 3:** conector MCP de uma ferramenta de imagem (o Canva e o Figma já têm geração de imagem via MCP na sua conta)

Comece pelo Nível 1. Só automatize depois que o prompt estiver bom: automatizar prompt ruim só produz lixo mais rápido.

### 4. O ponto mais importante: a equipe é tão boa quanto o brand book
Repara no slide 3: a diretora criativa "consulta suas diretrizes de marca". Sem esse arquivo, os 5 agentes produzem conteúdo genérico com cara de IA. **O ativo principal aqui não é o agente, é o `marca/`.** E isso conversa direto com o Brand Start: o entregável do seu método vira a matéria-prima da equipe. Esse é o seu diferencial comercial, e eu voltaria nele na sua oferta.

### 5. Revisão humana em dois pontos, não em cinco
Se você aprova cada etapa, criou cinco gargalos. Se não aprova nenhuma, publica erro. O ponto ideal:
- **Portão 1:** depois do conceito (a etapa 1). Ideia errada contamina tudo o que vem depois.
- **Portão 2:** no final, antes de publicar.

Para clientes de saúde e nutrição, o portão 2 inclui um checklist de conformidade com o conselho profissional (promessa de resultado, antes/depois, claims de produto).

---

## Parte 3 — Como a sua equipe ficou montada neste repo

```
.claude/
  agents/                      ← a equipe (cada arquivo é uma "pessoa")
    estrategista-de-conteudo.md
    diretora-criativa.md
    copywriter.md
    diretora-de-ia.md
    editora.md                 ← usa o pipeline que você já tem
  skills/
    produzir-post/SKILL.md     ← a "gerente de projeto": roda a esteira
    remotion/                  (já existia)
marcas/<marca>/                 ← o cérebro de cada marca (musa-editz, deusa-model-777)
  brand-voice.md
  identidade-visual.md
  produtos-e-servicos.md
  dados/                       ← CSVs de performance
conteudo/
  <data>-<slug>/               ← uma pasta por post, criada pela esteira
    01-conceito.md
    02-direcao-criativa.md
    03-copy.md
    04-assets/  (+ prompts.md)
    05-final/
pipeline/cafe-comigo/          (já existia: motor de edição)
  (preferencias-edicao.md fica dentro de cada marca)
```

### Por que cada decisão

| Decisão | Motivo |
|---|---|
| **Subagentes** em `.claude/agents/` | É o recurso nativo do Claude Code para "pessoas" especializadas: cada uma tem prompt próprio, ferramentas limitadas e contexto limpo. A copywriter não precisa de terminal; a editora precisa. Limitar as ferramentas reduz erro. |
| **Arquivos numerados** como entrega | É o "briefing" entre as funções. Você consegue abrir, ler e corrigir qualquer etapa no meio do caminho e rodar só dali para frente. |
| **`marcas/<marca>/` separado de `conteudo/`** | A pasta da marca muda pouco e todo mundo lê. `conteudo/` muda sempre. Para atender um cliente novo, você troca só o `marca/`. |
| **Skill orquestradora** (`/produzir-post`) | Subagentes não chamam outros subagentes. Quem coordena a esteira é a sessão principal, e a skill é o roteiro que ela segue. |
| **A editora reaproveita o seu pipeline** | Você já tem um motor de edição (ASR, EDL, legenda karaokê, look de película). A Pessoa 5 opera essa máquina em vez de reinventar. |

### Passo a passo para usar

**1. Preencha o cérebro (uma vez por marca).**
Abra os 3 arquivos em `marcas/<marca>/` e substitua os campos `[PREENCHER]`. Se você já tem o brand book do Brand Start, cole o conteúdo lá. Sem isso, nada funciona direito.

**2. Coloque dados (semanal).**
Exporte os insights dos últimos 30 dias em CSV e salve em `marcas/<marca>/dados/`. Se não tiver dados, a estrategista avisa e trabalha só com pauta e tendência.

**3. Rode a esteira.** No Claude Code, dentro do repo:
```
/produzir-post musa-editz reels sobre mitos de proteína para nutricionistas
```
A esteira roda a etapa 1 e **para para você aprovar o conceito** (portão 1). Depois que você aprova, ela segue até o final e te entrega a pasta `conteudo/...` com tudo pronto.

**4. Rodar uma pessoa só.** Também funciona:
```
use a copywriter para reescrever o 03-copy.md de conteudo/musa-editz/2026-11-04-mitos-proteina com ganchos mais agressivos
```

**5. Ensine a equipe.** Quando corrigir algo recorrente ("nunca use 'transforme sua vida'"), coloque isso no `marcas/<marca>/brand-voice.md`, não na conversa. A conversa acaba; o arquivo fica.

### Ordem de implementação recomendada (não tente tudo de uma vez)
1. **Semana 1:** só `marcas/<marca>/` + copywriter. Teste a copy em 5 posts reais. É onde o ganho aparece mais rápido.
2. **Semana 2:** estrategista com CSV manual + diretora criativa.
3. **Semana 3:** diretora de IA no Nível 1 (prompts que você cola).
4. **Semana 4:** editora ligada ao pipeline + `/produzir-post` de ponta a ponta.
5. **Depois:** n8n puxando dados automaticamente e a diretora de IA chamando API.

---

*Fonte: carrossel e legenda do @mobileeditingclub, enviados por você. Os exemplos do post (marca "MEC", creme verde) são deles; a implementação neste repo é adaptada para a Musa Editz.*
