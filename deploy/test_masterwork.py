"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import sys
import unittest
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent
ROOT = DEPLOY.parent
sys.path.insert(0, str(DEPLOY / 'power'))
_spec = importlib.util.spec_from_file_location('masterwork_build', DEPLOY / 'masterwork/build.py')
masterwork = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(masterwork)
_spec = importlib.util.spec_from_file_location('power_build', DEPLOY / 'power/build.py')
power = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(power)


class MasterworkTests(unittest.TestCase):
    def test_item_db_should_hold_what_the_builder_writes_when_called(self):
        text = (ROOT / 'db/import/item_db.yml').read_text(encoding='utf-8')
        self.assertIn(masterwork.item_db_block(), text, 'rerun python deploy/masterwork/build.py')

    def test_loot_should_list_every_masterwork_when_called(self):
        text = (ROOT / 'npc/custom/loot.txt').read_text(encoding='utf-8').replace('\r\n', '\n')
        self.assertIn(masterwork.npc_block(), text, 'rerun python deploy/masterwork/build.py')

    def test_guide_should_list_what_the_builder_writes_when_called(self):
        text = (ROOT / 'portal/src/guides/masterworks.md').read_text(encoding='utf-8')
        self.assertTrue(text.endswith(masterwork.guide_block()), 'rerun python deploy/masterwork/build.py')

    def test_power_should_hold_every_masterwork_step_when_called(self):
        text = (ROOT / 'npc/custom/power.txt').read_text(encoding='utf-8').replace('\r\n', '\n')
        for item_id, *_, requires, refine in masterwork.MASTERWORKS:
            with self.subTest(item_id=item_id):
                forms = [form_id for form_id, _ in masterwork.variants(item_id)[1:]]
                self.assertEqual(forms[1], forms[0] + 1)
                lines = ['\t.MwForm[%d] = %d;\n' % (item_id, forms[0])]
                lines += ['\t.MwBase[%d] = %d;\n' % (form_id, item_id) for form_id in forms]
                if refine:
                    lines.append('\tsetarray .MwRefines%d, %s;\n' % (item_id, power.step_powers(refine, {})))
                if any(piece == item_id for piece, _, _ in masterwork.PAIRS):
                    lines.append('\tsetarray .MwPairs%d, %s;\n' % (item_id, power.pair_powers(item_id, {})))
                if requires:
                    lines.append('\tsetarray .MwStats%d, %s;\n' % (item_id, power.step_powers(requires[1], {})))
                for line in lines:
                    self.assertIn(line, text, 'rerun python deploy/power/build.py')

    def test_script_lines_should_accept_any_form_of_the_partner_when_given_a_pair_piece(self):
        lines = masterwork.script_lines(67000, [], None, [], 'Might')
        self.assertEqual(lines[0], 'bonus bAtkRate,3;')
        self.assertEqual(lines[-1], 'if (isequipped(67009) || isequipped(67118) || isequipped(67119)) '
                                    '{ bonus bShortAtkRate,5; }')

    def test_npc_block_should_keep_colons_out_of_the_focus_menu_when_called(self):
        # The Artisan's select splits its choices on colons, which would shift every pick after one.
        foci = masterwork.npc_block().split('setarray .MwFocus$, ')[1].split(';')[0]
        self.assertEqual(foci.count('"'), 2 * len(masterwork.FORMS))
        self.assertNotIn(':', foci)

    def test_power_should_weigh_every_focus_when_called(self):
        for focus, (script, _) in masterwork.FOCI.items():
            with self.subTest(focus=focus):
                unknown = {}
                self.assertGreater(power.script_power(script, unknown), 0)
                self.assertEqual(unknown, {})

    def test_power_should_weigh_every_masterwork_bonus_when_called(self):
        # Power scores each step and pair bonus on its own, so every bonus in one has to be a plain bonus with a weight.
        for item_id, *_, inherent, requires, refine in masterwork.MASTERWORKS:
            steps = [bonuses for _, bonuses in (requires[1] if requires else []) + refine]
            steps += [bonuses for piece, _, bonuses in masterwork.PAIRS if piece == item_id]
            for script, _ in inherent + [bonus for bonuses in steps for bonus in bonuses]:
                with self.subTest(item_id=item_id, script=script):
                    statement = script.rstrip(';')
                    self.assertTrue(power.PLAIN.match(statement) or power.PLAIN2.match(statement))
                    unknown = {}
                    self.assertGreater(power.script_power(script, unknown), 0)
                    self.assertEqual(unknown, {})


if __name__ == '__main__':
    unittest.main()
