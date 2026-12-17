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

def cards(rom):
    with boot(rom) as g:
        restart(g, "down")
        frames, cards = [], []
        for _ in range(165):
            g.tick()
            frames.append(pose(g))
            cards.append(objects(g, 3))
        throw = next(i for i, c in enumerate(cards) if c)
        raised = frames[throw-1]
        assert len(raised) == 2 and frames[throw-31] != raised != frames[throw]
        expect(frames[throw-30:throw], [raised]*30, "arm raised for 30 frames")
        expect(max(map(len, cards)), 1, "one card after tell")
        expect(cards[throw+20][0][1]-cards[throw][0][1], 30, "1.5 pixels per frame")
        expect(health(g), 5, "card damage")
    print("PASS Card Sharp raises arm for 30, throws one card, hits for one half-heart")

    with boot(rom) as g:
        restart(g, "right")
        frames, counts = [], []
        for _ in range(150):
            g.tick()
            frames.append(pose(g))
            counts.append(len(objects(g, 3)))
        full = counts.index(3)
        free = counts.index(0, full)
        assert free > full + 30 and len(frames[full]) == 4
        expect(frames[full:free], [frames[full]]*(free-full), "both Sharps wait")
        expect(max(counts), 3, "no fourth card")
        expect(counts[free+1], 2, "both throw after slots open")
    print("PASS two Sharps defer both throws at three live cards")

def waves(rom):
    with boot(rom) as g:
        g.tick(115, True)
        g.button_press("a")
        frames = []
        for _ in range(270):
            g.tick()
            frames.append(pose(g))
        gone = next(i for i in range(55, 220) if not frames[i])
        kill = gone - 4  # The hurt pose holds for the impact and three paused frames.
        expect(frames[kill:gone], [frames[kill]]*4, "last impact and hit pause")
        assert len(frames[kill]) == 2 and frames[kill-1] != frames[kill]
        spawn = next(i for i in range(gone, 250) if frames[i])
        expect(spawn - kill, 30, "wave 2 delay from lethal hit")
        blink = frames[spawn:spawn+30]
        expect(set(blink), {(), frames[spawn]}, "wave two blinks in place")
        expect(len(frames[spawn]), 6, "three wave two enemies")
        expect(frames[spawn][0][:2], (24, 48), "flank spawn")
        assert frames[spawn+30] not in blink
    print("PASS wave two arrives 30 frames after the last hit and blinks for 30")

def scorecard(g, title):
    from m2_summary import COMMON, encode, heading
    # Check the tile map AND the heading pixels in signed background VRAM.
    expected = bytes(b for tile in heading(title) for b in encode(tile))
    indices = [g.memory[0x9800 + y*32 + x] for y in (3, 4) for x in range(4, 16)]
    expect(indices, list(range(len(COMMON), len(COMMON)+24)), "heading map")
    start = 0x9000 + len(COMMON)*16
    expect(bytes(g.memory[1, start:start+len(expected)]), expected, title)
    for palette in range(4):
        expect(objects(g, palette), [], "no active sprites on scorecard")


def bust(rom):
    with boot(rom) as g:
        g.tick(730, True)
        expect(health(g), 0, "final half-heart gone")
        scorecard(g, "BUSTED")
        expect(list(g.memory[0x9927:0x992c]), [0, 0, 38, 0, 0], "no shots fired")
        quip = list(g.memory[0x9943:0x9951])
        g.button("a")
        g.tick(140, True)
        expect(health(g), 6, "A restarts")
        expect(len(objects(g, 2)), 6, "fresh wave")
        g.tick(600, True)
        scorecard(g, "BUSTED")
        assert quip != list(g.memory[0x9943:0x9951])
    print("PASS zero health shows BUSTED, A restarts, next excuse rotates")

def clear(rom):
    with boot(rom) as g:
        g.tick(115, True)
        assert list(g.memory[0x9808:0x980c]) != list(range(72, 76))
        g.button_press("a")
        g.tick(540, True)
        expect(list(g.memory[0x9808:0x980c]), list(range(72, 76)), "north gate opens")
        for palette in (1, 2, 3):
            expect(objects(g, palette), [], "empty room")
        g.button_release("a")
        g.button_press("up")
        g.tick(126, True)
        scorecard(g, "CLEAR")
        expect(g.memory[0x98c9], 1, "one room clear")
        expect(g.memory[0x98d0], 2, "second wave")
        expect(g.memory[0x98e7], 6, "six kills")
        expect(list(g.memory[0x98ee:0x98f1]), [0, 1, 6], "six chips credited")
        expect(list(g.memory[0x9927:0x992c]), [0, 8, 38, 2, 0], "first 20 launches")
        expect(list(g.memory[0x992d:0x9930]), [0, 0, 8], "timer stops before exit walk")
    print("PASS gate unlock, projectile cleanup and exit to CLEAR with 16 chips")

def pressure(rom):
    from check_stress import manual_fire, measure, stress_indicator
    with boot(rom) as g:
        g.tick(135, True)
        g.button("select")
        g.tick(100, True)
        expect(stress_indicator(g), True, "Pressure Table HUD")
        measure(g, 600)
        manual_fire(g)
        g.button("select")
        g.tick(120, True)
        expect(stress_indicator(g), False, "room HUD restored")
        expect(player(g), (80, 96), "back at the door")
        expect(len(objects(g, 2)), 6, "pool restored")
    print("PASS Pressure Table round trip, full load and manual shooting")

def alternate(rom, capture=None):
    """Replay set A. Dash left to line up with the last Sharp, then exit."""
    with boot(rom) as g:
        held = set()
        tick = 0

        def move(n, *keys):
            nonlocal held, tick
            for key in held.difference(keys):
                g.button_release(key)
            for key in keys:
                if key not in held:
                    g.button_press(key)
            held = set(keys)
            for _ in range(n):
                g.tick()
                tick += 1
                if capture is not None and tick >= 99 and tick % 3 == 0:
                    capture.append(g.screen.image.convert("RGB"))

        move(98, "up")
        move(17)
        move(465, "a")
        expect(len(objects(g, 2)), 2, "last Sharp survives centre line")
        move(3, "left")
        move(1, "left", "b")
        move(20, "left")
        move(1, "up")
        move(2)
        move(112, "a")
        expect(list(g.memory[0x9808:0x980c]), list(range(72, 76)), "set A gate")
        move(47, "right")
        move(110, "up")
        move(85)
        scorecard(g, "CLEAR")
        expect(g.memory[0x98e7], 6, "all set A enemies defeated")
    print("PASS set A flank dash, final Sharp and exit")

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    data = parser.parse_args().rom.read_bytes()
    print("ROM SHA-256", sha256(data).hexdigest())
    pool(data)
    die(data)
    cards(data)
    waves(data)
    bust(data)
    clear(data)
    pressure(data)
    alternate(data)
