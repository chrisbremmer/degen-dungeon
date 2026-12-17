#ifndef DD_DEBUG_H
#define DD_DEBUG_H

// Release settings. The emulator suite selects fixed seeds and disables
// criticals in RAM for individual scenarios without modifying the ROM.
#define DD_FIXED_SEED 0
#define DD_CRITS_ON 1
#define DD_START_HEAT 0
#define DD_SHOW_DAMAGE 0
#define DD_FORCE_REEL 0  // 0 random, 1 cherries, 2 sevens, 3 bars.

#if DD_START_HEAT < 0 || DD_START_HEAT > 5
#error "Heat must be between zero and five"
#endif
#if DD_FORCE_REEL < 0 || DD_FORCE_REEL > 3
#error "Unknown reel symbol"
#endif

#endif
