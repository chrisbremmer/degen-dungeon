#ifndef DD_ATTACKS_H
#define DD_ATTACKS_H

// Included by combat.c after the pool, chase and wall helpers. One update
// is one simulation frame. Spawn blinks and hit pauses freeze these clocks.
enum { DD_READY, DD_TELL, DD_ROLL, DD_STUN, DD_THROW };

// Compare projections onto cardinal and diagonal axes without floating
// point. The diagonal wins if (x + y) / sqrt(2) exceeds both x and y.
// Use visible pixel positions so every squared value fits in a word.
static UBYTE aim_octant(actor_t *a) {
    WORD dx = SUBPX_TO_PX(PLAYER.pos.x) - SUBPX_TO_PX(a->pos.x);
    WORD dy = SUBPX_TO_PX(PLAYER.pos.y) - SUBPX_TO_PX(a->pos.y);
    UBYTE x = dx < 0 ? -dx : dx;
    UBYTE y = dy < 0 ? -dy : dy;
    UBYTE span = x + y;
    UWORD diagonal = (UWORD)span * span;
    if (diagonal <= 2u * y * y) return dy < 0 ? ANGLE_UP : ANGLE_DOWN;
    if (diagonal <= 2u * x * x) return dx < 0 ? ANGLE_LEFT : ANGLE_RIGHT;
    if (dx < 0) return dy < 0 ? ANGLE_315DEG : ANGLE_225DEG;
    return dy < 0 ? ANGLE_45DEG : ANGLE_135DEG;
}

// A roll is 16 steps of 96 subpixels. A diagonal component rounds to 68.
// The heading is locked when the die begins shaking, even if the player
// crosses it or knocks it back before the roll.
static UBYTE roll_step(actor_t *a, UBYTE angle) {
    WORD step = (angle & 32u) ? 68 : 96;
    UWORD x = a->pos.x;
    UWORD y = a->pos.y;
    if (angle & 127u) x += angle < ANGLE_DOWN ? step : -step;
    if ((angle & 127u) != ANGLE_RIGHT)
        y += angle > ANGLE_RIGHT && angle < ANGLE_LEFT ? step : -step;
    return move_enemy(a, x, y);
}

static UBYTE skip_attack(foe_t *f) {
    if (!f->charmed) return FALSE;
    f->charmed = f->wait = f->status = 0;
    f->immune = 180;
    return TRUE;
}

static void die_update(actor_t *a, foe_t *f) {
    if (f->phase == DD_READY && f->wait >= 90 && !skip_attack(f)) {
        f->angle = aim_octant(a);
        f->phase = DD_TELL;
        f->timer = 24;
        f->wait = 0;
    }
    ++f->wait; // The 90-frame interval includes shake, roll and stun.
    if (f->phase == DD_TELL) {
        --f->timer;
        UBYTE frame = (f->timer % 6u < 3u) ? 14 : 13;
        actor_set_frames(a, frame, frame + 1);
        if (!f->timer) {
            f->phase = DD_ROLL;
            f->timer = 16;
        }
    } else if (f->phase == DD_ROLL) {
        --f->timer;
        UBYTE frame = (f->timer & 4u) ? 15 : 16;
        actor_set_frames(a, frame, frame + 1);
        if (roll_step(a, f->angle) || !f->timer) {
            f->phase = DD_STUN;
            f->timer = 30;
        }
    } else if (f->phase == DD_STUN) {
        actor_set_frames(a, 17, 18);
        if (!--f->timer) f->phase = DD_READY;
    } else {
        chase(a, 11, FALSE);
    }
}

// Count the actual pool on each launch. A second Sharp in the same frame
// sees any card just thrown by the first one.
static UBYTE card_count(void) {
    UBYTE count = 0;
    for (projectile_t *p = projectiles_active_head; p; p = p->next) {
        if (p->def.collision_group == COLLISION_GROUP_2) ++count;
    }
    return count;
}

static void sharp_update(actor_t *a, foe_t *f) {
    // 90 frames between the throw and the next 30-frame windup.
    if (f->phase == DD_READY && f->wait >= 90 && !skip_attack(f)) {
        f->phase = DD_TELL;
        f->timer = 30;
    }
    if (f->phase == DD_TELL) {
        actor_set_frames(a, 13, 14);
        if (f->timer) {
            --f->timer;
            return;
        }
        if (card_count() >= 3) return; // Hold the raised arm until a slot opens.
        projectile_launch(1, &a->pos, aim_octant(a));
        f->phase = DD_THROW;
        f->timer = 6;
        f->wait = 0;
    }
    ++f->wait;
    if (f->phase == DD_THROW) {
        actor_set_frames(a, 14, 15);
        if (!--f->timer) f->phase = DD_READY;
    } else {
        UBYTE x = SUBPX_TO_PX(DISTANCE(PLAYER.pos.x, a->pos.x));
        UBYTE y = SUBPX_TO_PX(DISTANCE(PLAYER.pos.y, a->pos.y));
        if (x * x + y * y < 48 * 48) chase(a, 16, TRUE);
        else actor_set_anim_idle(a);
    }
}
#endif
