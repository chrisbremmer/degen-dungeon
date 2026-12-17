"""Exercise the title, pause card, bust and replay using only controller input.

All text checks use the displayed pixels. The only hardware reads are the
visible sprite positions and both banks of the background tile map.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy

from check_combat import expect, objects, player
from check_hits import health
from make_menus import FONT, heading

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m3.gbc"


def lettering(image, x, y, word):
    """Return whether the 5x7 foreground mask matches the complete label."""
    pixels = image.load()
    for col, letter in enumerate(word):
        for line, bits in enumerate(FONT[letter]):
            for i in range(5):
                ink = max(pixels[8*(x+col)+1+i, 8*y+line][:3]) > 96
                if ink != bool(bits & (16 >> i)):
                    return False
    return True


def label(game, x, y, word):
    if not lettering(game.screen.image, x, y, word):
        raise AssertionError(f"missing visible {word!r} at tile ({x}, {y})")


def wait_for(game, condition, description, limit):
    for _ in range(limit // 4):
        game.tick(4, True)
        if condition():
            return
    raise AssertionError(f"{description} did not appear in {limit} frames")


def title(game):
    wait_for(game, lambda: lettering(game.screen.image, 6, 14, "PRESS A"),
             "title prompt", 240)
    game.tick(8, True)
    label(game, 1, 12, "BEST CASH-OUT")
    label(game, 16, 12, "000")


def enter(game):
    game.button("a", delay=3)
    wait_for(game, lambda: health(game) == 6 and len(objects(game, 2)) == 6,
             "three hearts and three enemies", 200)
    game.tick(4, True)
    expect(player(game), (80, 96), "bottom entrance")
    expect(health(game), 6, "starting health")


def playfield(game):
    # Compare both tile IDs and CGB attributes through a menu round trip.
    return tuple(bytes(game.memory[bank, addr:addr+20])
                 for bank in (0, 1) for addr in range(0x9820, 0x99e0, 32))


def pause(game, key):
    before = playfield(game)
    location = player(game)
    game.button("start", delay=3)
    wait_for(game, lambda: lettering(game.screen.image, 6, 12, "B RESUME"),
             "build screen", 100)
    game.tick(5, True)
    label(game, 7, 2, "ROOM 1")
    label(game, 5, 4, "CHIP FLICK")
    label(game, 7, 5, "EMPTY")
    label(game, 7, 6, "EMPTY")
    label(game, 6, 7, "NO PAIR")
    label(game, 9, 9, "CHIPS 010")
    label(game, 4, 10, "NO SIDE BET")
    expect(health(game), 6, "hearts during pause")
    game.button(key, delay=3)
    wait_for(game, lambda: playfield(game) == before, f"{key} restoring background", 80)
    game.tick(5, True)
    expect(player(game), location, f"{key} preserves position")
    expect(health(game), 6, f"{key} preserves health")


def bust(game):
    # Stay in the open centre lane. Let the enemies defeat the player.
    wait_for(game, lambda: lettering(game.screen.image, 6, 13, "A AGAIN"),
             "bust scorecard", 1800)
    game.tick(6, True)
    pixels = game.screen.image.load()
    for n, tile in enumerate(heading("BUSTED")):
        x, y = 24 + 8*(n % 14), 16 + 8*(n // 14)
        for j in range(8):
            for i in range(8):
                ink = max(pixels[x+i, y+j][:3]) > 96
                if ink != (tile.getpixel((i, j)) != 3):
                    raise AssertionError(f"BUSTED heading pixel mismatch at {(x+i, y+j)}")
    label(game, 3, 5, "ROOMS CLEAR")
    label(game, 16, 5, "0")
    label(game, 3, 7, "LOST")
    label(game, 14, 7, "010")
    label(game, 3, 8, "BANKED")
    label(game, 14, 8, "000")


def screens(data):
    game = PyBoy(BytesIO(data), window="null", sound_emulated=False)
    try:
        game.set_emulation_speed(0)
        title(game)
        enter(game)
        print("PASS title, empty record and first room with three full hearts")
        for key in ("start", "b"):
            pause(game, key)
        print("PASS Start opens build, Start/B restore the playfield, HUD and position")
        bust(game)
        game.button("a", delay=3)
        title(game)
        enter(game)
        print("PASS BUSTED with zero banked, A to title, A starts a new full-health run")
    finally:
        game.stop(save=False)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    data = parser.parse_args().rom.read_bytes()
    print("ROM SHA-256", sha256(data).hexdigest())
    screens(data)
