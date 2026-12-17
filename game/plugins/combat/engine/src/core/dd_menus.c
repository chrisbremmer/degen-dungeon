#pragma bank 255

#include <gb/cgb.h>
#include <string.h>
#include "dd_menus.h"
#include "dd_menu_tiles.h"
#include "interrupts.h"
#include "palette.h"

// Signed background tiles in bank 1. 62..65 belong to the room pickup,
// 72..79 to the north door, 80..127 to the bottom HUD.
#define TRIM 8u
#define RED 9u
#define GOLD 11u
#define PAPER 12u
#define FOCUS 13u
#define MUTED 14u
#define BLANK 37u
#define FLIP_X 32u
#define FLIP_Y 64u

// Preserve the engine palettes so fades still use the original artwork.
static const palette_color_t inks[] = {
    RGB(31,30,23), RGB(31,30,23), RGB(31,10,12), RGB(4,3,6),
    RGB(31,30,23), RGB(4,3,6),   RGB(20,4,9),   RGB(31,25,11),
    RGB(19,18,20), RGB(16,15,17), RGB(10,9,12),  RGB(4,3,6)
};

static UBYTE under[2][280], pickup[2][4];
static UBYTE open_menu, hidden, excuse;
static UBYTE glyphs[20], colors[20];
static const char * const attacks[] = {"EMPTY","SHARP EDGE","HEARTBREAKER","GOLD PLATED"};
static const char * const dashes[] = {"EMPTY","BUM RUSH","COLD READ","THE RAKE"};
static const char * const effect[][2] = {
    {"AT 3+ HEAT, SHOTS","PIERCE ENEMIES."},
    {"HIT: ENEMY SKIPS","ITS NEXT ATTACK."},
    {"HIT: GILD 1.5 SEC.","KILL IT: +3 CHIPS."},
    {"DASH THROUGH FOES","FOR 2 DAMAGE."},
    {"DASH THROUGH SHOTS","TO RESET DASH, +2."},
    {"DASH THROUGH FOES","TO STEAL 2 CHIPS."}
};

static UBYTE glyph(char c) {
    if (c >= 'A' && c <= 'Z') return c - 'A' + 10;
    if (c >= '0' && c <= '9') return c - '0';
    switch (c) {
        case '.': return 36;
        case '/': return 38;
        case ':': return 39;
        case '+': return 40;
        case '-': return 41;
        case '?': return 42;
        case ',': return 43;
    }
    return BLANK;
}

static void row(void) {
    memset(glyphs, BLANK, 20);
    memset(colors, PAPER, 20);
    glyphs[0] = glyphs[19] = M_SIDE;
    colors[0] = TRIM;
    colors[19] = TRIM | FLIP_X;
}

static void send_row(UBYTE y) {
    // Leave the full ornamental walls of the summary backdrop intact.
    UBYTE inset = menu == DD_SUMMARY ? 2 : 0;
    UBYTE width = inset ? 16 : 20;
    VBK_REG = VBK_ATTRIBUTES;
    set_bkg_tiles(inset, y, width, 1, colors + inset);
    VBK_REG = VBK_TILES;
    set_bkg_tiles(inset, y, width, 1, glyphs + inset);
}

static void text(UBYTE x, const char *s, UBYTE ink) {
    while (*s && x < 19) {
        glyphs[x] = glyph(*s++);
        colors[x++] = ink;
    }
}

static void center(const char *s, UBYTE ink) {
    text((20u - (UBYTE)strlen(s)) >> 1, s, ink);
}

static void number(UBYTE x, UWORD n, UBYTE ink) {
    glyphs[x] = n / 100u;
    glyphs[x+1] = (n / 10u) % 10u;
    glyphs[x+2] = n % 10u;
    colors[x] = colors[x+1] = colors[x+2] = ink;
}

static void border(UBYTE y, UBYTE flip) {
    memset(glyphs, M_RAIL, 20);
    memset(colors, TRIM | flip, 20);
    glyphs[0] = glyphs[19] = M_CORNER;
    colors[19] |= FLIP_X;
    send_row(y);
}

