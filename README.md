# mvac-traveler v3

Teclado split no estilo Voyager, 26 teclas por metade (6 colunas x 4 linhas + 2 polegares), modelado no SolidCraft,
com firmware QMK.

| Modelo | Pasta | Estado (2026-12-02) |
| --- | --- | --- |
| **V3 MX** (impresso em 3D, com fio) | `printed-wired` | Atual. Mandado para impressão; firmware pronto, falta montar |
| **V3 Wood** (madeira, sem fio) | `wood-wireless` | Modelado e conferido, não fabricado |
| **Scratch** (primeiro impresso) | `scratch` | Montado e funcionando. Treino de solda, não é para fabricar |

## Pastas

| Pasta | O que tem |
| --- | --- |
| `components` | Peças compradas, uma por arquivo: switches Choc e MX, hot-swap, keycaps, nice!view, nice!nano, bateria, Pro Micro, jack |
| `printed-wired` | V3 MX: case, tampa e assembly de cada lado, as duas metades lado a lado, STL com `LEIAME.txt` e `esquema-matriz.svg` (fiação pelo lado da solda) |
| `wood-wireless` | V3 Wood: o mesmo, mais a moldura impressa da tela e a variante com acrílico |
| `scratch` | O primeiro modelo impresso, com o `README.md` do que mudou |
| `firmware` | QMK dos dois modelos impressos, keymaps, `.hex`, gravação e página de teste. Ver `firmware/README.md` |
| `previews` | Imagens por modelo; `previews/printed-wired/para-impressao` são as mandadas para quem imprime |
| `ref/gerador` | Scripts que geram as peças (ver [Como regenerar](#como-regenerar)) |
| `ref/teste-pinos`, `ref/teste-matriz` | Sketches de teste do Arduino |
| `ref/tela-clone` | Fotos e medidas da tela clone. O material de terceiros usado na modelagem (folhas de dados da Sharp e da Cherry, desenho do fabricante do jack, fotos de anúncio e o STEP do Pro Micro) fica só no PC, fora do repositório |

Os arquivos do V3 MX mantêm `printed-wired` no nome: os assemblies são vinculados por nome e caminho relativo.

## V3 MX (`printed-wired`)

Cherry MX (JWICK Full Nylon V2) com placa integrada na case, keycaps XDA, Arduino Pro Micro USB-C, jack TRRS
PJ-392A, sem bateria, tela nem hot-swap. Folgas de impressão de 0,2 a 0,3 mm.

| Medida | Valor |
| --- | --- |
| Case | 14 mm de altura, placa de 4 mm integrada, paredes de 5 mm |
| Recorte dos switches | 13,9 x 13,9 mm, entalhe das travas a 1,5 mm do topo |
| Folga embaixo da placa | recorte + 0,6 mm, 1,3 mm de altura |
| Torres | Ø 8 mm, furo-guia Ø 2,5 mm (parafuso 3,0 x 10 mm) |
| Tampa | base de 2 mm + ressalto de 2 mm que entra na case com 0,25 mm de folga por lado |
| Alojamento do Arduino | 19,0 mm de largura, 1,5 mm de fundura, com calhas de 1,5 mm sob as duas fileiras de pinos |
| USB-C | rasgo em U de 9,4 mm na parede da case, aberto embaixo; nicho por dentro segura a ponta da placa a 0,4 mm |
| Jack | furo Ø 8,3 mm na parede de cima, rebaixo Ø 10,8 mm para o flange, alívio para a porca |
| Escareado dos parafusos | boca de 7,4 mm a 90 graus (cabeça 0,5 mm abaixo da face) |
| Altura total | 32,1 mm (tampa + case + switch + XDA) |

Em relação ao scratch, este modelo tem recorte menor, alojamento do Arduino mais largo e fundo, USB-C na case,
escareados mais fundos, calhas rentes com a parede do alojamento e o dente do USB ligado ao apoio da placa. A tabela
com os motivos está em `scratch/README.md`. Os STL são de 2026-11-29.

## V3 Wood (`wood-wireless`)

Choc v1 com hot-swap, nice!nano e nice!view (os dois clones chineses), bateria 53 x 34 x 4 mm. Folgas de 0,5 mm.

* Case de 12 mm, bolsos dos switches de 13,8 mm, tampa com base de 2 mm e ressalto de 2 mm.
* A tela fica numa moldura impressa (`...-display-bezel.sc`, a mesma peça para os dois lados) que entra por cima
  num rebaixo de cantos arredondados. Onde peça impressa encaixa na madeira, cantos arredondados com raio maior
  que 1 mm em vez de alívios redondos de fresa aparentes.
* Variante da moldura com folha de acrílico ou acetato de 1 mm rente à madeira: `...-display-bezel-acrylic.sc`,
  `...-display-acrylic-sheet.sc` e o `.dxf` da folha para cortar. Acrílico escuro deixa a tela (LCD refletivo, sem
  luz própria) quase ilegível: usar transparente ou fumê claro.
* Altura total 20,8 mm.

## Medido x estimado

* Medido ou de folha de dados: Arduino Pro Micro (STEP do fabricante), jack PJ-392A (desenho do fabricante),
  Cherry MX (folha da Cherry), vidro da tela (Sharp LS011B7DH03), placa da tela clone (36,4 x 13,9 mm, paquímetro).
* Estimado: forma e altura das keycaps XDA, forma da tampa do switch MX e dos braços da haste, altura do vidro
  sobre a placa da tela, espessura da placa da tela e largura da barra de pinos dela. Se medir algum, vale corrigir.

## Firmware

Pinagem, jack, configuração, compilação e gravação dos dois modelos: `firmware/README.md`.

## Testes e ferramentas

| O quê | Onde | Para que serve |
| --- | --- | --- |
| `teste-pinos.ino` + `ler-serial.ps1 -Speak` | `ref\teste-pinos` | Autoteste dos 18 pinos e teste de furo: encostar um fio do GND num furo e o PC fala o nome do pino. Com `-Links`, fala os dois furos que uma tecla liga |
| `teste-matriz.ino` + `ler-matriz.ps1 -Speak` | `ref\teste-matriz` | Lê a matriz com a pinagem do modelo (`teste-matriz-v3_mx.hex` ou `-scratch.hex`) e fala o nome de cada tecla (`-Lado left` ou `right`); avisa diodo invertido, tecla sem diodo e fio encostado no GND |
| `compilar.sh`, `gravar-metade.ps1` | `firmware` | Compila pelo Docker e grava assim que o bootloader aparece |
| `teste-e-layout.html` | `firmware` | Teste das teclas com o firmware gravado e editor do keymap |

Os sketches compilam com `arduino-cli compile --fqbn arduino:avr:leonardo`. Ao testar furos, nunca encostar o fio
do GND em RAW ou VCC: é curto direto nos 5 V do USB.

## Como regenerar

Mudar a case é editar o script e regenerar os dois lados, não editar feature por feature no SolidCraft.

1. Na pasta `ref\gerador`, rodar `python gen_wired.py left <ROOT>` e `python gen_wired.py right <ROOT>` (versão
   impressa) ou `gen_side.py` (madeira). `<ROOT>` é a pasta onde o SolidCraft pode gravar (a
   pasta de sessão do MCP, `%LOCALAPPDATA%\Temp\solidcraft-mcp-...`, que muda a cada reinício), com uma cópia de `components` e da versão dentro dela. Eles escrevem os lotes em `<ROOT>\gen`.
2. Rodar cada lote no SolidCraft com `batch {path}`. Cada um termina salvando o `.sc` dentro de `<ROOT>`.
3. Conferir volume e interferência e copiar os `.sc` de volta para cá.

Outros geradores: `gen_wired_both.py` (as duas metades lado a lado), `gen_bezel.py` e `gen_bezel_acrylic.py`
(moldura da tela), `gen_view.py`, `gen_jack.py`, `gen_mx.py`, `gen_xda.py` (componentes) e `gen_matriz_svg.py`
(esquema da fiação). O `gen_scratch.py` é o do modelo antigo, só para registro. O contorno do teclado vem de `ref\gerador\dxf`, copiado do primeiro mvac-traveler.

Volumes de referência para conferir uma regeneração (mm³): case impressa 72805,78, tampa impressa 58683,82,
assembly impresso de um lado 212606,67, as duas metades lado a lado 425213,34; case de madeira 69936,78, tampa de madeira 55988,43.

## Pendências

* Montar o V3 MX e validar o firmware `v3_mx` na placa.
* Refazer as imagens detalhadas e os cortes do V3 MX (as que existiam eram do scratch e foram para `previews/scratch`).
* V3 Wood: decidir se a moldura com acrílico vira a padrão e se a moldura ganha travas (hoje precisa de cola quente).
* Medir as keycaps XDA, a tampa do switch e a tela, se quiser tirar as estimativas.

## Licença

MIT (arquivo `LICENSE`), igual ao primeiro mvac-traveler: modelos, firmware, scripts e documentação podem ser usados,
alterados e redistribuídos, mantendo o aviso de copyright. Exceções, que seguem as licenças de origem:

* `firmware/eeprom/*.eep` são cópias do QMK (GPL-2.0-or-later). Para compilar, o firmware usa o QMK, que é GPL.
* O modelo do Arduino Pro Micro (`components/arduino-pro-micro-usbc.sc`, e por tabela os assemblies que o incluem)
  foi feito a partir de um STEP de terceiros, sem autor nem licença declarados.
