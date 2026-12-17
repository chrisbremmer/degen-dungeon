"""Split a 7px counter across two rows so it aligns with the heart centers."""
from pathlib import Path
from PIL import Image, ImageColor

FONTS = Path(__file__).resolve().parents[1] / 'game/assets/fonts'
# Five bits per line, leftmost pixel first.
GLYPHS = {
    "B": [30,17,17,30,17,17,30],
    "O": [14,17,17,17,17,17,14],
    "T": [31,4,4,4,4,4,4],
    "S": [15,16,16,14,1,1,30],
    "0": [14,17,19,21,25,17,14],
    "1": [4,12,4,4,4,4,14],
    "2": [14,17,1,2,4,8,31],
    "3": [30,1,1,14,1,1,30],
    "4": [2,6,10,18,31,2,2],
    "5": [31,16,16,30,1,1,30],
    "6": [14,16,16,30,17,17,14],
    "7": [31,1,2,4,8,8,8],
    "8": [14,17,17,14,17,17,14],
    "9": [14,17,17,15,1,1,14],
}

if __name__ == '__main__':
    for half in (0,1):
        sheet = Image.new('RGB',(128,112),'#071821')
        for ch,rows in GLYPHS.items():
            row,col = divmod(ord(ch)-32,16)
            color = '#e0f8cf' if ch.isdigit() else '#86c06c'
            for y,bits in enumerate(rows,4):
                if y//8 != half:
                    continue
                for x in range(5):
                    if bits & (16 >> x):
                        sheet.putpixel((col*8+x+1,row*8+y%8),ImageColor.getrgb(color))
        sheet.save(FONTS / f'counter-{half}.png')
