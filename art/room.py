"""Degen Dungeon | 160 x 144 room and art review. Run with Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageColor

ART = Path(__file__).resolve().parent
# Each family has four background indices, light to dark.
WALL = ['#ffdc85', '#b77346', '#563450', '#221932']
VELVET = ['#ffd572', '#d74b49', '#872945', '#221932']
RUG = ['#afe1d6','#99d2c8','#579c99','#264054']
UI = ['#fff2bd','#ffc655','#ff5866','#221932']
HERO = ['#fff2cf','#2671dc','#16152d']
FOE = ['#fff1ca','#e44050','#211832']
CHIP = ['#fff9bd','#ffaf29','#442044']

def stamp(im,x,y,grid,palette):
    for j,row in enumerate(grid.strip().split()):
        for i,p in enumerate(row):
            if p!='.':
                im.putpixel((x+i,y+j), ImageColor.getrgb(palette[int(p)]))


def room():
    im=Image.new('RGB',(160,144),WALL[3])
    d=ImageDraw.Draw(im)
    def box(x,y,w,h,color):
        d.rectangle((x,y,x+w-1,y+h-1),fill=color)
    # Quilted carpet, narrow woven selvedge and corner stitches.
    box(16,16,128,96,RUG[0])
    for y in range(16,112):
        for x in range(16,144):
            u,v=abs(x%16-8),abs(y%16-8)
            if u+v==8 or u+v<=1:
                d.point((x,y),RUG[1])
    # Spade woven into the centre, all in the same two yarns.
    for y in range(44,84):
        for x in range(60,100):
            r = (x-79.5)**2 + (y-63.5)**2
            if r <= 19**2:
                d.point((x,y),RUG[int(17**2 <= r or 14**2 <= r < 15**2)])
    d.polygon([(79,53),(80,53),(89,62),(89,66),(86,69),(83,69),
               (81,67),(82,71),(84,73),(75,73),(77,71),(78,67),
               (76,69),(73,69),(70,66),(70,62)],RUG[1])
    d.rectangle((16,16,143,111),outline=RUG[3])
    d.rectangle((17,17,142,110),outline=RUG[2])
    d.rectangle((20,20,139,107),outline=RUG[2])
    box(18,18,124,2,RUG[1])
    for y in (16,104):
        for x in (16,136):
            stamp(im,x,y,"""
            33333333 32222223 32000023 32022023
            32022023 32000023 32222223 33333333""",RUG)
    # Brass-banded woodwork. The two entry recesses stay closed.
    for y in [0,112]:
        for x in range(16,144,16):
            box(x,y+1,16,14,WALL[2])
            box(x,y+2,16,1,WALL[1])
            box(x,y+12,16,1,WALL[1])
            box(x,y+13,16,1,WALL[3])
            box(x+1,y+4,14,7,WALL[3])
            stamp(im,x+2,y+5,"""
            .....1...... ....121..... 112120211211
            ....121..... .....1......""",WALL)
        for x in [16,56,96,136]:
            stamp(im,x,y,"""
            33333333 00000000 11111111 33233233
            32122123 32122123 32122123 32122123
            32122123 32122123 32122123 33233233
            11111111 00000000 31111113 33333333""",WALL)
        box(64,y,32,16,WALL[3])
        for x in [65,91]:
            box(x,y+1,4,14,WALL[1])
            box(x,y+1,1,14,WALL[0])
            box(x,y+4,4,8,WALL[2])
            box(x+1,y+5,1,6,WALL[1])
        box(72,y+1,16,14,VELVET[2])
        for x in [72,74,84,87]:
            box(x,y+2,1,12,VELVET[1])
        box(79,y+1,2,14,WALL[3])
        stamp(im,74,y+1,"""
        ....3333.... ...300003... ..30333303.. .3033003303.
        303300003303 303000000303 330000000033 330000000033
        303003300303 303330033303 .3030000303. ..30333303..
        ...300003... ....3333....""",VELVET)
    for x in (0,144):
        for y in range(16,112,16):
            box(x+1,y,14,16,VELVET[2])
            box(x+3,y,10,16,WALL[3])
            for dx in [2,13]: box(x+dx,y,1,16,VELVET[1])
            box(x+5,y,6,15,VELVET[2])
            box(x+6,y,1,14,VELVET[1])
            stamp(im,x+4,y+3,"""
            ...33... ..3003.. .301103. 30122103
            30122103 .301103. ..3003.. ...33...""",VELVET)
        for y in [0,112]:
            stamp(im,x,y,"""
            3333333333333333 3100000000000013 3011111111111113 3013333333333113
            3013222112223113 3013221001223113 3013210110123113 3013101001013113
            3013101001013113 3013210110123113 3013221001223113 3013222112223113
            3013333333333113 3011111111111113 3111111111111113 3333333333333333""",WALL)
    # Ruby lamps flank the table. Shaded caps keep them dimmer than the shot.
    for x in (0,144):
        for y in (32,80):
            stamp(im,x,y,"""
            3333333333333333 3222222222222223 3223333333333223 3230111111110323
            3233100000013323 3232310000132323 3232310110132323 3232310110132323
            3232310110132323 3232311111132323 3233111111113323 3233333333333323
            3222331111332223 3222233113322223 3222223333222223 3333333333333333""",VELVET)
    return im

HEART="""
.222..222. 2002222222 2022222222 2222222222
.22222222. ..222222.. ...2222... ....22....
"""

def hud(im):
    for x in (6,19,32):
        stamp(im,x,132,HEART,UI)


# A 14px body, one-pixel outlines. A curl, shawl collar, sash and slippers.
REGULAR="""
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
CRITTER="""
....222222....
..2211001122..
.201122221102.
.212211112212.
21021011012012
21020211202012
21120211202112
21021111112012
.212211112212.
.201122221102.
..2211001122..
....222222....
...22....22...
..222....222..
"""
DIE="""
...2222222222.
..200000000012
.2000200020112
20000000001112
22222222221112
20000000021112
20220022021012
20220022021112
20002200021112
20220022021012
2022002202112.
200000000212..
.2222222222...
..22....22....
"""
SHARP="""
..222222......
.21111112.....
.21111112.....
.20000002.....
2222222222....
.20220202.22..
.2222222220222
21220220202002
21112202020102
21121220200102
.212112202002.
.21111122222..
.22222222.....
.222..2222....
"""
SHOT="""
..2222.. .200002. 20111102 20100102
21100112 21111112 .211112. ..2222..
"""
CARD="""
..222222 ..200002 .2201022 .201102.
.201002. 2200022. 200002.. 222222..
"""

def mockup():
    im=room()
    hud(im)
    stamp(im,45,72,REGULAR,HERO)
    stamp(im,31,31,CRITTER,FOE)
    stamp(im,100,72,DIE,FOE)
    stamp(im,113,33,SHARP,FOE)
    stamp(im,74,75,SHOT,CHIP)
    stamp(im,91,52,CARD,FOE)
    for i in range(5):
        stamp(im,55+i*8,132,"""
        ...0.. ..00.. .010.0 .01110 011110 011010 .1001. ..11..
        """, UI if i<3 else [WALL[2],WALL[2]])
    stamp(im,101,132,"..0.. .010. 01110 01110 .010. ..0.. ..0.. .....",VELVET)
    stamp(im,117,132,SHOT,CHIP)
    for i,glyph in enumerate(["01110 10001 10011 10101 11001 10001 01110",
                              "00100 01100 00100 00100 00100 00100 01110",
                              "11111 00001 00010 00100 00100 01000 01000"]):
        stamp(im,130+i*8,133,glyph.replace('0','.'),[None,UI[0]])
    im.save(ART/'combat.png')
    im.resize((800,720),Image.Resampling.NEAREST).save(ART/'combat-5x.png')

if __name__=='__main__':
    mockup()
