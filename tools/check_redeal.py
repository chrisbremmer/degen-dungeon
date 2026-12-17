"""Use the ROM's reward menus to form pairs, back out, and replace a boon.

The fixtures in check_run skip enemy waves and walk to the reward or exit.
All equipment, bets, heals, payments and menu changes use button input.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from check_combat import expect
from check_hits import health
from check_run import Game
from check_screens import label

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m4.gbc"
PLAY, BET, CART, ATTACK, DASH, BUILD, SLOT, REPLACE = 0, 2, 3, 4, 5, 6, 9, 10
SPADES, HEARTS, DIAMONDS = 1, 2, 3


def centered(t, y, text):
    label(t.g, (20-len(text))//2, y, text)


def loadout(t, attack, dash, chips):
    expect((t.read("attack_slot"), t.read("dash_slot"), t.read("chips")),
           (attack, dash, chips), "equipped suits and stack")


def hearts(t, count):
    expect((t.read("hp"), t.read("max_hp")), (2*count, 2*count), "health and maximum")
    expect(health(t.g), 6, "first three hearts lit")
    image = t.g.screen.image
    first = image.crop((0, 128, 16, 144))
    fourth = image.crop((48, 128, 64, 144))
    if count == 4:
        expect(fourth.tobytes() == first.tobytes(), True, "full fourth heart on HUD")
    else:
        expect(len(fourth.getcolors()), 1, "fourth heart removed from HUD")


def build(t, description):
    t.key("start")
    t.mode(BUILD)
    centered(t, 7, description)
    t.key("b")
    t.mode(PLAY)


def advance(t, room, payout=None):
    t.exit()
    t.mode(BET)
    centered(t, 8, f"GET {payout or 30} CHIPS")
    chips = t.read("chips")
    t.key("a" if payout else "b", 105)
    t.mode(PLAY)
    expect(t.read("room_number"), room, "room")
    expect(t.read("bet_live"), int(bool(payout)), "bet accepted or skipped")
    expect(t.read("chips"), chips - (10 if payout else 0), "stake")


def offer(t, slot, suit):
    t.clear()
    t.mode(slot)
    centered(t, 2, "ATTACK BOON" if slot == ATTACK else "DASH BOON")
    t.key("b")
    t.mode(slot)  # A mandatory empty slot cannot be skipped.
    t.key("down" if suit == HEARTS else "up")
    expect(t.read("choice"), suit-1, "highlighted suit")
    t.key("a")
    t.mode(PLAY)


def form_pair(t, suit):
    t.key("a", 100)
    offer(t, ATTACK, suit)
    loadout(t, suit, 0, 10)
    advance(t, 2)
    t.clear()
    t.mode(CART)
    # Room 2 has only an Attack boon. Test the exact 10-chip boundary.
    t.key("down")
    t.key("a")
    t.mode(SLOT)
    t.key("down")
    t.key("a")
    t.mode(SLOT)
    loadout(t, suit, 0, 10)
    t.key("b")
    t.mode(CART)
    t.key("up")
    t.key("a")
    t.mode(PLAY)
    loadout(t, suit, 0, 20)
    advance(t, 3)
    hearts(t, 3)
    offer(t, DASH, suit)
    loadout(t, suit, suit, 20)


def select_swap(t, slot, old):
    t.mode(CART)
    t.key("down")
    t.key("a")
    t.mode(SLOT)
    if slot == DASH:
        t.key("down")
    t.key("a")
    t.mode(slot)
    # The existing suit must not charge or silently replace itself.
    t.key("down" if old == HEARTS else "up")
    t.key("a")
    t.mode(slot)
    t.key("up" if old == HEARTS else "down")
    expect(t.read("choice"), SPADES-1, "replacement suit")
    t.key("a")
    t.mode(REPLACE)
    centered(t, 2, "REPLACE?")
    centered(t, 9, "SHARP EDGE" if slot == ATTACK else "BUM RUSH")


def heart_pair(path):
    t = Game(path)
    try:
        form_pair(t, HEARTS)
        hearts(t, 4)
        build(t, "PAIR +1 MAX HEART")
        advance(t, 4)
        hearts(t, 4)
        t.clear()
        select_swap(t, ATTACK, HEARTS)
        centered(t, 5, "HEARTBREAKER")
        for screen in (ATTACK, SLOT, CART):
            t.key("b")
            t.mode(screen)
            loadout(t, HEARTS, HEARTS, 20)
            hearts(t, 4)
        select_swap(t, ATTACK, HEARTS)
        t.key("a")
        t.mode(PLAY)
        loadout(t, SPADES, HEARTS, 10)
        hearts(t, 3)
        build(t, "NO PAIR")
        print("PASS Hearts adds a visible fourth heart. B backs out free. Re-deal caps HP at 6")
    finally:
        t.close()


def diamond_pair(path):
    t = Game(path)
    try:
        form_pair(t, DIAMONDS)
        build(t, "PAIR 40 PAYOUT")
        advance(t, 4, 40)
        t.clear()
        loadout(t, DIAMONDS, DIAMONDS, 50)
        select_swap(t, DASH, DIAMONDS)
        centered(t, 5, "THE RAKE")
        t.key("a")
        t.mode(PLAY)
        loadout(t, DIAMONDS, SPADES, 40)
        build(t, "NO PAIR")
        advance(t, 5, 30)
        t.clear()
        loadout(t, DIAMONDS, SPADES, 60)
        print("PASS Diamonds pays 40. Replacing Dash costs 10 and restores the 30-chip payout")
    finally:
        t.close()


def insufficient(path):
    t = Game(path)
    try:
        t.key("a", 100)
        offer(t, ATTACK, HEARTS)
        advance(t, 2)
        t.put(chips=9)
        t.clear()
        t.mode(CART)
        t.key("down")
        expect(t.m[1, 0x9800 + 6*32 + 3], 14, "greyed Re-deal")
        centered(t, 11, "TOO FEW CHIPS")
        t.key("a")
        t.mode(CART)
        loadout(t, HEARTS, 0, 9)
        t.key("down")
        t.key("a")
        t.mode(PLAY)
        loadout(t, HEARTS, 0, 19)
        print("PASS Re-deal is disabled at 9 chips. Cash remains available")
    finally:
        t.close()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    rom = parser.parse_args().rom
    print(rom.name, sha256(rom.read_bytes()).hexdigest())
    heart_pair(rom)
    diamond_pair(rom)
    insufficient(rom)
