#ifndef DD_COMBAT_H
#define DD_COMBAT_H
#include "projectiles.h"
#include "bankdata.h"
#include "dd_menus.h"

extern UBYTE dd_hit_pause, dd_next, layout, tier, enemy_set;
extern far_ptr_t dd_destination;
void dd_init(void) BANKED;
void dd_update(void) BANKED;
UBYTE dd_impact(projectile_t *shot) BANKED;
void summon(UBYTE n) BANKED;
void player_hit(UBYTE amount) BANKED;
void cold_read(void) BANKED;
extern UBYTE dash_invulnerable;
void screen_init(void) BANKED;
UBYTE screen_update(void) BANKED;
void end_run(UBYTE win) BANKED;
void cleared(void) BANKED;
UBYTE collect(void) BANKED;
void leave(void) BANKED;
#endif
