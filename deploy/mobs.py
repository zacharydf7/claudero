"""How db/import/mob_db.yml's changes to a monster go together with its entry in db/re/mob_db.yml, for the builders."""
DROPS = ('Drops', 'MvpDrops')


def merged_drops(drops, changes):
    """A monster's drops after a later entry's: they add to the ones it has or, with an Index, take that one's place
    (MobDatabase::parseDropNode in src/map/mob.cpp)."""
    drops = list(drops or [])
    for change in changes or []:
        at = change.get('Index', len(drops))
        drops[at:at + 1] = [change]
    return drops


def update(mob, change):
    """Puts a later entry for the monster, which may have only a few fields, into its earlier one, `mob`."""
    mob.update(change, **{field: merged_drops(mob.get(field), change[field]) for field in DROPS if field in change})