static void rule(void) {
    memset(glyphs+1, M_LINE, 18);
    memset(colors+1, TRIM, 18);
    glyphs[1] = glyphs[18] = M_SPARK;
}

static void heading(const char *s) {
    glyphs[2] = glyphs[17] = M_SPARK;
    center(s, GOLD);
}

static void title(void) {
    border(11, 0);
    row();
    text(1, "BEST CASH-OUT", PAPER);
    number(16, best_cashout, GOLD);
    send_row(12);
    row();
    send_row(13);
    heading("PRESS A");
    send_row(14);
    border(15, FLIP_Y);
}

static UBYTE option(UBYTE i, UBYTE enabled) {
    UBYTE ink = !enabled ? MUTED : i == choice ? FOCUS : PAPER;
    if (choice == i) {
        memset(colors+2, ink, 16);
        glyphs[2] = glyphs[17] = M_CURSOR;
        colors[17] |= FLIP_X;
    }
    return ink;
}

static void mark(UBYTE x, UBYTE suit, UBYTE ink) {
    if (!suit) return;
    glyphs[x] = M_SPADE + suit - 1;
    colors[x] = ink;
}

static void boon(UBYTE y) {
    UBYTE dash = menu == DD_DASH;
    if (y == 2) heading(dash ? "DASH BOON" : "ATTACK BOON");
    if (y == 3 || y == 9) rule();
    if (y == 4 || y == 6 || y == 8) {
        UBYTE i = (y - 4) >> 1;
        UBYTE ink = option(i, offer_mask & (1u << i));
        mark(3, i+1, ink);
        text(5, dash ? dashes[i+1] : attacks[i+1], ink);
    }
    if (y == 10 || y == 11) center(effect[choice + (dash ? 3 : 0)][y-10], PAPER);
    if (y == 13) center("UP/DOWN   A TAKE", GOLD);
}

static void cart(UBYTE y) {
    UBYTE full = hp >= max_hp;
    UBYTE slots = attack_slot || dash_slot;
    switch (y) {
        case 2: heading("BAR CART"); break;
        case 3: case 9: rule(); break;
        case 4: {
            UBYTE ink = option(0, !full && chips >= 15);
            text(3, "COCKTAIL", ink);
            text(13, full ? "FULL" : "  15", ink);
            break;
        }
        case 6: {
            UBYTE ink = option(1, chips >= 10 && slots);
            text(3, "RE-DEAL", ink);
            text(15, "10", ink);
            break;
        }
        case 8: {
            UBYTE ink = option(2, TRUE);
            text(3, "CASH", ink);
            text(13, "FREE", ink);
            break;
        }
        case 10:
            if (choice == 0) center(full ? "ALREADY AT MAX" : "HEAL ONE HEART", PAPER);
            if (choice == 1) center(slots ? "SWAP ONE BOON" : "NO BOONS YET", PAPER);
            if (choice == 2) center("GAIN 10 CHIPS", PAPER);
            break;
        case 11:
            if ((choice == 0 && chips < 15 && !full) || (choice == 1 && chips < 10 && slots))
                center("TOO FEW CHIPS", RED);
            break;
        case 13: center("UP/DOWN   A TAKE", GOLD); break;
    }
}

static void slots(UBYTE y) {
    if (y == 2) heading("RE-DEAL");
    if (y == 3 || y == 11) rule();
    if (y == 4 || y == 8) center(y == 4 ? "ATTACK" : "DASH", GOLD);
    if (y == 5 || y == 9) {
        UBYTE suit = y == 5 ? attack_slot : dash_slot;
        UBYTE ink = option(y == 5 ? 0 : 1, suit);
        mark(3, suit, ink);
        text(5, y == 5 ? attacks[suit] : dashes[suit], ink);
    }
    if (y == 12) center("A PICK   B BACK", PAPER);
}

static void replace(UBYTE y) {
    UBYTE dash = replacing == DD_DASH;
    if (y == 2) heading("REPLACE?");
    if (y == 3 || y == 11) rule();
    if (y == 5) center(dash ? dashes[dash_slot] : attacks[attack_slot], PAPER);
    if (y == 7) center("WITH", TRIM);
    if (y == 9) center(dash ? dashes[choice+1] : attacks[choice+1], GOLD);
    if (y == 12) center("A YES   B NO", PAPER);
}

