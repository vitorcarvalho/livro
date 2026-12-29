#!/usr/bin/env python3
"""Gera as imagens de cada quadro a partir do guião.

Exemplos:
  # ver os estilos disponíveis
  python scripts/gerar_imagens.py --listar-estilos

  # gera localmente com FLUX.1 Dev (predefinição)
  python scripts/gerar_imagens.py --estilo azulejo --paginas demo

  # gerar com a OpenAI (precisa de OPENAI_API_KEY)
  python scripts/gerar_imagens.py --fornecedor openai

  # exportar os prompts (para usar à mão noutra ferramenta, ex. Midjourney)
  python scripts/gerar_imagens.py --estilo sketch --exportar

  # demo (capa + páginas 1 a 5) no estilo azulejo com o Gemini (precisa de GEMINI_API_KEY)
  python scripts/gerar_imagens.py --fornecedor gemini --estilo azulejo --paginas demo

  # refazer um quadro concreto
  python scripts/gerar_imagens.py --fornecedor openai --paginas 15 --quadro q4 --forcar

As imagens são guardadas em paineis/<modelo>/<estilo>/. Painéis que já existam noutra
pasta de modelo são preservados e não são gerados novamente, a não ser com --forcar.
Os fornecedores remotos usam as referências do quadro para manter a coerência. O FLUX.1
Dev local usa uma referência de estilo e aplica reforços de azulejo perfeitos ou
envelhecidos conforme os defeitos descritos em cada quadro.
"""
import argparse
import base64
import io
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

TAMANHOS_OPENAI = {"1:1": "1024x1024", "4:3": "1536x1024", "16:9": "1536x1024",
                   "3:4": "1024x1536", "9:16": "1024x1536"}
TAMANHOS_LOCAIS = {
    "1:1": (1024, 1024),
    "4:3": (1024, 768),
    "16:9": (1024, 576),
    "3:4": (768, 1024),
    "9:16": (576, 1024),
}
ARQUIVO_REFORCOS_AZULEJO = Path(__file__).resolve().parent / "genAI" / "azulejo_style_reinforcements.json"


def gerar_openai(t, modelo):
    from openai import OpenAI

    cliente = OpenAI()
    tamanho = TAMANHOS_OPENAI[t["proporcao"]]
    if t["referencias"]:
        ficheiros = [open(r, "rb") for r in t["referencias"][:4]]
        try:
            res = cliente.images.edit(model=modelo, image=ficheiros, prompt=t["prompt"], size=tamanho,
                                      quality="medium")
        finally:
            for f in ficheiros:
                f.close()
    else:
        res = cliente.images.generate(model=modelo, prompt=t["prompt"], size=tamanho, quality="medium")
    return base64.b64decode(res.data[0].b64_json)


def gerar_gemini(t, modelo):
    from google import genai
    from google.genai import types
    from PIL import Image

    cliente = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
    conteudo = [t["prompt"]] + [Image.open(r) for r in t["referencias"][:4]]
    cfg = types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        image_config=types.ImageConfig(aspect_ratio=t["proporcao"]),
    )
    res = cliente.models.generate_content(model=modelo, contents=conteudo, config=cfg)
    for parte in res.candidates[0].content.parts:
        if getattr(parte, "inline_data", None) and parte.inline_data.data:
            return parte.inline_data.data
    raise RuntimeError("O Gemini não devolveu imagem.")


def carregar_modelo_local():
    from mflux.models.flux.variants.txt2img.flux import Flux1

    return Flux1.from_name(model_name="dev", quantize=8)


def classificar_reforco_azulejo(cfg, t, settings):
    """Usa override por quadro ou deteta desgaste descrito apenas na cena desse quadro."""
    pagina = next(p for p in cfg["paginas"] if p["numero"] == t["pagina"])
    quadro = next(q for q in pagina["quadros"] if q["id"] == t["quadro"])
    override = quadro.get("reforco_azulejo")
    if override is not None:
        if override not in settings["reinforcements"]:
            raise ValueError(f"Reforço de azulejo desconhecido: {override}")
        return override

    partes = (
        quadro.get("visual", ""),
        quadro.get("encenacao", ""),
        (quadro.get("estilos") or {}).get("azulejo", ""),
    )
    frases = re.split(r"[.!?]+", " ".join(partes).casefold())
    tem_desgaste = any(
        any(term in frase for term in settings["tile_terms"])
        and any(term in frase for term in settings["wear_terms"])
        for frase in frases
    )
    return "aged" if tem_desgaste else "perfect"


def gerar_local(t, modelo):
    model, settings = modelo
    largura, altura = TAMANHOS_LOCAIS[t["proporcao"]]
    prompt = t["prompt"]
    reforco = t.get("reforco_azulejo")
    if reforco:
        prompt += " " + settings["reinforcements"][reforco]

    reference_directory = (ARQUIVO_REFORCOS_AZULEJO.parent / settings["reference_directory"]).resolve()
    references = [Path(path).resolve() for path in t["referencias"]]
    if t["estilo"] == "azulejo":
        reference = next((path for path in references if reference_directory in path.parents), None)
        if reference is None:
            fallback = (ARQUIVO_REFORCOS_AZULEJO.parent / settings["reference_image"]).resolve()
            if fallback.is_file():
                reference = fallback
    else:
        reference = references[0] if references else None
    if reference is None and t["estilo"] == "azulejo":
        raise FileNotFoundError("Não foi encontrada uma referência de estilo para o azulejo.")

    kwargs = {
        "seed": 123,
        "prompt": prompt,
        "num_inference_steps": 25,
        "width": largura,
        "height": altura,
    }
    if reference:
        kwargs["image_path"] = str(reference)
        kwargs["image_strength"] = settings["image_strength"]
    gerada = model.generate_image(**kwargs)
    buffer = io.BytesIO()
    gerada.image.save(buffer, format="PNG")
    return buffer.getvalue()


