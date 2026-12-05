# Firmware (QMK)

Teclado split handwired de 52 teclas (26 por metade: 6 colunas x 4 linhas + 2 polegares), um Arduino Pro Micro
USB-C (ATmega32U4, bootloader caterina) em cada metade, ligadas por cabo TRRS ou TRS.

| Modelo | Alvo no QMK | PID USB | Estado (2026-12-02) |
| --- | --- | --- | --- |
| **V3 MX** | `handwired/mvac_traveler/v3_mx` | `4D58` | Gravado e funcionando nas duas metades (2026-12-05) |
| **Scratch** | `handwired/mvac_traveler/scratch` | `4D54` | Gravado e funcionando nas duas metades |

Os dois usam o mesmo `config.h`, os mesmos keymaps e o mesmo layout; só muda a pinagem (`<modelo>/keyboard.json`).
A fonte é `qmk/mvac_traveler` desta pasta. O clone do QMK recebe uma cópia a cada compilação.

## Pinagem

Igual nas duas metades. **As colunas contam a partir dos polegares:** no lado esquerdo a C1 é a coluna mais à direita
(5, T, G, B); no direito, que é espelhado, é a mais à esquerda (6, Y, H, N).

| Fio | V3 MX | QMK | Scratch | QMK |
| --- | --- | --- | --- | --- |
| C1 (mais perto dos polegares) | 10 | B6 | 10 | B6 |
| C2 | 16 | B2 | A2 | F5 |
| C3 | 14 | B3 | A1 | F6 |
| C4 | 15 | B1 | A0 | F7 |
| C5 | A0 | F7 | 15 | B1 |
| C6 (coluna de fora) | A1 | F6 | 14 | B3 |
| L1 (fileira de cima) | 5 | C6 | TXO | D3 |
| L2 | 6 | D7 | 2 | D1 |
| L3 | 7 | E6 | 9 | B5 |
| L4 | 8 | B4 | 16 | B2 |
| L5 (polegares) | 9 | B5 | A3 | F4 |
| Dado do TRRS | 3 | D0 | RXI | D2 |

* **V3 MX:** os pinos são os do primeiro teclado (`kb_mvac_voyager`): linhas em 5 a 9, colunas em 10, 16, 14, 15, A0,
  A1 e dado no 3. Uma diferença: naquele, as colunas do lado direito iam da esquerda para a direita (A1 na de dentro).
  Aqui o direito segue a mesma regra do esquerdo (10 na de dentro). Livres: TXO, RXI, 2, 4, A2 e A3.
* **Scratch:** usa os 12 furos que sobraram inteiros no Arduino da esquerda (ver `../scratch/README.md`).
* Polegares: o de dentro (mais perto do centro do teclado) na C1, o de fora na C2.
* Diodos em COL2ROW: a faixa virada para o fio da linha.
* Se uma metade precisar de outros pinos, usar `split.matrix_pins.right` no `keyboard.json` do modelo.

## Jack (PJ-392A), igual nas duas metades e nos dois modelos

| Pino do jack | Contato no plugue | Ligação no Arduino |
| --- | --- | --- |
| 1 | ponta | VCC |
| 2 | anel 1 | dado |
| 3 | anel 2 | livre |
| 4 | corpo (sleeve) | GND |

* São só três fios, então serve cabo TRS (3 polos) ou TRRS (4 polos): o TRS apenas junta o 3, livre, com o 4.
* **Nunca conectar ou desconectar esse cabo com o USB ligado:** ao entrar ou sair, o plugue encosta VCC no GND.

## Configuração (`config.h`)

* `EE_HANDS`: cada metade guarda na EEPROM se é a esquerda ou a direita, e assim qualquer uma funciona sozinha no USB.
* `SPLIT_USB_DETECT`, `SPLIT_USB_TIMEOUT 5000`, `SPLIT_WATCHDOG_ENABLE`: a metade principal é a que recebe dados do
  USB. No scratch, sem isso, a metade direita não respondia pelo TRRS; depois de gravar as duas com isso, passou a
  responder. A explicação provável, não medida, é o VBUS ligado ao VCC nesses clones. O primeiro teclado já usava.

## Keymaps

* `mvac`: o keymap em uso, trazido sem mudanças do `kb_mvac_voyager`. Camadas `_BASE`, `_NUM` (segurar espaço),
  `_NAV` (segurar Enter) e `_SYS` (segurar Esc). Home row mods em A, S, D, F e J, K, L, ;.
* `default`: QWERTY simples para testar a matriz.

`teste-e-layout.html` abre no navegador, mostra as teclas que chegam ao PC e edita e exporta o keymap.

## Compilar (Docker, Git Bash)

    firmware/compilar.sh v3_mx          # ou: scratch; segundo argumento = keymap (padrão mvac)

Precisa de um clone raso do QMK em `~/hangar/Personal/Repos/qmk_firmware` (ou em `$QMK_DIR`) com o submódulo
`lib/lufa`. O resultado vai para `firmware/hex`. **O script substitui a pasta `keyboards/handwired/mvac_traveler` do
clone:** editar sempre aqui.

## Gravar

O mesmo `.hex` vai nas duas metades; muda só o lado na EEPROM. O `gravar-metade.ps1` espera o bootloader aparecer e
grava na hora (ele só dura 8 segundos):

    gravar-metade.ps1 -Lado left                  # placa nova da esquerda: firmware + lado
    gravar-metade.ps1 -Lado right                 # placa nova da direita
    gravar-metade.ps1 -Lado manter -Placas 2      # regravar as duas sem mudar o lado, em qualquer ordem

Ele detecta o bootloader pelo dispositivo USB presente, e não pelo nome da porta: o Windows às vezes guarda o nome
de uma porta que já sumiu (ex. COM10), e o bootloader volta com o mesmo nome. Bipa ao achar o bootloader e duas vezes
ao terminar. O padrão é `-Modelo v3_mx -Keymap mvac`; para o teclado antigo, `-Modelo scratch`. Ele usa o `avrdude` do pacote
`arduino:avr` (`%LOCALAPPDATA%\Arduino15`).

Entrar no bootloader, com o TRRS desconectado e o USB só na metade que vai ser gravada:

* qualquer placa: encostar RST no GND duas vezes seguidas (é o jeito da primeira gravação);
* esquerda já com o firmware: segurar Esc e apertar a crase (`QK_BOOT`);
* direita já com o firmware: segurar o Caps (canto de cima, de fora) enquanto liga o USB.

## Roteiro para montar (o que funcionou no V3 MX)

Defeito achado na montagem: dois fios esmaltados encostados nos furos do Arduino fazem duas colunas (ou linhas)
dispararem juntas em todas as teclas. Conferir com o multímetro entre furos vizinhos antes de ligar.

1. Testar os furos do Arduino antes de soldar (`../ref/teste-pinos`).
2. Soldar colunas e a primeira linha e testar com `../ref/teste-matriz` (`teste-matriz-v3_mx.hex`); depois o resto.
3. Gravar cada metade com o lado dela e testar sozinha no USB, na página.
4. Com tudo desligado, ligar o cabo entre as metades e só então o USB na esquerda.
