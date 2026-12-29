#!/usr/bin/env python3
"""Cria guiao_paginas.md, uma versão de leitura do guião (YAML) para rever ou partilhar."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum  # noqa: E402

NOMES = {"sebastiao": "D. SEBASTIÃO", "ivan": "IVAN", "obs1": "OBSERVADOR 1", "obs2": "OBSERVADOR 2",
         "renegado": "RENEGADO", "capitao": "CAPITÃO", "guarda": "GUARDA", "cardeal": "CARDEAL"}


def main():
    cfg = comum.carregar()
    out = [f"# Guião — {cfg['livro']['titulo']}: {cfg['livro']['subtitulo']}\n",
           "_Gerado automaticamente a partir de `guiao_paginas.yaml`. Edita o YAML, não este ficheiro._\n"]
    total = 0
    for p in cfg["paginas"]:
        n = p["numero"]
        titulo = "Capa" if n == 0 else f"Página {n}"
        out.append(f"\n## {titulo}  ·  ato {p.get('ato')}  ·  {p.get('mundo')}  ·  layout `{p['layout']}`\n")
        if p.get("notas"):
            out.append(f"> {p['notas']}\n")
        if p.get("imagem_de"):
            out.append(f"_Metade direita da página dupla iniciada na página {p['imagem_de']}._\n")
        for q in p.get("quadros") or []:
            total += 1
            pers = ", ".join(q.get("personagens") or []) or "—"
            out.append(f"\n**{q['id'].upper()}** — {q.get('plano', '')} · local: {q.get('local', '—')} · personagens: {pers}\n")
            out.append(f"\n{q.get('visual', '').strip()}\n")
            for t in q.get("textos") or []:
                tipo = t.get("tipo")
                if tipo in ("fala", "pensamento"):
                    quem = NOMES.get(t.get("quem"), t.get("quem", "?"))
                    extra = " (pensamento)" if tipo == "pensamento" else ""
                    estilo = f" [{t['estilo']}]" if t.get("estilo") else ""
                    out.append(f"- **{quem}{extra}{estilo}:** {t['texto']}")
                else:
                    out.append(f"- _{tipo.upper()}:_ {t['texto']}")
            out.append("")
    out.insert(2, f"\n{len(cfg['paginas'])} entradas de página · {total} quadros.\n")
    destino = comum.RAIZ / "guiao_paginas.md"
    destino.write_text("\n".join(out), encoding="utf-8")
    print("criado:", destino)


if __name__ == "__main__":
    main()
