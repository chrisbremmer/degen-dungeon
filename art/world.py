"""Rebuild the nine 0.5 scenes in game/build/world-stage with Pillow.

Run after world_scenes.py's sprite prerequisites have been exported. The stage
contains native GB Studio resources, with RGB contact sheets for art review.
"""
from itertools import groupby
import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from PIL import Image, ImageColor, ImageDraw
from room import room, stamp, VELVET, WALL, UI, RUG
from export import SHADES

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'game/build/world-stage'
BG = OUT / 'assets/backgrounds'
PALETTES = [WALL, VELVET, RUG, UI]
NAMES = ['The Ante Room', 'Flush Alley', 'The Velvet Rope', 'Double Down',
         'The Four Corners', 'The Last Table', 'Degen Dungeon', 'The Vault', 'The Ledger']
KEYS = [f'floor{i}' for i in range(1, 7)] + ['title', 'bank', 'result']
# Interior 16px cell masks. One is solid, LSB is the westernmost column.
PLANS = [
    [0, 0,    0x24, 0,    0,    0],
    [0, 0x04, 0,    0x40, 0x06, 0],
    [0, 0x20, 0,    0x04, 0x60, 0],
    [0, 0,    0x60, 0x20, 0x02, 0],
    [0, 0x24, 0,    0,    0x24, 0],
    [0, 0,    0x04, 0x04, 0x60, 0],
]
BOSS = [255, 255, 0, 0, 0, 0]


def uid(key):
    return str(uuid5(NAMESPACE_URL, 'degen-dungeon/world/' + key))


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + '\n')


def runs(values):
    out = []
    for n, group in groupby(values):
        count = len(list(group))
        out.append(f'{n:02x}' + (f'{count:x}+' if count > 1 else '!'))
    return ''.join(out)


def solid(plan, x, y):
    if not (1 <= x <= 8 and 1 <= y <= 6):
        return True
    return bool(plan[y - 1] & 1 << (x - 1))


def collisions(plan):
    return runs(15 if solid(plan, x//2, y//2) else 0
                for y in range(18) for x in range(20))


def background(key, im):
    # Every 8x8 cell selects one family. Any fifth colour is an export error.
    families = [[ImageColor.getrgb(c) for c in f] for f in PALETTES]
    indexed = Image.new('RGB', im.size)
    shades = [ImageColor.getrgb(c) for c in SHADES]
    attrs, tiles = [], set()
    for y in range(0, 144, 8):
        for x in range(0, 160, 8):
            cell = im.crop((x,y,x+8,y+8))
            colors = {rgb for _,rgb in cell.getcolors()}
            choices = [i for i,f in enumerate(families) if colors.issubset(f)]
            assert choices, (key,x,y,colors)
            i = choices[0]
            attrs.append(i)
            for row in range(8):
                for col in range(8):
                    rgb = cell.getpixel((col,row))
                    indexed.putpixel((x+col,y+row), shades[families[i].index(rgb)])
            tiles.add(indexed.crop((x,y,x+8,y+8)).tobytes())
    print(key, len(tiles), 'unique tiles')
    assert len(tiles) <= 128
    BG.mkdir(parents=True, exist_ok=True)
    indexed.save(BG / f'{key}.png')
    write(BG / f'{key}.png.gbsres',
          dict(_resourceType='background', id=uid(key+'/bg'), name=NAMES[KEYS.index(key)],
               symbol='bg_'+key, tileColors=runs(attrs), filename=key+'.png',
               width=20, height=18, imageWidth=160, imageHeight=144, autoColor=False))
    im.resize((640,576),Image.Resampling.NEAREST).save(OUT / f'{key}.png')


# Brass capital with a recessed rosette and fluted stem.
PILLAR = """
3333333333333333
3100000000000013
3011111111111103
3013333333333103
3013222112223103
3013211001223103
3013222112223103
3013333333333103
3111111111111113
3310000000000133
3211111111111123
3212102112012123
3212102112012123
3111111111111113
3222222222222223
3333333333333333
"""


def table(im, x, y):
    d = ImageDraw.Draw(im)
    def rect(l,t,r,b,i):
        d.rectangle((x+l,y+t,x+r,y+b),fill=VELVET[i])
    rect(0,0,31,15,3)
    rect(2,1,29,12,2)
    rect(1,2,30,10,2)
    rect(3,1,28,1,0)
    rect(2,2,29,2,1)
    rect(2,10,29,10,1)
    rect(4,11,27,11,0)
    for dx in [2,28]:
        rect(dx,3,dx+1,9,1)
        rect(dx,12,dx+1,14,2)
        rect(dx,13,dx,14,1)
    for dx in [6,22]:
        stamp(im,x+dx,y+4,'111 000 211 111 010',VELVET)
    stamp(im,x+11,y+4,'111.111.1 101.101.1 111.111.1 111.111.1 101.101.1',VELVET)


def medallion(im, idx):
    # Interchangeable weave, no bright marks that can be mistaken for shots.
    if idx == 0:
        return
    d = ImageDraw.Draw(im)
    d.rectangle((68,52,91,75),fill=RUG[0])
    ink = RUG[1]
    if idx == 1:
        d.polygon([(70,61),(70,58),(73,55),(77,55),(80,58),(83,55),(87,55),
                   (89,57),(89,62),(80,72),(79,72)],fill=ink)
    elif idx == 2:
        d.polygon([(79,53),(80,53),(88,63),(88,64),(80,74),(79,74),(71,64),(71,63)],fill=ink)
    elif idx == 3:
        for x,y in ((75,63),(84,63)):
            d.ellipse((x-6,y-6,x+6,y+6),outline=ink,width=2)
        d.line((71,62,71,64),fill=ink)
        d.line((88,62,88,64),fill=ink)
    elif idx == 4:
        for x,y in ((75,65),(84,65),(79,58)):
            d.ellipse((x-5,y-5,x+5,y+5),fill=ink)
        d.polygon([(79,65),(80,65),(84,73),(75,73)],fill=ink)
    else:
        stamp(im,72,55,"""
        1111111111111111 1111111111111111 1111111111111111 1111111111111111
        1111......11111. .........11111.. ........11111... .......11111....
        ......11111..... .....11111...... .....1111....... ....11111.......
        ....1111........ ...11111........ ...11111........ ...1111.........
        """,RUG)


def layout(idx):
    im = room()
    medallion(im, idx)
    plan = PLANS[idx]
    assert all(not row & 0x18 for row in plan)
    for sx,sy in [(32,32),(128,32),(80,32),(32,64)]:
        for dx in (-7,7):
            for dy in (-7,7):
                assert not solid(plan, (sx+dx)//16, (sy+dy)//16)
    for y, mask in enumerate(plan, 1):
        for x in range(1,9):
            bit = 1 << (x-1)
            if not mask & bit or mask & (bit >> 1):
                continue
            if mask & (bit << 1):
                table(im, x*16, y*16)
            else:
                stamp(im, x*16, y*16, PILLAR, WALL)
    return im


if __name__ == '__main__':
    for i,key in enumerate(KEYS[:6]):
        background(key, layout(i))
