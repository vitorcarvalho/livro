# Guia de estilos — *D. Sebastião: O Cavaleiro do Tempo*

Fichas para um ilustrador, humano ou modelo de imagem, desenhar o livro num dos estilos considerados. Cada ficha diz como é o traço, a cor, a luz e a textura, como ficam as personagens, como se resolvem os três registos (`simples`, `normal`, `chave`) e o que evitar.

## Como usar estas fichas

1. **As regras globais vêm primeiro.** Encenação, poses, enquadramentos e profundidade das personagens estão em `guia_visual.md`, Parte 8, e valem para todos os estilos. Esta ficha só diz *como desenhar*, não *o que encenar*.
2. **A imagem-modelo define o estilo.** Envia-a sempre como **primeira** referência. As fichas de personagem (`referencias_visuais/*.png`) definem só o desenho da personagem (rosto, traje, proporções) e redesenham-se no estilo escolhido.
3. **O guião é a fonte de verdade.** `livro/guiao_paginas.yaml` tem o prompt de cada estilo (`estilos.<chave>`), o bloco `direcao` e os `registos`. Se esta ficha e o YAML divergirem, o YAML ganha e esta ficha deve ser corrigida.
4. **Nunca desenhar texto**, balões, legendas nem molduras de vinheta. As letras são postas depois pelo script.
5. **Os elementos fixos da história** mantêm-se em todos os estilos, traduzidos para a linguagem de cada um. São estes:
   - **Sebastião:** 24 anos, sem coroa, cabelo ruivo curto, barba rala, armadura escura com cruz de Cristo, gola de folhos, capa curta carmesim.
   - **Ivan:** alto, curvado, barba longa em ponta, gorro de pele, a Lâmina azul-gelo.
   - **Observadores:** colunas altas de manto até ao chão, sem braços visíveis.
   - **A fenda temporal:** uma rasgadura vertical de luz prata-azulada.

### Resumo

| Chave | Nome | Usa melhor para |
|---|---|---|
| `realismo_historico` | Realismo histórico franco-belga | o livro final "clássico" |
| `sketch` | Esboço | testar ritmo e encenação depressa |
| `sin_city` | Noir de alto contraste | um livro gráfico, duro e moderno |
| `cavia` | Romance gráfico de autor (à Juan Cavia) | ironia, humanidade, público adulto |
| `steampunk` | Steampunk | reinterpretação fantástica |
| `noir_medieval` | Noir medieval (xilogravura) | crónica sombria, tom de lenda |
| `juvenil` | Aventura juvenil (linha clara) | público jovem, leitura fácil |
| `epico_colorido` | Épico colorido | energia, cor, aventura comercial |
| `azulejo` | Azulejo português (revivalismo) | identidade portuguesa forte |
| `aguarela` | Aguarela e tinta | melancolia, saudade, edição de autor |

---

## 1. `realismo_historico` — Realismo histórico franco-belga

**Imagem-modelo:** `realismo_historico.png`. **Família:** *Murena*, *Les Aigles de Rome*, *Les Sept Vies de l'Épervier*.

- **Traço:** tinta de pincel ou pena com espessura variável: grossa no contorno exterior e nas zonas de sombra, fina nos pormenores interiores. Pretos sólidos generosos para assentar volumes.
- **Cor:** cor digital pintada, com 3 tons de sombra recortada (*cel shading*): luz, meio-tom e sombra. Segue a paleta dos mundos do guia visual (Parte 2): quente no histórico, frio no sombrio, azul-noite e prata no atemporal.
- **Luz:** cinematográfica, com uma fonte clara e sombras projetadas coerentes.
- **Textura:** papel subtil por baixo da cor.
- **Personagens:** anatomia realista, rostos individualizados (lábio Habsburgo de Sebastião, rugas de Ivan), roupa e armaria rigorosas de 1578.
- **Cenários:** arquitetura e paisagem documentadas, com perspetiva correta.
- **Registos:**
  - `simples`: fundo em cor lisa ou degradê, sem cenário desenhado.
  - `normal`: cena completa.
  - `chave`: cenário minucioso, luz dramática, mais camadas de profundidade.
