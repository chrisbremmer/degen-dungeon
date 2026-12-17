"""Stage combat sheets and native sidecars under game/build/art for integration."""
import json
from hashlib import sha1
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image

from room import CARD, CRITTER, DIE, SHARP, SHOT, stamp

OUT = Path(__file__).resolve().parents[1] / "game" / "build" / "art"
GB_COLORS = ["#e0f8cf", "#86c06c", "#071821"]

# The chip's far face carries a diamond stamp. Edge stripes move as it steps.
CRITTER_UP = """
....222222....
..2211001122..
.201122221102.
.212211112212.
21021100112012
21021000012012
21121000012112
21021100112012
.212211112212.
.201122221102.
..2211001122..
....222222....
...22....22...
..222....222..
"""
CRITTER_RIGHT = """
.....22222....
...22001112...
..2111222202..
..2112111122..
.200210010112.
.200210210212.
.211210210212.
.211210010112.
..2112111122..
..2111222202..
...22001112...
.....22222....
.....22..22...
.....222.222..
"""

# Different pip counts keep the faces readable through a turn.
DIE_UP = """
...2222222222.
..200000000012
.2000200020112
20000000001112
22222222221112
20000000021112
20220022021012
20000000021112
20220022021112
20000000021012
2022002202112.
200000000212..
.2222222222...
..22....22....
"""
DIE_RIGHT = """
.222222222....
210000000022..
2110002000022.
21110000000002
21112222222222
21112000000002
21012002200002
21112002200002
21012000000002
21112000002202
.2112000002202
..212000000002
...2222222222.
....22....22..
"""
DIE_TELL = """
..2........2..
2..22222222..2
.220020020022.
20000000000002
22222222222112
21111000112112
21011000112102
21111000112112
21111101112112
21011111112102
2111100011212.
211110001122..
.2222222222...
..222..222....
"""

SHARP_UP = """
..222222......
.21111112.....
.21111112.....
.20000002.....
2222222222....
.22222222.....
.20000002..22.
21221122122002
21112211120102
22111111220002
.211111122222.
.21111112.....
.22222222.....
.222..2222....
"""
SHARP_RIGHT = """
...222222.....
..21111112....
..21111112....
..20000002....
.2222222222...
..22222022.22.
..222220222022
..211222020202
.2111121202102
.2111122020102
..211112202002
..21111212222.
..22222222....
..222..2222...
"""
SHARP_TELL = """
..222222..2222
.21111112.2002
.21111112.2012
.20000002.2002
22222222222222
.202202022112.
.22222222112..
21220221112...
2111221112....
211212112.....
.21211212.....
.21111112.....
.22222222.....
2222..2222....
"""


def step(grid, feet):
    return " ".join(grid.split()[:-2] + feet.split())


def enemy(key, name, front, back, side, stride, side_stride, tell=None):
    # A pale flash preserves the outline of the struck enemy during hit stop.
    hurt = front.replace("1", "0")
    poses = [front, step(front, stride), back, step(back, stride),
             side, step(side, side_stride), hurt]
    if tell:
        poses.append(tell)
    export(key, name, 2, poses)


def export(key, name, palette, grids, *, projectile=False):
    """Each projectile needs only one 8×16 hardware object, centered at x=4."""
    size = 8 if projectile else 14
    offset = (16 - size) // 2
    slices = (4,) if projectile else (0, 8)
    sheet = Image.new("RGB", (16 * len(grids), 16), "#65ff00")
    for index, grid in enumerate(grids):
        rows = grid.split()
        if len(rows) != size or any(len(row) != size for row in rows):
            raise ValueError(f"{key} frame {index} must be {size}×{size}")
        stamp(sheet, index * 16 + offset, offset, grid, GB_COLORS)

    def uid(part):
        return str(uuid5(NAMESPACE_URL, f"degen-dungeon/sprites/{key}/{part}"))

    def state(name, sequences, style="fixed"):
        animations = []
        for index in range(8):
            path = f"{name}/animation/{index}"
            frames = []
            for pos, source in enumerate(sequences.get(index, [None])):
                frame = f"{path}/{pos}"
                tiles = [] if source is None else [
                    dict(id=uid(f"{frame}/{x}"), x=x, y=0, sliceX=source * 16 + x,
                         sliceY=0, flipX=False, flipY=False, palette=0,
                         paletteIndex=palette, objPalette="OBP0", priority=False)
                    for x in slices
                ]
                frames.append(dict(id=uid(frame), tiles=tiles))
            animations.append(dict(id=uid(path), frames=frames))
        return dict(id=uid(f"state/{name}"), name=name, animationType=style,
                    flipLeft=(style == "multi_movement"), animations=animations)

    if projectile:
        states = [state("", {0: [0]})]
    else:
        # Editor order is R L U D. The engine maps this to D R U L and
        # mirrors R to get L. Keep each walking cycle two frames long.
        states = [
            state("", {0: [4], 2: [2], 3: [0], 4: [5, 4], 6: [3, 2], 7: [1, 0]},
                  "multi_movement"),
            state("Hurt", {0: [6]}),
        ]
        if len(grids) > 7:
            states.append(state("Tell", {0: [7]}))
    png = OUT / f"{key}.png"
    sheet.save(png)
    data = dict(_resourceType="sprite", id=uid("sheet"), name=name, symbol=f"sprite_{key}",
                states=states, numTiles=len(slices) * len(grids),
                canvasOriginX=0, canvasOriginY=0, canvasWidth=16, canvasHeight=16,
                boundsX=offset, boundsY=offset-8, boundsWidth=size, boundsHeight=size,
                animSpeed=7, filename=png.name, width=sheet.width, height=sheet.height,
                checksum=sha1(png.read_bytes()).hexdigest())
    png.with_suffix(".png.gbsres").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    export("chip", "Chip Flick", 1, [SHOT], projectile=True)
    export("card", "Thrown Card", 3, [CARD], projectile=True)
    enemy("critter", "Chip Critter", CRITTER, CRITTER_UP, CRITTER_RIGHT,
          "..222....22... .........2222.", "...222...22... .........2222.")
    enemy("die", "Loaded Die", DIE, DIE_UP, DIE_RIGHT,
          ".2222222222... .222......22..", "...2222222222. ...222......22", DIE_TELL)
    enemy("sharp", "Card Sharp", SHARP, SHARP_UP, SHARP_RIGHT,
          ".222222222.... ...22222......", "..22222222.... ....22222.....", SHARP_TELL)
