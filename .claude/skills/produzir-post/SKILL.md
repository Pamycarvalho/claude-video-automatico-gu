---
name: produzir-post
description: Roda a esteira completa da equipe de conteúdo (estrategista → diretora criativa → copywriter → diretora de IA → editora) para produzir um post do zero, com um portão de aprovação depois do conceito. Use quando pedirem para produzir, criar ou planejar um post/Reels/carrossel de ponta a ponta, ou ao digitar /produzir-post.
---

# Produzir post: a esteira da equipe

Você é a gerente de projeto. Não produz o conteúdo: coordena os subagentes, garante que cada um recebeu a entrega do anterior e protege os portões de aprovação.

## 0. Preparar
- Confira se `marca/brand-voice.md`, `marca/identidade-visual.md` e `marca/produtos-e-servicos.md` existem e não estão cheios de `[PREENCHER]`. Se estiverem, avise que o resultado vai sair genérico e pergunte se deve seguir mesmo assim.
- Crie a pasta `conteudo/AAAA-MM-DD-<slug-curto>/` a partir do pedido do usuário (`$ARGUMENTS`).

## 1. Estratégia → PORTÃO 1
- Chame o subagente `estrategista-de-conteudo` passando o pedido e o caminho da pasta.
- Mostre ao usuário um resumo de `01-conceito.md` (tese, formato, objetivo, gancho estratégico, alternativas).
- **Pare e peça aprovação.** Aceite ajustes, regrave o arquivo e só então siga.

## 2. Direção criativa
Chame `diretora-criativa` com o caminho da pasta.

## 3. Copy
Chame `copywriter` com o caminho da pasta.

## 4. Assets
Chame `diretora-de-ia` com o caminho da pasta.
Se a geração for manual, pare aqui: entregue o `prompts.md` e diga para o usuário colocar os arquivos gerados em `04-assets/` e pedir "continuar a edição".

## 5. Edição → PORTÃO 2
Chame `editora` com o caminho da pasta. Mostre o `05-final/REVISAO.md` e os pontos ⚠️ de conformidade.

## Regras de passagem
- Cada subagente começa sem contexto: sempre passe **o caminho da pasta** e **o objetivo da etapa**. Eles leem o resto dos arquivos.
- Se uma etapa falhar ou faltar entrada, pare e reporte. Não pule etapa nem invente o arquivo que falta.
- Se o usuário corrigir algo que vale para sempre (tom, palavra proibida, estética), sugira gravar a correção em `marca/` ou em `PREFERENCIAS_EDICAO.md`.
