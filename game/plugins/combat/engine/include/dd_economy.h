#ifndef DD_ECONOMY_H
#define DD_ECONOMY_H
// Slots use the suit numbers printed on the offer cards.
#define SPADES 1
#define HEARTS 2
#define DIAMONDS 3
static UBYTE pair(UBYTE suit) {
    return attack_slot == suit && dash_slot == suit;
}

static void credit(UBYTE amount) {
    chips += amount;
    if (chips > 999) chips = 999;
}

static void take_bet(void) {
    if (chips < 10 || bet_live) return;
    chips -= 10;
    bet_live = TRUE;
}

static void pay_bet(void) {
    if (bet_live) credit(pair(DIAMONDS) ? 40 : 30);
    bet_live = FALSE;
}

static void lose_heat(void) {
    heat = bet_live = 0;
}

static UBYTE cocktail(void) {
    if (hp >= max_hp || chips < 15) return FALSE;
    chips -= 15;
    hp += 2;
    if (hp > max_hp) hp = max_hp;
    return TRUE;
}

static void equip(UBYTE *slot, UBYTE suit) {
    *slot = suit;
    if (pair(HEARTS)) {
        if (max_hp == 6) hp += 2;
        max_hp = 8;
    } else {
        max_hp = 6;
        if (hp > max_hp) hp = max_hp;
    }
}
#endif
