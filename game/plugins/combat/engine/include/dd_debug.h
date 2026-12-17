#ifndef DD_DEBUG_H
#define DD_DEBUG_H

// Development defaults. Change these values and rebuild the ROM.
// Set the seed to 0 for timing-based variation.
#define DD_FIXED_SEED 17
#define DD_CRITS_ON 0
#define DD_START_HEAT 0
#define DD_SHOW_DAMAGE 0
#define DD_FORCE_REEL 0  // Reserved for the boss. 0 random, 1 cherries, 2 sevens, 3 bars.

#if DD_START_HEAT < 0 || DD_START_HEAT > 5
#error "Heat must be between zero and five"
#endif
#if DD_FORCE_REEL < 0 || DD_FORCE_REEL > 3
#error "Unknown reel symbol"
#endif

#endif
