#pragma bank 255

#include "combat.h"
#include "actor.h"
#include "data_manager.h"
#include "macro.h"
#include "input.h"
#include "events.h"
#include "dd_hud.h"
#include "dd_summary.h"
#include "dd_debug.h"
#include "dd_route.h"
#include <rand.h>

// One hardware pool. Slot 0 is Chip Flick, slot 1 is reserved for enemy cards.
#define CHIP_SLOT 0
#define CHIP_LIMIT 2

extern UBYTE adv_state, adv_next_state;
extern UBYTE pause_state_update;
static UBYTE hurt_timer;
static UBYTE hp, heat;
static UBYTE spawn_timer, last_damage, enemies_alive;
static UBYTE drill, wave, wave_delay, kills;
static UBYTE finished, gate_open;
UBYTE room_order[6], tier, enemy_set;
UBYTE dd_hit_pause;

// Actor order is the same in each layout. Indices 1..3 are critters,
// 4..5 dice and 6..7 sharps. Index zero is reserved for the player.
#define POOL_SIZE 7
#define HEALTH_SCALE 1
typedef struct { UBYTE hp, phase, timer, angle, wait; } foe_t;
static foe_t foes[POOL_SIZE + 1];
static UWORD chips;
static UBYTE dash_invulnerable;
static UBYTE aim_direction;
static UBYTE fire_timer;
extern projectile_t projectiles[MAX_PROJECTILES];
static UBYTE sampled[MAX_PROJECTILES];

#include "dd_stress.h"

static void spawn(UBYTE id, UBYTE x, UBYTE y) {
    actor_t *a = &actors[id];
    foe_t *f = &foes[id];
    f->hp = ((id == 4 || id == 5) ? 6 : 4) * HEALTH_SCALE;
    f->phase = f->timer = f->angle = 0;
    f->wait = rand() % 61;
    a->pos.x = PX_TO_SUBPX(x - 8);
    a->pos.y = PX_TO_SUBPX(y);
    a->flags &= ~(ACTOR_FLAG_HIDDEN | ACTOR_FLAG_DISABLED);
    activate_actor(a);
    actor_set_dir(a, DIR_DOWN, FALSE);
    ++enemies_alive;
}

static void spawn_wave(void) {
    spawn_timer = 31;
    if (drill == J_B) {
        spawn(4, 80, 24);
        return;
    }
    if (drill == J_DOWN) {
        spawn(6, 80, 24);
        return;
    }
    if (drill == J_RIGHT) {
        spawn(6, 32, 32);
        spawn(7, 128, 32);
        foes[6].wait = foes[7].wait = 60;
        return;
    }
    // Teach the opening shot, then put the second wave's threat on
    // the flank so that the same firing line cannot cover both waves.
    const UBYTE *ids = encounters[tier][enemy_set][wave-1];
    spawn(ids[0], wave == 1 ? 32 : 80, wave == 1 ? 40 : 32);
    spawn(ids[1], 128, 40);
    spawn(ids[2], wave == 1 ? 80 : 32, wave == 1 ? 32 : 56);
    if (ids[3]) spawn(ids[3], 32, 64);
}

void dd_init(void) BANKED {
    stress_init();
    dd_hit_pause = last_damage = 0;
    wave = wave_delay = kills = drill = finished = gate_open = 0;
    attempts = hits = 0;
    elapsed = 0;
    hurt_timer = enemies_alive = spawn_timer = 0;
    // Keep the pool out of the first scene repaint until the scripts finish.
    if (actors_len == POOL_SIZE + 1) {
        for (UBYTE i = 1; i <= POOL_SIZE; ++i) {
            foes[i].hp = 0;
            actors[i].flags |= ACTOR_FLAG_HIDDEN | ACTOR_FLAG_DISABLED;
        }
        spawn_timer = 31;
    }
    hp = 6;
    shuffle(DD_FIXED_SEED, room_order);
    tier = 0;
    initrand(DD_FIXED_SEED ? DD_FIXED_SEED : DIV_REG);
    heat = DD_START_HEAT;
    chips = 10;
    dd_hud_init();
    dash_invulnerable = FALSE;
    aim_direction = DIR_DOWN;
    fire_timer = 0;
}

static UBYTE shots_alive(void) {
    UBYTE count = 0;
    for (projectile_t *p = projectiles_active_head; p; p = p->next) {
        if (p->def.collision_group == COLLISION_GROUP_3) count++;
    }
    return count;
}

static void flick(void) {
    if (shots_alive() >= CHIP_LIMIT || !projectiles_inactive_head) return;
    // Tag the actual slot. A slow 20th chip can hit after the 21st launches.
    sampled[projectiles_inactive_head - projectiles] = attempts < 20;
    if (attempts < 20) ++attempts;
    // GB Studio's direction enum starts at down, its angles start at up.
    projectile_launch(CHIP_SLOT, &PLAYER.pos, (UBYTE)((DIR_UP - aim_direction) * 64));
}

