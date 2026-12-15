"""Writes what the character pages draw each character from (#123, portal/src/looks.ts), from the game client:
- deploy/generated/images/look/: each piece standing and facing south, as on the character select screen: every
  class's body in every outfit color (body/<sex><class>_<color>.png), every hairstyle in every hair color
  (head/<sex><style>_<color>.png) and every headgear an item in the server's databases shows (gear/<sex><view>.png),
  sex being M or F. The colors go up to the battle settings' max_cloth_color and max_hair_color; color 0 is the
  sprite's own, as the client draws it.
  deploy/database/publish.sh uploads them with the Database pages' pictures.
- portal/src/looks.json: where each piece sits, as its picture's left and top edges from the character's feet and its
  anchor, which a head or headgear is moved by to sit on the body's.

python deploy/looks/build.py [client folder, default c:/Games/ClaudeRO]
"""
import json
import re
import sys
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
sys.path.insert(0, str(ROOT / 'deploy/database'))
from client import Client, act_standing, sprite_frames, table_entries  # noqa: E402

IMAGES = ROOT / 'deploy/generated/images/look'
OUT = ROOT / 'portal/src/looks.json'
SEXES = {'M': '남', 'F': '여'}
LUA = 'data\\luafiles514\\lua files\\datainfo\\'
# Each class's body sprite. High first classes and babies wear their class's; the baby sizes aren't drawn smaller.
BODIES = {
    0: '초보자', 1: '검사', 2: '마법사', 3: '궁수', 4: '성직자', 5: '상인', 6: '도둑', 7: '기사', 8: '프리스트',
    9: '위저드', 10: '제철공', 11: '헌터', 12: '어세신', 13: '페코페코_기사', 14: '크루세이더', 15: '몽크', 16: '세이지',
    17: '로그', 18: '연금술사', 19: '바드', 20: '무희', 21: '신페코크루세이더', 23: '슈퍼노비스', 24: '건너', 25: '닌자',
    4008: '로드나이트', 4009: '하이프리', 4010: '하이위저드', 4011: '화이트스미스', 4012: '스나이퍼', 4013: '어쌔신크로스',
    4014: '로드페코', 4015: '팔라딘', 4016: '챔피온', 4017: '프로페서', 4018: '스토커', 4019: '크리에이터', 4020: '클라운',
    4021: '집시', 4022: '페코팔라딘', 4046: '태권소년', 4047: '권성', 4049: '소울링커',
}
for high in range(4001, 4008):
    BODIES[high] = BODIES[high - 4001]
for baby in range(4023, 4045):
    BODIES[baby] = BODIES[baby - 4023]
BODIES[4045] = BODIES[23]   # Super Baby
# The sprite the client draws each hairstyle up to 12 with (roBrowser's HairIndexTable); later ones use their own.
HAIR_SPRITES = {'F': [2, 2, 4, 7, 1, 5, 3, 6, 12, 10, 9, 11, 8], 'M': [2, 2, 1, 7, 5, 4, 3, 6, 8, 9, 10, 12, 11]}


def setting(name):
    """A battle setting, the server's own (conf/import/battle_conf.txt) over rAthena's (conf/battle/client.conf)."""
    text = ''.join((ROOT / path).read_text(encoding='utf-8') for path in ('conf/battle/client.conf',
                                                                         'conf/import/battle_conf.txt'))
    return int(re.findall(r'^%s:\s*(\d+)' % name, text, re.M)[-1])


