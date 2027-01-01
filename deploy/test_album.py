"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'album'))
import bonuses  # noqa: E402
import books  # noqa: E402
import sets  # noqa: E402

SKILLS = {s['Name']: s for s in bonuses.load('db/re/skill_db.yml')}


def parse(script, rank=1):
    return bonuses.parse(script, SKILLS, rank)


class ParseTests(unittest.TestCase):
    def test_parse_should_round_a_tenth_up_when_given_small_bonus(self):
        self.assertEqual(parse('bonus bStr,2; bonus bMaxHP,300;'), {('bStr', None): 1, ('bMaxHP', None): 30})

    def test_parse_should_drop_drawbacks_when_given_negative_bonus(self):
        self.assertEqual(parse('bonus bMaxHPrate,-10; bonus bAtkRate,5;'), {('bAtkRate', None): 1})

    def test_parse_should_keep_reductions_when_given_bonus_better_negative(self):
        self.assertEqual(parse('bonus bCastrate,-25;'), {('bCastrate', None): -3})

    def test_parse_should_keep_best_branch_when_given_if_and_else(self):
        script = ('if (getrefine() >= 9) { bonus2 bSubEle,Ele_Neutral,20; bonus bFlee,25; }'
                  ' else { bonus2 bSubEle,Ele_Neutral,15; bonus bFlee,20; }')

        self.assertEqual(parse(script), {('bSubEle', 'Ele_Neutral'): 2, ('bFlee', None): 3})

    def test_parse_should_count_refine_as_zero_when_given_refine_scaled_bonus(self):
        self.assertEqual(parse('bonus bStr,5+getrefine();'), {('bStr', None): 1})

    def test_parse_should_count_job_level_as_fifty_when_given_job_level_scaled_bonus(self):
        self.assertEqual(parse('bonus bBaseAtk,JobLevel/5;'), {('bBaseAtk', None): 1})

    def test_parse_should_give_element_magic_when_given_elemental_autospell(self):
        self.assertEqual(parse('bonus3 bAutoSpell,"MG_FIREBOLT",5,80;'), {('bMagicAtkEle', 'Ele_Fire'): 1})

    def test_parse_should_give_smallest_step_when_given_autobonus(self):
        script = 'bonus bAgi,4; autobonus "{ bonus bAspdRate,25; }",50,5000,BF_WEAPON,"{ specialeffect2 EF_HIT1; }";'

        self.assertEqual(parse(script), {('bAgi', None): 1, ('bAspdRate', None): 1})

    def test_parse_should_skip_status_on_self_when_given_addeff_with_atf_self(self):
        self.assertEqual(parse('bonus bStr,1; bonus3 bAddEff,Eff_Stun,500,ATF_SELF;'), {('bStr', None): 1})

    def test_parse_should_give_item_find_when_given_drop_bonus(self):
        self.assertEqual(parse('bonus2 bAddMonsterDropItem,60016,300;'), {('ItemFind', None): 1})

    def test_parse_should_give_two_to_four_tenths_when_given_ranks_two_to_four(self):
        self.assertEqual([parse('bonus bMaxHP,300;', rank) for rank in (2, 3, 4)],
                         [{('bMaxHP', None): 60}, {('bMaxHP', None): 90}, {('bMaxHP', None): 120}])

    def test_parse_should_add_a_step_but_stop_at_socket_value_when_given_small_bonus_at_higher_ranks(self):
        self.assertEqual([parse('bonus bStr,2;', rank) for rank in (1, 2, 3, 4)],
                         [{('bStr', None): 1}, {('bStr', None): 2}, {('bStr', None): 2}, {('bStr', None): 2}])

    def test_parse_should_multiply_close_match_by_rank_when_given_flag_at_rank_three(self):
        self.assertEqual(parse('bonus bNoKnockback;', 3), {('bDef', None): 3})


def mob(level, card, boss=False):
    return {'Level': level, 'Drops': [{'Item': card}], **({'Class': 'Boss'} if boss else {})}


class AreaCardsTests(unittest.TestCase):
    CARDS = {'Wolf_Card': 1, 'Moth_Card': 2, 'Queen_Card': 3}

    def test_area_cards_should_put_a_card_in_its_first_area_when_given_a_monster_in_two_areas(self):
        spawns = {'a1_fild01': [10], 'a1_fild02': [10, 11]}
        mobs = {10: mob(5, 'Wolf_Card'), 11: mob(3, 'Moth_Card')}

        result = sets.area_cards(spawns, mobs, self.CARDS)

        self.assertEqual(result[:2], [([1], []), ([2], [])])

    def test_area_cards_should_list_boss_cards_apart_and_by_level_when_given_a_boss(self):
        spawns = {'a1_fild01': [12, 10, 11]}
        mobs = {10: mob(5, 'Wolf_Card'), 11: mob(3, 'Moth_Card'), 12: mob(9, 'Queen_Card', boss=True)}

        self.assertEqual(sets.area_cards(spawns, mobs, self.CARDS)[0], ([2, 1], [3]))

    def test_area_drops_should_name_each_card_once_with_its_first_monster_when_given_two_droppers(self):
        # Monster 13 drops card 1 too, but monster 10 spawns first; the card bounties hunt monster 10 for it.
        spawns = {'a1_fild01': [10, 13], 'a1_fild02': [11]}
        mobs = {10: mob(5, 'Wolf_Card'), 11: mob(3, 'Moth_Card'), 13: mob(7, 'Wolf_Card')}

        self.assertEqual(list(sets.area_drops(spawns, mobs, self.CARDS)), [(0, 10, 1), (1, 11, 2)])


