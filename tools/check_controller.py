"""Play the cartridge via joypad events alone, using symbol reads for decisions.

The agent rapidly taps A and reads the positions of all actors, including
off-screen or blinking enemies. This tests reachability, not human difficulty.
Each run starts from the previous run's title. No savestates, memory edits,
debug settings, forced reels or cartridge writes.
"""
from argparse import ArgumentParser
from collections import deque
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy
from check_boons import ACTOR_SIZE, Combat
from check_combat import expect
from check_layouts import MASKS
from check_marathon import ATTACK, DASH, CART, BET, PLAY, TITLE, SUMMARY, screen, cash_out

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-v05.gbc"
DIRECTIONS = ((0, -4, "up"), (0, 4, "down"), (-4, 0, "left"), (4, 0, "right"))


class Controller(Combat):
    def __init__(self, path):
        # Do not use the smoke harness initializer, which sets debug flags.
        lines = (Path(str(path)+".debug")/"symbols.noi").read_text().splitlines()
        self.addr = {p[1][1:]:int(p[2], 16) for line in lines
                     if len(p:=line.split()) == 3 and p[0]=="DEF" and p[1].startswith("_")}
        self.g = PyBoy(BytesIO(path.read_bytes()), window="null", sound_emulated=False)
        self.g.set_emulation_speed(0)
        self.m = self.g.memory
        self.tick(160)

    def xy(self, idx=0):
        p = self.addr["actors"] + idx*ACTOR_SIZE + 1
        return (8 + (self.m[p] + 256*self.m[p+1]) / 32,
                (self.m[p+2] + 256*self.m[p+3]) / 32)


@lru_cache(None)
def arena(layout):
    """Rasterize legal centres of a 14px actor on a four-pixel grid."""
    blocks = [(16*x+24, 16*y+24) for y, row in enumerate(MASKS[layout])
              for x in range(8) if row & (1 << x)]
    cells = {(x, y) for x in range(24, 137, 4) for y in range(24, 105, 4)
             if all(abs(x-a) >= 15 or abs(y-b) >= 15 for a, b in blocks)}
    return cells, blocks


def fire(x, y, targets, blocks):
    for a, b in targets:
        if abs(x-a) <= 7 and not any(abs(x-u) < 12 and min(y, b) < v < max(y, b) for u, v in blocks):
            return "up" if y > b else "down"
        if abs(y-b) <= 7 and not any(abs(y-v) < 12 and min(x, a) < u < max(x, a) for u, v in blocks):
            return "left" if x > a else "right"


def steer(t, targets, goal=None):
    """Take the shortest walk to a clean shot, the pickup or the exit."""
    px, py = t.xy()
    cells, blocks = arena(t.read("layout"))
    targets.sort(key=lambda p: abs(px-p[0])+abs(py-p[1]))
    if targets:
        shot = fire(px, py, targets, blocks)
        if shot:
            return shot, True
    start = (round(px/4)*4, round(py/4)*4)
    if targets and fire(*start, targets, blocks):
        if abs(px-start[0]) > abs(py-start[1]):
            return ("right" if px < start[0] else "left"), False
        return ("up" if py > start[1] else "down"), False
    queue = deque([(start, None)])
    seen = {start}
    while queue:
        (x, y), first = queue.popleft()
        if first and ((goal and (x, y) == goal) or (targets and fire(x, y, targets, blocks))):
            # The path grid can round a position away from a wall by
            # two pixels. Clear that edge before rounding the corner.
            if first in ("up", "down"):
                oy = py + (2 if first == "down" else -2)
                if any(abs(px-a)<15 and abs(oy-b)<15 for a,b in blocks):
                    return ("left" if px > start[0] else "right"), False
            else:
                ox = px + (2 if first == "right" else -2)
                if any(abs(ox-a)<15 and abs(py-b)<15 for a,b in blocks):
                    return ("up" if py > start[1] else "down"), False
            return first, False
        for dx, dy, key in DIRECTIONS:
            cell = x+dx, y+dy
            if cell in cells and cell not in seen:
                seen.add(cell)
                queue.append((cell, first or key))
    return "up", False


def fight(t):
    targets = []
    for i in range(2400):
        if t.read("gate_open") or not t.read("hp"):
            return
        if not t.read("dd_hit_pause"):
            targets = [t.xy(j) for j in range(1, 8) if t.foe(j)]
            if targets:
                direction, shot = steer(t, targets)
                if i >= 280 and i % 140 < 32:
                    direction, shot = DIRECTIONS[(i//140)%4][2], False
                if shot:
                    if i%2 == 0:
                        t.g.button("a")
                        t.g.button(direction)
                else:
                    t.g.button(direction)
        t.tick()
    raise AssertionError(f"stalled in room {t.read('room_number')}, {t.xy()}, {targets}")


def navigate(t, goal):
    for _ in range(250):
        if t.read("menu") != PLAY or t.read("dd_next"):
            t.tick(4)
            return
        key, _ = steer(t, [], goal)
        t.g.button(key)
        t.tick()
    raise AssertionError(f"failed to reach {goal} from {t.xy()}")


def run(t, best):
    t.key("a", 60)
    route = []
    for room in range(1, 6):
        t.until(lambda: t.read("wave") == 1 and not t.read("spawn_timer"), 180, "first wave")
        expect(t.read("room_number"), room, "room number")
        route.append(t.read("layout"))
        fight(t)
        if not t.read("hp"):
            break
        navigate(t, (80, 64))
        if room in (1, 3):
            screen(t, ATTACK if room == 1 else DASH, 2, 13, "UP/DOWN   A TAKE")
            t.key("down")
        else:
            screen(t, CART, 2, 13, "UP/DOWN   A TAKE")
            if t.read("hp") == t.read("max_hp") or t.read("chips") < 15:
                t.key("up")
        t.key("a")
        t.mode(PLAY)
        navigate(t, (80, 24))
        if room < 5 and t.read("chips") >= 10:
            screen(t, BET, 6, 2, "SIDE BET")
            t.key("b", 60)
    else:
        expect(len(set(route)), 5, "unique layouts")
        expect(t.read("kills"), 36, "regular enemies defeated")
        expect((t.read("attack_slot"), t.read("dash_slot")), (2, 2), "Pair of Hearts")
        try:
            best = cash_out(t, t.read("chips"), best)
            return True, best, route
        except AssertionError:
            # The marathon harness requires victory. Here a natural death
            # in the boss fight is allowed and must reach the bust screen.
            if t.read("hp") or not t.read("boss_hp"):
                raise
    screen(t, SUMMARY, 6, 13, "A AGAIN")
    t.g.button("a", delay=3)
    screen(t, TITLE, 6, 14, "PRESS A")
    return False, best, route


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    parser.add_argument("--runs", type=int, default=1)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    print(args.rom.name, sha256(args.rom.read_bytes()).hexdigest())
    t = Controller(args.rom)
    try:
        screen(t, TITLE, 6, 14, "PRESS A")
        print(f"ROM defaults: fixed_seed={t.read('fixed_seed')}, crit_enabled={t.read('crit_enabled')}")
        best = wins = 0
        for i in range(args.runs):
            won, best, route = run(t, best)
            wins += won
            outcome = "won" if won else "bust"
            print(f"{i+1}: {route}, {outcome}, best {best}", flush=True)
        print(f"{wins} wins, {args.runs-wins} busts. No memory writes.")
        if not wins:
            raise AssertionError("No controller-only win")
    finally:
        t.close()
