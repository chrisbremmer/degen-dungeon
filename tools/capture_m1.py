"""Record a continuous Milestone 1 playthrough. The ROM supplies every pixel."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image
from pyboy import PyBoy

BUILD = Path(__file__).resolve().parents[1] / "game" / "build"
ROM = BUILD / "degen-dungeon-m1.gbc"
GIF = BUILD / "milestone-1.gif"


def play(game):
    held = set()
    tick = 0

    def hold(frames, *buttons):
        nonlocal held, tick
        for key in held.difference(buttons):
            game.button_release(key)
        for key in buttons:
            if key not in held:
                game.button_press(key)
        held = set(buttons)
        for _ in range(frames):
            game.tick()
            if tick % 2 == 0:
                yield game.screen.image.convert("RGB")
            tick += 1

    # Backpedal with a downward volley, then swing across the carpet.
    game.tick(114, True)
    yield from hold(10)
    yield from hold(2, "a")
    yield from hold(29, "up", "a")
    yield from hold(10)
    yield from hold(28, "down", "right")
    yield from hold(3, "left")
    yield from hold(2, "a")
    yield from hold(28, "a", "right")
    yield from hold(6, "left")
    yield from hold(8, "b")
    yield from hold(10)

    # Restart practice. Dash when the 16px sprite is centered on y=79,
    # then turn around and fire while backing away toward the bottom wall.
    yield from hold(2, "start")
    for _ in range(140):
        yield from hold(1)
        if any(s.on_screen and s.attr_palette_number == 2 and s.y == 71
               for s in map(game.get_sprite, range(40))):
            break
    else:
        raise RuntimeError("No critter at the crossing. Check the practice route.")
    yield from hold(10, "b")
    yield from hold(1, "up")
    yield from hold(1, "a")
    yield from hold(28, "a", "down")
    yield from hold(24, "up")

    # Switch to the stress room and strafe across the full projectile pool.
    yield from hold(2, "select")
    yield from hold(56)
    yield from hold(12, "left")
    yield from hold(4, "up")
    yield from hold(2, "a")
    yield from hold(34, "a", "right")
    yield from hold(8, "b")
    yield from hold(28, "up", "left")
    yield from hold(4, "left")
    yield from hold(2, "a")
    yield from hold(34, "a", "down")
    yield from hold(22, "left", "down")
    yield from hold(24, "up", "a")


def capture():
    rom = ROM.read_bytes()
    print("ROM SHA-256", sha256(rom).hexdigest())
    game = PyBoy(BytesIO(rom), window="null", sound_emulated=False)
    try:
        game.set_emulation_speed(0)
        frames = list(play(game))
    finally:
        game.stop(save=False)

    # GIF stores whole centiseconds. Round absolute times to avoid drift.
    times = [round(i * 2 * 70224 * 100 / 4194304) for i in range(len(frames) + 1)]
    durations = [10 * (b - a) for a, b in zip(times, times[1:])]
    scaled = [f.convert("P", palette=Image.Palette.ADAPTIVE).resize(
        (480, 432), Image.Resampling.NEAREST) for f in frames]
    scaled[0].save(GIF, save_all=True, append_images=scaled[1:], duration=durations,
                   loop=0, disposal=1)
    print(f"{GIF}: {times[-1] / 100:.2f} seconds, {GIF.stat().st_size:,} bytes")


if __name__ == "__main__":
    capture()
