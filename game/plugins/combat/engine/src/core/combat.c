#pragma bank 255

#include "combat.h"
#include "actor.h"
#include "data_manager.h"
#include "macro.h"
#include "input.h"
#include "events.h"
#include "dd_hud.h"
#include "dd_gate.h"
#include "dd_boss.h"
#include "dd_audio.h"
#include "dd_debug.h"
#include "dd_route.h"
#include <rand.h>
#include <string.h>

// One hardware pool. Slot 0 is Chip Flick, slot 1 is reserved for enemy cards.
#define CHIP_SLOT 0
#define CHIP_LIMIT 2

extern UBYTE adv_state, adv_next_state;
extern UBYTE pause_state_update;
UBYTE hurt_timer;

UBYTE spawn_timer, last_damage, enemies_alive;
UBYTE wave, wave_delay;
UBYTE gate_open;
UBYTE dd_hit_pause;

// Actor order is the same in each layout. Indices 1..3 are critters,
// 4..5 dice and 6..7 sharps. Index zero is reserved for the player.
#define POOL_SIZE 7
#define HEALTH_SCALE 1
typedef struct { UBYTE hp, phase, timer, angle, wait, blink, charmed, immune,
    gilded, raked, pierce, dashed, status; } foe_t;
foe_t foes[POOL_SIZE + 1];
UBYTE dash_invulnerable, cold_bonus;
extern UBYTE adv_dash_cooldown_timer;
UBYTE dd_tint[8];
UBYTE crit_enabled = DD_CRITS_ON, show_damage = DD_SHOW_DAMAGE;
static UBYTE piercing[MAX_PROJECTILES];
static UBYTE aim_direction;
static UBYTE fire_timer;
extern projectile_t projectiles[MAX_PROJECTILES];


extern projectile_t *projectiles_inactive_head;

static void spawn(UBYTE id, UBYTE x, UBYTE y) {
    actor_t *a = &actors[id];
    foe_t *f = &foes[id];
    memset(f, 0, sizeof(*f));
    f->hp = ((id == 4 || id == 5) ? 6 : 4) * HEALTH_SCALE;
    f->wait = rand() % 61;
    a->pos.x = PX_TO_SUBPX(x - 8);
    a->pos.y = PX_TO_SUBPX(y);
    a->flags &= ~(ACTOR_FLAG_HIDDEN | ACTOR_FLAG_DISABLED);
    activate_actor(a);
    actor_set_dir(a, DIR_DOWN, FALSE);
    ++enemies_alive;
}

void summon(UBYTE n) BANKED {
    for (UBYTE i = 1; i <= 3 && n; ++i) {
        if (foes[i].hp) continue;
        spawn(i, i == 1 ? 32 : i == 2 ? 80 : 136, i == 3 ? 88 : 64);
        foes[i].blink = 30;
        --n;
    }
}

static void spawn_wave(void) {
    spawn_timer = 31;
    const UBYTE *ids = encounters[tier][enemy_set][wave-1];
    spawn(ids[0], 32, 32);
    spawn(ids[1], 128, 32);
    spawn(ids[2], wave == 1 ? 80 : 32, wave == 1 ? 32 : 64);
    if (ids[3]) spawn(ids[3], wave == 1 ? 32 : 80, wave == 1 ? 64 : 32);
}

