"""Generate the brass scorecard and open door. Run from the root with Pillow."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'art'))
from counter import GLYPHS
from PIL import Image, ImageDraw

FONT = {**GLYPHS,
    "A":[14,17,17,31,17,17,17], "C":[15,16,16,16,16,16,15],
    "D":[30,17,17,17,17,17,30], "E":[31,16,16,30,16,16,31],
    "F":[31,16,16,30,16,16,16], "G":[15,16,16,23,17,17,15],
    "H":[17,17,17,31,17,17,17], "I":[14,4,4,4,4,4,14],
    "J":[7,2,2,2,2,18,12], "K":[17,18,20,24,20,18,17],
    "L":[16,16,16,16,16,16,31], "M":[17,27,21,21,17,17,17],
    "N":[17,17,25,21,19,17,17], "P":[30,17,17,30,16,16,16],
    "Q":[14,17,17,17,21,18,13], "R":[30,17,17,30,20,18,17],
    "U":[17,17,17,17,17,17,14], "V":[17,17,17,17,17,10,4],
    "W":[17,17,17,21,21,27,17], "X":[17,17,10,4,10,17,17],
    "Y":[17,17,10,4,4,4,4], "Z":[31,1,2,4,8,16,31],
    ".":[0,0,0,0,0,6,6], " ":[0]*7, "/":[1,1,2,4,8,16,16]
}
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ. /"
EXCUSES = [
    ("I WAS DUE.", "STILL AM."),
    ("LUCKY ROBE.", "WRONG SIZE."),
    ("THE DICE", "LOOKED HONEST."),
    ("I HAD A PLAN.", "HAD."),
    ("I WAS COUNTING", "THE BAD CARDS."),
    ("THE FLOOR", "WAS TILTED."),
    ("THE BUFFET", "WAS WORTH IT."),
    ("ONE MORE HAND.", "THEN TWO MORE."),
]
LINES = EXCUSES + [("THE HOUSE", "BLINKED FIRST.")]


def tile(rows):
    arr = bytes(int(c) if c != '.' else 3 for c in ''.join(rows))
    return Image.frombytes('L', (8, 8), arr)


def glyph(c):
    ink = '1' if c.isdigit() else '0'
    return tile(['.' + f'{n:05b}'.translate(str.maketrans('10',ink + '.')) + '..'
                 for n in FONT[c]] + ['........'])


def split(im):
    return [im.crop((x,y,x+8,y+8)) for y in range(0, im.height, 8)
            for x in range(0, im.width, 8)]


def heading(text):
    # Double-stroke slab letters, with light faces and a red drop shadow.
    field = Image.new("L", (96,16), 3)
    d = ImageDraw.Draw(field)
    for i,ch in enumerate(text):
        for y,row in enumerate(FONT[ch]):
            for x in range(5):
                if row & (16 >> x):
                    u, v = (96 - len(text)*16)//2 + 2 + 16*i + 2*x, 2*y
                    d.rectangle((u+1,v+1,u+3,v+2), fill=2)
                    d.rectangle((u,v,u+2,v+1), fill=0 if y<4 else 1)
    return split(field)


def gate():
    im = Image.new("L", (32,16), 3)
    d = ImageDraw.Draw(im)
    for x in (0,24):
        d.rectangle((x+1,0,x+6,15), fill=2)
        d.rectangle((x+2,0,x+5,15), fill=1)
        d.rectangle((x+3,0,x+4,15), fill=0)
        for y in (1,11):
            d.rectangle((x,y,x+7,y+3), fill=3)
            d.rectangle((x+1,y+1,x+6,y+2), fill=0)
    for i in range(6):
        d.line((15-i,1+i,16+i,1+i),fill=0)
    d.rectangle((14,7,17,10),fill=1)
    d.line((9,12,22,12),fill=2)
    d.line((8,14,23,14),fill=1)
    return split(im)


# Border tiles are mirrored by the CGB. Numbers 0..3 index the room palettes.
TRIM = {
    '+': ['........','.0000000','.0122111','.12..222','.12.0...','.112.222','.012.2..','.012.2..'],
    '-': ['........','00000000','11111111','22222222','........','22222222','........','........'],
    '|': ['.012.2..']*8,
    '=': ['........']*3 + ['111..111'] + ['........']*4,
    '*': ['........','...0....','..010...','.01110..','..010...','...0....','........','........'],
}
# Start with common tiles, followed by one of two mutually exclusive headings.
COMMON = [glyph(c) for c in ALPHABET] + [tile(r) for r in TRIM.values()]


def encode(im):
    for y in range(8):
        for bit in (0,1):
            yield sum(((im.getpixel((x,y)) >> bit) & 1) << (7-x) for x in range(8))


def board(won):
    index = {ch:i for i,ch in enumerate(ALPHABET + ''.join(TRIM))}
    grid = ["+--------------+", "|              |", "|              |",
            "|*============*|", "|ROOMS 0 WAVE 2|", "|KOS 0 " + ("HELD" if won else "LOST") + " 000|",
            "|BANKED     000|", "|HIT 00/00 000S|", "|              |", "|              |",
            "|   A * AGAIN  |", "+--------------+"]
    cells, attrs = [], []
    for y, row in enumerate(grid):
        assert len(row) == 16, row
        for x, ch in enumerate(row):
            colour = 0
            if y in (1,2) and 2<=x<14:
                cell = len(COMMON) + (y-1)*12 + x-2
                colour = 3
            else:
                cell = index[ch]
                if (4<=y<=9 or ch=='*') and ch != '|':
                    colour = 3
                if ch in '+|' and x==15:
                    colour |= 0x20
                if ch in '+-' and y==11:
                    colour |= 0x40
            cells.append(cell)
            attrs.append(0x08 | colour)
    return cells, attrs


def emit(name, values):
    lines = [f'static const UBYTE {name}[] = {{']
    for i in range(0,len(values),16):
        lines.append('    ' + ', '.join(f'0x{x:02x}' for x in values[i:i+16])+',')
    return lines + ['};']


def generate():
    assert len(COMMON) + 24 + 8 <= 80
    lines = ["/* Generated by tools/m2_summary.py. BG bank 1 only. */"]
    for name, tiles in [('base',COMMON),('busted',heading('BUSTED')),
                        ('clear',heading('CLEAR')),('gate',gate())]:
        lines += emit('dd_sheet_'+name, [x for im in tiles for x in encode(im)])
    loss, attrs = board(False)
    victory, _ = board(True)
    lines += emit('dd_sheet_map',loss) + emit('dd_sheet_attrs',attrs)
    lines += emit('dd_sheet_held',victory[5*16+7:5*16+11])
    lines += ["static const UBYTE dd_quips[][28] = {"]
    for a,b in LINES:
        assert max(len(a),len(b)) <= 14, (a,b)
        lines.append(f'    /* {a} {b} */')
        lines.append("    {" + ", ".join(str(ALPHABET.index(c)) for c in a.center(14)+b.center(14))+"},")
    lines += ["};"]
    (ROOT/'game/plugins/combat/engine/include/dd_summary_tiles.h').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    generate()
