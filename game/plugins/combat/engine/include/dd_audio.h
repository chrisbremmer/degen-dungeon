#ifndef DD_AUDIO_H
#define DD_AUDIO_H

#include <gb/gb.h>

#define SONG_TITLE 1
#define SONG_FLOOR 2
#define SONG_BOSS  3
#define SONG_BUST  4
#define SONG_WIN   5

#define SFX_SHOT   1
#define SFX_HIT    2
#define SFX_CRIT   3
#define SFX_HURT   4
#define SFX_DASH   5
#define SFX_KILL   6
#define SFX_DEAL   7
#define SFX_CHIP   8
#define SFX_BET    9
#define SFX_DOOR  10
#define SFX_REEL  11
#define SFX_JACKPOT 12
#define SFX_BET_WON 13
#define SFX_BET_LOST 14

void sound_init(void) BANKED;
void song(UBYTE id) BANKED;
void music_tick(void) BANKED;
void sfx(UBYTE id) BANKED;

#endif
