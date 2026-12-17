"""Capture the alternate room test from the native ROM at 3× screen size."""
from PIL import Image

from check_room import ROM, alternate


if __name__ == "__main__":
    frames = []
    alternate(ROM.read_bytes(), frames)
    frames = [f.convert("P", palette=Image.Palette.ADAPTIVE).resize(
        (480, 432), Image.Resampling.NEAREST) for f in frames]
    # Round endpoints in centiseconds, sampling every third display refresh.
    times = [round(i * 3 * 70224 * 100 / 4194304) for i in range(len(frames) + 1)]
    out = ROM.parent / "milestone-2.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], loop=0, disposal=1,
                   duration=[10 * (b - a) for a, b in zip(times, times[1:])])
    print(f"{out}: {times[-1] / 100:.2f} seconds")
