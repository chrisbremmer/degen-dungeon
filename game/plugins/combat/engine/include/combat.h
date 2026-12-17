#ifndef DD_COMBAT_H
#define DD_COMBAT_H
#include "projectiles.h"

void dd_init(void) BANKED;
void dd_update(void) BANKED;
UBYTE dd_impact(projectile_t *shot) BANKED;
#endif
