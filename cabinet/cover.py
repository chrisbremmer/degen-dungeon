"""Draw the Cabinet poster in original room colors. Run with Python and Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

ink, purple, red, ruby = '#16152d', '#563450', '#e44050', '#872945'
gold, cream, sun, brown = '#ffaf29', '#fff2cf', '#fff9bd', '#b77346'
mint, teal, blue = '#afe1d6', '#264054', '#2671dc'
poster = Image.new('RGB', (128, 192), ink)
pen = ImageDraw.Draw(poster)
rect, line = pen.rectangle, pen.line

def circle(x, y, r, color):
    pen.ellipse((x-r, y-r, x+r, y+r), color)

def star(x, y, r=3):
    line((x-r, y, x+r, y), sun)
    line((x, y-r-1, x, y+r+1), sun)
    rect((x-1, y-1, x+1, y+1), cream)

def chip(x, y, r):
    for delta, color in [(0, ink), (1, brown), (2, gold), (4, ink), (5, gold)]:
        circle(x, y, r-delta, color)
    for u, v in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        a, b = x + (r-3)*u, y + (r-3)*v
        rect((a-1, b-1, a+1, b+1), cream)

def letters(text, y, step):
    rows = dict(D='1e11111111111e', E='1f10101e10101f', G='0f10101711110f',
                N='11191915131311', U='1111111111110e', O='0e11111111110e')
    for edge, drop, c in [(2, 2, ink), (1, 1, ruby), (0, 1, red), (0, 0, gold)]:
        for i, ch in enumerate(text):
            for j, bits in enumerate(bytes.fromhex(rows[ch])):
                for k in range(5):
                    if not bits & (16 >> k):
                        continue
                    x = (128 - (len(text)*6-1)*step)//2 + (6*i+k)*step
                    v = y + j*3 + drop
                    rect((x-edge, v-edge, x+step-1+edge, v+2+edge),
                         cream if j < 3 and drop == 0 else c)

# Velvet drapes and the brass rim of the machine.
for r, c in [(85, purple), (76, ruby), (62, red), (56, gold), (51, brown)]:
    circle(63, 114, r, c)
for x in (0, 104):
    for i, color in enumerate([ruby, red, ruby, purple]):
        rect((x+i*6, 0, x+i*6+5, 117), color)
    rect((x, 95, x+23, 98), gold)
for inset, color in [(0, ink), (2, gold), (5, brown), (8, ruby), (10, ink)]:
    rect((9+inset, 61+inset, 107-inset, 137), color)
for x in range(14, 105, 8):
    circle(x, 66, 2, sun)
for x in (23, 48, 73):
    rect((x, 76, x+21, 108), brown)
    rect((x, 79, x+21, 103), cream)
    line([(x+4, 84), (x+17, 84), (x+8, 100)], red, 4)
    line([(x+4, 85), (x+4, 88)], red, 3)
line((113, 114, 117, 72), ink, 7)
line((113, 114, 117, 72), gold, 3)
for size, color in [(10, ink), (8, red), (6, gold)]:
    circle(117, 72, size, color)
circle(115, 70, 2, cream)
letters('DEGEN', 6, 4)
letters('DUNGEON', 32, 3)
rect((0, 130, 127, 191), teal)
for x in range(-12, 145, 16):
    line((x, 130, x+64, 194), '#579c99')
    line((x, 130, x-64, 194), '#579c99')
rect((0, 130, 127, 133), gold)
for x in (4, 101):
    rect((x, 138, x+22, 163), ink)
    rect((x+1, 139, x+21, 162), red)
    rect((x+1, 139, x+18, 157), cream)
    for a, b in [(5, 5), (14, 5), (10, 10), (5, 15), (14, 15)]:
        circle(x+a, 138+b, 2, ink)

# The Regular, enlarged from the game's own room.py style sheet.
pose = """
....22..222...
...22122112...
.22111111122..
..21122222222.
..2220000002..
..2020200202..
...220000002..
..2102002012..
.211102001112.
.202110211202.
..2211121122..
..2100000012..
22001210110022
.22222..22222.
"""
pen.ellipse((22, 174, 106, 188), ink)
for j, row in enumerate(pose.split()):
    for i, val in enumerate(row):
        if val != '.':
            x, y = 29 + 5*i, 111 + 5*j
            rect((x, y, x+4, y+4), [cream, blue, ink][int(val)])
for point in [(19, 116, 11), (98, 121, 9), (117, 178, 13), (9, 184, 17), (86, 187, 7)]:
    chip(*point)
for point in [(8, 32), (119, 31), (37, 116), (111, 120), (25, 171), (100, 172)]:
    star(*point)
poster.resize((1024, 1536), Image.Resampling.NEAREST).save(Path(__file__).with_name('cover.png'))
