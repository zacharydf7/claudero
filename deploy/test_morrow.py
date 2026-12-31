"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

from morrow.band import tunes
from test_forge import numbers
from test_long_desk import strings
from test_loose_roots import places
from test_skyfall import reachable

ROOT = Path(__file__).resolve().parents[1]
NPC = ROOT / 'npc/custom'
TOWN, BLOW, TUNES, ACT, EVEN = ((NPC / f'{name}.txt').read_text(encoding='utf-8')
                                for name in ('morrow', 'last_blow', 'band_tunes', 'act6', 'evenfall'))
MAP = 'a6_morrow'
ARRIVAL = tuple(map(int, re.search(rf'warp "{MAP}", (\d+), (\d+);', BLOW).groups()))
THINGS = places(MAP, TOWN + ACT)
JOBS, DAYS = 12, 5


class MorrowTests(unittest.TestCase):
    def test_places_should_be_reachable_when_given_everything_in_town(self):
        found = reachable(MAP, ARRIVAL)
        self.assertEqual([who for who, (x, y) in THINGS.items()
                          if not any((x + i, y + j) in found for i in (-1, 0, 1) for j in (-1, 0, 1))], [])
        self.assertIn(tuple(map(int, re.search(rf'savepoint "{MAP}", (\d+), (\d+);',
                                               (NPC / 'acts.txt').read_text(encoding='utf-8')).groups())), found)

    def test_places_should_have_room_between_them_when_everything_is_done(self):
        spots = list(THINGS.items())
        self.assertEqual([(one, other) for i, (one, a) in enumerate(spots) for other, b in spots[i + 1:]
                          if max(abs(a[0] - b[0]), abs(a[1] - b[1])) < 2], [])

    def test_each_job_should_be_complete_when_given_the_script(self):
        for name in ('Who', 'Job', 'Asks', 'Done', 'Opens'):
            self.assertEqual(len(strings(f'$@Mw{name}$[0]', TOWN)), JOBS, name)
        self.assertEqual([f'{who}#mw{job}' for job, who in enumerate(strings('$@MwWho$[0]', TOWN))],
                         re.findall(r'duplicate\(Worker\)\t([^\t]+)\t', TOWN))

    def test_each_day_should_leave_something_standing_when_given_the_script(self):
        things = strings('$@MwThing$[0]', TOWN)
        self.assertEqual([f'{thing}#mw{day}' for day, thing in enumerate(things)],
                         re.findall(r'duplicate\(Day\)\t([^\t]+)\t', TOWN))
        self.assertEqual((len(things), len(strings('$@MwDay$[0]', TOWN))), (JOBS * DAYS, JOBS * DAYS))

    def test_everybody_from_a_camp_should_wait_for_a_job_when_given_the_script(self):
        self.assertEqual(set(strings('$@MwKeeper$[0]', TOWN)), {who for who in THINGS if who.endswith('#a6m')})
        jobs = numbers('$@MwKeeps[0]', TOWN)
        self.assertEqual((len(jobs), max(jobs) < JOBS), (len(strings('$@MwKeeper$[0]', TOWN)), True))

    def test_the_band_should_know_the_music_of_every_area_when_the_music_changes(self):
        """If this fails, run deploy/morrow/band.py."""
        played = {act: [tune for _, tune in areas] for act, areas in tunes().items()}
        self.assertEqual({act: strings(f'$@BandTune{act}$[0]', TUNES) for act in played}, played)

    def test_the_site_should_count_the_same_mornings_when_given_the_script(self):
        site = (ROOT / 'portal/src/morrow.ts').read_text(encoding='utf-8')
        self.assertEqual(re.findall(r'"([^"]+)"', re.search(r'const JOBS = \[(.*?)\]', site, re.S)[1]),
                         strings('$@MwJob$[0]', TOWN))
        self.assertEqual(int(re.search(r'const MORNING = ([\d_]+);', site)[1].replace('_', '')), int(re.search(
            r'MORNING_EXP = (\d+);', (ROOT / 'src/map/pc.hpp').read_text(encoding='utf-8'))[1]))

    def test_early_riser_should_come_before_the_first_page_when_the_last_morning_is_given(self):
        body = TOWN.split('F_MorningGive\t{')[1]
        self.assertLess(body.index('achievementcomplete 290016'), body.index('next;'))


class LastBlowTests(unittest.TestCase):
    def test_guests_should_sit_at_the_table_when_there_is_supper(self):
        guests, table = strings('.@guest$[0]', BLOW), places('a6_even', EVEN)['Supper#ev']
        spots = places('a6_even', BLOW)
        self.assertEqual(set(guests), set(spots))
        self.assertEqual([who for who, at in spots.items() if max(abs(at[0] - table[0]), abs(at[1] - table[1])) > 8], [])
        self.assertLessEqual(set(strings('.@lives$[0]', BLOW)), set(places('a6_even', EVEN)))

    def test_guests_should_tell_what_harbard_heard_when_given_what_was_said(self):
        self.assertEqual([len(strings(f'$@Blow{name}$[0]', BLOW)) for name in ('Knew', 'Told')], [5, 5])
        self.assertIn('A6Word & 32 << .@k ? $@BlowKnew$[.@k] : $@BlowTold$[.@k]', BLOW)

    def test_harbard_should_be_reachable_when_he_comes_up_to_the_face(self):
        self.assertIn(places('a6_end', BLOW)['Harbard#lb'], reachable('a6_end', (112, 25)))


if __name__ == '__main__':
    unittest.main()
