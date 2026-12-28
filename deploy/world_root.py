"""Writes portal/src/root.json, what the site's World Root tab needs from npc/custom/world_root.txt: the grounds' names,
and the letters by landing.

Rerun it after changing either there, from anywhere:
python deploy/world_root.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'npc/custom/world_root.txt'
OUT = ROOT / 'portal/src/root.json'


def strings(script, array):
    """The strings a script's setarray fills an array with."""
    return [json.loads(text) for text in
            re.findall(r'"(?:[^"\\]|\\.)*"', re.search(r'setarray %s,(.*?);\n' % re.escape(array), script, re.S)[1])]


def render():
    """root.json's text."""
    script = SCRIPT.read_text(encoding='utf-8')
    # The last ground is the garden, which has no floors of its own.
    return json.dumps({'grounds': strings(script, '$@RootGround$')[:-1], 'letters': strings(script, '$@RootLetter$[1]')},
                      indent=1, ensure_ascii=False) + '\n'


if __name__ == '__main__':
    OUT.write_text(render(), encoding='utf-8', newline='\n')
    print('%d letters' % len(json.loads(render())['letters']))
