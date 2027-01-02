"""Draws the wiki's pictures (portal/src/wiki) from the client's files into deploy/generated/images/wiki, on your PC:
  python deploy/wiki/pictures.py [<client folder>] [<picture>...]
Then upload them with deploy/database/publish.sh. Who stands where comes from the server's scripts, so rerun it when a
map or an NPC in a picture changes.
"""
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'deploy'), str(ROOT / 'deploy/database'), str(ROOT / 'deploy/wiki')]
import client  # noqa: E402
import maps  # noqa: E402
from scene import Scene  # noqa: E402

OUT = ROOT / 'deploy/generated/images/wiki'
MINIMAP = '유저인터페이스\\map\\{}.bmp'
NPC = re.compile(r'^([\w@]+),(\d+),(\d+),\d+\t(?:script|duplicate\([^)]*\))\t([^\t]+)\t(\w+)', re.M)
SPROUT = '1080'     # $@GardenSprout in npc/custom/garden.txt
# What each trade's plants look like ripe: $@GardenLook there
RIPE = ['4_RED_FLOWER', '1084', '4_BLUE_FLOWER', '1915', '4_YELL_FLOWER', '1914']
DARK = '#5a3d00'
GOLD = '#ffd76a'


def npcs(*scripts):
    """{NPC's full name: (map, x, y, look)} in those files of npc/custom."""
    text = '\n'.join((ROOT / f'npc/custom/{name}.txt').read_text(encoding='utf-8') for name in scripts)
    return {name: (place, int(x), int(y), look) for place, x, y, name, look in NPC.findall(text)}


GARDEN = npcs('garden', 'garden_barrow', 'garden_giants', 'showpieces', 'visiting', 'lodgers', 'under_gardener')


NOTHING = Image.new('RGBA', (1, 1)), (0, 0)


class Pictures:
    def __init__(self, folder):
        self.client = client.Client(folder)
        self.monsters = self.client.monster_sprites()
        self.names = maps.read_table('resnametable.txt')

    def file(self, name):
        """The file the client opens for one of a map's files: a copied map shares some with the map it came from."""
        return self.names.get(name, name)

    def look(self, name):
        """Somebody standing, by an NPC's look as scripts write it (a monster's ID or a sprite's name), and where on
        that picture their cell is."""
        if name == 'CLEAR_NPC':    # nobody sees it in the game, though its sprite has a signpost in it
            return NOTHING
        sprite = '몬스터\\' + self.monsters[int(name)] if name.isdigit() else 'npc\\' + name.lower()
        image, left, top, _ = client.piece(self.client, 'data\\sprite\\' + sprite)
        return image, (-left, -top)

    def scene(self, place, x, y, across, people=(), labels=(), **camera):
        """A picture of the map around x, y. `people` are (x, y, look{, scale}) and `labels` (x, y, text, down),
        written that many pixels below the cell."""
        sprites = [(*self.look(look), at_x, at_y, *scale) for at_x, at_y, look, *scale in people]
        spots = [(*NOTHING, at_x, at_y) for at_x, at_y, *_ in labels]
        files = [self.file(f'{place}.{kind}') for kind in ('gat', 'gnd', 'rsw')]
        drawn = Scene(self.client, files, x, y, across, sprites + spots, **camera)
        image, feet = drawn.draw()
        for (_, _, text, down), (left, top) in zip(labels, feet[len(sprites):]):
            label(image, left, top + down, text)
        return image, feet, drawn.ground

    def spot(self, place, x, y, across, look, turn=0):
        """A picture of somebody on a map with a ring around them, and the map's own minimap in the corner."""
        image, [(left, top)], ground = self.scene(place, x, y, across, [(x, y, look)], turn=turn)
        draw = ImageDraw.Draw(image)
        for size, color in ((0, DARK), (1, GOLD), (2, GOLD), (3, GOLD), (4, DARK)):
            draw.ellipse((left - 48 - size, top - 34 - size, left + 48 + size, top + 20 + size), outline=color)
        minimap = self.file(MINIMAP.format(place)).split('\\')[-1].removesuffix('.bmp')
        small = self.client.minimap(minimap).resize((170, 170), Image.LANCZOS)
        width, height = ground.width * 2, ground.height * 2
        unit = 170 / max(width, height)
        dot_x = image.width - 180 + 85 + (x - width / 2) * unit
        dot_y = 10 + 85 - (y - height / 2) * unit
        draw.rectangle((image.width - 182, 8, image.width - 9, 181), fill='#10141c', outline='#d9dde6')
        image.paste(small, (image.width - 180, 10), small)
        draw.ellipse((dot_x - 6, dot_y - 6, dot_x + 6, dot_y + 6), fill='#ff4040', outline='white', width=2)
        return image


