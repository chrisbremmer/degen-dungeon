"""Check production defaults, stack clearance, rendered sound and naturally rolled critical hits."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from pyboy import PyBoy
import numpy as np
from check_combat import expect
from check_run import Game

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-v05.gbc"


def music(g, label, frames=55):
    samples = []
    for _ in range(frames):
        g.tick(1, True, True)
        samples.append(g.sound.ndarray.copy())
    signal = np.concatenate(samples).astype(float)
    rms = np.std(signal, axis=0)
    if min(rms) <= 0 or len(np.unique(signal)) < 8:
        raise AssertionError(f"{label} audio did not vary on both channels")
    print("PASS", label, "audio variation L/R", rms.round(2))
    return signal.tobytes()


def release(path):
    # Read symbols only. Use a new power-on with the ROM's actual settings.
    ref = Game(path)
    addr = ref.addr
    ref.close()
    assert 0xdf00 - addr["_map_tile_offset"] >= 512, "insufficient stack reserve"
    g = PyBoy(BytesIO(path.read_bytes()), window="null", sound_emulated=True)
    g.set_emulation_speed(0)
    m = g.memory
    def read(k):
        return m[addr[k]]
    try:
        g.tick(160, True, True)
        names = "fixed_seed crit_enabled forced_reel show_damage".split()
        expect([read(k) for k in names], [0, 1, 0, 0], "release flags")
        title = music(g, "title")
        g.button("a", delay=3)
        g.tick(85,True,True)
        expect(read("room_number"),1,"room")
        floor = music(g, "floor")
        assert title != floor
        # Set up a high-Heat target and a clear lane. Do not change the RNG.
        m[addr["heat"]] = 5
        m[addr["room_number"]] = 5
        m[addr["menu"]] = 2
        g.button("b",delay=3)
        g.tick(80, True, True)
        expect(read("room_number"),6,"arena")
        assert music(g, "boss") != floor
        m[addr["actors"]+1:addr["actors"]+5] = list((112*32).to_bytes(2,"little")+(96*32).to_bytes(2,"little"))
        g.button_press("a")
        hits = set()
        for _ in range(250):
            g.tick(1,True,True)
            if read("dd_hit_pause"):
                hits.add(read("last_damage") // (2 if read("glow_timer") else 1))
            if {2,4} <= hits:
                break
        assert {2,4} <= hits, f"missing a normal or critical hit at Heat 5: {hits}"
        print("PASS standard and critical hits with production RNG")
        m[addr["boss_hp"]:addr["boss_hp"]+2] = [1,0]
        g.tick(120,True,True)
        g.button_release("a")
        expect(read("won"),1,"cash out")
        payout = music(g, "payout")
        g.button("a",delay=3)
        g.tick(45, True, True)
        g.button("a",delay=3)
        g.tick(110,True,True)
        expect(read("menu"),1,"return to title")
        g.button("a",delay=3)
        g.tick(100, True, True)
        m[addr["hp"]] = 0
        g.tick(90,True,True)
        expect(read("menu"),7,"bust")
        assert music(g, "bust") != payout
        expect([read(k) for k in names], [0,1,0,0], "intact flags")
        expect(read("_map_tile_offset"),0,"undamaged tile offset")
        print("PASS release flags and stack clearance through both endings")
    finally:
        g.stop(save=False)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, default=ROM)
    release(parser.parse_args().rom)
