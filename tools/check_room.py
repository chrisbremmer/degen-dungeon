"""Input and framebuffer tests for the Milestone 2 ROM."""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy

from check_combat import expect, objects, player, shots
from check_hits import health

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m2.gbc"


@contextmanager
def boot(rom):
    g = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    try:
        g.set_emulation_speed(0)
        yield g
    finally:
        g.stop(save=False)


def pool(rom):
    with boot(rom) as g:
        g.tick(95, True)
        expect(player(g), (80, 96), "entry")
        counts = set()
        for _ in range(20):
            g.tick()
            counts.add(len(objects(g, 2)))
        expect(counts, {0, 6}, "three blinking enemies from the pool")
        expect(health(g), 6, "spawn health")
        g.tick(2, True)
        g.button_press("a")
        for _ in range(50):
            g.tick()
            assert len(shots(g)) <= 2
        expect(len(objects(g, 2)), 4, "one kill leaves two active enemies")
        expect(health(g), 6, "safe opening volley")
        g.button_release("a")
        g.button("start")
        g.tick(130, True)
        expect(len(objects(g, 2)), 6, "restart restores all three")
    print("PASS pooled blink, isolated kill, shot budget and restart")


def restart(g, *keys):
    g.tick(140, True)
    g.button("start")
    g.tick(4, True)
    for key in keys:
        g.button_press(key)
    g.tick(42, True)
    for key in keys:
        g.button_release(key)


def pose(g):
    return tuple(sorted((s.x, s.y, s.tile_identifier)
                        for s in map(g.get_sprite, range(40))
                        if s.on_screen and s.attr_palette_number == 2))


def die(rom):
    with boot(rom) as g:
        restart(g, "b")
        frames = []
        for _ in range(160):
            g.tick()
            frames.append(pose(g))
        start = next(i for i in range(30, 100)
                     if frames[i][0][1] - frames[i-1][0][1] == 3)
        tell = frames[start-24:start]
        expect(len(set(tell)), 2, "two shake poses")
        for i in range(24):
            expect(tell[i], tell[(i // 3 % 2) * 3], "shake every three frames")
        assert tell[0] != tell[3] and frames[start-25] not in tell
        y = tell[0][0][1]
        expect([p[0][1]-y for p in frames[start:start+16]],
               list(range(3, 49, 3)), "48px roll")
        stun = frames[start+16:start+46]
        expect(len(set(stun)), 1, "30 still frames")
        assert stun[0] != frames[start+15] and stun[0] != frames[start+46]
        expect(health(g), 5, "roll contact cost half a heart")
    print("PASS Loaded Die shakes for 24, rolls 48 px, then stops for 30")

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    data = parser.parse_args().rom.read_bytes()
    print("ROM SHA-256", sha256(data).hexdigest())
    pool(data)
    die(data)
