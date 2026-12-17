#ifndef DD_STRESS_H
#define DD_STRESS_H

// Development-only load fixture. Native scene startup opts in via GBVM.
// Keep the real sprite, projectile, collision and HUD paths active without
// ending the measurement when a test actor reaches zero health.
UBYTE dd_stress;
static UBYTE stress_phase, sample_start, updates, cadence;

static void stress_init(void) {
    dd_stress = stress_phase = updates = cadence = 0;
}

static void stress_update(void) {
    UBYTE now = (UBYTE)sys_time;
    if (!updates) sample_start = now;
    if ((UBYTE)(now - sample_start) >= 60) {
        cadence = updates;
        updates = 0;
        sample_start = now;
    }
    ++updates;

    // Two Loaded Dice and two Card Sharps patrol in opposite pairs.
    UBYTE offset = stress_phase < 128 ? stress_phase : 255 - stress_phase;
    UBYTE facing = stress_phase < 128 ? DIR_DOWN : DIR_UP;
    for (UBYTE i = 1; i <= 4; ++i) {
        actor_t *a = &actors[i];
        UBYTE lower = (i == 2 || i == 4);
        UWORD step = ((UWORD)offset << 3);
        a->pos.y = lower ? PX_TO_SUBPX(100) - step : PX_TO_SUBPX(28) + step;
        actor_set_dir(a, lower ? (facing ^ 2) : facing, TRUE);
    }
    ++stress_phase;

    // Five horizontal lanes. Only launch into a free lane; wall collisions
    // and expiry return the original objects to GB Studio's five-slot pool.
    UBYTE lanes = 0;
    for (projectile_t *p = projectiles_active_head; p; p = p->next) {
        UBYTE lane = (SUBPX_TO_PX(p->pos.y) >> 4) - 2;
        lanes |= 1u << lane;
    }
    for (UBYTE lane = 0; lane != 5; ++lane) {
        if (lanes & (1u << lane)) continue;
        upoint16_t origin;
        UBYTE east = lane == 0 || lane == 1 || lane == 4;
        origin.x = east ? PX_TO_SUBPX(16) : PX_TO_SUBPX(128);
        origin.y = TILE16_TO_SUBPX(lane + 2);
        projectile_launch((lane & 1) ? CHIP_SLOT : 1, &origin, east ? ANGLE_RIGHT : ANGLE_LEFT);
    }
    dd_hud(hp, heat, cadence, TRUE);
}

#endif
