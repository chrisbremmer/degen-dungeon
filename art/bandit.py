"""The Bandit's CGB sprite sheets and reel tiles. All artwork is pixel grids."""
from hashlib import sha1
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image
from combat import GB_COLORS
from room import stamp

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "game/build/world-stage/assets/sprites"
# Lever: brass knob, white-hot flash, glow with star rays, and pulse.
LEVER = """
.....2222.....
....200112....
...20001112...
...20111112...
...21111112...
....211112....
.....2222.....
.....2012.....
.....2012.....
...22201222...
..2000000112..
.201122221112.
.211111111112.
.222222222222.
"""
GLOW = """
.0...2222...0.
000.200002.000
.0.20010002.0.
...20111002...
00.20010002.00
....200002....
.0...2222...0.
....020120....
...0.2012.0...
...22201222...
..2000000002..
.200022220002.
.201111111012.
.222222222222.
"""
BAR = """
..............
..............
..............
...22222222...
..2000000002..
.201111111112.
.222222222222.
20111110111112
20111100011112
20111110111112
21111111111112
22222222222222
.222222222222.
..............
"""
COIN = """
..2222..
.200002.
20111102
20100112
21100112
21111112
.211112.
..2222..
"""


def shadow(distance):
    """Four animated warning corners and the shadow of the falling ingot."""
    rows = [list(line) for line in """
2222......2222
200........002
20..........02
2............2
..............
..............
......22......
......22......
..............
...22222222...
2.2222222222.2
20222222222202
20022222222002
2222......2222""".split()]
    if distance:
        for y, row in enumerate(BAR.split()[3:3+distance]):
            for x, p in enumerate(row):
                if p != '.':
                    rows[y][x] = p
    return '\n'.join(''.join(row) for row in rows)


def sprites(key, name, frames, palette=4, size=14):
    def uid(label):
        return str(uuid5(NAMESPACE_URL, f'degen-dungeon/sprites/{key}/{label}'))

    offset = (16 - size) // 2
    slices = (4,) if size == 8 else (0, 8)
    sheet = Image.new("RGB", (16 * len(frames), 16), "#65ff00")
    poses = []
    for i, grid in enumerate(frames):
        assert len(grid.split()) == size and all(len(r) == size for r in grid.split())
        stamp(sheet, i * 16 + offset, offset, grid, GB_COLORS)
        tiles = [dict(id=uid(f"frame/{i}/{x}"), x=x, y=0, sliceX=i * 16 + x, sliceY=0,
                      flipX=False, flipY=False, palette=0, paletteIndex=palette,
                      objPalette="OBP0", priority=False) for x in slices]
        poses.append(dict(id=uid(f"frame/{i}"), tiles=tiles))
    animations = [dict(id=uid(f"animation/{i}"), frames=poses if not i else
                       [dict(id=uid(f"empty/{i}"), tiles=[])]) for i in range(8)]
    state = dict(id=uid("state"), name="", animationType="fixed", flipLeft=False,
                 animations=animations)
    png = STAGE / f'{key}.png'
    sheet.save(png)
    data = dict(_resourceType="sprite", id=uid("sheet"), name=name, symbol=f"sprite_{key}",
                states=[state], numTiles=len(slices) * len(frames),
                canvasOriginX=0, canvasOriginY=0, canvasWidth=16, canvasHeight=16,
                boundsX=offset, boundsY=offset-8, boundsWidth=size, boundsHeight=size,
                animSpeed=255, filename=png.name, width=sheet.width, height=sheet.height,
                checksum=sha1(png.read_bytes()).hexdigest())
    png.with_suffix(".png.gbsres").write_text(json.dumps(data, indent=2) + "\n")


def export():
    STAGE.mkdir(parents=True, exist_ok=True)
    sprites("lever", "Bandit Lever", [LEVER, LEVER.replace("1", "0"), GLOW,
                                      GLOW.translate(str.maketrans("01", "10"))])
    sprites("bar", "Falling Gold", [shadow(0), shadow(0).replace("0","1"),
                                      shadow(3), shadow(6), BAR, BAR.replace("1","0")])
    sprites("coin", "Red Coin", [COIN], 3, 8)


# BG3 index order: ivory, gold, cherry, ink. Two adjacent half-symbols
# can share a 16x16 reel as the strips slide by in 8-pixel steps.
CHERRIES = """
1111111111111111
1000000033333001
0000000332233000
0000003322330000
0000030333000000
0000300030000000
0033330033333000
0330223330223300
0302223302222300
0322223322222300
0322223322222300
0032233032223000
0003300003330000
0000000000000000
1000000000000001
1111111111111111
"""
SEVEN = """
1111111111111111
1000000000000001
0033333333333300
0032222222222300
0032033333223300
0033330032223000
0000000332233000
0000000322230000
0000003322330000
0000003222300000
0000033223300000
0000032223000000
0000032223000000
0000033333000000
1000000000000001
1111111111111111
"""
BARS = """
1111111111111111
1000000000000001
0000000000000000
0033333333333300
0333333333333330
0300330300300330
0303030303030330
0300330003003330
0303030303030330
0300330303030330
0333333333333330
0033333333333300
0000000000000000
0000000000000000
1000000000000001
1111111111111111
"""
LIT = "33333333 30000003 30111113 30122223 30222223 32222223 33333333 33333333"
UNLIT = "33333333 31111113 31333333 31333333 31333333 33333333 33333333 33333333"
SHADOW = """
2222233333322222
2333333333333332
2333333223333332
2333333223333332
2333333223333332
3333333223333333
3333333223333333
3333333333333333
3333333333333333
3333333223333333
3333333223333333
2333333333333332
2333333333333332
2333333333333332
2333333333333332
2222233333322222
"""


def export_reels():
    lines = ["/* Generated by art/bandit.py. Order is row-major per symbol. */",
             "static const UBYTE reel_tiles[] = {"]
    for grid in (CHERRIES, SEVEN, BARS, LIT, UNLIT, SHADOW):
        rows = grid.split()
        assert len(rows) in (8, 16) and all(len(row) == len(rows) for row in rows)
        for y in range(0, len(rows), 8):
            for x in range(0, len(rows), 8):
                tile = [sum(((int(p) >> bit) & 1) << (7-i)
                            for i, p in enumerate(row[x:x+8]))
                        for row in rows[y:y+8] for bit in (0, 1)]
                lines.append("    " + ", ".join(f"0x{v:02x}" for v in tile) + ",")
    lines.append("};")
    (ROOT / 'game/plugins/combat/engine/include/dd_reel_tiles.h').write_text(
        "\n".join(lines) + "\n")


if __name__ == "__main__":
    export()
    export_reels()