def piece(client, path, palette=None):
    """A sprite standing and facing south, as (its layers drawn on one picture, its left and top edges from the
    character's feet, its anchor), or None if the client has no such sprite."""
    sprite, act = client.read(path + '.spr'), client.read(path + '.act')
    if not sprite or not act:
        return None
    images = ([], [])
    for kind, image in sprite_frames(sprite, palette):
        images[kind].append(image)
    layers, anchor = act_standing(act)
    placed = []
    for x, y, index, mirrored, kind, scale_x, scale_y, tint in layers:
        if kind in (0, 1) and 0 <= index < len(images[kind]):
            image = images[kind][index]
            if (scale_x, scale_y) != (1, 1):
                image = image.resize((max(1, round(image.width * scale_x)), max(1, round(image.height * scale_y))),
                                     Image.NEAREST)
            if mirrored:
                image = image.transpose(Image.FLIP_LEFT_RIGHT)
            if tint != (255, 255, 255, 255):
                image = Image.merge('RGBA', [band.point(lambda value, factor=factor: value * factor // 255)
                                             for band, factor in zip(image.split(), tint)])
            placed.append((image, x - image.width // 2, y - image.height // 2))
    if not placed:
        return None
    left, top = min(p[1] for p in placed), min(p[2] for p in placed)
    picture = Image.new('RGBA', (max(p[1] + p[0].width for p in placed) - left,
                                 max(p[2] + p[0].height for p in placed) - top))
    for image, x, y in placed:
        picture.alpha_composite(image, (x - left, y - top))
    return picture, left, top, anchor


def headgear_views():
    """The views of every headgear in the server's item databases."""
    views = set()
    for name in ('db/pre-re/item_db_equip.yml', 'db/import/item_db.yml'):
        for item in yaml.safe_load((ROOT / name).read_text(encoding='utf-8')).get('Body') or []:
            slots = item.get('Locations', {})
            if item.get('View') and any(slot.startswith(('Head_', 'Costume_Head')) for slot in slots):
                views.add(item['View'])
    return sorted(views)


def main(folder):
    client = Client(folder)
    ids = {key: int(value) for key, value in table_entries(client.read(LUA + 'accessoryid.lub'))}
    sprite_names = {ids[key]: name.decode('cp949') for key, name in table_entries(client.read(LUA + 'accname.lub'))
                    if key in ids}
    looks = {'body': {}, 'head': {}, 'gear': {}}

    def save(kind, key, made, file=None):
        if made:
            picture, left, top, anchor = made
            (IMAGES / kind).mkdir(parents=True, exist_ok=True)
            picture.save(IMAGES / kind / ('%s.png' % (file or key)), optimize=True)
            looks[kind][key] = [left, top, *anchor]

    for sex, word in SEXES.items():
        for class_id, body in BODIES.items():
            for color in range(setting('max_cloth_color') + 1):
                palette = client.read('data\\palette\\몸\\%s_%s_%d.pal' % (body, word, color)) if color else None
                save('body', '%s%d' % (sex, class_id),
                     piece(client, 'data\\sprite\\인간족\\몸통\\%s\\%s_%s' % (word, body, word), palette),
                     '%s%d_%d' % (sex, class_id, color))
        style = 0
        while True:
            sprite = HAIR_SPRITES[sex][style] if style < len(HAIR_SPRITES[sex]) else style
            path = 'data\\sprite\\인간족\\머리통\\%s\\%d_%s' % (word, sprite, word)
            if not client.read(path + '.spr'):
                break
            for color in range(setting('max_hair_color') + 1):
                palette = client.read('data\\palette\\머리\\머리%d_%s_%d.pal' % (sprite, word, color)) if color else None
                save('head', '%s%d' % (sex, style), piece(client, path, palette), '%s%d_%d' % (sex, style, color))
            style += 1
        for view in headgear_views():
            if view in sprite_names:
                save('gear', '%s%d' % (sex, view),
                     piece(client, 'data\\sprite\\악세사리\\%s\\%s%s' % (word, word, sprite_names[view])))
    OUT.write_text(json.dumps(looks, separators=(',', ':')) + '\n', encoding='utf-8', newline='\n')
    print('Wrote %s and %d pictures' % (OUT.relative_to(ROOT), sum(map(len, looks.values()))))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'c:/Games/ClaudeRO')