- **Fenda temporal:** uma rasgadura de luz prata-azulada com fragmentos de vidro e engrenagens ténues.
- **Evitar:** anatomia de super-herói, brilho digital excessivo, cara de 3D.
- **Prompt base:** *Realistic Franco-Belgian historical comic art, confident variable-weight ink lines, bold solid blacks, painted digital colour with 3-tone cel shading, subtle paper texture, meticulous period costume and architecture, cinematic lighting.*

## 2. `sketch` — Esboço (demo rápida)

**Imagem-modelo:** `sketch.png`. **Família:** *storyboard* de cinema, rascunho de autor.

- **Traço:** lápis de grafite solto, com linhas de construção visíveis e traços repetidos onde há movimento.
- **Cor:** nenhuma. Cinzento de grafite sobre papel branco, com um tom de cinza liso para separar planos.
- **Personagens:** formas simples, rostos de poucos traços, mas gesto, pose e expressão muito claros. É o estilo onde a encenação se vê melhor, porque não há detalhe a esconder erros.
- **Registos:**
  - `simples`: um gesto e uma cabeça.
  - `normal`: figuras e cenário em blocos.
  - `chave`: mais tom e mais linhas de cenário, mas sempre rascunho.
- **Para que serve:** validar ritmo, planos e legibilidade antes de gastar tempo num estilo final.
- **Evitar:** acabamento, sombreado detalhado, cor.
- **Prompt base:** *Quick rough storyboard sketch: loose graphite pencil lines on white paper, visible construction lines, minimal flat grey tone, simple shapes, no detail rendering, but very clear gesture, staging and expression.*

## 3. `sin_city` — Noir de alto contraste

**Imagem-modelo:** `sin_city.png`. **Família:** Frank Miller, *Sin City*.

- **Traço:** quase não há linha. A imagem é feita de **massas de preto puro e branco puro**, e as figuras recortam-se como silhuetas brancas sobre preto, ou o inverso.
- **Cor:** preto e branco, mais **uma única cor de destaque por imagem**, sempre com o mesmo sentido:
  - carmesim para a capa de Sebastião e o sangue;
  - azul-gelo para a Lâmina, a geada e os olhos de Ivan;
  - ouro para a luz sagrada;
  - prata-azulado para o reino dos Observadores.
- **Textura:** chuva, pó e sangue como riscos e salpicos brancos.
- **Composição:** espaço negativo enorme, ângulos fortes e silhuetas gráficas.
- **Registos:**
  - `simples`: uma silhueta numa massa negra.
  - `normal`: cena com dois ou três blocos de valor.
  - `chave`: contraste máximo e mais cor de destaque, sem passar de uma cor.
- **Evitar:** cinzentos intermédios, mais do que uma cor de destaque, linha fina de contorno.
- **Prompt base:** *Extreme high-contrast noir comic art: pure black and white ink, huge solid black masses, characters carved out as white silhouettes, bold negative space, rain and dust as white streaks, plus a single spot colour.*

## 4. `cavia` — Romance gráfico de autor (à Juan Cavia)

**Imagem-modelo:** `cavia.png`. **Família:** Juan Cavia, *Balada para Sophie*, *Dogmendonza*, *Pizza Boy*.

- **Traço:** pincel-tinta vivo e sensível, com linha que varia e às vezes se interrompe.
- **Personagens:** **caricatura clara e elástica.** Rostos alongados, narizes grandes, pescoços finos, cabeças pequenas em corpos esguios (Sebastião) ou enormes e pesadas (Ivan). A representação é muito legível e teatral, e o humor e a ironia ficam por baixo do drama.
- **Cor:** digital rica mas abafada (ocres, verdes-cinza, carmesins velhos), com luz suave e texturada, quase de cinema europeu.
- **Composição:** encenação de teatro, com personagens que reagem umas às outras e muito trabalho de expressão.
- **Registos:**
  - `simples`: personagem sobre fundo de cor plana.
  - `normal`: cena com cenário pintado solto.
  - `chave`: luz cinematográfica e cenário rico.
