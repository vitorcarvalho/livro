#!/usr/bin/env python3
"""Compõe as páginas finais: imagens dos quadros + formas + calhas + balões e legendas.

Exemplos:
  python scripts/compor_paginas.py                          # todas as páginas, estilo ativo
  python scripts/compor_paginas.py --paginas 1-9
  python scripts/compor_paginas.py --estilo sketch --paginas demo

Quadros sem imagem em paineis/<modelo>/<estilo>/ aparecem como marcadores cinzentos com a descrição,
para poderes rever a planificação antes de gerar as imagens.
Para trocar as fontes, põe ficheiros .ttf em livro/fontes/ com os nomes
fala.ttf, legenda.ttf, local.ttf, sfx.ttf, titulo.ttf.
"""
import argparse
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402
import layouts  # noqa: E402

# ------------------------------------------------------------------ aparência por mundo
MUNDOS = {
    "historico": {"fundo": "#F4EFE6", "contorno": "#111111", "largura": 6, "sfx": ("#F2C14E", "#1a1208"), "num": "#555"},
    "sombrio": {"fundo": "#0E0F14", "contorno": "#3A3F47", "largura": 5, "sfx": ("#D9ECF5", "#0E0F14"), "num": "#6B6F76"},
    "atemporal": {"fundo": "#0B1630", "contorno": "#C7CED8", "largura": 3, "sfx": ("#A9D8FF", "#0B1630"), "num": "#C7CED8"},
    "sagrado": {"fundo": "#14110C", "contorno": "#E3B54A", "largura": 4, "sfx": ("#FFF4D6", "#5a420c"), "num": "#E3B54A"},
    "nevoeiro": {"fundo": "#EDE6D6", "contorno": None, "largura": 0, "sfx": ("#ffffff", "#8a8170"), "num": "#8a8170"},
}

