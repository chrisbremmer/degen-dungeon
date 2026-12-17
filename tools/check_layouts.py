"""Validate the nine native GB Studio scenes independently of the generators.

Run with Pillow from any working directory. Tests geometry and resource bindings.
Movement, gate timing and actual scene changes still need ROM playtests.
"""
from collections import deque
import json
from pathlib import Path
import re

from PIL import Image

GAME = Path(__file__).resolve().parents[1] / "game"
PROJECT = GAME / "project"
ASSETS = GAME / "assets"
FLOORS = [f"floor{i}" for i in range(1, 7)]
SCENES = ["title", *FLOORS, "bank", "result"]
# Reference plans for the world and combat plug-in. Bit 0 = x16..31.
MASKS = [
    (0, 0, 0x24, 0, 0, 0),
    (0, 4, 0, 0x40, 6, 0),
    (0, 0x20, 0, 4, 0x60, 0),
    (0, 0, 0x60, 0x20, 2, 0),
    (0, 0x24, 0, 0, 0x24, 0),
    (0, 0, 4, 4, 0x60, 0),
]
DASH = {"adv_dash_active": 1, "adv_dash_mask": 251, "adv_dash_dist": 32*32,
        "adv_dash_frames": 8, "adv_dash_ready_frames": 40}
ENTRY = (80, 96)


def read(path):
    return json.loads(path.read_text())


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def unpack(encoded):
    """A two-digit hex byte is followed by ! or a hexadecimal run length and +."""
    cells, offset = [], 0
    for match in re.finditer(r"([0-9a-f]{2})(?:!|([0-9a-f]+)\+)", encoded):
        check(match.start() == offset, "malformed RLE")
        offset = match.end()
        count = int(match[2] or "1", 16)
        check(1 <= count <= 360, "invalid run length")
        cells.extend([int(match[1], 16)] * count)
    check(offset == len(encoded) and len(cells) == 360, "expected 20 × 18 cells")
    return cells


def geometry(key, cells):
    # A blocked 16px cell must be solid in all four underlying 8px tiles.
    walls = set()
    for y in range(9):
        for x in range(10):
            values = {cells[(2*y+j)*20+2*x+i] for j in range(2) for i in range(2)}
            check(values in ({0}, {15}), f"{key}: partial collision at {x},{y}")
            if values == {15}:
                walls.add((x, y))
            if x in (0, 9) or y in (0, 7, 8):
                check((x, y) in walls, f"{key}: open boundary or HUD at {x},{y}")
    return walls


