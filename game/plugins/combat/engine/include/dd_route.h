#ifndef DD_ROUTE_H
#define DD_ROUTE_H

// Shuffle separately from combat RNG so a recorded title seed reproduces the route.
static void shuffle(UBYTE seed, UBYTE *order) {
    UBYTE i;
    for (i = 0; i < 6; ++i) order[i] = i;
    for (i = 5; i; --i) {
        seed = seed * 109u + 89u;
        UBYTE j = seed % (i + 1);
        UBYTE t = order[i];
        order[i] = order[j];
        order[j] = t;
    }
}

// One actor slot per entry. Alternating columns are waves one and two.
static const UBYTE encounters[3][2][2][4] = {
    {{{1,2,3,0}, {1,2,6,0}}, {{1,2,6,0}, {1,2,4,0}}},
    {{{4,5,1,0}, {6,7,1,2}}, {{6,7,4,0}, {4,5,1,2}}},
    {{{4,5,6,7}, {4,5,1,2}}, {{4,5,6,1}, {4,5,6,7}}}
};

#endif
