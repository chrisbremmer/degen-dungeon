"""Stage the native room, title, summary and boss Adventure scenes.

Run art/world.py and the boss sprite exporter before this script.
"""
import json
from world import ROOT, OUT, KEYS, NAMES, BOSS, PLANS, collisions, uid, write

PROJECT = OUT / "project"
FIELDS = {"adv_dash_active": 1, "adv_dash_mask": 251, "adv_dash_dist": 1024,
          "adv_dash_frames": 8, "adv_dash_ready_frames": 40}


def sheet(name):
    for base in [OUT, ROOT / 'game']:
        path = base / 'assets/sprites' / f'{name}.png.gbsres'
        if path.is_file():
            return json.loads(path.read_text())['id']
    raise FileNotFoundError(name)


def startup(key):
    events = []

    def add(command, **args):
        event = dict(id=uid(f'{key}/event/{len(events)}'), command='EVENT_'+command, args=args)
        events.append(event)
        return event

    if key not in ('title','result'):
        for n in (1,0):
            sprite = 'chip' if not n else 'coin' if key == 'bank' else 'card'
            add('LOAD_PROJECTILE_SLOT', slot=n, spriteSheetId=sheet(sprite), spriteStateId='',
                speed=1.5 if n else 3, animSpeed=255, loopAnim=True, lifeTime=2 if n else 2/3,
                initialOffset=5, destroyOnHit=True, collisionGroup='2' if n else '3',
                collisionMask=[])
    for button in ('a', 'b', 'start'):
        e = add('SET_INPUT_SCRIPT',input=[button],override=button == 'a')
        e['children'] = {'true': []}
    for field,value in FIELDS.items():
        add('ENGINE_FIELD_SET', engineFieldKey=field, value=dict(type='number',value=value))
    add('OVERLAY_SHOW', x=0, y=16, color='black')
    return events


def create(key, index, plan):
    path = PROJECT / 'scenes' / key
    write(path / 'scene.gbsres', dict(
        _resourceType='scene', id=uid(key), _index=index, type='ADVENTURE',
        name=NAMES[KEYS.index(key)], symbol='scene_'+key,
        x=(index % 3)*260, y=(index // 3)*224, width=20, height=18,
        backgroundId=uid(key+'/bg'), tilesetId='', colorModeOverride='none',
        paletteIds=[], spritePaletteIds=[], autoFadeSpeed=1, script=startup(key),
        playerHit1Script=[], playerHit2Script=[], playerHit3Script=[], collisions=collisions(plan)))
    if key in ('title', 'result'):
        return
    rest = ['lever','bar','bar','bar'] if key == 'bank' else ['die','die','sharp','sharp']
    labels = {'critter':'Chip Critter', 'die':'Loaded Die', 'sharp':'Card Sharp',
              'bar':'Gold Bar', 'lever':'Lever'}
    actors = ['critter']*3 + rest
    for i, sprite in enumerate(actors):
        x, y = (14,7) if sprite == 'lever' else (3+(i%4)*4, (8 if key=='bank' else 4) + (i//4)*3)
        write(path / 'actors' / f'pool_{i+1}.gbsres', dict(
            _resourceType='actor', id=uid(f'{key}/actor/{i}'), _index=i,
            symbol=f'actor_{key}_{i+1}', prefabId='',
            name=f'{labels[sprite]} {actors[:i+1].count(sprite)}',
            coordinateType='tiles', x=x, y=y, frame=0, animate=False,
            spriteSheetId=sheet(sprite), paletteId='', direction='down',
            moveSpeed=1, animSpeed=7, isPinned=False, persistent=False, collisionGroup='',
            collisionExtraFlags=[], prefabScriptOverrides={}, script=[], startScript=[],
            updateScript=[], hit1Script=[], hit2Script=[], hit3Script=[]))


def stage():
    for i, key in enumerate(['title', *KEYS[:6], 'bank', 'result']):
        plan = PLANS[i-1] if 1 <= i <= 6 else BOSS if key=='bank' else [0]*6
        create(key,i,plan)
    cfg = json.loads((ROOT / 'game/project/settings.gbsres').read_text())
    cfg.update(startSceneId=uid('title'), startX=9, startY=12, startDirection='up')
    cfg['defaultSpritePaletteIds'][4] = uid('boss-palette')
    for index, label, colors in [
        (5,'Charm',['FF8288','E5063F','E5063F','440A35']),
        (6,'Gilded',['FFF9B7','FFBD19','FFBD19','511627'])]:
        key = label.lower()
        cfg['defaultSpritePaletteIds'][index] = uid(key)
        write(PROJECT / f'palettes/{key}.gbsres', dict(
            _resourceType='palette', id=uid(key), name=label, colors=colors))
    write(PROJECT / 'settings.gbsres',cfg)
    write(PROJECT / 'palettes/boss.gbsres',dict(
        _resourceType='palette', id=uid('boss-palette'),name='House Gold',
        colors=['FFF2BD','FFC655','FFC655','221932']))


if __name__ == '__main__':
    stage()
