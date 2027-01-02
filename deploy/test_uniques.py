"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import math
import re
import sys
import unittest
from pathlib import Path

import yaml

UNIQUES = Path(__file__).resolve().parent / 'uniques'
sys.path.insert(0, str(UNIQUES))
_spec = importlib.util.spec_from_file_location('uniques_build', UNIQUES / 'build.py')
uniques = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uniques)
TIER4 = uniques.tiers()[0][4]  # the lowest monster level of Tier 4
TRANSLATION = UNIQUES.parent / 'generated' / 'translation'


class FloorsTests(unittest.TestCase):
    def setUp(self):
        # No lower-tier items to lift the floors, so the tables apply.
        uniques._lift = {}

    def tearDown(self):
        uniques._lift = None

    def test_floors_should_raise_attack_and_weapon_level_when_given_weapon_under_tier_floor(self):
        bow = {'Type': 'Weapon', 'SubType': 'Bow', 'WeaponLevel': 2, 'Attack': 60}

        self.assertEqual(uniques.floors(bow, TIER4), {'WeaponLevel': 4, 'Attack': uniques.ATTACK_FLOOR['Bow'][3]})

    def test_floors_should_return_nothing_when_given_weapon_at_or_above_floor(self):
        bow = {'Type': 'Weapon', 'SubType': 'Bow', 'WeaponLevel': 4, 'Attack': uniques.ATTACK_FLOOR['Bow'][3]}

        self.assertEqual(uniques.floors(bow, TIER4), {})

    def test_floors_should_use_head_floor_when_given_multi_slot_headgear(self):
        mask = {'Type': 'Armor', 'Locations': {'Head_Mid': True, 'Head_Low': True}, 'Defense': 0}

        self.assertEqual(uniques.floors(mask, TIER4), {'Defense': uniques.DEFENSE_FLOOR['Head'][3]})

    def test_floors_should_return_nothing_when_given_accessory(self):
        ring = {'Type': 'Armor', 'Locations': {'Both_Accessory': True}}

        self.assertEqual(uniques.floors(ring, TIER4), {})


class LiftedTests(unittest.TestCase):
    SPEAR = ('Attack', '2hSpear')

    def test_lifted_should_raise_higher_tiers_to_strongest_lower_item_when_given_strong_lower_tier_item(self):
        lift = uniques.lifted([(2, self.SPEAR, 185), (4, self.SPEAR, 170)])
        self.assertEqual((lift[self.SPEAR, 2], lift[self.SPEAR, 4]), (uniques.table_floor(self.SPEAR, 2), 185))

    def test_lifted_should_keep_table_floor_when_given_lower_tier_items_under_it(self):
        lift = uniques.lifted([(1, self.SPEAR, 10), (3, self.SPEAR, 10)])
        self.assertEqual(lift[self.SPEAR, 3], uniques.table_floor(self.SPEAR, 3))

    def test_lifted_should_ignore_other_types_when_given_strong_item_of_another_type(self):
        lift = uniques.lifted([(1, ('Attack', 'Dagger'), 999), (4, self.SPEAR, 170)])
        self.assertEqual(lift[self.SPEAR, 4], uniques.table_floor(self.SPEAR, 4))


class StatLinesTests(unittest.TestCase):
    def test_stat_lines_should_insert_missing_stat_before_weight_when_called(self):
        lines = ['Class:^777777 Bow^000000', 'Attack:^CC0000 60^000000', 'Weight:^009900 50^000000']

        self.assertEqual(uniques.stat_lines(lines, {'Attack': 145, 'WeaponLevel': 4}),
                         ['Class:^777777 Bow^000000', 'Attack:^CC0000 145^000000', 'Weapon Level:^009900 4^000000',
                          'Weight:^009900 50^000000'])

    def test_stat_lines_should_append_stat_when_given_lines_without_weight(self):
        self.assertEqual(uniques.stat_lines(['Class:^777777 Bow^000000'], {'WeaponLevel': 4}),
                         ['Class:^777777 Bow^000000', 'Weapon Level:^009900 4^000000'])


class TierBonusTests(unittest.TestCase):
    BOW = {'Type': 'Weapon', 'SubType': 'Bow'}

    def test_tier_bonus_should_make_up_shortfall_in_atk_when_given_weapon_under_floor(self):
        floor = uniques.BONUS_FLOOR['weapon'][3]

        self.assertEqual(uniques.tier_bonus(self.BOW, TIER4, 'bonus bAtkRate,2;', []),
                         ('bAtkRate', math.ceil((floor - 10) / 5)))

    def test_tier_bonus_should_use_matk_when_given_staff(self):
        staff = {'Type': 'Weapon', 'SubType': 'Staff'}

        self.assertEqual(uniques.tier_bonus(staff, TIER4, '', [])[0], 'bMatkRate')

    def test_tier_bonus_should_use_all_stats_when_given_accessory(self):
        ring = {'Type': 'Armor', 'Locations': {'Both_Accessory': True}}

        self.assertEqual(uniques.tier_bonus(ring, TIER4, '', [])[0], 'bAllStats')

    def test_tier_bonus_should_count_roll_midpoints_when_given_rolls(self):
        # Option 17 is ATK +value: a 200~300 roll scores its midpoint, 250, which clears every floor.
        self.assertIsNone(uniques.tier_bonus(self.BOW, TIER4, '', [(17, 200, 300)]))

    def test_tier_bonus_should_return_none_when_given_tier_1_unique(self):
        self.assertIsNone(uniques.tier_bonus(self.BOW, 1, '', []))

    def test_tier_bonus_should_use_matk_when_given_weapon_with_magic_bonuses(self):
        self.assertEqual(uniques.tier_bonus(self.BOW, TIER4, 'bonus bCastrate,-5;', [])[0], 'bMatkRate')


class OwnPowerTests(unittest.TestCase):
    def test_own_lines_should_leave_out_base_script_when_given_spec_unique(self):
        unique = next(u for u in uniques.UNIQUES if uniques.equip_db()[u.base].get('Script'))
        base = uniques.equip_db()[unique.base]

        self.assertEqual(uniques.script_lines(unique, base),
                         [line for line in base['Script'].splitlines() if line.strip()] + uniques.own_lines(unique))

    def test_own_lines_should_score_each_effect_once_when_given_effects_set_off_by_several_skills(self):
        unique = next(u for u in uniques.UNIQUES if u.id == 61164)  # Spiritbinder's Rod: two effects of three skills

        power = uniques.bonus_power('\n'.join(uniques.own_lines(unique)), [])

        self.assertEqual(power, 2 * uniques._power['DEFAULT_MECHANIC'])

    def test_hand_written_own_should_drop_staff_matk_when_given_staff(self):
        script = 'bonus bInt,3;\n%s\nbonus bDex,1;' % uniques.STAFF_MATK

        self.assertEqual(uniques.hand_written_own({'SubType': 'Staff'}, script), 'bonus bInt,3;\nbonus bDex,1;')

    def test_hand_written_own_should_keep_matk_when_given_other_weapon(self):
        script = 'bonus bInt,3;\n%s' % uniques.STAFF_MATK

        self.assertEqual(uniques.hand_written_own({'SubType': 'Dagger'}, script), script)


