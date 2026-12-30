"""Writes npc/custom/option_names.txt: the text the client shows for each random option the server defines
(db/import/item_randomopt_db.yml), as a format for sprintf, so the Refiner (npc/custom/refiner.txt) can list worn
bonuses at their refined values. The text comes from the client's addrandomoptionnametable.lub, which is keyed by
option name. When the import renames an option, its name in db/re/item_randomopt_db.yml is used instead, and options
past the official list use CLIENT_NAMES. It also writes the name of each bonus family in npc/custom/bonuses.txt, as
deploy/crafting/build.py reads them, for @lootfilter's keep list (npc/custom/commands.txt).

And it changes the client's other table of bonuses, EquipmentPropertiesOrder.lub, which names them in the chat when gear
goes on or comes off and in the Equipment Properties window: an official option that the import gives another effect gets
a row of its own there, with our text. The official row stays for the items that have the official bonus.

Rerun it from any directory after changing db/import/item_randomopt_db.yml, the client's name table or the families:
python deploy/options/build.py
"""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMPORT_DB = ROOT / 'db/import/item_randomopt_db.yml'
OFFICIAL_DB = ROOT / 'db/re/item_randomopt_db.yml'
NAME_TABLE = ROOT / 'client-patch/data/luafiles514/lua files/datainfo/addrandomoptionnametable.lub'
ENUM = NAME_TABLE.with_name('enumvar.lub')
OUT = ROOT / 'npc/custom/option_names.txt'
PROPERTIES = ROOT / 'client-patch/data/luafiles514/lua files/EquipmentProperties/EquipmentPropertiesOrder.lub'
PROPERTIES_BEGIN = '-- Our own bonuses, on official options (deploy/options/build.py)'
OFFICIAL_LAST = 256    # the client's own options. Those past them get no row yet: nobody has seen the client show one.
# Options whose text only changes the wording, or adds to the official effect, so the official row still fits.
SAME_BONUS = {'HEAL_MODIFY_PERCENT'}
WRONG_NAMES = {'ATTR_TOLERACE_SAINT'}    # the translation calls resistance to Holy one to Ghost
# How the table words the bonuses whose text has its number in the middle.
PROPERTY_TEXTS = {
    'Life leech: %d%% of damage dealt healed as HP': '{sym}{val}%#of damage dealt healed as HP',
    'HP +%d on each kill': '{sym}{val}#HP on each kill',
    'When hit, %d%% chance to cast Kyrie Eleison Lv 5 on yourself': '{sym}{val}%#chance to cast Kyrie Eleison Lv 5 '
                                                                    'on yourself when hit'}
# Options past the official list, which reuse client entries of another name for their text
CLIENT_NAMES = {255: 'DAMAGE_HIT_TARGET', 256: 'DAMAGE_HIT_USER'}

# The crafting page's builder, for the bonus families
_spec = importlib.util.spec_from_file_location('crafting_build', ROOT / 'deploy/crafting/build.py')
crafting_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(crafting_build)


def option_scripts(path):
    """Each option's ID and its script in an item_randomopt_db.yml, with the spaces evened out."""
    return {entry['Id']: ' '.join(entry.get('Script', '').split()) for entry in crafting_build.calc_build.body(path)}


def client_texts():
    """Each option's name in the client and the text it shows for it."""
    return dict(re.findall(r'\[EnumVAR\.(\w+)\[1\]\] = "([^"]*)"',
                           NAME_TABLE.read_text(encoding='utf-8', errors='replace')))


def property_text(text):
    """How EquipmentPropertiesOrder.lub words a bonus: its number first, then "#" and what it's for."""
    if text in PROPERTY_TEXTS:
        return PROPERTY_TEXTS[text], 'IncSign'
    if spell := re.fullmatch(r'Attacks have a %d%% (chance to cast .+)', text):
        return '{sym}{val}%%#%s when attacking' % spell[1], 'IncSign'
    if chance := re.fullmatch(r'%d%% (chance .+)', text):
        return '{sym}{val}%#' + chance[1].replace('%%', '%'), 'IncSign'
    plain = re.fullmatch(r'([^%]+) ([+-])%d(%%)?', text)
    if plain is None:
        raise SystemExit('PROPERTY_TEXTS needs "%s": its number is in the middle' % text)
    name, sign, percent = plain.groups()
    return '{sym}{val}%s#%s' % ('%' if percent else '', name), 'IncSign' if sign == '+' else 'DecSign'


