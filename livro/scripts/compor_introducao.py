#!/usr/bin/env python3
"""Compõe a página de diário antes das páginas da banda desenhada."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

FONTE = comum.RAIZ.parent / "extras" / "Tychoselegy-1qlv.ttf"


def quebrar(texto, draw, font, largura):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = f"{atual} {palavra}".strip()
        if draw.textlength(teste, font=font) <= largura or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def compor():
    cfg = comum.carregar()
    intro = cfg["introducao"]
    fundo = (comum.RAIZ / intro["fundo"]).resolve()
    if not fundo.is_file():
        raise FileNotFoundError(f"Falta o fundo da introdução: {fundo}")
    if not FONTE.is_file():
        raise FileNotFoundError(f"Falta o tipo de letra da introdução: {FONTE}")

    largura, altura = cfg["livro"]["largura_px"], cfg["livro"]["altura_px"]
    arte = Image.open(fundo).convert("RGB")
    arte = ImageOps.contain(arte, (largura, altura), method=Image.Resampling.LANCZOS)
    img = Image.new("RGB", (largura, altura), "#2D2118")
    img.paste(arte, ((largura - arte.width) // 2, (altura - arte.height) // 2))
    draw = ImageDraw.Draw(img)
    tinta = "#2D1B13"

    titulo_max = int(largura * 0.40)
    titulo = None
    for tamanho in range(72, 41, -2):
        candidato = ImageFont.truetype(str(FONTE), tamanho)
        if draw.textlength(intro["data"], font=candidato) <= titulo_max:
            titulo = candidato
            break
    if titulo is None:
        raise ValueError("A data da introdução não cabe na área reservada.")
    draw.text((int(largura * 0.17), int(altura * 0.17)), intro["data"], font=titulo, fill=tinta)

    esquerda = int(largura * 0.18)
    topo = int(altura * 0.30)
    max_largura = int(largura * 0.60)
    max_altura = int(altura * 0.42)
    corpo = None
    for tamanho in range(66, 45, -1):
        candidato = ImageFont.truetype(str(FONTE), tamanho)
        blocos = [quebrar(paragrafo, draw, candidato, max_largura) for paragrafo in intro["paragrafos"]]
        entrelinha = int(tamanho * 1.35)
        altura_texto = sum(len(bloco) * entrelinha for bloco in blocos) + (len(blocos) - 1) * int(tamanho * 0.3)
        if altura_texto <= max_altura:
            corpo = candidato, blocos, entrelinha
            break
    if corpo is None:
        raise ValueError("O texto da introdução não cabe na área de escrita.")

    candidato, blocos, entrelinha = corpo
    y = topo
    for bloco in blocos:
        for linha in bloco:
            draw.text((esquerda, y), linha, font=candidato, fill=tinta)
            y += entrelinha
        y += int(candidato.size * 0.3)

    assinatura = ImageFont.truetype(str(FONTE), 88)
    largura_assinatura = draw.textlength(intro["assinatura"], font=assinatura)
    x_assinatura = int(largura * 0.53)
    y_assinatura = int(altura * 0.78)
    if x_assinatura + largura_assinatura > largura * 0.78:
        raise ValueError("A assinatura ultrapassa a área reservada no pergaminho.")
    draw.text((x_assinatura, y_assinatura), intro["assinatura"], font=assinatura, fill=tinta)

    destino = comum.PAGINAS / "introducao.png"
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, quality=95)
    print(f"Introdução composta: {destino}")


if __name__ == "__main__":
    compor()
