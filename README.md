# D. Sebastião: O Cavaleiro do Tempo

Banda desenhada em vários volumes sobre D. Sebastião, arrancado de Alcácer-Quibir por uma fenda no tempo. O Livro I está escrito página a página e é produzido por scripts que geram os quadros com IA, compõem as páginas e criam PDFs, em 10 estilos de desenho à escolha.

## Começar

```bash
cd livro
./construir_livro.sh --estilos              # ver os estilos disponíveis
./construir_livro.sh --todos --demo         # PDFs de demo de todos os estilos em livro/pdf/
./construir_livro.sh --estilo azulejo       # livro num estilo (só compõe os quadros que existem)
./construir_livro.sh --estilo azulejo --imagens openai   # gera antes os quadros em falta
```

Os detalhes de uso (refazer quadros, editar o guião, layouts) estão em `livro/LEIA-ME.md`.

## Pastas e ficheiros

| Caminho | Para que serve |
| --- | --- |
| `project_bible_d_sebasti_o_e_a_espada_de_s_o_jorge.md` | Bíblia do projeto: mundo, personagens, enredo dos volumes |
| `documento_mestre_d_sebastiao.md` | Documento mestre da história e do Livro I |
| `guia_visual.md` | *Art bible*: paletas, linguagem de câmara, fichas de personagens, locais e objetos; **Parte 8 = regras globais de encenação** (poses, planos, carisma, registos) |
| `dump.md` | Notas de trabalho soltas |
| `referencias_visuais/` | Fichas de personagem e objeto (`personagem_*.png`, `ref_*.png`), enviadas ao gerador para manter a coerência |
| `referencias_visuais/estilos/` | Uma imagem-modelo por estilo, mais `GUIA_ESTILOS.md` com a ficha de cada estilo para quem desenha |
| `referencias_visuais/estilos/azulejos/` | Painéis de azulejo portugueses reais usados como referência do estilo `azulejo` |
| `Gemini_Generated_Image_*.jpeg` | Imagem de inspiração do estilo `epico_colorido` |
| `livro/` | O livro em si: guião, scripts, quadros, páginas e PDFs (ver `livro/LEIA-ME.md`) |

## Os estilos

`realismo_historico` (o livro completo), `sketch`, `sin_city`, `cavia`, `steampunk`, `noir_medieval`, `juvenil`, `epico_colorido`, `azulejo` e `aguarela`. Os nove últimos têm por agora uma demo (capa e páginas 1 a 5) para comparação. Para adotar um, muda `estilo_ativo` em `livro/guiao_paginas.yaml` e gera os quadros que faltam.

## Regras de trabalho

- O guião `livro/guiao_paginas.yaml` é a fonte de verdade; os PDFs reconstroem-se sempre a partir dele.
- Todos os estilos seguem as mesmas regras de encenação (`guia_visual.md`, Parte 8), também guardadas como regra do Cursor em `../.cursor/rules/bd-direcao-visual.mdc`.
