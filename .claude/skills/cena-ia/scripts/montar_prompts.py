#!/usr/bin/env python3
"""Monta os prompts de cada cena a partir das peças do projeto.

CENA = personagem (fixo) + figurino + referência (só o transferível)
     + cenário + ação + marca

Uso:
  montar_prompts.py init  <projeto>            cria a estrutura de pastas com os templates
  montar_prompts.py cena  <projeto> [cena-01]  gera os prompts (todas as cenas se omitir o id)
  montar_prompts.py check <projeto>            valida o projeto sem gerar nada

Saída: 04_cenas/<id>.prompts.md, com o prompt de imagem (Nano Banana 2.1),
o prompt de vídeo (Seedance 2.5), as referências a subir no Magnific e o checklist.
"""
import json
import shutil
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "templates"
PASTAS = ["01_referencias", "02_roteiro", "03_personagem", "04_cenas",
          "05_keyframes", "06_videos", "07_edicao"]
ASPECTOS = ["camera", "composicao", "luz", "paleta", "textura", "mood", "cenario"]


def carregar(caminho: Path) -> dict:
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        sys.exit(f"Arquivo não encontrado: {caminho}")
    except json.JSONDecodeError as e:
        sys.exit(f"JSON inválido em {caminho}: {e}")


def init(projeto: Path) -> None:
    for p in PASTAS:
        (projeto / p).mkdir(parents=True, exist_ok=True)
    copias = {
        "marca.json": projeto / "marca.json",
        "referencia.json": projeto / "01_referencias" / "ref-01.json",
        "personagem.json": projeto / "03_personagem" / "personagem.json",
        "cena.json": projeto / "04_cenas" / "cena-01.json",
    }
    for origem, destino in copias.items():
        if not destino.exists():
            shutil.copy(TEMPLATES / origem, destino)
    brief = projeto / "00_brief.md"
    if not brief.exists():
        brief.write_text(
            "# Brief\n\n- Cliente:\n- Ideia:\n- Duração total:\n- Formato: 9:16, 1080×1920\n"
            "- Entregáveis:\n- Prazo:\n", encoding="utf-8")
    print(f"Projeto criado em {projeto}")


def lista(valor) -> str:
    return ", ".join(valor) if isinstance(valor, list) else str(valor)


def bloco_referencia(ref: dict, usar: list) -> list:
    partes = []
    cam = ref.get("camera", {})
    luz = ref.get("luz", {})
    if "camera" in usar and cam:
        partes.append("Shot: " + ", ".join(v for v in [cam.get("plano"), cam.get("angulo"),
                                           f"{cam['lente']} lens" if cam.get("lente") else None,
                                           cam.get("profundidade")] if v))
    if "composicao" in usar and ref.get("composicao"):
        partes.append(f"Composition: {ref['composicao']}")
    if "luz" in usar and luz:
        partes.append("Lighting: " + ", ".join(v for v in [luz.get("tipo"), luz.get("direcao"),
                                                           luz.get("temperatura")] if v))
    if "paleta" in usar and ref.get("paleta"):
        partes.append(f"Color palette: {lista(ref['paleta'])}")
    if "textura" in usar and ref.get("textura"):
        partes.append(f"Texture: {ref['textura']}")
    if "mood" in usar and ref.get("mood"):
        partes.append(f"Mood: {ref['mood']}")
    return partes


def validar(cena: dict, pers: dict, refs: dict) -> list:
    erros = []
    if cena.get("referencia") and cena["referencia"] not in refs:
        erros.append(f"referência '{cena['referencia']}' não existe em 01_referencias/")
    if cena.get("figurino") and cena["figurino"] not in pers.get("figurinos", {}):
        erros.append(f"figurino '{cena['figurino']}' não existe em personagem.json "
                     f"(opções: {lista(list(pers.get('figurinos', {})))})")
    for a in cena.get("usar_da_referencia", []):
        if a not in ASPECTOS:
            erros.append(f"aspecto '{a}' inválido (use: {lista(ASPECTOS)})")
    d = cena.get("duracao_s", 0)
    if not 4 <= d <= 8:
        erros.append(f"duração {d}s fora da faixa recomendada de 4–8s")
    acao = cena.get("acao_video", "").lower()
    if acao.count(" then ") + acao.count(" and then ") >= 2:
        erros.append("acao_video tem mais de duas ações encadeadas: considere dividir a cena")
    if cena.get("rota", "A") not in ("A", "B"):
        erros.append("rota deve ser 'A' (keyframe) ou 'B' (referências)")
    return erros


