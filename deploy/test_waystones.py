"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'deploy'))
from maps import BLANK, BOARD, FIELD, LIMBO, OBLIVION, RAGNAROK, WAYSTONES, read_cache  # noqa: E402
from stars.build import walk_steps  # noqa: E402
from waystones import (  # noqa: E402
    BOSS_ROOM, CATALYST_LEAST, CATALYSTS, NAME_TABLE, OPTION_DB, REACH, THRONES, WARD_ROOM, WARD_SIDES, WARD_WALK,
    WELL_FAR, WELL_NEAR, bestiary, steps_from, walkable)

SCRIPT = (ROOT / 'npc/custom/waystone_maps.txt').read_text(encoding='utf-8')
INSTANCES = (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8')
CACHE = read_cache(ROOT / 'db/import/map_cache.dat')
MAPS = [*WAYSTONES, *LIMBO, *OBLIVION, *RAGNAROK]
ARENAS = {BOARD[0], BLANK[0], FIELD[0]}    # only their guardians are ever faced there
# Each map's number in the script: the arenas come after their own band's maps.
NUMBERS = {name: number for number, (name, *_) in enumerate(
    [*WAYSTONES, *LIMBO, BOARD, *OBLIVION, BLANK, *RAGNAROK, FIELD], 1)}


def walkable_cells(name):
    """The map's cells that can be walked on."""
    xs, ys, packed = CACHE[name]
    ground = zlib.decompress(packed)
    return {(x, y) for x in range(xs) for y in range(ys) if walkable(ground, xs, ys, x, y)}


def places(name):
    """Each NPC the generated script puts on the map: {NPC name: (x, y)}."""
    return {npc: (int(x), int(y)) for x, y, npc in
            re.findall(r'^%s,(\d+),(\d+),\d+\tduplicate\(\w+\)\t([^\t]+)\t' % name, SCRIPT, re.M)}


def case(name):
    """The body of F_WayMap's case for the map."""
    return re.search(r'case %d:\t.*?break;' % NUMBERS[name], SCRIPT, re.S).group(0)


class WaystoneMapsTest(unittest.TestCase):
    def test_maps_should_place_every_npc_within_reach_of_the_entrance_when_called(self):
        for name, *_rest in MAPS:
            with self.subTest(name=name):
                enter = re.search(r'Map: %s\n\s+X: (\d+)\n\s+Y: (\d+)' % name, INSTANCES)
                xs, ys, packed = CACHE[name]
                reach = steps_from(zlib.decompress(packed), xs, ys, (int(enter[1]), int(enter[2])))
                found = places(name)
                boss = re.search(r"'BossX = (\d+);\s+'BossY = (\d+);", case(name))
                spots = list(found.values())
                if name in THRONES:
                    self.assertIn((int(boss[1]), int(boss[2])), reach)    # drawn for it, and may be farther
                else:
                    spots.append((int(boss[1]), int(boss[2])))
                # A guide, a ward, ten relics, four braziers and a chest, and the Atlas tree's two chests and three veins
                self.assertEqual(len(found), 22)
                for spot in spots:
                    self.assertLessEqual(reach.get(spot, REACH + 1), REACH, spot)

    def test_bosses_should_stand_on_open_ground_when_given_every_map(self):
        for name, *_rest in MAPS:
            with self.subTest(name=name):
                x, y = (int(re.search(r"'Boss%s = (\d+);" % axis, case(name))[1]) for axis in 'XY')
                xs, ys, packed = CACHE[name]
                cells = zlib.decompress(packed)
                near = range(-BOSS_ROOM, BOSS_ROOM + 1)
                room = sum(walkable(cells, xs, ys, x + i, y + j) for i in near for j in near)
                self.assertEqual(room, len(near) ** 2)

    def test_board_should_have_ground_past_it_on_one_side_only_when_given_its_corner_and_size(self):
        # Stalemate lands on any square, and F_WayBoard only looks south for players who have left the board.
        script = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        west, south, size = (int(re.search(r'\$@Way%s = (\d+);' % name, script)[1])
                             for name in ('BoardX', 'BoardY', 'Square'))
        ground = walkable_cells(BOARD[0])
        middles = {(west + i * size + size // 2, south + j * size + size // 2) for i in range(8) for j in range(8)}
        self.assertEqual(middles - ground, set())
        self.assertEqual({(x, y) for x, y in ground if y >= south
                          and not (west <= x < west + 8 * size and y < south + 8 * size)}, set())

    def test_blank_page_should_be_open_ground_when_given_its_nine_fields(self):
        # F_WayBlank gives a name in the middle of any of them, and #wayblank looks for players on the whole sheet.
        script = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        west, south, size = (int(re.search(r'\$@Way%s = (\d+);' % name, script)[1])
                             for name in ('BlankX', 'BlankY', 'FieldSize'))
        self.assertEqual({(x, y) for x in range(west, west + 3 * size) for y in range(south, south + 3 * size)}
                         - walkable_cells(BLANK[0]), set())

    def test_last_field_should_be_open_ground_when_given_its_lanes(self):
        # The riders go from one end to the other, and nobody can stand where none of them comes by.
        script = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        west, south, lanes, wide, long, rides = (int(re.search(r'\$@Way%s = (\d+);' % name, script)[1]) for name in (
            'PitchX', 'PitchY', 'Lanes', 'LaneWide', 'LaneLong', 'Rides'))
        self.assertEqual(long % rides, 0)
        ground = walkable_cells(FIELD[0])
        self.assertEqual({(x, y) for x in range(west, west + long) for y in range(south, south + lanes * wide)} - ground,
                         set())
        self.assertEqual({at for at in ground if not west <= at[0] < west + long
                          or not south - wide <= at[1] < south + (lanes + 1) * wide}, set())

    def test_ragnarok_maps_should_have_what_their_areas_have_when_a_run_opens(self):
        for source, area, pattern in (
                ('small_country', 'small', r'^{}_small,(\d+,\d+),4\tduplicate\(SmallPiece\)\t(\w+#\d-\d+)w?\t(\d+)$'),
                ('smithy', 'smith', r'^{}_smith,(\d+,\d+),4\tduplicate\(SmithHearth\)\t(Hearth#\d)w?\tCLEAR_NPC$')):
            with self.subTest(area=area):
                script = (ROOT / f'npc/custom/{source}.txt').read_text(encoding='utf-8')
                real, copy = (re.findall(pattern.format(act), script, re.M) for act in ('a6', 'ws'))
                self.assertGreaterEqual(len(real), 8)
                self.assertEqual(real, copy)
        for source, name in (('evenfall', 'EvenShade'), ('hammermill', 'MillRace'), ('small_country', 'SmallPiece'),
                             ('smithy', 'SmithHearth'), ('last_anvil', 'GreatHammer')):
            with self.subTest(script=name):
                script = (ROOT / f'npc/custom/{source}.txt').read_text(encoding='utf-8')
                self.assertRegex(script, rf'\nws_\w+,\d+,\d+,\d\tduplicate\({name}\)\t')
                body = script[script.index(f'\tscript\t{name}\t'):]
                self.assertIn('\nOnInstanceInit:\n', body[:body.index('\n}\n')])

    def test_oblivion_maps_should_have_what_their_areas_have_when_a_player_uses_it(self):
        for source, pattern in (('long_desk', r'^{}_desk,(\d+,\d+),0\tduplicate\(InkPuddle\)[^\n]*(HIDDEN_NPC,2,2)$'),
                                ('underfoot', r'^{}_under,(\d+,\d+),0\tduplicate\(LooseEnd\)[^\n]*(4_ROPEPILE,1,1)$')):
            with self.subTest(source=source):
                script = (ROOT / f'npc/custom/{source}.txt').read_text(encoding='utf-8')
                real, copy = (re.findall(pattern.format(area), script, re.M) for area in ('a6', 'ws'))
                self.assertGreater(len(real), 10)
                self.assertEqual(real, copy)

    def test_wards_should_have_room_for_a_pack_on_every_side_when_given_every_ward(self):
        # A pack sent into a wall never comes, and the run waits for it forever (#303). The sides are S_Pack's.
        script = (ROOT / 'npc/custom/instances.txt').read_text(encoding='utf-8')
        pack = script.split('\nS_Pack:')[1]
        sides = list(zip(*([int(n) for n in re.search(r'setarray \.@d%s, ([^;]+);' % axis, pack)[1].split(', ')]
                           for axis in 'xy')))
        self.assertEqual(sorted(sides), sorted(WARD_SIDES))
        wards = re.findall(r'^(\w+),(\d+),(\d+),\d+\tduplicate\(DeepWard\)', script + SCRIPT, re.M)
        self.assertEqual(len(wards), 5 + len(MAPS) + len(ARENAS))
        for name, x, y in wards:
            if name in ARENAS:
                continue
            with self.subTest(name=name):
                steps = walk_steps(name, (int(x), int(y)))
                for dx, dy in sides:
                    room = [steps.get((int(x) + dx + i, int(y) + dy + j), 99) <= WARD_WALK
                            for i in range(-2, 3) for j in range(-2, 3)]
                    self.assertGreaterEqual(sum(room), WARD_ROOM, (dx, dy))

    def test_maps_should_put_four_wells_a_short_walk_from_the_boss_when_called(self):
        for name, *_rest in MAPS:
            with self.subTest(name=name):
                body = case(name)
                boss = tuple(int(re.search(r"'Boss%s = (\d+);" % axis, body)[1]) for axis in 'XY')
                wells = list(zip(*(map(int, re.search(r"setarray 'Well%s, ([\d, ]+);" % axis, body)[1].split(', '))
                                   for axis in 'XY')))
                xs, ys, packed = CACHE[name]
                steps = steps_from(zlib.decompress(packed), xs, ys, boss)
                self.assertEqual(len(wells), 4)
                for number, well in enumerate(wells):
                    self.assertLessEqual(steps.get(well, WELL_FAR + 1), WELL_FAR, well)
                    self.assertGreaterEqual(max(abs(well[0] - boss[0]), abs(well[1] - boss[1])), WELL_NEAR, well)
                    for other in wells[:number]:
                        self.assertGreater(max(abs(well[0] - other[0]), abs(well[1] - other[1])), 3)

    def test_maps_should_give_every_map_four_regular_monsters_and_a_boss_apart_when_called(self):
        for name, *_rest in MAPS:
            with self.subTest(name=name):
                body = case(name)
                mobs = [int(n) for n in re.search(r"setarray 'Mobs, ([\d, ]+);", body).group(1).split(', ')]
                waves = [int(n) for n in re.search(r"setarray 'WaveMob, ([\d, ]+);", body).group(1).split(', ')]
                boss = int(re.search(r"'BossId = (\d+);", body).group(1))
                self.assertGreaterEqual(len(mobs), 4)
                self.assertEqual(len(waves), 8)
                self.assertTrue(set(waves) <= set(mobs))
                self.assertNotIn(boss, mobs)

    def test_maps_should_give_every_map_an_mvp_for_hell_when_called(self):
        mobs = bestiary.monsters()
        for name, *_rest in MAPS:
            with self.subTest(name=name):
                body = case(name)
                boss = int(re.search(r"'BossId = (\d+);", body).group(1))
                hell = int(re.search(r"'HellBossId = (\d+);", body).group(1))
                own = any(name == each for each, *_ in WAYSTONES)
                if own:
                    self.assertGreater(mobs[hell].get('MvpExp', 0), 0)
                if mobs[boss].get('MvpExp', 0) or not own:
                    self.assertEqual(hell, boss)

    def test_name_table_should_name_each_map_option_after_its_map_when_called(self):
        table = NAME_TABLE.read_text(encoding='utf-8', errors='replace')
        names = re.findall(r'\] = "Map: ([^"]*)"', table)
        self.assertEqual(names, [shown.split(': ', 1)[1] for _, _, shown, _ in MAPS])

    def test_catalysts_should_bring_monsters_of_their_race_or_element_when_called(self):
        mobs = bestiary.monsters()
        defaults = {'Race': 'Formless', 'Element': 'Neutral'}
        for k, (_option, field, value, _shown) in enumerate(CATALYSTS, 1):
            with self.subTest(catalyst=value):
                pool = [int(n) for n in re.search(r'setarray \$@WayCatMob%d, ([\d, ]+);' % k, SCRIPT)[1].split(', ')]
                self.assertGreaterEqual(len(pool), CATALYST_LEAST)
                for mob in pool:
                    self.assertEqual(mobs[mob].get(field, defaults[field]), value, mob)
                    self.assertFalse(bestiary.is_boss(mobs[mob]), mob)

    def test_catalyst_options_should_name_their_catalyst_in_the_client_when_called(self):
        ids = [int(n) for n in re.search(r'setarray \$@WayCatOpt\[1\], ([\d, ]+);', SCRIPT)[1].split(', ')]
        options = dict(re.findall(r'- Id: (\d+)\s+Option: (\w+)', OPTION_DB.read_text(encoding='utf-8')))
        table = NAME_TABLE.read_text(encoding='utf-8', errors='replace')
        for option_id, (option, field, _value, shown) in zip(ids, CATALYSTS, strict=True):
            with self.subTest(catalyst=shown):
                self.assertEqual(options[str(option_id)], option)
                self.assertIn('[EnumVAR.%s[1]] = "Catalyst: %s %s"' % (option, shown, field.lower()), table)

    def test_endgame_pools_should_have_no_monster_that_changes_its_own_element_when_called(self):
        # F_WayScale sets every endgame spawn's element to one without an immunity (ENDGAME.md's immunity rule), but a
        # monster's own element-change skill would undo it. An import 'clear' line replaces a monster's official skills.
        skills = {}
        for path in ('db/re/mob_skill_db.txt', 'db/import/mob_skill_db.txt'):
            for line in (ROOT / path).read_text(encoding='utf-8').splitlines():
                fields = line.split(',')
                if line.startswith('//') or len(fields) < 10:
                    continue
                if fields[1] == 'clear':
                    skills[fields[0]] = []
                else:
                    skills.setdefault(fields[0], []).append(fields)
        labyrinth = (ROOT / 'npc/custom/labyrinth_maps.txt').read_text(encoding='utf-8')
        pools = re.findall(r"(?:'Mobs|'WaveMob|\$@WayCatMob\d+), ([\d, ]+);|'(?:Hell)?BossId = (\d+);"
                           r"|setarray \$@WayGuardian\[1\], ([\d, ]+);",
                           SCRIPT + labyrinth + (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8'))
        for mob in {n for found in pools for n in ', '.join(filter(None, found)).split(', ')}:
            with self.subTest(mob=mob):
                changers = [s[1] for s in skills.get(mob, []) if re.search(r'@NPC_(CHANGE|ATTRICHANGE)', s[1])
                            and s[9] == 'self']
                self.assertEqual(changers, [])


class WaystoneTiersTest(unittest.TestCase):
    def test_tiers_should_each_have_their_item_and_client_text_when_called(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        items = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        info = (ROOT / 'client-patch/SystemEN/itemInfo_C.lua').read_bytes().decode('latin-1')
        ids = [int(i) for i in re.search(r'setarray \$@WayItem\[1\], ([\d,\s]+);', stones).group(1).split(',')]
        self.assertEqual(len(ids), 45)
        for tier, item in enumerate(ids, 1):
            with self.subTest(tier=tier):
                self.assertRegex(items, r'- Id: %d\s+AegisName: Waystone_%d\s+Name: Waystone \(Tier %d\)'
                                 % (item, tier, tier))
                entry = re.search(r'\[%d\] = \{.*?\n\t\},' % item, info, re.S).group(0)
                self.assertIn('"Waystone (Tier %d)"' % tier, entry)
                # The Last Second's monsters go up to level 235 and the Inkwell's to 255, and a run lowers nobody.
                self.assertIn('level %d%s.' % (98 + 4 * tier, ' or higher' if tier > 30 and tier % 5 else ''), entry)
                self.assertEqual('Hell Waystone' in entry, 5 < tier <= 10)
                self.assertEqual('Inferno Waystone' in entry, 10 < tier <= 15)
                self.assertEqual('Havoc Waystone' in entry, 15 < tier <= 20)
                self.assertEqual('Strife Waystone' in entry, 20 < tier <= 25)
                self.assertEqual('Revision Waystone' in entry, 25 < tier <= 30)
                self.assertEqual('Limbo Waystone' in entry, 30 < tier <= 35)
                self.assertEqual('Oblivion Waystone' in entry, 35 < tier <= 40)
                self.assertEqual('Ragnarok Waystone' in entry, tier > 40)

    def test_bag_waystones_should_check_the_hell_gate_when_they_open_a_run(self):
        for name in ('waystones.txt', 'ventures.txt'):
            script = (ROOT / 'npc/custom' / name).read_text(encoding='utf-8')
            checked = 0
            for pick in re.finditer(r'callfunc\("F_WayPick"', script):
                end = re.compile(r'F_DeepOpen|^S_\w+:|^function\t', re.M).search(script, pick.end())
                if end.group(0) != 'F_DeepOpen':
                    continue  # it works a Waystone (S_Work) without opening a run
                with self.subTest(file=name, at=pick.start()):
                    self.assertIn('callfunc "F_WayLocked"', script[pick.end():end.start()])
                checked += 1
            self.assertEqual(checked, 1, name)  # one bag path opens a run in each file

    def test_scale_should_have_a_typical_monster_for_every_tier_when_called(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        tiers = len(re.search(r'setarray \$@WayItem\[1\], ([\d,\s]+);', stones)[1].split(','))
        level = 98 + 4 * tiers  # F_WayLevel
        power = (ROOT / 'npc/custom/area_power.txt').read_text(encoding='utf-8')
        for name in ('PowerCurve', 'RefSplit', 'RefHit', 'RefFlee'):  # F_WayScale reads 0 past the end of one
            values = re.search(r'setarray \$@%s\[1\], ([\d,\s]+);' % name, power)[1].split(',')
            self.assertGreaterEqual(len(values), level, name)

    def test_band_tables_should_cover_every_band_and_tier_when_called(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        tiers = len(re.search(r'setarray \$@WayItem\[1\], ([\d,\s]+);', stones)[1].split(','))
        first = {'WayBandHp': 0, 'WayBandAtk': 0, 'WayBandLeast': 1, 'WayBandDrop': 1, 'WayBandFloor': 1,
                 'WayBandFloorUp': 1,
                 'WayBandStone': 1}
        for name, start in first.items():
            with self.subTest(table=name):
                values = re.search(r'setarray \$@%s(?:\[(\d)\])?, ([\d, ]+);' % name, stones)
                self.assertEqual(int(values[1] or 0), start)
                self.assertEqual(start + len(values[2].split(',')) - 1, tiers // 5)
        exp = [int(n) for n in re.search(r'setarray \$@WayExp\[1\], ([\d,\s]+);', stones)[1].split(',')]
        self.assertEqual(len(exp), tiers)
        self.assertEqual(exp, sorted(exp))
        paid = re.search(r'setarray \$@WayStones\[11\], ([\d,\s]+);', stones)[1].split(',')
        self.assertEqual(10 + len(paid), tiers)

    def test_guardians_should_outlast_every_map_boss_of_their_band_when_called(self):
        instances = (ROOT / 'npc/custom/instances.txt').read_text(encoding='utf-8')
        self.assertRegex(instances,
                         r"callfunc \"F_WayScale\", 1;\n\tif \('Way && !'Guard\)\n\t\tcallfunc \"F_WayBoss\", \.@boss;")
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        most = int(re.search(r'\$@WayBossHigh = (\d+);', stones)[1])
        raised = [int(n) for n in re.search(r'setarray \$@WayBandHp, ([\d, ]+);', stones)[1].split(', ')]
        guardians = re.search(r'setarray \$@WayGuardian\[1\], ([\d, ]+);', stones)[1].split(', ')
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        for band, mob in enumerate(guardians, 1):
            with self.subTest(guardian=mob):
                level, hp = re.search(r'- Id: %s\n.*?Level: (\d+)\n\s+Hp: (\d+)' % mob, mobs, re.S).groups()
                self.assertEqual(int(level), 99)  # the level F_WayBoss raises $@WayBossHigh from
                self.assertGreaterEqual(int(hp), most * raised[band] // 100)

    def test_an_act_maps_boss_should_stay_at_the_low_end_when_his_hp_is_for_his_own_fight(self):
        stones, power, maps = ((ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
                               for name in ('waystones', 'area_power', 'waystone_maps'))
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        curve = [0, *map(int, re.search(r'setarray \$@PowerCurve\[1\], ([\d,\s]+);', power)[1].split(','))]
        low = int(re.search(r'\$@WayBossLow = (\d+);', stones)[1])
        held = re.findall(r"'BossId == (\d+)", stones)
        bosses = {mob: map(int, re.search(r'- Id: %s\n.*?Level: (\d+)\n\s+Hp: (\d+)' % mob, mobs, re.S).groups())
                  for mob in re.findall(r"'BossId = (\d+);", maps) if f'- Id: {mob}\n' in mobs}
        raised = [mob for mob, (level, hp) in bosses.items() if level < 99 and hp * curve[99] // curve[level] > low]
        self.assertEqual(sorted(raised), sorted(held))

    def test_guardians_hp_should_fit_in_32_bits_when_a_corrupted_waystone_adds_the_most(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        power = (ROOT / 'npc/custom/area_power.txt').read_text(encoding='utf-8')
        curve = [0, *map(int, re.search(r'setarray \$@PowerCurve\[1\], ([\d,\s]+);', power)[1].split(','))]
        adds = int(re.search(r'setarray \$@WayModHigh, \d+, +(\d+)', stones)[1]) * 3 // 2
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        for band, mob in enumerate(re.search(r'setarray \$@WayGuardian\[1\], ([\d, ]+);', stones)[1].split(', '), 1):
            with self.subTest(guardian=mob):
                hp = int(re.search(r'- Id: %s\n.*?Hp: (\d+)' % mob, mobs, re.S)[1])
                level = 98 + 4 * 5 * band  # F_WayLevel, at the band's last tier
                self.assertLess(hp * curve[level] // curve[99] * (100 + adds) // 100, 2 ** 32)  # setunitdata's UMOB_MAXHP

    def test_scaled_hp_should_stay_within_64_bits_when_a_corrupted_waystone_brings_out_the_end(self):
        class Int64(int):  # a product past 64 bits ends the script (op_2num, script.cpp)
            def __mul__(self, other):
                product = Int64(int(self) * int(other))
                assert product < 2 ** 63, f'{self} * {other}'
                return product
            def __floordiv__(self, other):
                return Int64(int(self) // int(other))

        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        clamp, share = re.search(r'\.@hp = min\((\d+), \.@hp\);.*?UMOB_HP, max\(1, (.*?)\);\n', stones, re.S).groups()
        end = int(re.search(r'- Id: \d+\n    AegisName: A6_THE_END\n.*?Hp: (\d+)', mobs, re.S)[1])
        for name, value in (('.@hp', 'hp'), ('.@u[UMOB_HP]', 'end'), ('.@u[UMOB_MAXHP]', 'end'), ('/', '//')):
            share = share.replace(name, value)
        self.assertEqual(eval(share, {'hp': Int64(clamp), 'end': Int64(end)}), int(clamp))

    def test_afflictions_should_leave_healing_and_script_damage_working_when_called(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        # It blocks every heal and percentheal, the runs' own hazards (F_Burst) included, not just natural recovery.
        self.assertNotIn('SC_NORECOVER_STATE', stones)

    def test_guardians_should_have_every_band_field_an_honor_and_a_count_on_the_portal_when_called(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        honors = (ROOT / 'deploy/honors/spec.py').read_text(encoding='utf-8')
        store = (ROOT / 'portal/src/mariadb.ts').read_text(encoding='utf-8')
        progress = store[store.index('async accountWaystones('):store.index('async serverCounts(')]
        fields = {}
        for name, values in re.findall(r'setarray \$@(WayGuard\w*\$?|WayShard)\[1\], (.*?);', stones, re.S):
            fields[name] = re.findall(r'"[^"]*"|\d+', re.sub(r'"\s*\+\s*"', '', values))
        self.assertEqual(len(fields), 9)
        self.assertEqual({len(values) for values in fields.values()}, {len(fields['WayGuardian'])})
        for var in fields['WayGuardVar$']:
            with self.subTest(var=var):
                self.assertIn("'%s > 0'" % var.strip('"'), honors)
                self.assertIn("'%s'" % var.strip('"'), progress)


    def test_strife_guide_should_give_the_scripts_numbers_when_read(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        hammer = stones[stones.index('function\tscript\tF_WayHammer'):stones.index('-\tscript\tWayHammer')]
        cells, percent = re.search(r"'HammerX, 'HammerY, (\d+), (\d+),", hammer).groups()
        fast, slow = (2 * int(ticks) for ticks in re.search(r"'Phase == 3 \? (\d+) : (\d+)", hammer).groups())
        taken = int(re.search(r'UMOB_DAMAGETAKEN, (1[1-9]\d)', hammer)[1]) - 100
        self.assertIn(f'within {re.search(r"WayYokeTime = (\d+)", stones)[1]} seconds', guide)
        self.assertIn(f'Every {slow} seconds Ironmaul marks', guide)
        self.assertIn(f'{percent}% of the HP of everyone within {cells} cells of the mark', guide)
        self.assertIn(f'takes {taken}% more damage', guide)
        self.assertIn(f'throws every {fast} seconds', guide)

    def test_fair_copies_should_be_paid_when_a_script_has_runs_and_chests_of_its_own(self):
        runs = [path.name for path in (ROOT / 'npc/custom').glob('*.txt')
                if 'callfunc "F_WayStart"' in (text := path.read_text(encoding='utf-8'))
                and 'callfunc "F_WayChest"' not in text and 'callfunc "F_WayFinds", \'FairCopies;' not in text]
        self.assertEqual(runs, [])

    def test_revision_guide_should_give_the_scripts_numbers_when_read(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        hp, attack, pay = ([int(n) for n in re.search(r'setarray \$@WayDraft%s\[1\], ([\d, ]+);' % table, stones)[1]
                            .split(', ')] for table in ('Hp', 'Atk', 'Pay'))
        for table, step in ((hp, 15), (attack, 10), (pay, 50)):
            self.assertEqual(table, [100 + step * draft for draft in range(5)])
        self.assertIn(f'has {hp[1] - 100}% more HP and {attack[1] - 100}% more attack than the first', guide)
        self.assertIn(f'has {hp[4] - 100}% more HP and {attack[4] - 100}% more attack, and pays three times', guide)
        order = stones[stones.index('function\tscript\tF_WayOrder'):stones.index("// Ironmaul's hammer, where it lies")]
        fast, slow = (2 * int(ticks) for ticks in re.search(r"'Phase == 3 \? (\d+) : (\d+)", order).groups())
        near, far, moved = re.search(r"\.@far <= (\d+), \.@far >= (\d+), !\.@moved, \.@moved >= (\d+);", order).groups()
        self.assertIn(f'Every {slow} seconds it stands still', guide)
        self.assertIn(f'gives orders every {fast} seconds', guide)
        self.assertIn(f'Be within {near} cells of it. ', guide)
        self.assertIn(f'Be at least {far} cells away from it.', guide)
        self.assertIn(f'Be at least {moved} cells from where you stood', guide)
        self.assertIn(f'loses {re.search(r"F_Struck., .@aid, (\d+),", order)[1]}% of their HP', guide)
        times, over = re.search(r"UMOB_DAMAGETAKEN, 'BossTakes \* (\d) / (\d);", order).groups()
        self.assertIn(f'takes {100 * int(times) // int(over) - 100}% more damage', guide)
        for told in (f'(Within {near} cells', f'(At least {far} cells', f'(At least {moved} cells'):
            self.assertIn(told, stones)

    def test_limbo_guide_should_give_the_scripts_numbers_when_read(self):
        stones, still = ((ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8')
                         for name in ('waystones', 'standstill'))
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        reach, stop = (int(re.search(rf'\$@Early{name} = (\d+);', still)[1]) for name in ('Reach', 'Stop'))
        self.assertIn(f'every monster within {reach} cells of it stops for {stop // 1000} seconds', guide)
        self.assertRegex(stones, r"'Packed\+\+ % 3 == 0")
        faster = stones[stones.index('function\tscript\tF_WayFaster'):]
        times, over = re.search(r'UMOB_SPEED\] \* (\d) / (\d)', faster).groups()
        harder, out_of = re.search(r'"F_WayFaster", getarg\(0\), (\d+), (\d+);', stones).groups()
        self.assertIn(f"It's {100 * int(over) // int(times) - 100}% faster, "
                      f'hits {100 * int(harder) // int(out_of) - 100}% harder', guide)
        self.assertRegex(stones, r'"F_WayPays", \.@run, \.@gids\[\.@i\], 2,')
        # Stopped again by a second Early one, a monster pays twice for that stop too: its time starts over each time.
        pays = stones[stones.index('function\tscript\tF_WayPays\t'):stones.index('// F_WayPaysEnd <times>')]
        self.assertIn("\n\tsetinstancevar 'PaysTill[getarg(1)], gettimetick(2) + getarg(3), .@run;", pays.replace('\r', ''))
        each = re.search(r'\$@WayTownEach = (\d+);', stones)[1]
        for text in (f'every {each}th kill gives somebody in town', f'"Every {each}th kill, somebody in town'):
            self.assertIn(text, guide + stones)

    def test_limbo_guardian_guide_should_give_the_scripts_numbers_when_read(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        board = stones[stones.index('function\tscript\tF_WayBoard'):stones.index('// S_Clear: no square is marked')]
        fast, slow = (2 * int(ticks) for ticks in re.search(r"'Phase == 3 \? (\d+) : (\d+)", board).groups())
        warned = 2 * int(re.search(r"\tif \('BoardTick < (\d+)\)", board)[1])
        self.assertIn(f'Every {slow + warned} seconds it stands still', guide)
        self.assertIn(f'it does that every {fast + warned} seconds', guide)
        lost = re.search(r'"F_Struck", \.@aid\[\.@i\], (\d+),', board)[1]
        self.assertIn(f'{warned} seconds later, everybody on a marked square or off the board loses {lost}% of their '
                      'HP', guide)
        took, nobody = (int(ms) // 1000 for ms in re.search(r'\.@took \? (\d+) : (\d+)', board).groups())
        self.assertIn(f'it stands still for {took} seconds, or for {nobody} if it took nobody', guide)
        # What has gone on can't be stopped for 8 seconds (STOPPED_GOING), and at the end it moves more often than that.
        self.assertRegex(board, r"sc_end SC_GOING, 'Boss;[^\n]*\n\tsc_start SC_STOPPED")

    def test_oblivion_guide_should_give_the_scripts_numbers_when_read(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        vacant, reach, office, idle = (int(re.search(rf'\$@Way{name} = (\d+);', stones)[1])
                                       for name in ('VacantFor', 'VacantReach', 'OfficeFor', 'IdleFor'))
        self.assertIn(f'its place is vacant for {vacant} seconds.** The spot lights up, and every ordinary monster '
                      f'within {reach} cells', guide)
        self.assertIn(f'be the closest when the {vacant} seconds are over', guide)
        self.assertRegex(stones, r"\} else if \('Packed\+\+ % 3\)\n\t\t'Post\[getarg\(0\)\] = -1;")
        acting = stones[stones.index('function\tscript\tF_WayActing\t'):stones.index('// F_WayVacant <run>')]
        of, faster = re.search(r'UMOB_SPEED\] \* (\d+) / (\d+)', acting).groups()
        harder, out_of = re.search(r'"F_WayStronger", getarg\(0\), (\d+), (\d+);', acting).groups()
        self.assertIn(f"It's {100 * int(faster) // int(of) - 100}% faster and hits "
                      f'{100 * int(harder) // int(out_of) - 100}% harder', guide)
        self.assertIn('UMOB_EXPRATE] * getarg(1);', acting)
        place = stones[stones.index('-\tscript\tWayPlace\t'):stones.index("// Nobody in Particular's sheet of paper")]
        more = set(re.findall(r'bonus2 b(?:Magic)?AddClass,Class_All,(\d+);', place))
        self.assertEqual(len(more), 1)
        self.assertIn(f'stand around for {idle} seconds, and you deal {more.pop()}% more damage for {office}.', guide)
        lines = re.search(r'setarray \$@WayOblivionMap\$, (.*?);', stones, re.S)[1]
        lines = re.findall(r'"([^"]*)"', re.sub(r'"\s*\+\s*"', '', lines))
        self.assertEqual(len(lines), len(OBLIVION))
        for line, (_name, _source, shown, _start) in zip(lines, OBLIVION):
            with self.subTest(map=shown):
                said = guide.split(f'**{shown.split(": ")[1]}:** ')[1]
                self.assertTrue(said.lower().startswith(line.lower()), said[:len(line)])

    def test_ragnarok_guide_should_give_the_scripts_numbers_when_read(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        struck = {name: int(value) for name, value in re.findall(
            r'constexpr \w+ (\w+) = (\d+);', (ROOT / 'src/map/struck.hpp').read_text(encoding='utf-8'))}
        self.assertIn(f"Every {struck['HALLMARK_EVERY'] // 1000} seconds it marks the ground", guide)
        self.assertEqual(struck['HALLMARK_WARNS'], 1500)
        self.assertIn(f"takes {struck['HALLMARK_HURTS']}% of your Max HP", guide)
        self.assertIn(f"no MRES for {struck['STRUCK_LASTS'] // 1000} seconds", guide)
        self.assertEqual((struck['RIVAL_LOSES'], struck['RIVAL_WORTH'], struck['HALLMARK_WORTH']), (50, 2, 2))
        self.assertIn("It loses half its HP, and gives four times the EXP and drops of an ordinary one", guide)
        self.assertIn("if ('Packed++ % 3 == 0)\n\t\t\tcallfunc \"F_WayRival\", getarg(0);", stones)
        lines = re.search(r'setarray \$@WayRagnarokMap\$, (.*?);', stones, re.S)[1]
        lines = re.findall(r'"([^"]*)"', re.sub(r'"\s*\+\s*"', '', lines))
        self.assertEqual(len(lines), len(RAGNAROK))
        for line, (_name, _source, shown, _start) in zip(lines, RAGNAROK):
            with self.subTest(map=shown):
                said = guide.split(f'**{shown.split(": ")[1]}:** ')[1]
                self.assertTrue(said.lower().startswith(line.lower()), said[:len(line)])

    def test_ragnarok_guardian_guide_should_give_the_scripts_numbers_when_read(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        pitch = stones[stones.index('function\tscript\tF_WayPitch\t'):stones.index("// Ironmaul's hammer, where it lies")]
        back, there = (int(ticks) // 4 for ticks in re.search(r"'PitchTick >= \('Back \? (\d+) : (\d+)\)", pitch).groups())
        fast, slow = (int(ticks) // 4 for ticks in re.search(r"'PitchTick >= \('Phase == 3 \? (\d+) : (\d+)\)", pitch).groups())
        own, others = re.search(r"== 'Boss \? (\d+) : (\d+)\)", pitch).groups()
        hurt = re.search(r'"F_Struck", \.@who\[\.@i\], (\d+),', pitch)[1]
        struck = int(re.search(r'SC_STRUCK, (\d+),', pitch)[1]) // 1000
        brief = stones[stones.index('"It has riders.'):stones.index('setarray $@WayGuardShout75$')]
        brief = re.sub(r'"\s*\+\s*"', '', brief)
        self.assertEqual(hurt, others)
        self.assertIn(f'{there} seconds later the riders come down them, and whoever they pass loses {hurt}% of their HP. {slow} '
                      'seconds after that', guide)
        self.assertIn(f'it loses {own}% of its HP and is Struck for {struck} seconds. Other monsters lose {others}%', guide)
        self.assertIn(f'come back {back} seconds later through the other four', guide)
        self.assertIn(f'it calls the next ones after {fast} seconds', guide)
        self.assertIn(f"{there} seconds later the riders come down them: whoever's in one loses {hurt}% of their HP", brief)
        self.assertIn(f'it loses {own}% of its HP and is Struck for {struck} seconds', brief)
        self.assertIn(f'come down " +\n\t\t\t"the marked lanes in {there} seconds!)', pitch)
        self.assertIn(f'through the other four lanes in {back} " +\n\t\t\t"seconds!)', pitch)

    def test_oblivion_guardian_guide_should_give_the_scripts_numbers_when_read(self):
        stones = (ROOT / 'npc/custom/waystones.txt').read_text(encoding='utf-8')
        guide = ' '.join((ROOT / 'portal/src/guides/waystones.md').read_text(encoding='utf-8').split())
        blank = stones[stones.index('function\tscript\tF_WayBlank\t'):stones.index('// S_Set <field>, <state>')]
        fast, slow = re.search(r"'Phase == 3 \? (\d+) : (\d+)\)", blank).groups()
        warned = re.search(r"'Forgets && 'BlankTick >= (\d+);", blank)[1]
        self.assertIn(f'Every {slow} seconds it stands still and marks a field', guide)
        self.assertIn(f"{warned} seconds later there's nothing there anymore", guide)
        self.assertIn(f'it does that every {fast} seconds', guide)
        lost = re.search(r'"F_Struck", \.@aid\[\.@i\], (\d+),', blank)[1]
        each = re.search(r'percentheal -F_Marked\((\d+)\), 0;', blank)[1]
        self.assertIn(f"loses {lost}% of their HP, and standing on a blank field costs {each}% a second", guide)
        stood = int(re.search(r"'Stood\[\.@f\] > (\d+)\)", blank)[1])
        self.assertIn(f"Stand on it for {stood} seconds, and the field's back", guide)
        times, over = re.search(r"UMOB_DAMAGETAKEN, 'BossTakes \* (\d) / (\d);", blank).groups()
        recalled = re.search(r"'Recalled = (\d+);", blank)[1]
        self.assertIn(f'takes {100 * int(times) // int(over) - 100}% more damage for the next {recalled} seconds',
                      guide)

    def test_second_boss_should_come_from_the_runs_own_maps_when_two_thrones_brings_one(self):
        atlas = (ROOT / 'npc/custom/atlas.txt').read_text(encoding='utf-8')
        second = atlas[atlas.index('function\tscript\tF_AtlasBoss\t'):atlas.index('// callfunc("F_AtlasBossDead"')]
        self.assertIn('.@way = callfunc("F_WayAnyMap", \'WayTier);', second)
        self.assertEqual(second.count('.@way = '), 1)

    def test_raising_and_halving_should_lift_the_loop_guard_when_a_run_spawns_its_packs(self):
        for name, file in (('F_WayScale', 'waystones'), ('F_RunHalf', 'instances')):
            script = (ROOT / f'npc/custom/{file}.txt').read_text(encoding='utf-8')
            body = script.split(f'function\tscript\t{name}\t{{')[1].split('\n}')[0]
            self.assertLess(body.index('\tfreeloop(1);'), body.index('\tfor ('), name)


if __name__ == '__main__':
    unittest.main()
