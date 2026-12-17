"""Stage combat sheets in game/build/art, or just M2 enemies with --attacks."""
from argparse import ArgumentParser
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
2..222222222.2
.220002000212.
.200000002112.
2222222222112.
2111000112102.
2111000112112.
2111000112112.
2111101112112.
2111111112102.
2111101112112.
211110111212..
21111111122...
.222222222....
..222..222....
"""
# The white warning mark and red front face jitter two pixels between
# extremes. Feet stay planted, so the world position needn't oscillate.
DIE_SHAKE = """
.2...22222222.
2..22000200022
..200000000212
..222222222212
..211100011212
..211100011202
..211100011212
..211110111212
..211111111212
..211110111202
..21111011122.
..2111111112..
...22222222...
..222..222....
"""
DIE_TUMBLE = """
.....22.......
....20022.....
...20000022...
...2000000022.
..200002200002
..200002200002
.2000000000022
.2000000000022
20000000000212
22200000000212
.212200000212.
..21122000212.
....21122212..
......22222...
"""
DIE_ROLL = """
......2222....
....22000022..
..220000000022
.2000220022022
.2000220022022
.2000000000212
20002200220212
20002200220212
20000000002112
2200000022112.
212200221112..
.2112211112...
...2111122....
.....222......
"""
DIE_STUN = """
..1........2..
.101..22..202.
..1...2....2..
....222222222.
..220000000012
.2000000000112
22222222222112
20202002022102
20020000202112
2020200202212.
200000000022..
.2222222222...
..22....22....
.222....222...
"""
# The usual red-to-ivory hurt flash is too subtle on the pale die. Blink
# the pips out as well, leaving its two dark edges to hold the silhouette.
DIE_HURT = """
...2222222222.
..200000000002
.2000000000002
20000000000002
22222222220002
20000000020002
20000000020002
20000000020002
20000000020002
20000000020002
2000000002002.
200000000202..
.2222222222...
..22....22....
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
.........22222
..222222.20002
.2111111220102
.2111111220002
.2000000222222
2222222222202.
.202202022112.
.22222222112..
21220221112...
2111221112....
.21211212.....
.21111112.....
.22222222.....
2222..2222....
"""
SHARP_THROW = """
....222222....
...21111112...
...21111112...
...20000002...
..2222222222..
...20220202...
...22222222222
..212202211002
.2111221112222
2102121122....
.22121112.....
..2111112.....
.22222222.....
222....2222...
"""


def step(grid, feet):
    return " ".join(grid.split()[:-2] + feet.split())


def enemy(key, name, front, back, side, stride, side_stride, *, hurt=None, actions=()):
    # A pale flash preserves the outline of the struck enemy during hit stop.
    hurt = hurt or front.replace("1", "0")
    poses = [front, step(front, stride), back, step(back, stride),
             side, step(side, side_stride), hurt]
    poses.extend(grid for _, grid in actions)
    if len(poses) > 12:
        raise ValueError(f"{name} exceeds the 12-pose sprite limit")
    export(key, name, 2, poses, actions=actions)


def export(key, name, palette, grids, *, projectile=False, actions=()):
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
        # Engine frame 12 is Hurt. Fixed poses follow it in declaration order.
        for source, (label, _) in enumerate(actions, start=7):
            states.append(state(label, {0: [source]}))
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
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--attacks", action="store_true",
                        help="export just the Die and Sharp to game/build/m2_sprites")
    if parser.parse_args().attacks:
        OUT = OUT.parent / "m2_sprites"
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        export("chip", "Chip Flick", 1, [SHOT], projectile=True)
        export("card", "Thrown Card", 3, [CARD], projectile=True)
        enemy("critter", "Chip Critter", CRITTER, CRITTER_UP, CRITTER_RIGHT,
              "..222....22... .........2222.", "...222...22... .........2222.")
    OUT.mkdir(parents=True, exist_ok=True)
    enemy("die", "Loaded Die", DIE, DIE_UP, DIE_RIGHT,
          ".2222222222... .222......22..", "...2222222222. ...222......22",
          hurt=DIE_HURT,
          actions=[("Tell", DIE_TELL), ("Shake", DIE_SHAKE), ("Tumble", DIE_TUMBLE),
                   ("Roll", DIE_ROLL), ("Stun", DIE_STUN)])
    enemy("sharp", "Card Sharp", SHARP, SHARP_UP, SHARP_RIGHT,
          ".222222222.... ...22222......", "..22222222.... ....22222.....",
          actions=[("Tell", SHARP_TELL), ("Throw", SHARP_THROW)])