def walkable(key, walls):
    # Flood every legal centre of a 14 × 14 body at single-pixel resolution.
    # A centre can never fit through an 8px gap. Diagonal shortcuts are excluded.
    fits = {(x, y) for x in range(23, 138) for y in range(23, 106)
            if all((u//16, v//16) not in walls
                   for u in (x-7, x+6) for v in (y-7, y+6))}
    check(ENTRY in fits, f"{key}: blocked spawn")
    queue, reached = deque([ENTRY]), {ENTRY}
    while queue:
        x, y = queue.popleft()
        for p in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
            if p in fits and p not in reached:
                reached.add(p)
                queue.append(p)
    check(fits == reached, f"{key}: {len(fits-reached)} unreachable body centres")
    if key == "bank":
        check((120, 56) in reached, "boss: lever inaccessible")
        return
    check(all((x,y) not in walls for x in (4,5) for y in (3,4)),
          f"{key}: blocked reward area")
    check(all((x, 23) in reached for x in range(72, 89)),
          f"{key}: unreachable north door threshold")
    for x,y in ((32,32), (128,32), (80,32), (32,64), (32,56)):
        check((x,y) in reached, f"{key}: unreachable spawn {(x,y)}")
        check((x-80)**2 + (y-96)**2 >= 48**2, f"{key}: spawn near entry")


def art(key, scene, walls):
    bg = ASSETS / "backgrounds" / f"{key}.png"
    meta = read(bg.with_suffix(".png.gbsres"))
    check(scene["backgroundId"] == meta["id"], f"{key}: wrong background binding")
    attrs = unpack(meta["tileColors"])
    check(max(attrs) <= 7, f"{key}: invalid palette")
    with Image.open(bg) as image:
        check(image.size == (160,144), f"{key}: background dimensions")
        tiles = {image.crop((x,y,x+8,y+8)).tobytes()
                 for y in range(0,144,8) for x in range(0,160,8)}
        check(len(tiles) <= 128, f"{key}: overlay tile reservation")
        if key in FLOORS:
            for y in range(2,14):
                for x in range(2,18):
                    # Carpet uses jade (slot 2). Pillars and tables have their own inks.
                    check((attrs[20*y+x] != 2) == ((x//2,y//2) in walls),
                          f"{key}: art and collisions differ at 8px tile {(x,y)}")
            check(image.crop((64,0,96,16)).tobytes() == image.crop((64,112,96,128)).tobytes(),
                  f"{key}: closed doors misaligned")
        return image.tobytes()


def bindings(key, path, scene, sprites):
    actors = sorted((read(p) for p in (path / "actors").glob("*.gbsres")),
                    key=lambda a: a["_index"])
    expected = []
    if key in FLOORS:
        expected = ["critter"]*3 + ["die"]*2 + ["sharp"]*2
    if key == "bank":
        expected = ["critter"]*3 + ["lever"] + ["bar"]*3
    check([a["_index"] for a in actors] == list(range(len(expected))), f"{key}: pool slots")
    check([sprites[a["spriteSheetId"]] for a in actors] == expected, f"{key}: actor order")
    if key == "bank":
        check((actors[3]["x"],actors[3]["y"]) == (14,7), "boss: lever anchor")
    inputs, fields, slots = set(), {}, {}
    for e in scene["script"]:
        a = e["args"]
        if e["command"] == "EVENT_SET_INPUT_SCRIPT":
            inputs.update(a["input"])
        elif e["command"] == "EVENT_ENGINE_FIELD_SET":
            fields[a["engineFieldKey"]] = a["value"]["value"]
        elif e["command"] == "EVENT_LOAD_PROJECTILE_SLOT":
            n = a["slot"]
            check(n not in slots and 0 <= n < 5, f"{key}: projectile slot {n}")
            slots[n] = sprites[a["spriteSheetId"]]
    check({"a", "b", "start"} <= inputs, f"{key}: missing button script")
    check(DASH.items() <= fields.items(), f"{key}: dash setup")
    if expected:
        check(slots[0] == "chip" and slots[1] == ("coin" if key == "bank" else "card"),
              f"{key}: wrong projectile definitions")
    return [scene["id"], *(a["id"] for a in actors), *(e["id"] for e in scene["script"])]


def main():
    root = PROJECT / "scenes"
    check({p.parent.name for p in root.rglob("scene.gbsres")} == set(SCENES), "scene inventory")
    cfg = read(PROJECT / "settings.gbsres")
    check(cfg["colorMode"] == "color", "Color Only required")
    check(cfg["startSceneId"] == read(root / "title/scene.gbsres")["id"], "title on boot")
    check((8*cfg["startX"]+8, 8*cfg["startY"]) == ENTRY, "player entrance")
    fields = read(PROJECT / "engine_field_values.gbsres")["engineFieldValues"]
    check(any(f["id"] == "PROJECTILES_COLLISION_SPREAD" and f["value"] == "EVERY_FRAME"
              for f in fields), "projectile collision spread")
    sprites = {}
    for path in (ASSETS / "sprites").glob("*.png.gbsres"):
        sheet = read(path)
        name = path.name.split(".")[0]
        sprites[sheet["id"]] = name
        if name in {"regular","die","sharp","critter","lever","bar"}:
            check([sheet["bounds"+k] for k in ("X","Y","Width","Height")] == [1,-7,14,14],
                  f"{name}: collision body")
    check(sprites[cfg["defaultPlayerSprites"]["ADVENTURE"]] == "regular", "player art")
    ids, plans, images = [], [], set()
    for key in SCENES:
        path = root / key
        scene = read(path / "scene.gbsres")
        check(scene["symbol"] == "scene_"+key and scene["type"] == "ADVENTURE", key)
        check((scene["width"],scene["height"]) == (20,18), f"{key}: scene dimensions")
        ids.extend(bindings(key, path, scene, sprites))
        walls = geometry(key, unpack(scene["collisions"]))
        images.add(art(key, scene, walls))
        if key in FLOORS or key == "bank":
            walkable(key, walls)
            mask = tuple(sum(1 << (x-1) for x in range(1,9) if (x,y) in walls)
                         for y in range(1,7))
            if key in FLOORS:
                plans.append(mask)
            else:
                check(mask == (255,255,0,0,0,0), "boss cabinet footprint")
    check(len(set(ids)) == len(ids), "duplicate actor, scene or event ID")
    check(len(images) == 9, "duplicate background")
    check(len(set(plans)) == 6 and plans == MASKS, "duplicate layout or obstacle mask mismatch")
    print("PASS nine Adventure scenes, distinct art, actor pools and startup bindings")
    print("PASS six collision masks, 14px reachability, spawns, rewards, gates and boss lever")


if __name__ == "__main__":
    main()
