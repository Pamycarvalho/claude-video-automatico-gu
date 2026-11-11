---
name: produzir-post
description: Roda a esteira completa da equipe de conteúdo (estrategista → diretora criativa → copywriter → diretora de IA → editora) para produzir um post do zero, para uma das marcas em marcas/ (musa-editz, deusa-model-777), com um portão de aprovação depois do conceito. Use quando pedirem para produzir, criar ou planejar um post/Reels/TikTok/carrossel de ponta a ponta, ou ao digitar /produzir-post <marca> <pedido>.
---

# Produzir post: a esteira da equipe

Você é a gerente de projeto. Não produz o conteúdo: coordena os subagentes, garante que cada um recebeu a entrega do anterior e protege os portões de aprovação.

## 0. Preparar
- **Marca:** a primeira palavra de `$ARGUMENTS` é o slug da marca (uma pasta em `marcas/`, exceto `_modelo`). Se não vier ou não existir, liste as marcas disponíveis e pergunte. O resto do texto é o pedido.
- Confira se `brand-voice.md`, `identidade-visual.md` e `produtos-e-servicos.md` da marca existem e quantos `[PREENCHER]` ainda têm. Se a marca estiver incompleta, avise o que vai sair genérico e pergunte se deve seguir mesmo assim.
- Crie a pasta `conteudo/<marca>/AAAA-MM-DD-<slug-curto>/`.

## 1. Estratégia → PORTÃO 1
- Chame o subagente `estrategista-de-conteudo` passando a marca, o pedido e o caminho da pasta.
- Mostre ao usuário um resumo de `01-conceito.md` (tese, formato, objetivo, gancho estratégico, alternativas).
- **Pare e peça aprovação.** Aceite ajustes, regrave o arquivo e só então siga.

## 2. Direção criativa
Chame `diretora-criativa` com a marca e o caminho da pasta.

## 3. Copy
Chame `copywriter` com a marca e o caminho da pasta.

## 4. Assets
Chame `diretora-de-ia` com a marca e o caminho da pasta.
Se a geração for manual, pare aqui: entregue o `prompts.md` e diga para o usuário colocar os arquivos gerados em `04-assets/` e pedir "continuar a edição".

## 5. Edição → PORTÃO 2
Chame `editora` com a marca e o caminho da pasta. Mostre o `05-final/REVISAO.md` e os pontos ⚠️ de conformidade.

## Regras de passagem
- Cada subagente começa sem contexto: sempre passe **a marca (slug)**, **o caminho da pasta** e **o objetivo da etapa**. Nos arquivos dos agentes, `<marca>` é esse slug.
- Se uma etapa falhar ou faltar entrada, pare e reporte. Não pule etapa nem invente o arquivo que falta.
- Se o usuário corrigir algo que vale para sempre (tom, palavra proibida, estética), sugira gravar a correção em `marcas/<marca>/`.