static UBYTE pair(void) {
    return attack_slot == dash_slot ? attack_slot : 0;
}

static void side_bet(UBYTE y) {
    switch (y) {
        case 2: heading("SIDE BET"); break;
        case 3: case 11: rule(); break;
        case 5: center("BET 10: NO HITS?", PAPER); break;
        case 7: center("CLEAR UNHURT", PAPER); break;
        case 8: center(pair() == 3 ? "GET 40 CHIPS" : "GET 30 CHIPS", GOLD); break;
        case 10: center("ONE HIT LOSES 10", PAPER); break;
        case 12: center("A BET   B SKIP", GOLD); break;
    }
}

static void build(UBYTE y) {
    switch (y) {
        case 2: heading("ROOM 0"); glyphs[12] = room_number; break;
        case 3: case 8: rule(); break;
        case 4: center("CHIP FLICK", GOLD); break;
        case 5: case 6: {
            UBYTE suit = y == 5 ? attack_slot : dash_slot;
            text(1, y == 5 ? "ATK" : "DASH", TRIM);
            mark(5, suit, PAPER);
            text(7, y == 5 ? attacks[suit] : dashes[suit], suit ? PAPER : MUTED);
            break;
        }
        case 7:
            switch (pair()) {
                case 1: center("PAIR +1 SHOT DMG", GOLD); break;
                case 2: center("PAIR +1 MAX HEART", GOLD); break;
                case 3: center("PAIR 40 PAYOUT", GOLD); break;
                default: center("NO PAIR", MUTED); break;
            }
            break;
        case 9:
            text(2, "HEAT 0", PAPER);
            glyphs[7] = heat;
            text(9, "CHIPS", PAPER);
            number(15, chips, GOLD);
            break;
        case 10: center(bet_live ? "SIDE BET LIVE" : "NO SIDE BET", bet_live ? GOLD : MUTED); break;
        case 12: center("B RESUME", GOLD); break;
    }
}

static void summary(UBYTE y) {
    if (y == 2 || y == 3) {
        for (UBYTE i = 0; i != 14; ++i) {
            glyphs[3+i] = 52 + (y-2) * 14 + i;
            colors[3+i] = GOLD;
        }
    }
    if (y == 4 || y == 9) rule();
    if (y == 5) {
        text(3, "ROOMS CLEAR", PAPER);
        glyphs[16] = rooms_cleared;
        colors[16] = GOLD;
    }
    if (y == 6) {
        text(3, "KOS", PAPER);
        number(14, kills, GOLD);
    }
    if (y == 7) {
        text(3, won ? "BANKED" : "LOST", PAPER);
        number(14, chips, GOLD);
    }
    if (y == 8) {
        text(3, won ? "BEST" : "BANKED", PAPER);
        number(14, won ? best_cashout : 0, GOLD);
    }
    if (y == 10 || y == 11) {
        if (won) center(y == 10 ? "THE HOUSE" : "BLINKED FIRST.", PAPER);
        else center(excuses[excuse][y-10], PAPER);
    }
    if (y == 13) center(won ? "A CONTINUE" : "A AGAIN", GOLD);
}

static void ending(UBYTE y) {
    switch (y) {
        case 2: heading("DEBT PAID"); break;
        case 3: case 11: rule(); break;
        case 4: center("THE REGULAR", PAPER); break;
        case 5: center("EYES HIS STACK.", PAPER); break;
        case 8: center("THEN THE DOORS", PAPER); break;
        case 9: center("IN THE FLOOR.", PAPER); break;
        case 10: center("HE WALKS BACK IN.", GOLD); break;
        case 12: center("A AGAIN", PAPER); break;
    }
}

// Reuse the heading tiles after the scorecard. Look back at the chips,
// turn towards the doors, walk over and disappear through the floor.
static UBYTE ending_frame;

static void vignette(UBYTE x, UBYTE tile) {
    UBYTE cells[4] = {tile, tile+1, tile+2, tile+3};
    set_bkg_tiles(x, 6, 2, 2, cells);
}

