"""Exercise the Milestone 1 stress room for 600 display frames or five minutes."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy

from check_combat import ROM, expect, objects, player, shots


CGB_REFRESH_HZ = 4194304 / 70224


def stress_indicator(game):
    # The window's thirteenth column (zero based) contains the lightning bolt.
    badge = game.screen.image.crop((104, 128, 112, 144))
    return sum(n for n, rgb in badge.getcolors() if rgb[0] >= 200) > 10


def measure(game, ticks):
    # Use a closed eight-direction path, with one new direction every 24 ticks.
    path = (("right",), ("right", "up"), ("up",), ("up", "left"),
            ("left",), ("left", "down"), ("down",), ("down", "right"))
    held = ()
    previous = (objects(game, 1), objects(game, 3))
    initial_actors = objects(game, 2)
    initial_player = player(game)
    player_moved = actors_moved = False
    full = changed = repeats = longest = 0
    max_chips = max_cards = 0

    for tick in range(ticks):
        direction = path[(tick // 24) % len(path)]
        if direction != held:
            for key in held:
                if key not in direction:
                    game.button_release(key)
            for key in direction:
                if key not in held:
                    game.button_press(key)
            held = direction
        game.tick()
        enemies = objects(game, 2)
        expect(len(enemies), 8, f"frame {tick}: four 16px enemies, two objects each")
        actors_moved |= enemies != initial_actors
        player_moved |= player(game) != initial_player
        chips, cards = objects(game, 1), objects(game, 3)
        if len(chips) > 2 or len(cards) > 3:
            raise AssertionError(f"frame {tick}: {len(chips)} chips, {len(cards)} cards")
        max_chips = max(max_chips, len(chips))
        max_cards = max(max_cards, len(cards))
        full += len(chips) + len(cards) == 5
        # Compare sorted OAM positions, ignoring changes in hardware slot order.
        if (chips, cards) != previous:
            changed += 1
            repeats = 0
        else:
            repeats += 1
            longest = max(longest, repeats)
        previous = (chips, cards)

    for key in held:
        game.button_release(key)
    print(f"Load: 4 enemies, peaks of {max_chips} chips and {max_cards} cards. "
          f"All 5 shots: {full}/{ticks} frames ({full/ticks:.1%}).")
    print(f"Projectile positions changed on {changed}/{ticks} display ticks "
          f"({changed/ticks:.1%}, ~{CGB_REFRESH_HZ*changed/ticks:.2f} updates/s). "
          f"Longest unchanged run: {longest} ticks. Emulator estimate only.")
    expect((max_chips, max_cards), (2, 3), "projectile maxima")
    expect(player_moved, True, "player moved under load")
    expect(actors_moved, True, "enemy positions changed")
    if full / ticks < 0.85:
        raise AssertionError("five simultaneous shots on fewer than 85% of frames")


def manual_fire(game):
    # Start puts us back at centre with both automatic lanes in use.
    game.button("start")
    game.tick(110, True)
    game.button("right")
    game.tick(6, True)
    x, y = player(game)
    expect(len(shots(game)), 2, "automatic chips before takeover")
    game.button_press("a")
    expected = []
    for tick in range(1, 39):
        if tick == 2:
            game.button_press("left")
        game.tick()
        px, py = player(game)
        expected = [(sx + 3, sy) for sx, sy in expected if sx + 7 <= 144]
        if tick in (2, 18, 34):
            expected.append((px + 8, py))
        if tick >= 2:  # OAM still shows the previous frame on the press.
            expect(shots(game), sorted(expected), f"stress strafe frame {tick}")
        if len(objects(game, 3)) > 3:
            raise AssertionError("too many cards during manual fire")
    if px >= x - 20 or py != y:
        raise AssertionError("failed to back away while firing")
    game.button_release("left")
    game.button_release("a")
    game.tick(60, True)
    expect(shots(game), [], "automatic chips stayed off after release")
    game.button("up")
    game.tick(6, True)
    x, y = player(game)
    game.button("a")
    game.tick(2, True)
    expect(shots(game), [(x, y - 8)], "tap aimed up")
    game.tick(10, True)
    expect(shots(game), [(x, y - 38)], "vertical shot across card lanes")
    expect(len(objects(game, 3)), 3, "all three cards still firing")
    game.button("start")
    game.tick(100, True)
    expect(len(shots(game)), 2, "Start restores both automatic lanes")
    print("PASS stress takeover, held aim, release, vertical tap and Start reset")


def stress(rom, ticks=600):
    game = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    try:
        game.set_emulation_speed(0)
        game.tick(100, True)
        expect(player(game), (80, 64), "practice spawn")
        expect(stress_indicator(game), False, "practice HUD")
        game.button("select")
        game.tick(100, True)
        expect(stress_indicator(game), True, "stress HUD")
        measure(game, ticks)
        manual_fire(game)
        # Release movement completely. A single Select press must return us
        # to the practice room with the one critter and no automatic shots.
        game.tick(4, True)
        game.button("select")
        game.tick(100, True)
        expect(stress_indicator(game), False, "return to practice HUD")
        expect(len(objects(game, 2)), 2, "one practice critter")
        expect(objects(game, 1) + objects(game, 3), [], "automatic shots cleared")
    finally:
        game.stop(save=False)
    print("PASS practice → stress → practice, actor and projectile budgets")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    parser.add_argument("--soak", action="store_true", help="run five emulated minutes")
    args = parser.parse_args()
    data = args.rom.read_bytes()
    print("ROM SHA-256", sha256(data).hexdigest())
    stress(data, round(300 * CGB_REFRESH_HZ) if args.soak else 600)
