"""Copies the clear times the live server logged into portal/src/calc/runs.json, which the pace simulation takes each
kind of run's length from. Each clear is a "Run cleared" line in the NPC log (F_DeepClear in npc/custom/instances.txt
and F_MemClear in npc/custom/memory_instances.txt). It reads the newest dump that deploy/testserver.sh saved on this PC,
never the server, and keeps nothing but the kind of run and its seconds. From anywhere, after a new dump:
python deploy/calc/clears.py
node portal/src/calc/paceReport.ts
"""
import gzip
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'portal/src/calc/runs.json'
DUMPS = Path(os.environ.get('CLAUDERO_TEST_DATA', Path.home() / 'claudero-test'))
CLEAR = re.compile(r"'Run cleared: (\w+) \w+, [^']*, (\d+) s'")


def clears(dump):
    """Each kind of run's seconds, from a dump's SQL."""
    found = {}
    for kind, seconds in CLEAR.findall(dump):
        found.setdefault(kind, []).append(int(seconds))
    return dict(sorted(found.items()))


def main():
    newest = max(DUMPS.glob('dump-*.sql.gz'))
    logged = clears(gzip.decompress(newest.read_bytes()).decode('utf-8', 'replace'))
    if not logged:
        raise SystemExit(f'{newest.name} has no logged clears: save a new one with deploy/testserver.sh dump')
    runs = json.loads(OUT.read_text(encoding='utf-8'))
    runs['logged'] = logged
    OUT.write_text(json.dumps(runs, indent=1) + '\n', encoding='utf-8')
    print(f'Wrote {OUT.relative_to(ROOT)}: {sum(map(len, logged.values()))} clears from {newest.name}')


if __name__ == '__main__':
    main()
