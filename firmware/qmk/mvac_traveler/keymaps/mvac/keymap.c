// Copyright 2026 mvacoimbra
// SPDX-License-Identifier: GPL-2.0-or-later

// Keymap do primeiro mvac-traveler (repositorio kb_mvac_voyager, keymaps/default/keymap.c),
// trazido para o v3 sem mudar nenhuma tecla. A ordem do LAYOUT e a mesma nos dois teclados.

#include QMK_KEYBOARD_H

enum layers { _BASE, _NUM, _NAV, _SYS };

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [_BASE] = LAYOUT(
        KC_GRV,           KC_1,             KC_2,             KC_3,             KC_4,             KC_5,                KC_6,             KC_7,             KC_8,             KC_9,             KC_0,             KC_CAPS,
        KC_TAB,           KC_Q,             KC_W,             KC_E,             KC_R,             KC_T,                KC_Y,             KC_U,             KC_I,             KC_O,             KC_P,             KC_BSLS,
        LT(_SYS, KC_ESC), LCTL_T(KC_A),     LSFT_T(KC_S),     LALT_T(KC_D),     LGUI_T(KC_F),     KC_G,                KC_H,             RGUI_T(KC_J),     RALT_T(KC_K),     RSFT_T(KC_L),     RCTL_T(KC_SCLN),  KC_QUOT,
        KC_LSFT,          KC_Z,             KC_X,             KC_C,             KC_V,             KC_B,                KC_N,             KC_M,             KC_COMM,          KC_DOT,           KC_SLSH,          KC_RSFT,
                                                                                KC_LGUI,          LT(_NUM, KC_SPC),    KC_BSPC,          LT(_NAV, KC_ENT)
    ),
    [_NUM] = LAYOUT(
        KC_NUM,           KC_F1,            KC_F2,            KC_F3,            KC_F4,            KC_F5,               KC_F6,            KC_F7,            KC_F8,            KC_F9,            KC_F10,           KC_F11,
        KC_GRV,           KC_EXLM,          KC_AT,            KC_HASH,          KC_DLR,           KC_PERC,             KC_P7,            KC_P8,            KC_P9,            KC_PMNS,          KC_PSLS,          KC_F12,
        KC_ESC,           KC_CIRC,          KC_AMPR,          KC_ASTR,          KC_LPRN,          KC_RPRN,             KC_P4,            KC_P5,            KC_P6,            KC_PPLS,          KC_PAST,          KC_BSPC,
        _______,          KC_UNDS,          KC_LBRC,          KC_RBRC,          KC_LCBR,          KC_RCBR,             KC_P1,            KC_P2,            KC_P3,            KC_PDOT,          KC_PEQL,          KC_ENT,
                                                                                _______,          _______,             _______,          KC_P0
    ),
    [_NAV] = LAYOUT(
        KC_NO,            KC_NO,            KC_BRID,          KC_BRIU,          KC_SLEP,          KC_PWR,              KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,
        KC_NO,            KC_NO,            KC_VOLD,          KC_VOLU,          KC_MUTE,          KC_NO,               KC_HOME,          KC_PGUP,          KC_PGDN,          KC_END,           KC_NO,            KC_NO,
        KC_NO,            KC_MPRV,          KC_MNXT,          KC_MSTP,          KC_MPLY,          KC_NO,               KC_LEFT,          KC_DOWN,          KC_UP,            KC_RGHT,          KC_NO,            KC_NO,
        KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,               KC_NO,            KC_NO,            KC_BSPC,          KC_DEL,           KC_NO,            KC_NO,
                                                                                _______,          _______,             _______,          _______
    ),
    [_SYS] = LAYOUT(
        QK_BOOT,          QK_RBT,           DB_TOGG,          KC_NO,            KC_NO,            KC_NO,               KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,
        KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,               KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,
        _______,          KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,               KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,
        KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,               KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,            KC_NO,
                                                                                KC_NO,            KC_NO,               KC_NO,            KC_NO
    )
};
