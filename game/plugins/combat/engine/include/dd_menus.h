#ifndef DD_MENUS_H
#define DD_MENUS_H

#include <gb/gb.h>

#define DD_PLAY 0
#define DD_TITLE 1
#define DD_BET 2
#define DD_CART 3
#define DD_ATTACK 4
#define DD_DASH 5
#define DD_BUILD 6
#define DD_SUMMARY 7
#define DD_ENDING 8
#define DD_SLOT 9
#define DD_REPLACE 10

extern UBYTE hp, max_hp, heat, room_number, bet_live, attack_slot, dash_slot;
extern UBYTE menu, choice, offer_mask, won, rooms_cleared, kills, replacing;
extern UWORD chips, best_cashout;

void dd_ending_tick(void) BANKED;
void dd_draw_menu(void) BANKED;
void dd_close_menu(void) BANKED;
void dd_prompt(void) BANKED;
void dd_unprompt(void) BANKED;

#endif