- **Evitar:** realismo anatómico (perde a graça), proporções "normais", tom solene sem ironia.
- **Prompt base:** *Contemporary auteur graphic novel, strongly cartoony and caricatured characters with elongated faces, big noses, elastic exaggerated anatomy, lively brush-ink line, rich muted cinematic digital colour with soft textured light, theatrical staging, warmth and irony under the drama.*

## 5. `steampunk` — Steampunk

**Imagem-modelo:** `steampunk.png`.

- **Mundo:** 1578 reimaginado com **latão, cobre e ferro rebitado.** A armadura tem engrenagens, manómetros e pequenas válvulas; as armas têm mecanismos.
- **Fantástico:** a fenda temporal é um **mecanismo de relojoaria a girar**, com rodas dentadas e luz. Os mantos dos Observadores têm anéis de astrolábio, os arquivos são prateleiras de latão com engrenagens e Ivan tem um monóculo e um planetário de mesa.
- **Traço:** tinta detalhada, com muito pormenor mecânico.
- **Cor:** sépia quente, latão, cobre, com vapor e fumo. O carmesim de Sebastião mantém-se.
- **Registos:**
  - `simples`: personagem com um adereço mecânico e fundo em vapor.
  - `normal`: cena com maquinaria.
  - `chave`: maquinaria gigante e luz através das engrenagens.
- **Evitar:** pôr engrenagens em tudo até a história ficar ilegível, e anacronismos tecnológicos sem lógica de relojoaria (ecrãs, eletricidade).
- **Prompt base:** *Steampunk reimagining of 1578: brass, copper and riveted iron, clockwork gears, gauges and small valves on armour and weapons; the time rift drawn as a turning clockwork mechanism of gears and light; detailed ink with warm sepia and brass colour, steam and smoke.*

## 6. `noir_medieval` — Noir medieval (xilogravura)

**Imagem-modelo:** `noir_medieval.png`. **Família:** gravura de Dürer, crónicas iluminadas, xilogravura.

- **Traço:** **texturas de xilogravura e gravura em cobre**, com tramas cruzadas densas e linhas paralelas a seguir a forma.
- **Luz:** claro-escuro profundo, figuras a sair da escuridão.
- **Cor:** paleta limitada a tinta preta, ocre de pergaminho, vermelho-sangue e pequenos toques de folha de ouro.
- **Composição:** molduras góticas, arcos e ogivas. Os arquivos são manuscritos iluminados a flutuar e a História aparece em vitrais góticos.
- **Registos:**
  - `simples`: uma figura gravada com fundo de pergaminho vazio.
  - `normal`: cena com tramas.
  - `chave`: moldura gótica, ouro e trama densa em toda a área.
- **Evitar:** cor viva, sombreado digital liso, linhas de contorno uniformes.
- **Prompt base:** *Medieval noir: woodcut and copper-engraving textures with dense cross-hatching, deep chiaroscuro, gothic framing, like a grim illuminated chronicle. Limited palette of black ink, parchment ochre, blood red and touches of gold leaf.*

## 7. `juvenil` — Aventura juvenil (linha clara)

**Imagem-modelo:** `juvenil.png`. **Família:** Hergé, E. P. Jacobs, *ligne claire*.

