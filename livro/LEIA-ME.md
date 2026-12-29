# D. Sebastião: O Cavaleiro do Tempo, Livro I

Tudo o que define o livro está em `guiao_paginas.yaml`. Os scripts leem esse ficheiro e produzem os quadros, as páginas com texto e os PDFs, num dos 10 estilos de desenho disponíveis.

## Pastas

| Pasta / ficheiro | Conteúdo |
| --- | --- |
| `guiao_paginas.yaml` | Guião editável: estilos, regras de encenação (`direcao`), registos, mundos, personagens, locais e as 65 páginas com os seus quadros |
| `paineis/<modelo>/<estilo>/` | Uma imagem por quadro e modelo, sem texto (`p012_q3.png`, `capa_q1.png`) |
| `paginas/<estilo>/` | Páginas compostas com grelha, balões e legendas |
| `introducao/pergaminho_fundo.png` | Fundo ilustrado da entrada de diário; texto exato é composto localmente |
| `paginas/introducao.png` | Página vertical de introdução, incluída após a capa e antes da página 1 |
| `pdf/livro_<estilo>.pdf` | Livro página a página |
| `pdf/livro_<estilo>_pares.pdf` | Páginas lado a lado, como num livro aberto |
| `prompts/<estilo>.md` / `.jsonl` | Prompts exportados de cada quadro |
| `arquivo/v1/` | A primeira versão completa do livro, guardada para comparação |

## Estilos

```bash
./construir_livro.sh --estilos                 # lista os estilos (* = ativo)
./construir_livro.sh --estilo azulejo --demo   # compõe e gera o PDF da demo (capa + páginas 1 a 5)
./construir_livro.sh --todos --demo            # demos de todos os estilos, para comparar
```

O estilo por omissão é `estilo_ativo` no guião. A ficha de cada estilo, escrita para quem desenha, está em `../referencias_visuais/estilos/GUIA_ESTILOS.md`. Neste momento só `realismo_historico` tem o livro completo; os outros têm a demo.

## Reconstruir

```bash
./construir_livro.sh                                  # compõe páginas + PDFs a partir dos quadros existentes
./construir_livro.sh --estilo sketch --imagens openai # gera antes os quadros que faltam nesse estilo
./construir_livro.sh --paginas 10-12                  # recompõe só essas páginas
./construir_livro.sh --qualidade full                 # PDFs em resolução máxima
```

O build também recompõe a página vertical do diário (após a capa). O pergaminho é uma imagem
independente do estilo da banda desenhada; o texto é desenhado localmente para preservar a grafia.
Por omissão, os PDFs são reduzidos para caberem abaixo de 10 MB no livro atual; usa
`--qualidade full` para manter a resolução e a qualidade máximas.

Para gerar imagens é preciso uma chave de API:

```bash
export OPENAI_API_KEY=...     # fornecedor openai (gpt-image-2.6-flare por omissão)
export GEMINI_API_KEY=...     # fornecedor gemini (gemini-2.5-flash-image)
```

As imagens ficam em `paineis/<modelo>/<estilo>/`. Ao compor as páginas, o script prefere
`gpt-image-2.6-flare`, depois `gpt-image-1` e outras pastas de modelo, e por fim o formato
antigo `paineis/<estilo>/`.

## Refazer um quadro

Apaga a imagem de `paineis/<modelo>/<estilo>/` ou usa `--forcar`:

```bash
.venv/bin/python scripts/gerar_imagens.py --estilo azulejo --fornecedor openai --paginas 15 --quadro q4 --forcar
./construir_livro.sh --estilo azulejo --paginas 15
```

Também podes gerar a imagem noutra ferramenta (Midjourney, etc.). Corre `scripts/gerar_imagens.py --estilo <estilo> --exportar`, copia o prompt de `prompts/<estilo>.md`, junta as imagens de referência indicadas (a primeira é sempre a do estilo) e grava o resultado em `paineis/<modelo>/<estilo>/` com o nome indicado. Depois recompõe a página.

## Editar o guião

Cada página tem `numero`, `mundo` (`historico`, `sombrio`, `atemporal`, `sagrado`, `nevoeiro`), `layout` e `quadros`. Cada quadro tem:

- `plano`: câmara, ângulo e escala (ex.: `plano médio ao nível do chão`). Quadros vizinhos não repetem o plano.
- `registo` (opcional): `simples`, `normal` ou `chave`, o nível de acabamento. Por omissão é `normal`, e `chave` se o quadro está sozinho na página. Cada página com 3 ou mais quadros deve ter pelo menos um `simples`.
- `visual`: o que se vê, em português, com o gesto a meio do movimento e a expressão concreta. É a base do prompt.
- `personagens`: lista `nome:variante` (ex.: `sebastiao:vaticano`). As variantes estão em `personagens.<nome>.variantes`.
- `local`: chave de `locais`.
- `textos`: balões e legendas. `tipo` pode ser `fala`, `pensamento`, `sussurro`, `legenda`, `sfx` ou `subtitulo`. Opcionalmente `estilo` (`grito`, `gelo`, `observador`, `renegado`), `pos` (`topo-esq`, `centro`, `baixo-dir`, …) e `cauda`.
- `foco` (opcional): `[x, y]` de 0 a 1, o ponto da imagem a manter visível quando o layout recorta o quadro.

As regras de encenação estão em `../guia_visual.md`, Parte 8.

Alterar só texto não obriga a gerar imagens: basta `./construir_livro.sh --paginas N`.

O número de quadros tem de bater certo com o layout:

| Quadros | Layouts |
| --- | --- |
| 1 | `splash`, `dupla_esquerda` + `dupla_direita` |
| 2 | `splash_inset`, `splash_inset_topo`, `duas_h`, `duas_h_grande_baixo`, `colunas_1_2` |
| 3 | `tres_h`, `grande_topo_duas`, `duas_topo_grande`, `vertical_3`, `obliquo_3`, `atemporal_circulo`, `insets_3` |
| 4 | `quatro_tiras`, `alto_esq_tres_dir`, `obliquo_4`, `estilhacado_4` |
| 5 | `acao_5` |
| 6 | `grelha_6`, `grelha_6_var` |
| 7 | `dialogo_7` |

As formas estão em `scripts/layouts.py` (coordenadas de 0 a 1), onde se podem criar novas.

## Dicas de coerência

- As referências de personagem em `../referencias_visuais/` são enviadas com cada pedido, depois da imagem-modelo do estilo. Se mudares o aspeto de uma personagem, substitui a referência e regenera.
- Em cenas no Vaticano, os modelos tendem a desenhar a cúpula de São Pedro, que em 1578 ainda não existia. Se aparecer, acrescenta ao `visual` algo como "fundo só com parede de pedra, portas de bronze e andaimes, sem cúpula" e regenera.
