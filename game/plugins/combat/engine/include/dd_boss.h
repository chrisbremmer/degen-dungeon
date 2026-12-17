#ifndef DD_BOSS_H
#define DD_BOSS_H

#include <gb/gb.h>

enum { BANDIT_SPIN, BANDIT_TELL, BANDIT_VOLLEY, BANDIT_MARK, BANDIT_LAND, BANDIT_GLOW };
enum { BANDIT_CHERRIES = 1, BANDIT_SEVENS, BANDIT_BARS };

extern UWORD boss_hp;
extern UBYTE glow_timer, forced_reel, reel_result;
extern UBYTE boss_phase, boss_state, boss_timer, boss_jackpot;

void boss_init(void) BANKED;
void boss_update(void) BANKED;
void boss_hit(UBYTE amount) BANKED;

#endif
