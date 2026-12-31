"""Checks the Gathering Garden and Fennel's Almanac (#242): npc/custom/garden.txt, the plants in deploy/garden/plants.yml,
what the site and the guide say of them, and The Under-Gardener (npc/custom/under_gardener.txt).
Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import itertools
import json
import re
import unittest
from pathlib import Path

import yaml

from items import build as items
from maps import CLONES
from stars.build import act_areas, walk_steps
from test_brewing import DISCOUNT, OVERCHARGE

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('garden_build', ROOT / 'deploy/garden/build.py')
garden = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(garden)

SCRIPT = (ROOT / 'npc/custom/garden.txt').read_text(encoding='utf-8')
FINDS = (ROOT / 'npc/custom/garden_finds.txt').read_text(encoding='utf-8')
BARROW = (ROOT / 'npc/custom/garden_barrow.txt').read_text(encoding='utf-8')
GIANTS = (ROOT / 'npc/custom/garden_giants.txt').read_text(encoding='utf-8')
QUEST = (ROOT / 'npc/custom/under_gardener.txt').read_text(encoding='utf-8')
LODGERS = (ROOT / 'npc/custom/lodgers.txt').read_text(encoding='utf-8')
SHOWS = (ROOT / 'npc/custom/showpieces.txt').read_text(encoding='utf-8')
VISITING = (ROOT / 'npc/custom/visiting.txt').read_text(encoding='utf-8')
GUIDE = ' '.join((ROOT / 'portal/src/guides/garden.md').read_text(encoding='utf-8').split())
PLANTS = garden.plants()
BY_NAME = {plant['Name']: plant for plant in PLANTS.values()}
CROSSES = [plant for plant in PLANTS.values() if isinstance(plant['From'], list)]
WILD = {key: plant for key, plant in PLANTS.items() if 'Clue' in plant}
RULES = garden.rules()
PLOTS = list(zip(RULES['plotX'], RULES['plotY']))
EAST = tuple(int(n) for n in re.search(r'warp strcharinfo\(3\), (12\d), (\d+);', LODGERS).groups())  # inside its door
FIRST = [int(n) for n in re.search(r'setarray \$@PlotFirst, ([\d, ]+);', SCRIPT)[1].split(',')]
MESSAGE_MOST = 255  # web_request.message in npc/custom/webrequests.txt


def touching(plots):
    """{plot: the plots of <plots> up, down and sideways from it}."""
    return {a: [b for b in plots if abs(PLOTS[a][0] - PLOTS[b][0]) + abs(PLOTS[a][1] - PLOTS[b][1]) == 3] for a in plots}


class GardenTests(unittest.TestCase):
    def test_plots_should_stand_where_the_script_says_when_placed(self):
        placed = re.findall(r'^garden,(\d+),(\d+),\d\t.*?Planting Bed#gp(\d+)\t4_SOIL', SCRIPT, re.M)
        self.assertEqual([(int(x), int(y), int(plot)) for x, y, plot in placed],
                         [(x, y, plot) for plot, (x, y) in enumerate(PLOTS)])

    def test_npcs_should_be_in_walking_reach_when_given_the_entrance(self):
        entrance = next(entry['Enter'] for entry in yaml.safe_load(
            (ROOT / 'db/import/instance_db.yml').read_text(encoding='utf-8'))['Body'] if entry['Enter']['Map'] == 'garden')
        walk = {**walk_steps('garden', (entrance['X'], entrance['Y'])), **walk_steps('garden', EAST)}
        for x, y, name in re.findall(r'^garden,(\d+),(\d+),\d\t[^\t]+\t([^\t]+)\t',
                                     SCRIPT + GIANTS + BARROW + QUEST + LODGERS + SHOWS + VISITING, re.M):
            near = [(int(x) + i, int(y) + j) for i in range(-2, 3) for j in range(-2, 3)]
            self.assertTrue(any(cell in walk for cell in near), name)

    def test_east_house_should_be_walkable_where_the_lodgers_and_its_plots_are_when_entered(self):
        walk = walk_steps('garden', EAST)
        spots = {name: [int(n) for n in re.search(rf'setarray \$@{name}, ([\d, ]+);', LODGERS)[1].split(',')]
                 for name in ('LodgerRoomX', 'LodgerRoomY', 'LodgerHomeX', 'LodgerHomeY')}
        cells = [*zip(spots['LodgerRoomX'], spots['LodgerRoomY']), *zip(spots['LodgerHomeX'], spots['LodgerHomeY']),
                 *PLOTS[RULES['plotWest']:], *((x + 1, y - 1) for x, y in PLOTS[RULES['plotWest']:])]
        self.assertEqual([cell for cell in cells if cell not in walk], [])
        self.assertNotIn(EAST, walk_steps('garden', (62, 49)))  # the door is the only way in, without a Fly Wing
        self.assertIn('garden\tmapflag\tnoteleport', SCRIPT)
        for lodger, plot in ((0, RULES['plotDeep']), (1, RULES['plotLoam'])):
            self.assertEqual((spots['LodgerHomeX'][lodger] - 2, spots['LodgerHomeY'][lodger]), PLOTS[plot])

    def test_saucers_should_save_the_next_step_before_the_last_page_when_all_three_have_eaten(self):
        saucer = re.search(r'\tSaucer#lodger0\t4_ED_ORB,\{\n(.*?)\n\}', LODGERS, re.S)[1]
        fed = saucer[saucer.index('#LodgerFed |='):]
        self.assertLess(fed.index('"F_LodgersStep"'), fed.index('next;'))

    def test_deep_plot_should_be_the_fourth_in_the_east_house_at_the_soonest_when_cleared_from_the_loam_plot(self):
        near = touching(range(RULES['plotWest'], len(PLOTS)))
        cleared, plots = {RULES['plotLoam']}, 1
        while RULES['plotDeep'] not in cleared:
            cleared |= {b for a in cleared for b in near[a]}
            plots += 1
        self.assertEqual(plots, 4)

    def test_first_plots_should_touch_each_other_when_given_the_four_by_the_door(self):
        self.assertEqual([len(near) for near in touching(FIRST).values()], [2, 2, 2, 2])

    def test_data_should_be_current_when_built_again(self):
        listed, shows, drops = garden.plants(), garden.showpieces(), garden.compost()
        for path, text in ((garden.OUT, garden.render_script(listed, shows, drops)),
                           (garden.JSON_OUT, garden.render_json(listed, shows, drops))):
            self.assertEqual(path.read_text(encoding='utf-8'), text, 'rerun deploy/garden/build.py')

    # What Acid Demonstration and the plant bottles take grows only in the wild (#322).
    WILD = {'Brewing': {576, 921, 1032, 1033, 1059}}

    def test_plants_should_grow_every_trades_material_once_when_called(self):
        script = items.bodies('trades.txt')['Trades']
        for trade, name in enumerate(garden.trades(), start=1):
            grown = [row['Item'] for plant in PLANTS.values() if plant['Trade'] == name for row in plant['Harvest']]
            with self.subTest(trade=name):
                self.assertEqual(sorted([*grown, *self.WILD.get(name, ())]),
                                 sorted(items.array(script, f'$@TradeItem_{trade}')))

    def test_plants_should_differ_in_their_likes_when_they_share_a_trade(self):
        likes = [(plant['Trade'], *plant['Likes'].values()) for plant in PLANTS.values()]
        self.assertEqual(len(likes), len(set(likes)))
        self.assertLessEqual({plant['Likes']['Rest'] for plant in PLANTS.values()}, {0, 12, 24})

    def test_plants_should_have_ids_in_order_and_names_of_their_own_when_called(self):
        self.assertEqual(list(PLANTS), list(range(1, len(PLANTS) + 1)))
        known, _ = items.hunt.item_table()
        taken = {item.get('Name') for item in known.values()} | {mob['Name'] for mob in garden.bestiary.monsters().values()}
        names = [plant['Name'] for plant in PLANTS.values()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual([name for name in names if name in taken], [])

    def test_starters_should_all_be_happy_at_once_when_laid_out_right_in_the_first_plots(self):
        starters = [plant for plant in PLANTS.values() if plant['From'] == 'Fennel']
        self.assertEqual(len(starters), 12)
        near = touching(FIRST)
        for wanted in starters:
            found = any(all(any(other['Trade'] == plant['Likes']['Neighbor'] for other in
                                (layout[FIRST.index(b)] for b in near[a]))
                            for a, plant in zip(FIRST, layout))
                        for rest in itertools.product(starters, repeat=3) for layout in [(wanted, *rest)])
            self.assertTrue(found, wanted['Name'])

    def test_tiers_should_give_more_each_time_when_listed(self):
        perfect, more, save = ([n for n in RULES[key] if n is not None] for key in ('tierPerfect', 'tierMore', 'tierSave'))
        for values in (perfect, more, save):
            self.assertEqual(values, sorted(values))
        self.assertEqual(RULES['base'] + RULES['water'] + 3 * RULES['like'], 100)

    def test_web_garden_should_load_the_almanac_first_when_a_request_waits_for_a_login(self):
        """Pending requests can run before the Almanac's own login event, and a harvest would then overwrite its record."""
        body = re.search(r'\tF_WebGarden\t\{\n(.*?)\n\}', SCRIPT, re.S)[1]
        first = min(body.index(f'"{name}"') for name in ('F_GardenPlant', 'F_GardenPick'))
        self.assertLess(body.index('callfunc "F_GardenLoad";'), first)

    def test_messages_should_fit_the_portals_log_when_a_harvest_says_the_most(self):
        known, _ = items.hunt.item_table()
        pick = re.search(r'\tF_GardenPick\t\{\n(.*?)\n\}', SCRIPT, re.S)[1] + FINDS
        misses = '. Compost: not what it wanted. Picking: not what it wanted.'
        for part in ('It weighs ', ", the server's biggest. "):
            self.assertIn(part, GIANTS)
        self.assertIn('if (!getarg(2, 0) && $@TierMore[.@tier])', SCRIPT)  # the site's messages leave the perks out
        for part in ('"You pick ', '"They go") + " into the Garden Chest."', '"The harvest goes to the greenhouse. "',
                     'A perfect harvest!', '" Neighbor: "', '". Compost: "', '". Picking: "', '"not what it wanted"',
                     '" No cross with the "', '". Next try: "', 'Something new by the "',
                     '"That\'s enough for the next plot."'):
            self.assertIn(part, pick)
        for picked, plant in BY_NAME.items():
            tries = [(cross['Name'], next(name for name in cross['From'] if name != picked)) for cross in CROSSES
                     if picked in cross['From']]
            item = max((known[row['Item']]['Name'] for row in plant['Harvest']), key=len)
            says = [max(f' No cross with the {mate}. Next try: 100%.', f' Something new by the {mate}: {cross}!', key=len)
                    for cross, mate in tries]
            for start in (f'You pick 999 {item}. They go into the Garden Chest.',
                          "The harvest goes to the greenhouse. That's enough for the next plot."):
                for harvest in (f'{start} Neighbor: happy{misses} {picked}: Studied.',
                                f"A giant! It weighs 530.0 pounds, the server's biggest. {start} {picked}: Mastery III."):
                    self.assertLessEqual(len(harvest + ''.join(says)), MESSAGE_MOST, harvest)

    def test_web_requests_should_lift_the_loop_guard_when_many_wait(self):
        """Two site harvests with all 38 plants found pass the guard's 2,048 jumps, which would end the request timer."""
        script = (ROOT / 'npc/custom/webrequests.txt').read_text(encoding='utf-8')
        for event in ('OnTimer2000', 'OnPCLoginEvent'):
            self.assertRegex(script, event + r':\n\tfreeloop\(1\);')

    def test_garden_npcs_should_look_for_a_visitor_first_when_they_change_the_owners_garden(self):
        """A visitor's click runs with their own variables, so without this they'd change their own garden from here."""
        for script, name in ((SCRIPT, 'Fennel#garden'), (SCRIPT, 'Planting Bed#gp0'), (SCRIPT, 'Garden Chest#garden'),
                             (BARROW, 'Wheelbarrow#garden'), (LODGERS, 'Saucer#lodger0'), (LODGERS, 'Box#garden')):
            body = re.search(r'\t%s\t\w+,\{\n(.*?)\n\}' % re.escape(name), script, re.S)[1]
            changes = [body.index(call) for call in ('F_GardenPlots', 'F_GardenOpen', 'F_OpenLocker', 'F_BarrowUnlock',
                                                     'F_CompostMenu', 'F_BoxTake') if call in body]
            with self.subTest(npc=name):
                self.assertLess(body.index('F_GardenGuest'), min(changes))

    def test_guest_pot_should_give_an_owner_who_is_online_their_half_when_bryony_plants_in_it(self):
        """Without the news, nothing sets the timer for the half until the owner's next login."""
        body = re.search(r'\tF_PotSettle\t\{\n(.*?)\n\}', VISITING, re.S)[1]
        self.assertLess(body.index('INSERT INTO `garden_half`'), body.index('callfunc "F_VisitNews", .@who, "";'))

    def test_guest_pot_should_lift_the_loop_guard_when_clicked(self):
        self.assertRegex(VISITING, r'Guest Pot#pot\t4_SOIL,\{\n\tfreeloop\(1\);')

    def test_show_bench_should_lift_the_loop_guard_when_clicked(self):
        """Looking for a plant at Mastery IV passes the guard's 2,048 jumps once a few plants are Studied."""
        self.assertRegex(SHOWS, r'Show Bench#garden\t4_BRICKPILE,\{\n\tfreeloop\(1\);')

    def test_wild_plants_should_grow_within_reach_on_their_map_when_placed(self):
        maps = {name: ours for ours, _, name, _ in CLONES}
        waypoints = {area[0]: area[3] for area in act_areas()}
        placed = {int(key): (m, int(x), int(y), look) for m, x, y, key, look in re.findall(
            r'^(\w+),(\d+),(\d+),4\tduplicate\(Wild Plant\)\tStrange Plant#wild(\d+)\t(\w+)$', FINDS, re.M)}
        self.assertEqual(set(placed), set(WILD))
        self.assertEqual(len(WILD), 12)
        looks = [None, *re.search(r'setarray \$@GardenLook\[1\], (.+?);', SCRIPT)[1].split(', ')]
        for key, plant in WILD.items():
            m, x, y, look = placed[key]
            with self.subTest(plant=plant['Name']):
                self.assertEqual(m, maps[plant['From']])
                self.assertEqual(look, looks[garden.trades().index(plant['Trade']) + 1])
                self.assertGreater(walk_steps(m, waypoints[m]).get((x, y), 0), 40)

    def test_crosses_should_have_a_hint_and_two_parents_of_their_trade_when_listed(self):
        self.assertEqual(len(CROSSES), 14)
        for plant in PLANTS.values():
            self.assertEqual('Hint' in plant, plant in CROSSES, plant['Name'])
        for cross in CROSSES:
            self.assertEqual([BY_NAME[name]['Trade'] for name in cross['From']], [cross['Trade']] * 2, cross['Name'])
            self.assertLess(max(BY_NAME[name]['Id'] for name in cross['From']), cross['Id'])
        self.assertEqual(len({frozenset(cross['From']) for cross in CROSSES}), 14)

    def test_two_first_plots_should_each_have_room_for_a_liked_neighbor_when_they_grow_a_pair(self):
        near = touching(FIRST)
        a, b = FIRST[0], near[FIRST[0]][0]
        others = [next(q for q in near[p] if q not in (a, b)) for p in (a, b)]
        self.assertEqual(len(set(others)), 2)
        self.assertEqual({plant['Trade'] for plant in PLANTS.values() if plant['From'] == 'Fennel'}, set(garden.trades()))

    def test_every_trade_should_have_a_first_cross_by_act_2_when_its_parents_are_found(self):
        maps = {name: ours for ours, _, name, _ in CLONES}
        for trade in garden.trades():
            self.assertTrue(any(all(BY_NAME[name]['From'] == 'Fennel' or maps.get(str(BY_NAME[name]['From']), '')[:2] in ('a1', 'a2')
                                    for name in cross['From']) for cross in CROSSES if cross['Trade'] == trade), trade)

    def test_giants_should_come_about_once_in_19_and_never_after_the_40th_try_when_perfect_harvests_go_on(self):
        chances = [min(1, (RULES['giantFirst'] + RULES['giantMore'] * misses) / 10000) for misses in range(RULES['giantSure'] - 1)]
        left, tries, half = 1, 0, None
        for n, chance in enumerate([*chances, 1], start=1):
            tries += left
            left *= 1 - chance
            half = half or (n if left <= .5 else None)
        self.assertEqual((round(tries), half, RULES['giantSure']), (19, 17, 40))
        self.assertIn('#GiantMisses >= $@GiantSure - 1', GIANTS)

    def test_giants_should_weigh_mostly_under_67_pounds_and_at_most_530_when_rolled(self):
        least, top, spread, flat = (int(n) for n in re.search(
            r'return \((\d+) \+ (\d+) / \(rand\((\d+)\) \+ (\d+)\)\)', GIANTS).groups())
        weigh = lambda roll: least + top // (roll + flat)
        self.assertEqual((weigh(0), weigh(spread // 100), weigh(spread // 2)), (5300, 4300, 670))

    def test_wheelbarrow_should_take_forging_materials_and_more_each_time_when_it_grows(self):
        size, zeny = (json.loads(f'[{found}]') for found in
                      re.findall(r'setarray \$@Barrow(?:Size|Zeny\[1\]), ([\d, ]+);', BARROW))
        parts = re.findall(r'"([\d ]+)"', re.search(r'setarray \$@BarrowParts\$\[1\], (.+);', BARROW)[1])
        forging = {row['Item'] for plant in PLANTS.values() if plant['Trade'] == 'Forging' for row in plant['Harvest']}
        # The first size and the last, with room for every plot, aren't for sale.
        self.assertEqual((len(zeny), len(parts), size[-1]), (len(size) - 2, len(size) - 2, len(PLOTS)))
        self.assertEqual((size, zeny), (sorted(size), sorted(zeny)))
        for part in parts:
            self.assertLessEqual({int(item) for item in part.split()[::2]}, forging)

    def test_showpieces_should_each_pair_two_trades_and_have_a_stand_and_a_costume_when_listed(self):
        shows = garden.showpieces()
        self.assertEqual(list(shows), list(range(1, 7)))
        pairs = [frozenset(show['Trades']) for show in shows.values()]
        self.assertEqual({len(pair) for pair in pairs}, {2})
        self.assertEqual(sorted(trade for pair in pairs for trade in pair), sorted(garden.trades() * 2))
        self.assertGreater(RULES['showPlot'], len(PLANTS))
        known, _ = items.hunt.item_table()
        stands = dict(re.findall(r'^garden,\d+,\d+,\d\t.+?\t([^\t#]+)#show(\d)\t', SHOWS, re.M))
        for key, show in shows.items():
            with self.subTest(show=show['Name']):
                self.assertEqual(stands[show['Name']], str(key))
                self.assertEqual(known[show['Costume']]['Name'], f"Costume {show['Name']}")

    def test_scripts_should_create_a_table_first_when_they_add_a_column_to_it(self):
        # OnInit events don't run in file order, so an ALTER in another script can run before the table exists.
        for path in (ROOT / 'npc/custom').glob('*.txt'):
            script = path.read_text(encoding='utf-8')
            for alter in re.finditer(r'ALTER TABLE `(\w+)`', script):
                self.assertIn(f'CREATE TABLE IF NOT EXISTS `{alter[1]}`', script[:alter.start()], path.name)

    def test_guide_should_say_the_rules_when_called(self):
        tiers = [f'**{name}:** {perfect} perfect harvests. {more}% more, and {save}% saved.' for name, perfect, more, save in
                 zip(*(RULES[key][3:] for key in ('tierNames', 'tierPerfect', 'tierMore', 'tierSave')))]
        for text in (f"**{RULES['grow']} hours**", f"gives {RULES['base']}% of a full harvest", f"Water adds {RULES['water']}%",
                     f"each like adds {RULES['like']}%", f"{RULES['tierMore'][2]}% more of its materials",
                     f"takes {RULES['plotTiers']} tiers in your Almanac",
                     f"has a {RULES['crossFirst']}% chance, and each miss adds {RULES['crossMore']}% to the next",
                     f"A cross takes {RULES['cross']} hours to ripen", f"gives {RULES['giantTimes']} times as much",
                     f"starts at {RULES['giantFirst'] // 100}%", f"adds {RULES['giantMore'] / 100}%",
                     f"The {RULES['giantSure']}th try always works", f"counts as {RULES['giantTimes']} harvests",
                     f"At **{RULES['sprinklerTiers']} tiers** in your Almanac", f"holds **{RULES['barrowTank']} Coal**",
                     f"stays empty for **{RULES['potDays']} days**", f"Every {RULES['barrowEvery']} hours it picks",
                     'your {}, {}, or {}.'.format(
                         *(door.lower() for door in RULES['doors'])), *tiers):
            self.assertIn(text, GUIDE)

    def test_crafts_should_not_sell_for_more_than_they_cost_when_shops_sell_everything_they_take(self):
        """Even with Mastery IV's saving and the best discount and overcharge. Garden materials that no shop sells have no
        such loop: they cost time."""
        known, _ = items.hunt.item_table()
        prices = {}
        for path in (ROOT / 'npc/custom').glob('*.txt'):
            for line in path.read_text(encoding='utf-8').splitlines():
                found = garden.SHOP.match(line)
                for entry in found[1].split(',') if found else []:
                    item, price = (int(n) for n in entry.split(':')[:2])
                    prices[item] = min(prices.get(item, 1 << 31), price if price >= 0 else known[item].get('Buy', 0))
        grown = {row['Item'] for plant in PLANTS.values() for row in plant['Harvest']}
        kept = 1 - RULES['tierSave'][-1] / 100
        checked = []
        for line in (ROOT / 'db/re/produce_db.txt').read_text(encoding='utf-8').splitlines():
            numbers = [int(n) for n in re.findall(r'\d+', line.split('//')[0])]
            taken = list(zip(numbers[5::2], numbers[6::2]))
            if len(numbers) < 7 or not all(item in prices or not amount for item, amount in taken) or numbers[1] not in known:
                continue
            product = known[numbers[1]]
            cost = sum(prices[item] * (100 - DISCOUNT) // 100 * amount * (kept if item in grown else 1)
                       for item, amount in taken if amount)
            sells = product.get('Sell', product.get('Buy', 0) / 2) * (1 + OVERCHARGE / 100)
            checked.append(numbers[1])
            self.assertLessEqual(sells, cost, product['Name'])
        self.assertEqual(sorted(checked), [501, 503, 504, 505, 523, 970, 6128, 12047, 12333, 1000276, 1000277, 1000278,
                                           1000279, 1000280])


class UnderGardenerTests(unittest.TestCase):
    def test_letters_should_be_word_for_word_when_the_quest_log_repeats_them(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        entry = re.search(r'QuestInfoList\[98009\] = \{\n(.*?)\n\}', log, re.S)[1].replace('\\"', '"')
        script = re.sub(r'" \+\n\t+"', '', LODGERS)
        letters = re.findall(r'"From the (\w+(?: room)?)", "([^"]+)"', script)
        self.assertEqual(len(letters), 3)
        for room, letter in letters:
            self.assertIn(f'From the {room}: "{letter}"', entry)

    def test_layouts_should_only_make_a_ring_when_all_four_plants_are_happy(self):
        ids = [int(n) for n in re.search(r'setarray \.@plants, ([\d, ]+);\t// Twinwort, Kitweed', QUEST)[1].split(',')]
        near = touching(FIRST)
        happy = [layout for layout in itertools.permutations(ids)
                 if all(any(PLANTS[layout[FIRST.index(b)]]['Trade'] == PLANTS[plant]['Likes']['Neighbor'] for b in near[a])
                        for a, plant in zip(FIRST, layout))]
        # One ring, turned or mirrored: Kitweed and Rumproot, whose like the hint gives away, are in opposite corners.
        self.assertEqual(len(happy), 8)
        names = {plant['Name']: key for key, plant in PLANTS.items()}
        for layout in happy:
            across = FIRST[layout.index(names['Kitweed'])], FIRST[layout.index(names['Rumproot'])]
            self.assertNotIn(across[1], near[across[0]])

    def test_plants_should_be_the_ones_the_dialog_names_when_the_script_uses_their_ids(self):
        for comment, wanted in (('Kitweed, Rumproot and Hornbean', ['Kitweed', 'Rumproot', 'Hornbean']),
                                ('Twinwort, Kitweed, Rumproot and Hornbean', ['Twinwort', 'Kitweed', 'Rumproot', 'Hornbean'])):
            ids = re.search(r'setarray \.@\w+, ([\d, ]+);\t// %s' % comment, QUEST)[1].split(',')
            self.assertEqual([PLANTS[int(n)]['Name'] for n in ids], wanted)
        gift = [int(n) for n in re.search(r'setarray \.@plants, ([\d, ]+);\n\tsetarray \.@known', QUEST)[1].split(',')]
        self.assertEqual(gift, [key for key, plant in PLANTS.items() if plant['From'] == 'Fennel'])

    def test_clues_should_be_word_for_word_when_the_quest_log_repeats_them(self):
        log = (ROOT / 'deploy/client/quests.lua').read_text(encoding='utf-8')
        spoken = [re.sub(r'\^[0-9a-fA-F]{6}', '', line) for line in re.findall(
            r'^\tmes "((?:Twinwort is|Feed it|Pick it|Kitweed likes|Rumproot settles|Hornbean goes)[^"]*)";', QUEST, re.M)]
        self.assertEqual(len(set(spoken)), 6)
        for quest, count in ((98003, 3), (98004, 4)):
            entry = re.search(r'QuestInfoList\[%d\] = \{(.*?)\n\}' % quest, log, re.S)[1]
            clues = re.findall(r'"- \\"(.*?)\\""', entry)
            self.assertEqual(len(clues), count)
            for clue in clues:
                self.assertIn(clue, spoken)


if __name__ == '__main__':
    unittest.main()
