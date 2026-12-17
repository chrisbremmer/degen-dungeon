"""Check the Milestone 0 ROM across two cold boots with isolated cartridge RAM."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pyboy import PyBoy

BUILD = Path(__file__).resolve().parents[1] / 'game/build'
ROM = BUILD / 'degen-dungeon.gbc'


def cold_boot(rom, battery=None):
    game = PyBoy(BytesIO(rom), window="null", ram_file=battery, sound_emulated=False)
    saved = BytesIO()
    try:
        game.set_emulation_speed(0)
        game.tick(180, True)
        if game.memory[0xFF4A] != 128:
            raise RuntimeError("HUD window must begin at pixel 128")
        frame = game.screen.image.convert("RGB")
    finally:
        game.stop(ram_file=saved)
    saved.seek(0)
    return frame, saved


def read_counter(frame):
    # Decode the five displayed glyphs independently of the game's RAM.
    top = next(y for y in range(128,138) if frame.getpixel((114,y))[0] > 180)
    digits = []
    for x in range(113, 153, 8):
        rows = tuple(sum((frame.getpixel((x + i, y))[0] > 180) << (4 - i)
                         for i in range(5)) for y in range(top, top + 7))
        digits.append({
            (14,17,19,21,25,17,14): "0",
            (4,12,4,4,4,4,14): "1",
            (14,17,1,2,4,8,31): "2",
        }[rows])
    return "".join(digits)


if __name__ == "__main__":
    rom = ROM.read_bytes()
    print("ROM SHA-256", sha256(rom).hexdigest())
    first, battery = cold_boot(rom)
    second, _ = cold_boot(rom, battery)
    first.save(BUILD / "boot-1.png")
    second.save(BUILD / "boot-2.png")
    counts = read_counter(first), read_counter(second)
    print("Visible BOOTS readings", *counts)
    if counts != ("00001", "00002"):
        raise SystemExit("Expected 00001 on clean RAM and 00002 after power cycling")
    print("PASS • cold reboot with only battery RAM preserved")