class WithTierBonusTests(unittest.TestCase):
    BOW = {'Id': 61999, 'Type': 'Weapon', 'SubType': 'Bow'}
    ENTRY = '  - Id: 61999\n    Name: Test Bow\n    Script: |\n      bonus bDex,1;\n'

    def test_with_tier_bonus_should_append_line_to_script_when_given_unique_under_floor(self):
        entry, bonus = uniques.with_tier_bonus(self.ENTRY, self.BOW, TIER4, [])

        self.assertEqual(entry, self.ENTRY + '      %s\n' % uniques.tier_bonus_script(bonus))

    def test_with_tier_bonus_should_replace_old_line_when_given_entry_built_before(self):
        once, _ = uniques.with_tier_bonus(self.ENTRY, self.BOW, TIER4, [])

        self.assertEqual(uniques.with_tier_bonus(once, self.BOW, TIER4, [])[0], once)

    def test_with_tier_bonus_should_add_script_before_on_equip_when_given_entry_without_script(self):
        entry = '  - Id: 61999\n    Name: Test Bow\n    EquipScript: |\n      end;\n'

        built, bonus = uniques.with_tier_bonus(entry, self.BOW, TIER4, [])

        self.assertEqual(built, '  - Id: 61999\n    Name: Test Bow\n    Script: |\n      %s\n    EquipScript: |\n'
                         '      end;\n' % uniques.tier_bonus_script(bonus))

    def test_with_tier_bonus_should_drop_old_line_when_given_set_piece(self):
        piece = {**self.BOW, 'Id': 62999}
        entry = self.ENTRY + '      bonus bAtkRate,5;%s\n' % uniques.TIER_BONUS_MARK

        self.assertEqual(uniques.with_tier_bonus(entry, piece, TIER4, []), (self.ENTRY, None))


def built_uniques():
    """(name, item, level, script, rolls) for each spec unique and each hand-written weapon or armor unique."""
    equip, rolls = uniques.equip_db(), uniques.hand_written_rolls()
    checks = []
    for u in uniques.UNIQUES:
        script = '\n'.join(uniques.own_lines(u))
        checks.append((u.name, {**equip[u.base], **u.stats, 'Id': u.id}, u.level, script, u.rolls))
    levels = uniques.hand_written_levels()
    db = uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']
    for item in db:
        if item['Id'] in levels and item['Id'] < 62000 and item['Type'] in ('Weapon', 'Armor'):
            script = '\n'.join(line for line in (item.get('Script') or '').splitlines()
                               if not line.endswith(uniques.TIER_BONUS_MARK))
            script = uniques.hand_written_own(item, script)
            checks.append((item['Name'], item, levels[item['Id']], script, rolls.get(item['Id'], [])))
    return checks


def shipped_tier_bonuses():
    """The tier bonus line in each item's built script, by item id."""
    db = uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']
    return {item['Id']: line for item in db for line in (item.get('Script') or '').splitlines()
            if line.endswith(uniques.TIER_BONUS_MARK)}


def family_ranges():
    """Each random option id's drop ranges from bonuses.txt: [T1 low, T1 high, ..., T4 low, T4 high]."""
    text = (Path(__file__).resolve().parent.parent / 'npc' / 'custom' / 'bonuses.txt').read_text(encoding='utf-8')
    ranges = {}
    for m in re.finditer(r'callsub S_Family, "([\d ]+)", "[\d ]+", "([\d ]+)"', text):
        for option in m[1].split():
            ranges[int(option)] = list(map(int, m[2].split()))
    return ranges


class TierCeilingTests(unittest.TestCase):
    def test_uniques_should_stay_under_tier_ceiling_when_built(self):
        too_strong = []
        for name, item, level, script, item_rolls in built_uniques():
            ceiling = uniques.bonus_ceiling(item, level)
            power = uniques.bonus_power(script, item_rolls, item['Id'])
            if power > ceiling:
                too_strong.append('%s: %d over %d' % (name, power, ceiling))

        self.assertEqual(too_strong, [], 'move these up a tier')

    def test_uniques_should_cover_family_tier_range_when_under_ceiling(self):
        ranges = family_ranges()
        short = []
        for name, item, level, script, item_rolls in built_uniques():
            t = uniques.tier(level)
            full = [(o, max(lo, ranges[o][2 * t - 2]), max(hi, ranges[o][2 * t - 1])) if o in ranges else (o, lo, hi)
                    for o, lo, hi in item_rolls]
            ceiling = uniques.bonus_ceiling(item, level)
            power = uniques.bonus_power(script, full, item['Id'])
            if full != list(item_rolls) and power <= ceiling:
                short.append('%s: %s, could be %s' % (name, item_rolls, full))

        self.assertEqual(short, [], 'raise these rolls to their tier\'s drop range')

    def test_uniques_should_reach_tier_floor_when_built(self):
        shipped, short = shipped_tier_bonuses(), []
        for name, item, level, script, item_rolls in built_uniques():
            floor = uniques.BONUS_FLOOR[uniques.slot_kind(item)][uniques.tier(level) - 1]
            power = uniques.bonus_power(script + '\n' + shipped.get(item['Id'], ''), item_rolls, item['Id'])
            if power < floor:
                short.append('%s: %d under %d' % (name, power, floor))

        self.assertEqual(short, [])


