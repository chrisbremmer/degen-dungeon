"""Casino marquee and the One-Armed Bandit. Pixel grids only."""
from PIL import Image, ImageDraw, ImageOps
from room import VELVET, UI, WALL, RUG, room, stamp
from world import background


# Heavy bevel-cut letters composited at tile edges for a compact dictionary.
FONT = {
    'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31),
    'G': (15, 16, 16, 23, 17, 17, 15),
    'N': (17, 25, 29, 31, 23, 19, 17),
    'U': (17, 17, 17, 17, 17, 17, 14),
    'O': (14, 17, 17, 17, 17, 17, 14),
}


def logo(im, text, y, colors):
    d = ImageDraw.Draw(im)
    for i, ch in enumerate(text):
        x = 80-len(text)*8+i*16
        mask = set()
        for r, bits in enumerate(FONT[ch]):
            for bit in range(5):
                if bits & (16 >> bit):
                    for v in range(3):
                        for u in range(2 if bit in (1,3,4) else 3):
                            mask.add((x+1+[0,3,5,8,10][bit]+u, y+3*r+v))
        face = {(u+dx, v) for u,v in mask for dx in (0,1)}
        for u,v in face:
            d.line((u+1,v+1,u+1,v+2),fill=colors[2])
        for u,v in face:
            shade = 0 if v-y <= 9 or (u-1,v) not in face else 1
            if (u+1,v) not in face and v-y > 3:
                shade = 1
            d.point((u,v),colors[shade])



def shine(im, x, y, pal):
    stamp(im,x,y,"""
    ....1.... ....1.... ....0.... ...101... 110000011
    ...101... ....0.... ....1.... ....1....
    """,pal)


def title():
    im = Image.new('RGB',(160,144),WALL[3])
    d = ImageDraw.Draw(im)
    base = room()
    im.paste(base.crop((0,112,160,128)),(0,128))
    logo(im,'DEGEN',16,UI)
    logo(im,'DUNGEON',40,UI)
    for x in (0,144):
        im.paste(base.crop((x,16,x+16,80)),(x,0))
        im.paste(base.crop((x,0,x+16,16)),(x,72))
    # Winged gambling crown, a fluted pediment in solid brass.
    for y in range(3):
        x = 24 + 5*y
        d.line((x,6+y*3,159-x,6+y*3),fill=WALL[1],width=2)
        d.line((x,6+y*3,159-x,6+y*3),fill=WALL[0])
    d.rectangle((64,0,95,15),fill=UI[3])
    stamp(im,68,0,"""
    ...........00...........
    ..........0110..........
    00.........11.........00
    110........00........011
    .110......0110......011.
    .1110....011110....0111.
    ..1110..01122110..0111..
    ..10110011200211001101..
    ..10011111200211111001..
    ...111111112211111111...
    ...000000000000000000...
    ...222222222222222222...
    ....0111111111111110....
    ....0000000000000000....
    """,UI)
    for x in (24,120):
        shine(im,x+3,23,UI)
    # Ivory fans of playing cards and a broad prismatic coin.
    for side in (0,1):
        panel = Image.new('RGB',(56,24),WALL[3])
        dp = ImageDraw.Draw(panel)
        for y in (7,11,15):
            dp.line((0,y,55,y),fill=WALL[1])
            dp.line((0,y+1,55,y+1),fill=WALL[2])
        for j in range(3):
            ox,oy=21+j*6,5-j
            points=[(ox,oy+2),(ox+9,oy),(ox+12,oy+13),(ox+3,oy+15)]
            dp.polygon(points,fill=WALL[0],outline=WALL[3])
            dp.line((ox+4,oy+14,ox+11,oy+12),fill=WALL[1])
            dp.point((ox+2,oy+3),fill=WALL[2])
            dp.polygon([(ox+6,oy+5),(ox+9,oy+7),(ox+7,oy+10),(ox+4,oy+8)],fill=WALL[2])
        im.paste(panel if not side else ImageOps.mirror(panel),(16 if not side else 88,64))
    stamp(im,72,68,"""
    .....000000..... ...0011111100... ..011022220110.. .01022000022010.
    .01220000002210. 0102000110002010 0112001221002110 0112011111102110
    0112001111002110 0112000110002110 0102001111002010 .01220000002210.
    .01022000022010. ..011022220110.. ...0011111100... .....000000.....
    """,UI)
    return im