def render_properties():
    """EquipmentPropertiesOrder.lub: the translation's file as it is, then our rows, which take their options away from
    its rows. After an update of the translation, copy the new file over it and run this again."""
    official_table = PROPERTIES.read_text(encoding='utf-8').split('\n' + PROPERTIES_BEGIN)[0]
    named = set(re.findall(r'rndOpt = EnumVAR\.(\w+)\[1\]', official_table))
    texts = client_texts()
    options = {int(option): name
               for name, option in re.findall(r'\t(\w+) = \{ (\d+), ', ENUM.read_text(encoding='utf-8'))}
    official, ours = option_scripts(OFFICIAL_DB), option_scripts(IMPORT_DB)
    rolled = {option for family in crafting_build.families() for option in family['options']}
    rows = []
    for option, script in sorted(ours.items()):
        name = options[option]
        if option > OFFICIAL_LAST or name in SAME_BONUS or (
                script == official.get(option) and name in named and name not in WRONG_NAMES):
            continue
        # What's on items nobody wears (catalysts and Waystones) and the mark of a corrupted item only lose the official
        # name. A weapon's element has no number to show.
        if (script != 'end;' or option in rolled) and '%d' in texts[name]:
            rows.append('\t{ EnumVAR.%s[1], "%s", SymbolPreset.%s },' % (name, *property_text(texts[name])))
        elif name in named:
            rows.append('\t{ EnumVAR.%s[1] },' % name)
    return official_table + '''
%s
local rows = {
%s
}
local ours = {}
for i = 1, #rows do
	ours[rows[i][1]] = true
end
for c = 1, #EquipmentPropertiesOrder do
	local order = EquipmentPropertiesOrder[c].order
	for i = 1, #order do
		if ours[order[i].rndOpt] then
			order[i].rndOpt = nil
		end
	end
end
local special = EquipmentPropertiesOrder[7].order
for i = 1, #rows do
	if rows[i][2] then
		special[#special + 1] = {
			name = rows[i][2],
			func = FunctionPreset.IncStat,
			val = ValuePreset.ExtParam,
			cond = GetExtParamConditionTable(10000 + rows[i][1]),    -- a stat no item has, so only the option matches
			sym = rows[i][3],
			rndOpt = rows[i][1]
		}
	end
end
''' % (PROPERTIES_BEGIN, '\n'.join(rows))


def option_names(path):
    """Each option's ID and its name (Option) in an item_randomopt_db.yml."""
    text = path.read_text(encoding='utf-8')
    return {int(i): name for i, name in re.findall(r'- Id: (\d+)\s+Option: (\w+)', text)}


def render():
    texts = client_texts()
    official = option_names(OFFICIAL_DB)
    lines = []
    for option, name in sorted(option_names(IMPORT_DB).items()):
        text = texts.get(name) or texts.get(official.get(option)) or texts.get(CLIENT_NAMES.get(option))
        if text is None:
            raise SystemExit('Option %d (%s) has no text in %s' % (option, name, NAME_TABLE.name))
        # HP and SP drain name a fixed share, which refining raises, so it becomes a second %d.
        lines.append('\t.Text$[%d] = "%s";' % (option, re.sub(r'drain \d+%%', 'drain %d%%', text)))
    families = ['\t.Family$[%d] = "%s";' % (i, family['name'])
                for i, family in enumerate(crafting_build.families())]
    return '''//===== Random option names ==================================
//= Generated by deploy/options/build.py from the client's option names
//= (client-patch/data/luafiles514/lua files/datainfo/addrandomoptionnametable.lub); rerun it rather than editing this.
//= .Text$[n] is option n's text as the client shows it, a format for sprintf. The Refiner (refiner.txt) reads it.
//= .Family$[f] is the name of bonuses.txt's family f, in the Affixes NPC's order. @lootfilter (commands.txt) reads it.
//============================================================
-	script	OptionNames	-1,{
OnInit:
%s
%s
	end;
}
''' % ('\n'.join(lines), '\n'.join(families))


def main():
    PROPERTIES.write_text(render_properties(), encoding='utf-8', newline='\r\n')
    text = render()
    OUT.write_text(text, encoding='utf-8', newline='\n')
    print('Wrote %d option names and %d family names to %s' % (text.count('\t.Text$['), text.count('\t.Family$['),
                                                                OUT.relative_to(ROOT)))


if __name__ == '__main__':
    main()
