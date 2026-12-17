#pragma bank 255

#include "dd_boss.h"
#include "dd_audio.h"
#include "actor.h"
#include "combat.h"
#include "macro.h"
#include "dd_debug.h"
#include "dd_reel_tiles.h"
#include <rand.h>

// The scene reserves actors 1..3 for the shared critter pool. The lever
// and ingots each have one fixed animation with explicit poses.
#define LEVER actors[4]
#define BAR(i) actors[5 + (i)]
#define COIN_SLOT 1
#define REEL_BASE 62u
#define HP_FULL (REEL_BASE + 12u)
#define HP_EMPTY (REEL_BASE + 13u)

UWORD boss_hp;
UBYTE glow_timer, forced_reel = DD_FORCE_REEL, reel_result;
UBYTE boss_phase, boss_state, boss_timer, boss_jackpot;
static UBYTE volleys_left, reel_step, hp_segments, lever_flash;
static UBYTE carpet[3][2][4];
static const UBYTE warning[4] = {76,77,78,79};

static void pose(actor_t *a, UBYTE index) {
    actor_set_frames(a, index, index + 1u);
}

static void place(actor_t *a, UBYTE x, UBYTE y) {
    a->pos.x = PX_TO_SUBPX(x - 8);
    a->pos.y = PX_TO_SUBPX(y);
    a->flags &= ~(ACTOR_FLAG_HIDDEN | ACTOR_FLAG_DISABLED);
    activate_actor(a);
    pose(a, 0);
}

// 6 half-symbols make a circular strip. Each spin step advances 8px.
static void strip(UBYTE x, UBYTE step) {
    UBYTE top = REEL_BASE + step * 2;
    UBYTE bottom = (step == 5) ? REEL_BASE : top + 2;
    UBYTE cells[4];
    cells[0] = top;
    cells[1] = top + 1;
    cells[2] = bottom;
    cells[3] = bottom + 1;
    set_bkg_tiles(x, 2, 2, 2, cells);
}

static void roll_reels(void) {
    if (boss_timer & 3u) return;
    if (!(boss_timer & 7u)) sfx(SFX_REEL);
    if (++reel_step == 6) reel_step = 0;
    strip(6, reel_step);
    strip(9, (reel_step + 2) % 6);
    strip(12, (reel_step + 4) % 6);
}

static void start_spin(void) {
    boss_state = BANDIT_SPIN;
    boss_timer = boss_phase == 2 ? 40 : 60;
    reel_result = 0;
    roll_reels();
}

void boss_init(void) BANKED {
    boss_hp = 400;
    boss_phase = 1;
    boss_jackpot = glow_timer = lever_flash = reel_step = volleys_left = 0;
    place(&LEVER, 120, 56);
    // Bank 1 tiles 62..79 are above the menu's font. The machine's
    // meter spans x48..111. Each of the three reel windows is 16x16.
    VBK_REG = VBK_BANK_1;
    set_bkg_data(REEL_BASE, sizeof(reel_tiles) / 16u, reel_tiles);
    fill_bkg_rect(6, 0, 8, 1, 0x0b);
    for (UBYTE x = 6; x <= 12; x += 3) fill_bkg_rect(x, 2, 2, 2, 0x0b);
    VBK_REG = VBK_BANK_0;
    hp_segments = 8;
    fill_bkg_rect(6, 0, 8, 1, HP_FULL);
    start_spin();
}

// Keep all three tells visible on the background, even when sprites
// reach the scanline limit. Restore the exact tiles, flips and palettes.
static void shadows(UBYTE draw) {
    for (UBYTE i = 0; i < 3; ++i) {
        UBYTE x = SUBPX_TO_PX(BAR(i).pos.x) >> 3;
        UBYTE y = (SUBPX_TO_PX(BAR(i).pos.y) >> 3) - 1;
        VBK_REG = VBK_BANK_1;
        if (draw) {
            get_bkg_tiles(x, y, 2, 2, carpet[i][1]);
            fill_bkg_rect(x, y, 2, 2, 0x0b);
        } else set_bkg_tiles(x, y, 2, 2, carpet[i][1]);
        VBK_REG = VBK_BANK_0;
        if (draw) {
            get_bkg_tiles(x, y, 2, 2, carpet[i][0]);
            set_bkg_tiles(x, y, 2, 2, warning);
        } else set_bkg_tiles(x, y, 2, 2, carpet[i][0]);
    }
}

// Called from shared damage() with the final, already multiplied amount.
void boss_hit(UBYTE amount) BANKED {
    if (!boss_hp) return;
    boss_hp = amount < boss_hp ? boss_hp - amount : 0;
    if (!boss_hp && boss_state == BANDIT_MARK) shadows(FALSE);
    if (boss_hp <= 200) boss_phase = 2;
    while (hp_segments && boss_hp <= (hp_segments - 1u) * 50u) {
        --hp_segments;
        set_bkg_tile_xy(6 + hp_segments, 0, HP_EMPTY);
    }
    pose(&LEVER, 1);
    lever_flash = 2;
}

