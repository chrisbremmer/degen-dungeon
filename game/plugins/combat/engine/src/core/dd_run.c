#pragma bank 255
#include <rand.h>
#include "combat.h"
#include "actor.h"
#include "input.h"
#include "ui.h"
#include "system.h"
#include "dd_debug.h"
#include "dd_audio.h"
#include "dd_route.h"
#include "dd_economy.h"

#define DECLARE_SCENE(s) extern const void __bank_ ## s; extern const scene_t s
DECLARE_SCENE(scene_title);
DECLARE_SCENE(scene_floor1);
DECLARE_SCENE(scene_floor2);
DECLARE_SCENE(scene_floor3);
DECLARE_SCENE(scene_floor4);
DECLARE_SCENE(scene_floor5);
DECLARE_SCENE(scene_floor6);
DECLARE_SCENE(scene_bank);
DECLARE_SCENE(scene_result);
static const far_ptr_t scenes[] = {
    TO_FAR_PTR_T(scene_floor1), TO_FAR_PTR_T(scene_floor2), TO_FAR_PTR_T(scene_floor3),
    TO_FAR_PTR_T(scene_floor4), TO_FAR_PTR_T(scene_floor5), TO_FAR_PTR_T(scene_floor6),
    TO_FAR_PTR_T(scene_bank), TO_FAR_PTR_T(scene_title), TO_FAR_PTR_T(scene_result)
};
UBYTE fixed_seed = DD_FIXED_SEED;
UBYTE hp, max_hp, heat, room_number, bet_live, attack_slot, dash_slot;
UBYTE menu, choice, offer_mask, won, rooms_cleared, kills, replacing;
UWORD chips, best_cashout;
UBYTE dd_next, layout, tier, enemy_set, room_order[6];
far_ptr_t dd_destination;
extern UBYTE pause_state_update;
static UBYTE entering, reward_pending;

// Save only a bounded cash-out and its complement, away from the old boot test.
static volatile UWORD *const record = (volatile UWORD *)0xbff8u;
static void high_score(void) {
    ENABLE_RAM_MBC5;
    SWITCH_RAM_BANK(0, RAM_BANKS_ONLY);
    if (record[0] == 0xd505u && record[1] <= 999 && (record[1] ^ record[2]) == 0xffffu
        && record[1] > best_cashout) best_cashout = record[1];
    if (won && chips > best_cashout) {
        best_cashout = chips;
        record[1] = chips;
        record[2] = ~chips;
        record[0] = 0xd505u;
    }
}

static void travel(UBYTE destination) {
    dd_close_menu();
    menu = DD_PLAY;
    layout = destination;
    dd_destination = scenes[destination];
    dd_next = TRUE;
    pause_state_update = TRUE;
}

static void advance(void) {
    ++room_number;
    tier = room_number == 1 ? 0 : room_number < 4 ? 1 : 2;
    enemy_set = rand() & 1;
    travel(room_number == 6 ? 6 : room_order[room_number-1]);
}

static void begin(void) {
    UBYTE seed = fixed_seed ? fixed_seed : (UBYTE)sys_time;
    initrand(seed);
    shuffle(seed, room_order);
    hp = max_hp = 6;
    chips = 10;
    heat = DD_START_HEAT;
    room_number = rooms_cleared = kills = won = 0;
    attack_slot = dash_slot = bet_live = replacing = 0;
    advance();
}

void end_run(UBYTE win) BANKED {
    won = win;
    if (win) {
        rooms_cleared = 6;
        chips = chips > 949 ? 999 : chips + 50;
        high_score();
    }
    travel(8);
}

void screen_init(void) BANKED {
    reward_pending = FALSE;
    entering = TRUE;
    if (!room_number) layout = 7;
    menu = layout == 7 ? DD_TITLE : layout == 8 ? DD_SUMMARY : DD_PLAY;
    pause_state_update = menu != DD_PLAY;
    if (menu) PLAYER.flags |= ACTOR_FLAG_HIDDEN;
}

static void show(UBYTE mode) {
    pause_state_update = TRUE;
    menu = mode;
    choice = 0;
    dd_draw_menu();
}

static void resume_play(void) {
    dd_close_menu();
    menu = DD_PLAY;
    pause_state_update = FALSE;
}