def label(image, x, y, text):
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype('arialbd.ttf', 16)
    draw.text((x, y), text, font=font, fill='white', stroke_width=3, stroke_fill='#1b2433', anchor='mm')


def standing(*names):
    """Those NPCs of the garden, as `people`."""
    return [(x, y, look) for _, x, y, look in (GARDEN[name] for name in names)]


def signs(**names):
    """Labels for those NPCs of the garden: {text: (its name, how far below its cell)}, with _ for a space."""
    return [(*GARDEN[name][1:3], text.replace('_', ' '), down) for text, (name, down) in names.items()]


def plots(first, last, looks):
    return [(*GARDEN[f'Planting Bed#gp{i}'][1:3], look) for i, look in zip(range(first, last + 1), looks)]


def greenhouse(art):
    shows = [name for name in GARDEN if re.search(r'#show\d$', name)]
    people = plots(0, 7, [SPROUT, '4_SOIL', SPROUT, RIPE[4], RIPE[5], RIPE[2], RIPE[1], RIPE[0]]) + standing(
        'Fennel#garden', 'Garden Chest#garden', 'Wheelbarrow#garden', 'Giants#garden', 'Sprinkler#garden',
        'Show Bench#garden', 'Guest Pot#pot', 'Slate#garden', *shows)
    labels = [(40, 50, 'Your first four plots', -95)] + signs(
        Fennel=('Fennel#garden', 14), Garden_Chest=('Garden Chest#garden', 14), Guest_pot=('Guest Pot#pot', 14),
        Slate=('Slate#garden', -48), Wheelbarrow=('Wheelbarrow#garden', 14), Sprinkler=('Sprinkler#garden', 20),
        Show_bench=('Show Bench#garden', 16), Giants=('Giants#garden', 14), East_door=('East Door#garden', 0))
    return art.scene('garden', 48, 47, 38, people, labels)[0]


def east_house(art):
    people = plots(8, 15, [RIPE[5], RIPE[4], SPROUT, '4_SOIL', RIPE[1], RIPE[2], SPROUT, RIPE[0]]) + [
        (*GARDEN['Cog#garden'][1:4], .5), (*GARDEN['Wick#garden'][1:4], .5), *standing('Box#garden')]
    labels = signs(Loam_plot=('Planting Bed#gp9', -95), Deep_plot=('Planting Bed#gp15', 14), Cog=('Cog#garden', 14),
                   Wick=('Wick#garden', 14), Box=('Box#garden', 14))
    return art.scene('garden', 136, 19, 26, people, labels)[0]


def wild(place, x, y, look, turn=0):
    return lambda art: art.spot(place, x, y, 26, look, turn)