# ------------------------------------------------------------------ fontes
CANDIDATAS = {
    "fala": ["fala.ttf", "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf",
             "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "DejaVuSansCondensed-Bold.ttf", "arialbd.ttf"],
    "legenda": ["legenda.ttf", "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
                "DejaVuSerif-Italic.ttf", "georgiai.ttf"],
    "local": ["local.ttf", "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf",
              "DejaVuSansCondensed-Bold.ttf", "arialbd.ttf"],
    "sfx": ["sfx.ttf", "/System/Library/Fonts/Supplemental/Impact.ttf", "impact.ttf", "DejaVuSans-Bold.ttf"],
    "titulo": ["titulo.ttf", "/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "DejaVuSerif-Bold.ttf", "georgiab.ttf"],
}
_cache = {}


def fonte(tipo, tamanho):
    chave = (tipo, tamanho)
    if chave in _cache:
        return _cache[chave]
    for c in CANDIDATAS[tipo]:
        p = comum.RAIZ / "fontes" / c if not c.startswith("/") else Path(c)
        for caminho in (p, Path(c)):
            try:
                f = ImageFont.truetype(str(caminho), tamanho)
                _cache[chave] = f
                return f
            except OSError:
                continue
    f = ImageFont.load_default()
    _cache[chave] = f
    return f


# ------------------------------------------------------------------ texto
def quebrar(texto, f, largura_max):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if f.getlength(teste) <= largura_max or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def medir(linhas, f, entrelinha=1.18):
    asc, desc = f.getmetrics()
    h_linha = int((asc + desc) * entrelinha)
    largura = max((f.getlength(l) for l in linhas), default=0)
    return int(largura), h_linha * len(linhas), h_linha


def escrever(draw, linhas, f, cx, y0, h_linha, cor, centrar=True, x0=None):
    for i, l in enumerate(linhas):
        w = f.getlength(l)
        x = cx - w / 2 if centrar else x0
        draw.text((x, y0 + i * h_linha), l, font=f, fill=cor)


# ------------------------------------------------------------------ balões
def _elipse_pts(cx, cy, rx, ry, n=72, amp=0.0, picos=0, jitter=0.0, semente=0):
    rnd = random.Random(semente)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1.0
        if picos:
            k += amp if (i % max(1, n // picos)) == 0 else 0
        if jitter:
            k += rnd.uniform(-jitter, jitter)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def _cauda(cx, cy, rx, ry, alvo, base):
    ax, ay = alvo
    ang = math.atan2(ay - cy, ax - cx)
    perp = ang + math.pi / 2
    bx, by = cx + rx * 0.55 * math.cos(ang), cy + ry * 0.55 * math.sin(ang)
    return [(bx + base * math.cos(perp), by + base * math.sin(perp)),
            (bx - base * math.cos(perp), by - base * math.sin(perp)), (ax, ay)]


def balao(draw, caixa_texto, estilo, alvo, escala, semente):
    """Desenha o balão à volta de caixa_texto (x0,y0,x1,y1). Devolve a cor do texto."""
    x0, y0, x1, y1 = caixa_texto
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx = (x1 - x0) / 2 * 1.22 + 22 * escala
    ry = (y1 - y0) / 2 * 1.38 + 18 * escala
    lw = max(2, int(4 * escala))
    tema = {
        "normal": ("#FFFFFF", "#111111", "#111111"),
        "grito": ("#FFFFFF", "#111111", "#111111"),
        "gelo": ("#EEF7FB", "#7FB8D6", "#0E0F14"),
        "sussurro": ("#FFFFFF", "#555555", "#333333"),
        "observador": ("#0B1630", None, "#C7CED8"),
        "renegado": ("#D4D4D4", "#5A5A5A", "#3A3A3A"),
        "pensamento": ("#FFFFFF", "#111111", "#111111"),
    }[estilo]
    fundo, linha, cor_texto = tema

    if estilo == "grito":
        pts = _elipse_pts(cx, cy, rx * 1.08, ry * 1.12, n=48, amp=0.16, picos=24, semente=semente)
    elif estilo == "gelo":
        pts = _elipse_pts(cx, cy, rx, ry, n=60, amp=0.07, picos=30, semente=semente)
    elif estilo == "renegado":
        pts = _elipse_pts(cx, cy, rx, ry, n=90, jitter=0.035, semente=semente)
    else:
        pts = _elipse_pts(cx, cy, rx, ry)

    if alvo is not None:
        dx, dy = alvo[0] - cx, alvo[1] - cy
        dist = math.hypot(dx, dy) or 1
        maximo = math.hypot(rx * dx / dist, ry * dy / dist) + 110 * escala
        if dist > maximo:
            alvo = (cx + dx / dist * maximo, cy + dy / dist * maximo)
    cauda = None
    if alvo is not None and estilo != "pensamento":
        cauda = _cauda(cx, cy, rx, ry, alvo, base=max(10, min(rx, ry) * 0.28))

    if estilo == "pensamento":
        if linha:
            for i in range(16):
                a = 2 * math.pi * i / 16
                bx, by = cx + rx * math.cos(a), cy + ry * math.sin(a)
                r = min(rx, ry) * 0.32
                draw.ellipse((bx - r - lw, by - r - lw, bx + r + lw, by + r + lw), fill=linha)
        for i in range(16):
            a = 2 * math.pi * i / 16
            bx, by = cx + rx * math.cos(a), cy + ry * math.sin(a)
            r = min(rx, ry) * 0.32
            draw.ellipse((bx - r, by - r, bx + r, by + r), fill=fundo)
        draw.polygon(pts, fill=fundo)
        if alvo is not None:
            ax, ay = alvo
            for t, r in ((0.55, 0.13), (0.8, 0.08)):
                px, py = cx + (ax - cx) * t, (cy + ry) + (ay - cy - ry) * t
                rr = min(rx, ry) * r
                draw.ellipse((px - rr - lw, py - rr - lw, px + rr + lw, py + rr + lw), fill=linha)
                draw.ellipse((px - rr, py - rr, px + rr, py + rr), fill=fundo)
        return cor_texto

    if linha and estilo != "sussurro":
        draw.polygon(pts, fill=linha, outline=linha, width=lw * 2)
        if cauda:
            draw.polygon(cauda, fill=linha, outline=linha, width=lw * 2)
        dentro = [(cx + (x - cx) * (1 - lw / rx), cy + (y - cy) * (1 - lw / ry)) for x, y in pts]
        if cauda:
            draw.polygon(cauda, fill=fundo)
        draw.polygon(dentro, fill=fundo)
    else:
        if cauda:
            draw.polygon(cauda, fill=fundo)
        draw.polygon(pts, fill=fundo)
        if estilo == "sussurro":
            for i in range(0, len(pts), 2):
                draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=linha, width=lw)
        if estilo == "observador":
            draw.polygon(pts, outline="#C7CED8", width=max(1, lw // 2))
    return cor_texto


# ------------------------------------------------------------------ colocação
POSICOES = ["topo-esq", "topo-centro", "topo-dir", "centro-esq", "centro", "centro-dir",
            "baixo-esq", "baixo-centro", "baixo-dir"]


class Colocador:
    """Empilha elementos por posição dentro de uma caixa, evitando sobreposições simples."""

    def __init__(self, caixa, pad):
        self.x0, self.y0, self.x1, self.y1 = caixa
        self.pad = pad
        self.cursor = {}

    def colocar(self, pos, w, h):
        v, _, hz = pos.partition("-")
        hz = hz or "centro"
        if pos == "centro":
            v, hz = "centro", "centro"
        if hz == "esq":
            x = self.x0 + self.pad
        elif hz == "dir":
            x = self.x1 - self.pad - w
        else:
            x = (self.x0 + self.x1) / 2 - w / 2
        chave = (v, hz)
        desl = self.cursor.get(chave, 0)
        if v == "topo":
            y = self.y0 + self.pad + desl
        elif v == "baixo":
            y = self.y1 - self.pad - h - desl
        else:
            y = (self.y0 + self.y1) / 2 - h / 2 + desl
        self.cursor[chave] = desl + h + self.pad * 0.6
        x = max(self.x0 + 4, min(x, self.x1 - w - 4))
        y = max(self.y0 + 4, min(y, self.y1 - h - 4))
        return x, y


def legendar(pagina_img, caixa, forma, textos, mundo, escala, semente_base):
    draw = ImageDraw.Draw(pagina_img)
    x0, y0, x1, y1 = caixa
    pw, ph = x1 - x0, y1 - y0
    if forma["tipo"] == "circulo":
        enc = 0.16
    elif len(forma.get("pontos", [])) == 4 and len({p[0] for p in forma["pontos"]}) == 2:
        enc = 0.0
    else:
        enc = 0.07
    caixa_util = (x0 + pw * enc, y0 + ph * enc, x1 - pw * enc, y1 - ph * enc)
    col = Colocador(caixa_util, pad=max(14, int(22 * escala)))
    n_fala = 0
    for i, t in enumerate(textos or []):
        tipo = t.get("tipo", "fala")
        texto = str(t.get("texto", ""))
        semente = semente_base * 100 + i

        if tipo in ("fala", "pensamento"):
            estilo = t.get("estilo")
            if not estilo:
                quem = t.get("quem", "")
                estilo = {"obs1": "observador", "obs2": "observador", "renegado": "renegado"}.get(quem, "normal")
            if tipo == "pensamento":
                estilo = "pensamento"
            f = fonte("fala", int(31 * escala))
            if estilo == "sussurro":
                f = fonte("fala", int(27 * escala))
            larg_max = max(250 * escala, min(0.38 * pw, 600 * escala))
            linhas = quebrar(texto.upper(), f, larg_max)
            w, h, hl = medir(linhas, f)
            margem_x, margem_y = w * 0.24 + 30 * escala, h * 0.42 + 26 * escala
            pos = t.get("pos") or ("topo-esq" if n_fala % 2 == 0 else "topo-dir")
            if tipo == "pensamento" and not t.get("pos"):
                pos = "topo-dir"
            n_fala += 1
            bx, by = col.colocar(pos, w + 2 * margem_x, h + 2 * margem_y)
            tx0, ty0 = bx + margem_x, by + margem_y
            alvo = None
            if t.get("cauda"):
                alvo = (x0 + t["cauda"][0] * pw, y0 + t["cauda"][1] * ph)
            elif "baixo" in pos:
                alvo = (tx0 + w / 2, max(y0 + 10, ty0 - margem_y - ph * 0.09))
            else:
                desvio = pw * 0.04 if "dir" in pos else -pw * 0.04
                alvo = (tx0 + w / 2 + desvio, min(y1 - 10, ty0 + h + margem_y + ph * 0.09))
            cor = balao(draw, (tx0, ty0, tx0 + w, ty0 + h), estilo, alvo, escala, semente)
            escrever(draw, linhas, f, tx0 + w / 2, ty0, hl, cor)

        elif tipo in ("legenda", "local"):
            if tipo == "local":
                f = fonte("local", int(30 * escala))
                fundo, cor, borda = "#0E0F14", "#FFFFFF", None
                texto_l = texto.upper()
            else:
                f = fonte("legenda", int(30 * escala))
                if t.get("estilo") == "observador":
                    fundo, cor, borda = "#0B1630", "#C7CED8", "#C7CED8"
                else:
                    fundo, cor, borda = "#E8DCC0", "#1a1208", "#1a1208"
                texto_l = texto
            larg_max = max(320 * escala, min(0.58 * pw, 900 * escala))
            linhas = quebrar(texto_l, f, larg_max)
            w, h, hl = medir(linhas, f)
            pad = int(18 * escala)
            pos = t.get("pos") or "topo-esq"
            bx, by = col.colocar(pos, w + 2 * pad, h + 2 * pad)
            draw.rectangle((bx, by, bx + w + 2 * pad, by + h + 2 * pad), fill=fundo,
                           outline=borda, width=max(2, int(3 * escala)) if borda else 0)
            escrever(draw, linhas, f, 0, by + pad, hl, cor, centrar=False, x0=bx + pad)

        elif tipo == "sfx":
            tam = int(t.get("tamanho", 104) * escala)
            f = fonte("sfx", tam)
            cor, borda = MUNDOS[mundo]["sfx"]
            camada = Image.new("RGBA", (int(f.getlength(texto) + tam), int(tam * 1.6)), (0, 0, 0, 0))
            dc = ImageDraw.Draw(camada)
            dc.text((tam / 2, tam * 0.2), texto, font=f, fill=cor, stroke_width=max(3, int(tam * 0.07)), stroke_fill=borda)
            camada = camada.rotate(t.get("rotacao", 7), expand=True, resample=Image.BICUBIC)
            pos = t.get("pos") or "topo-centro"
            sx, sy = col.colocar(pos, camada.width, camada.height)
            pagina_img.paste(camada, (int(sx), int(sy)), camada)

        elif tipo in ("titulo", "subtitulo"):
            tam = int((150 if tipo == "titulo" else 60) * escala)
            f = fonte("titulo", tam)
            linhas = quebrar(texto, f, pw * 0.9)
            w, h, hl = medir(linhas, f, entrelinha=1.05)
            pos = t.get("pos") or "topo-centro"
            bx, by = col.colocar(pos, w, h)
            for j, l in enumerate(linhas):
                lw_ = f.getlength(l)
                draw.text((bx + (w - lw_) / 2, by + j * hl), l, font=f, fill="#F4EFE6",
                          stroke_width=max(3, int(tam * 0.05)), stroke_fill="#0E0F14")


# ------------------------------------------------------------------ imagens
def imagem_quadro(numero, quadro, tamanho, est):
    caminho = comum.caminho_painel(numero, quadro["id"], est)
    w, h = int(tamanho[0]), int(tamanho[1])
    if caminho.exists():
        img = Image.open(caminho).convert("RGB")
        foco = quadro.get("foco") or [0.5, 0.5]
        return ImageOps.fit(img, (w, h), method=Image.LANCZOS, centering=tuple(foco))
    img = Image.new("RGB", (w, h), "#8f8f8f")
    d = ImageDraw.Draw(img)
    f = fonte("local", max(18, int(w / 26)))
    linhas = [f"{comum.nome_pagina(numero)}_{quadro['id']}  [imagem em falta]"] + \
        quebrar(quadro.get("visual", "").strip(), f, w * 0.88)[:10]
    for i, l in enumerate(linhas):
        d.text((w * 0.06, h * 0.06 + i * f.size * 1.3), l, font=f, fill="#222")
    return img


def mascara(forma, caixa, tamanho_pagina):
    m = Image.new("L", tamanho_pagina, 0)
    d = ImageDraw.Draw(m)
    if forma["tipo"] == "circulo":
        d.ellipse(caixa, fill=255)
    else:
        d.polygon(forma["_px"], fill=255)
    return m


def desenhar_contorno(draw, forma, caixa, cor, largura):
    if not cor or largura <= 0:
        return
    if forma["tipo"] == "circulo":
        draw.ellipse(caixa, outline=cor, width=largura)
    else:
        draw.polygon(forma["_px"], outline=cor, width=largura)


def compor(cfg, pagina, escala, est):
    L, A = cfg["livro"]["largura_px"], cfg["livro"]["altura_px"]
    mundo = pagina.get("mundo", "historico")
    tema = MUNDOS[mundo]
    dupla = pagina["layout"] == "dupla_esquerda"
    tamanho = (2 * L if dupla else L, A)
    img = Image.new("RGB", tamanho, tema["fundo"])
    draw = ImageDraw.Draw(img)
    area = comum.area_util(cfg, pagina.get("sangria"), dupla)
    pares = comum.quadros_com_formas(cfg, pagina)
    for idx, (quadro, forma) in enumerate(pares):
        caixa = layouts.caixa_px(forma, area)
        if forma["tipo"] == "poligono":
            forma["_px"] = layouts.pontos_px(forma, area)
        e_inset = idx > 0 and pagina["layout"] in ("splash_inset", "splash_inset_topo", "insets_3")
        if e_inset:
            borda = int(14 * escala)
            draw.rectangle((caixa[0] - borda, caixa[1] - borda, caixa[2] + borda, caixa[3] + borda), fill=tema["fundo"])
        w, h = caixa[2] - caixa[0], caixa[3] - caixa[1]
        arte = imagem_quadro(pagina["numero"], quadro, (w, h), est)
        tela = Image.new("RGB", tamanho)
        tela.paste(arte, (int(caixa[0]), int(caixa[1])))
        img.paste(tela, (0, 0), mascara(forma, caixa, tamanho))
        sem = quadro.get("sem_contorno") or (pagina.get("sangria") and not e_inset) or mundo == "nevoeiro"
        if not sem or e_inset:
            desenhar_contorno(draw, forma, caixa, tema["contorno"] or "#111111", int(tema["largura"] * escala) or 3)
        legendar(img, caixa, forma, quadro.get("textos"), mundo, escala, pagina["numero"] * 10 + idx)
    if dupla:
        return [img.crop((0, 0, L, A)), img.crop((L, 0, 2 * L, A))]
    if not pagina.get("sangria") and pagina["numero"] > 0:
        f = fonte("local", int(26 * escala))
        n = str(pagina["numero"])
        draw.text((L / 2 - f.getlength(n) / 2, A - cfg["livro"]["margem_px"] * 0.7), n, font=f, fill=tema["num"])
    return [img]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--paginas", help="ex.: 1-9,20 ou demo (capa + páginas 1 a 5)")
    ap.add_argument("--estilo", help="estilo de desenho (por omissão: estilo_ativo do guião)")
    args = ap.parse_args()
    cfg = comum.carregar()
    est = comum.estilo(cfg, args.estilo)
    escala = cfg["livro"]["largura_px"] / 2000
    alvo = comum.analisar_paginas(args.paginas)
    comum.pasta_paginas(est).mkdir(parents=True, exist_ok=True)
    por_numero = {p["numero"]: p for p in cfg["paginas"]}
    print(f"Estilo: {est}")
    for pagina in cfg["paginas"]:
        n = pagina["numero"]
        if pagina["layout"] == "dupla_direita":
            continue
        if alvo is not None and n not in alvo and not (pagina.get("dupla_com") in (alvo or set())):
            continue
        imagens = compor(cfg, pagina, escala, est)
        imagens[0].save(comum.caminho_pagina(n, est))
        if len(imagens) == 2:
            par = pagina.get("dupla_com", n + 1)
            if par not in por_numero:
                raise ValueError(f"Página {n}: falta a página {par} (dupla_direita) no guião.")
            imagens[1].save(comum.caminho_pagina(par, est))
        print("composta:", comum.nome_pagina(n))


if __name__ == "__main__":
    main()
