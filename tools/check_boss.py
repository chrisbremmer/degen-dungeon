"""Milestone 5 encounter tests on a ROM and its matching symbols.noi.

Only setup uses symbol writes. Enter via the room-five exit, force specific
reels, and shorten the health bar. Hits, attacks, transitions and payouts
always come from the running ROM. Battery RAM stays in memory.
"""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy

from check_boons import Combat
from check_combat import expect, objects, player
from check_screens import enter, label, lettering, title, wait_for
from make_menus import heading

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m5.gbc"
SPIN, TELL, VOLLEY, MARK, LAND, GLOW = range(6)
CHERRIES, SEVENS, BARS = range(1, 4)


class Encounter(Combat):
    def wait(self, condition, what, limit=240):
        for tick in range(limit+1):
            if condition():
                return tick
            self.g.tick()
        raise AssertionError(f"Timed out waiting for {what} after {limit} frames "
                             f"(room {self.read('room_number')}, menu {self.read('menu')}, "
                             f"boss state {self.read('boss_state')}, HP {self.read('boss_hp')})")

    def phase(self, state):
        return self.wait(lambda: self.read('boss_state') == state, f"boss state {state}")

    def load(self, reel):
        title(self.g)
        enter(self.g)
        # DD_BET. Declining with B invokes the regular transition to the arena.
        self.put(room_number=5, menu=2, forced_reel=reel, show_damage=int(reel == BARS))
        self.g.button('b', delay=2)
        self.wait(lambda: self.read('boss_hp') == 400 and self.read('boss_timer') > 0,
                  'boss setup')
        expect(self.read('room_number'), 6, 'boss room')
        expect(self.read('boss_phase'), 1, 'first phase')
        expect(self.read('boss_state'), SPIN, 'initial spin')
        expect(self.read('boss_timer'), 60, 'first spin length')
        expect(list(self.g.memory[0, 0x9806:0x980e]), [74]*8, 'full eight-segment meter')
        expect(self.read('chips'), 10, 'initial stack')

    def align(self):
        # Cross the open bottom row, then face the lever.
        self.g.button_press("right")
        self.wait(lambda: len(objects(self.g, 0)) == 2 and player(self.g)[0] >= 119,
                  "line up under lever", 65)
        self.g.button_release("right")
        self.g.button("up")
        self.g.tick(3, True)
        x, _ = player(self.g)
        expect(abs(x - 120) <= 2, True, "lever alignment")

    def shot(self, amount):
        before = self.read('boss_hp')
        self.g.button("a", delay=2)
        self.wait(lambda: self.read('boss_hp') < before, "lever impact", 24)
        expect(before-self.read('boss_hp'), amount, 'lever damage')
        expect(self.read('last_damage'), amount, 'debug damage value')
        if self.read('show_damage'):
            self.tick(6)
            self.readout(amount)

    def result(self, reel):
        self.phase(TELL)
        expect(self.read('reel_result'), reel, 'forced result')
        # Read every visible 2x2 symbol directly from the background map.
        self.g.tick(2, True)
        for x in (6, 9, 12):
            visible = [self.g.memory[0x9800+32*y+x+i] for y in (2, 3) for i in (0, 1)]
            expect(visible, list(range(62+4*(reel-1), 66+4*(reel-1))), "reel tiles")


@contextmanager
def fight(path, reel, battery=None):
    e = Encounter(path)
    try:
        e.load(reel)
        yield e
    finally:
        if battery is None:
            e.close()
        else:
            e.g.stop(ram_file=battery)
            battery.seek(0)


def cherries(path):
    with fight(path, CHERRIES) as e:
        e.result(CHERRIES)
        e.phase(GLOW)
        expect(e.read("glow_timer"), 90, "glow duration")
        e.wait(lambda: len(objects(e.g, 2)) == 4, "two critters", 38)
    print("PASS cherries show on all reels, summon two critters and open a 90-frame glow")


def sevens(path):
    with fight(path, SEVENS) as e:
        e.align()
        e.result(SEVENS)
        e.phase(VOLLEY)
        peaks = []
        in_volley = False
        for _ in range(240):
            e.g.tick()
            coins = len(objects(e.g, 3))
            if coins:
                if not in_volley:
                    peaks.append(0)
                peaks[-1] = max(peaks[-1], coins)
            in_volley = coins != 0
            if e.read("boss_state") == GLOW:
                break
        expect(peaks, [3, 3, 3], "three separate volleys")
        expect(e.read("glow_timer"), 90, "glow after third volley")
    print("PASS sevens fire three volleys of three coins")