- **Traço:** **contorno limpo e uniforme**, sem tramas nem pretos expressivos.
- **Cor:** chapada, brilhante e sem gradientes, com sombras mínimas ou nenhumas.
- **Personagens:** rostos simplificados e simpáticos, olhos grandes e expressivos. Sebastião é um jovem aventureiro convencido, Ivan um vilão claro mas não grotesco.
- **Violência:** nenhum sangue. Os golpes leem-se por linhas de movimento, gotas de suor e poses.
- **Cenários:** limpos e legíveis, com perspetiva clara.
- **Registos:**
  - `simples`: personagem e fundo de uma cor.
  - `normal`: cena com cenário de linha clara.
  - `chave`: panorama detalhado à Hergé.
- **Evitar:** gore, sombras dramáticas, texturas, tom sombrio prolongado.
- **Prompt base:** *Clean youth adventure comic in the ligne claire tradition: uniform clean outlines, flat bright colours, simplified friendly faces with big expressive eyes, clear and lively action, light and adventurous tone, no gore.*

## 8. `epico_colorido` — Épico colorido

**Imagem-modelo:** `epico_colorido.png` (derivada da imagem Gemini na raiz de `bd/`).

- **Traço:** contorno de tinta **forte e limpo**.
- **Cor:** digital **saturada e vibrante**, com sombreado suave e luzes de recorte.
- **Personagens:** rostos expressivos e animados, quase de animação, com movimento e energia constantes e um toque de humor.
- **Cenários:** cheios e detalhados, com céus dramáticos.
- **Fantástico:** a fenda e as constelações brilham com cor, mas sempre com origem clara.
- **Registos:**
  - `simples`: personagem com fundo desfocado de cor.
  - `normal`: cena completa.
  - `chave`: panorama épico com luz e partículas.
- **Evitar:** ficar com cara de super-herói. Aplicar com rigor a Parte 8.4 (contenção) e não pôr brilho em tudo.
- **Prompt base:** *Modern colourful adventure comic: bold clean ink outlines, saturated vibrant digital colour with soft shading, expressive animated faces, dynamic motion, busy detailed backgrounds, energetic with a touch of humour.*

## 9. `azulejo` — Azulejo português (revivalismo)

**Imagens-modelo:** a pasta `azulejos/` com painéis reais:
- D. Sebastião (`dSebastiao.jpg`);
- São Jorge (`sao jorge*.jpg`);
- Adamastor (`images4.jpeg`);
- caravelas (`School_Portuguese_*.jpeg`, `origem.png`, `images23.jpeg`);
- a cena da corte de São Bento (`21911933_YoIeo.png`);
- as molduras policromas (`Quinta-dos-azulejos-2.jpg`).

**Família:** painéis azuis e brancos de Lisboa e do Porto do século XVIII e o revivalismo do século XX (São Bento, Jorge Colaço).

### O que o torna português

- **Pintura a azul-cobalto sobre vidrado branco estanífero**, com as **juntas dos azulejos** visíveis (quadrícula de 14 cm) e um ligeiro brilho do vidrado.
- **Duas mãos de pincel:** uma linha azul fluida para o desenho e aguadas graduadas (do azul pálido ao cobalto profundo) para o volume. As figuras modelam-se com trama, como numa gravura, porque os pintores de azulejo copiavam gravuras.
- **Molduras barrocas** nos painéis importantes: acantos, conchas, *putti* e cartelas vazias.
- **Cor:** só azul, com exceções que respeitam a tradição:
  - no mundo histórico, um toque mínimo de amarelo-ocre no ouro (estandartes, punhos);
  - no mundo de Ivan, **roxo-manganês** misturado no azul, como nos azulejos do século XVII;
  - nas cenas sagradas, ocre e manganês nas molduras, como as molduras policromas.

### Os três registos (essencial para a leitura não cansar)

| Registo | Aspeto | Referência |
|---|---|---|
| `simples` | **o desenho do pintor**: 2×2 ou 3×2 azulejos grandes, contorno azul seguro e aguadas leves, a maior parte do vidrado em branco; ou um **painel inacabado** em que só as figuras estão pintadas e o fundo fica em azulejo branco ou em falta | `images23.jpeg` |
| `normal` | **painel narrativo sem moldura**: a cena preenche os azulejos, como as cenas históricas de São Bento | `21911933_YoIeo.png` |
| `chave` | **painel barroco completo**: moldura de acantos, *putti* e cartela, detalhe denso e cobalto profundo; para ameaças gigantes, a composição do **Adamastor** (figura enorme nas nuvens da tempestade) | `sao jorge Museu-do-Azulejo-3.jpg`, `images4.jpeg` |