class DescribeTests(unittest.TestCase):
    def test_describe_should_raise_by_half_toward_zero_when_given_boost(self):
        self.assertEqual(sets.describe([('cast', None, 3)], True), 'Cast time -4%')

    def test_describe_should_name_the_element_once_when_given_an_element_that_is_also_a_race(self):
        self.assertEqual(sets.describe([('ele', 'Undead', 4)]), '+4% damage against the Undead element')

    def test_commands_should_scale_values_when_given_resistance_weight_and_cast_bonuses(self):
        self.assertEqual(sets.commands([('res', 'Curse', 20), ('weight', None, 500), ('cast', None, 3)]),
                         [(2, 'bResEff', 'Eff_Curse', 2000), (1, 'bAddMaxWeight', '0', 5000),
                          (1, 'bCastrate', '0', -3)])

    def test_describe_should_list_with_and_when_given_three_bonuses(self):
        self.assertEqual(sets.describe([('exp', None, 5), ('atk', None, 2), ('matk', None, 2)]),
                         'EXP +5%, ATK +2% and MATK +2%')


class BookTests(unittest.TestCase):
    def test_worn_cards_should_keep_regular_cards_up_to_level_50_when_given_area_sets(self):
        mobs = {1: {'Level': 50, 'Drops': [{'Item': 'A'}]}, 2: {'Level': 51, 'Drops': [{'Item': 'B'}]},
                3: {'Level': 70, 'Drops': [{'Item': 'C'}]}, 4: {'Level': 20, 'Class': 'Boss', 'Drops': [{'Item': 'C'}]}}
        cards = {'A': 4001, 'B': 4002, 'C': 4003}
        # A boss dropping card C at level 20 doesn't make C a Worn Album card; boss cards never are.
        self.assertEqual(books.worn_cards([([4001, 4002], []), ([4003], [4004])], mobs, cards), [4001])

    def test_settings_should_match_the_album_script_and_the_guide_when_given_album_txt(self):
        album = (books.ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
        self.assertIn('setarray $@AlbBook, %d, %d, %d, %d, %d;' % (books.PAGE, books.WORN, books.COLLECTOR, books.REGIONAL,
                                                                  books.REGIONAL_MORE), album)
        self.assertIn('$@AlbBookRoom = %d;' % books.REGIONAL_ROOM, album)
        self.assertIn('$@AlbPages = %d;' % books.PAGES, album)
        prices = re.search(r'setarray \$@AlbBookMarks, (\d+), (\d+), (\d+);', album).groups()
        guide = ' '.join((books.ROOT / 'portal/src/guides/album.md').read_text(encoding='utf-8').split())
        self.assertIn('binds %d pages' % books.PAGES, guide)
        self.assertIn('monsters up to level %d' % books.WORN_LEVEL, guide)
        self.assertIn("a Worn Album for %s, a Collector's Album for %s, and a Regional Album for %s" % (
            prices[0], prices[2], prices[1]), guide)

    def test_written_files_should_match_the_album_sets_when_called(self):
        stale = 'the card albums are stale: run python deploy/album/build.py'
        mobs = sets.bestiary.monsters()
        cards = {item['AegisName']: item['Id'] for db in ('db/re/item_db_etc.yml', 'db/import/item_db.yml')
                 for item in bonuses.load(db) if item.get('Type') == 'Card' and 'AegisName' in item}
        area_sets = sets.area_cards(sets.spawns_by_map(mobs), mobs, cards)
        self.assertIn(books.item_db_block(books.items()), books.ITEM_DB.read_text(encoding='utf-8'), stale)
        self.assertEqual(books.OUT.read_text(encoding='utf-8'), books.script(books.worn_cards(area_sets, mobs, cards)),
                         stale)

    def test_card_bonuses_should_leave_room_for_gear_when_the_album_is_full(self):
        # The server keeps this many entries of one bonus2 per character, and drops the rest without telling the player.
        header = (books.ROOT / 'src/map/pc.hpp').read_text(encoding='utf-8')
        most = int(re.search(r'#define MAX_PC_BONUS (\d+)', header)[1])
        script = (books.ROOT / 'npc/custom/album_bonuses.txt').read_text(encoding='utf-8')
        kinds = re.findall(r'S_Kind, 2, (b\w+), ', script)
        self.assertGreaterEqual(most, 50 + max(kinds.count(kind) for kind in kinds))

    def test_perfect_dodge_and_speed_should_be_capped_when_a_full_album_passes_what_the_server_takes(self):
        script = (books.ROOT / 'npc/custom/album_bonuses.txt').read_text(encoding='utf-8')
        groups = re.findall(r'S_Kind, 1, (bFlee2|bSpeedAddRate), 0, 1, 0, (\d),', script)
        self.assertEqual(groups, [('bFlee2', '3'), ('bSpeedAddRate', '4')])
        recount = (books.ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
        [caps] = re.findall(r'setarray \.@room\[1\], ([^;]*);', recount)
        self.assertEqual(caps.split(', '), ['$@AlbBonCap'] * 4)

    def test_spares_should_never_meet_the_loop_guard_when_the_bag_is_full_of_new_cards(self):
        """Each card of the later ID ranges takes up to 47 loop jumps to look up, and a script may take 2,048."""
        album = (books.ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
        for name, lifted in (('S_Rank', True), ('S_Salvage', True), ('S_Exchange', False)):
            body = re.search(rf'^{name}:\n(.*?)(?=^S_\w+:$)', album, re.S | re.M)[1]
            self.assertLess(body.index('freeloop(1);'), body.index('callsub S_Spares;'), name)
            self.assertEqual('freeloop(0);' not in body, lifted, name)

    def test_album_sets_should_give_each_map_its_own_area_set_when_called(self):
        # A Gold Map Star chest gives the Regional Album of the set its map's $@AlbMap_ variable names (stars.txt).
        script = (books.ROOT / 'npc/custom/album_sets.txt').read_text(encoding='utf-8')
        found, area = {}, None
        for line in script.splitlines():
            named = re.search(r'callfunc "F_AlbSet", \d+, "([^"]+)"', line)
            area = named[1] if named else area
            mapped = re.search(r'setd "\$@AlbMap_(\w+)", \$@AlbSets - 1;', line)
            if mapped:
                found[mapped[1]] = area
        self.assertEqual(found, {m: name for _, name, _, maps, _ in sets.AREAS for m in maps or []},
                         'album_sets.txt is stale: run python deploy/album/build.py')
        self.assertIn('getd("$@AlbMap_" + $@StarMaps$[.@i])',
                      (books.ROOT / 'npc/custom/stars.txt').read_text(encoding='utf-8'))

    def test_card_texts_should_name_their_set_when_this_servers_cards_share_a_combo(self):
        cards = {item['AegisName']: item['Id'] for item in bonuses.load('db/import/item_db.yml')
                 if item.get('Type') == 'Card' and 'AegisName' in item and 60000 <= item['Id'] < 70000}
        info = (books.ROOT / 'client-patch/SystemEN/itemInfo_C.lua').read_bytes().decode('cp949')
        texts = {int(entry[1]): entry[2] for entry in re.finditer(r'\n\t\[(\d+)\] = \{(.*?)\n\t\}', info, re.S)}
        combined = {cards[name] for entry in bonuses.load('db/import/item_combos.yml') for combo in entry['Combos']
                    if set(combo['Combo']) <= set(cards) for name in combo['Combo']}
        self.assertGreater(len(combined), 100)
        self.assertEqual([], sorted(card for card in combined if '"^2E8B57' not in texts.get(card, '')))

    def test_set_lines_should_name_cards_there_are_when_given_every_cards_text(self):
        info = (books.ROOT / 'client-patch/SystemEN/itemInfo_C.lua').read_bytes().decode('cp949').replace('\\', '')
        cards = set(re.findall(r'\bidentifiedDisplayName = "(.*?) Card"', info))
        lines = set(re.findall(r'\^2E8B57[^":]*? set, with the ([^":]*?) Cards?:', info))
        self.assertGreater(len(lines), 200)
        for line in lines:
            *some, last = line.split(', ')
            # the last two are joined by "and", which a card's own name can have in it as well
            pairs = [last.split(' and ', 1)] if ' and ' in last and last not in cards else [[last]]
            pairs += [last.rsplit(' and ', 1)]
            with self.subTest(line):
                self.assertTrue(set(some) <= cards and any(set(pair) <= cards for pair in pairs))

    def test_album_sets_should_leave_four_cards_for_bounties_when_given_the_rare_spawns(self):
        # F_CardBountyPick names four different cards, and may have only one started set to pick from.
        script = (books.ROOT / 'npc/custom/album_sets.txt').read_text(encoding='utf-8')
        spawns = (books.ROOT / 'npc/custom/bestiary_spawns.txt').read_text(encoding='utf-8')
        rare = set(re.findall(r'\$@BestRare\[(\d+)\] = 1', spawns))
        mobs = re.search(r'setarray \.@mob,([^;]+);', script)[1].replace(',', ' ').split()
        mob_of = dict(zip(mobs[::2], mobs[1::2]))
        short = {}
        rifts = len(sets.ACTS) + 1 + sets.GROUPS.index('Rift Collections')    # these are never picked
        for heading, name, count, cards in re.findall(
                r'"F_AlbSet", (\d+), "([^"]+)", "[^"]+", (\d+), \d+, \d+,([^;]+);', script):
            if int(heading) == rifts:
                continue
            regular = cards.replace(',', ' ').split()[:int(count)]
            common = [card for card in regular if mob_of[card] not in rare]
            if len(common) < 4:
                short[name] = common

        self.assertEqual(short, {})


if __name__ == '__main__':
    unittest.main()
