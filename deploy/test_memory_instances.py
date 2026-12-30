"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
import zlib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'npc/custom/memory_instances.txt'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


relics = module('relics_build', 'deploy/relics/build.py')
clears = module('clears', 'deploy/calc/clears.py')
items_build = module('items_build', 'deploy/items/build.py')


def tables():
    """The script's per-instance arrays (from setarray $@MemName$ to $@MemChestN), each value as a string."""
    text = re.sub(r'"\n\s*\+ "', '', SCRIPT.read_text(encoding='utf-8'))  # one string over two lines
    arrays = re.findall(r'setarray \$@(Mem\w+\$?),([^;]+);', text)
    return {name: [a or b for a, b in re.findall(r'"([^"]*)"|(-?\d+)', values)]
            for name, values in arrays if not name.startswith('MemBack')}


class MemoryInstanceTests(unittest.TestCase):
    def test_tables_should_have_one_value_per_instance_when_called(self):
        lengths = {name: len(values) for name, values in tables().items()}

        self.assertEqual(set(lengths.values()), {len(tables()['MemName$'])}, lengths)

    def test_bangungot_should_pay_its_reward_when_first_cleared(self):
        table = tables()
        bangungot = table['MemName$'].index('Bangungot Hospital 2F')

        self.assertEqual((table['MemReward'][bangungot], table['MemRewardN'][bangungot]), ('6499', '7'))
        # 9223 is the nurse's reward quest: set on entry, it marked the reward as already paid.
        self.assertNotEqual(table['MemPre$'][bangungot], '9223')

    def test_quests_set_on_entry_should_be_cleared_first_when_a_new_run_starts(self):
        # setquest fails on a quest the character still has from an earlier run.
        table = tables()
        for pre, erase in zip(table['MemPre$'], table['MemErase$']):
            if pre:
                self.assertIn(pre, erase.split(','))

    def test_camps_should_each_have_a_way_back_when_given_an_instance(self):
        text = SCRIPT.read_text(encoding='utf-8')
        xs, ys = ([int(n) for n in re.search(r'setarray \$@MemBack%s, ([^;]+);' % axis, text)[1].split(',')]
                  for axis in 'XY')

        for act in map(int, tables()['MemAct']):
            self.assertTrue(xs[act] and ys[act], act)

    def test_kill_hook_should_pay_the_reward_once_when_the_account_is_marked_cleared(self):
        clear = SCRIPT.read_text(encoding='utf-8').split('script	F_MemClear')[1]
        steps = ['if (#MemCleared & (1 << .@i))\n\t\t\tcontinue;', '#MemCleared |= 1 << .@i;',
                 'callfunc "F_GiveOrDrop", $@MemReward[.@i]']

        self.assertEqual(sorted(steps, key=clear.index), steps)

    def test_clear_should_count_once_a_run_when_it_pays_relics(self):
        clear = SCRIPT.read_text(encoding='utf-8').split('script	F_MemClear')[1]
        steps = ["if (getinstancevar('MemDone, .@run))", "setinstancevar 'MemDone, 1",
                 'callfunc "F_GiveOrDrop", $@MemRelic[.@i]', 'enablenpc']

        self.assertEqual(sorted(steps, key=clear.index), steps)


