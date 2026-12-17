"""Play the seven milestone 4 combat scenarios on a ROM with symbols.noi.

Only the initial encounter, equipment, positions and attack clocks are fixtures.
From the first combat input onward, the tests only use the controller and read
the resulting actor state, projectile sprites, timers and damage readout.
"""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path

from check_combat import expect, objects
from check_run import Game, FOE_SIZE

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m4.gbc"
SPADES, HEARTS, DIAMONDS = 1, 2, 3
CRITTER, DIE, SHARP = 1, 4, 6
ACTOR_SIZE = 56
FIELDS = "hp phase timer angle wait blink charmed immune gilded raked pierce dashed status".split()


class Combat(Game):
    def foe(self, idx, field="hp"):
        return self.m[self.addr["foes"] + idx * FOE_SIZE + FIELDS.index(field)]

    def place(self, idx, y):
        # X=80 is a clear vertical lane on all six native maps.
        p = self.addr["actors"] + idx * ACTOR_SIZE + 1
        self.m[p:p+4] = list((72*32).to_bytes(2, "little") + (y*32).to_bytes(2, "little"))

    def y(self, idx=0):
        p = self.addr["actors"] + idx * ACTOR_SIZE + 3
        return (self.m[p] + 256 * self.m[p+1]) / 32

    def until(self, condition, frames, label):
        for _ in range(frames):
            self.tick()
            if condition():
                return
        raise AssertionError(f"{label} timed out after {frames} frames")

    def readout(self, value):
        # Check the live window and both halves of each 8x16 HUD digit.
        expect(self.m[0xFF4A], 128, "HUD at bottom")
        expect(self.m[0xFF40] & 0x60, 0x60, "window enabled at 9c00")
        for row in (0, 1):
            p = 0x9C10 + 32 * row
            tiles = [0x60 + 2*int(digit) + row for digit in f"{value:03}"]
            expect(list(self.m[0, p:p+3]), tiles, f"HUD {value:03} row {row}")


@contextmanager
def encounter(path, targets, *, attack=0, dash=0, heat=0, player_y=96,
              sharp_wait=0, damage=False):
    t = Combat(path)
    try:
        t.g.button("a", delay=3)
        t.until(lambda: t.read("dd_next"), 30, "title A")
        # Select an encounter containing the required actors before the pool
        # spawns. Wait for the native blink, then isolate the requested foes.
        t.put(tier=int(DIE in targets), enemy_set=int(SHARP in targets),
              attack_slot=attack, dash_slot=dash, heat=heat)
        t.until(lambda: t.read("wave") == 1 and not t.read("spawn_timer"), 140, "wave 1")
        expect(t.read("chips"), 10, "initial stack")
        expect(t.read("hp"), 6, "initial hearts")
        t.place(0, player_y)
        for idx in range(1, 8):
            start = t.addr["foes"] + idx * FOE_SIZE
            if idx not in targets:
                t.m[start] = 0
                continue
            expect(t.foe(idx), 6 if idx == DIE else 4, f"spawn HP for actor {idx}")
            t.place(idx, targets[idx])
            t.m[start + FIELDS.index("wait")] = sharp_wait if idx == SHARP else 0
        t.put(enemies_alive=len(targets), show_damage=int(damage))
        yield t
    finally:
        t.close()


def sharp_edge(path):
    for heat, expected in ((2, (2, 4)), (3, (2, 2))):
        with encounter(path, {1: 66, 2: 40}, attack=SPADES, heat=heat) as t:
            t.key("a", 35)
            expect((t.foe(1), t.foe(2)), expected, f"one chip at Heat {heat}")
    print("PASS Sharp Edge hits only the front critter at Heat 2, both once at Heat 3")


def heartbreaker(path):
    with encounter(path, {SHARP: 32}, attack=HEARTS, sharp_wait=50) as t:
        t.g.button("a", delay=3)
        t.until(lambda: t.foe(SHARP, "charmed"), 30, "charm on hit")
        expect(t.foe(SHARP), 2, "one Sharp hit")
        t.until(lambda: len(objects(t.g, 5)) == 2, 14, "red Charm palette")
        for _ in range(50):
            t.tick()
            expect(t.foe(SHARP, "phase"), 0, "no tell for cancelled throw")
            expect(objects(t.g, 3), [], "no card before cancellation")
            if t.foe(SHARP, "immune"):
                break
        expect(t.foe(SHARP, "charmed"), 0, "charm consumed")
        expect(t.foe(SHARP, "immune"), 180, "charm immunity")
        for _ in range(80):
            t.tick()
            expect(objects(t.g, 3), [], "skipped card")
            expect(t.foe(SHARP, "phase"), 0, "restarted attack clock")
        t.until(lambda: t.foe(SHARP, "phase") == 1, 30, "next tell")
        t.until(lambda: objects(t.g, 3), 40, "next card")
        expect(len(objects(t.g, 3)), 1, "one card after cancellation")
    print("PASS Heartbreaker skips the next tell and card, then the Sharp throws again")


