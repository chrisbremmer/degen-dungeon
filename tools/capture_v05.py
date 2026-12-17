"""Reproduce a cartridge contact sheet using the same encounter fixtures as QA."""
from PIL import Image
from check_run import Game
from check_release import ROM


def capture(path):
    t = Game(path)
    sheet = Image.new("RGB",(496,296),"#21182f")
    def grab(x,y):
        sheet.paste(t.g.screen.image,(168*x,152*y))
    try:
        grab(0,0)
        t.key("a",110)
        grab(1,0)
        t.clear()
        grab(2,0)
        t.key("a")
        t.exit()
        grab(0,1)
        t.key("a",100)
        t.clear()
        t.key("up")
        grab(1,1)
        t.key("a")
        t.put(room_number=5,menu=2,forced_reel=2,bet_live=0)
        t.key("b",100)
        for _ in range(120):
            if t.read("boss_state")==2:
                break
            t.tick()
        t.tick(14)
        grab(2,1)
    finally:
        t.close()
    dest = path.parents[2]/"docs"/"v05.png"
    sheet.resize((992,592),Image.Resampling.NEAREST).save(dest)


if __name__=="__main__":
    capture(ROM)
