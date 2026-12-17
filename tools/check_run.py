"""Exercise the native run loop. Use symbols only to arrange the specified test situations."""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
from pyboy import PyBoy
from check_combat import expect, player, objects

ROM = Path(__file__).resolve().parents[1] / "game/build/degen-dungeon-m3.gbc"

class Game:
    def __init__(self, path):
        lines = (Path(str(path)+".debug")/"symbols.noi").read_text().splitlines()
        self.addr = {s[1][1:]:int(s[2],16) for line in lines
                     if len(s:=line.split())==3 and s[0]=="DEF" and s[1].startswith("_")}
        self.g = PyBoy(BytesIO(path.read_bytes()), window="null", sound_emulated=False)
        self.g.set_emulation_speed(0)
        self.m = self.g.memory
        self.tick(160)
        self.put(fixed_seed=17,crit_enabled=0)
    def tick(self,n=1):
        self.g.tick(n, True)
    def key(self,k,frames=32):
        self.g.button(k,delay=3)
        self.tick(frames)
    def read(self,name):
        p=self.addr[name]
        return self.m[p] + (256*self.m[p+1] if name in ("chips","boss_hp","best_cashout") else 0)
    def put(self,**kw):
        for name,v in kw.items():
            p=self.addr[name]
            self.m[p]=v&255
            if name in ("chips","boss_hp","best_cashout"):self.m[p+1]=v>>8
    def pos(self,x,y):
        p = self.addr["actors"]+1
        self.m[p:p+4] = list(((x-8)*32).to_bytes(2,"little")+(y*32).to_bytes(2,"little"))
    def clear(self):
        self.tick(6)
        self.put(wave=2,enemies_alive=0,wave_delay=0,spawn_timer=0)
        for i in range(1,8):
            self.m[self.addr["foes"]+i*FOE_SIZE]=0
        self.tick(15)
        expect(self.read("gate_open"),1,"open door")
        self.pos(80,64)
        self.tick(40)
    def exit(self):
        self.pos(80,23)
        self.key("up",50)
    def mode(self,n):
        expect(self.read("menu"),n,"screen")
    def close(self):
        self.g.stop(save=False)

FOE_SIZE=13

def route(path):
    t = Game(path)
    try:
        t.key("a", 100)
        visited = []
        for room, screen in enumerate([4,3,5,3,3],1):
            expect(t.read("room_number"), room, "room")
            visited.append(t.read("layout"))
            if room == 2:
                expect(t.read("bet_live"), 1, "live bet")
                expect(t.read("chips"), 0, "stake removed")
            t.clear()
            t.mode(screen)
            if room == 2:
                expect(t.read("chips"), 30, "unhurt bet pays")
                t.put(hp=4, chips=14)
                t.key("down")
                t.key("up")
                expect(t.m[1, 0x9883], 14, "grey Cocktail")
                t.key("a")
                t.mode(3)
                expect(t.read("hp"), 4, "insufficient funds")
                t.put(chips=15)
                t.key("a")
                expect((t.read("hp"),t.read("chips")),(6,0),"Cocktail")
            else:
                if screen == 3:
                    t.key("up")
                t.key("a")
            t.mode(0)
            if room < 5:
                t.exit()
                if t.read("menu")==2:
                    t.key("a" if room == 1 else "b",110)
                else:
                    t.tick(75)
        expect(len(set(visited)),5,"unique layouts")
        print("PASS 5 layouts, bet, payouts, grey/available Cocktail and cash",visited)
    finally:
        t.close()


def combat(path):
    t = Game(path)
    try:
        t.key("a",70)
        t.put(bet_live=1)
        t.g.button_press("a")
        for _ in range(100):
            t.tick()
            if t.read("kills"): break
        expect((t.read("chips"),t.read("heat")),(11,1),"kill")
        t.g.button_release("a")
        for _ in range(650):
            t.tick()
            if t.read("hp")<6: break
        expect((t.read("bet_live"),t.read("heat")),(0,0),"contact cancels")
        t.clear()
        expect(t.read("chips"),11,"no payout")
        print("PASS kill +1 chip and Heat, contact resets Heat and loses bet")
    finally:
        t.close()


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--rom",type=Path,default=ROM)
    path=parser.parse_args().rom
    first = []
    for seed in (1,2):
        t = Game(path)
        t.put(fixed_seed=seed)
        t.key("a",100)
        first.append(t.read("layout"))
        t.close()
    expect(len(set(first)),2,"two different first rooms")
    print("PASS first rooms for seeds 1 and 2",first)
    route(path)
    combat(path)
