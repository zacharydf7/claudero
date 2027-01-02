"""Plays the homunculus's script (client-patch/AI/AI.lua) on a small map, with a stand-in for the client and the server.
Needs Lua: python -m pip install lupa

Run with: python -m unittest discover -s deploy -p "test_*.py" """
import re
import unittest
from pathlib import Path

import homunculus

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'client-patch/AI/AI.lua'
SIZE = 60
ME, OWNER = 1, 2
VANILMIRTH, LIF, EIRA = 4, 1, 48
STAND, WALK, ATTACK, DEAD, HURT, CAST = 0, 1, 2, 3, 4, 8
MOVE_ORDER, ATTACK_ORDER, SKILL_ORDER, GROUND_ORDER, STANDBY_ORDER = 1, 3, 7, 8, 9


class Thing:
    def __init__(self, at, looks='', hp=0, target=0, kind=0):
        self.x, self.y = at
        self.looks, self.hp, self.target, self.kind = looks, hp, target, kind
        self.motion, self.motion_ends = STAND, 0

    def act(self, motion, until):
        self.motion, self.motion_ends = motion, until

    @property
    def at(self):
        return self.x, self.y


def apart(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


class World:
    """10 ticks a second. Everybody walks a cell in 150 ms and the homunculus hits once in 500 ms."""

    def __init__(self, kind=VANILMIRTH, walls=()):
        self.now, self.kind, self.walls = 0, kind, set(walls)
        self.things = {OWNER: Thing((30, 30)), ME: Thing((31, 30))}
        self.path, self.steps, self.next_step, self.next_hit = [], [], 0, 0
        self.deaf_until, self.rooted_until, self.orders, self.later = 0, 0, [], []
        self.hits, self.skills = {}, []
        self.lua = LuaRuntime(unpack_returned_tuples=True)
        for name in ('GetV', 'GetActors', 'GetTick', 'GetMsg', 'GetResMsg', 'IsMonster', 'Move', 'MoveToOwner',
                     'Attack', 'SkillObject', 'SkillGround'):
            self.lua.globals()[name] = getattr(self, name)
        self.lua.execute(SCRIPT.read_text(encoding='utf-8'))

    def add(self, at, looks='monster', hp=3, target=0, kind=0):
        self.things[len(self.things) + 1] = Thing(at, looks, hp, target, kind)
        return len(self.things)

    # What the client gives the script
    def GetV(self, what, who, *skill):
        thing = self.things.get(who)
        if what == 0:
            return OWNER
        if what in (1, 13):
            return thing.at if thing and thing.motion != DEAD else (-1, -1)
        if what == 14:
            return 9
        if what == 7:
            return self.kind if who == ME else thing.kind
        return {3: thing.motion, 5: thing.target}[what] if thing else -1

    def GetActors(self):
        near = [i for i, thing in self.things.items() if apart(thing.at, self.things[OWNER].at) <= 14]
        return self.lua.table(*near)

    def GetTick(self):
        return self.now + 5000000

    def GetMsg(self, _):
        return self.lua.table(*(self.orders.pop(0) if self.orders else [0]))

    def GetResMsg(self, _):
        return self.lua.table(*(self.later.pop(0) if self.later else [0]))

    def IsMonster(self, who):
        return int(self.things[who].looks != '')

    # What the server does with its requests
    def Move(self, _, x, y):
        if self.now >= max(self.deaf_until, self.rooted_until) and (path := self.route((x, y))):
            self.path = path

    def MoveToOwner(self, _):
        x, y = self.things[OWNER].at
        self.Move(ME, x - 1, y)

    def Attack(self, _, who):
        me, foe = self.things[ME], self.things[who]
        self.path = []
        if (foe.looks == 'npc' or foe.motion == DEAD or apart(me.at, foe.at) > 1
                or self.now < max(self.next_hit, self.rooted_until)):
            return
        self.next_hit = self.now + 500
        self.hits.setdefault(who, []).append(self.now)
        me.act(ATTACK, self.now + 300)
        if foe.looks == 'ghost':
            return
        foe.hp, foe.target = foe.hp - 1, ME
        foe.act(HURT if foe.hp else DEAD, self.now + 200 if foe.hp else 1e9)

    def SkillObject(self, _, level, skill, who):
        self.skills.append((level, skill, who))

    def SkillGround(self, _, level, skill, x, y):
        self.skills.append((level, skill, x, y))

    def route(self, goal):
        """The shortest way there, or nothing if it's blocked or longer than the server allows."""
        start = self.things[ME].at
        ways, frontier = {start: None}, [start]
        for _ in range(17):
            frontier = [ways.setdefault(cell, at) and cell for at in frontier
                        for cell in ((at[0] + i, at[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1))
                        if cell not in ways and cell not in self.walls and 0 <= min(cell) and max(cell) < SIZE]
            if goal in ways:
                path = [goal]
                while path[-1] != start:
                    path.append(ways[path[-1]])
                return path[-2::-1]
        return []

    def play(self, seconds, owner_walks=0):
        """Runs the map, and returns where the homunculus was at each tick. The owner walks that many cells east."""
        been, ends, owner = [], self.now + seconds * 1000, self.things[OWNER]
        owner_steps = [self.now + 150 * i for i in range(1, owner_walks + 1)]
        while self.now < ends:
            self.now += 100
            while owner_steps and owner_steps[0] <= self.now:
                owner_steps.pop(0)
                owner.x += 1
            owner.motion = WALK if owner_steps else STAND
            me = self.things[ME]
            if self.path and self.now >= self.next_step:
                (me.x, me.y), self.next_step = self.path.pop(0), max(self.next_step, self.now - 100) + 150
            for thing in self.things.values():
                if thing.motion_ends <= self.now and thing is not owner:
                    thing.motion = STAND
            if self.path:
                me.motion = WALK
            self.lua.globals().AI(ME)
            been.append(me.at)
        return been

    def dead(self, *who):
        return [i for i in who if self.things[i].motion == DEAD]


class HungerTests(unittest.TestCase):
    def test_homunculus_should_stay_when_it_starves_or_eats_too_much(self):
        """The server deletes one that has no loyalty left, for good."""
        source = (ROOT / 'src/map/homunculus.cpp').read_text(encoding='utf-8')
        food, hungry, less = (
            re.search(rf'^(?:int32 |static TIMER_FUNC\(){name}\b[^;]*?\{{.*?^\}}', source, re.M | re.S)[0]
            for name in ('hom_food', 'hom_hungry', 'hom_decrease_intimacy'))

        self.assertNotIn('hom_delete', food + hungry)
        self.assertIn('hom_decrease_intimacy', food)
        self.assertIn('hom_decrease_intimacy', hungry)
        self.assertEqual(re.findall(r'intimacy (>=?) value|intimacy = (\d+);', less), [('>', ''), ('', '1')])


def renewal(source):
    """What the renewal server compiles of a source file."""
    kept, inside = [], []
    for line in source.splitlines():
        directive = line.replace(' ', '').split('//')[0].rstrip()
        if directive.startswith('#if'):
            inside.append({'#ifdefRENEWAL': True, '#ifndefRENEWAL': False}.get(directive))
        elif directive == '#else':
            inside[-1] = None if inside[-1] is None else not inside[-1]
        elif directive == '#endif':
            inside.pop()
        elif False not in inside:
            kept.append(line)
    return '\n'.join(kept)


class OwnerShareTests(unittest.TestCase):
    def setUp(self):
        self.source = renewal((ROOT / 'src/map/status.cpp').read_text(encoding='utf-8'))

    def test_matk_should_count_the_owners_and_the_lockets_when_the_server_is_renewal(self):
        """Both sat in the part only a pre-renewal server compiles, so they stopped counting with the switch."""
        matk = re.search(r'^\tif\(flag\[SCB_MATK\]\) \{.*?^\t\}', self.source, re.M | re.S)[0]

        self.assertIn('status_hom_matk(', matk)

    def test_def_should_pass_99_when_the_server_is_renewal(self):
        share = re.search(r'^int32 status_calc_homunculus_\(.*?^\}', self.source, re.M | re.S)[0]

        self.assertIn('most = SHRT_MAX;', share)
        self.assertNotRegex(share, r'\b99\)')


    def test_status_should_keep_what_the_skills_of_a_homunculus_s_add_when_it_is_worked_out(self):
        """status_calc_misc sets ATK and MATK anew, so what was added before it was lost."""
        share = re.search(r'^int32 status_calc_homunculus_\(.*?^\}', self.source, re.M | re.S)[0]
        before, after = share.split('status_calc_misc(', 1)

        self.assertNotRegex(before, r'(batk|matk_min) \+=')
        self.assertEqual(len(re.findall(r'hom_checkskill\(hd, MH_', after)), 5)
        self.assertRegex(self.source, r'if \(bl\.type == BL_MOB \|\| bl\.type == BL_HOM\)')


class RateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = homunculus.rates()

    def test_rates_should_be_the_ones_the_areas_need_when_monsters_or_homunculi_change(self):
        self.assertEqual(homunculus.OUT.read_text(encoding='utf-8'), homunculus.text(self.rows),
                         'run python deploy/homunculus.py')

    def test_rates_should_never_fall_when_an_owner_levels(self):
        levels, hits, skills = zip(*self.rows)

        self.assertEqual(list(levels), sorted(set(levels)))
        self.assertEqual(list(hits), sorted(hits))
        self.assertEqual(list(skills), sorted(skills))

    def test_rates_should_raise_hits_and_magic_but_not_what_comes_back_when_a_homunculus_attacks(self):
        """A Thorned elite returns a fifth of each hit: with the raise in it, a homunculus would kill itself."""
        source = (ROOT / 'src/map/battle.cpp').read_text(encoding='utf-8')
        weapon, magic, back = (
            re.search(rf'^[^\n;]*\b{name}\([^;]*?\n?\{{.*?^\}}', source, re.M | re.S)[0]
            for name in ('battle_calc_weapon_attack', 'battle_calc_magic_attack', 'battle_do_reflect'))

        self.assertIn('wd.damage = wd.damage * battle_homunculus_rate(*src, *target, skill_id) / 100;', weapon)
        self.assertIn('ad.damage = ad.damage * battle_homunculus_rate(*src, *target, skill_id) / 100;', magic)
        self.assertIn('damage = damage * 100 / battle_homunculus_rate(*src, *target, skill_id);', back)
        self.assertIn('sce->val3 = (int32)(damage * 100 / battle_homunculus_rate(*src, *bl, skill_id));',
                      (ROOT / 'src/map/skill.cpp').read_text(encoding='utf-8'))


class ResearcherTests(unittest.TestCase):
    def test_researcher_should_name_each_kind_and_its_food_when_it_grows_one(self):
        """Its lists are in the order of the classes, from 6048 on."""
        script = (ROOT / 'npc/custom/market.txt').read_text(encoding='utf-8')
        names, kinds, food = (re.search(rf'setarray \.{name}, (.*?);', script, re.S)[1]
                              for name in (r'Name\$', r'Kind\$', 'Food'))
        ids = {name: int(number) for number, name in re.findall(
            r'- Id: (\d+)\s+AegisName: (\S+)', (ROOT / 'db/re/item_db_etc.yml').read_text(encoding='utf-8'))}
        grown = re.findall(r'- Class: (Eira|Bayeri|Sera|Dieter|Eleanor)\s.*?Food: (\S+)',
                           (ROOT / 'db/re/homunculus_db.yml').read_text(encoding='utf-8'), re.S)
        header = (ROOT / 'src/map/homunculus.hpp').read_text(encoding='utf-8')
        classes = re.search(r'MER_EIRA = 6048,(.*?)\};', header, re.S)[1]

        self.assertEqual(['EIRA', *re.findall(r'MER_(\w+)', classes)], [name.upper() for name, _ in grown])
        self.assertEqual(re.findall(r'"an? (\w+)"', names), [name for name, _ in grown])
        self.assertEqual(re.findall(r'"(\w+) \(', kinds), [name for name, _ in grown])
        self.assertEqual([int(item) for item in food.split(',')], [ids[item] for _, item in grown])


@unittest.skipUnless(LuaRuntime, 'needs Lua: python -m pip install lupa')
class HomunculusTests(unittest.TestCase):
    def test_homunculus_should_walk_all_around_its_owner_when_nothing_is_near(self):
        been = World().play(40)
        sides = {((x > 33) - (x < 27), (y > 33) - (y < 27)) for x, y in been}

        self.assertEqual(len(sides - {(0, 0)}), 8)
        self.assertLessEqual(max(apart(at, (30, 30)) for at in been), 8)

    def test_homunculus_should_stay_close_when_its_owner_walks(self):
        world = World()
        world.play(10)
        world.add((45, 34))

        been = world.play(4, owner_walks=27)

        self.assertLessEqual(max(apart(at, (30 + tick * 100 // 150, 30))
                                 for tick, at in enumerate(been, 1) if tick > 20), 7)

    def test_homunculus_should_hunt_the_whole_screen_when_its_owner_stands(self):
        world = World()
        foes = [world.add(at) for at in ((42, 42), (18, 30), (30, 18), (18, 42))]

        world.play(40)

        self.assertEqual(world.dead(*foes), foes)

    def test_homunculus_should_leave_an_npc_when_it_looks_like_a_monster(self):
        world = World()
        npc, foe = world.add((33, 30), 'npc'), world.add((22, 38))

        world.play(8)
        self.assertEqual(world.dead(foe), [foe])
        been = world.play(60)

        self.assertGreater(sum(apart(at, world.things[npc].at) > 1 for at in been), len(been) * .8)

    def test_homunculus_should_leave_its_owners_summon_when_others_keep_hurting_it(self):
        world = World()
        summon, foe = world.add((33, 30), 'npc'), world.add((22, 38))

        for _ in range(10):
            world.things[summon].act(HURT, world.now + 500)
            world.play(1)

        self.assertEqual(world.dead(foe), [foe])

    def test_homunculus_should_fight_something_else_when_what_attacks_its_owner_cannot_be_hit(self):
        world = World()
        world.add((31, 31), 'npc', target=OWNER)
        foe = world.add((38, 30))

        world.play(8)

        self.assertEqual(world.dead(foe), [foe])

    def test_homunculus_should_leave_a_monster_when_its_hits_do_nothing(self):
        world = World()
        ghost, foe = world.add((33, 30), 'ghost'), world.add((22, 38))

        world.play(30)

        self.assertEqual(world.dead(ghost, foe), [foe])

    def test_homunculus_should_leave_rimeholts_braziers_and_mirrors_when_it_hunts(self):
        mobs = (ROOT / 'db/import/mob_db.yml').read_text(encoding='utf-8')
        looks = [int(re.search(rf'Id: (\d+)\n    AegisName: {name}$', mobs, re.M)[1])
                 for name in ('COLD_BRAZIER', 'ICE_MIRROR')]
        world = World()
        props = [world.add((33, 30), hp=10 ** 6, kind=look) for look in looks]
        foe = world.add((22, 38))

        world.play(20)

        self.assertEqual(world.dead(foe), [foe])
        self.assertFalse(set(props) & set(world.hits))

    def test_homunculus_should_stay_on_what_attacks_its_owner_when_its_hits_do_nothing(self):
        world = World()
        ghost = world.add((31, 31), 'ghost', target=OWNER)

        world.play(40)

        hits = world.hits[ghost]
        self.assertLess(max(later - hit for hit, later in zip(hits, hits[1:])), 2000)

    def test_homunculus_should_leave_a_monster_when_it_cannot_get_there(self):
        world = World(walls=[(x, y) for x in range(33, 38) for y in range(28, 33) if apart((x, y), (35, 30)) == 2])
        walled, foe = world.add((35, 30), target=OWNER), world.add((22, 38))

        been = world.play(15)

        self.assertEqual(world.dead(walled, foe), [foe])
        self.assertGreater(len(set(been[-80:])), 5)     # and it's on patrol again

    def test_homunculus_should_hit_back_when_it_could_not_get_there_for_a_long_time(self):
        world = World(walls=[(x, y) for x in range(35, 40) for y in range(28, 33) if apart((x, y), (37, 30)) == 2])
        foe = world.add((37, 30), hp=100)
        world.play(180)
        world.things[foe].x, world.things[foe].target = 31, OWNER

        world.play(3)

        self.assertIn(foe, world.hits)

    def test_homunculus_should_get_to_one_attacker_when_it_cannot_get_to_the_others(self):
        cages = [(27, 27), (33, 27), (27, 33), (33, 33)]
        world = World(walls=[(x + i, y + j) for x, y in cages for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j])
        for cage in cages:
            world.add(cage, target=OWNER)
        foe = world.add((38, 30), target=OWNER)

        world.play(20)

        self.assertEqual(world.dead(foe), [foe])

    def test_homunculus_should_go_on_when_it_cast_something_on_the_way(self):
        world = World()
        foe = world.add((38, 30))
        world.play(.5)
        world.path, world.rooted_until = [], world.now + 2500
        world.things[ME].act(CAST, world.rooted_until)

        world.play(6)

        self.assertEqual(world.dead(foe), [foe])

    def test_homunculus_should_get_everything_when_it_could_not_move_for_a_while(self):
        world = World()
        foes = [world.add(at) for at in ((36, 30), (24, 30), (30, 36))]
        world.rooted_until = 5000

        world.play(15)

        self.assertEqual(world.dead(*foes), foes)

    def test_homunculus_should_walk_around_when_it_is_in_a_small_room(self):
        walls = [(x, y) for x in range(25, 36) for y in range(25, 36) if apart((x, y), (30, 30)) == 5]

        been = World(walls=walls).play(30)

        self.assertEqual(len({((x > 30) - (x < 30), (y > 30) - (y < 30)) for x, y in been} - {(0, 0)}), 8)

    def test_homunculus_should_ask_again_when_the_server_ignores_a_walk(self):
        world = World()
        foe = world.add((38, 30))
        world.deaf_until = 1000

        world.play(6)

        self.assertEqual(world.dead(foe), [foe])

    def test_homunculus_should_go_after_a_monster_when_it_steps_away_after_a_long_fight(self):
        world = World()
        foe = world.add((32, 30), hp=100)
        world.play(15)
        world.things[foe].x += 5
        moved = world.now

        world.play(3)

        self.assertGreater(world.hits[foe][-1], moved)

    def test_homunculus_should_turn_on_what_attacks_its_owner_when_it_is_hunting(self):
        world = World()
        calm = world.add((36, 30), 'ghost')
        world.play(2)
        foe = world.add((30, 31), target=OWNER)

        world.play(4)

        self.assertEqual(world.dead(calm, foe), [foe])

    def test_homunculus_should_only_defend_when_it_is_a_lif(self):
        world = World(LIF)
        calm, foe = world.add((33, 30)), world.add((27, 30), target=OWNER)

        world.play(10)

        self.assertEqual(world.dead(calm, foe), [foe])

    def test_homunculus_should_help_its_owner_when_it_is_a_lif(self):
        world = World(LIF)
        calm, foe = world.add((33, 30)), world.add((27, 30))
        world.things[OWNER].target = foe

        world.play(10)

        self.assertEqual(world.dead(calm, foe), [foe])

    def test_homunculus_should_hunt_when_it_is_a_homunculus_s(self):
        world = World(EIRA)
        foe = world.add((38, 38))

        world.play(10)

        self.assertEqual(world.dead(foe), [foe])

    def test_homunculus_should_only_follow_when_it_is_on_standby(self):
        world = World()
        foe = world.add((36, 30))
        world.orders = [[STANDBY_ORDER]]

        been = world.play(10)
        self.assertLessEqual(max(apart(at, (30, 30)) for at in been), 2)
        self.assertEqual(world.hits, {})
        world.orders = [[STANDBY_ORDER]]
        world.play(5)

        self.assertEqual(world.dead(foe), [foe])

    def test_homunculus_should_come_back_when_its_owner_is_far_away(self):
        world = World()
        foe = world.add((32, 30), hp=100)
        world.play(3)
        world.things[OWNER].x -= 15

        world.play(5)

        self.assertLessEqual(apart(world.things[ME].at, world.things[OWNER].at), 8)
        self.assertEqual(world.dead(foe), [])

    def test_orders_should_come_first_when_there_is_something_to_hunt(self):
        world = World()
        near, far = world.add((33, 30), hp=100), world.add((38, 30), hp=4)
        world.play(2)
        world.orders = [[ATTACK_ORDER, far]]
        world.later = [[MOVE_ORDER, 30, 36], [SKILL_ORDER, 5, 8013, near], [GROUND_ORDER, 3, 8041, 40, 30]]

        been = world.play(9)

        self.assertEqual(world.dead(near, far), [far])
        self.assertIn((30, 36), been)
        self.assertEqual(world.skills, [(5, 8013, near), (3, 8041, 40, 30)])

    def test_orders_should_be_carried_out_when_they_go_far_from_its_owner(self):
        for x in (46, 48):
            with self.subTest(x=x):
                world = World()
                world.orders = [[MOVE_ORDER, x, 30]]

                self.assertIn((x, 30), world.play(6))

    def test_attack_order_should_last_when_an_earlier_fight_with_it_was_interrupted(self):
        world = World()
        foe = world.add((32, 30), 'ghost')
        world.play(3)
        world.orders = [[STANDBY_ORDER]]
        world.play(5)
        world.orders = [[ATTACK_ORDER, foe]]
        ordered = world.now

        world.play(5)

        self.assertGreater(sum(hit > ordered for hit in world.hits[foe]), 7)

    def test_orders_should_be_dropped_when_they_cannot_be_carried_out(self):
        world = World(walls=[(50, 30)])
        npc, foe = world.add((33, 30), 'npc'), world.add((22, 38))
        world.orders = [[MOVE_ORDER, 50, 30]]
        world.later = [[ATTACK_ORDER, npc]]

        world.play(12)

        self.assertEqual(world.dead(foe), [foe])


if __name__ == '__main__':
    unittest.main()
