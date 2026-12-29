#!/usr/bin/env python3
"""Junta as páginas compostas de um estilo num PDF para avaliação.

Exemplos:
  python scripts/gerar_pdf.py                         # pdf/livro_<estilo ativo>.pdf (24 x 32 cm)
  python scripts/gerar_pdf.py --pares                 # pdf/livro_<estilo>_pares.pdf, como o álbum aberto
  python scripts/gerar_pdf.py --qualidade full        # resolução e qualidade máximas
  python scripts/gerar_pdf.py --estilo sketch --paginas demo
"""
import argparse
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

LARGURA_CM = 24.0
DPI_PEQUENO = 85
QUALIDADE_PEQUENO = 50


def paginas_ordenadas(cfg, est, alvo=None):
    out = []
    introducao = comum.PAGINAS / "introducao.png"
    incluir_introducao = alvo is None or bool({0, 1} & alvo)
    introducao_inserida = False
    for p in sorted(cfg["paginas"], key=lambda p: p["numero"]):
        numero = p["numero"]
        if alvo is not None and numero not in alvo:
            continue
        if incluir_introducao and not introducao_inserida and numero > 0:
            if introducao.exists():
                out.append(("introducao", introducao))
            else:
                print("aviso: falta paginas/introducao.png (corre compor_introducao.py)")
            introducao_inserida = True
        caminho = comum.caminho_pagina(p["numero"], est)
        if caminho.exists():
            out.append((numero, caminho))
        else:
            print(f"aviso: falta {est}/{caminho.name} (corre compor_paginas.py)")
        if incluir_introducao and not introducao_inserida and numero == 0:
            if introducao.exists():
                out.append(("introducao", introducao))
            else:
                print("aviso: falta paginas/introducao.png (corre compor_introducao.py)")
            introducao_inserida = True
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pares", action="store_true", help="páginas pares à esquerda, ímpares à direita")
    ap.add_argument("--estilo", help="estilo de desenho (por omissão: estilo_ativo do guião)")
    ap.add_argument("--paginas", help="ex.: 1-9 ou demo (capa + páginas 1 a 5)")
    ap.add_argument("--saida", help="caminho do PDF de saída")
    ap.add_argument("--qualidade", choices=("pequeno", "full"), default="pequeno",
                    help="pequeno (<10 MB no livro atual, por omissão) ou full")
    args = ap.parse_args()

    cfg = comum.carregar()
    est = comum.estilo(cfg, args.estilo)
    L, A = cfg["livro"]["largura_px"], cfg["livro"]["altura_px"]
    dpi = L / (LARGURA_CM / 2.54)
    pags = paginas_ordenadas(cfg, est, comum.analisar_paginas(args.paginas))
    if not pags:
        sys.exit(f"Não há páginas compostas no estilo {est}.")
    comum.PDF.mkdir(parents=True, exist_ok=True)

    if not args.pares:
        imagens = [Image.open(c).convert("RGB") for _, c in pags]
    else:
        fundo = "#2b2b2b"
        mapa = dict(pags)
        caminho_introducao = mapa.pop("introducao", None)
        imagens = []
        if 0 in mapa:
            folha = Image.new("RGB", (2 * L, A), fundo)
            folha.paste(Image.open(mapa[0]).convert("RGB"), (L, 0))
            imagens.append(folha)
        if caminho_introducao:
            imagens.append(Image.open(caminho_introducao).convert("RGB"))
        numeros = [n for n, _ in pags if isinstance(n, int) and n > 0]
        ultimo = max(numeros) if numeros else 0
        esquerda = 0
        while esquerda <= ultimo:
            direita = esquerda + 1
            if esquerda not in mapa and direita not in mapa:
                esquerda += 2
                continue
            folha = Image.new("RGB", (2 * L, A), fundo)
            if esquerda in mapa and esquerda > 0:
                folha.paste(Image.open(mapa[esquerda]).convert("RGB"), (0, 0))
            if direita in mapa:
                folha.paste(Image.open(mapa[direita]).convert("RGB"), (L, 0))
            imagens.append(folha)
            esquerda += 2
    resolucao_saida = dpi
    qualidade = 100
    if args.qualidade == "pequeno":
        escala = DPI_PEQUENO / dpi
        imagens = [
            img.resize((round(img.width * escala), round(img.height * escala)), Image.Resampling.LANCZOS)
            for img in imagens
        ]
        resolucao_saida = DPI_PEQUENO
        qualidade = QUALIDADE_PEQUENO
    saida = Path(args.saida or comum.caminho_pdf(est, args.pares))

    imagens[0].save(saida, save_all=True, append_images=imagens[1:], resolution=resolucao_saida,
                    quality=qualidade)
    print(f"PDF criado: {saida} ({len(imagens)} folhas)")


if __name__ == "__main__":
    main()
