#ifndef DD_SUMMARY_H
#define DD_SUMMARY_H

#include <gb/gb.h>
#include "dd_summary_tiles.h"

// The Ante Room uses only bank 0 for background art. In signed BG mode,
// bank 1 tiles 0..79 start at $9000, above all sprite data and below
// the HUD at $9500. The gate stays visible when the scorecard opens.
#define DD_GATE_FIRST 72u
#define DD_HEADING_FIRST (sizeof(dd_sheet_base) / 16u)

static UBYTE dd_excuse;
static UBYTE attempts, hits;
static UWORD room_start, elapsed;

static void dd_pair(UBYTE x, UBYTE n) {
    set_bkg_tile_xy(x, 9, n / 10);
    set_bkg_tile_xy(x + 1, 9, n % 10);
}

static void dd_clear_exit(void) {
    static const UBYTE gate_map[] = {
        DD_GATE_FIRST, DD_GATE_FIRST + 1, DD_GATE_FIRST + 2, DD_GATE_FIRST + 3,
        DD_GATE_FIRST + 4, DD_GATE_FIRST + 5, DD_GATE_FIRST + 6, DD_GATE_FIRST + 7
    };
    VBK_REG = VBK_BANK_1;
    set_bkg_data(DD_GATE_FIRST, 8, dd_sheet_gate);
    fill_bkg_rect(8, 0, 4, 2, 0x0bu);
    VBK_REG = VBK_BANK_0;
    set_bkg_tiles(8, 0, 4, 2, gate_map);
}

// M2 has one room. Nothing is banked until the later boss milestone.
// Hide the actors and freeze play before drawing once on the carpet.
static void dd_scorecard(UBYTE kills, UWORD stack, UBYTE round, UBYTE won) {
    const UBYTE *quip = dd_quips[won ? 8 : dd_excuse];
    UBYTE hundreds = 0, tens = 0;
    if (!won) dd_excuse = (dd_excuse + 1u) & 7u;
    while (stack >= 100u) { stack -= 100u; ++hundreds; }
    while (stack >= 10u) { stack -= 10u; ++tens; }

    VBK_REG = VBK_BANK_1;
    set_bkg_data(0, DD_HEADING_FIRST, dd_sheet_base);
    set_bkg_data(DD_HEADING_FIRST, 24, won ? dd_sheet_clear : dd_sheet_busted);
    set_bkg_tiles(2, 2, 16, 12, dd_sheet_attrs);
    VBK_REG = VBK_BANK_0;
    set_bkg_tiles(2, 2, 16, 12, dd_sheet_map);
    set_bkg_tile_xy(9, 6, won);
    set_bkg_tile_xy(16, 6, round);
    set_bkg_tile_xy(7, 7, kills);
    if (won) set_bkg_tiles(9, 7, 4, 1, dd_sheet_held);
    set_bkg_tile_xy(14, 7, hundreds);
    set_bkg_tile_xy(15, 7, tens);
    set_bkg_tile_xy(16, 7, (UBYTE)stack);
    dd_pair(7, hits);
    dd_pair(10, attempts);
    set_bkg_tile_xy(13, 9, elapsed / 100);
    dd_pair(14, elapsed % 100);
    set_bkg_tiles(3, 10, 14, 2, quip);
}

static void dd_summary(UBYTE kills, UWORD chips, UBYTE wave) {
    dd_scorecard(kills, chips, wave, FALSE);
}

static void dd_win(UBYTE kills, UWORD chips) {
    dd_scorecard(kills, chips, 2, TRUE);
}

#endif
