#pragma bank 255

#include "combat.h"
#include "actor.h"
#include "macro.h"
#include "input.h"
#include "dd_hud.h"
#include "dd_debug.h"
#include <rand.h>

// One hardware pool. Slot 0 is Chip Flick, slot 1 is reserved for enemy cards.
#define CHIP_SLOT 0
#define CHIP_LIMIT 2

extern UBYTE adv_state, adv_next_state;
extern UBYTE pause_state_update;
static UBYTE hurt_timer;
static UBYTE hp, heat;
static UBYTE spawn_timer, practice_delay;
static UBYTE enemy_hp, last_damage;
UBYTE dd_hit_pause;
#define CRITTER actors[1]
static UWORD chips;
static UBYTE dash_invulnerable;
static UBYTE aim_direction;
static UBYTE fire_timer;

#include "dd_stress.h"

void dd_init(void) BANKED {
    stress_init();
    dd_hit_pause = last_damage = 0;
    enemy_hp = 4;
    practice_delay = 0;
    spawn_timer = 30;
    CRITTER.pos.y = PX_TO_SUBPX(100);
    hurt_timer = 0;
    hp = 6;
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
    if (shots_alive() >= CHIP_LIMIT) return;
    // GB Studio's direction enum starts at down, its angles start at up.
    projectile_launch(CHIP_SLOT, &PLAYER.pos, (UBYTE)((DIR_UP - aim_direction) * 64));
}

// Chase on the open carpet. All coordinates use 32 subpixels per pixel.
static void approach(actor_t *enemy) {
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
    WORD vx = ((x >> 1) << 4) / (distance >> 1);
    WORD vy = ((y >> 1) << 4) / (distance >> 1);
    enemy->pos.x += dx < 0 ? -vx : vx;
    enemy->pos.y += dy < 0 ? -vy : vy;
    actor_set_dir(enemy, facing, TRUE);
}

static void update_critter(void) {
    if (!enemy_hp) {
        CRITTER.flags |= ACTOR_FLAG_HIDDEN;
        if (--practice_delay) return;
        // Reuse the one practice actor. Choose the far side horizontally
        // so a fresh spawn cannot overlap the player or a doorway.
        CRITTER.pos.x = PLAYER.pos.x < PX_TO_SUBPX(72) ? PX_TO_SUBPX(120) : PX_TO_SUBPX(24);
        CRITTER.pos.y = (rand() & 1) ? PX_TO_SUBPX(32) : PX_TO_SUBPX(96);
        actor_set_dir(&CRITTER, CRITTER.pos.y < PLAYER.pos.y ? DIR_DOWN : DIR_UP, FALSE);
        enemy_hp = 4;
        spawn_timer = 30;
        return;
    }
    if (spawn_timer) {
        --spawn_timer;
        if (spawn_timer & 4) CRITTER.flags |= ACTOR_FLAG_HIDDEN;
        else CRITTER.flags &= ~ACTOR_FLAG_HIDDEN;
        return;
    }
    approach(&CRITTER);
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
        projectiles_init();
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
    if (dd_stress) {
        stress_update();
        update_fire();
        return;
    }
    if (!hp) return;
    if (hurt_timer) --hurt_timer;
    if (hurt_timer & 2) PLAYER.flags |= ACTOR_FLAG_HIDDEN;
    else PLAYER.flags &= ~ACTOR_FLAG_HIDDEN;
    dash_invulnerable = (adv_state == 1); // DASH_STATE, including the eighth movement frame
    if (!spawn_timer && enemy_hp && bb_intersects(&CRITTER.bounds, &CRITTER.pos, &PLAYER.bounds, &PLAYER.pos)) {
        player_hit(1);
    }
    update_critter();
    dd_hud(hp, heat, DD_SHOW_DAMAGE ? last_damage : chips, FALSE);
    if (hp) update_fire();
}

// Appendix A. Enemy damage, feedback and kill credit have one entry point.
static void damage(actor_t *enemy, UBYTE amount, point16_t *direction) {
    last_damage = amount;
    enemy_hp = enemy_hp > amount ? enemy_hp - amount : 0;
    WORD x = enemy->pos.x, y = enemy->pos.y;
    if (direction->x) x += direction->x > 0 ? 128 : -128;
    if (direction->y) y += direction->y > 0 ? 128 : -128;
    // Clamp the 14px body against the four walls of the practice room.
    enemy->pos.x = MIN(MAX(x, PX_TO_SUBPX(15)), PX_TO_SUBPX(129));
    enemy->pos.y = MIN(MAX(y, PX_TO_SUBPX(23)), PX_TO_SUBPX(105));
    actor_set_frames(enemy, 12, 13); // Hurt
    dd_hit_pause = 3;
    if (!enemy_hp) {
        practice_delay = 60;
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
    if (hp && !spawn_timer && enemy_hp && bb_intersects(&shot->def.bounds, &shot->pos, &CRITTER.bounds, &CRITTER.pos)) {
        UBYTE amount = 2;
#if DD_CRITS_ON
        // Reject the incomplete bucket so each percentage is equally likely.
        UBYTE roll;
        do { roll = rand(); } while (roll >= 200);
        if (roll % 100 < heat * 10) amount *= 2;
#endif
        damage(&CRITTER, amount, &shot->delta_pos);
        return TRUE;
    }
    return FALSE;
}