# The pictures of the map walkthroughs: the script (npc/custom) and the NPC each one points at
PLACES = {
    'isle-cannon': ('drowned_isle', 'Cannon#is1'),
    'isle-teodor': ('drowned_isle', 'Pilgrim Teodor#is'), 'isle-maren': ('drowned_isle', 'Sister Maren#is'),
    'isle-comb': ('drowned_isle', 'Something Small#is0'), 'isle-pipe': ('drowned_isle', 'Something Small#is1'),
    'isle-whistle': ('drowned_isle', 'Something Small#is2'), 'isle-chest': ('drowned_isle', "Gunners' Chest#is0"),
    'isle-bundle': ('drowned_isle', "Pilgrim's Bundle#is1"),
    'temple-stand': ('drowned_temple', 'Choir Stand#tp'), 'temple-marit': ('drowned_temple', 'Old Marit#tp'),
    'temple-font': ('drowned_temple', 'Font#tf0'), 'temple-maren': ('drowned_temple', 'Sister Maren#tf'),
    'temple-box': ('drowned_temple', 'Collection Box#tc0'), 'temple-chest': ('drowned_temple', 'Chewed Chest#tc1'),
    'throne-maren': ('tyrants_throne', 'Sister Maren#tt'), 'throne-coffer': ('tyrants_throne', "King's Coffer#tt"),
    'heath-mabry': ('gallows_heath', 'Sexton Mabry'), 'heath-coffin': ('gallows_heath', "Rider's Coffin"),
    'heath-widow': ('gallows_heath', 'Widow Hatchell'), 'heath-lark': ('gallows_heath', 'Lark'),
    'moor-yarrow': ('cauldron_moor', 'Yarrow'), 'moor-pot': ('cauldron_moor', 'Cauldron#moor0'),
    'ford-imke': ('drowners_ford', 'Imke Teale'), 'ford-post': ('drowners_ford', 'Ferry Post#ford0'),
    'fields-isaura': ('weeping_fields', 'Keeper Isaura'), 'fields-corran': ('weeping_fields', 'Corran'),
    'fields-hester': ('weeping_fields', 'Hester'), 'fields-light': ('weeping_fields', 'The Light'),
    'shore-ottilie': ('nameless_shore', 'Namekeeper Ottilie'), 'shore-bell': ('nameless_shore', "Ship's Bell"),
    'shore-orla': ('nameless_shore', 'Gravedigger Orla'), 'shore-ned': ('nameless_shore', 'Old Ned'),
    'cathedral-ilse': ('ashen_cathedral', 'Sister Ilse#ab1'), 'cathedral-tam': ('ashen_cathedral', 'Brother Tam'),
    'cathedral-rope': ('ashen_cathedral', 'Bell Rope'),
    'city-ilse': ('damned_gate', 'Sister Ilse#dg1'), 'city-pettigrew': ('damned_gate', 'Pettigrew'),
    'city-fennick': ('damned_court', 'Fennick'), 'city-ysolde': ('damned_pit', 'Ysolde the Unbeaten'),
    'deep-ilse': ('burning_mine', 'Sister Ilse#bm1'), 'deep-gritt': ('burning_mine', 'Gritt'),
    'deep-bram': ('burning_forge', 'Bram'),
    'pale-ilse': ('pale_court', 'Sister Ilse#pt1'), 'pale-florian': ('pale_court', 'Prince Florian'),
    'pale-number': ('pale_court', 'Man with a Number'),
    'heights-orla': ('windscar_people', 'Skywarden Orla'), 'heights-tamsin': ('windscar_people', 'Tamsin'),
    'heights-idris': ('windscar_people', 'Idris'),
    'cloudbreak-hale': ('cloudbreak_people', 'Hale'), 'cloudbreak-kestrel': ('cloudbreak_people', 'Kestrel'),
    'cloudbreak-mira': ('cloudbreak_people', 'Mira'),
    'roost-veyra': ('roost_people', 'Veyra'), 'roost-latch': ('roost_people', 'Latch'),
    'rimeholt-brannoc': ('rimeholt_people', 'Brannoc'), 'rimeholt-rimesmith': ('act5_side', 'Rimesmith'),
    'rimeholt-reader': ('act5_side', 'Rune-Reader'),
    'valhall-sigrun': ('temple_people', 'Sigrun'), 'valhall-skald': ('act5_side', 'Skald'),
    'einherjar-sigrun': ('einherjar_people', 'Sigrun#ef0'), 'ember-sigrun': ('ember_people', 'Sigrun#er'),
    'ember-oswin': ('ember_people', 'Oswin'), 'ember-perrin': ('ember_people', 'Perrin#eh1'),
    'ember-tova': ('ember_people', 'Tova'),
    'gloam-pellam': ('gloam_debt', 'Pellam'), 'gloam-cuthbert': ('gloam_debt', 'Cuthbert#gd'),
    'gloam-ancel': ('gloam_debt', 'Brother Ancel#gm'), 'gloam-winifred': ('gloam_debt', 'Winifred Lowe#gm'),
    'gloam-dorothea': ('gloam_debt', 'Dorothea#gm'),
    'gloam-isolde': ('gloam_people', 'Isolde#gl'), 'gloam-rowan': ('gloam_people', 'Rowan#gw'),
    'gloam-winifred2': ('gloam_people', 'Winifred Lowe#gr'), 'gloam-jasper': ('gloam_people', 'Jasper#gh'),
    'throne-stone': ('tyrants_throne', 'Dry Stone#tt1'), 'throne-camp': ('tyrants_throne', 'Cold Fire#tc0'),
    'roots-embla': ('loose_roots', 'Embla#a6'), 'roots-egg': ('loose_roots', 'Egg#lr'),
    'roots-end': ('loose_roots', "Root's End#lr1"), 'roots-nest': ('loose_roots', 'Root Snare#sn24'),
    'vales-tree': ('two_vales', 'Leaning Tree#way0'), 'vales-half': ('two_vales', 'Half#tv'),
    'vales-stone': ('two_vales', 'Milestone#ms3'), 'ground-site': ('raising_ground', 'Site#rg0'),
    'ground-bell': ('raising_ground', 'Bell#rgt'), 'ground-tally': ('raising_ground', 'Tally#rg'),
    'drafts-pile': ('first_drafts', "The Worm's Pile#fd0"), 'drafts-margin': ('first_drafts', 'Margin#fd'),
    'drafts-jar': ('first_drafts', 'Worm in a Jar#fd'),
    'gnawed-small': ('gnawed_heart', 'Something Small#gh'), 'gnawed-picky': ('gnawed_heart', 'Picky Eater#gh'),
    'sea-halvard': ('standstill', 'Quaymaster Halvard#a6'), 'sea-otter': ('standing_sea', 'Otter#a6'),
    'sea-lantern': ('standing_sea', 'Lantern#sea0'), 'sea-overboard': ('standing_sea', 'Man Overboard#sea1'),
    'sea-lamp': ('standing_sea', 'Lamp#sea3'), 'tarry-liv': ('tarry', 'Liv#a6'),
    'tarry-painter': ('tarry', 'Painter#t12'), 'tarry-baker': ('tarry', 'Baker#t14'),
    'underwater-winkle': ('tale', 'Winkle#tale'), 'underwater-witch': ('tale', 'Somebody#tale'),
    'splash-cow': ('splash', 'The Cow#spl4'), 'splash-rope': ('splash', 'The Last Rope#spl'),
    'backwater-rain': ('backwater', 'First Rain#bk0'), 'backwater-pot': ('backwater', 'Flowerpot#bk'),
    'backwater-wheel': ('backwater', 'The Wheel#bk'), 'backwater-quay': ('backwater', 'Crane Hand#quay2'),
    'last-second-ladder': ('last_second', 'Stepladder::#ltspot0'),
    'last-second-page': ('last_second', 'Ruled Page::#ltspot1'),
    'last-second-wheel': ('last_second', 'Stuck Wheel::#ltspot2'), 'last-second-slate': ('last_second', 'Slate#gr'),
    'desk-toggle': ('vacancy', 'Toggle#a6'), 'desk-ajar': ('long_desk', 'Ajar#dg1'),
    'desk-biscuit': ('long_desk', 'The Last Biscuit#lb'), 'desk-board': ('long_desk', 'Red Piece#lb'),
    'folio-toggle': ('folio', 'Toggle#a6f'), 'folio-hem': ('folio', 'Hem#bo0'), 'folio-hush': ('folio', 'Hush#bo3'),
    'folio-returns': ('folio', 'Pile of Returns#a6'), 'folio-auction': ('folio', 'Going Once#au'),
    'underfoot-finders': ('underfoot', 'Finders#a6'), 'underfoot-button': ('underfoot', 'Something in the Dust#lt4'),
    'underfoot-pins': ('underfoot', 'Fidget#a6'), 'underfoot-slipper': ('underfoot', 'The Other Sock#a6'),
    'drawer-mothballs': ('drawer', 'Mothballs#a6'), 'drawer-blotter': ('drawer', 'Blotter#a6'),
    'drawer-note': ('drawer', 'Last Will#wl4'),
    'inkwell-after': ('inkwell', 'After You#a6'), 'inkwell-mona': ('inkwell', 'Mona#si0::InkSister0'),
    'inkwell-bell': ('inkwell', 'The Bell#a6'), 'inkwell-pen': ('inkwell', 'The Pen#a6'),
    'evenfall-nearly': ('anvil', 'Nearly There#a6'), 'evenfall-harbard': ('evenfall', 'Harbard#ev'),
    'evenfall-can': ('evenfall', 'Oil Can#ev'), 'evenfall-bettany': ('evenfall', 'Bettany#ev'),
    'hammermill-onemore': ('hammermill', 'One More#ml'), 'hammermill-hob': ('hammermill', 'Hob Groat#ml'),
    'small-country-feet': ('small_country', 'Mind Your Feet#sc'),
    'smithy-harbard': ('smithy', 'Harbard#sm'),
    'anvil-one-last-thing': ('last_anvil', 'One Last Thing#an'), 'anvil-nail': ('last_anvil', 'Bent Nail#1'),
    'anvil-harbard': ('last_blow', 'Harbard#lb'), 'anvil-door': ('evenfall', 'The Door#ev'),
    'house-fairplay': ('house_rules', 'Fair Play#hr'),
    'supper-harbard': ('supper', 'Harbard#tw'), 'bagot-bagot': ('bagot_lab', 'Bagot#bl'),
    'thor-dozer': ('thor_base', 'Private Dozer#tb'), 'thor-valve': ('thor_base', 'Valve 2#tbvalve1'),
    'places-liv': ('lantern_rise', 'Liv#pl'), 'places-crane': ('lantern_rise', 'Crane Hand#pl3'),
    'five-oddny': ('five_of_you', 'Oddny#fv'), 'five-gate': ('five_of_you', 'Gate#fvg1'),
    'tower-observation': ('thanatos_tower', 'Observation#tta'), 'tower-statue': ('thanatos_tower', 'Statue of Hatred#tta0'),
    'tower-thanatos': ('thanatos_tower', 'Thanatos#tt'),
    'glast-agneta': ('glast_fall', 'Sister Agneta#gf'), 'glast-stable': ('glast_fall', 'Stable Hand#gf'),
    'glast-knight': ('glast_fall', 'White Knight#gf'), 'glast-captain': ('glast_fall', 'Khalitzburg#gf'),
    'glast-king': ('glast_fall', 'King Schmidt#gf'), 'tomb-corbin': ('tomb_of_remorse', 'Corbin#tra'),
    'tomb-comfort': ('tomb_of_remorse', 'Comfort#tra0'), 'tomb-oath': ('tomb_of_remorse', 'Oath#tro2'),
    'tomb-grave': ('tomb_of_remorse', 'His Horse#trs4'), 'tomb-thanatos': ('tomb_of_remorse', 'Thanatos#tr')}


