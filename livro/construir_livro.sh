#!/usr/bin/env bash
# Reconstrói o livro a partir de guiao_paginas.yaml.
#
#   ./construir_livro.sh                              compõe as páginas do estilo ativo e gera os PDFs
#   ./construir_livro.sh --estilos                    lista os estilos disponíveis (* = ativo)
#   ./construir_livro.sh --estilo azulejo             usa outro estilo
#   ./construir_livro.sh --demo                       só a capa e as páginas 1 a 5
#   ./construir_livro.sh --todos --demo               demos de todos os estilos, para comparar
#   ./construir_livro.sh --imagens openai             gera antes os quadros em falta (OPENAI_API_KEY)
#   ./construir_livro.sh --imagens gemini             idem com o Gemini (GEMINI_API_KEY)
#   ./construir_livro.sh --paginas 10-12              só essas páginas
#   ./construir_livro.sh --qualidade full             PDFs em resolução máxima
set -euo pipefail
cd "$(dirname "$0")"

FORNECEDOR=""
PAGINAS=""
ESTILO=""
QUALIDADE="pequeno"
TODOS=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --imagens) FORNECEDOR="$2"; shift 2 ;;
    --paginas) PAGINAS="$2"; shift 2 ;;
    --qualidade) QUALIDADE="$2"; shift 2 ;;
    --demo) PAGINAS="demo"; shift ;;
    --estilo) ESTILO="$2"; shift 2 ;;
    --todos) TODOS=1; shift ;;
    --estilos) LISTAR=1; shift ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "Opção desconhecida: $1" >&2; exit 1 ;;
  esac
done

if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
  .venv/bin/pip install -q pillow pyyaml
fi
PY=.venv/bin/python

if [[ -n "${LISTAR:-}" ]]; then
  $PY scripts/gerar_imagens.py --listar-estilos
  exit 0
fi

if [[ -n "$FORNECEDOR" ]]; then
  case "$FORNECEDOR" in
    openai) .venv/bin/pip install -q openai ;;
    gemini) .venv/bin/pip install -q google-genai ;;
  esac
fi

construir() {
  local est="$1"
  local args=(--estilo "$est")
  [[ -n "$PAGINAS" ]] && args+=(--paginas "$PAGINAS")
  if [[ -n "$FORNECEDOR" ]]; then
    $PY scripts/gerar_imagens.py --fornecedor "$FORNECEDOR" "${args[@]}"
  fi
  $PY scripts/compor_introducao.py
  $PY scripts/compor_paginas.py "${args[@]}"
  $PY scripts/gerar_pdf.py --qualidade "$QUALIDADE" "${args[@]}"
  $PY scripts/gerar_pdf.py --pares --qualidade "$QUALIDADE" "${args[@]}"
}

if [[ $TODOS -eq 1 ]]; then
  for est in $($PY -c "import yaml; print(' '.join(yaml.safe_load(open('guiao_paginas.yaml'))['estilos']))"); do
    construir "$est"
  done
else
  construir "${ESTILO:-$($PY -c "import yaml; print(yaml.safe_load(open('guiao_paginas.yaml'))['estilo_ativo'])")}"
fi
echo "Pronto: PDFs em pdf/"