class RelicTests(unittest.TestCase):
    DATA = relics.render()

    def test_relics_should_each_have_a_shard_dust_exit_when_called(self):
        for run in self.DATA:
            with self.subTest(run['instance']):
                self.assertGreater(min(relic['dust'] for relic in run['relics']), 0)
                self.assertIn(run['pays'][0], {relic['id'] for relic in run['relics']})

    def test_uniques_should_fit_every_third_class_when_bought_with_relics(self):
        # Wrathtide Treads and the Hood of the Last Hour leave out Super Novices, as their bases do.
        items = {item['Id']: item for item in yaml.safe_load((ROOT / 'db/import/item_db.yml').read_text(
            encoding='utf-8'))['Body']}
        for run in self.DATA:
            jobs = items[run['rewards'][0]['id']].get('Jobs', {'All': True})
            with self.subTest(run['instance']):
                self.assertTrue(jobs.get('All'))
                self.assertLessEqual({job for job, fits in jobs.items() if not fits}, {'Novice', 'SuperNovice'})

    def test_prices_should_take_only_the_instances_own_relics_when_given_each_reward(self):
        for run in self.DATA:
            with self.subTest(run['instance']):
                paid = {relic['id'] for relic in run['relics']}
                for reward in [*run['rewards'], *run['hats']]:
                    self.assertLessEqual({item for item, _ in reward['price']}, paid, reward['id'])
                self.assertGreater(min(relic['perClear'] for relic in run['relics']), 0)

    def test_instances_should_each_sell_their_bosss_unique_when_called(self):
        items, ids = relics.hunt.item_table()
        settings = relics.hunt.battle_settings()
        official, custom = ({mob['Id']: mob for mob in relics.hunt.load(f'db/{folder}/mob_db.yml')}
                            for folder in ('re', 'import'))
        for run in self.DATA:
            with self.subTest(run['instance']):
                uniques = [reward['id'] for reward in run['rewards'] if 61000 <= reward['id'] < 62000]
                chances = {ids[drop['Item']]: relics.hunt.drop_rate(drop['Rate'], items[ids[drop['Item']]],
                                                                    official.get(run['boss'], custom[run['boss']]), False,
                                                                    settings)
                           for drop in custom[run['boss']].get('Drops', [])}

                self.assertEqual(len(uniques), 1)
                self.assertEqual(chances.get(uniques[0]), 200)

    def test_caches_should_offer_no_mvps_card_when_they_hold_the_monsters_cards(self):
        mvps = {str(mob['Id']) for mob in relics.hunt.load('db/re/mob_db.yml') if (mob.get('Modes') or {}).get('Mvp')}

        for instance, cards in zip(tables()['MemName$'], tables()['MemCards$'], strict=True):
            with self.subTest(instance):
                self.assertEqual(mvps & set(cards.split(',')), set())

    def test_caches_should_name_monsters_with_a_card_when_they_hold_the_monsters_cards(self):
        """A card's ID in a monster's place finds nothing, and the cache holds shards."""
        mobs = {str(mob['Id']) for folder in ('re', 'import') for mob in relics.hunt.load(f'db/{folder}/mob_db.yml')
                if any(drop['Item'].lower().endswith('_card') for drop in mob.get('Drops', []) if 'Item' in drop)}

        for instance, listed in zip(tables()['MemName$'], tables()['MemCards$'], strict=True):
            with self.subTest(instance):
                self.assertEqual(set(filter(None, listed.split(','))) - mobs, set())

    def test_tower_should_cut_every_direct_mvp_spawns_drops_when_it_is_not_the_last_boss(self):
        script = (ROOT / 'npc/instances/EndlessTower.txt').read_text(encoding='utf-8')
        mvps = {mob['Id'] for mob in relics.hunt.load('db/re/mob_db.yml') if (mob.get('Modes') or {}).get('Mvp')}
        # F_Tower_Monster cuts the drops of everything it spawns itself.
        lines = script.split('// Levels 1-25')[1].split('\n')
        spawns = [(int(m[1]), lines[i + 1]) for i, line in enumerate(lines)
                  if (m := re.search(r'\bmonster .*",(\d+),\d+', line)) and int(m[1]) in mvps]

        self.assertEqual({mob for mob, _ in spawns}, {1956, 1957})
        for mob, after in spawns:
            self.assertEqual('UMOB_DROPRATE, 20' in after, mob != 1956, mob)

    def test_tower_should_clear_each_quarter_at_its_gate_when_climbed(self):
        script = (ROOT / 'npc/instances/EndlessTower.txt').read_text(encoding='utf-8')
        self.assertIn("'MemSkip = 1 | 2 | 4;", script)
        for floor, bit in ((25, 1), (50, 2), (75, 4)):
            self.assertIn(f"""OnEnable:
	enablenpc instance_npcname("{floor}FGate102tower");
	'MemSkip = 'MemSkip & ~{bit};""", script)

    def test_tower_should_count_the_level_at_every_gate_when_it_opens(self):
        script = (ROOT / 'npc/instances/EndlessTower.txt').read_text(encoding='utf-8')
        gates = dict(re.findall(r'\tscript\t(\d+)FGate102tower\t(.*?)\n}', script, re.S))
        opened = {int(gate): int(level) for gate, block in gates.items()
                  for level in re.findall(r'"F_TowerUp", (\d+);', block)}
        self.assertEqual(opened, {25: 26, 50: 51, 75: 76, 99: 100})
        # The first gate, which the rest are copies of, works its level out from its name.
        self.assertIn('"F_TowerUp", atoi(replacestr(strnpcinfo(0), "FGate102tower", "")) + 1;', gates['1'])

    def test_exits_should_all_lead_to_the_guide_when_leaving_an_instance(self):
        caught = re.search(r'setarray \.Exits\$, ([^;]+);', SCRIPT.read_text(encoding='utf-8'))[1]
        exits = set()
        for path in ('instances/OrcsMemory', 'instances/EndlessTower', 'instances/SealedShrine',
                     'instances/NydhoggsNest', 're/instances/BangungotHospital', 're/instances/OldGlastHeim',
                     're/instances/BuwayaCave', 're/instances/MalangdoCulvert', 're/instances/HorrorToyFactory',
                     're/instances/IsleOfBios', 're/instances/SkyFortress', 're/instances/TempleOfDemonGod',
                     're/instances/WaterGarden', 're/instances/VillaofDeception'):
            text = (ROOT / f'npc/{path}.txt').read_text(encoding='utf-8')
            exits.update(re.findall(r'\b(?:instance_warpall|warp)\s*\(?\s*"([a-z]\w*)"|\twarp2?\t[^\t\n]*\t\d+,\d+,([a-z]\w*),', text))
        exits = {a or b for a, b in exits}

        self.assertGreater(len(exits), 5)
        self.assertEqual(exits - set(re.findall(r'"(\w+)"', caught)), set())

    def test_boots_should_go_up_the_official_rungs_when_the_guide_upgrades_them(self):
        official = (ROOT / 'npc/re/merchants/OldGlastHeim_merchants.txt').read_text(encoding='utf-8')
        boots = next(run['boots'] for run in self.DATA if 'boots' in run)
        slots = {int(a): int(b) for a, b in re.findall(r'case (\d+):\tcallsub\( S_Slot,(\d+) \);', official)}
        tiers = [[int(n) for n in re.search(r'setarray \.@enchant_%d\[0\],([\d,]+);' % tier, official)[1].split(',')]
                 for tier in range(1, 5)]

        self.assertEqual([slots[form] for form in boots['forms']], boots['slotted'])
        self.assertEqual(boots['enchants'], [tier[kind] for kind in range(6) for tier in tiers])
        powers = re.search(r'F_Rand",(4875[\d,]+)\)', official)[1]
        self.assertEqual(boots['finals'], [int(n) for n in powers.split(',')])

    def test_boots_should_fit_every_class_when_the_guide_gives_them_a_stat(self):
        text = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        items = {item['Id']: item for item in yaml.safe_load(text)['Body']}
        boots = next(run['boots'] for run in self.DATA if 'boots' in run)
        for form in boots['forms'] + boots['slotted']:
            with self.subTest(form):
                self.assertEqual((items[form]['Jobs'], items[form]['Classes']), ({'All': True}, {'All': True}))

    def test_relics_should_stay_in_the_bag_when_their_instance_is_run(self):
        # The Sealed Shrine takes every Token of Apostle from whoever goes down, for one, so that can't be its relic.
        scripts = ''.join(path.read_text(encoding='utf-8', errors='replace') for folder in ('npc', 'npc/re')
                          for path in sorted((ROOT / folder / 'instances').glob('*.txt')))
        for run in self.DATA:
            for relic in run['relics']:
                self.assertNotIn(f"delitem {relic['id']},countitem(", scripts, run['instance'])

    def test_portal_should_have_the_scripts_prices_when_given_relics_json(self):
        saved = json.loads((ROOT / 'portal/src/relics.json').read_text(encoding='utf-8'))

        self.assertEqual(saved, json.loads(json.dumps(self.DATA)))

    def test_revived_bangungot_should_leave_nothing_when_his_pillar_is_left_standing(self):
        script = (ROOT / 'npc/re/instances/BangungotHospital.txt').read_text(encoding='utf-8')

        self.assertIn("if ('BossFell)\n\t\tsetunitdata $@mobid[0], UMOB_DROPRATE, 0;", script)
        self.assertIn("'BossFell = 1;", script)

    def test_pillar_should_break_to_one_players_hits_when_they_come_alone(self):
        script = (ROOT / 'npc/re/instances/BangungotHospital.txt').read_text(encoding='utf-8')
        most, each = map(int, re.search(r"\.@hp = min\((\d+), (\d+) \* max\(1, getmapusers\('map_name\$\)\)\);",
                                        script).groups())

        # The slowest plain attacks in the level 99+ benchmarks, 0.94 a second, with 8 of its 30 seconds to reach it.
        self.assertLessEqual(each, 0.94 * 22)
        self.assertIn('setunitdata $@mobid[0], UMOB_FLEE, 1;', script)
        self.assertEqual(most, 250)
        self.assertRegex(script, r'UMOB_HP, \.@hp;\n\tsetunitdata \$@mobid\[0\], UMOB_MAXHP, \.@hp;')

    def test_pillar_should_run_the_kill_hooks_when_it_spawns(self):
        script = (ROOT / 'npc/re/instances/BangungotHospital.txt').read_text(encoding='utf-8')

        # Without them the map server drops its unique unrolled (mob.cpp), and nothing clears the run.
        self.assertRegex(script, r'"Pillar of Spirit",2327,1,[^\n]*\n\tsetunitdata \$@mobid\[0\], UMOB_KILLEVENT, 1;')
        self.assertEqual(tables()['MemBoss'][tables()['MemName$'].index('Bangungot Hospital 2F')], '2327')

    def test_buwaya_should_run_the_kill_hooks_when_it_spawns(self):
        script = (ROOT / 'npc/re/instances/BuwayaCave.txt').read_text(encoding='utf-8')

        self.assertRegex(script, r'"Buwaya",2319,1,[^\n]*\n\tsetunitdata \$@mobid\[0\], UMOB_KILLEVENT, 1;')
        self.assertEqual(tables()['MemBoss'][tables()['MemName$'].index('Buwaya Cave')], '2319')

    def test_coelacanths_should_both_clear_the_culvert_when_either_spawns(self):
        script = (ROOT / 'npc/re/instances/MalangdoCulvert.txt').read_text(encoding='utf-8')
        culvert = tables()['MemName$'].index('Culvert')

        self.assertRegex(script, r'"Violent Coelacanth",2190,1,[^\n]*\n[^\n]*\n\t}\n\tsetunitdata \$@mobid\[0\], '
                                 r'UMOB_KILLEVENT, 1;')
        self.assertEqual({tables()['MemBoss'][culvert], tables()['MemBossAlt'][culvert]}, {'2189', '2190'})
        # The other one clears the run and gives the boss's loot too.
        self.assertIn('.@i = inarray($@MemBossAlt, getarg(0));', SCRIPT.read_text(encoding='utf-8'))
        self.assertIn('.@mob == $@MemBossAlt[.@mem]', (ROOT / 'npc/custom/loot.txt').read_text(encoding='utf-8'))

    def test_kimis_pair_should_end_the_factory_together_when_both_have_fallen(self):
        script = (ROOT / 'npc/re/instances/HorrorToyFactory.txt').read_text(encoding='utf-8')
        factory = tables()['MemName$'].index('Horror Toy Factory')

        self.assertEqual((tables()['MemBoss'][factory], tables()['MemBossAlt'][factory]), ('2996', '2997'))
        for boss in ("'celene_id", "'phantom_id"):
            self.assertIn(f'setunitdata {boss}, UMOB_KILLEVENT, 1;', script)
        self.assertIn("setunitdata 'phantom_id, UMOB_DROPRATE, 0;", script)
        self.assertIn('if (.@mob[UMOB_HP] > 0 && (.@mob[UMOB_MOBID] == $@MemBoss[.@i] || .@mob[UMOB_MOBID] == '
                      '$@MemBossAlt[.@i]))\n\t\t\treturn;', SCRIPT.read_text(encoding='utf-8'))
        # They share HP by meeting halfway, not above the healthier one.
        self.assertIn('.@MOB_HP3 = .@mob_hp[1] + .@set_bs_hp;', script)

    def test_ankou_should_run_the_kill_hooks_when_he_spawns(self):
        script = (ROOT / 'npc/re/instances/IsleOfBios.txt').read_text(encoding='utf-8')

        self.assertRegex(script, r'"Grim Reaper Ankou",3029,1,[^\n]*\n\tsetunitdata \$@mobid\[0\], UMOB_KILLEVENT, 1;')
        self.assertEqual(tables()['MemBoss'][tables()['MemName$'].index('Isle of Bios')], '3029')

    def test_vrid_should_hand_one_token_a_run_when_asked_again(self):
        script = (ROOT / 'npc/re/instances/IsleOfBios.txt').read_text(encoding='utf-8')

        self.assertRegex(script, r"if \(!'Token\[getcharid\(0\)\]\) \{\n\t+'Token\[getcharid\(0\)\] = 1;\n"
                                 r'\t+getitem 6684,1;')
        self.assertEqual(script.count('getitem 6684'), 1)

    def test_last_bosses_should_run_the_kill_hooks_when_they_spawn_in_skyfalls_instances(self):
        for path, name, spawn in (('SkyFortress', 'Sky Fortress', r'"Stefan\.J\.E\.Wolf",(\d+),1, [^\n]*Last_Boss"'),
                                  ('TempleOfDemonGod', 'Temple of the Demon God',
                                   r'"F_EomBoss", (\d+), "Despair God Morroc"')):
            with self.subTest(name):
                script = (ROOT / f'npc/re/instances/{path}.txt').read_text(encoding='utf-8')
                spawned = re.search(spawn, script)

                self.assertEqual(spawned[1], tables()['MemBoss'][tables()['MemLabel$'].index(name)])
                self.assertIn('UMOB_KILLEVENT, 1;', script[spawned.end():spawned.end() + 400])

    def test_temple_should_heal_its_bosses_3_percent_every_20_seconds_when_a_script_heals_them(self):
        script = (ROOT / 'npc/re/instances/TempleOfDemonGod.txt').read_text(encoding='utf-8')
        heal = script[script.index('function\tscript\tF_EomHeal'):]
        heal = heal[:heal.index('\n}')]

        # Officially each heal gives back more than a player alone takes off, so only F_EomHeal may raise a boss's HP.
        self.assertIn("'boss_heal = gettimetick(2) + 20;", heal)
        self.assertIn('.@data[UMOB_MAXHP] / 100 * 3;', heal)
        self.assertEqual(script.count('"AL_HEAL"'), 1)
        self.assertLessEqual(set(re.findall(r"setunitdata 'boss_id, UMOB_HP, ([^;]+);", script)), {"'boss_hp", '2000000'})
        self.assertLessEqual(set(re.findall(r"'boss_hp = ([^;]+);", script.replace(heal, ''))),
                             {'0', '.@hp', '.@data[UMOB_HP]', 'getarg(5)', "callfunc(\"F_MemBossHp\", 'boss_id, 'map_eom$)"})

    def test_fortress_should_leave_a_player_alone_a_chance_when_the_last_boss_falls_below_a_quarter(self):
        script = (ROOT / 'npc/re/instances/SkyFortress.txt').read_text(encoding='utf-8')
        bombs = script[script.index('script\t#pantheon_damage1'):]
        bombs = bombs[:bombs.index('\n}')]

        self.assertNotIn('unitkill', bombs)
        self.assertIn('percentheal -rand(40, 60), 0;', bombs)
        # Every soldier of the last fight but its first eight comes through the cap.
        fight = script[script.index('L_Fight:'):]
        self.assertEqual(re.findall(r'34(?:76|85),([^,]+),', fight), ['8', '.@n', '.@n', '.@n'])

    def test_gran_papilia_should_run_the_kill_hooks_when_she_spawns_in_the_hard_mode(self):
        script = (ROOT / 'npc/re/instances/WaterGarden.txt').read_text(encoding='utf-8')
        garden = tables()['MemName$'].index('Water Garden Hard')
        spawn = script[script.index('"--ja--",(20667+\'mode),1'):]

        self.assertEqual(tables()['MemBoss'][garden], '20668')
        self.assertLess(spawn.index("setunitdata 'boss_id, UMOB_KILLEVENT, 1;"), spawn.index('"::OnSlave"'))

    def test_freyja_should_run_the_kill_hooks_when_she_spawns_in_the_villa(self):
        script = (ROOT / 'npc/re/instances/VillaofDeception.txt').read_text(encoding='utf-8')
        villa = tables()['MemName$'].index('Villa of Deception')

        self.assertIn(f"'freyja_id = {tables()['MemBoss'][villa]};", script)
        self.assertIn("setunitdata 'freyja_gid, UMOB_KILLEVENT, 1;", script)

    def test_schulangs_storm_should_reach_the_whole_hall_when_every_lane_is_struck(self):
        script = (ROOT / 'npc/re/instances/VillaofDeception.txt').read_text(encoding='utf-8')
        storm = script[script.index('.@spared = rand(5);'):script.index('sleep 400;')]
        rows = [int(y) for y in re.search(r'setarray \.@row, ([\d, ]+);', storm)[1].split(',')]
        lanes, west, apart = map(int, re.search(r'\.@lane < (\d+);.*, (\d+) \+ (\d+) \* \.@lane,', storm,
            re.S).groups())
        width, _, cells = module('maps', 'deploy/maps.py').read_cache(ROOT / 'db/map_cache.dat')['1@advs']
        cells = zlib.decompress(cells)
        hall = {(x, y) for x in range(105, 145) for y in range(269, 310) if cells[y * width + x] != 1}

        def open_between(start, end):
            """path_search_long in src/map/path.cpp: whether no wall stands between two cells."""
            (x, y), (x1, y1) = sorted((start, end))
            dx, dy, wx, wy = x1 - x, y1 - y, 0, 0
            weight = max(dx, abs(dy))
            while (x, y) != (x1, y1):
                if (x, y) not in hall:
                    return False
                wx, wy = wx + dx, wy + dy
                if wx >= weight:
                    wx, x = wx - weight, x + 1
                if wy >= weight:
                    wy, y = wy - weight, y + 1
                elif wy < 0:
                    wy, y = wy + weight, y - 1
            return True

        # The server puts no storm on a wall cell. The others reach 2 cells each way, but not past a wall.
        struck = {(x + dx, y + dy) for x in range(west, west + apart * lanes, apart) for y in rows if (x, y) in hall
                  for dx in range(-2, 3) for dy in range(-2, 3) if open_between((x, y), (x + dx, y + dy))}

        self.assertEqual(len(rows), int(re.search(r'\.@i < (\d+);', storm)[1]))
        self.assertGreater(len(hall), 700)
        self.assertEqual(hall - struck, set())

    def test_last_bosses_should_have_no_earthquake_when_they_fight_in_the_forges_heart(self):
        rows = (ROOT / 'db/import/mob_skill_db.txt').read_text(encoding='utf-8').splitlines()
        for name, boss in (('Gran Papilia', '20668,'), ('Twisted God Freyja', '21317,')):
            with self.subTest(name):
                own = [row for row in rows if row.startswith(boss)]

                self.assertEqual(own[0].split(',')[1], 'clear')
                self.assertGreater(len(own), 5)
                self.assertNotIn('NPC_EARTHQUAKE', ''.join(own))

    def test_villa_should_give_none_of_its_official_map_drops_when_a_monster_falls(self):
        official, ours = ({(entry['Monster'], drop['Index']): drop['Rate'] for entry in next(
            area for area in yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body']
            if area['Map'] == '1@advs')['SpecificDrops'] for drop in entry['Drops']}
            for path in ('db/re/map_drops.yml', 'db/import/map_drops.yml'))
        normal = {key for key in official if not key[0].endswith('_L')}

        self.assertGreater(len(normal), 40)
        self.assertEqual({key for key in normal if ours.get(key) != 0}, set())

    def test_gran_papilias_butterflies_should_burn_in_the_lights_when_they_reach_their_own(self):
        script = (ROOT / 'npc/re/instances/WaterGarden.txt').read_text(encoding='utf-8')
        fold = script[script.index('S_Fold:'):script.index('S_Wait:')]
        spawned = dict(re.findall(r'"(Red|Blue) Papilla", (\d+), 1', fold))
        burned = {color.capitalize(): str(int(base) + 1) for color, base in re.findall(
            r"\t#(red|blue)1ghg\t.*?\((\d+)\+'mode\)", script, re.S)}

        self.assertEqual(spawned, burned)
        self.assertEqual(len(spawned), 2)

    def test_the_mothlight_should_be_the_monster_attacks_pass_over_when_the_brooch_leaves_one(self):
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        light = re.search(r'- Id: (\d+)\s+AegisName: MOTHLIGHT\n', mobs)[1]

        self.assertIn(f'MOBID_MOTHLIGHT = {light},', (ROOT / 'src/map/mob.hpp').read_text(encoding='utf-8'))
        self.assertIn(f'summon("Mothlight", {light},', (ROOT / 'npc/custom/uniques.txt').read_text(encoding='utf-8'))

    def test_forges_heart_instances_should_pay_a_trade_when_the_area_has_no_rich_spot_for_it(self):
        table = tables()
        trades = items_build.bodies('trades.txt')['Trades']
        rich = dict(zip(items_build.array(trades, '$@RichMap$'), items_build.array(trades, '$@RichTrade'), strict=True))
        without = {'0'} | {str(rich[name]) for name in ('a5_works', 'a5_beds', 'a5_heart')}

        for name in ('Water Garden Hard', 'Villa of Deception'):
            self.assertNotIn(table['MemTrade'][table['MemName$'].index(name)], without, name)
        self.assertIn("callfunc \"F_MemTradePay\", $@MemTrade[.@i];", SCRIPT.read_text(encoding='utf-8'))

    def test_gates_should_each_be_a_real_quest_when_an_instance_waits_for_one(self):
        quests = {entry['Id'] for entry in yaml.safe_load((ROOT / 'db/import/quest_db.yml').read_text(
            encoding='utf-8'))['Body']}

        gates = [int(quest) for quest in tables()['MemQuest'] if quest != '0']
        self.assertTrue(gates)
        self.assertLessEqual(set(gates), quests)


class ClearTests(unittest.TestCase):
    def test_clears_should_list_each_kinds_seconds_when_given_a_dump(self):
        dump = ("INSERT INTO `npclog` VALUES (1,'2026-12-18',1,2,'A','map','Run cleared: V2Mines F_VenKill, 2 inside at "
                "the start, top level 120, 371 s'),(2,'2026-12-18',1,2,'A','map','Run cleared: Mem4 F_MemClear, 1 "
                "inside at the end, 870 s'),(3,'2026-12-18',1,2,'A','map','Relic trade: 1 Doll for 5 Shard Dust'),"
                "(4,'2026-12-19',1,2,'A','map','Run cleared: Mem4 F_MemClear, 1 inside at the end, 600 s');")

        self.assertEqual(clears.clears(dump), {'Mem4': [870, 600], 'V2Mines': [371]})


if __name__ == '__main__':
    unittest.main()