void dd_ending_tick(void) BANKED {
    if (ending_frame >= 108) return;
    ++ending_frame;
    if (ending_frame == 36) vignette(9, 66);
    if (ending_frame >= 60 && ending_frame <= 90 && !(ending_frame % 6)) {
        UBYTE x = 10 + (ending_frame - 60) / 6;
        fill_bkg_rect(x-1, 6, 1, 2, BLANK);
        vignette(x, x & 1 ? 66 : 70);
    }
    if (ending_frame == 98) vignette(15, 74);
    if (ending_frame == 108) vignette(15, 58);
}

static UBYTE overlay(void) {
    return open_menu != DD_TITLE && open_menu != DD_SUMMARY && open_menu != DD_ENDING;
}

void dd_draw_menu(void) BANKED {
    if (!menu) return;
    if (!open_menu) {
        hidden = hide_sprites;
        hide_sprites = TRUE;
        HIDE_SPRITES;
        open_menu = menu;
        if (overlay()) {
            VBK_REG = VBK_TILES;
            get_bkg_tiles(0, 1, 20, 14, under[0]);
            VBK_REG = VBK_ATTRIBUTES;
            get_bkg_tiles(0, 1, 20, 14, under[1]);
        }
        set_bkg_palette(4, 3, inks);
        VBK_REG = VBK_BANK_1;
        set_bkg_data(0, sizeof(menu_font) / 16, menu_font);
        if (menu == DD_SUMMARY) set_bkg_data(52, 28, won ? menu_win : menu_loss);
        VBK_REG = VBK_BANK_0;
    }
    if (menu == DD_TITLE) {
        title();
        return;
    }
    border(1, 0);
    for (UBYTE y = 2; y <= 13; ++y) {
        row();
        switch (menu) {
            case DD_BET: side_bet(y); break;
            case DD_CART: cart(y); break;
            case DD_ATTACK: case DD_DASH: boon(y); break;
            case DD_BUILD: build(y); break;
            case DD_SUMMARY: summary(y); break;
            case DD_ENDING: ending(y); break;
            case DD_SLOT: slots(y); break;
            case DD_REPLACE: replace(y); break;
        }
        send_row(y);
    }
    border(14, FLIP_Y);
    if (menu == DD_ENDING) {
        ending_frame = 0;
        VBK_REG = VBK_BANK_1;
        set_bkg_data(54, 24, menu_finale);
        fill_bkg_rect(3, 6, 14, 2, GOLD);
        VBK_REG = VBK_BANK_0;
        vignette(3, 54);
        vignette(9, 62);
        vignette(15, 58);
    }
    if (menu == DD_SUMMARY && !won) excuse = (excuse+1) & 7;
    open_menu = menu;
}

void dd_close_menu(void) BANKED {
    if (!open_menu) return;
    if (overlay()) {
        VBK_REG = VBK_ATTRIBUTES;
        set_bkg_tiles(0, 1, 20, 14, under[1]);
        VBK_REG = VBK_TILES;
        set_bkg_tiles(0, 1, 20, 14, under[0]);
    }
    set_bkg_palette(4, 3, (const palette_color_t *)&BkgPalette[4]);
    hide_sprites = hidden;
    if (!hidden) SHOW_SPRITES;
    open_menu = DD_PLAY;
}

void dd_prompt(void) BANKED {
    static const UBYTE prize[] = {62, 63, 64, 65};
    VBK_REG = VBK_TILES;
    get_bkg_tiles(9, 7, 2, 2, pickup[0]);
    VBK_REG = VBK_ATTRIBUTES;
    get_bkg_tiles(9, 7, 2, 2, pickup[1]);
    set_bkg_data(62, 4, room_number == 1 || room_number == 3 ? menu_cards : menu_drink);
    fill_bkg_rect(9, 7, 2, 2, GOLD);
    VBK_REG = VBK_TILES;
    set_bkg_tiles(9, 7, 2, 2, prize);
}

void dd_unprompt(void) BANKED {
    VBK_REG = VBK_ATTRIBUTES;
    set_bkg_tiles(9, 7, 2, 2, pickup[1]);
    VBK_REG = VBK_TILES;
    set_bkg_tiles(9, 7, 2, 2, pickup[0]);
}