class EffectTests(unittest.TestCase):
    # Lines that only raise a number, as any rolled bonus does.
    PLAIN = re.compile(
        r'bonus2? b(Str|Agi|Vit|Int|Dex|Luk|AllStats|(Max)?[HS]P(rate|recovRate)?|(Base)?Atk(Rate)?|Matk(Rate)?|Def2?|'
        r'Mdef2?|Hit(Rate)?|Flee2?(Rate)?|Critical|CritAtkRate|Aspd(Rate)?|(Long|Short)AtkRate|Speed(Add)?Rate|'
        r'(Magic)?(Add|Sub)(Race|Ele|Size|Class)|MagicAtkEle|(Long|Near|Magic)AtkDef|(Variable)?Castrate|Delayrate|'
        r'HealPower2?|AddMaxWeight|UseSPrate|PerfectHit(Add)?Rate|SkillAtk|Weapon(Atk|DamageRate)|ResEff|'
        r'IgnoreM?[Dd]ef(Race|Class)(Rate)?)\b', re.I)
    # The effect is in loot.txt, or the number grows with the account or trades off against a drawback.
    EXCEPTIONS = {61002: 'elites drop more', 61028: 'grows with base level', 61088: 'trades away Max HP',
                  61095: 'cuts through boss DEF but takes more damage', 61194: 'grows with Legacy',
                  61629: 'whispers where a boss is, and helps against it (into_the_sun.txt)',
                  61656: 'no Mandrake Shrieker calls others to its wearer (strangler.txt)',
                  61664: 'keeps the holes of Rootborers open for longer (rootdeep.txt)',
                  61674: 'sinks half as fast in the mud (sinkmire.txt)',
                  61685: 'finds words more often (archive.txt)',
                  61687: "isn't pulled by hooks and songs (wreckers_coast.txt)",
                  61691: "takes the edge off the Cove's blasts (cove.txt)",
                  61694: "saves a hold's goods once a day (shipgraveyard.txt)",
                  61695: "Hounds, Lookouts, Abbesses and Witches can't call others after you (F_CallHelp in area_tools.txt)",
                  61698: "isn't slowed by water (F_WaterSlow in area_tools.txt)",
                  61810: "isn't caught by nooses (act4_blows.txt)",
                  61799: "counts for every set (QUILT_COUNTS in uniques/build.py)",
                  61697: "Clear Notes last twice as long (S_Notes in drowned_temple.txt)",
                  61676: 'keeps the webs from slowing you (webwood.txt)'}

    def test_uniques_should_do_more_than_raise_numbers_when_built(self):
        events = re.sub(r'(?m)^\t\.(Rolls\$|Marks)\[.*\n', '',
                        uniques.UNIQUES_NPC.read_text(encoding='utf-8'))
        plain = []
        for name, item, _, script, _ in built_uniques():
            lines = [line.strip() for line in re.split(r'[;\n]', re.sub(r'//.*', '', script)) if line.strip()]
            if all(self.PLAIN.match(line) for line in lines) and not re.search(r'\b%d\b' % item['Id'], events):
                plain.append(item['Id'])

        self.assertEqual(sorted(plain), sorted(self.EXCEPTIONS))

    def test_client_text_should_match_the_spec_when_built(self):
        client = uniques.ITEM_INFO.read_text(encoding='latin-1')
        old = []
        for u in uniques.UNIQUES:
            entry = client[client.index('\n\t[%d] = {' % u.id):].split('\n\t}', 1)[0]
            old += ['%s: %s' % (u.name, text) for text in [text for text, _ in u.effects if text] + [u.step or '']
                    if text not in entry]
        self.assertEqual([], old, 'run deploy/uniques/build.py')

    def test_kill_effects_should_leave_the_killed_monsters_data_alone_when_they_look_at_others(self):
        # Every unique's kill effect runs in one event, and the later ones read what it learned of the kill (.@unit).
        script = uniques.UNIQUES_NPC.read_text(encoding='utf-8')
        event = script[script.index('\nOnNPCKillEvent:'):]
        event = event[:event.index('\n\tend;')]

        self.assertEqual(event.count('.@unit;'), 1)

    def test_uniques_should_pay_zeny_by_the_level_cast_when_they_pay_for_skills(self):
        # A skill can be cast below its learned level, for less zeny.
        for u in uniques.UNIQUES:
            if 'autobonus3' in '\n'.join(uniques.own_lines(u)) and 'Zeny +=' in u.event:
                with self.subTest(u.name):
                    self.assertIn('@skilllevel', u.event)
                    self.assertNotIn('getskilllv', u.event)

    def test_order_refused_should_refuse_every_hold_when_monsters_can_cast_it(self):
        def body(path):
            return yaml.load((uniques.ROOT / path).read_text(encoding='utf-8'), Loader=yaml.CSafeLoader).get('Body') or []

        holds = {row['Status'].upper() for row in body('db/re/status.yml') if (row.get('States') or {}).get('NoMove')}
        statuses = {str(row['Id']): row['Status'].upper() for row in body('db/re/skill_db.yml') if row.get('Status')}
        source = (uniques.ROOT / 'src/map/status.cpp').read_text(encoding='utf-8')
        refused = set(re.findall(r'case SC_(\w+):', source[source.index('static bool status_holds('):].split('\n}')[0]))
        cast = set()
        for path in ('db/re/mob_skill_db.txt', 'db/import/mob_skill_db.txt'):
            for line in (uniques.ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines():
                if line and not line.startswith('//'):
                    cast.add(statuses.get(line.split(',')[3]))

        self.assertIn('SPIDERWEB', cast)
        # Auto Counter holds only whoever casts it.
        self.assertEqual((cast & holds) - refused - {'AUTOCOUNTER'}, set())

    def test_order_refused_should_leave_a_skills_hold_on_its_own_caster_alone_when_the_skill_needs_it(self):
        found = 0
        for path in (uniques.ROOT / 'src/map').rglob('*.cpp'):
            for call in re.findall(r'\w+\(\s*src,\s*src,\s*SC_(?:STOP|ANKLE)\b[^;]*;', path.read_text(encoding='utf-8')):
                found += 1
                with self.subTest(path.name):
                    self.assertIn('SCSTART_NOAVOID', call)

        self.assertEqual(found, 2)


class ThirdClassUniqueTests(unittest.TestCase):
    # Each third class's group in TARGETS, with the job its gear names (item_db has no third classes of its own).
    CLASSES = {'Rune_Knight': 'Knight', 'Royal_Guard': 'Crusader', 'Warlock': 'Wizard', 'Sorcerer': 'Sage',
               'Ranger': 'Hunter', 'Minstrel_and_Wanderer': 'BardDancer', 'Archbishop': 'Priest', 'Sura': 'Monk',
               'Mechanic': 'Blacksmith', 'Genetic': 'Alchemist', 'Guillotine_Cross': 'Assassin',
               'Shadow_Chaser': 'Rogue', 'Kagerou_and_Oboro': 'KagerouOboro', 'Rebellion': 'Rebellion',
               'Star_Emperor': 'StarGladiator', 'Soul_Reaper': 'SoulLinker',
               'Super_Novice': 'SuperNovice', 'Summoner': 'Summoner'}
    # The same for the fourth classes.
    FOURTH_CLASSES = {'Dragon_Knight': 'Knight', 'Imperial_Guard': 'Crusader', 'Arch_Mage': 'Wizard',
                      'Elemental_Master': 'Sage', 'Windhawk': 'Hunter', 'Troubadour_and_Trouvere': 'BardDancer',
                      'Cardinal': 'Priest', 'Inquisitor': 'Monk', 'Meister': 'Blacksmith', 'Biolo': 'Alchemist',
                      'Shadow_Cross': 'Assassin', 'Abyss_Chaser': 'Rogue', 'Shinkiro_and_Shiranui': 'KagerouOboro',
                      'Night_Watch': 'Rebellion', 'Sky_Emperor': 'StarGladiator', 'Soul_Ascetic': 'SoulLinker',
                      'Hyper_Novice': 'SuperNovice', 'Spirit_Handler': 'Spirit_Handler'}

    def test_uniques_should_give_each_third_class_three_to_buy_when_built(self):
        db = {item['Id']: item for item in uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']}
        sold = dict(re.findall(r'- Item: (\w+)\n        Price: (\d+)', uniques.CASH.read_text(encoding='utf-8')))
        for group, job in self.CLASSES.items():
            with self.subTest(group):
                own = [u for u in uniques.UNIQUES if uniques.tier(u.level) >= 5
                       and set(u.skills) & set(uniques.TARGETS[group])]
                wearable = [u for u in own if {'All', job} & {name for name, on in
                                                              db[u.id].get('Jobs', {'All': True}).items() if on}]
                prices = [sold.get(uniques.aegis(u.name)) for u in wearable]
                expected = [{5: '525', 6: '600', 7: '675'}[uniques.tier(u.level)] for u in wearable]

                self.assertEqual({skill for u in wearable for skill in u.skills} & set(uniques.TARGETS[group]),
                                 set(uniques.TARGETS[group]))
                self.assertGreaterEqual(len(prices), 3)
                self.assertEqual(prices, expected)

    def test_uniques_should_give_each_fourth_class_its_own_to_buy_when_built(self):
        db = {item['Id']: item for item in uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']}
        sold = dict(re.findall(r'- Item: (\w+)\n        Price: (\d+)', uniques.CASH.read_text(encoding='utf-8')))
        for group, job in self.FOURTH_CLASSES.items():
            with self.subTest(group):
                own = [u for u in uniques.UNIQUES if uniques.tier(u.level) == 7
                       and set(u.skills) & set(uniques.TARGETS[group])]

                self.assertEqual({skill for u in own for skill in u.skills} & set(uniques.TARGETS[group]),
                                 set(uniques.TARGETS[group]))
                self.assertEqual({sold.get(uniques.aegis(u.name)) for u in own}, {'675'})
                self.assertEqual({job for u in own if job not in db[u.id]['Jobs']}, set())

    def test_jobs_text_should_name_fourth_classes_when_a_unique_needs_level_200(self):
        limits = {'Jobs': {'KagerouOboro': True}}

        self.assertTrue(uniques.jobs_text(limits, 200).endswith('Shinkiro and Shiranui^000000'))
        self.assertTrue(uniques.jobs_text(limits, 170).endswith('Kagerou and Oboro^000000'))

    def test_endgame_uniques_should_belong_to_a_class_when_built_around_a_skill(self):
        skills = {skill for group in {**self.CLASSES, **self.FOURTH_CLASSES} for skill in uniques.TARGETS[group]}

        self.assertEqual([u.name for u in uniques.UNIQUES if uniques.tier(u.level) >= 5 and u.skills
                          and not u.exclusive and not set(u.skills) & skills], [])

    def test_endgame_uniques_should_leave_out_skills_that_only_work_in_pvp_when_built(self):
        nocast = (uniques.ROOT / 'db/re/skill_nocast_db.txt').read_text(encoding='utf-8')
        banned = {skill for maps, skill in re.findall(r'^\d+,(\d+)\s*//(\w+)', nocast, re.M) if int(maps) & 1}

        self.assertIn('TR_ROKI_CAPRICCIO', banned)
        self.assertEqual({u.name: set(u.skills) & banned for u in uniques.UNIQUES
                          if uniques.tier(u.level) >= 5 and set(u.skills) & banned}, {})

    def test_endgame_uniques_should_drop_from_a_monster_when_sold_for_marks(self):
        sold = re.findall(r'- Item: (\w+)', uniques.CASH.read_text(encoding='utf-8'))
        carried = re.findall(r'- Item: (\w+)', (uniques.ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))

        self.assertEqual([u.name for u in uniques.UNIQUES if uniques.tier(u.level) >= 5
                          and uniques.aegis(u.name) in set(sold) - set(carried)], [])

    def test_story_quests_should_offer_each_job_three_uniques_when_one_can_be_chosen(self):
        loot = uniques.LOOT.read_text(encoding='utf-8')
        pairs = uniques.drop_pairs(loot, 'Uniques', 'UniqueMinLevel')
        bosses = {int(n) for n in re.findall(r'\.Exclusive\[(\d+)\] = 1;', loot)}
        items = {item['Id']: item for item in yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']}
        scripts = ''.join(path.read_text(encoding='utf-8') for path in uniques.LOOT.parent.glob('*.txt'))
        choices = re.findall(r'"F_QuestChoice", (\d+), (\d+), (\d+)\)', scripts)
        self.assertGreater(len(choices), 7)
        self.assertIn('callfunc("F_QuestPool", getarg(1), getarg(2), false, .@pool, true);', scripts)
        self.assertEqual({quest for quest, lowest, _ in choices if int(lowest) <= 99}, {quest for quest, *_ in choices})
        for quest, lowest, highest in choices:
            offered = [items[i] for i, level in pairs
                       if int(lowest) <= level <= int(highest) and i not in bosses]
            for job in uniques.audit.JOBS:
                if int(lowest) > 99 and job in ('Swordman', 'Mage', 'Archer', 'Acolyte', 'Merchant', 'Thief', 'Taekwon',
                                                'Gunslinger', 'Ninja'):    # none of them gets past level 99
                    continue
                with self.subTest(quest=quest, job=job):
                    self.assertGreaterEqual(sum(job in uniques.audit.wearers(item) for item in offered), 3)

    def test_act_uniques_should_be_exclusive_when_a_monster_carries_them(self):
        carried = set(re.findall(r'- Item: (\w+)', (uniques.ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')))

        self.assertEqual([u.name for u in uniques.UNIQUES if uniques.tier(u.level) < 5 and not u.exclusive
                          and uniques.aegis(u.name) in carried], [])

    def test_tier_rolls_should_go_up_where_each_wave_starts_when_a_tier_has_several(self):
        loot = uniques.LOOT.read_text(encoding='utf-8')
        later = [[int(level) for level in re.search(rf'setarray \.{name}, ([\d, ]+);', loot)[1].split(',')]
                 for name in ('ChaseSecond', 'ChaseThird')]
        for tier in (6, 7):
            with self.subTest(tier):
                waves = sorted({u.level for u in uniques.UNIQUES
                                if uniques.tier(u.level) == tier and u.skills and not u.exclusive})

                self.assertEqual([wave[tier] for wave in later if wave[tier]], waves[1:])

    def test_vacancy_uniques_should_each_have_an_ordinary_carrier_of_their_own_when_built(self):
        mobs = yaml.safe_load((uniques.ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        names = {uniques.aegis(u.name) for u in uniques.UNIQUES if 61774 <= u.id <= 61793}
        carriers = [(drop['Item'], mob) for mob in mobs for drop in mob.get('Drops', []) if drop['Item'] in names]

        self.assertEqual(sorted(name for name, _ in carriers), sorted(names))
        self.assertEqual(len({mob['Id'] for _, mob in carriers}), 20)
        self.assertEqual([mob['Name'] for _, mob in carriers if mob['Level'] < 235 or mob.get('Class') == 'Boss'], [])

    def test_endgame_uniques_should_have_a_step_and_no_rolls_when_built(self):
        endgame = [u for u in uniques.UNIQUES if uniques.tier(u.level) >= 5]

        self.assertEqual([u.name for u in endgame if u.rolls or not u.step], [])

    def test_endgame_uniques_should_stay_within_the_skill_cap_when_refined_to_15(self):
        rows = yaml.safe_load((uniques.ROOT / 'db/layer_caps.yml').read_text(encoding='utf-8'))['Body']
        for u in uniques.UNIQUES:
            if uniques.tier(u.level) < 5:
                continue
            totals = {}
            for skill, value in re.findall(r'bonus2 bSkillAtk,"(\w+)",(\d+);', '\n'.join(uniques.own_lines(u))):
                totals[skill] = totals.get(skill, 0) + int(value)
            cap = max((row for row in rows if row['Level'] <= u.level), key=lambda row: row['Level'])['Skill']
            for skill, value in totals.items():
                with self.subTest(u.name, skill=skill):
                    # A +15 unique's own bonuses are 2.25 times its base ones (pc_refine_scale).
                    self.assertLessEqual(value * 2.25, cap)

    def test_timed_bonuses_should_grow_with_the_unique_when_a_script_gives_them(self):
        # The set bonuses grow with the ranks of all of their pieces, as they do in the pieces' scripts.
        script = uniques.UNIQUES_NPC.read_text(encoding='utf-8')
        timed = list(re.finditer(r'bonus_script "\{ (.*)', script))
        self.assertGreater(len(timed), 60)
        for bonus in timed:
            giver = int(re.findall(r'(?:isequipped\(|case )(6\d{4})', script[:bonus.start()])[-1])
            if '.@banner' in script[bonus.start() - 400:bonus.start()]:
                giver = 61077  # the Warlord's Ring's aura, which runs under .@banner
            with self.subTest(giver, bonus=bonus[1]):
                if 62000 <= giver < 63000:
                    grows = re.match(r'" \+ callfunc\("F_SetGrows", (\d+), (\d+)\) \+ ', bonus[1])
                    first, last = map(int, grows.groups())
                    self.assertTrue(first <= giver <= last)
                else:
                    self.assertRegex(bonus[1], rf'^(" \+ callfunc\("F_Grows", {giver}\)|norefinescale;)')

    def test_autobonus_should_take_the_new_scale_when_its_worn_item_gains_a_rank_or_a_step(self):
        # Neither takes the item off, so the bonus is still there when its item's script runs again.
        source = (uniques.ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
        there = source[source.index('\nbool pc_addautobonus('):]
        self.assertIn('autobonus->refine_scale = current_refine_scale;', there[:there.index('return false;')])

    def test_growing_should_leave_a_bonus_alone_when_it_starts_with_norefinescale(self):
        self.assertEqual(uniques.growing('bonus_script "{ bonus bFlee,20; }", 5;', '"F_Grows", 61574'),
                         'bonus_script "{ " + callfunc("F_Grows", 61574) + "bonus bFlee,20; }", 5;')
        self.assertEqual(uniques.growing('bonus_script "{ " + .@arm$ + " }", 5;', '"F_Grows", 61608'),
                         'bonus_script "{ " + callfunc("F_Grows", 61608) + .@arm$ + " }", 5;')
        kept = 'bonus_script "{ norefinescale; bonus bFlee2,20; }", 3;'
        self.assertEqual(uniques.growing(kept, '"F_Grows", 61542'), kept)

    def test_healing_uniques_should_not_use_a_timed_bonus_when_every_hit_taken_triggers_them(self):
        # Every trigger works the wearer's bonuses out again, and each time starts a bRegenPercentHP's interval over.
        for u in uniques.UNIQUES:
            if any('autobonus2 "{}",1000,1,' in line for _, line in u.effects if line):
                with self.subTest(u.name):
                    self.assertNotIn('bRegenPercent', u.event)

    def test_repeating_uniques_should_wait_for_their_echo_when_they_start_it_with_a_timer(self):
        # Starting an echo's timer again puts it off, so a fast attacker would never get it.
        for u in uniques.UNIQUES:
            if '++@n%d' % u.id in u.event and 'deltimer' in u.event:
                with self.subTest(u.name):
                    self.assertRegex(u.event, r'gettimetick\(\d\) >= @\w+')

    def test_boss_uniques_of_the_unmade_should_fit_every_fourth_class_when_built(self):
        db = {item['Id']: item for item in uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']}
        for u in uniques.UNIQUES:
            if uniques.tier(u.level) == 7 and u.exclusive:
                with self.subTest(u.name):
                    self.assertNotIn(False, db[u.id].get('Jobs', {}).values())

    def test_endgame_uniques_should_count_casts_and_name_targets_when_triggered_by_skills(self):
        cases = dict(re.findall(r'^\tcase (\d+):(.*?)^\t\tbreak;', uniques.UNIQUES_NPC.read_text(encoding='utf-8'),
                                re.M | re.S))
        for u in uniques.UNIQUES:
            if u.step and 'autobonus3' in '\n'.join(uniques.own_lines(u)):
                with self.subTest(u.name):
                    self.assertIn('!@skillcast', cases[str(u.id)])
                    # Without a target, uniquecast needs one the wearer is attacking, and casters have none.
                    for cast in re.findall(r'uniquecast (".*?);', cases[str(u.id)], re.S):
                        self.assertRegex(cast, r', (@skilltarget|getcharid\(3\)|\.@\w+(\[\.@\w+\])?)$')

    def test_endgame_uniques_should_spare_the_target_only_when_they_strike_more_monsters(self):
        for u in uniques.UNIQUES:
            if u.step and 'F_UniqueAreaCast' in u.event:
                with self.subTest(u.name):
                    text = ' '.join(text for text, _ in u.effects if text)
                    self.assertEqual('@skilltarget' in u.event, ' more monster' in text)

    def test_marks_prices_should_match_cash_shop_when_built(self):
        marks = {int(i): cost for i, cost in re.findall(
            r'^\t\.Marks\[(\d+)\] = (\d+);', uniques.UNIQUES_NPC.read_text(encoding='utf-8'), re.M)}
        sold = dict(re.findall(r'- Item: (\w+)\n        Price: (\d+)', uniques.CASH.read_text(encoding='utf-8')))

        self.assertEqual(marks, {**{u.id: sold[uniques.aegis(u.name)] for u in uniques.UNIQUES
                                    if uniques.tier(u.level) >= 5 and uniques.aegis(u.name) in sold},
                                 **{p.id: sold[uniques.aegis(p.name)] for p in uniques.shadow_pieces()}})


class ProcFloorTests(unittest.TestCase):
    # Gambler's Brim's four 3% rolls are one 12% gamble with a penalty among them; the Apprentice's Regalia is a level-1
    # set, so its Soul Strike stays low.
    EXCEPTIONS = {61011, 62025, 62026, 62027}
    # Procs that come from base items' scripts, which every unique keeps as they are.
    BASE_PROCS = {'61169: Eff_Bleeding at 100', '61178: AL_INCAGI Lv 1 at 50', '61601: Eff_Bleeding at 100',
                  '61645: Eff_Bleeding at 100', '61752: Eff_Bleeding at 100', '61866: Eff_Bleeding at 100'}
    # Autospells on arrow attacks fire at half their rate (src/map/skill.cpp), so these weapons need twice the floor.
    ARROW_WEAPONS = {'Bow', 'Revolver', 'Rifle', 'Gatling', 'Shotgun', 'Grenade'}

    def test_uniques_should_meet_proc_floor_when_built(self):
        root = Path(__file__).resolve().parent.parent
        skill_db = (root / 'db' / 're' / 'skill_db.yml').read_text(encoding='utf-8')
        max_level = {name: int(level) for name, level in
                     re.findall(r'\n    Name: (\w+)\n(?:    .*\n)*?    MaxLevel: (\d+)', skill_db)}
        item_db = (root / 'db' / 'import' / 'item_db.yml').read_text(encoding='utf-8')
        low = []
        for entry in item_db.split('\n  - Id: ')[1:]:
            item_id = int(re.match(r'\d+', entry).group())
            if not 61000 <= item_id <= 62999 or item_id in self.EXCEPTIONS:
                continue
            sub_type = re.search(r'\n    SubType: (\w+)', entry)
            arrows = sub_type is not None and sub_type.group(1) in self.ARROW_WEAPONS
            # Only plain on-attack autospells are halved on arrow attacks; when-hit and on-skill ones aren't.
            autospells = re.findall(r'bAutoSpell(WhenHit|OnSkill,"\w+")?,"(\w+)",(\d+),(\d+)', entry)
            for kind, skill, level, rate in autospells:
                floor = 160 if arrows and not kind else 80
                if int(rate) < floor or int(level) < min(5, max_level[skill]):
                    low.append('%d: %s Lv %s at %s' % (item_id, skill, level, rate))
            low += ['%d: %s at %s' % (item_id, effect, rate)
                    for effect, rate in re.findall(r'bAddEff(?:WhenHit)?,(Eff_\w+),(\d+)', entry) if int(rate) < 800]
            low += ['%d: autobonus at %s' % (item_id, rate)
                    for rate in re.findall(r'autobonus[23]? "\{.*?\}",(\d+),', entry) if int(rate) < 80]
            low += ['%d: HP vanish at %s' % (item_id, rate)
                    for rate in re.findall(r'bHPVanishRate,(\d+),', entry) if int(rate) < 80]
        # Kill and skill effects cast through script commands with the level written out.
        events = (root / 'npc' / 'custom' / 'uniques.txt').read_text(encoding='utf-8')
        # A level that grows at +15, as in "2 + 3 * .@up", counts as the level it reaches.
        low += ['uniques.txt: %s Lv %s' % (skill, level) for skill, level, step in
                re.findall(r'(?:uniquecast(?:pos)? |"F_UniqueAreaCast", )"(\w+)", (\d+)\b(?: \+ (\d+) \*)?', events)
                if int(level) + int(step or 0) < min(5, max_level[skill])]

        self.assertEqual([proc for proc in low if proc not in self.BASE_PROCS], [], 'raise these procs to 8% and Lv 5')


class BrowserTests(unittest.TestCase):
    def test_write_browser_should_keep_super_novice_gear_apart_when_other_classes_share_its_skills(self):
        entries = {u['id']: u for u in json.loads(uniques.BROWSER.read_text(encoding='utf-8'))['uniques']}
        classes = {item: u['classes'] for item, u in entries.items()}
        knife, veilpiercer = 61560, 61046  # both for Back Stab

        self.assertEqual(classes[knife], ['Super Novice'])
        self.assertEqual(entries[knife]['wearers'], ['Super Novice'])
        self.assertEqual(classes[61717], ['Hyper Novice'])  # Cloak of Borrowed Pages
        self.assertEqual(classes[veilpiercer], ['Rogue', 'Super Novice'])


class LookTests(unittest.TestCase):
    GUNS = {'Revolver', 'Rifle', 'Gatling', 'Shotgun', 'Grenade'}

    def test_guns_should_look_like_their_own_kind_when_given_another_guns_look(self):
        equip = uniques.equip_db()
        kinds = [(u.id, equip[u.base].get('SubType'), equip[u.look].get('SubType')) for u in uniques.UNIQUES
                 if u.look in equip]

        self.assertEqual([k for k in kinds if self.GUNS & {k[1], k[2]} and k[1] != k[2]], [])


class FoxtailTests(unittest.TestCase):
    def test_gambler_should_sell_staves_only_summoners_hold_apart_when_given_the_loot(self):
        loot = re.sub(r'//[^\n]*', '', uniques.LOOT.read_text(encoding='utf-8'))
        bases = [int(n) for n in re.search(r'setarray \.Bases,(.*?);', loot, re.S)[1].split(',')]
        equip = uniques.equip_db()
        own = [item for item in [*bases, *(u.id for u in uniques.UNIQUES)]
               for base in [equip[{u.id: u.base for u in uniques.UNIQUES}.get(item, item)]]
               if base.get('SubType') == 'Staff' and 'Summoner' in base.get('Jobs', {})]
        marks = (uniques.ROOT / 'npc/custom/marks.txt').read_text(encoding='utf-8')

        self.assertEqual([int(n) for n in re.search(r'setarray \.Foxtails, (.*?);', marks)[1].split(',')], own)

    def test_unique_stats_should_add_no_matk_when_given_a_physical_foxtail(self):
        foxtail = next(u for u in uniques.UNIQUES if u.name == 'Crowcall Foxtail')

        self.assertNotIn('MagicAttack', uniques.unique_stats(foxtail))


class AuditRuleTests(unittest.TestCase):
    """The class audit's rules (audit.py) on made-up items: a rod and a ring for Fire Bolt, which only a Mage learns."""
    ROD = {'Id': 1, 'Type': 'Weapon', 'SubType': 'Staff', 'Locations': {'Right_Hand': True}, 'Jobs': {'Mage': True},
           'Script': 'bonus2 bSkillAtk,"MG_FIREBOLT",20;'}
    LEARNS = {job: {'MG_FIREBOLT'} if job == 'Mage' else set() for job in uniques.audit.JOBS}

    @staticmethod
    def grants(**fields):
        return {'Id': 2, 'Type': 'Armor', 'Locations': {'Both_Accessory': True}, 'Jobs': {'All': True},
                'Script': 'skill "MG_FIREBOLT",3;', **fields}

    def opened(self, item, *granters, needs={}):
        own_skills = lambda item: uniques.own_skills(item.get('Script', ''))
        return uniques.audit.decide({item['Id']: item}, granters, self.LEARNS, own_skills, needs)[item['Id']]

    def test_decide_should_open_to_everyone_who_can_hold_it_when_no_skill_is_involved(self):
        rod = {**self.ROD, 'Script': 'bonus bMatk,10;'}

        self.assertEqual(self.opened(rod), {job: ('shared',) for job in uniques.audit.HOLDERS['Staff'] - {'Mage'}})

    def test_decide_should_open_only_to_classes_that_hold_the_weapon_when_another_item_grants_the_skill(self):
        found = self.opened(self.ROD, self.grants())

        self.assertEqual(found['Acolyte'], ('granted', 'MG_FIREBOLT', 2))
        self.assertEqual(set(found), uniques.audit.HOLDERS['Staff'] - {'Mage'})

    def test_decide_should_keep_an_item_closed_when_its_new_wearers_cannot_get_the_skill(self):
        self.assertEqual(self.opened(self.ROD), {})
        self.assertEqual(self.opened(self.ROD, self.grants(Jobs={'Knight': True})), {})    # a Knight has no staff
        # Both go in the right hand, or the granting shield needs a hand the two-handed staff takes.
        self.assertEqual(self.opened(self.ROD, self.grants(Type='Weapon', SubType='Mace', Locations={'Right_Hand': True})), {})
        self.assertEqual(self.opened({**self.ROD, 'SubType': '2hStaff', 'Locations': {'Both_Hand': True}},
                                     self.grants(Locations={'Left_Hand': True})), {})

    def test_decide_should_keep_an_item_closed_when_the_granted_skill_needs_a_weapon_the_class_does_not_hold(self):
        ring = {**self.ROD, 'Type': 'Armor', 'Locations': {'Garment': True}}

        self.assertEqual(set(self.opened(ring, self.grants(), needs={'MG_FIREBOLT': {'Book'}})), {'Sage', 'Priest'})
        self.assertEqual(self.opened(self.ROD, self.grants(), needs={'MG_FIREBOLT': {'Book'}}), {})

    def test_decide_should_keep_an_item_closed_when_only_a_card_for_a_shield_it_rules_out_grants_the_skill(self):
        card = self.grants(Type='Card', Locations={'Left_Hand': True})
        ring = {**self.ROD, 'Type': 'Armor', 'Locations': {'Garment': True}}

        self.assertEqual(set(uniques.audit.JOBS) - set(self.opened(ring, card)), {'Mage', *uniques.audit.GUNS})
        self.assertEqual(self.opened({**self.ROD, 'SubType': '2hStaff', 'Locations': {'Both_Hand': True}}, card), {})
        self.assertIn('Acolyte', self.opened(self.ROD, card))

    def test_synergies_should_leave_out_classes_that_learn_the_skill_when_given_a_pair(self):
        rod = {**self.ROD, 'Jobs': {'Mage': True, 'Acolyte': True, 'Priest': True}}
        own_skills = lambda item: uniques.own_skills(item.get('Script', ''))

        self.assertEqual(uniques.audit.synergies({1: rod}, [self.grants(Jobs={'All': True, 'Priest': False})], self.LEARNS,
                                                 own_skills, {}), [(2, 1, 'MG_FIREBOLT', ['Acolyte'])])


class AuditTests(unittest.TestCase):
    """The class audit's rules (#293) on the items as they are."""
    # Open before the audit to classes that don't hold their type: two foxtails, which are staves made for Summoners, and
    # those UNIQUE-AUDIT.md lists, since nothing closes without the owners' approval.
    OPEN_BEFORE = {61563, 61650, 61007, 61014, 61090, 61182, 61224, 61255, 61274, 61305, 61311, 61320, 61337, 61343, 61365, 61376, 61391,
                   61402, 61433, 61554, 61603, 61608, 61647, 61655, 61697, 61719}

    @classmethod
    def setUpClass(cls):
        cls.items, cls.granters, *cls.rest = uniques.audited()
        cls.browser = json.loads(uniques.BROWSER.read_text(encoding='utf-8'))
        info = uniques.ITEM_INFO.read_bytes().decode('cp949')
        cls.listed = {int(item_id): jobs for item_id, jobs in
                      re.findall(r'^\t\[(\d+)\] = \{(?:(?!^\t\},).)*?"Jobs:\^6666CC (.*?)\^000000"', info, re.M | re.S)}

    def test_item_db_should_open_each_unique_to_exactly_the_classes_the_audit_finds_when_built(self):
        bare = {item_id: {**item, 'Jobs': {'Novice': True}} for item_id, item in self.items.items()}
        found = uniques.audit.decide(bare, self.granters, *self.rest)

        for item_id, item in self.items.items():
            with self.subTest(item['Name']):
                fits = uniques.audit.wearers(item)
                self.assertEqual(set(found[item_id]) - fits, set())
                if item_id not in self.OPEN_BEFORE | set(uniques.audit.CLASS_ONLY):
                    self.assertEqual(fits - set(found[item_id]), set())

    def test_item_db_should_open_the_twinspark_rod_to_acolyte_classes_when_built(self):
        self.assertLess({'Acolyte', 'Priest', 'Monk'}, uniques.audit.wearers(self.items[61006]))

    def test_item_info_should_name_the_same_classes_as_the_item_db_when_built(self):
        everyone = {'Novice', *uniques.audit.JOBS}
        for item_id, item in self.items.items():
            if item_id not in self.listed or item.keys() & {'Classes', 'Gender'}:    # a charm's description has no Jobs line
                continue
            called = {'All': everyone, 'Novice': {'Novice'}}
            for job in uniques.audit.JOBS:
                for name in uniques.job_names({'Jobs': {job}}, item.get('EquipLevelMin', 1)):
                    called.update(dict.fromkeys(name.split(' and '), {job}))
            _, but, names = self.listed[item_id].rpartition('All except ')
            words = re.split(' and |, ', names)
            # "Swordman and Thief classes, Novice" names two families and Novices.
            families = max((n for n, word in enumerate(words, 1) if word.endswith(' classes')), default=0)
            named = set().union(*(uniques.audit.FAMILIES[word.removesuffix(' classes')] for word in words[:families]),
                                *(called[word] for word in words[families:]))
            own = item.get('Jobs', {'All': True})
            with self.subTest(item['Name']):
                self.assertEqual(everyone - named if but else named, {job for job in everyone if own.get(job, own.get('All'))})

    def test_item_info_should_name_no_class_of_the_other_gender_when_an_item_is_limited_to_one(self):
        others = {'Male': {'Dancer', 'Gypsy', 'Wanderer', 'Trouvere'}, 'Female': {'Bard', 'Clown', 'Minstrel', 'Troubadour'}}
        for item_id, item in self.items.items():
            if 'Gender' in item:
                with self.subTest(item['Name']):
                    self.assertEqual(others[item['Gender']] & set(re.findall(r'\w+', self.listed[item_id])), set())

    def test_new_uniques_should_each_drop_from_one_monster_on_a_map_of_its_own_when_built(self):
        mobs = yaml.safe_load((uniques.ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8'))['Body']
        names = {self.items[item_id]['AegisName'] for item_id in range(61725, 61737)}
        droppers = [mob['Id'] for mob in mobs for drop in mob.get('Drops', []) if drop['Item'] in names]
        database = json.loads((uniques.ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))
        maps = [monster['maps'][0][0] for monster in database['monsters'] if monster['id'] in droppers]

        self.assertEqual((len(droppers), len(set(droppers)), len(set(maps))), (12, 12, 12))

    def test_new_enablers_should_each_have_two_payoffs_when_built(self):
        for enabler in range(61725, 61730):
            pairs = [pair for pair in self.browser['synergies'] if pair['enabler'] == enabler]
            with self.subTest(enabler):
                self.assertGreaterEqual(len(pairs), 2)

    def test_synergies_txt_should_have_every_pair_when_built(self):
        script = uniques.SYNERGIES.read_text(encoding='utf-8')
        scripted = {(int(enabler), int(item)) for enabler, items in re.findall(r'setarray \$@Syn_(\d+),([^;]+);', script)
                    for item in items.split(',')}

        self.assertEqual(scripted, {(pair['enabler'], pair['item']) for pair in self.browser['synergies']})


class JobsTests(unittest.TestCase):
    def test_skill_limits_should_leave_out_jobs_without_the_skills_when_the_base_fits_more(self):
        spear = {'Name': 'Spear', 'Jobs': {'Crusader': True, 'Knight': True, 'Swordman': True}}

        self.assertEqual(uniques.skill_limits({'RK_WINDCUTTER'}, spear), {'Jobs': {'Knight': True}})
        self.assertEqual(uniques.skill_limits({'RK_WINDCUTTER', 'LG_BANISHINGPOINT'}, spear),
                         {'Jobs': {'Crusader': True, 'Knight': True}})
        self.assertEqual(uniques.skill_limits({'SM_BASH'}, spear), {})
        with self.assertRaises(AssertionError):
            uniques.skill_limits({'GN_CART_TORNADO'}, spear)

    def test_skill_limits_should_fit_only_reborn_classes_when_the_others_never_learn_the_skills(self):
        sword = {'Name': 'Sword', 'Jobs': {'Knight': True}}
        reborn = {'Jobs': {'Knight': True}, 'Classes': {'Upper': True, 'Third_Upper': True, 'Fourth': True}}

        self.assertEqual(uniques.skill_limits({'LK_BERSERK'}, sword), reborn)
        self.assertEqual(uniques.skill_limits({'LK_BERSERK', 'KN_PIERCE'}, sword), {})
        self.assertIn(' Lord Knight, reborn Rune Knight and Dragon Knight^', uniques.jobs_text(reborn, 75))

    def test_unique_limits_should_be_empty_when_the_base_grants_the_skill(self):
        cutlass = next(u for u in uniques.UNIQUES if u.name == "Saltbones' Cutlass")  # its base enables Bash

        self.assertEqual(uniques.unique_limits(cutlass), {})

    def test_own_skills_should_skip_skills_the_item_casts_or_grants_when_given_script(self):
        self.assertEqual(uniques.own_skills('bonus3 bAutoSpell,"MG_FIREBOLT",5,80;'), set())
        self.assertEqual(uniques.own_skills('skill "AL_HEAL",10;\nbonus2 bSkillUseSPrate,"AL_HEAL",100;'), set())
        self.assertEqual(uniques.own_skills('bonus4 bAutoSpellOnSkill,"KN_PIERCE","LK_SPIRALPIERCE",5,150;\n'
                                            'bonus2 bSkillAtk,"KN_PIERCE",70;'), {'KN_PIERCE'})

    def test_own_skills_should_use_the_given_skills_only_when_the_script_names_none(self):
        self.assertEqual(uniques.own_skills('bonus2 bSkillAtk,"RG_RAID",30;', ['RG_RAID', 'TF_HIDING']), {'RG_RAID'})
        self.assertEqual(uniques.own_skills('bonus bAtkRate,8;', ['CR_SPEARQUICKEN']), {'CR_SPEARQUICKEN'})

    def test_jobs_text_should_name_third_classes_when_given_level_past_99(self):
        self.assertIn(' Wizard^', uniques.jobs_text({'Jobs': {'Wizard': True}}, 75))
        self.assertIn(' Warlock^', uniques.jobs_text({'Jobs': {'Wizard': True}}, 105))

    def test_item_db_block_should_replace_base_jobs_when_given_unique_with_jobs(self):
        block = uniques.item_db_block(uniques.equip_db())
        entry = block[block.index('  - Id: 61501\n'):block.index('  - Id: 61502\n')]  # Forager's Harness

        self.assertIn('    Jobs:\n      Alchemist: true\n', entry)

    # The official translation is downloaded once into deploy/generated/ (gitignored); a test shouldn't fetch it.
    @unittest.skipUnless(TRANSLATION.is_dir(), 'needs the translation build.py downloads')
    def test_item_info_block_should_show_alchemist_jobs_line_when_given_alchemist_unique(self):
        official = uniques.translation_files(TRANSLATION)[
            'SystemEN/LuaFiles514/itemInfo.lua'].decode('cp949', 'replace')
        block = uniques.item_info_block(official)
        entry = block[block.index('\t[61501] = {'):block.index('\t[61502] = {')]  # Forager's Harness

        self.assertIn('"Jobs:^6666CC Alchemist^000000" }', entry)


class RefineableTests(unittest.TestCase):
    def test_item_db_should_make_every_unique_and_mythic_refineable_when_built(self):
        # Charms (ShadowGear) are left out: they don't refine.
        db = uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']
        ids = {item['AegisName']: item['Id'] for item in db if 'AegisName' in item}
        scaled = [item for item in db if item.get('Type') in ('Weapon', 'Armor')
                  and (61000 <= ids.get(item.get('Original'), item['Id']) < 62000
                       or 66000 <= ids.get(item.get('Original'), item['Id']) < 67000)]

        self.assertGreater(len(scaled), 1500)
        self.assertEqual([item['Name'] for item in scaled if not item.get('Refineable')], [])

    def test_set_db_block_should_write_refineable_shadow_gear_when_the_base_spells_the_type_shadowgear(self):
        # The official database spells it both ways, and 24321 (a Bastion Shadows base) is one with a lower-case g.
        bases = uniques.equip_db()
        db = {item['Id']: item for item in uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']}
        shadow = [p for s in uniques.SETS for p in s.pieces if bases[p.base]['Type'].lower() == 'shadowgear']

        self.assertEqual(bases[24321]['Type'], 'Shadowgear')
        self.assertEqual(len(shadow), 12)
        self.assertEqual({(db[p.id]['Type'], db[p.id].get('Refineable')) for p in shadow}, {('ShadowGear', True)})


class SetTests(unittest.TestCase):
    def test_every_set_piece_should_count_the_crazy_quilt_when_its_script_counts_the_set(self):
        # The hand-written sets (62001 to 62021), whose scripts build.py doesn't write, as well
        db = uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']
        counting = [item for item in db if '.@n = isequipped(' in item.get('Script', '')]

        self.assertGreater(len(counting), 200)
        self.assertEqual([item['Id'] for item in counting if uniques.QUILT_COUNTS not in item['Script']], [])


class EquipScriptTests(unittest.TestCase):
    def test_item_db_should_run_the_equip_label_when_given_unique_whose_timer_it_starts(self):
        label = uniques.UNIQUES_NPC.read_text(encoding='utf-8').split('OnRollEquipped:\n')[1]
        label = label.split('\nOnRollInventory:')[0]
        started = {int(n) for n in re.findall(r'isequipped\((\d+)\)', label)}
        db = {item['Id']: item for item in uniques.yaml.safe_load(uniques.ITEM_DB.read_text(encoding='utf-8'))['Body']}

        self.assertIn(61547, started)
        self.assertEqual([i for i in sorted(started) if 'OnRollEquipped' not in db[i].get('EquipScript', '')], [])


class ConstantsTests(unittest.TestCase):
    def test_labels_should_each_be_defined_once_when_built(self):
        """A second label of the same name, in any case, stops the whole script from loading."""
        script = uniques.UNIQUES_NPC.read_text(encoding='utf-8')
        labels = [label.lower() for label in re.findall(r'^\s*(On\w+):', script, re.M)]

        self.assertEqual(sorted({label for label in labels if labels.count(label) > 1}), [])

    def test_spec_should_use_only_exported_constants_when_built(self):
        # The script engine reads an unknown word as a variable worth 0, so a misspelled constant loads without an
        # error. Constants match without regard to case (Ele_Dark is ELE_DARK).
        root = Path(__file__).resolve().parent.parent
        header = (root / 'src' / 'map' / 'script_constants.hpp').read_text(encoding='utf-8')
        exported = {name.lower() for name in re.findall(r'export_constant2?\("?(\w+)', header)}
        exported |= {name.lower() for name in uniques.skill_names()}  # the Shadow Chaser's start with SC_
        spec = (UNIQUES / 'spec.py').read_text(encoding='utf-8')
        used = set(re.findall(r'\b(?:EF|EFST|SC|Eff|RC|Ele|Size|BF|Class|ATF|MOB|UMOB|BL|MD|MF)_\w+', spec))

        self.assertEqual(sorted(name for name in used if name.lower() not in exported), [])


class CraftedSetTests(unittest.TestCase):
    def test_crafted_sets_should_be_wearable_at_their_level_when_made(self):
        late = [p.name for s in uniques.SETS if s.crafted for p in s.pieces
                if uniques.required_level(s.level, uniques.equip_db()[p.base].get('EquipLevelMin')) > s.level]
        self.assertEqual(late, [])

    def test_crafted_sets_should_stay_out_of_the_cash_shop_when_built(self):
        shop = (Path(__file__).resolve().parent.parent / 'db/import/item_cash.yml').read_text(encoding='utf-8')
        sold = set(re.findall(r'- Item: (\w+)', shop))
        self.assertEqual([p.name for s in uniques.SETS if s.crafted for p in s.pieces if uniques.aegis(p.name) in sold], [])


class CollectorTests(unittest.TestCase):
    def test_collector_should_know_every_set_when_given_collections_txt(self):
        text = (Path(__file__).resolve().parent.parent / 'npc/custom/collections.txt').read_text(encoding='utf-8')
        first, sizes = ([int(n) for n in re.findall(r'\d+', re.search(r'\$@%s, ([^;]+);' % name, text)[1])]
                        for name in ('CollSetFirst', 'CollSetSize'))
        names = re.findall(r'"([^"]+)"', re.search(r'\$@CollSetName\$, ([^;]+);', text)[1])
        sets = sorted(uniques.SETS, key=lambda s: s.pieces[0].id)
        self.assertEqual(names[-len(sets):], [s.name for s in sets])
        self.assertEqual(first[-len(sets):], [s.pieces[0].id for s in sets])
        self.assertEqual(sizes[-len(sets):], [len(s.pieces) for s in sets])
        self.assertEqual(len(sizes), len(names))


class OtherShoeTests(unittest.TestCase):
    def test_other_shoe_should_skip_a_ground_skill_when_it_moves_its_caster_opens_a_menu_or_summons(self):
        skills = yaml.safe_load((uniques.ROOT / 'db/re/skill_db.yml').read_text(encoding='utf-8'))['Body']
        ground = {skill['Name']: skill['Id'] for skill in skills if skill.get('TargetType') == 'Ground'}
        event = next(u.event for u in uniques.UNIQUES if u.name == 'The Other Shoe')
        skipped = {int(n) for n in re.search(r'setarray \.@skip, ([^;]+);', event)[1].split(',')}
        found = set()
        for path in (uniques.ROOT / 'src/map/skills').rglob('*.cpp'):
            code = path.read_text(encoding='utf-8')
            on_ground = re.search(r'::castendPos2\(.*?\n\}', code, re.S)
            if on_ground and re.search(r'unit_movepos|skill_blown\(src, src|clif_\w*_list|clif_skill_warppoint|'
                                       r'mob_once_spawn', on_ground[0]):
                found |= {ground[name] for name in re.findall(r'SkillImpl\w*\((\w+)\)', code) if name in ground}
        self.assertEqual(found, skipped)


class KillDropTests(unittest.TestCase):
    def test_kill_effects_should_scale_by_drop_rate_when_given_item_or_zeny_drops(self):
        gives = re.compile(r'\b(?:makeitem|getitem)\b|\bZeny \+=')
        unscaled = [u.name for u in uniques.UNIQUES if gives.search(u.kill) and '.@drop' not in u.kill]
        self.assertEqual(unscaled, [])


if __name__ == '__main__':
    unittest.main()