Numa página típica de 3 a 6 quadros, entra um `chave` no máximo e pelo menos um `simples`. Os grandes planos e os pormenores (rosto, mão, mapa) são quase sempre `simples`.

### O fantástico em azulejo

- **A fenda temporal e tudo o que é apagado da História** desenha-se como **azulejos que estalam, se soltam e caem**, deixando ver a **argamassa cinzenta**, ou como azulejos **brancos por pintar**. O próprio suporte parte-se, e é isso que torna o estilo único.
- O Renegado é uma figura com azulejos em falta no contorno. A entidade que sussurra a Ivan é uma forma humana de azulejos vazios e rachados.
- Os arquivos dos Observadores são **azulejos soltos a flutuar**, cada um com uma cena pintada; os registos apagados ficam brancos.
- Ivan na capa aparece como o Adamastor, gigante nas nuvens por cima de Sebastião.

### Evitar

- azul "digital" uniforme sem aguadas;
- quadrícula perfeita a cobrir um desenho que não respeita as juntas;
- cores fora da tradição;
- moldura barroca em todos os quadros, que cansa.

**Prompt base:** *Traditional Portuguese azulejo painting: cobalt-blue brush painting on glossy white tin-glazed tiles with visible square joints, fluid blue line plus graded blue washes, figures modelled with hatching like an engraving, slight glaze shine. The time rift drawn as tiles that crack and fall out showing bare grey mortar, or tiles left blank.*

## 10. `aguarela` — Aguarela e tinta

**Imagem-modelo:** `aguarela.png`. **Família:** caderno de viagem, aguarela de autor.

- **Traço:** **linha de tinta sépia fluida**, partida, que não fecha as formas.
- **Cor:** **aguadas transparentes** a florescer no papel prensado a frio, com orlas perdidas, pingos e escorridos. O carmesim de Sebastião, o ocre da batalha e o azul-cinza do nevoeiro e da fenda são as notas principais.
- **Papel:** **muito papel branco a respirar.** A imagem desfaz-se nas bordas.
- **Tom:** melancólico e poético, de **saudade**. É o estilo que mais casa com o final (nevoeiro, espera, fado).
- **Fantástico:** a fenda é uma aguada prata-azulada que abre o papel; à volta dela as cores escorrem e desbotam até ao papel branco. A batalha que se desfaz "escorre" como tinta molhada.
- **Registos:**
  - `simples`: só o rosto ou a mão pintados, o resto em papel.
  - `normal`: cena com aguadas soltas.
  - `chave`: aguadas profundas em camadas e composição cheia, mas sempre com zonas de papel livre.
- **Evitar:** contornos fechados e uniformes, cor opaca, preenchimento total do quadro.
- **Prompt base:** *Loose ink and watercolour sketchbook illustration: transparent watercolour washes blooming on textured cold-press paper, fluid sepia ink line, soft lost edges, plenty of white paper breathing, melancholic and poetic, full of saudade.*

---

## Acrescentar um estilo novo

1. Gera uma imagem-modelo 16:9 com a mesma cena das outras: Sebastião e Ivan separados pela fenda.
2. Junta-a a `referencias_visuais/estilos/<chave>.png`.
3. Acrescenta o estilo a `estilos:` no guião com `nome`, `referencia`, `prompt`, e se precisares `paleta`, `paleta_mundos` e `registos`.
4. Escreve aqui uma ficha com as mesmas secções das outras.
5. Gera a demo: `./construir_livro.sh --estilo <chave> --demo --imagens openai`.
