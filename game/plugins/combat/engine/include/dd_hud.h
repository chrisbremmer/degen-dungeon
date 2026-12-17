#ifndef DD_HUD_H
#define DD_HUD_H

#include <gb/gb.h>
#include "dd_hud_tiles.h"

// CGB signed background tiles: bank 1, indices 0x50..0x7f are reserved
// for combat rooms with at most 208 unique background tiles. Neither the
// sprite table nor GB Studio's text buffers reach this range.
#define DD_HUD_DIM 0x08u  // bank 1, Brass palette 0
#define DD_HUD_LIT 0x0fu  // bank 1, HUD palette 7

static UBYTE dd_prev_hp, dd_prev_heat, dd_prev_stress;
static UWORD dd_prev_chips;

static void dd_hud_cell(UBYTE x, UBYTE tile) {
    set_win_tile_xy(x, 0, tile);
    set_win_tile_xy(x, 1, tile + 1u);
}

// Upload tile data on scene load, but wait until the first unlocked frame
// to paint the map. The startup script clears it when showing the window.
static void dd_hud_init(void) {
    VBK_REG = VBK_BANK_1;
    set_bkg_data(DD_HUD_FIRST, sizeof(dd_hud_tiles) / 16u, dd_hud_tiles);
    VBK_REG = VBK_BANK_0;
    dd_prev_hp = dd_prev_heat = dd_prev_stress = 0xffu;
    dd_prev_chips = 0xffffu;
}

// Only touch halves or flames whose on/off state has changed. On the
// first draw every cell is dirty. Values are half-hearts (0..6) or pips (0..5).
static void dd_hud_meter(UBYTE start, UBYTE width, UBYTE value, UBYTE previous) {
    UBYTE i, lit, tile;
    for (i = 0; i < width; ++i) {
        lit = i < value;
        if (previous != 0xffu && lit == (i < previous)) continue;
        if (start) {
            tile = lit ? DD_HUD_FLAME : DD_HUD_COLD;
        } else {
            tile = (i & 1u) ? DD_HUD_RIGHT : (lit ? DD_HUD_LEFT : DD_HUD_LEFT_EMPTY);
        }
        VBK_REG = VBK_ATTRIBUTES;
        fill_win_rect(start + i, 0, 1, 2, lit ? DD_HUD_LIT : DD_HUD_DIM);
        VBK_REG = VBK_TILES;
        dd_hud_cell(start + i, tile);
    }
}

static void dd_hud(UBYTE hp, UBYTE heat, UWORD chips, UBYTE stress) {
    if (dd_prev_hp == 0xffu) {
        VBK_REG = VBK_ATTRIBUTES;
        fill_win_rect(0, 0, 20, 2, DD_HUD_LIT);
        VBK_REG = VBK_TILES;
        fill_win_rect(0, 0, 20, 2, DD_HUD_BLANK);
        dd_hud_cell(15, DD_HUD_CHIP);
    }
    if (hp != dd_prev_hp) {
        dd_hud_meter(0, 6, hp, dd_prev_hp);
        dd_prev_hp = hp;
    }
    if (heat != dd_prev_heat) {
        dd_hud_meter(7, 5, heat, dd_prev_heat);
        dd_prev_heat = heat;
    }
    if (stress != dd_prev_stress) {
        dd_hud_cell(13, stress ? DD_HUD_STRESS : DD_HUD_BLANK);
        dd_prev_stress = stress;
    }
    if (chips != dd_prev_chips) {
        UBYTE hundreds = 0, tens = 0;
        dd_prev_chips = chips;
        if (chips > 999u) chips = 999u;
        while (chips >= 100u) { chips -= 100u; ++hundreds; }
        while (chips >= 10u) { chips -= 10u; ++tens; }
        dd_hud_cell(16, DD_HUD_0 + (hundreds << 1));
        dd_hud_cell(17, DD_HUD_0 + (tens << 1));
        dd_hud_cell(18, DD_HUD_0 + ((UBYTE)chips << 1));
    }
    if (!hp) {
        // Once practice stops, replace the Heat meter with the retry control.
        VBK_REG = VBK_ATTRIBUTES;
        fill_win_rect(7, 0, 7, 2, DD_HUD_LIT);
        VBK_REG = VBK_TILES;
        dd_hud_cell(7, DD_HUD_RETRY);
        dd_hud_cell(8, DD_HUD_S);
        dd_hud_cell(9, DD_HUD_T);
        dd_hud_cell(10, DD_HUD_A);
        dd_hud_cell(11, DD_HUD_R);
        dd_hud_cell(12, DD_HUD_T);
    }
}

#endif