def result():
    im = room()
    d = ImageDraw.Draw(im)
    d.rectangle((8,8,151,119),fill=WALL[3])
    d.rectangle((8,120,151,127),fill=WALL[3])
    im.paste(room().crop((0,112,160,128)),(0,128))
    return im



def bank():
    im = room()
    d = ImageDraw.Draw(im)
    # Lower the carpet crest, leaving the three upper rows to the machine.
    clean = room()
    for y in range(40,104,8):
        for x in range(56,104,8):
            im.paste(clean.crop((x-32 if x<=80 else x+32,y,x-24 if x<=80 else x+40,y+8)),(x,y))
    for rad in (18,15):
        d.ellipse((79-rad,79-rad,80+rad,80+rad), fill=RUG[0], outline=RUG[1])
    stamp(im,68,73,"""
    ...........11...........
    ..........1111..........
    11.........11.........11
    111........11........111
    .111......1111......111.
    .1111....111111....1111.
    ..1111..111..111..1111..
    ..11111111....11111111..
    ..11111111....11111111..
    ...11111111..11111111...
    ...111111111111111111...
    ........................
    ....1111111111111111....
    ....1111111111111111....
    """,RUG)
    # Side panels connect the slot cabinet to the room walls.
    d.rectangle((16,0,143,47),fill=WALL[3])
    for x in (16,128):
        for y in (0,16):
            stamp(im,x,y,"""
            3333333333333333 3333222222223333 3332111111112333 3321113333111233
            3210133223310123 3210132112310123 3210132102310123 3210132102310123
            3210132102310123 3210132102310123 3210132112310123 3210133223310123
            3321113333111233 3332111111112333 3333222222223333 3333333333333333
            """,WALL)
        im.paste(clean.crop((0,0,16,16)),(x,32))
    for x in (32,112):
        # The uprights alternate brass ribs and banks of red lamps.
        stamp(im,x,0,"""
        3333333333333333 3330000000000333 3301111111111033 3011222222221103
        3012300000032103 3012311111132103 3012333333332103 3012222222222103
        """,WALL)
        for y in (8,16,24,32):
            stamp(im,x,y,"""
            3123322222233213 3123211111123213 3123210001123213 3123210011123213
            3123211111123213 3123322222233213 3123333333333213 3101111111111013
            """,VELVET)
        stamp(im,x,40,"""
        3012222222222103 3012333333332103 3012300000032103 3012311111132103
        3011222222221103 3301111111111033 3330000000000333 3333333333333333
        """,WALL)
    # Glass, inset bezels, and a 64px socket for the dynamic health strip.
    d.rectangle((48,0,111,7),fill=UI[3])
    d.rectangle((48,8,111,15),fill=WALL[2])
    d.line((48,8,111,8),fill=WALL[1])
    d.line((48,9,111,9),fill=WALL[0])
    for x in (48,72,96):
        stamp(im,x,10,"""
        1111111111111111 1110000000000111 3331111111111333
        3333333333333333 2222222222222222 1111111111111111
        """,WALL)
        # Placeholders are replaced by reel graphics at battle start.
        d.rectangle((x,16,x+15,31),fill=UI[0])
        d.rectangle((x,16,x+15,17),fill=UI[1])
        d.rectangle((x,30,x+15,31),fill=UI[1])
        stamp(im,x+3,19,"""
        3333333333 3222222223 3333333223 33....3223 .....3223.
        ....3223.. ...3223... ...3223... ...3223... ...3333...
        """,UI)
    for x in (64,88):
        for y in (16,24):
            stamp(im,x,y,"""
            32101123 32101123 32101123 32121123
            32122123 32101123 32101123 32101123
            """,WALL)
    # Coin chute and sawtooth grin.
    d.line((48,32,111,32),fill=WALL[0])
    d.line((48,33,111,33),fill=WALL[1])
    d.rectangle((48,34,111,44),fill=WALL[2])
    d.line((48,45,111,45),fill=WALL[1])
    d.line((48,46,111,46),fill=WALL[0])
    for x in (48,104):
        stamp(im,x,35,"""
        ..3333.. .301113. .312213. .301113. ..3333..
        """,WALL)
    d.rounded_rectangle((56,34,103,44), radius=3, fill=WALL[3])
    for x in range(59,101,6):
        stamp(im,x,35,"""
        11111 00000 10001 .101. ..1..
        ..... ..... .222. 21112
        """,WALL)
    return im


if __name__ == '__main__':
    background('title',title())
    background('result',result())
    background('bank',bank())
