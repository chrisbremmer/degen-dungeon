#pragma bank 255

#include "dd_audio.h"

// CGB four-voice score. The engine's tracker and SFX sample slots stay
// idle. The main loop clocks this sequencer, never the LCD interrupt.
// Pitch indexes run C3..B6 on pulses and C2..B5 on the wave channel.
enum {
    REST,
    nC3, nCs3, nD3, nEb3, nE3, nF3, nFs3, nG3, nAb3, nA3, nBb3, nB3,
    nC4, nCs4, nD4, nEb4, nE4, nF4, nFs4, nG4, nAb4, nA4, nBb4, nB4,
    nC5, nCs5, nD5, nEb5, nE5, nF5, nFs5, nG5, nAb5, nA5, nBb5, nB5,
    nC6, nCs6, nD6, nEb6, nE6, nF6, nFs6, nG6, nAb6, nA6, nBb6, nB6
};
static const UWORD pitch[] = {
       0, 1046,1102,1155,1205,1253,1297,1339,1379,1417,1452,1486,1517,
    1547, 1575,1602,1627,1650,1673,1694,1714,1732,1750,1767,1783,
    1798, 1812,1825,1837,1849,1860,1871,1881,1890,1899,1907,1915,
    1923, 1930,1936,1943,1949,1954,1959,1964,1969,1974,1978,1982
};

// A 32-sample upright bass with a shallow second harmonic.
static const UBYTE upright[] = {
    0x89,0xbc,0xde,0xff,0xfe,0xdc,0xbb,0xa9,
    0x87,0x66,0x55,0x43,0x32,0x21,0x23,0x56
};

// Eight swing eighths, four walking bass notes and two offbeat answers.
typedef struct {
    UBYTE lead[8], bass[4], reply[2];
} measure_t;

// "On the House" - D minor, brushes and a late answer to the opening call.
static const measure_t lounge[] = {
    {{0,nA4,nC5,nD5,0,nF5,nE5,nD5}, {nD3,nA3,nC4,nA3}, {nF4,nC5}},
    {{nB4,0,0,nG4,0,nD5,0,nB4},   {nG3,nD4,nF4,nB3}, {nF4,nE4}},
    {{nC5,nE5,0,nG5,0,nE5,nD5,nB4}, {nC4,nG3,nE3,nG3}, {nG4,nB4}},
    {{nBb4,0,nA4,0,nG4,0,nE4,nCs4},{nA3,nE4,nG4,nCs4},{nCs5,nBb4}},
    {{nD4,nA4,nC5,nD5,0,nF5,nE5,nC5},{nD3,nF3,nA3,nC4}, {nF4,nA4}},
    {{nB4,0,0,nD5,0,nB4,0,nG4},   {nG3,nB3,nD4,nAb3},{nF4,nD4}},
    {{nA4,nBb4,nG4,nE4,0,nG4,nBb4,nA4},{nE3,nG3,nBb3,nE4},{nD4,nE4}},
    {{0,nCs5,nE5,0,0,nCs5,0,nA4}, {nA3,nE4,nBb3,nCs4},{nG4,nE4}}
};

// "Double or Nothing" - four-bar hook, ascending bridge, tonic turnaround.
static const measure_t floor_theme[] = {
    {{nD5,0,nA4,nC5,0,nD5,nF5,nE5}, {nD3,nF3,nA3,nC4}, {nF4,nC4}},
    {{0,nD5,0,nA4,nC5,0,nG4,nA4},  {nG3,nD4,nB3,nG3}, {nB4,nF4}},
    {{nBb4,nD5,0,nF5,0,nD5,nC5,nBb4},{nBb3,nF3,nA3,nBb3},{nA4,nF4}},
    {{nA4,0,nCs5,nE5,0,nG5,nE5,nCs5},{nA3,nE3,nG3,nCs4},{nG4,nBb4}},
    {{nD5,0,nA4,nC5,0,nD5,nF5,nA5}, {nD3,nA3,nC4,nCs4},{nF4,nE4}},
    {{nG5,0,0,nE5,nC5,nD5,nE5,0},  {nC4,nG3,nE3,nC3}, {nBb4,nG4}},
    {{nF5,nD5,0,nC5,0,nBb4,nA4,nG4},{nBb3,nD4,nF4,nBb3},{nF4,nD4}},
    {{0,nA4,0,nE5,0,nCs5,nC5,nA4}, {nA3,nG3,nE3,nCs3},{nE4,nG4}},
    {{nBb4,0,nD5,0,nF5,0,nA5,0},  {nBb3,nA3,nG3,nF3},{nD4,nA4}},
    {{nG5,0,0,nD5,0,nBb4,0,nG4},  {nG3,nBb3,nD4,nE4},{nF4,nBb4}},
    {{nA4,0,nC5,0,nE5,0,nG5,0},   {nA3,nG3,nF3,nE3}, {nC4,nG4}},
    {{nF5,0,nE5,nC5,0,nA4,nG4,nF4}, {nF3,nA3,nC4,nD4}, {nE4,nA4}},
    {{nG4,nA4,nBb4,0,nD5,nE5,nF5,0},{nG3,nBb3,nD4,nE4},{nD4,nF4}},
    {{nAb5,0,nF5,nD5,0,nB4,0,nD5}, {nAb3,nB3,nD4,nF4},{nF4,nB4}},
    {{nE5,nD5,nCs5,nA4,0,nE5,nG5,nBb5},{nA3,nE4,nG4,nCs4},{nE4,nG4}},
    {{nA5,0,0,0,0,nCs5,nE5,nCs5},{nA3,nBb3,nA3,nCs4},{nG4,nE4}}
};

