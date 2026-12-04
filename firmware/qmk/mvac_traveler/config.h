// Copyright 2026 mvacoimbra
// SPDX-License-Identifier: GPL-2.0-or-later

#pragma once

// Cada metade guarda na EEPROM se ela e a esquerda ou a direita, entao qualquer uma funciona sozinha no USB
// (util para testar uma metade de cada vez). Ao gravar, mandar junto o arquivo da metade certa:
// quantum/split_common/eeprom-lefthand.eep ou eeprom-righthand.eep (o QMK Toolbox tem Tools > EEPROM).
#define EE_HANDS

// Quem e a metade principal: a que recebe dados do USB, e nao a que so tem tensao no VBUS. Sem isto, no scratch, a
// metade direita nao respondia pelo TRRS; com isto passou a responder. A explicacao provavel (nao medida) e o VBUS
// ligado ao VCC nesses clones. E a mesma configuracao do primeiro teclado (kb_mvac_voyager).
#define SPLIT_USB_DETECT
#define SPLIT_USB_TIMEOUT 5000
#define SPLIT_WATCHDOG_ENABLE