FORNECEDORES = {
    "local": (gerar_local, "flux1_dev"),
    "openai": (gerar_openai, comum.MODELO_IMAGENS_PADRAO),
    "gemini": (gerar_gemini, "gemini-2.5-flash-image"),
}


def exportar(tarefas, est, modelo):
    pasta = comum.RAIZ / "prompts"
    pasta.mkdir(exist_ok=True)
    destino_jsonl = pasta / f"{est}.jsonl"
    destino_md = pasta / f"{est}.md"
    with open(destino_jsonl, "w", encoding="utf-8") as f:
        for t in tarefas:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    with open(destino_md, "w", encoding="utf-8") as f:
        f.write(f"# Prompts por quadro — estilo `{est}`\n\nGerado a partir de `guiao_paginas.yaml`. "
                f"Grava cada imagem com o nome indicado em `paineis/{modelo}/{est}/`.\n\n")
        for t in tarefas:
            refs = ", ".join(Path(r).name for r in t["referencias"]) or "—"
            f.write(f"## {Path(t['destino']).name}  (proporção {t['proporcao']})\n\n"
                    f"Referências: {refs}\n\n```\n{t['prompt']}\n```\n\n")
            if t.get("reforco_azulejo"):
                f.write(f"Reforço FLUX.1 Dev: `{t['reforco_azulejo']}` "
                        f"(scripts/genAI/azulejo_style_reinforcements.json)\n\n")
    print(f"{len(tarefas)} prompts exportados para prompts/{destino_jsonl.name} e prompts/{destino_md.name}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fornecedor", choices=FORNECEDORES, default="local")
    ap.add_argument("--modelo", help="substitui o modelo remoto e define a pasta de destino")
    ap.add_argument("--estilo", help="estilo de desenho (por omissão: estilo_ativo do guião)")
    ap.add_argument("--listar-estilos", action="store_true", help="mostra os estilos disponíveis")
    ap.add_argument("--paginas", help="ex.: 1-5,9 ou demo (capa + páginas 1 a 5)")
    ap.add_argument("--quadro", help="ex.: q3 (só com --paginas)")
    ap.add_argument("--forcar", action="store_true", help="refaz mesmo que a imagem já exista")
    ap.add_argument("--exportar", action="store_true", help="só exporta os prompts, não gera imagens")
    ap.add_argument("--pausa", type=float, default=1.0, help="segundos entre pedidos")
    args = ap.parse_args()

    cfg = comum.carregar()
    if args.listar_estilos:
        comum.listar_estilos(cfg)
        return
    est = comum.estilo(cfg, args.estilo)
    if args.fornecedor == "local" and args.modelo:
        ap.error("o fornecedor local usa sempre flux1_dev; --modelo só se aplica a fornecedores remotos")
    funcao, modelo_omissao = FORNECEDORES[args.fornecedor]
    modelo = args.modelo or modelo_omissao
    tarefas = comum.tarefas(cfg, est, comum.analisar_paginas(args.paginas), modelo)
    if args.quadro:
        tarefas = [t for t in tarefas if t["quadro"] == args.quadro]

    reforcos_azulejo = None
    if args.fornecedor == "local":
        with open(ARQUIVO_REFORCOS_AZULEJO, encoding="utf-8") as f:
            reforcos_azulejo = json.load(f)
        if est == "azulejo":
            for t in tarefas:
                t["reforco_azulejo"] = classificar_reforco_azulejo(cfg, t, reforcos_azulejo)

    if args.exportar:
        exportar(tarefas, est, modelo)
        return

    comum.pasta_paineis(est, modelo).mkdir(parents=True, exist_ok=True)
    print(f"Estilo: {est}")

    pendentes = [
        t for t in tarefas
        if args.forcar or (
            not Path(t["destino"]).exists()
            and not comum.caminho_painel(t["pagina"], t["quadro"], est).exists()
        )
    ]
    print(f"{len(pendentes)} imagens a gerar ({len(tarefas) - len(pendentes)} já existem).")
    modelo_geracao = (
        (carregar_modelo_local(), reforcos_azulejo)
        if args.fornecedor == "local" and pendentes
        else modelo
    )
    falhas = []
    for i, t in enumerate(pendentes, 1):
        nome = Path(t["destino"]).name
        print(f"[{i}/{len(pendentes)}] {nome} ({t['proporcao']})...", flush=True)
        for tentativa in range(3):
            try:
                dados = funcao(t, modelo_geracao)
                from PIL import Image
                Image.open(io.BytesIO(dados)).convert("RGB").save(t["destino"])
                break
            except Exception as e:  # noqa: BLE001
                print(f"   erro ({tentativa + 1}/3): {e}")
                if getattr(e, "code", None) == "moderation_blocked":
                    falhas.append(nome)
                    break
                time.sleep(5 * (tentativa + 1))
        else:
            falhas.append(nome)
        time.sleep(args.pausa)
    if falhas:
        print("Falharam:", ", ".join(falhas))
        sys.exit(1)


if __name__ == "__main__":
    main()