void dd_init(void) BANKED {
    screen_init();
    song(menu == DD_TITLE ? SONG_TITLE : menu == DD_SUMMARY ? (won ? SONG_WIN : SONG_BUST)
        : layout == 6 ? SONG_BOSS : SONG_FLOOR);
    if (!room_number || room_number == 1) cold_bonus = 0;
    memset(dd_tint, 0, sizeof(dd_tint));
    dd_hit_pause = last_damage = 0;
    wave = wave_delay = gate_open = 0;
    hurt_timer = enemies_alive = spawn_timer = 0;
    // Keep the pool out of the first scene repaint until the scripts finish.
    if (actors_len == POOL_SIZE + 1) {
        for (UBYTE i = 1; i <= POOL_SIZE; ++i) {
            memset(&foes[i], 0, sizeof(foe_t));
            actors[i].flags |= ACTOR_FLAG_HIDDEN | ACTOR_FLAG_DISABLED;
        }
        spawn_timer = 31;
    }
    if (!menu) dd_hud_init();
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
    // GB Studio's direction enum starts at down, its angles start at up.
    piercing[projectiles_inactive_head - projectiles] = attack_slot == 1 && heat >= 3;
    sfx(SFX_SHOT);
    projectile_launch(CHIP_SLOT, &PLAYER.pos, (UBYTE)((DIR_UP - aim_direction) * 64));
}

// Bit zero is the leftmost 16px cell of the carpet. check_layouts.py
// cross-checks these masks against GB Studio's 8px collision maps.
static const UBYTE obstacles[6][6] = {
    {0,0,0x24,0,0,0}, {0,4,0,0x40,6,0}, {0,0x20,0,4,0x60,0},
    {0,0,0x60,0x20,2,0}, {0,0x24,0,0,0x24,0}, {0,0,4,4,0x60,0}
};
static const UBYTE bit_at[] = {0,1,2,4,8,16,32,64,128};

static UBYTE blocked(UWORD x, UWORD y) {
    if (layout == 6) return FALSE;
    UBYTE cols = bit_at[(x + 32u) >> 9] | bit_at[(x + 479u) >> 9];
    const UBYTE *rows = obstacles[layout];
    return cols & (rows[((y - 224u) >> 9) - 1] | rows[((y + 223u) >> 9) - 1]);
}

// Move per axis so pursuers can slide along cover. A roll stops on contact.
static UBYTE move_enemy(actor_t *a, WORD x, WORD y) {
    UWORD nx = MIN(MAX(x, PX_TO_SUBPX(15)), PX_TO_SUBPX(129));
    UWORD ny = MIN(MAX(y, (layout == 6 ? 1760 : 736)), PX_TO_SUBPX(105));
    if (!blocked(nx, a->pos.y)) a->pos.x = nx;
    if (!blocked(a->pos.x, ny)) a->pos.y = ny;
    return x != a->pos.x || y != a->pos.y;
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
    move_enemy(enemy, enemy->pos.x + (dx < 0 ? -vx : vx),
               enemy->pos.y + (dy < 0 ? -vy : vy));
    actor_set_dir(enemy, facing, TRUE);
}

// Appendix A: contact and cards share the same gate and recovery.
void player_hit(UBYTE amount) BANKED {
    if (!hp || dash_invulnerable || hurt_timer) return;
    sfx(bet_live ? SFX_BET_LOST : SFX_HURT);
    heat = bet_live = 0;
    hp = hp > amount ? hp - amount : 0;
    hurt_timer = 60;
    adv_next_state = 2; // Adventure KNOCKBACK_STATE
    if (!hp) {
        pause_state_update = TRUE;
        PLAYER.flags |= ACTOR_FLAG_HIDDEN;
        // The projectile iterator may be visiting a card. Clear after it returns.
    }
}

#include "dd_attacks.h"

static void damage(UBYTE id, UBYTE amount, point16_t *direction);

void cold_read(void) BANKED {
    if (dash_slot != 2) return;
    adv_dash_cooldown_timer = 0;
    cold_bonus = 1;
}

static void cross_enemy(UBYTE i, foe_t *f) {
    if (dash_slot == 2 && f->phase == DD_ROLL) cold_read();
    if (f->dashed) return;
    f->dashed = TRUE;
    if (dash_slot == 1) {
        point16_t push = {0,0};
        if (PLAYER.dir == DIR_LEFT) push.x = -1;
        if (PLAYER.dir == DIR_RIGHT) push.x = 1;
        if (PLAYER.dir == DIR_UP) push.y = -1;
        if (PLAYER.dir == DIR_DOWN) push.y = 1;
        damage(i, 2, &push);
    } else if (dash_slot == 3 && !f->raked) {
        sfx(SFX_CHIP);
        f->raked = TRUE;
        chips = chips > 997 ? 999 : chips + 2;
    }
}

