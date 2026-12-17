"""Milestone 1 input tests. Use --projectiles or --dash to isolate one group."""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy


ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m1.gbc"


def expect(got, wanted, label):
    if got != wanted:
        raise AssertionError(f"{label}: expected {wanted}, saw {got}")


def objects(game, palette):
    """Read visible 8×16 hardware objects by CGB palette, independent of OAM order."""
    return sorted((s.x, s.y) for s in map(game.get_sprite, range(40))
                  if s.on_screen and s.attr_palette_number == palette)


def player(game):
    halves = objects(game, 0)
    expect(len(halves), 2, "The Regular's sprite halves")
    x, y = halves[0]
    return x + 8, y + 8


def shots(game):
    return [(x + 4, y + 8) for x, y in objects(game, 1)]


@contextmanager
def facing(rom, direction):
    # All cases start from a clean cartridge, before the critter reaches us.
    game = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    try:
        game.set_emulation_speed(0)
        game.tick(100, True)
        expect(player(game), (80, 64), "spawn")
        game.button(direction)
        game.tick(6, True)
        yield game
    finally:
        game.stop(save=False)


def rapid_taps(rom):
    with facing(rom, "right") as game:
        x, y = player(game)
        # OAM reflects the previous input tick. The two accepted shots must
        # survive the third press, then vanish as their leading edges hit x=144.
        for tick in range(1, 26):
            if tick in (1, 4, 7):
                game.button("a")
            game.tick()
            expected = []
            for press in (1, 4):
                if tick <= press:
                    continue
                cx = x + 8 + 3 * (tick - press - 1)
                if cx + 4 <= 144:
                    expected.append((cx, y))
            expect(shots(game), sorted(expected), f"tap and wall frame {tick}")
            if tick == 13:
                # Confirm two actual gold chips in the framebuffer, which
                # trails OAM by one frame. Avoid UI pixels and wall trim.
                for cx, cy in expected:
                    left = cx - 3 - 4
                    chip = game.screen.image.crop((left, cy - 4, left + 8, cy + 4))
                    gold = sum(count for count, rgb in chip.getcolors()
                               if rgb[0] >= 220 and 120 < rgb[1] < 200 and rgb[2] < 96)
                    if gold < 16:
                        raise AssertionError(f"chip at {left} present in OAM but not visible")
    print("PASS A on frames 1, 4, 7: two visible chips, 3 px/frame, stopped at wall")


def held_fire(rom):
    with facing(rom, "right") as game:
        x, y = player(game)
        game.button_press("a")
        expected = []
        for tick in range(1, 39):
            if tick == 2:
                game.button_press("left")
            game.tick()
            px, py = player(game)
            expected = [(cx + 3, cy) for cx, cy in expected if cx + 3 + 4 <= 144]
            if tick in (2, 18, 34):
                expected.append((px + 8, py))
            expect(shots(game), sorted(expected), f"strafe frame {tick}")
        if px >= x - 20 or py != y:
            raise AssertionError(f"expected leftward movement, got {(x, y)} → {(px, py)}")
    print("PASS held A with Left: shots stay right, 16 frames between launches")


def dash(rom):
    # Check the cooldown boundary on distinct boots so each B is a rising edge.
    for retry in (48, 49):
        with facing(rom, "up") as game:
            x, y = player(game)
            for tick in range(1, 60):
                if tick in (1, 15, retry):
                    game.button("b")
                game.tick()
                steps = min(8, tick - 1)
                if retry == 49 and tick > retry:
                    steps += tick - retry
                # The top wall ends at y=16 and the collision half-height is 7.
                target = (x, max(23, y - steps * 4))
                expect(player(game), target, f"B retry {retry}, frame {tick}")
    print("PASS dash: 32 px in 8 frames, 40 cooldown frames, top wall stops next dash")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    parser.add_argument("--projectiles", action="store_true")
    parser.add_argument("--dash", action="store_true")
    args = parser.parse_args()
    data = args.rom.read_bytes()
    print("ROM SHA-256", sha256(data).hexdigest())
    if args.projectiles or not args.dash:
        rapid_taps(data)
        held_fire(data)
    if args.dash or not args.projectiles:
        dash(data)