// Chase on the open carpet. All coordinates use 32 subpixels per pixel.
static void clamp_enemy(actor_t *a) {
    a->pos.x = MIN(MAX((WORD)a->pos.x, PX_TO_SUBPX(15)), PX_TO_SUBPX(129));
    a->pos.y = MIN(MAX((WORD)a->pos.y, PX_TO_SUBPX(23)), PX_TO_SUBPX(105));
}

static void chase(actor_t *enemy, UBYTE speed, UBYTE retreat) {
    WORD dx = PLAYER.pos.x - enemy->pos.x;
    WORD dy = PLAYER.pos.y - enemy->pos.y;
    UWORD x = dx < 0 ? -dx : dx;
    UWORD y = dy < 0 ? -dy : dy;
    UBYTE facing = x > y ? (dx < 0 ? DIR_LEFT : DIR_RIGHT) : (dy < 0 ? DIR_UP : DIR_DOWN);
    // A cheap length estimate keeps diagonal pursuit close to 30 px/s.
    UWORD distance = x > y ? x + (y >> 1) : y + (x >> 1);
    if (distance <= 16) {
        actor_set_anim_idle(enemy);
        return;
    }
    WORD vx = ((x >> 1) * speed) / (distance >> 1);
    WORD vy = ((y >> 1) * speed) / (distance >> 1);
    if (retreat) { vx = -vx; vy = -vy; }
    enemy->pos.x += dx < 0 ? -vx : vx;
    enemy->pos.y += dy < 0 ? -vy : vy;
    clamp_enemy(enemy);
    actor_set_dir(enemy, facing, TRUE);
}

// Appendix A: contact and cards share the same gate and recovery.
static void player_hit(UBYTE amount) {
    if (!hp || dash_invulnerable || hurt_timer) return;
    hp = hp > amount ? hp - amount : 0;
    heat = 0;
    hurt_timer = 60;
    adv_next_state = 2; // Adventure KNOCKBACK_STATE
    if (!hp) {
        pause_state_update = TRUE;
        PLAYER.flags |= ACTOR_FLAG_HIDDEN;
        // The projectile iterator may be visiting a card. Clear after it returns.
    }
}

#include "dd_attacks.h"

static void update_pool(void) {
    if (!wave) {
        room_start = sys_time;
        wave = 1;
        drill = joypads.joy0 & (J_B | J_DOWN | J_RIGHT | J_UP);
        if (drill & (drill - 1)) drill = 0;
        enemy_set = drill != J_UP;
        spawn_wave();
    } else if (wave_delay && !--wave_delay) {
        wave = 2;
        spawn_wave();
    }
    if (spawn_timer) --spawn_timer;
    // Force both Sharps to finish winding up with all three slots full.
    if (drill == J_RIGHT && !spawn_timer && foes[6].wait == 90 && foes[6].phase == DD_READY && !card_count()) {
        upoint16_t origin = { PX_TO_SUBPX(16), PX_TO_SUBPX(40) };
        for (UBYTE j = 0; j < 3; ++j) {
            projectile_launch(1, &origin, ANGLE_RIGHT);
            origin.y += PX_TO_SUBPX(16);
        }
    }
    for (UBYTE i = 1; i <= POOL_SIZE; ++i) {
        actor_t *a = &actors[i];
        if (!foes[i].hp) {
            if (a->flags & ACTOR_FLAG_ACTIVE) deactivate_actor(a);
            continue;
        }
        if (spawn_timer) {
            if ((spawn_timer - 1) & 4 && spawn_timer < 29) a->flags |= ACTOR_FLAG_HIDDEN;
            else a->flags &= ~ACTOR_FLAG_HIDDEN;
            continue;
        }
        if (bb_intersects(&a->bounds, &a->pos, &PLAYER.bounds, &PLAYER.pos)) {
            player_hit(1);
            if (!hp) return;
        }
        if (i < 4) chase(a, 16, FALSE);
        else if (i < 6) die_update(a, &foes[i]);
        else sharp_update(a, &foes[i]);
    }
}

static void update_fire(void) {
    // The Adventure interaction override consumes A in frame_joy.
    // Read the raw held state so release starts a fresh tap immediately.
    if (!(joypads.joy0 & J_A)) return;
    if (INPUT_A_PRESSED || !fire_timer) {
        aim_direction = PLAYER.dir;
    } else if (--fire_timer) return;
    flick();
    fire_timer = 16;
}

static void finish_room(void) {
    finished = pause_state_update = TRUE;
    PLAYER.flags |= ACTOR_FLAG_HIDDEN;
    for (UBYTE i = 1; i <= POOL_SIZE; ++i) deactivate_actor(&actors[i]);
    projectiles_init();
    // Point A at this scene's Start script until the next scene load.
    input_slots[4] = input_slots[7];
    dd_hud(hp, heat, chips, FALSE);
    if (hp) dd_win(kills, chips);
    else dd_summary(kills, chips, wave);
}

