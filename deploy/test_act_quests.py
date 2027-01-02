"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import json
import re
import unittest
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('acts_build', ROOT / 'deploy/acts/build.py')
acts_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(acts_build)
_spec = importlib.util.spec_from_file_location('hunt_build', ROOT / 'deploy/hunt/build.py')
hunt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hunt)


def table(name):
    """One of the @act command's per-act quest counts (npc/custom/acts.txt), as a list from Act 1."""
    script = (ROOT / 'npc/custom/acts.txt').read_text(encoding='utf-8')
    return [int(n) for n in re.search(r'setarray \.%s\[1\], ([\d, ]+);' % name, script)[1].split(', ')]


class ActQuestTests(unittest.TestCase):
    def setUp(self):
        db = (ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8')
        self.ids = {int(i) for i in re.findall(r'^  - Id: (\d+)$', db, re.M)}

    def test_act_progress_should_count_every_main_quest_when_given_quest_db(self):
        for act, count in enumerate(table('Main'), 1):
            ids = acts_build.main_ids(act)
            self.assertEqual({i for i in self.ids if i in ids}, set(ids[:count]))

    def test_gone_quests_should_become_live_ones_when_a_quest_log_still_holds_them(self):
        # QuestsGone (acts.txt) works through them at login. A quest log can't load a quest without a row, and S_Pays
        # looks each of its quests up in the list: one that isn't there would end the script.
        gone = acts_build.gone()
        self.assertGreater(len(gone), 40)
        scripts = '\n'.join(path.read_text(encoding='utf-8') for path in (ROOT / 'npc/custom').glob('*.txt'))
        for quest, into in gone.items():
            with self.subTest(quest):
                self.assertIn(quest, self.ids)
                self.assertNotRegex(scripts, rf'checkquest\({quest}\) == -1')
                self.assertIn(into, {0, *self.ids} - {*gone})
        pays = re.search(r'callsub S_Pays, ([\d,\s]+);', scripts)[1].split(',')
        self.assertLessEqual({int(quest) for quest in pays[::2]}, {*gone})

    def test_merged_quests_should_keep_their_old_target_first_when_kills_are_already_counted(self):
        # A character's kills are saved by the target's place in the quest's row, not by its monster.
        firsts = {90006: 'A1_GIANT_DRAGONFLY', 90008: 'A1_DEADEYE_WARDEN', 90010: 'A1_CRYPT_WARDEN',
                  90012: 'A1_MOONLIT_LADY', 91023: 'A1_HEDGE_PIGLET', 91037: 'A1_SHRIEKROOT', 91040: 'A1_BLOODWING'}
        db = (ROOT / 'db/import/quest_db.yml').read_text(encoding='utf-8')
        self.assertEqual({quest: re.search(rf'- Id: {quest}\n.*\n    Targets:\n      - Mob: (\w+)', db)[1]
                          for quest in firsts}, firsts)

    def test_quest_variables_should_belong_to_one_script_when_given_custom_scripts(self):
        # A1Pilgrim, A4Open, A3Buyer and A3Done carry a character from one script's part of a quest to the other's.
        # QuestsGone (acts.txt) sets A1Seal and A1Pages for characters who were between two steps that are one now.
        # A2Vex counts what Vex Calloway owes a character all over Act 2. A6Signed and A6Carried go with Toggle's form,
        # which she hands out in Selvage, to the gods and things on the Long Desk. She also starts and ends What Did He
        # Lose? in Folio, and A6Seen, A6Took and A6Button are about the things that lie around Underfoot. Nearly There's
        # address in Selvage is looked for in Evenfall (A6Address), and Harbard's order there is made at the mill (A6Hired and
        # A6Iron). Liv counts Tarry's seconds from A6Since, which the Ghostwriter sets when he finishes her quest.
        # A4CityBox has a bit for each of the Damned City's boxes, which stand on three floors, and A4DeepBox for each
        # of the Burning Deep's, on two. The Pale Throne's quests are given in one script (pale_court.txt), and the
        # court counts for them in another (pale_throne.txt: A4Calls and A4Defied). Their last parts end in the
        # throne's instance (A4Heir) and at the Rider's Coffin on Gallows Heath (A4Wages). Orla counts the clouds that
        # windscar.txt charges somebody under (A5Storms), and Hale what happens to somebody on the Ridge: the Storm Eyes
        # that lose them (A5Unseen) and the flags they pass (A5Path), both in cloudbreak.txt. Perrin is found and thanked
        # in ember_people.txt, and walked home in ember_hollow.txt (A1Perrin). The Lady's Debt (gloam_debt.txt) goes on in
        # gloam_night.txt: the road Bran remembers (A1GlWolf) and the wedding (A1GlWed).
        shared = {'A1GlWed', 'A1GlWolf', 'A1Pages', 'A1Perrin', 'A1Pilgrim', 'A1Seal', 'A4CityBox', 'A4DeepBox', 'A4Calls', 'A4Defied',
                  'A4Heir', 'A4Wages', 'A4Open', 'A3Buyer', 'A3Done', 'A2Vex', 'A5Path', 'A5Storms', 'A5Unseen',
                  'A5Greed', 'A6Signed', 'A6Carried', 'A6Seen', 'A6Took', 'A6Button', 'A6Address', 'A6Hired', 'A6Iron',
                  'A6Since'}
        scripts = {}
        for path in (ROOT / 'npc/custom').glob('*.txt'):
            code = re.sub(r'//.*', '', path.read_text(encoding='utf-8'))
            for name in re.findall(r'(?<![.@$#\w\'"])(A\d[A-Z]\w*)\s*(?:[|+&-]=|=(?!=)|\+\+)', code):
                scripts.setdefault(name, set()).add(path.name)
        self.assertGreater(len(scripts), 40)
        self.assertEqual({name for name, files in scripts.items() if len(files) > 1}, shared)

    def test_quest_rewards_should_wait_for_room_when_a_script_gives_one(self):
        # A reward that doesn't fit is lost, and it's given once for each account. The cases of a switch share one check,
        # and so do both sides of an else.
        # F_QuestReward rolls one, and F_QuestChoice lets the player pick.
        found = 0
        for path in sorted((ROOT / 'npc/custom').glob('*.txt')):
            for body in re.split(r'(?m)^}$', path.read_text(encoding='utf-8')):
                checked = False
                for before in re.split(r'callfunc ?\(?"F_Quest(?:Reward|Choice)"', body)[:-1]:
                    found += 1
                    guard = re.search('"F_QuestRoom"|"F_SideDone"', before)
                    with self.subTest(path.name, quest=re.findall(r'completequest ([^;]+);', before)[-1:]):
                        self.assertTrue(guard or checked and re.search(r'\t(?:case |else\n)', before))
                    checked = checked or bool(guard)
        self.assertGreater(found, 40)

    def test_chest_keys_should_wait_for_room_when_a_finished_quest_gives_one(self):
        # A quest is finished once, so a key that doesn't fit then is lost.
        found = 0
        for path in sorted((ROOT / 'npc/custom').glob('*.txt')):
            for part in re.split(r'(?m)^(?:}|\S+:)$|^\t+(?:case .+|default):$', path.read_text(encoding='utf-8')):
                for before, after in pairwise(part.split('completequest ')):
                    # F_SideDone, which ends another quest, looks for room itself.
                    if not re.search(r'\bgetitem 6002[234]\b', after.split('"F_SideDone"')[0]):
                        continue
                    found += 1
                    with self.subTest(path.name, quest=after.split(';')[0]):
                        self.assertRegex(before, 'checkweight|F_QuestRoom')
        self.assertGreater(found, 5)

    def test_rewards_should_fit_when_somebody_has_just_the_room_that_the_script_asks_for(self):
        # F_QuestRoom asks for room for a unique and three other things.
        found = 0
        for path in sorted((ROOT / 'npc/custom').glob('*.txt')):
            for part in re.split(r'(?m)^(?:}|\S+:)$|^\t+(?:case .+|default):$', path.read_text(encoding='utf-8')):
                for after in re.split('completequest |"F_SideDone"', part)[1:]:
                    given = re.findall(r'\bgetitem ([^,;]+)', re.split(r'\b(?:close|break|return|end);', after)[0])
                    if not re.search('"F_(?:GetUnique|QuestReward)"', after) or not given:
                        continue
                    found += 1
                    with self.subTest(path.name, quest=after.split(';')[0]):
                        self.assertLessEqual(len(set(given)), 3)
        self.assertGreater(found, 10)
        room = (ROOT / 'npc/custom/acts.txt').read_text(encoding='utf-8')
        self.assertIn('return checkweight(.@heaviest, 1, 2601, 3);', room)

    def test_hats_should_take_what_their_own_act_drops_when_it_drops_anywhere_in_the_acts(self):
        hatter = (ROOT / 'npc/custom/hatter.txt').read_text(encoding='utf-8')
        listed = {name: re.sub(r'//.*', '', re.search(r'setarray \.%s,\s*(.*?);' % re.escape(name), hatter, re.S)[1])
                  for name in ('Where$', 'Mats$')}
        where, mats = ([row for row in re.findall(r'"([^"]*)"', rows)] for rows in listed.values())
        mobs = hunt.bestiary.monsters()
        drops = {}
        for at, spawns in hunt.spawn_table(mobs).items():
            act = re.match(r'a(\d)_(?!rift)', at)
            if act:
                drops.setdefault(act[1], set()).update(
                    drop['Item'].lower() for mob, _ in spawns for drop in mobs[mob].get('Drops') or [])
        names = {i: item['AegisName'].lower() for i, item in hunt.item_table()[0].items()}
        for act, recipe in zip(where, mats, strict=True):
            for item in map(int, recipe.split(',')[::2]):
                with self.subTest(act, item=names[item]):
                    self.assertTrue(names[item] in drops[act[-1]]
                                    or not any(names[item] in dropped for dropped in drops.values()))

    def test_fetch_quests_should_take_at_most_35_kills_when_hunting_the_monster_that_drops_most(self):
        mobs, settings = hunt.bestiary.monsters(), hunt.battle_settings()
        items, by_aegis = hunt.item_table()
        by_aegis = {name.lower(): i for name, i in by_aegis.items()}
        quests = {quest['Id']: quest for quest in hunt.load('db/import/quest_db.yml')}
        for act in json.loads((ROOT / 'portal/src/acts.json').read_text(encoding='utf-8'))['acts']:
            for quest in act['quests']:
                extra = {(drop.get('Mob'), by_aegis[drop['Item'].lower()]): drop['Rate']
                         for drop in quests[quest['id']].get('Drops') or []}
                for item, amount, *_ in quest.get('items') or []:
                    chances = [hunt.drop_rate(drop['Rate'], items[item], mob, False, settings)
                               + extra.get((mob['AegisName'], item), 0)
                               for mob in mobs.values() if mob.get('Class') != 'Boss' and mob['Id'] > 30000
                               for drop in mob.get('Drops') or [] if by_aegis.get(drop['Item'].lower()) == item]
                    if chances:
                        with self.subTest(quest['title'], item=items[item]['Name']):
                            most = 45 if quest['title'] == 'Paid in Full' else 35
                            self.assertLessEqual(amount * 10000 / max(chances), most)

    def test_act_progress_should_count_every_side_quest_when_given_quest_db(self):
        for act, count in enumerate(table('Side'), 1):
            ids = acts_build.side_ids(act)
            found = sorted(i for i in self.ids if i in ids)
            self.assertEqual(len(found), count)
            self.assertEqual(found[-1], ids[count - 1])


if __name__ == '__main__':
    unittest.main()
