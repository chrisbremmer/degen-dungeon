"""Run the cartridge's Bandit state machine against stubbed display and actor I/O."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

ENGINE = Path(__file__).resolve().parents[1] / "game/plugins/combat/engine"
STUBS = """
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t UBYTE;
typedef uint16_t UWORD;
typedef struct {UWORD x,y;} upoint16_t;
typedef struct {upoint16_t pos; UBYTE flags, bounds, frame, active;} actor_t;
typedef struct projectile_t {
    struct {UBYTE collision_group;} def;
    struct projectile_t *next;
} projectile_t;
actor_t actors[8];
projectile_t coins[3], *projectiles_active_head;
#define BANKED
#define TRUE 1
#define FALSE 0
#define PLAYER actors[0]
#define ACTOR_FLAG_HIDDEN 1
#define ACTOR_FLAG_DISABLED 2
#define PX_TO_SUBPX(x) ((x) << 5)
#define SUBPX_TO_PX(x) ((x) >> 5)
#define COLLISION_GROUP_2 2
#define ANGLE_DOWN 128
#define ANGLE_135DEG 96
#define ANGLE_225DEG 160
#define VBK_BANK_0 0
#define VBK_BANK_1 1
#define sfx(id) ((void)0)
#define activate_actor(a) ((a)->active=1)
#define deactivate_actor(a) ((a)->active=0)
#define actor_set_frames(a,i,end) ((a)->frame=(i))
#define fill_bkg_rect(x,y,w,h,c) ((void)0)
#define get_bkg_tiles(x,y,w,h,d) ((void)0)
#define set_bkg_tiles(x,y,w,h,d) ((void)0)
#define set_bkg_data(x,y,d) ((void)0)
#define set_bkg_tile_xy(x,y,c) ((void)0)
#define bb_intersects(a,b,c,d) overlaps(b,d)
UBYTE VBK_REG, spawned, fired, hurt, seed;
static UBYTE overlaps(upoint16_t *a, upoint16_t *b) {
    return a->x == b->x && a->y == b->y;
}
static UBYTE rand(void) {seed=seed*109+89; return seed;}
static void summon(UBYTE count) {spawned+=count;}
static void player_hit(UBYTE n) {hurt+=n;}
static void projectile_launch(UBYTE slot,upoint16_t *pos,UBYTE dir) {
    assert(slot==1 && fired<3 && dir==96+32*fired);
    coins[fired].def.collision_group=2;
    coins[fired].next=projectiles_active_head;
    projectiles_active_head=&coins[fired++];
}
#include "dd_boss.c"
"""

CASES = """
static void ticks(int count) {while (count--) boss_update();}
static void start(UBYTE result) {
    forced_reel=result;
    boss_init();
    assert(boss_hp==400 && hp_segments==8 && !glow_timer);
    ticks(59);
    assert(boss_state==BANDIT_SPIN);
    ticks(1);
    assert(reel_result==result && boss_state==BANDIT_TELL);
    ticks(23);
    assert(boss_state==BANDIT_TELL);
    ticks(1);
}

int main(void) {
    PLAYER.pos.x=PX_TO_SUBPX(64);
    PLAYER.pos.y=PX_TO_SUBPX(88);
    start(BANDIT_CHERRIES);
    assert(spawned==2 && glow_timer==90);
    ticks(89);
    assert(glow_timer==1);
    ticks(1);
    assert(!glow_timer && boss_state==BANDIT_SPIN);
    puts("PASS Cherries summon two and expose a 90-frame lever window");

    start(BANDIT_SEVENS);
    for (int i=0; i<3; ++i) {
        assert(fired==3);
        ticks(32);
        assert(!glow_timer && fired==3);
        fired=0;
        projectiles_active_head=0;
        ticks(1);
    }
    assert(!fired && glow_timer==90);
    puts("PASS Sevens fire exactly three volleys, each gated by the previous one");

    start(BANDIT_BARS);
    for (int i=0; i<3; ++i) {
        assert(BAR(i).active);
        for (int j=0; j<i; ++j) assert(!overlaps(&BAR(i).pos,&BAR(j).pos));
    }
    ticks(39);
    assert(!hurt);
    ticks(1);
    assert(hurt==2);
    ticks(8);
    assert(glow_timer==90 && !BAR(0).active && !BAR(1).active && !BAR(2).active);
    puts("PASS Bars mark three unique tiles for 40 frames and damage once");

    boss_hit(199);
    assert(boss_phase==1 && hp_segments==5);
    boss_hit(1);
    assert(boss_phase==2 && hp_segments==4);
    forced_reel=0;
    ticks(90);
    assert(boss_timer==40);
    seed=3; // first random byte is divisible by four
    ticks(40);
    assert(boss_jackpot);
    UBYTE first=reel_result;
    for(int i=0;i<180 && boss_jackpot;i++) {
        fired=0;
        projectiles_active_head=0;
        ticks(1);
        assert(!glow_timer);
    }
    assert(first!=reel_result && boss_state==BANDIT_TELL);
    for(int i=0;i<180 && !glow_timer;i++) {
        fired=0;
        projectiles_active_head=0;
        ticks(1);
    }
    assert(glow_timer==90);
    boss_hit(255);
    assert(!boss_hp && !hp_segments);
    puts("PASS phase two at 200 HP, 40-frame spin, distinct Jackpot attacks, one glow");
}
"""

if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("gb/gb.h", "actor.h", "combat.h", "macro.h", "rand.h", "dd_audio.h"):
            (root/name).parent.mkdir(parents=True, exist_ok=True)
            (root/name).touch()
        source = root/"spec.c"
        source.write_text(STUBS + CASES)
        binary = root/"bandit"
        run(["cc", "-std=c99", "-I", root, "-I", ENGINE/"include", "-I",
             ENGINE/"src/core", source, "-o", binary], check=True)
        run([binary], check=True)