def bars(path):
    with fight(path, BARS) as e:
        e.align()
        expect(e.read("glow_timer"), 0, "cool lever")
        e.put(boss_hp=202)
        e.shot(2)
        expect(e.read("boss_phase"), 2, "phase two at 200 HP")
        e.result(BARS)
        expect(list(e.g.memory[0, 0x9806:0x980e]), [74]*4 + [75]*4, "half health bar")
        e.phase(MARK)
        expect(e.read("boss_timer"), 40, "shadow timer")
        e.g.tick(4, True)
        expect(len(objects(e.g, 4)), 8, "three shadows and lever")
        floor = [tile for tile, attr in zip(e.g.memory[0, 0x98c0:0x99c0],
                                           e.g.memory[1, 0x98c0:0x99c0]) if attr == 0x0b]
        for tile in range(76, 80):
            expect(floor.count(tile), 3, "three warning tiles")
        expect(e.read("hp"), 6, "shadows are harmless")
        e.phase(LAND)
        expect(e.read("hp"), 4, "bar hits the player's marked tile")
        e.phase(GLOW)
        e.g.tick(14, True)
        expect(len(objects(e.g, 4)), 2, "bars clear, lever remains")
        e.g.button("up")
        e.g.tick(3, True)
        e.shot(4)
        expect(e.read("boss_hp"), 196, "glowing lever")
        e.phase(SPIN)
        expect(e.read("boss_timer"), 40, "faster spin in phase two")
        e.shot(2)
    print("PASS bars, impact, 2/4 lever damage, phase-two spin")


def victory(path, reel):
    ram = BytesIO()
    with fight(path, reel, ram) as e:
        e.align()
        e.result(reel)
        if reel == CHERRIES:
            e.wait(lambda: len(objects(e.g, 2)) == 4, "live minions")
        else:
            e.wait(lambda: len(objects(e.g, 3)) == 3, "live coins")
        hit = 4 if reel == CHERRIES else 2
        e.put(boss_hp=hit)
        e.shot(hit)
        wait_for(e.g, lambda: lettering(e.g.screen.image, 5, 13, 'A CONTINUE'),
                 'winning scorecard', 240)
        e.g.tick(6, True)
        for n, tile in enumerate(heading("CASHED OUT")):
            x, y = 24 + 8*(n % 14), 16 + 8*(n // 14)
            actual = e.g.screen.image.load()
            for j in range(8):
                for i in range(8):
                    expect(max(actual[x+i, y+j][:3]) > 96, tile.getpixel((i, j)) != 3,
                           f"CASHED OUT heading at {(x+i, y+j)}")
        for p in range(5):
            expect(objects(e.g, p), [], 'scorecard clear of actors and shots')
        head = e.addr['projectiles_active_head']
        expect(list(e.m[head:head+2]), [0, 0], "no active projectiles")
        expect(e.read('won'), 1, "won")
        expect(e.read('chips'), 60, "50-chip bonus")
        expect(e.read('best_cashout'), 60, "banked record")
        label(e.g, 3, 7, "BANKED")
        label(e.g, 14, 7, "060")
        e.g.button('a', delay=3)
        wait_for(e.g, lambda: lettering(e.g.screen.image, 5, 2, "DEBT PAID"), 'ending', 180)
        e.g.tick(12, True)
        label(e.g, 1, 10, "HE WALKS BACK IN.")
        e.g.button('a', delay=3)
        wait_for(e.g, lambda: lettering(e.g.screen.image, 6, 14, "PRESS A"), 'title', 240)
        label(e.g, 16, 12, "060")

    g = PyBoy(BytesIO(path.read_bytes()), ram_file=ram, window="null", sound_emulated=False)
    try:
        g.set_emulation_speed(0)
        wait_for(g, lambda: lettering(g.screen.image, 6, 14, "PRESS A"), 'cold boot', 240)
        label(g, 16, 12, "060")
    finally:
        g.stop(save=False)
    hazard = "minions" if reel == CHERRIES else "coins"
    print(f"PASS victory clears {hazard}, banks +50, shows ending and retains 060 on cold boot")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    path = parser.parse_args().rom
    print("ROM SHA-256", sha256(path.read_bytes()).hexdigest())
    cherries(path)
    sevens(path)
    bars(path)
    victory(path, CHERRIES)
    victory(path, SEVENS)
