"""Funções partilhadas: leitura do guião, estilos, caminhos e construção dos prompts."""
from pathlib import Path

import yaml

import layouts

RAIZ = Path(__file__).resolve().parent.parent
GUIAO = RAIZ / "guiao_paginas.yaml"
PAINEIS = RAIZ / "paineis"
PAGINAS = RAIZ / "paginas"
PDF = RAIZ / "pdf"
MODELO_IMAGENS_PADRAO = "gpt-image-2.6-flare"
MODELO_IMAGENS_ANTERIOR = "gpt-image-1"
DEMO = "0-5"


def carregar(guiao=GUIAO):
    with open(guiao, encoding="utf-8") as f:
        return yaml.safe_load(f)


def estilo(cfg, nome=None):
    """Nome do estilo a usar (o pedido ou o estilo_ativo do guião), validado."""
    nome = nome or cfg.get("estilo_ativo")
    if nome not in cfg["estilos"]:
        raise SystemExit(f"Estilo desconhecido: {nome}. Disponíveis: {', '.join(cfg['estilos'])}")
    return nome


def listar_estilos(cfg):
    ativo = cfg.get("estilo_ativo")
    for nome, e in cfg["estilos"].items():
        marca = "*" if nome == ativo else " "
        print(f" {marca} {nome:<20} {e.get('nome', '')}")


def nome_pagina(numero):
    return "capa" if numero == 0 else f"p{numero:03d}"


def pasta_paineis(est, modelo):
    if not modelo or Path(modelo).name != modelo or modelo in {".", ".."}:
        raise ValueError(f"ID de modelo inválido para pasta de painéis: {modelo!r}")
    return PAINEIS / modelo / est


def pasta_paginas(est):
    return PAGINAS / est


def caminho_painel(numero, qid, est, modelo=None):
    nome = f"{nome_pagina(numero)}_{qid}.png"
    if modelo:
        return pasta_paineis(est, modelo) / nome

    modelos = [MODELO_IMAGENS_PADRAO, MODELO_IMAGENS_ANTERIOR]
    if PAINEIS.exists():
        modelos.extend(
            pasta.name
            for pasta in sorted(PAINEIS.iterdir())
            if pasta.is_dir() and pasta.name not in modelos and (pasta / est).is_dir()
        )
    for pasta_modelo in modelos:
        caminho = PAINEIS / pasta_modelo / est / nome
        if caminho.exists():
            return caminho

    legado = PAINEIS / est / nome
    if legado.exists():
        return legado
    return pasta_paineis(est, MODELO_IMAGENS_PADRAO) / nome


def caminho_pagina(numero, est):
    return pasta_paginas(est) / f"{nome_pagina(numero)}.png"


def caminho_pdf(est, pares=False):
    return PDF / f"livro_{est}{'_pares' if pares else ''}.pdf"


def area_util(cfg, sangria=False, dupla=False):
    L, A, m = cfg["livro"]["largura_px"], cfg["livro"]["altura_px"], cfg["livro"]["margem_px"]
    if dupla:
        return (0, 0, 2 * L, A)
    if sangria:
        return (0, 0, L, A)
    return (m, m, L - 2 * m, A - 2 * m)


def proporcao_quadro(cfg, pagina, forma):
    dupla = pagina.get("layout") == "dupla_esquerda"
    area = area_util(cfg, pagina.get("sangria"), dupla)
    if dupla:
        return layouts.proporcao_mais_proxima(area[2], area[3])
    x0, y0, x1, y1 = layouts.caixa_px(forma, area)
    return layouts.proporcao_mais_proxima(x1 - x0, y1 - y0)


def _ref(caminho):
    return str((RAIZ / caminho).resolve()) if caminho else None


def _personagem(cfg, chave):
    nome, _, variante = chave.partition(":")
    p = cfg["personagens"].get(nome)
    if p is None:
        raise KeyError(f"Personagem desconhecida no guião: {nome}")
    desc = p["descricao"].strip()
    if variante:
        v = (p.get("variantes") or {}).get(variante)
        if v is None:
            raise KeyError(f"Variante desconhecida: {chave}")
        desc += f" ({v})"
    return desc, _ref(p.get("referencia"))


REGISTOS = ("simples", "normal", "chave")


def registo(pagina, quadro):
    """Intensidade do desenho: o guião manda; por omissão, quadro único na página = chave."""
    r = quadro.get("registo")
    if r is None:
        r = "chave" if len(pagina.get("quadros") or []) == 1 else "normal"
    if r not in REGISTOS:
        raise ValueError(f"Página {pagina['numero']}: registo '{r}' inválido (usa {', '.join(REGISTOS)}).")
    return r