def gold_plated(path):
    with encounter(path, {CRITTER: 62}, attack=DIAMONDS) as t:
        t.key("a", 18)
        expect(t.foe(CRITTER), 2, "first chip")
        expect(t.foe(CRITTER, "gilded") > 0, True, "gilding")
        expect(len(objects(t.g, 6)), 2, "gold Gilded palette")
        expect(t.read("chips"), 10, "no payout before kill")
        t.key("a", 17)
        expect(t.foe(CRITTER), 0, "second chip")
        expect(t.read("chips"), 14, "one kill plus three bonus chips")
        t.readout(14)
    # A stationary Sharp allows the full 90-frame status to expire.
    with encounter(path, {SHARP: 32}, attack=DIAMONDS) as t:
        t.g.button("a", delay=3)
        t.until(lambda: t.foe(SHARP, "gilded"), 30, "gilded Sharp")
        expect(t.foe(SHARP, "gilded"), 90, "gild duration")
        t.tick(3 + 89)  # Three hit-pause ticks freeze the status.
        expect(t.foe(SHARP, "gilded"), 1, "last gilded frame")
        t.tick(3)
        expect(t.foe(SHARP, "gilded"), 0, "gild expired")
        expect(len(objects(t.g, 2)), 2, "normal palette restored")
        t.key("a", 25)
        expect(t.read("chips"), 11, "ordinary kill after expiry")
    print("PASS Gold Plated pays 4 on kill, then only 1 after its 90-frame expiry")


def two_dashes(path, suit):
    # Bum Rush also pushes the target north and pauses on hit.
    start_y, hold = (82, 36) if suit == SPADES else (80, 30)
    with encounter(path, {CRITTER: start_y}, dash=suit) as t:
        # Run north during recovery so the pursuer remains just behind us.
        t.g.button_press("up")
        t.key("b", hold)
        t.g.button_release("up")
        expect(t.y() < t.y(CRITTER), True, "first dash passed the critter")
        expect(t.foe(CRITTER), 2 if suit == SPADES else 4, "first dash damage")
        expect(t.read("chips"), 12 if suit == DIAMONDS else 10, "first dash payout")
        t.until(lambda: not t.read("adv_dash_cooldown_timer"), 32, "dash ready")
        t.g.button_press("down")
        t.tick(2)
        t.key("b", 13)
        expect(t.y() > t.y(CRITTER), True, "second dash passed the critter")
        expect(t.read("hp"), 6, "unhurt through both passes")
        if suit == SPADES:
            expect((t.foe(CRITTER), t.read("kills"), t.read("heat")), (0, 1, 1), "dash kill")
            print("PASS Bum Rush deals 2 once per dash, then kills and earns 1 Heat")
        else:
            expect(t.foe(CRITTER), 4, "same living critter")
            expect(t.read("chips"), 12, "no second theft")
            t.readout(12)
            print("PASS The Rake steals 2 chips on the first pass and none on the return")


def cold_read(path):
    with encounter(path, {SHARP: 40, DIE: 24}, dash=HEARTS, player_y=104,
                   sharp_wait=90, damage=True) as t:
        # The real Sharp plays its tell and launches down the lane. Cross the
        # approaching card on the way up, then immediately dash back south.
        t.until(lambda: any(y + 8 >= 86 for _, y in objects(t.g, 3)), 80, "incoming card")
        t.g.button("b")
        t.until(lambda: t.y() == 72, 12, "first 32px dash")
        expect(t.read("cold_bonus"), 1, "card crossed")
        expect(t.read("adv_dash_cooldown_timer"), 0, "instant cooldown reset")
        t.g.button_press("down")
        t.g.button("b")
        t.until(lambda: t.y() >= 103, 12, "immediate return dash")
        t.g.button_release("down")
        t.g.button("up", delay=3)
        t.tick(4)
        t.key("a", 19)
        expect(t.read("hp"), 6, "card evaded")
        expect(t.foe(DIE), 2, "Cold Read die HP")
        expect(t.read("last_damage"), 4, "Cold Read damage readout")
        t.readout(4)
        expect(t.read("cold_bonus"), 0, "bonus spent")
    print("PASS Cold Read crosses a card, dashes again immediately and hits the die for 4")


def spade_pair(path):
    with encounter(path, {DIE: 55}, attack=SPADES, dash=SPADES, damage=True) as t:
        t.key("a", 22)
        expect(t.foe(DIE), 3, "pair die HP")
        expect(t.read("last_damage"), 3, "pair damage readout")
        t.readout(3)
    print("PASS Pair of Spades hits the die for 3")


CASES = {
    "sharp": sharp_edge, "heart": heartbreaker, "gold": gold_plated,
    "rush": lambda path: two_dashes(path, SPADES), "cold": cold_read,
    "rake": lambda path: two_dashes(path, DIAMONDS), "pair": spade_pair,
}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    parser.add_argument("--case", action="append", choices=CASES)
    args = parser.parse_args()
    expect(FOE_SIZE, len(FIELDS), "foe_t stride")
    print(args.rom.name, sha256(args.rom.read_bytes()).hexdigest())
    for case in args.case or CASES:
        CASES[case](args.rom)
