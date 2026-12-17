"""Export the hand-drawn room to native GB Studio palette indices."""
import json
from itertools import groupby
from pathlib import Path
from PIL import Image, ImageColor
from room import RUG, WALL, VELVET, UI, room, hud

ASSETS = Path(__file__).resolve().parents[1] / 'game' / 'assets'
SHADES = ['#e0f8cf', '#86c06c', '#306850', '#071821']


def export_room(hearts=False):
    scene = room()
    if hearts:
        hud(scene)
    palettes = [[ImageColor.getrgb(c) for c in family]
                for family in (WALL, VELVET, RUG, UI)]
    indexed = Image.new('RGB', scene.size)
    tiles = []
    for y in range(0,144,8):
        for x in range(0,160,8):
            pixels = scene.crop((x,y,x+8,y+8))
            colors = {color for count,color in pixels.getcolors()}
            slot = next(i for i,p in enumerate(palettes) if colors.issubset(p))
            tiles.append(slot)
            for row in range(8):
                for col in range(8):
                    shade = palettes[slot].index(pixels.getpixel((col,row)))
                    indexed.putpixel((x+col,y+row),ImageColor.getrgb(SHADES[shade]))
    target = ASSETS / 'backgrounds' / 'ante.png'
    indexed.save(target)
    sidecar = target.with_suffix('.png.gbsres')
    data = json.loads(sidecar.read_text())
    runs = []
    for slot, group in groupby(tiles):
        length = len(list(group))
        runs.append(f'{slot:02x}' + (f'{length:x}+' if length>1 else '!'))
    data['tileColors'] = ''.join(runs)
    sidecar.write_text(json.dumps(data,indent=2)+'\n')

UP = """
....22..222...
...22122112...
..21111111122.
..21111111112.
..2111111112..
..2211111122..
...22222222...
..2100000012..
.211100001112.
.212111111212.
..2211111122..
..2100000012..
22001121110022
.22222..22222.
"""
RIGHT = """
.....22.222...
....2112112...
...2111111122.
..21111222222.
..2111200002..
..2120200202..
...2222000002.
...211120002..
..211112002...
..210021202...
...22200002...
...21121112...
..22002220022.
...2222.22222.
"""


def export_player():
    from hashlib import sha1
    from room import REGULAR, stamp
    sheet = Image.new('RGB',(96,16),'#65ff00')
    for facing,grid in enumerate([REGULAR,UP,RIGHT]):
        for step in range(2):
            frame = Image.new('RGB',(16,16),'#65ff00')
            rows = grid.split()
            if step:
                rows[-2:] = (['..2000222112..','..2222.220002.'] if facing==2
                             else ['..21121220002.', '..2200022222..'])
            stamp(frame,1,1,' '.join(rows),[SHADES[0],SHADES[1],SHADES[3]])
            sheet.paste(frame,((facing*2+step)*16,0))
    png = ASSETS / 'sprites' / 'regular.png'
    sheet.save(png)
    sidecar = png.with_suffix('.png.gbsres')
    data = json.loads(sidecar.read_text())
    data['checksum'] = sha1(png.read_bytes()).hexdigest()
    sidecar.write_text(json.dumps(data,indent=2)+'\n')


if __name__ == '__main__':
    export_room()
    export_player()