def pictures():
    """{picture: what draws it}."""
    all_of = {'fennel': lambda art: art.spot('market', *GARDEN['Fennel'][1:3], 26, GARDEN['Fennel'][3]),
              'greenhouse': greenhouse, 'east-house': east_house}
    bryony = npcs('mossgate')['Groundskeeper Bryony']
    all_of['bryony'] = lambda art: art.spot(*bryony[:3], 26, bryony[3])
    for name, spot in npcs('garden_finds').items():
        number = re.search(r'#wild(\d+)$', name)[1]
        all_of[f'wild-{number}'] = wild(*spot)
    for name, (script, person) in PLACES.items():
        all_of[name] = wild(*npcs(script)[person])
    # The bosses, by their sprites
    all_of['isle-gate'] = wild('a3_isle', 155, 225, '2474')
    all_of['temple-belfry'] = wild('a3_dun01', 220, 250, '1632')
    all_of['temple-devourer'] = wild('a3_dun02', 213, 90, '1301')
    all_of['throne-tyrant'] = wild('a3_dun03', 99, 93, '20118', 45)
    all_of['heath-king'] = wild('a4_fild01', 98, 138, '1290')
    all_of['moor-grandam'] = wild('a4_moor', 168, 166, '4_F_BABAYAGA')
    all_of['fields-barghest'] = wild('a4_fild02', 354, 142, '1106')
    all_of['ford-keeper'] = wild('a4_ford', 40, 152, '4_M_DEATH')
    all_of['shore-inkmaw'] = wild('a4_shore', 90, 106, '1144')
    all_of['cathedral-abbot'] = wild('a4_abbey01', 52, 44, '1377')
    all_of['cathedral-bishop'] = wild('a4_abbey02', 149, 240, '1871')
    all_of['city-turnkey'] = wild('a4_dun01', 192, 250, '1257')
    all_of['city-duchess'] = wild('a4_dun02', 186, 238, '1260')
    all_of['city-champion'] = wild('a4_dun03', 138, 146, '1163')
    all_of['deep-cart'] = wild('a4_fire01', 152, 84, '31817')
    all_of['deep-colossus'] = wild('a4_fire01', 46, 50, '1668')
    all_of['deep-wyrm'] = wild('a4_fire02', 172, 40, '2068')
    all_of['deep-emberlord'] = wild('a4_fire02', 140, 202, '1832')
    all_of['pale-chamberlain'] = wild('a4_dun04', 270, 95, '2923')
    all_of['pale-king'] = wild('a4_dun04', 192, 97, '1373')
    all_of['heights-owl'] = wild('a5_fild01', 352, 326, '30996')
    all_of['cloudbreak-strider'] = wild('a5_fild02', 82, 122, '1629')
    all_of['cloudbreak-stormwing'] = wild('a5_fild02', 201, 334, '1259')
    all_of['roost-clutchkeeper'] = wild('a5_wyrm01', 222, 192, '30894')
    all_of['roost-crowned'] = wild('a5_wyrm02', 178, 132, '30893')
    all_of['roost-elder'] = wild('a5_wyrm02', 100, 150, '30892')
    all_of['rimeholt-frostvein'] = wild('a5_ice01', 250, 228, '30881')
    all_of['rimeholt-prowler'] = wild('a5_ice02', 66, 160, '30882')
    all_of['rimeholt-shade'] = wild('a5_ice03', 90, 262, '30883')
    all_of['rimeholt-rimefang'] = wild('a5_ice03', 149, 190, '30889')
    all_of['valhall-warden'] = wild('a5_tem01', 302, 250, '30871')
    all_of['valhall-valkyrie'] = wild('a5_tem02', 212, 112, '30870')
    all_of['valhall-watcher'] = wild('a5_tem03', 222, 180, '30865')
    all_of['einherjar-ottar'] = wild('a5_forge', 147, 130, '30862')
    all_of['einherjar-warlord'] = wild('a5_forge', 140, 212, '30858')
    all_of['einherjar-queen'] = wild('a5_dun04', 48, 54, '30857')
    all_of['gloam-wolf'] = wild('a1_fild03', 206, 212, '30880')
    all_of['gloam-graves'] = wild('a1_man1l', 198, 64, '31837')
    all_of['gloam-gnasher'] = wild('a1_man2r', 62, 30, '31838')
    all_of['gloam-vane'] = wild('a1_man3l', 72, 142, '31839')
    all_of['ember-weaver'] = wild('a1_ember01', 256, 272, '1100')
    all_of['ember-tusker'] = wild('a1_ember01', 258, 62, '1310')
    all_of['ember-regent'] = wild('a1_ember02', 104, 199, '20678')
    all_of['ember-ashwing'] = wild('a1_ember03', 201, 176, '30849')
    all_of['ember-heartfire'] = wild('a1_ember03', 130, 130, '22682')
    all_of['vales-twain'] = wild('a6_vale1', 248, 204, '21996')
    all_of['ground-overseer'] = wild('a6_ground', 164, 181, '22363')
    all_of['drafts-master'] = wild('a6_draft', 180, 178, '21532')
    all_of['gnawed-gnawer'] = wild('a6_gnawed', 150, 274, '21980')
    all_of['sea-landfall'] = wild('a6_sea', 362, 290, '22178')
    all_of['tarry-finale'] = wild('a6_tarry', 211, 181, '20941')
    all_of['splash-aftershock'] = wild('a6_splash', 212, 186, '22495')
    all_of['backwater-someday'] = wild('a6_back', 150, 150, '3516')
    all_of['last-second-escapement'] = wild('a6_last', 120, 121, '21887')
    all_of['desk-front-runner'] = wild('a6_desk', 108, 116, '3181')
    all_of['folio-registrar'] = wild('a6_folio', 120, 56, '3253')
    all_of['underfoot-loose-end'] = wild('a6_under', 200, 292, '20933')
    all_of['drawer-picture'] = lambda art: art.spot('a6_drawer', 152, 200, 70, 'CLEAR_NPC')
    all_of['drawer-executor'] = wild('a6_drawer', 232, 150, '3628')
    all_of['inkwell-quorum'] = wild('a6_ink', 120, 96, '2443', 45)
    all_of['evenfall-weathercock'] = wild('a6_even', 182, 200, '1931')
    all_of['hammermill-menja'] = wild('a6_mill', 176, 157, '3630')
    all_of['small-country-mouser'] = wild('a6_small', 200, 196, '1261')
    all_of['smithy-odds'] = wild('a6_smith', 242, 62, '3200')
    all_of['anvil-the-end'] = wild('a6_end', 74, 50, '3449')
    all_of['house-house'] = wild('a6_house', 70, 70, '1244')
    all_of['supper-entertainment'] = wild('a6_table', 62, 45, '3073')
    all_of['bagot-remainder'] = wild('1@jorlab', 60, 69, '20928')
    all_of['thor-general'] = wild('1@tcamp', 42, 96, '2555')
    all_of['places-latecomer'] = wild('a6_street', 58, 53, '2921')
    all_of['five-overtime'] = wild('a6_wind', 56, 84, '31908')
    return all_of


if __name__ == '__main__':
    folder, *wanted = sys.argv[1:] or ['D:/Games/ClaudeRO']
    art = Pictures(folder)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in pictures().items():
        if not wanted or name in wanted:
            draw(art).save(OUT / f'{name}.webp', quality=82, method=6)
            print('Drew', name)
