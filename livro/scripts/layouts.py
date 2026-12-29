"""Layouts de página: cada layout devolve a lista de formas dos quadros, por ordem de leitura.

Coordenadas normalizadas (0..1) dentro da área útil da página (dentro das margens).
Uma forma é {"tipo": "poligono", "pontos": [(x, y), ...]} ou {"tipo": "circulo", "cx", "cy", "r"}
(no círculo, r é fração da LARGURA da área útil).
"""

G = 0.014  # calha entre quadros, em fração da área útil


def ret(x0, y0, x1, y1):
    return {"tipo": "poligono", "pontos": [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]}


def poli(*pts):
    return {"tipo": "poligono", "pontos": list(pts)}


def circ(cx, cy, r):
    return {"tipo": "circulo", "cx": cx, "cy": cy, "r": r}


def _linhas(alturas):
    total = sum(alturas)
    ys, y = [], 0.0
    for a in alturas:
        h = a / total
        ys.append((y, y + h))
        y += h
    return [(a + (G / 2 if i else 0), b - (G / 2 if i < len(ys) - 1 else 0)) for i, (a, b) in enumerate(ys)]


def _colunas(y0, y1, larguras):
    total = sum(larguras)
    out, x = [], 0.0
    for i, l in enumerate(larguras):
        w = l / total
        a = x + (G / 2 if i else 0)
        b = x + w - (G / 2 if i < len(larguras) - 1 else 0)
        out.append(ret(a, y0, b, y1))
        x += w
    return out


def _grelha(linhas):
    """linhas = [(altura_relativa, [larguras_relativas]), ...]"""
    formas = []
    for (y0, y1), (_, larguras) in zip(_linhas([l[0] for l in linhas]), linhas):
        formas += _colunas(y0, y1, larguras)
    return formas


g = G / 2

LAYOUTS = {
    # 1 quadro
    "splash": lambda: [ret(0, 0, 1, 1)],
    "dupla_esquerda": lambda: [ret(0, 0, 1, 1)],
    "dupla_direita": lambda: [ret(0, 0, 1, 1)],
    # 2 quadros
    "splash_inset": lambda: [ret(0, 0, 1, 1), ret(0.60, 0.72, 0.96, 0.97)],
    "splash_inset_topo": lambda: [ret(0, 0, 1, 1), ret(0.04, 0.03, 0.42, 0.28)],
    "duas_h": lambda: _grelha([(1, [1]), (1, [1])]),
    "duas_h_grande_baixo": lambda: _grelha([(1, [1]), (2.2, [1])]),
    "colunas_1_2": lambda: _grelha([(1, [1, 1.9])]),
    # 3 quadros
    "tres_h": lambda: _grelha([(1, [1]), (1, [1]), (1, [1])]),
    "grande_topo_duas": lambda: _grelha([(1.7, [1]), (1, [1, 1])]),
    "duas_topo_grande": lambda: _grelha([(1, [1, 1]), (1.7, [1])]),
    "vertical_3": lambda: _grelha([(1, [1, 1, 1])]),
    "obliquo_3": lambda: [
        poli((0, 0), (1, 0), (1, 0.27), (0, 0.37)),
        poli((0, 0.37 + G), (1, 0.27 + G), (1, 0.61), (0, 0.71)),
        poli((0, 0.71 + G), (1, 0.61 + G), (1, 1), (0, 1)),
    ],
    "atemporal_circulo": lambda: [
        ret(0, 0, 1, 0.30),
        circ(0.5, 0.585, 0.25),
        ret(0, 0.87, 1, 1),
    ],
    # 4 quadros
    "quatro_tiras": lambda: _grelha([(1, [1])] * 4),
    "alto_esq_tres_dir": lambda: [ret(0, 0, 0.45 - g, 1)] + [
        ret(0.45 + g, a, 1, b) for a, b in _linhas([1, 1, 1])
    ],
    "obliquo_4": lambda: [
        ret(0, 0, 1, 0.28),
        poli((0, 0.28 + G), (0.58, 0.28 + G), (0.42, 0.70), (0, 0.70)),
        poli((0.58 + G, 0.28 + G), (1, 0.28 + G), (1, 0.70), (0.42 + G, 0.70)),
        ret(0, 0.70 + G, 1, 1),
    ],
    "estilhacado_4": lambda: [
        poli((0, 0), (0.60, 0), (0.46, 0.44), (0, 0.34)),
        poli((0.62, 0), (1, 0), (1, 0.50), (0.48, 0.46)),
        poli((0, 0.36), (0.44, 0.46), (0.54, 1), (0, 1)),
        poli((0.47, 0.48), (1, 0.52), (1, 1), (0.56, 1)),
    ],
    "insets_3": lambda: [ret(0, 0, 1, 1), ret(0.04, 0.03, 0.40, 0.27), ret(0.58, 0.73, 0.96, 0.97)],
    # 5 quadros
    "acao_5": lambda: [
        ret(0, 0, 1, 0.27),
        poli((0, 0.27 + G), (0.62, 0.27 + G), (0.46, 0.63), (0, 0.63)),
        poli((0.62 + G, 0.27 + G), (1, 0.27 + G), (1, 0.63), (0.46 + G, 0.63)),
        poli((0, 0.63 + G), (0.38, 0.63 + G), (0.52, 1), (0, 1)),
        poli((0.38 + G, 0.63 + G), (1, 0.63 + G), (1, 1), (0.52 + G, 1)),
    ],
    # 6 quadros
    "grelha_6": lambda: _grelha([(1, [1, 1]), (1, [1, 1]), (1, [1, 1])]),
    "grelha_6_var": lambda: _grelha([(1, [1, 1.9]), (1.2, [1]), (1, [1, 1, 1])]),
    # 7 quadros
    "dialogo_7": lambda: _grelha([(1, [1, 1]), (1, [1, 1, 1]), (1, [1.4, 1])]),
}


def formas(layout, poligonos_custom=None):
    if layout == "custom":
        out = []
        for p in poligonos_custom or []:
            if "circulo" in p:
                cx, cy, r = p["circulo"]
                out.append(circ(cx, cy, r))
            else:
                out.append(poli(*[tuple(pt) for pt in p["pontos"]]))
        return out
    if layout not in LAYOUTS:
        raise ValueError(f"Layout desconhecido: {layout}. Disponíveis: {', '.join(sorted(LAYOUTS))}")
    return LAYOUTS[layout]()


def caixa_px(forma, area):
    """Caixa envolvente (x0, y0, x1, y1) em píxeis. area = (ax, ay, aw, ah)."""
    ax, ay, aw, ah = area
    if forma["tipo"] == "circulo":
        r = forma["r"] * aw
        cx, cy = ax + forma["cx"] * aw, ay + forma["cy"] * ah
        return (cx - r, cy - r, cx + r, cy + r)
    xs = [ax + x * aw for x, _ in forma["pontos"]]
    ys = [ay + y * ah for _, y in forma["pontos"]]
    return (min(xs), min(ys), max(xs), max(ys))


def pontos_px(forma, area):
    ax, ay, aw, ah = area
    return [(ax + x * aw, ay + y * ah) for x, y in forma["pontos"]]


PROPORCOES = {"1:1": 1.0, "4:3": 4 / 3, "3:4": 3 / 4, "16:9": 16 / 9, "9:16": 9 / 16}


def proporcao_mais_proxima(w, h):
    r = w / h
    return min(PROPORCOES, key=lambda k: abs(PROPORCOES[k] - r))
