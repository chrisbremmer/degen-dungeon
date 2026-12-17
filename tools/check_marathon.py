"""Ten consecutive assisted wins on one emulated cartridge.

Fixed seed per run and criticals off, per the development test rules. The
only combat fixture is the formation at the beginning of each ordinary
wave. Reposition the existing, full-HP enemies once in a clear firing lane.
Their AI, shots, damage, deaths, rewards and the entire boss encounter
run in the ROM. The player, menus and doors use only joypad input.

Timeouts catch stalls. This does not measure hardware frame pacing or
substitute for the human ten-run Chromatic check.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from pathlib import Path

from check_boons import Combat
from check_combat import expect
from check_screens import label, lettering, wait_for

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m6.gbc"
PLAY, TITLE, BET, CART, ATTACK, DASH, BUILD, SUMMARY, ENDING = range(9)
ATTACKS = ("EMPTY", "SHARP EDGE", "HEARTBREAKER", "GOLD PLATED")
DASHES = ("EMPTY", "BUM RUSH", "COLD READ", "THE RAKE")
BUILDS = [*product(range(1, 4), repeat=2), (1, 1)]
SEEDS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)


def screen(t, mode, x, y, word):
    wait_for(t.g, lambda: t.read("menu") == mode and lettering(t.g.screen.image, x, y, word),
             word, 240)
    t.tick(10)  # Finish the menu redraw and any transition.
    t.mode(mode)


def go_up(t, check, what):
    t.g.button_press("up")
    try:
        t.until(check, 120, what)
    finally:
        t.g.button_release("up")
    t.tick(2)


def clear_floor(t, room, attack, dash, wager, stack):
    t.until(lambda: t.read("wave") == 1 and not t.read("spawn_timer"), 180, "first wave")
    expect(t.read("room_number"), room, "room")
    expect(t.read("rooms_cleared"), room-1, "cleared rooms")
    expect(t.read("bet_live"), int(wager), "side bet")
    expect(t.read("chips"), stack, "entry stack")
    expect((t.read("attack_slot"), t.read("dash_slot")), (attack, dash), "equipped")
    hp, kills = t.read("hp"), t.read("kills")
    expect(kills, (0, 6, 13, 20, 28)[room-1], "kill total")
    if room == 1:
        expect((hp, t.read("max_hp"), t.read("heat"), t.read("won")), (6, 6, 0, 0), "run reset")
    t.key("up", 4)
    wave = 0
    for frame in range(900):
        if t.read("wave") != wave:
            wave += 1
            expect(t.read("wave"), wave, "wave order")
            # Dice first, followed by ranged foes and then critters.
            ids = [i for i in (4, 5, 6, 7, 1, 2, 3) if t.foe(i)]
            expect(len(ids), t.read("enemies_alive"), "live pool")
            for j, idx in enumerate(ids):
                t.place(idx, 71 - 15*j)
        if frame % 3 == 0:
            t.g.button("a", delay=1)
        t.tick()
        if t.read("gate_open"):
            break
    else:
        raise AssertionError(f"door stayed shut in room {room}, wave {wave}, HP {t.read('hp')}")
    expect(wave, 2, "two waves")
    t.tick(8)
    count = (6, 7, 7, 8, 8)[room-1]
    expect(t.read("kills") - kills, count, "actual kills")
    expect(t.read("rooms_cleared"), room, "floor clear")
    expect(t.read("bet_live"), 0, "wager settled")
    payout = (40 if attack == dash == 3 else 30) if wager and t.read("hp") == hp else 0
    stack += (4 if attack == 3 else 1) * count + payout
    expect(t.read("chips"), stack, "kills and side bet")
    return stack


def reward(t, room, attack, dash, stack):
    go_up(t, lambda: t.read("menu") != PLAY, "collect reward")
    if room in (1, 3):
        suit = attack if room == 1 else dash
        names = ATTACKS if room == 1 else DASHES
        screen(t, ATTACK if room == 1 else DASH, 2, 13, "UP/DOWN   A TAKE")
        expect(t.read("offer_mask"), 7, "three enabled offers")
        for n in range(2, 4):  # First row uses reversed lettering.
            label(t.g, 5, n*2+2, names[n])
        if suit != 1:
            t.key("down" if suit == 2 else "up")
        expect(t.read("choice"), suit-1, "boon cursor")
    else:
        screen(t, CART, 2, 13, "UP/DOWN   A TAKE")
        t.key("up")
        expect(t.read("choice"), 2, "Cash")
        stack += 10
    t.key("a")
    t.mode(PLAY)
    expect(t.read("chips"), stack, "reward stack")
    expect(t.read("attack_slot"), attack, "attack equipped")
    expect(t.read("dash_slot"), dash if room >= 3 else 0, "dash equipped")
    if room == 3:
        expect(t.read("max_hp"), 8 if attack == dash == 2 else 6, "pair health")
        t.g.button("start", delay=3)
        screen(t, BUILD, 6, 12, "B RESUME")
        label(t.g, 7, 5, ATTACKS[attack])
        label(t.g, 7, 6, DASHES[dash])
        t.key("b")
        t.mode(PLAY)
    return stack


def floors(t, seed, attack, dash):
    t.put(fixed_seed=seed)
    t.key("a", 60)
    layouts = []
    stack, wager = 10, False
    for room in range(1, 6):
        stack = clear_floor(t, room, attack if room >= 2 else 0, dash if room >= 4 else 0,
                            wager, stack)
        layouts.append(t.read("layout"))
        stack = reward(t, room, attack, dash, stack)
        go_up(t, lambda: t.read("menu") == BET or t.read("dd_next"), "north door")
        if room == 5:
            expect(t.read("menu"), PLAY, "no bet before boss")
            break
        screen(t, BET, 6, 2, "SIDE BET")
        payout = 40 if room >= 3 and attack == dash == 3 else 30
        label(t.g, 4, 8, f"GET {payout} CHIPS")
        wager = room != 2
        t.key("a" if wager else "b", 60)
        if wager:
            stack -= 10
    expect(len(set(layouts)), 5, "five distinct rooms")
    return tuple(layouts), stack


def cash_out(t, stack, best):
    t.until(lambda: t.read("boss_hp") == 400 and t.read("boss_timer") > 0, 180, "boss setup")
    expect((t.read("room_number"), t.read("layout"), t.read("bet_live")), (6, 6, 0), "boss arena")
    expect(t.read("chips"), stack, "boss entry")
    # Enter the gap between the coin lanes, just beneath the lever.
    t.g.button("right", delay=40)
    t.tick(40)
    t.g.button("up", delay=28)
    t.tick(28)
    p = t.addr["actors"] + 1
    for frame in range(8000):
        if not t.read("dd_hit_pause"):
            x = 8 + (t.m[p] + 256*t.m[p+1]) / 32
            y = t.y()
            # Face the two western critters when they finish blinking.
            # Dash south through the impact, then return to the lever.
            danger = t.read("boss_state") == 3 and t.read("boss_timer") <= 6
            minions = any(t.foe(i) and not t.foe(i, "blink") for i in (1, 2))
            if danger:
                t.g.button("down")
                if t.read("boss_timer") == 4:
                    t.g.button("b")
            elif y > 68:
                t.g.button("up")
            elif minions:
                if x > 110 and frame % 4 == 0:
                    t.g.button("left")
            elif x < 118:
                t.g.button("right")
            elif y > 66:
                t.g.button("up")
            if frame % 2 == 0:
                t.g.button("a", delay=1)
        t.tick()
        if not t.read("boss_hp") or not t.read("hp"):
            break
    else:
        raise AssertionError(f"lever still has {t.read('boss_hp')} HP")
    expect(t.read("boss_hp"), 0, "winning hit")
    screen(t, SUMMARY, 5, 13, "A CONTINUE")
    expect((t.read("won"), t.read("rooms_cleared")), (1, 6), "victory")
    stack += 50
    best = max(stack, best)
    expect((t.read("chips"), t.read("best_cashout")), (stack, best), "cash out")
    label(t.g, 14, 7, f"{stack:03}")
    t.g.button("a", delay=3)
    screen(t, ENDING, 5, 2, "DEBT PAID")
    label(t.g, 1, 10, "HE WALKS BACK IN.")
    t.g.button("a", delay=3)
    screen(t, TITLE, 6, 14, "PRESS A")
    label(t.g, 16, 12, f"{best:03}")
    return best


def marathon(path):
    t = Combat(path)
    try:
        best = 0
        routes = set()
        screen(t, TITLE, 6, 14, "PRESS A")
        for seed, (attack, dash) in zip(SEEDS, BUILDS):
            route, stack = floors(t, seed, attack, dash)
            routes.add(route)
            best = cash_out(t, stack, best)
            print(f"PASS seed {seed}, route {route}, {ATTACKS[attack]} + {DASHES[dash]}, "
                  f"banked {stack+50}, best {best}")
        expect(len(routes), 10, "distinct routes")
        expect(len(set().union(*routes)), 6, "all layouts")
    finally:
        t.close()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    rom = parser.parse_args().rom
    print(rom.name, sha256(rom.read_bytes()).hexdigest())
    print("Assists: fixed seeds, criticals off, one enemy formation change per ordinary wave.")
    marathon(rom)
    print("PASS 10 consecutive assisted wins, all nine boon combinations")