static UBYTE choose_result(void) {
    if (forced_reel >= 1 && forced_reel <= 3) return forced_reel;
    // Rejection avoids giving cherries an extra bucket.
    UBYTE roll;
    do { roll = rand(); } while (roll == 255);
    return 1u + roll % 3u;
}

static void show_result(UBYTE result) {
    if (boss_jackpot) sfx(SFX_JACKPOT);
    reel_result = result;
    boss_state = BANDIT_TELL;
    boss_timer = 24;
    for (UBYTE x = 6; x <= 12; x += 3) strip(x, (result - 1u) * 2u);
}

static void attack_end(void) {
    if (boss_jackpot) {
        boss_jackpot = FALSE;
        // Offset the current result by one or two, never zero.
        show_result(1u + (reel_result + (rand() & 1u)) % 3u);
    } else {
        boss_state = BANDIT_GLOW;
        glow_timer = 90;
    }
}

static void volley(void) {
    for (projectile_t *p = projectiles_active_head; p; p = p->next) {
        if (p->def.collision_group == COLLISION_GROUP_2) return;
    }
    if (!volleys_left) {
        attack_end();
        return;
    }
    upoint16_t origin = { PX_TO_SUBPX(72), PX_TO_SUBPX(56) };
    projectile_launch(COIN_SLOT, &origin, ANGLE_135DEG);
    projectile_launch(COIN_SLOT, &origin, ANGLE_DOWN);
    projectile_launch(COIN_SLOT, &origin, ANGLE_225DEG);
    --volleys_left;
}

static void mark_bars(void) {
    // The four rows under the cabinet contain 32 landing cells. One is
    // the player's current tile. Never stack bars or conceal the lever.
    UBYTE target[3];
    UBYTE column = (SUBPX_TO_PX(PLAYER.pos.x) + 8u) >> 4;
    UBYTE row = SUBPX_TO_PX(PLAYER.pos.y) >> 4;
    target[0] = (row - 3) * 8 + column - 1;
    for (UBYTE i = 1; i < 3; ++i) {
        UBYTE cell;
        do { cell = rand() & 31u; }
        while (cell == 6 || cell == target[0] || (i == 2 && cell == target[1]));
        target[i] = cell;
    }
    for (UBYTE i = 0; i < 3; ++i) {
        place(&BAR(i), 24 + 16 * (target[i] & 7), 56 + 16 * (target[i] >> 3));
    }
    boss_state = BANDIT_MARK;
    boss_timer = 40;
    shadows(TRUE);
}

static void land_bars(void) {
    shadows(FALSE);
    boss_state = BANDIT_LAND;
    boss_timer = 8;
    for (UBYTE i = 0; i < 3; ++i) {
        actor_t *a = &BAR(i);
        pose(a, 5);
        // A bar is an actor. Player damage gates invulnerability, and
        // crossing this tile never replenishes the Cold Read dash.
        if (bb_intersects(&a->bounds, &a->pos, &PLAYER.bounds, &PLAYER.pos)) player_hit(2);
    }
}

static void perform_attack(void) {
    if (reel_result == BANDIT_CHERRIES) {
        summon(2);
        attack_end();
    } else if (reel_result == BANDIT_SEVENS) {
        boss_state = BANDIT_VOLLEY;
        volleys_left = 3;
        volley();
    } else {
        mark_bars();
    }
}

void boss_update(void) BANKED {
    if (!boss_hp) return;
    switch (boss_state) {
        case BANDIT_SPIN:
            if (!--boss_timer) {
                boss_jackpot = boss_phase == 2 && !forced_reel && !(rand() & 3);
                show_result(choose_result());
            } else roll_reels();
            break;
        case BANDIT_TELL:
            if (!--boss_timer) perform_attack();
            break;
        case BANDIT_VOLLEY:
            volley();
            break;
        case BANDIT_MARK:
            if (!--boss_timer) land_bars();
            else {
                UBYTE frame = boss_timer <= 4 ? 3 : boss_timer <= 8 ? 2 : (boss_timer >> 2) & 1;
                for (UBYTE i = 0; i < 3; ++i) pose(&BAR(i), frame);
            }
            break;
        case BANDIT_LAND:
            if (!--boss_timer) {
                for (UBYTE i = 0; i < 3; ++i) deactivate_actor(&BAR(i));
                attack_end();
            } else if (boss_timer == 6) {
                for (UBYTE i = 0; i < 3; ++i) pose(&BAR(i), 4);
            }
            break;
        case BANDIT_GLOW:
            if (!--glow_timer) start_spin();
            break;
    }
    if (lever_flash) --lever_flash;
    else pose(&LEVER, glow_timer ? 2 + ((glow_timer >> 3) & 1) : 0);
}
