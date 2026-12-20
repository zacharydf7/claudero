"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import gzip
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUMPS = Path(os.environ.get('CLAUDERO_TEST_DATA', Path.home() / 'claudero-test'))
CARDS = ['card0', 'card1', 'card2', 'card3']
NAMED = {254, 255, 256}  # what card0 holds on a forged, brewed or pet item, whose other cards aren't item IDs


def known_items():
    """The item IDs in the databases the Renewal server loads."""
    return {int(n) for folder in ('db/re', 'db/import') for path in (ROOT / folder).glob('item_db*.yml')
            for n in re.findall(r'^  - Id: (\d+)', path.read_text(encoding='utf-8'), re.M)}


def held_items(dump):
    """(table, item ID) for each item and card in the dump's tables that hold items."""
    held = set()
    for table, columns in re.findall(r'^CREATE TABLE (?:IF NOT EXISTS )?`(\w+)` \(\n(.*?)^\)', dump, re.M | re.S):
        names = re.findall(r'^  `(\w+)`', columns, re.M)
        if 'nameid' not in names or 'card0' not in names:
            continue
        item, cards = names.index('nameid'), [names.index(card) for card in CARDS]
        for rows in re.findall(r'^INSERT INTO `%s` VALUES\n(.*?);$' % table, dump, re.M | re.S):
            for row in rows.split('\n'):
                values = row.strip('(),').split(',')
                held.add((table, int(values[item])))
                if int(values[cards[0]]) not in NAMED:
                    held.update((table, int(values[card])) for card in cards if values[card] != '0')
    return held


class ItemIdTests(unittest.TestCase):
    def test_held_items_should_read_items_and_cards_when_given_a_dump(self):
        dump = ('CREATE TABLE `storage` (\n  `id` int,\n  `nameid` int,\n  `card0` int,\n  `card1` int,\n  `card2` int,\n'
                '  `card3` int\n) ENGINE=x;\nINSERT INTO `storage` VALUES\n(1,61001,4001,0,0,0),\n(2,501,255,9,9,9);\n'
                'CREATE TABLE `char` (\n  `id` int\n);\nINSERT INTO `char` VALUES\n(7);\n')

        self.assertEqual(held_items(dump), {('storage', 61001), ('storage', 4001), ('storage', 501)})

    @unittest.skipUnless(any(DUMPS.glob('dump-*.sql.gz')), 'needs a dump saved by deploy/testserver.sh')
    def test_item_databases_should_hold_every_item_players_have_when_given_the_newest_dump(self):
        newest = max(DUMPS.glob('dump-*.sql.gz'))
        held = held_items(gzip.decompress(newest.read_bytes()).decode('utf-8', 'replace'))
        known = known_items()

        self.assertGreater(len(held), 1000)
        self.assertEqual(sorted(entry for entry in held if entry[1] not in known), [])


if __name__ == '__main__':
    unittest.main()
