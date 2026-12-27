"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import yaml

from test_forge import number, numbers
from test_loose_roots import CLEAR, SCREEN, nearest, places
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
SCRIPT, ACT, HOOKS, ROOTS = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                             for name in ('raising_ground', 'act6', 'killhook', 'loose_roots'))
MAP = 'a6_ground'
ARRIVAL = (37, 208)
HILL = (284, 291, 342, 318)     # the clock gate's: west, south, east and north
FOES = range(31776, 31783)
SITES = SCRIPT.split('//===== Topping Out')[0]
RACE, REST = SCRIPT.split('//===== Topping Out')[1].split('//===== The Overseer')
FIGHT, STORY = REST.split('//===== Half a Plan')


def page(name):
    return re.sub(r'\s+', ' ', (ROOT / f'portal/src/{name}.md').read_text(encoding='utf-8'))


def spots(x, y, script):
    return list(zip(numbers(x, script), numbers(y, script)))


class RaisingGroundTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_every_npc_warp_boss_and_start(self):
        found = reachable(MAP, ARRIVAL)
        listed = list(places(MAP, SCRIPT + ACT).values()) + [
            (int(x), int(y)) for x, y in re.findall(rf'^{MAP},(\d+),(\d+),0\twarp', ACT, re.M)]
        self.assertGreater(len(listed), 15)
        self.assertEqual([spot for spot in listed if not any(
            (spot[0] + dx, spot[1] + dy) in found for dx in (-1, 0, 1) for dy in (-1, 0, 1))], [])
        # A monster whose cell is blocked appears somewhere else on the map
        [boss] = re.findall(rf'^{MAP},(\d+),(\d+),0,0\tboss_monster', ACT, re.M)
        starts = spots('.FromX', '.FromY', SITES) + spots('.FromX', '.FromY', RACE)
        self.assertEqual(len(starts), 18 + 3)
        self.assertEqual([spot for spot in [tuple(map(int, boss)), *starts] if spot not in found], [])
        self.assertEqual((number('.X', FIGHT), number('.Y', FIGHT)), tuple(map(int, boss)))

    def test_sites_should_stand_where_the_npcs_do_when_given_the_script_and_the_walkthrough(self):
        sites = spots('$@SiteX', '$@SiteY', SITES)
        self.assertEqual([places(MAP, SITES)[f'Site#rg{k}'] for k in range(6)], sites)
        # The hoist lands three cells south of a site
        self.assertIn('$@SiteX[.@k], $@SiteY[.@k] - 3;', SITES)
        self.assertLessEqual({(x, y - 3) for x, y in sites}, set(reachable(MAP, ARRIVAL)))
        kinds = re.findall(r'"(\w+)"', re.search(r'setarray \$@SiteName\$, (.*?);', SITES)[1])
        self.assertEqual(SITES.count('"F_SiteSet", .@k, .@k % 3 + 1;'), 1)     # the crew's third stone
        self.assertEqual(SITES.count('"F_SiteSet", .@k, .@k % 2 ? 0 : .@k % 3 + 1;'), 1)     # the start
        walk = page('wiki/ground')
        for k, (x, y) in enumerate(sites):
            self.assertIn(f'| {x}, {y} | {kinds[k % 3 + 1]} |', walk)

    def test_talkers_should_stand_clear_of_the_spawns_when_given_every_box(self):
        boxes = [tuple(map(int, box)) for box in
                 re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster', ACT, re.M)]
        self.assertGreater(len(boxes), 100)
        for who, (x, y) in places(MAP, SCRIPT + ACT).items():
            self.assertEqual([box for box in boxes if abs(x - box[0]) < box[2] + CLEAR
                              and abs(y - box[1]) < box[3] + CLEAR], [], who)

    def test_spawns_should_keep_off_the_hill_and_nailers_apart_when_given_every_box(self):
        boxes = re.findall(rf'^{MAP},(\d+),(\d+),(\d+),(\d+)\tmonster\t([^\t]+)', ACT, re.M)
        west, south, east, north = HILL
        self.assertEqual([box for box in boxes if west < int(box[0]) + int(box[2]) and int(box[0]) - int(box[2]) < east
                          and south < int(box[1]) + int(box[3]) and int(box[1]) - int(box[3]) < north], [])
        self.assertGreaterEqual(nearest([(int(x), int(y)) for x, y, _, _, who in boxes if who == 'Nailer']), SCREEN)

    def test_monsters_should_soften_when_given_the_ids_first_touch_and_the_screen_use(self):
        mobs = {mob['Id']: mob for mob in
                yaml.safe_load((ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']}
        self.assertEqual([foe for foe in FOES if not mobs[foe].get('Unfinished')], [])
        [high] = re.findall(r'UMOB_MOBID\] > (\d+)', ROOTS)
        self.assertGreaterEqual(int(high), FOES[-1])
        self.assertIn(f'.@mob[UMOB_MOBID] < {FOES[0]} || .@mob[UMOB_MOBID] > {FOES[-2]}', SITES)
        self.assertEqual(number('.Mob', FIGHT), FOES[-1])
        self.assertIn('"F_GroundKill"', HOOKS)

    def test_answers_should_build_five_things_when_given_every_combination(self):
        built = {}
        for way in (1, 2):
            for whom in (1, 2):
                for stop in (1, 2):
                    built[way, whom, stop] = 5 if stop == 2 else way + whom * 2 - 2
        self.assertIn('(A6Draw >> 4 & 3) == 2 ? 5 : (A6Draw & 3) + (A6Draw >> 2 & 3) * 2 - 2', STORY)
        names = re.findall(r'"([^"]+)"', re.search(r'setarray \$@BlankA\$\[1\], (.*?);', STORY)[1])
        self.assertIn('setarray .Say$, "Up:Along", "Somebody:Everybody", "When it\'s done, stop:Don\'t stop";', STORY)
        shown = re.findall(r'duplicate\(BlankThing\)\t([^#]+)#bt(\d)', STORY)
        self.assertEqual([(name.lower(), int(k)) for name, k in shown], list(zip(names, range(1, 6))))
        self.assertEqual(sorted(set(built.values())), list(range(1, len(names) + 1)))
        rows = re.findall(r'\| (Up|Along) \| (Somebody|Everybody) \| ([^|]+) \|', page('wiki/ground'))
        self.assertEqual({(('Up', 'Along').index(way) + 1, ('Somebody', 'Everybody').index(whom) + 1): what.lower()
                          for way, whom, what in rows},
                         {(way, whom): names[built[way, whom, 1] - 1] for way in (1, 2) for whom in (1, 2)})

    def test_guides_should_give_the_scripts_numbers_when_given_the_guide_and_the_walkthrough(self):
        guide, walk = page('guides/unmade'), page('wiki/ground')
        stones, minutes = number('$@SiteStones', SITES), number('.Minutes', SITES)
        tower, most, rest = number('$@TopStones', RACE), number('$@TopMost', RACE), number('.Rest', RACE)
        brood, soft, bow = (number(f'.{name}', FIGHT) for name in ('Brood', 'Soft', 'BowRest'))
        self.assertEqual((brood, number('.Orders', STORY)), (4, 6))   # "four Hodmen", "six orders"
        for text in (guide, walk):
            self.assertRegex(text, rf'{stones} Cut Stones')
            self.assertRegex(text, rf'(stands for|for) {minutes} minutes')
            self.assertRegex(text, rf'at most once every {rest} minutes')
            self.assertRegex(text, rf'soft for {soft} seconds,\s(and )?every {bow} seconds')
            self.assertIn(f'tower with {tower} stones wins', text)
        self.assertIn(f'You can carry {most}', walk)
        self.assertIn(f"isn't up in {number('$@TopFor', RACE) // 60} minutes", walk)
        self.assertIn(f'heals him, {number(".Heal", FIGHT) / 10}% every 2 seconds', walk)
        self.assertIn(f'Every {number(".Cycle", FIGHT)} seconds', walk)
        stones, nails = number("$@DrawStones", STORY), number("$@DrawNails", STORY)
        self.assertIn(f'{stones} Cut Stones and {nails} Loose Nails', walk)
        self.assertIn(f'trades a Plumb Bob for {number(".Stones", STORY)} Selvage', walk)

    def test_walkthrough_should_give_every_place_when_given_the_npcs(self):
        walk = page('wiki/ground')
        self.assertEqual([who for who, (x, y) in places(MAP, SCRIPT + ACT).items() if f'{x}, {y}' not in walk], [])


if __name__ == '__main__':
    unittest.main()