def prompt_quadro(cfg, pagina, quadro, est):
    """Devolve (prompt, referências). A primeira referência é a imagem-modelo do estilo."""
    e = cfg["estilos"][est]
    reg = registo(pagina, quadro)
    reg_estilo = (e.get("registos") or {}).get(reg) or {}
    partes = [f"Comic book panel. Camera and shot: {quadro.get('plano', 'medium shot')}."]
    vizinhos = [q.get("plano") for q in pagina.get("quadros") or [] if q is not quadro and q.get("plano")]
    if vizinhos:
        partes.append("Other panels on this page use: " + "; ".join(vizinhos) +
                      ". Make this panel's angle, framing and pose clearly different from them.")
    partes.append(f"Scene (Portuguese description): {quadro['visual'].strip()}")
    if quadro.get("encenacao"):
        partes.append(f"Staging (pose, camera and composition): {quadro['encenacao'].strip()}")
    nota_estilo = (quadro.get("estilos") or {}).get(est)
    if nota_estilo:
        partes.append(f"Visual idea for this style: {nota_estilo.strip()}")
    refs = []
    estilo_ref = _ref(reg_estilo.get("referencia") or e.get("referencia"))
    if estilo_ref and Path(estilo_ref).exists():
        refs.append(estilo_ref)
    descs = []
    for chave in quadro.get("personagens") or []:
        d, r = _personagem(cfg, chave)
        descs.append(d)
        if r and r not in refs:
            refs.append(r)
    if descs:
        partes.append("Characters (keep their design consistent): " + "; ".join(descs) + ".")
    local = quadro.get("local")
    if local:
        partes.append(f"Location: {cfg['locais'][local]}.")
    nome_mundo = pagina.get("mundo", "historico")
    mundo = cfg["mundos"][nome_mundo]
    if e.get("paleta"):
        cor = e["paleta"].strip()
        extra = (e.get("paleta_mundos") or {}).get(nome_mundo)
        if extra:
            cor += " " + extra.strip()
        partes.append(f"Colour: {cor} Mood and light only: {mundo}")
    else:
        partes.append(f"Mood and palette: {mundo}")
    partes.append(f"Drawing style: {e['prompt'].strip()}")
    partes.append(f"Level of finish: {cfg['registos'][reg].strip()}")
    if reg_estilo.get("prompt"):
        partes.append(f"In this style that means: {reg_estilo['prompt'].strip()}")
    partes.append(cfg["direcao"].strip())
    if len(refs) > 1 and estilo_ref in refs:
        partes.append("The first reference image defines the drawing style to follow; the other reference "
                      "images define only character design (face, costume, proportions), redraw them in that style.")
    return " ".join(partes), refs


def quadros_com_formas(cfg, pagina):
    """Lista de (quadro, forma) por ordem de leitura."""
    quadros = pagina.get("quadros") or []
    formas = layouts.formas(pagina["layout"], pagina.get("poligonos"))
    if pagina["layout"] == "dupla_direita":
        return []
    if len(formas) != len(quadros):
        raise ValueError(
            f"Página {pagina['numero']}: o layout '{pagina['layout']}' tem {len(formas)} quadros "
            f"mas o guião tem {len(quadros)}."
        )
    return list(zip(quadros, formas))


def tarefas(cfg, est, paginas=None, modelo=None):
    """Todas as imagens a gerar: dicionários com prompt, proporção, referências e destino."""
    out = []
    for pag in cfg["paginas"]:
        if paginas is not None and pag["numero"] not in paginas:
            continue
        for quadro, forma in quadros_com_formas(cfg, pag):
            prompt, refs = prompt_quadro(cfg, pag, quadro, est)
            out.append({
                "estilo": est,
                "pagina": pag["numero"],
                "quadro": quadro["id"],
                "proporcao": proporcao_quadro(cfg, pag, forma),
                "prompt": prompt,
                "referencias": refs,
                "destino": str(caminho_painel(pag["numero"], quadro["id"], est, modelo)),
            })
    return out


def analisar_paginas(texto):
    """'1-5,9,12' -> {1,2,3,4,5,9,12}; 'demo' -> capa + páginas 1 a 5."""
    if not texto:
        return None
    if texto == "demo":
        texto = DEMO
    out = set()
    for parte in texto.split(","):
        parte = parte.strip()
        if "-" in parte:
            a, b = parte.split("-")
            out.update(range(int(a), int(b) + 1))
        elif parte:
            out.add(int(parte))
    return out
