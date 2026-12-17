"""Milestone 1 impact tests. Use --kill or --contact to isolate one group."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from check_combat import ROM, expect, facing, objects, player, shots


def health(game):
    """Read one interior red sample from each lit half-heart in the HUD."""
    frame = game.screen.image
    count = 0
    for x in (6, 9, 22, 25, 38, 41):
        r, g, b = frame.getpixel((x, 134))[:3]
        count += r > 200 and g < 130 and b < 130
    return count


def critter_y(game):
    halves = objects(game, 2)
    if not halves:
        return None
    expect(len(halves), 2, "Chip Critter sprite halves")
    return halves[0][1] + 8


def approach(game, y):
    # Wait for the moving enemy to reach a position, avoiding the spawn blink.
    for _ in range(100):
        expect(health(game), 6, "health before contact")
        if critter_y(game) == y:
            return
        game.tick()
    raise AssertionError(f"critter did not approach y={y}")


def flashing(game):
    # The approved hurt art has 72 cream pixels. The walk poses have at
    # most 26, and a passing chip can contribute only 12 more.
    lane = game.screen.image.crop((72, 78, 88, 112))
    cream = sum(n for n, rgb in lane.getcolors()
                if rgb[0] > 220 and rgb[1] > 210 and rgb[2] > 150)
    return cream > 55


def kill(rom):
    with facing(rom, "down") as game:
        approach(game, 99)
        for hit in (1, 2):
            game.button("a")
            launched = False
            frames = []
            for tick in range(1, 16):
                game.tick()
                launched |= bool(shots(game))
                if flashing(game):
                    frames.append(tick)
                elif frames:
                    break
            if not launched or not frames:
                raise AssertionError(f"shot {hit}: launched={launched}, flash frames={frames}")
            expect(shots(game), [], f"shot {hit} consumed on impact")
            if hit == 1 and critter_y(game) is None:
                raise AssertionError("critter disappeared on first hit")
        for _ in range(6):
            game.tick()
            expect(critter_y(game), None, "critter gone after second hit")
        expect(health(game), 6, "health after kill")
    print("PASS two A presses: two distinct hit flashes and one defeated critter")


def dash_through(rom):
    with facing(rom, "down") as game:
        _, y = player(game)
        approach(game, y + 15)
        game.button("b")
        crossed = False
        for tick in range(1, 12):
            game.tick()
            expect(health(game), 6, f"dash-through health frame {tick}")
            cy = critter_y(game)
            if cy is not None and abs(player(game)[1] - cy) < 8:
                crossed = True
        expect(crossed, True, "player and critter overlapped mid-dash")
        expect(player(game)[1], y + 32, "dash endpoint")
        if critter_y(game) is None or critter_y(game) >= player(game)[1]:
            raise AssertionError("player did not pass the live critter")
    print("PASS dashed through the critter with all six half-hearts")


def contact(rom):
    with facing(rom, "down") as game:
        _, y = player(game)
        approach(game, y + 15)
        for _ in range(12):
            game.tick()
            if health(game) != 6:
                break
        expect(health(game), 5, "first contact")
        flickered = pushed = overlapped = False
        for elapsed in range(1, 61):
            game.tick()
            expect(health(game), 5 if elapsed < 60 else 4, f"contact +{elapsed}")
            if not objects(game, 0):
                flickered = True
                continue
            _, py = player(game)
            pushed |= py < y
            cy = critter_y(game)
            if pushed and cy is not None and abs(py - cy) < 14 and elapsed < 60:
                overlapped = True
        expect(pushed, True, "native knockback")
        expect(flickered, True, "player flicker during recovery")
        expect(overlapped, True, "critter returned during invulnerability")
    print("PASS standing contact: knockback, flicker, one hit until frame +60")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    parser.add_argument("--kill", action="store_true")
    parser.add_argument("--contact", action="store_true")
    args = parser.parse_args()
    data = args.rom.read_bytes()
    print("ROM SHA-256", sha256(data).hexdigest())
    if args.kill or not args.contact:
        kill(data)
    if args.contact or not args.kill:
        dash_through(data)
        contact(data)