static void offer(UBYTE kind, UBYTE swap) {
    sfx(SFX_DEAL);
    UBYTE slot = kind == DD_ATTACK ? attack_slot : dash_slot;
    offer_mask = 7;
    replacing = swap ? kind : 0;
    if (swap) offer_mask ^= 1u << (slot-1);
    choice = (offer_mask & 1) ? 0 : 1;
    menu = kind;
    pause_state_update = TRUE;
    dd_draw_menu();
}

static void select_boon(UBYTE mode) {
    sfx(SFX_DEAL);
    equip(mode == DD_ATTACK ? &attack_slot : &dash_slot, choice + 1);
    replacing = 0;
    resume_play();
}

static void reward_input(void) {
    if (menu == DD_REPLACE) {
        if (INPUT_A_PRESSED) {
            chips -= 10;
            select_boon(replacing);
        } else if (INPUT_B_PRESSED) {
            menu = replacing;
            dd_draw_menu();
        }
        return;
    }
    UBYTE count = menu == DD_SLOT ? 2 : 3;
    if (INPUT_UP_PRESSED || INPUT_DOWN_PRESSED) {
        choice = INPUT_UP_PRESSED ? (choice ? choice-1 : count-1) : (choice+1) % count;
        dd_draw_menu();
    } else if (INPUT_B_PRESSED) {
        if (menu == DD_SLOT) show(DD_CART);
        else if (replacing) {
            replacing = 0;
            show(DD_SLOT);
        }
    } else if (INPUT_A_PRESSED) {
        if (menu == DD_CART) {
            if (choice == 0 && !cocktail()) return;
            if (choice == 1) {
                if (chips >= 10 && (attack_slot || dash_slot)) show(DD_SLOT);
                return;
            }
            if (choice == 2) credit(10);
            sfx(choice == 2 ? SFX_CHIP : SFX_DEAL);
            resume_play();
        } else if (menu == DD_SLOT) {
            if (choice ? dash_slot : attack_slot) offer(choice ? DD_DASH : DD_ATTACK, TRUE);
        } else if (offer_mask & (1u << choice)) {
            if (replacing) {
                menu = DD_REPLACE;
                dd_draw_menu();
            } else select_boon(menu);
        }
    }
}

UBYTE collect(void) BANKED {
    if (!reward_pending) return FALSE;
    if (PLAYER.pos.x >= PX_TO_SUBPX(59) && PLAYER.pos.x <= PX_TO_SUBPX(85)
       && PLAYER.pos.y >= PX_TO_SUBPX(51) && PLAYER.pos.y <= PX_TO_SUBPX(77)) {
        reward_pending = FALSE;
        dd_unprompt();
        if (room_number == 1) offer(DD_ATTACK, FALSE);
        else if (room_number == 3) offer(DD_DASH, FALSE);
        else show(DD_CART);
    }
    return TRUE;
}

UBYTE screen_update(void) BANKED {
    if (entering) {
        entering = FALSE;
        if (menu) {
            win_pos_y = win_dest_pos_y = 144;
            if (menu == DD_TITLE) high_score();
            show(menu);
            return TRUE;
        }
    }
    switch (menu) {
        case DD_TITLE:
            if (INPUT_A_PRESSED) begin();
            break;
        case DD_SUMMARY:
            if (INPUT_A_PRESSED) {
                if (won) show(DD_ENDING);
                else travel(7);
            }
            break;
        case DD_ENDING:
            dd_ending_tick();
            if (INPUT_A_PRESSED) travel(7);
            break;
        case DD_BET:
            if (INPUT_A_PRESSED || INPUT_B_PRESSED) {
                if (INPUT_A_PRESSED) { take_bet(); sfx(SFX_BET); }
                advance();
            }
            break;
        case DD_CART: case DD_SLOT: case DD_ATTACK: case DD_DASH: case DD_REPLACE:
            reward_input();
            break;
        case DD_BUILD:
            if (INPUT_START_PRESSED || INPUT_B_PRESSED) resume_play();
            break;
        default:
            if (INPUT_START_PRESSED) show(DD_BUILD);
            else return FALSE;
    }
    return TRUE;
}

void cleared(void) BANKED {
    rooms_cleared = room_number;
    sfx(bet_live ? SFX_BET_WON : SFX_DOOR);
    pay_bet();
    reward_pending = TRUE;
    dd_prompt();
}

void leave(void) BANKED {
    if (room_number < 5 && chips >= 10) show(DD_BET);
    else advance();
}