void dd_update(void) BANKED {
    if (finished) return;
    if (dd_stress) {
        stress_update();
        update_fire();
        return;
    }
    if (wave && !gate_open && elapsed < 999) {
        // Include hit pauses, exclude time spent walking to the exit.
        if ((UWORD)(sys_time - room_start) >= 60) {
            room_start += 60;
            ++elapsed;
        }
    }
    if (!hp) {
        finish_room();
        return;
    }
    if (hurt_timer) --hurt_timer;
    if (hurt_timer & 2) PLAYER.flags |= ACTOR_FLAG_HIDDEN;
    else PLAYER.flags &= ~ACTOR_FLAG_HIDDEN;
    dash_invulnerable = (adv_state == 1); // DASH_STATE, including the eighth movement frame
    update_pool();
    dd_hud(hp, heat, DD_SHOW_DAMAGE ? last_damage : chips, FALSE);
    // Check only after the projectile pass that landed the final hit.
    // A simultaneous lethal card must settle as a bust before a clear.
    if (hp && !enemies_alive && !wave_delay) {
        if (!gate_open) {
            gate_open = TRUE;
            projectiles_init();
            dd_clear_exit();
        }
        // The door replaces the centre of the top wall. Trigger when
        // the leading edge of the 14px body reaches its threshold.
        if (PLAYER.pos.y <= PX_TO_SUBPX(24) && PLAYER.pos.x >= PX_TO_SUBPX(64)
            && PLAYER.pos.x <= PX_TO_SUBPX(80) && INPUT_UP) finish_room();
        return;
    }
    if (hp) update_fire();
}

// Appendix A. Enemy damage, feedback and kill credit have one entry point.
static void damage(UBYTE id, UBYTE amount, point16_t *direction) {
    actor_t *enemy = &actors[id];
    foe_t *f = &foes[id];
    last_damage = amount;
    f->hp = f->hp > amount ? f->hp - amount : 0;
    WORD x = enemy->pos.x, y = enemy->pos.y;
    if (direction->x) x += direction->x > 0 ? 128 : -128;
    if (direction->y) y += direction->y > 0 ? 128 : -128;
    enemy->pos.x = x;
    enemy->pos.y = y;
    clamp_enemy(enemy);
    actor_set_frames(enemy, 12, 13); // Hurt
    dd_hit_pause = 3;
    if (!f->hp) {
        ++kills;
        --enemies_alive;
        if (!enemies_alive && wave == 1 && (!drill || drill == J_UP)) {
            // Hit pause already accounts for three of the 30 display ticks.
            wave_delay = 30 - dd_hit_pause;
        }
        f->phase = f->timer = f->wait = f->angle = 0;
        if (heat < 5) ++heat;
        if (chips < 999) ++chips;
    }
}

// Each 8px projectile is centered in its 16px frame. Check the leading
// corners each frame, including the launch frame next to a wall.
UBYTE dd_impact(projectile_t *shot) BANKED {
    UBYTE left = SUBPX_TO_TILE(shot->pos.x + PX_TO_SUBPX(4));
    UBYTE right = SUBPX_TO_TILE(shot->pos.x + PX_TO_SUBPX(12) - 1);
    UBYTE top = SUBPX_TO_TILE(shot->pos.y - PX_TO_SUBPX(4));
    UBYTE bottom = SUBPX_TO_TILE(shot->pos.y + PX_TO_SUBPX(4) - 1);
    if (shot->delta_pos.x) {
        UBYTE x = shot->delta_pos.x > 0 ? right : left;
        if (tile_col_test_range_y(COLLISION_ALL, x, top, bottom)) return TRUE;
    }
    if (shot->delta_pos.y) {
        UBYTE y = shot->delta_pos.y > 0 ? bottom : top;
        if (tile_col_test_range_x(COLLISION_ALL, y, left, right)) return TRUE;
    }
    if (dd_stress) return FALSE;
    if (shot->def.collision_group == COLLISION_GROUP_2) {
        if (!hp) return TRUE;
        if (dash_invulnerable || !bb_intersects(&shot->def.bounds, &shot->pos, &PLAYER.bounds, &PLAYER.pos)) return FALSE;
        player_hit(1);
        return TRUE;
    }
    if (!hp || spawn_timer) return FALSE;
    for (UBYTE i = 1; i <= POOL_SIZE; ++i) {
        actor_t *a = &actors[i];
        if (!foes[i].hp || !bb_intersects(&shot->def.bounds, &shot->pos, &a->bounds, &a->pos)) continue;
        UBYTE amount = 2;
#if DD_CRITS_ON
        // Reject the incomplete bucket so each percentage is equally likely.
        UBYTE roll;
        do { roll = rand(); } while (roll >= 200);
        if (roll % 100 < heat * 10) amount *= 2;
#endif
        if (sampled[shot - projectiles]) ++hits;
        damage(i, amount, &shot->delta_pos);
        return TRUE;
    }
    return FALSE;
}
