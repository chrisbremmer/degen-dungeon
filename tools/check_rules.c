/* Run host-side boundary checks on the same rules compiled into the cartridge. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
typedef uint8_t UBYTE;
typedef uint16_t UWORD;
#include "../game/plugins/combat/engine/include/dd_route.h"
int main(void) {
    UBYTE a[6], b[6];
    shuffle(1,a);
    shuffle(2,b);
    assert(a[0] != b[0]);
    for (int seed=0; seed<256; seed++) {
        int mask = 0;
        shuffle(seed, a);
        for (int i=0; i<6; i++) mask |= 1 << a[i];
        assert(mask == 63);
    }
    int hp[3][2] = {{24,26},{32,34},{40,40}};
    for (int t=0;t<3;t++) for (int set=0;set<2;set++) {
        int total = 0;
        for (int w=0;w<2;w++) {
            int mask=0;
            for (int i=0;i<4;i++) {
                int id=encounters[t][set][w][i];
                if (!id) continue;
                assert(id<=7 && !(mask&(1<<id)));
                mask |= 1<<id;
                total += id==4 || id==5 ? 6 : 4;
            }
        }
        assert(total==hp[t][set]);
    }
    puts("PASS 256 permutations checked, seeds 1 and 2 differ, six health totals");
    return 0;
}
