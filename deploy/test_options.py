"""One test needs Lua: python -m pip install lupa

Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import unittest
from pathlib import Path

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

_spec = importlib.util.spec_from_file_location('options_build',
                                               Path(__file__).resolve().parent / 'options' / 'build.py')
options = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(options)


class OptionsTests(unittest.TestCase):
    def test_written_file_should_match_the_option_table_and_families_when_called(self):
        self.assertEqual(options.OUT.read_text(encoding='utf-8'), options.render(),
                         'npc/custom/option_names.txt is stale: run python deploy/options/build.py')

    def test_chat_names_should_be_the_ones_the_builder_writes_when_called(self):
        self.assertEqual(options.PROPERTIES.read_text(encoding='utf-8'), options.render_properties(),
                         'EquipmentPropertiesOrder.lub is stale: run python deploy/options/build.py')

    @unittest.skipUnless(LuaRuntime, 'needs Lua: python -m pip install lupa')
    def test_chat_names_should_be_our_own_for_every_bonus_on_gear_when_the_client_reads_them(self):
        lua = LuaRuntime()
        for path in (options.ENUM, options.PROPERTIES):
            lua.execute(path.read_text(encoding='utf-8'))
        shown = {}
        for category in lua.globals().EquipmentPropertiesOrder.values():
            for row in category.order.values():
                if row.rndOpt:
                    self.assertNotIn(row.rndOpt, shown, 'two rows name the same option')
                    shown[row.rndOpt] = row.sym[1] + row.name

        names = {ids[1]: name for name, ids in lua.globals().EnumVAR.items()}
        texts = options.client_texts()
        self.assertEqual([names[option] for option, script in options.option_scripts(options.IMPORT_DB).items()
                          if option <= options.OFFICIAL_LAST and script != 'end;' and '%d' in texts[names[option]]
                          and option not in shown], [])
        self.assertNotIn(245, shown, 'the "Corrupted" mark has no number, so it says nothing')
        self.assertEqual({option: shown[option] for option in (3, 31, 36, 149, 193, 233, 238, 243, 244, 250)}, {
            3: '+{sym}{val}#STR', 31: '+{sym}{val}%#Holy elemental resistance', 36: '+{sym}{val}%#Bash damage',
            149: '-{sym}{val}%#Damage from monsters', 193: '+{sym}{val}%#Resistance to every element',
            233: '+{sym}{val}%#chance to cast Fire Bolt Lv 5 when attacking', 238: '+{sym}{val}%#Shard Find',
            243: '+{sym}{val}%#Zeny Find', 244: '+{sym}{val}%#Item Find', 250: '-{sym}{val}%#Corrupted: Cast time'})


if __name__ == '__main__':
    unittest.main()