// "Last Spin" - tighter eighths and a chromatically descending bass.
static const measure_t machine[] = {
    {{nD5,nA4,nD5,nF5,nE5,nD5,nA4,nC5}, {nD3,nD4,nA3,nD4}, {nF4,nA4}},
    {{nCs5,nA4,nCs5,nE5,nG5,nE5,nCs5,0},{nCs3,nCs4,nA3,nCs4},{nG4,nE4}},
    {{nC5,nA4,nC5,nE5,nF5,nA5,nF5,nE5}, {nC3,nC4,nG3,nC4}, {nE4,nG4}},
    {{nB4,0,nD5,0,nF5,0,nAb5,nA5},   {nB3,nB3,nF3,nAb3},{nD4,nF4}},
    {{nBb5,nA5,nF5,nD5,nBb4,nD5,nF5,nA5},{nBb3,nBb3,nF3,nBb3},{nD4,nA4}},
    {{nG5,nD5,nBb4,nG4,0,nBb4,nD5,nF5},{nG3,nG3,nD4,nE4},{nBb4,nF4}},
    {{nE5,nG5,nE5,nCs5,nBb4,nG4,nE4,nCs4},{nA3,nE3,nG3,nBb3},{nG4,nE4}},
    {{nD4,nE4,nF4,nAb4,nA4,nC5,nCs5,0},{nD3,nF3,nAb3,nA3},{nA3,nG4}}
};

static const measure_t busted[] = {
    {{nD5,nCs5,nC5,0,nB4,nBb4,nA4,0},{nD4,nC4,nB3,nA3},{nF4,nE4}},
    {{nG4,0,nCs4,0,nD4,0,0,0},       {nG3,nA3,nD3,0},{nE4,nF3}}
};
static const measure_t payout[] = {
    {{nD4,nFs4,nA4,nD5,nFs5,nA5,nD6,0},{nD3,nFs3,nA3,nD4},{nA4,nFs5}},
    {{nB5,0,nD6,nB5,nA5,0,nFs5,nE5},{nG3,nB3,nD4,nB3},{nG4,nD5}},
    {{nD5,nE5,nFs5,nA5,nB5,nCs6,nD6,0},{nA3,nE4,nA3,nCs4},{nG4,nE5}},
    {{nFs6,0,nE6,0,nD6,0,0,0},{nD3,nA3,nD4,0},{nA4,nFs5}}
};

typedef struct {
    const measure_t *bars;
    UBYTE count, onbeat, offbeat, loop;
} tune_t;
#define TUNE(score,a,b,repeats) {score,sizeof(score) / sizeof(measure_t),a,b,repeats}
static const tune_t tunes[] = {
    {0,0,0,0,0},
    TUNE(lounge,12,7,1),
    TUNE(floor_theme,9,6,1),
    TUNE(machine,6,6,1),
    TUNE(busted,11,9,0),
    TUNE(payout,7,6,0)
};

static UBYTE audio_ready, tune, bar_index, beat, ticks_left, bass_gate;
static UBYTE effect, effect_step, fx_wait;

void sound_init(void) BANKED {
    NR52_REG = 0x80;
    NR50_REG = 0x77;
    NR51_REG = 0xff;
    NR30_REG = 0;
    for (UBYTE i = 0; i < 16; ++i) AUD3WAVE[i] = upright[i];
    NR30_REG = 0x80;
    NR32_REG = NR12_REG = NR22_REG = NR42_REG = 0;
    audio_ready = TRUE;
    tune = effect = bass_gate = 0;
}

void song(UBYTE id) BANKED {
    if (!audio_ready) sound_init();
    if (id == tune || id > SONG_WIN) return;
    tune = id;
    beat = ticks_left = bar_index = bass_gate = effect = 0;
    NR32_REG = NR12_REG = NR22_REG = NR42_REG = 0;
}

