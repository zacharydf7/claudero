"""Writes the SQL that moves the live database from pre-renewal to renewal, once, with the servers stopped:
- this server's cards and their foil and elite copies get their new IDs, as items, as socketed cards and wherever an
  account's records are kept by card;
- each character's and homunculus's EXP keeps its share of the level in renewal's EXP tables, and Paragon XP is a
  thirtieth, as its cost is (npc/custom/paragon.txt);
- each character gets a free stat and skill reset at its next login (RenewalReset, npc/custom/boons.txt).

It can't be run twice or undone, so back the database up first.

python renewal/convert.py > convert.sql
"""
import yaml

# Each moved ID range and how far it moves.
MOVES = ((4786, 4999, 59000), (32001, 32187, 31000), (74786, 74999, -1000), (75001, 75187, -2000), 
         (84786, 84999, -1000), (85001, 85187, -2000))
# The cards that moved have album bits 785 to 998 (F_CardBit in npc/custom/album.txt), and move past the second range's.
FIRST_BIT, LAST_BIT, BITS_MOVED, WORD = 785, 998, 999, 31
CARDS = ('card0', 'card1', 'card2', 'card3')
ITEM_TABLES = ('auction', 'cart_inventory', 'consign', 'gear_locker', 'guild_storage', 'guild_storage_log',
               'hall_storage1', 'hall_storage2', 'hall_storage3', 'inventory', 'locker1', 'locker2', 'locker3', 'locker4', 'locker5',
               'mail_attachments', 'picklog', 'storage')
ID_COLUMNS = (('consign_sale', 'nameid'), ('market', 'nameid'), ('restock', 'nameid'), ('sales', 'nameid'),
              ('hotkey', 'itemskill_id'), ('buyingstore_items', 'item_id'))


def moved(column):
    whens = ' '.join('WHEN `%s` BETWEEN %d AND %d THEN `%s` + %d' % (column, first, last, column, by)
                     for first, last, by in MOVES)
    return 'CASE %s ELSE `%s` END' % (whens, column)


def within(*columns):
    return ' OR '.join('`%s` BETWEEN %d AND %d' % (column, first, last)
                       for column in columns for first, last, _ in MOVES)


def exp_tables(path):
    """{(job name, 'BaseExp' or 'JobExp'): {level: EXP}}"""
    out = {}
    with open(path, encoding='utf-8') as file:
        for entry in yaml.safe_load(file)['Body']:
            for kind in ('BaseExp', 'JobExp'):
                for job, on in entry.get('Jobs', {}).items():
                    if on and kind in entry:
                        out.setdefault((job, kind), {}).update({row['Level']: row['Exp'] for row in entry[kind]})
    return out


# The classes of the live server's characters, by class ID.
JOBS = {0: 'Novice', 1: 'Swordman', 3: 'Archer', 4: 'Acolyte', 11: 'Hunter', 18: 'Alchemist', 4013: 'Assassin_Cross'}


def exp_shares():
    before, after = exp_tables('db/pre-re/job_exp.yml'), exp_tables('db/re/job_exp.yml')
    for class_id, job in JOBS.items():
        for kind, column, level_column in (('BaseExp', 'base_exp', 'base_level'), ('JobExp', 'job_exp', 'job_level')):
            for level, old in before[job, kind].items():
                new = after[job, kind].get(level, 0)
                yield ('UPDATE `char` SET `%s` = LEAST(FLOOR(`%s` * %.10f), %d) WHERE `class` = %d AND `%s` = %d;'
                       % (column, column, new / old, max(0, new - 1), class_id, level_column, level))


def homunculus_exp(path):
    with open(path, encoding='utf-8') as file:
        return {row['Level']: row['Exp'] for row in yaml.safe_load(file)['Body']}


def homunculus_shares():
    before, after = homunculus_exp('db/pre-re/exp_homun.yml'), homunculus_exp('db/re/exp_homun.yml')
    for level, old in before.items():
        yield 'UPDATE `homunculus` SET `exp` = FLOOR(`exp` * %.10f) WHERE `level` = %d;' % (after[level] / old, level)


def main():
    for table in ITEM_TABLES:
        columns = ('nameid',) + CARDS
        print('UPDATE `%s` SET %s WHERE %s;' % (table, ', '.join('`%s` = %s' % (c, moved(c)) for c in columns),
                                                within(*columns)))
    for table, column in ID_COLUMNS:
        print('UPDATE `%s` SET `%s` = %s WHERE %s;' % (table, column, moved(column), within(column)))

    # Records by item: card luck, finds and drops (the item is the index), and the bounties' cards (the value).
    # ORDER BY keeps a move downward from landing on a row that hasn't moved yet.
    keys = "(`key` = '#CardLuck' OR `key` LIKE '#Loot\\_%' OR `key` LIKE '#Drop\\_%' OR `key` LIKE '#DropX\\_%' " \
           "OR `key` LIKE '#DropM\\_%')"
    for first, last, by in MOVES:
        print('UPDATE `acc_reg_num` SET `index` = `index` + %d WHERE `index` BETWEEN %d AND %d AND %s '
              'ORDER BY `index` %s;' % (by, first, last, keys, 'DESC' if by > 0 else 'ASC'))
    print("UPDATE `acc_reg_num` SET `value` = %s WHERE `key` = '#CBCard' AND (%s);" % (moved('value'), within('value')))

    # The album's spares are kept by bit, and the album and the Collections log hold a bit for each card.
    print("UPDATE `acc_reg_num` SET `index` = `index` + %d WHERE `key` = '#AlbSpare' AND `index` BETWEEN %d AND %d "
          "ORDER BY `index` DESC;" % (BITS_MOVED, FIRST_BIT, LAST_BIT))
    for key in ('#AlbC', '#CollC'):
        print('CREATE TEMPORARY TABLE `moved` AS')
        print("SELECT r.account_id, b.bit + %d AS bit FROM acc_reg_num r JOIN (SELECT seq AS bit FROM seq_%d_to_%d) b "
              "ON r.`index` = b.bit DIV %d WHERE r.`key` = '%s' AND r.value & (1 << (b.bit %% %d));"
              % (BITS_MOVED, FIRST_BIT, LAST_BIT, WORD, key, WORD))
        # Clear the old bits, then set the new ones.
        for word in range(FIRST_BIT // WORD, LAST_BIT // WORD + 1):
            mask = sum(1 << (bit % WORD) for bit in range(FIRST_BIT, LAST_BIT + 1) if bit // WORD == word)
            print("UPDATE `acc_reg_num` SET `value` = `value` & ~%d WHERE `key` = '%s' AND `index` = %d;"
                  % (mask, key, word))
        print("INSERT INTO `acc_reg_num` (`account_id`, `key`, `index`, `value`) SELECT account_id, '%s', bit DIV %d, "
              "BIT_OR(1 << (bit %% %d)) FROM `moved` GROUP BY account_id, bit DIV %d "
              "ON DUPLICATE KEY UPDATE `value` = `value` | VALUES(`value`);" % (key, WORD, WORD, WORD))
        print('DROP TEMPORARY TABLE `moved`;')

    print('DELETE FROM `web_request`;')
    print("UPDATE `char_reg_num` SET `value` = `value` DIV 30 "
          "WHERE `key` IN ('ParagonXP', 'ParagonSeen', 'ParagonRested');")
    print('\n'.join([*exp_shares(), *homunculus_shares()]))
    print("REPLACE INTO `char_reg_num` (`char_id`, `key`, `index`, `value`) "
          "SELECT `char_id`, 'RenewalReset', 0, 1 FROM `char`;")


if __name__ == '__main__':
    main()
