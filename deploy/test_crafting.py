"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from pathlib import Path

import yaml

_spec = importlib.util.spec_from_file_location('crafting_build',
                                               Path(__file__).resolve().parent / 'crafting' / 'build.py')
crafting = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(crafting)


class CraftingTests(unittest.TestCase):
    DATA = json.loads(crafting.render())

    def test_render_should_name_each_family_and_pad_its_weights_when_given_bonuses_txt(self):
        families = {family['name']: family for family in self.DATA['families']}
        stats = families['STR, AGI, VIT, INT, DEX, LUK']
        self.assertEqual(stats['options'], [3, 4, 5, 6, 7, 8])
        self.assertEqual(len(stats['weights']), 11)
        self.assertEqual(stats['ranges'][:2], [5, 10])
        self.assertEqual(len(stats['ranges']), 12)
        # The skill power family takes its name from the comment over its S_Skill calls, and an Essence's no pool.
        self.assertTrue(families['Skill power']['skill'])
        self.assertEqual(families['Movement speed (+n%)']['weights'], [0] * 11)

    def test_render_should_read_the_artisans_tables_when_given_the_crafting_scripts(self):
        self.assertEqual(self.DATA['tierPrices'], [5000, 20000, 45000])
        self.assertEqual(self.DATA['tierLevels'], [100, 170])
        self.assertEqual(self.DATA['rollLevels'], [40, 70, 98, 149, 169])
        self.assertEqual(self.DATA['catalysts'][0], [60186, [97, 107, 87]])
        self.assertEqual(self.DATA['offering'],
                         {'options': [242, 243, 244, 238],
                          'prices': [10000, 40000, 120000, 300000, 600000, 1000000]})
        refine = self.DATA['refine']
        self.assertEqual(refine['chance'][5], 75)
        # +20 is the top, and the seal's price comes after the stones'.
        self.assertEqual((len(refine['chance']), len(refine['bonus']['armor'])), (21, 21))
        self.assertEqual(len(refine['dust']), len(self.DATA['materials']['stones']) + 1)
        self.assertEqual(refine['dust'][-1], 150)
        self.assertEqual(self.DATA['materials']['seal'], 60056)
        self.assertEqual(self.DATA['dustPrices'][0], [60001, 10])
        self.assertEqual(self.DATA['tradeUp'], {'line': [60001, 60002, 60003, 60005], 'cost': 4})
        self.assertEqual(self.DATA['tradeMost'], 30000)
        self.assertEqual(self.DATA['lockPrices'], [5000, 20000, 60000, 150000, 300000, 500000])
        self.assertEqual(self.DATA['move'], {'locks': 2, 'dust': 50})

    def test_render_should_split_skill_options_between_skill_catalysts_when_given_the_crafting_scripts(self):
        families = {family['name']: family for family in self.DATA['families']}
        force, flow = self.DATA['catalysts'][-2:]
        self.assertEqual((force[0], flow[0]), (60406, 60407))
        # Sonic Wave's damage (258) is Force's, its after-cast delay (259) Flow's; skill power is Force's too.
        self.assertIn(258, force[1])
        self.assertIn(259, flow[1])
        self.assertNotIn(259, force[1])
        self.assertTrue(set(families['Skill power']['options']) <= set(force[1]))
        self.assertEqual(families['Fourth-class traits (+n)']['options'], list(range(981, 991)))

    def test_render_should_give_each_skill_bonus_its_jobs_and_element_when_given_bonuses_txt(self):
        lines, options = self.DATA['skillLines'], self.DATA['skillOptions']
        # Crimson Rock's damage (302) is a Fire skill's, for Warlocks (4055) and the Arch Mages (4255) they become, but
        # not for High Wizards (4010); Sonic Wave's (258) takes the weapon's element.
        line, element = options['302']
        self.assertEqual(element, 3)
        self.assertLessEqual({4055, 4255}, set(lines[line]))
        self.assertNotIn(4010, lines[line])
        self.assertEqual(options['258'][1], -1)
        # Every Skill Catalyst option has its line, and the traits are the fourth classes'.
        self.assertLessEqual({str(n) for _, group in self.DATA['catalysts'][-2:] for n in group}, set(options))
        self.assertNotIn(4055, lines[options['981'][0]])
        # A Night Watch (4306) and a Spirit Handler (4308) count as fourth classes without having the bit for it.
        self.assertLessEqual({4255, 4306, 4308}, set(lines[options['981'][0]]))

    def test_render_should_read_the_card_removers_fees_when_given_pull_cards_txt(self):
        pull = self.DATA['pull']
        self.assertEqual([pull[k] for k in ('extractRate', 'safeFactor', 'crumble')], [5, 4, 15])

    def test_render_should_read_the_salvagers_items_when_given_loot_txt(self):
        salvage = self.DATA['salvage']
        self.assertEqual(salvage['bases'][:2], [1201, 1204])
        charms = salvage['bases'][salvage['bases'].index(2627) + 1:]
        self.assertEqual(charms[:7], [64101, 64102, 64103, 64104, 64105, 64106, 64111])
        self.assertEqual(charms[-6:], [64151, 64152, 64153, 64154, 64155, 64156])
        self.assertEqual(salvage['masterworks'], list(range(67000, 67019)) + list(range(67100, 67138)))

    def test_render_should_give_each_random_drop_its_monsters_levels_when_given_loot_txt(self):
        rows = self.DATA['randomGear']
        drops = {item: (row['low'], row['high'], row['elites']) for row in rows for item in row['items']}
        self.assertEqual(sum(len(row['items']) for row in rows), len(drops))
        self.assertEqual(drops[1201], (1, 24, None))	# Knife
        self.assertEqual(drops[5114], (25, 44, [1, 24]))	# Bucket Hat
        self.assertEqual(drops[67000], (45, 64, [25, 44]))	# Ironstride Boots, a Masterwork
        self.assertEqual(drops[64156], (170, None, [100, None]))	# the last charm
        # Everything the Salvager takes but the Monastery's Masterworks and the attuned ones.
        salvage = self.DATA['salvage']
        self.assertEqual(set(drops), set(salvage['bases']) | set(range(67000, 67015)))

    def test_render_should_read_the_artisans_item_rules_when_given_the_crafting_and_socket_scripts(self):
        self.assertEqual(self.DATA['fixedPower'], [[61000, 62999], [66000, 66999], [60209, 60213], [60474, 60478],
                                                   [60546, 60555], [60676, 60680], [60765, 60769], [60805, 60809],
                                                   [60842, 60846], [60869, 60873]])
        self.assertEqual(self.DATA['corruptions'], [245, 256])
        self.assertEqual(self.DATA['uniques'], [61000, 61999])
        self.assertEqual(self.DATA['uniqueRolls']['61001'], [[4, 10], [22, 20], [1, 300]])
        self.assertEqual(self.DATA['socketable'][0], 2201)
        # A unique's 2-slot copy (Stepless Sandals) and its copy made from the old 1-slot copy both lead to the unique.
        self.assertIn([680012, 61001], self.DATA['originals'])

    def test_refine_scaled_types_should_name_every_listed_bonus_when_given_script_cpp(self):
        one, two, two_first = crafting.refine_scaled_types()
        # Constants written with a space after the comma (script_constants.hpp) count too.
        self.assertIn('bAddItemSPHealRate', one)
        self.assertIn('bDropAddRace', two)
        self.assertEqual(two_first, {'bRegenPercentHP', 'bRegenPercentSP', 'bHPRegenRate', 'bSPRegenRate'})

    def test_render_should_list_what_refining_raises_when_given_the_option_and_item_scripts(self):
        refine = self.DATA['refine']
        # STR scales, an autospell's chance doesn't, and Zeny Find (read by loot.txt's F_EquippedBonus) does.
        self.assertIn(3, refine['options'])
        self.assertNotIn(233, refine['options'])
        self.assertIn(243, refine['options'])
        # The Coinsplitter's Mammonite +80% scales, and so does its ATK +1 for every 20,000 Zeny and that one's limit.
        self.assertEqual(refine['amounts']['61042'], [1, 80, 100])
        # Both of the Apothecary's Bandolier's +100% potion bonuses scale.
        self.assertIn(100, refine['amounts']['61200'])
        # The Flowstep Treads' kill effect gives ASPD +10%, FLEE +30 and cast time -15%, which grow (F_Grows).
        self.assertLessEqual({10, 15, 30}, set(refine['amounts']['61201']))
        # The Menace's Grin's Perfect Dodge +20 doesn't, so its STR +20, which does, is listed apart.
        self.assertNotIn(20, refine['amounts']['61542'])
        self.assertEqual(refine['shared']['61542'], [20])
        # The Cutthroat's Cutter's charges are in its item script, so what each gives scales.
        self.assertEqual(refine['amounts']['61015'], [10])
        # The Carrotpatch Cloak's cooldown of -3 seconds doesn't scale, and its Max HP +3% does.
        self.assertEqual(refine['shared']['61564'], [3])
        # The Forager's Harness's Weight limit +500 is bAddMaxWeight,5000, listed as the description shows it.
        self.assertEqual(refine['amounts']['61501'], [500])
        # The Bondkeeper's Locket's Bond amounts scale too (SCRIPT_SCALED).
        self.assertEqual(refine['amounts']['61502'], [3, 10, 15, 25])

    def test_refine_scale_should_agree_in_the_engine_the_scripts_and_the_portal_when_given_their_formulas(self):
        # The same formula three times: 10% a level up to +10, then 5%, which rolled bonuses don't get, and an endgame
        # unique's fused ones none of it. A gear step multiplies it. pc.cpp is the one that counts, and
        # crafting.test.ts and the bench check the portal's results.
        engine = (crafting.ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
        engine = engine[engine.index('int32 pc_refine_scale('):]
        engine = engine[:engine.index('\n}')]
        self.assertIn('scale = 100 + 10 * min( refine, 10 ) + ( rolled ? 0 : 5 * max( refine - 10, 0 ) );', engine)
        self.assertIn('endgame = nameid < 62000 && sd->inventory_data[index]->elv >= 100;', engine)
        self.assertIn('if( rolled && endgame )\n\t\t\t\treturn 100;', engine)
        self.assertIn('int32 steps = pc_rank_scale( pc_unique_rank( *sd, nameid ), UNIQUE_RANK_BONUS );', engine)
        self.assertIn('steps += step->bonus - ( first != nullptr ? first->bonus : 0 );', engine)
        self.assertIn('return scale * steps / 100;', engine)
        scripts = (crafting.CUSTOM / 'bonuses.txt').read_text(encoding='utf-8')
        self.assertIn('return 100 + 10 * min(.@refine, 10) + 5 * max(.@refine - 10, 0);', scripts)
        self.assertIn('.@id < 62000 && getiteminfo(.@id, ITEMINFO_EQUIPLEVELMIN) >= 100;', scripts)
        portal = (crafting.ROOT / 'portal/src/calc/status.ts').read_text(encoding='utf-8')
        self.assertIn('100 + 10 * Math.min(level, 10) + 5 * Math.max(level - 10, 0);', portal)
        self.assertIn('itemId < 62000 && equipLevel >= 100 ? 100 : 200;', portal)

    def test_unique_ranks_should_agree_in_the_engine_the_scripts_and_the_portal_when_given_their_settings(self):
        engine = (crafting.ROOT / 'src/map/pc.cpp').read_text(encoding='utf-8')
        bonus = int(re.search(r'UNIQUE_RANK_BONUS = (\d+);', engine)[1])
        set_bonus = int(re.search(r'SET_RANK_BONUS = (\d+);', engine)[1])
        full = int(re.search(r'UNIQUE_RANK_FULL = (\d+);', engine)[1])
        self.assertIn('return 100 + bonus * min(rank, UNIQUE_RANK_FULL) + bonus / 2 * max(rank - UNIQUE_RANK_FULL, 0);',
                      engine)
        self.assertIn('return max(rank - UNIQUE_RANK_FULL, 0) / 5;', engine)
        scripts = (crafting.CUSTOM / 'bonuses.txt').read_text(encoding='utf-8')
        self.assertIn(f'.@each = .@only ? {set_bonus} : {bonus};', scripts)
        self.assertIn(f'return .@each * min(.@rank, {full}) + .@each / 2 * max(.@rank - {full}, 0);', scripts)
        collector = (crafting.CUSTOM / 'collections.txt').read_text(encoding='utf-8')
        # Past the full ranks a rank takes one copy more each time, and neither dust nor knots.
        self.assertIn(f'return max(getarg(0) - {full}, 1);', collector)
        self.assertIn('rankCopies = (rank: number) => Math.max(rank - UNIQUE_RANKS.full, 1);',
                      (crafting.ROOT / 'portal/src/crafting.ts').read_text(encoding='utf-8'))
        self.assertIn(f'return .@rank > {full} ? 0 : ', collector[collector.index('F_RankDust\t{'):].split('\n}')[0])
        self.assertIn(f'&& .@rank < {full} ? ', collector[collector.index('F_RankKnots\t{'):].split('\n}')[0])
        self.assertIn(f'by {bonus}% for uniques and shadow gear, and by {set_bonus}% for other set pieces and Master',
                      collector.replace('"\n\t\t+ "', ''))
        # Regional Albums have IDs among the set pieces', but no tier.
        self.assertIn('$@LootGear[.@id]', collector[collector.index('F_HasRank\t{'):].split('\n}')[0])
        # Shadow gear's own branch has to set the scale too, or its ranks do nothing.
        shadow = (crafting.ROOT / 'src/map/status.cpp').read_text(encoding='utf-8')
        shadow = shadow[shadow.index('type == IT_SHADOWGEAR ) { // Shadow System'):]
        self.assertIn('current_refine_scale = pc_refine_scale( sd,', shadow[:shadow.index('run_script(')])
        self.assertIn(f'UNIQUE_RANKS = {{ full: {full}, bonus: {bonus}, set: {set_bonus} }};',
                      (crafting.ROOT / 'portal/src/calc/status.ts').read_text(encoding='utf-8'))

    def test_copies_should_be_kept_for_the_same_reasons_in_the_scripts_and_the_portal_when_ranks_use_them_up(self):
        # What a merge never takes, and what a page or the Collector warns about, since there's no getting a copy back.
        collector = (crafting.CUSTOM / 'collections.txt').read_text(encoding='utf-8')
        portal = (crafting.ROOT / 'portal/src/crafting.ts').read_text(encoding='utf-8')
        for script, name, more in (('F_CopyNote', 'copyNote', ['not identified']), ('F_CopyLost', 'copyLost', [])):
            body = collector[collector.index(f'function\tscript\t{script}\t{{'):].split('\n}')[0]
            reasons = re.findall(r'\.@note\$ \+= ", ([^"]+)"', body) + more
            there = portal[portal.index(f'const {name} = '):].split(';\n')[0]
            self.assertEqual([reason.replace('${stack.refine}', '')
                              for reason in re.findall(r'(?:&&|:)\s["`]([^"`]+)["`]', there)], reasons)
        # Without the Ancient bonus in what names a copy, the Collector could take an Ancient one for a plain one.
        self.assertIn('@inventorylist_enchantgrade[.@i] + "," + .@ancient$;', collector)
        self.assertIn(',${stack.step},${stack.ancient?.join(":") ?? ""}`;', portal)
        self.assertIn('.@arg$[3] + "," + .@arg$[4] + "," + .@arg$[5]);', collector)

    def test_gear_steps_should_take_their_bands_stone_and_level_when_given_the_steps_file(self):
        steps = self.DATA['steps']
        loot = (crafting.CUSTOM / 'loot.txt').read_text(encoding='utf-8')
        bands = re.search(r'setarray \.BandStones,([^;]*);', loot)[1]
        self.assertEqual([step['stone'] for step in steps], [int(n) for n in bands.split(',') if int(n)])
        items = {item['Id']: item.get('Name') for item in yaml.load(
            (crafting.ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8'), Loader=yaml.CSafeLoader)['Body']}
        for number, step in enumerate(steps, 1):
            self.assertEqual(step['step'], number)
            # F_StepName and the portal name the band alike.
            self.assertEqual(items[step['stone']], f"{step['name']} Tempering Stone")
            # Half the price is a whole number of stones.
            self.assertEqual(step['stones'] % 2, 0)

    def test_item_marks_should_be_written_with_both_halves_when_the_first_bonus_is_rewritten(self):
        # The first bonus's param holds the lock count and which bonus was moved in, so writing one has to keep the other.
        text = (crafting.CUSTOM / 'crafting.txt').read_text(encoding='utf-8')
        for name in ('F_CraftApply', 'F_SwapBonus', 'F_Fuse'):
            body = text[text.index(f'function\tscript\t{name}\t{{'):]
            self.assertRegex(body[:body.index('\n}')], r'\.@locks \+ 16 \* \(')
        store = (crafting.ROOT / 'portal/src/mariadb.ts').read_text(encoding='utf-8')
        self.assertIn('locks: row.option_parm0 & 15,', store)
        self.assertIn('moved: (row.option_parm0 >> 4) - 1,', store)

    def test_fuse_value_should_take_the_tier_at_the_gear_step_when_called(self):
        # Without the step, re-forged gear from the acts would be capped at the tier it had before.
        text = (crafting.CUSTOM / 'crafting.txt').read_text(encoding='utf-8')
        body = text[text.index('function\tscript\tF_FuseValue\t{'):]
        self.assertIn('callfunc("F_ItemTier", getarg(0), getarg(3))', body[:body.index('\n}')])

    def test_reforge_should_change_the_item_where_its_worn_when_called(self):
        # An item that's never taken or made anew keeps its refine, cards, bonuses and unique ID.
        text = (crafting.CUSTOM / 'crafting.txt').read_text(encoding='utf-8')
        body = text[text.index('function\tscript\tF_Reforge\t{'):]
        body = body[:body.index('\n}')]
        self.assertIn('setenchantgrade .@slot, .@next;', body)
        # Each bonus is rewritten in its own place, at its value in the new step's range.
        self.assertIn('setrandomoption(.@slot, .@i, .@id, callfunc("F_StepValue", .@item, .@step, .@next, .@id,'
                      ' getequiprandomoption(.@slot, .@i, ROA_VALUE)), getequiprandomoption(.@slot, .@i, ROA_PARAM));',
                      ' '.join(body.split()))
        self.assertNotRegex(body, r'\b(?:delequip|delitem\w*|getitem[234]?|unequip|equip)\b')

    def test_step_value_should_agree_in_the_scripts_and_the_portal_when_given_their_formulas(self):
        # crafting.test.ts checks the portal's results.
        script = (crafting.CUSTOM / 'crafting.txt').read_text(encoding='utf-8')
        self.assertIn('.@new = (.@value * .@newlow + .@low / 2) / .@low;', script)
        self.assertIn('.@new = .@newlow + ((.@value - .@low) * (.@newhigh - .@newlow) + (.@high - .@low) / 2)'
                      ' / (.@high - .@low);', script)
        self.assertIn('return max(min(.@new, .@newhigh + max(1, .@newhigh / 4)), .@value);', script)
        portal = (crafting.ROOT / 'portal/src/crafting.ts').read_text(encoding='utf-8')
        self.assertIn('Math.trunc((value * newLow + Math.trunc(low / 2)) / low)', portal)
        self.assertIn('newLow + Math.trunc(((value - low) * (newHigh - newLow) + Math.trunc((high - low) / 2))'
                      ' / (high - low));', portal)
        self.assertIn('return Math.max(Math.min(next, craftedRange(family, 5, share)[1]), value);', portal)

    def test_script_scaled_should_name_amounts_the_bond_gives_when_given_uniques_txt(self):
        text = (crafting.CUSTOM / 'uniques.txt').read_text(encoding='utf-8')
        bond = text[text.index('\nOnBond:'):]
        bond = bond[:bond.index('sc_start SC_INCDEFRATE')]
        # Each amount the Bond scales by the refine, and nothing else, is listed.
        scaled = re.findall(r'\(\.@loyal \? (\d+) : (\d+)\) \* \.@scale', bond)
        self.assertEqual({int(n) for pair in scaled for n in pair}, set(crafting.SCRIPT_SCALED[61502]))

    def test_script_scaled_should_list_every_unique_when_its_script_works_an_amount_out(self):
        scaled = crafting.refine_scaled_types()
        items, _ = crafting.hunt_build.item_table()
        texts = {item['id']: ' '.join(item['description']) for item in json.loads(
            (crafting.ROOT / 'portal/src/database.json').read_text(encoding='utf-8'))['items']}
        for item_id, item in items.items():
            if not (61000 <= item_id < 62000 or 66000 <= item_id < 67000) or 'Script' not in item:
                continue
            for m in crafting.SCALED.finditer(item['Script'].split('norefinescale;')[0]):
                amount = crafting.scaled_amount(m, scaled)
                if amount and not re.fullmatch(r'-?(?:\d+\*)?(?:\d+|getrefine\(\)|@charge\d+)', amount):
                    with self.subTest(item['Name'], amount=amount):
                        self.assertIn(item_id, crafting.SCRIPT_SCALED)
        for item_id, amounts in crafting.SCRIPT_SCALED.items():
            for amount in amounts:
                with self.subTest(item_id, amount=amount):
                    self.assertRegex(texts[item_id], rf'(?<!\d){amount}(?!\d)')

    def test_timed_bonuses_should_be_listed_as_raised_when_they_grow(self):
        # Every amount of a bonus_script that starts with F_Grows, whatever block of the scripts gives it. SCRIPT_SCALED has
        # the uniques with one that a script works out.
        scaled = crafting.refine_scaled_types()
        refine = self.DATA['refine']
        script = (crafting.CUSTOM / 'uniques.txt').read_text(encoding='utf-8')
        timed = re.findall(r'callfunc\("F_Grows", (\d+)\) \+ "((?:\\.|[^"\\])*)"', script)
        self.assertGreater(len(timed), 50)
        for item_id, code in timed:
            raised = refine['amounts'].get(item_id, []) + refine['shared'].get(item_id, [])
            code = code.replace('\\"', '"') + 'worked_out;'
            with self.subTest(item_id, code=code):
                self.assertLessEqual(crafting.bonus_amounts(code, scaled)[0], set(raised))
                if any('worked_out' in (crafting.scaled_amount(m, scaled) or '') for m in crafting.SCALED.finditer(code)):
                    self.assertIn(int(item_id), crafting.SCRIPT_SCALED)

    def test_written_file_should_match_the_scripts_when_called(self):
        self.assertEqual(crafting.OUT.read_text(encoding='utf-8'), crafting.render(),
                         'portal/src/crafting.json is stale: run python deploy/crafting/build.py')


if __name__ == '__main__':
    unittest.main()