static void noise(UBYTE timbre, UBYTE env) {
    NR41_REG = 0;
    NR42_REG = env;
    NR43_REG = timbre;
    NR44_REG = 0x80;
}

static void pulse(UBYTE note, UBYTE duty, UBYTE env) {
    UWORD hz = pitch[note];
    NR10_REG = 0;
    NR11_REG = duty;
    NR12_REG = env;
    NR13_REG = (UBYTE)hz;
    NR14_REG = (hz >> 8) | 0x80;
}

// Channel 1 and noise punctuate hits. Retriggered low-priority shots
// never overwrite a higher-priority accent before its second note.
typedef struct {
    UBYTE note[3], delay, envelope, duty, timbre, volume, priority;
} cue_t;
static const cue_t cues[] = {
    {{0,0,0},0,0,0,0,0,0},
    {{nA5,nD5,0}, 2,0x71,0x00,0x22,0x31,1}, // chip flick
    {{nG3,nD3,0}, 3,0x81,0x80,0x46,0x71,2}, // impact
    {{nD5,nA5,nE6},3,0x92,0x40,0x25,0x61,3}, // critical
    {{nE4,nC4,nG3},5,0xb2,0x80,0x55,0xa2,5}, // hurt
    {{0,0,0},   7,0,0,0x33,0x82,2},       // dash
    {{nG4,nBb4,nD5},3,0x82,0x40,0x4a,0x81,4},// kill
    {{0,0,0},   4,0,0,0x12,0x51,1},       // card deal
    {{nA5,nD6,0}, 4,0x72,0x40,0,0,2},        // chip gain
    {{nF5,nA5,nC6},4,0x72,0x80,0,0,3},       // wager
    {{nA4,nD5,nA5},4,0x82,0x40,0x5a,0x61,3}, // door
    {{nD4,0,0},  2,0x61,0x40,0x2b,0x51,1}, // reel tick
    {{nD6,nA5,nD6},4,0x82,0x40,0x17,0x61,3}, // jackpot
    {{nD5,nFs5,nD6},5,0x82,0x40,0x15,0x51,5}, // side bet won
    {{nEb4,nD4,nA3},6,0x72,0x80,0x45,0x51,5} // side bet lost
};

static void accent(void) {
    const cue_t *cue = &cues[effect];
    UBYTE note = cue->note[effect_step++];
    if (note) pulse(note, cue->duty, cue->envelope);
    fx_wait = cue->delay;
}

void sfx(UBYTE id) BANKED {
    if (!id || id > SFX_BET_LOST) return;
    if (effect && cues[effect].priority > cues[id].priority) return;
    effect = id;
    effect_step = 0;
    if (cues[id].volume) noise(cues[id].timbre, cues[id].volume);
    accent();
}

void music_tick(void) BANKED {
    if (effect && !--fx_wait) {
        if (effect_step >= 3 || !cues[effect].note[effect_step]) effect = 0;
        else accent();
    }
    if (bass_gate && !--bass_gate) NR32_REG = 0;
    if (!tune || ticks_left) {
        if (ticks_left) --ticks_left;
        return;
    }
    const tune_t *t = &tunes[tune];
    if (bar_index == t->count) {
        if (t->loop) bar_index = 0;
        else {
            tune = 0;
            return;
        }
    }
    const measure_t *m = &t->bars[bar_index];
    UBYTE note = m->lead[beat];
    if (note) {
        UWORD hz = pitch[note];
        NR21_REG = tune == SONG_TITLE ? 0x80 : 0x40;
        NR22_REG = tune == SONG_TITLE ? 0x54 : (tune >= SONG_BUST ? 0x83 : 0x62);
        NR23_REG = (UBYTE)hz;
        NR24_REG = (hz >> 8) | 0x80;
    }
    if (!(beat & 1)) {
        note = m->bass[beat >> 1];
        if (note) {
            UWORD hz = pitch[note];
            NR32_REG = 0x40;
            NR33_REG = (UBYTE)hz;
            NR34_REG = (hz >> 8) | 0x80;
            bass_gate = t->onbeat + 2;
        }
    }
    if (!effect) {
        if (beat == 1 || beat == 5) pulse(m->reply[beat >> 2], 0x80, 0x42);
        if (beat == 0 || beat == 4) noise(0x64,0x51);
        else if (beat == 2 || beat == 6) noise(0x34,0x41);
        else if (tune != SONG_BUST) noise(0x14,0x21);
    }
    ticks_left = ((beat & 1) ? t->offbeat : t->onbeat) - 1;
    if (++beat == 8) {
        beat = 0;
        ++bar_index;
    }
}
