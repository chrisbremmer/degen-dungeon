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


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    data = parser.parse_args().rom.read_bytes()
    print("ROM SHA-256", sha256(data).hexdigest())
    pool(data)