def montar(projeto: Path, cena: dict, pers: dict, refs: dict, marca: dict) -> str:
    ref = refs.get(cena.get("referencia"), {})
    usar = cena.get("usar_da_referencia", [])
    figurino = pers.get("figurinos", {}).get(cena.get("figurino"), "")
    cenario = cena.get("cenario") or ref.get("cenario", "")
    expressao = cena.get("expressao") or pers.get("expressao_padrao", "")
    fmt = marca.get("formato", {})
    ar = fmt.get("aspect_ratio", "9:16")

    # Prompt de imagem: identidade + figurino + pose + cenário + estética
    img = [
        f"Vertical {ar} cinematic still.",
        f"The character: {pers['identidade']}.",
        f"Wearing {figurino}." if figurino else "",
        f"Pose: {cena['pose_inicial']}." if cena.get("pose_inicial") else "",
        f"Expression: {expressao}." if expressao else "",
        f"Setting: {cenario}." if cenario else "",
        *[p + "." for p in bloco_referencia(ref, usar)],
        f"Overall look: {marca['estilo_global']}." if marca.get("estilo_global") else "",
        f"Brand palette accents: {lista(marca['paleta'])}." if marca.get("paleta") else "",
        f"{marca['area_livre'].capitalize()}." if marca.get("area_livre") else "",
        "Keep the character's face identical to the character reference images; "
        "take only lighting, framing and color from the style reference, never the person in it.",
    ]
    prompt_img = " ".join(p for p in img if p)
    if ref.get("ignorar"):
        prompt_img += f" Do not copy from the style reference: {lista(ref['ignorar'])}."
    if marca.get("proibido"):
        prompt_img += f" Avoid: {lista(marca['proibido'])}."

    # Prompt de vídeo: só movimento
    vid = [
        cena.get("acao_video", "").rstrip(".") + ".",
        f"Camera: {cena['camera_video']}, one continuous move." if cena.get("camera_video") else "Camera: static.",
        "Natural, unhurried motion. The character's face, hair and outfit stay exactly as in the first frame.",
        f"Sound: {cena['audio']}." if cena.get("audio") else "",
    ]
    if cena.get("rota") == "B":
        vid.insert(0, f"The character: {pers['identidade']}, wearing {figurino}. "
                      f"Setting: {cenario}. Look: {marca.get('estilo_global', '')}.")
    prompt_vid = " ".join(v for v in vid if v)

    cid = cena["id"]
    rota_a = cena.get("rota", "A") == "A"
    sheet = "\n".join(f"  - `{s}`" for s in pers.get("imagens_referencia", []))
    ref_img = ref.get("imagem", "(imagem da referência)")

    return f"""# {cid} · {cena.get('tempo_roteiro', '')}

> {cena.get('beat', '')}

Referência: **{cena.get('referencia')}** ({lista(usar)}) · Figurino: **{cena.get('figurino')}** · Duração: **{cena.get('duracao_s')}s** · Rota **{cena.get('rota', 'A')}**

## 1. Keyframe · Nano Banana 2.1

Configuração no Magnific: aspect ratio {ar}, resolução {fmt.get('resolucao_imagem', '2k')}, 2–4 variações.

Referências a subir:
- **character**:
{sheet}
- **style**: `{ref_img}`

```text
{prompt_img}
```

Salvar a aprovada em `05_keyframes/{cid}.png`.

## 2. Vídeo · Seedance 2.5

Configuração: {ar}, {fmt.get('resolucao_video', '1080p')}, {cena.get('duracao_s')}s.
{"Start frame: `05_keyframes/" + cid + ".png` (sem referências de personagem: o Seedance não combina as duas)." if rota_a else "Sem start frame. Referências: character sheet como **character** e `" + ref_img + "` como **style**."}

```text
{prompt_vid}
```

Salvar o aprovado em `06_videos/{cid}.mp4`.

## 3. Checklist

Keyframe:
- [ ] Rosto igual ao do sheet
- [ ] Figurino {cena.get('figurino')}
- [ ] Luz e enquadramento da {cena.get('referencia')}
- [ ] Nada da pessoa da referência vazou
- [ ] Paleta dentro da marca e área de texto livre

Vídeo:
- [ ] Só a ação do beat
- [ ] Rosto e mãos estáveis do início ao fim
- [ ] O último quadro corta bem para a próxima cena
{chr(10) + "Observações: " + cena['observacoes'] if cena.get('observacoes') else ""}"""


def main() -> None:
    if len(sys.argv) < 3 or sys.argv[1] not in ("init", "cena", "check"):
        sys.exit(__doc__)
    cmd, projeto = sys.argv[1], Path(sys.argv[2])
    if cmd == "init":
        return init(projeto)

    marca = carregar(projeto / "marca.json")
    pers = carregar(projeto / "03_personagem" / "personagem.json")
    refs = {r["id"]: r for r in (carregar(f) for f in sorted((projeto / "01_referencias").glob("*.json")))}
    arquivos = sorted(f for f in (projeto / "04_cenas").glob("*.json"))
    if len(sys.argv) > 3:
        arquivos = [f for f in arquivos if f.stem == sys.argv[3]]
        if not arquivos:
            sys.exit(f"Cena '{sys.argv[3]}' não encontrada em 04_cenas/")

    falhou = False
    for f in arquivos:
        cena = carregar(f)
        erros = validar(cena, pers, refs)
        for e in erros:
            print(f"[{cena.get('id', f.stem)}] {e}")
        bloqueante = [e for e in erros if "não existe" in e or "inválido" in e or "rota" in e]
        if bloqueante:
            falhou = True
            continue
        if cmd == "cena":
            saida = f.with_suffix(".prompts.md")
            saida.write_text(montar(projeto, cena, pers, refs, marca), encoding="utf-8")
            print(f"[{cena['id']}] prompts em {saida}")
    if cmd == "check" and not falhou:
        print(f"{len(arquivos)} cena(s) válidas.")
    sys.exit(1 if falhou else 0)


if __name__ == "__main__":
    main()