static void update_pool(void) {
    if (!wave) {
        wave = 1;
        spawn_wave();
    } else if (wave_delay && !--wave_delay) {
        wave = 2;
        spawn_wave();
    }
    if (spawn_timer) --spawn_timer;
    UBYTE end = layout == 6 ? 3 : POOL_SIZE;
    for (UBYTE i = 1; i <= end; ++i) {
        actor_t *a = &actors[i];
        if (!foes[i].hp) {
            if (a->flags & ACTOR_FLAG_ACTIVE) deactivate_actor(a);
            continue;
        }
        foe_t *f = &foes[i];
        if (f->immune) --f->immune;
        if (f->pierce) --f->pierce;
        if (f->gilded && !--f->gilded) f->status = 0;
        if (f->blink) {
            if (--f->blink & 4) a->flags |= ACTOR_FLAG_HIDDEN;
            else a->flags &= ~ACTOR_FLAG_HIDDEN;
            continue;
        }
        if (spawn_timer) {
            if ((spawn_timer - 1) & 4 && spawn_timer < 29) a->flags |= ACTOR_FLAG_HIDDEN;
            else a->flags &= ~ACTOR_FLAG_HIDDEN;
            continue;
        }
        if (!dash_invulnerable) f->dashed = FALSE;
        if (bb_intersects(&a->bounds, &a->pos, &PLAYER.bounds, &PLAYER.pos)) {
            if (dash_invulnerable) {
                cross_enemy(i, f);
                if (!f->hp) continue;
            } else player_hit(room_number >= 4 ? 2 : 1);
            if (!hp) return;
        }
        if (i < 4) chase(a, 16, FALSE);
        else if (i < 6) die_update(a, &foes[i]);
        else sharp_update(a, &foes[i]);
        dd_tint[i] = f->status;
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

void dd_update(void) BANKED {
    music_tick();
    if (screen_update()) {
        if (menu == DD_PLAY && !dd_next) dd_hud(hp, heat, show_damage ? last_damage : chips, bet_live);
        return;
    }
    if (!hp) {
        projectiles_init();
        end_run(FALSE);
        return;
    }
    if (hurt_timer) --hurt_timer;
    if (hurt_timer & 2) PLAYER.flags |= ACTOR_FLAG_HIDDEN;
    else PLAYER.flags &= ~ACTOR_FLAG_HIDDEN;
    if (adv_state == 1 && !dash_invulnerable) sfx(SFX_DASH);
    dash_invulnerable = (adv_state == 1); // DASH_STATE, including the eighth movement frame
    if (layout == 6) {
        if (!wave) {
            wave = 1;
            spawn_timer = 0;
            boss_init();
            dd_hud(hp, heat, show_damage ? last_damage : chips, bet_live);
            return;
        } else if (!boss_hp) {
            projectiles_init();
            for (UBYTE i = 1; i <= POOL_SIZE; ++i) {
                if (actors[i].flags & ACTOR_FLAG_ACTIVE) deactivate_actor(&actors[i]);
                foes[i].hp = 0;
            }
            enemies_alive = 0;
            end_run(TRUE);
            return;
        }
        if (foes[4].pierce) --foes[4].pierce;
        boss_update();
    }
    update_pool();
    dd_hud(hp, heat, show_damage ? last_damage : chips, bet_live);
    // Check only after the projectile pass that landed the final hit.
    // A simultaneous lethal card must settle as a bust before a clear.
    if (layout != 6 && hp && !enemies_alive && !wave_delay) {
        if (!gate_open) {
            gate_open = TRUE;
            projectiles_init();
            dd_clear_exit();
            cleared();
        }
        if (collect()) return;
        // The door replaces the centre of the top wall. Trigger when
        // the leading edge of the 14px body reaches its threshold.
        if (PLAYER.pos.y <= PX_TO_SUBPX(24) && PLAYER.pos.x >= PX_TO_SUBPX(64)
            && PLAYER.pos.x <= PX_TO_SUBPX(80) && INPUT_UP) leave();
        return;
    }
    if (hp) update_fire();
}

// Appendix A. Enemy damage, feedback and kill credit have one entry point.
static void damage(UBYTE id, UBYTE amount, point16_t *direction) {
    actor_t *enemy = &actors[id];
    foe_t *f = &foes[id];
    sfx(SFX_HIT);
    last_damage = amount;
    if (layout == 6 && id == 4) {
        boss_hit(amount);
        dd_hit_pause = 3;
        return;
    }
    f->hp = f->hp > amount ? f->hp - amount : 0;
    WORD x = enemy->pos.x, y = enemy->pos.y;
    if (direction->x) x += direction->x > 0 ? 128 : -128;
    if (direction->y) y += direction->y > 0 ? 128 : -128;
    move_enemy(enemy, x, y);
    actor_set_frames(enemy, 12, 13); // Hurt
    dd_hit_pause = 3;
    if (!f->hp) {
        sfx(SFX_KILL);
        ++kills;
        --enemies_alive;
        if (layout != 6 && !enemies_alive && wave == 1) {
            // Hit pause already accounts for three of the 30 display ticks.
            wave_delay = 30 - dd_hit_pause;
        }
        if (layout != 6) chips += f->gilded ? 4 : 1;
        if (chips > 999) chips = 999;
        memset(f, 0, sizeof(*f));
        dd_tint[id] = 0;
        if (heat < 5) ++heat;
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
    if (dd_next || !room_number) return TRUE;
    // The engine keeps projectiles moving behind the build card. Resolve
    // wall hits there, but don't inflict unseen damage on either side.
    if (menu == DD_BUILD) return FALSE;
    if (shot->def.collision_group == COLLISION_GROUP_2) {
        if (!hp) return TRUE;
        if (!bb_intersects(&shot->def.bounds, &shot->pos, &PLAYER.bounds, &PLAYER.pos)) return FALSE;
        if (dash_invulnerable) {
            cold_read();
            return FALSE;
        }
        player_hit(room_number >= 4 ? 2 : 1);
        return TRUE;
    }
    if (!hp || spawn_timer) return FALSE;
    UBYTE end = layout == 6 ? 4 : POOL_SIZE;
    for (UBYTE i = 1; i <= end; ++i) {
        UBYTE lever = layout == 6 && i == 4;
        actor_t *a = &actors[i];
        if ((lever ? !boss_hp : !foes[i].hp || foes[i].blink) || !bb_intersects(&shot->def.bounds, &shot->pos, &a->bounds, &a->pos)) continue;
        foe_t *f = &foes[i];
        UBYTE through = piercing[shot - projectiles];
        if (through && f->pierce) continue;
        UBYTE amount = (attack_slot == 1 && dash_slot == 1) ? 3 : 2;
        if (cold_bonus) { amount += 2; cold_bonus = 0; }
        if (crit_enabled && heat) {
            UBYTE roll;
            do { roll = rand(); } while (roll >= 200);
            if (roll % 100 < heat * 10) {
                amount *= 2;
                sfx(SFX_CRIT);
            }
        }
        if (lever && glow_timer) amount *= 2;
        damage(i, amount, &shot->delta_pos);
        if (lever) {
            if (!through) return TRUE;
            f->pierce = 20;
            continue;
        }
        if (f->hp) {
            if (attack_slot == 2 && !f->immune) {
                f->charmed = TRUE;
                f->status = 5;
            } else if (attack_slot == 3) {
                f->gilded = 90;
                f->status = 6;
            }
            dd_tint[i] = f->status;
            if (through) f->pierce = 20;
        }
        if (!through) return TRUE;
    }
    return FALSE;
}
