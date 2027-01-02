"""Makes the server's custom maps: copies of existing maps under new names, for areas of our own (see DESIGN.md).

A copy starts empty: no official NPCs, warps, monsters or quests are tied to its name. Run this after changing
CLONES; it rewrites, from db/map_cache.dat and the client tables in client-patch/data/:
- db/import/map_cache.dat and db/import/map_index.txt, the copies' walkable cells and map IDs on the server
- conf/maps_custom.conf, the list of maps the map server loads (imported by conf/map_athena.conf)
- the block between the markers in client-patch/data/resnametable.txt, which points the client at the original
  map's files (ground, cells, minimap), mapnametable.txt (the name shown) and mp3nametable.txt (the music)
- client-patch/data/luafiles514/lua files/mapskydata/mapskydata.lub: the official one (deploy/client/mapskydata.lub) with
  each copy given its original's sky, which would be black otherwise
A copy that has its own client-patch/data/<map>.rsw, .gat, .gnd or minimap uses that file instead of pointing at the
original's, and the server's cells come from its .gat.
The camps (a1_camp to a6_camp), the Market Square (market), Gloamhaven Manor (a1_man1l to a1_man3r), every field and
dungeon of Acts 1 to 5, from Greenwood Road (a1_fild01) to the Hall of the Slain (a5_dun04), Cauldron Moor (a4_moor),
Drowner's Ford (a4_ford), Emberfall (a1_ember01 to a1_ember03), the Glassfall (a2_glass01, a2_glass02 and a2_sealed),
the Tidefall (a3_tide01, a3_tide02 and a3_shrine), Soulfall (a4_soul01 to a4_crypt02), Skyfall (a5_isles, a5_coil,
a5_rime, a5_vault01 and a5_vault02), the Forge's Heart (a5_works, a5_beds and a5_heart), the Unmade (a6_roots, a6_vale1,
a6_vale2, a6_ground, a6_draft and a6_gnawed), the World Root (root_wood, root_sand, root_sea, root_still and root_end),
the Standstill (a6_sea, a6_tarry, a6_splash, a6_back and a6_last), the Vacancy (a6_desk, a6_folio, a6_under, a6_drawer,
a6_ink and a6_house), the Last Anvil (a6_even, a6_mill, a6_small, a6_smith, a6_anvil, a6_end and a6_table), Morrow
(a6_morrow), the rooms behind Harbard's drawings (a6_lady, a6_sunk, a6_tide, a6_list and a6_knock), the Proving Hall
(a6_prove), the Long Game (ws_board), the Blank Page (ws_blank), the Last Field (ws_field), the acts' instances (a1_deep
to a5_deep), the Ventures (a1_feast, a4_mines, dra_hoard, tou_ring, a2_caravan, a3_temple and a5_abbey), six Waystones
(ws_church to ws_geffen), the Reckoning Ring (a4_ring), the Gathering Garden (garden), the Training Grounds (drill_yard)
and the Lady's guest room (a1_guest) are maps of our own, built from official tiles and models. Their textures and
changed models are in the hubs, market, manor, fields, act1dun, act2 to act5dun, ember, glass, tide, soul, sky, forge,
unmade, root, still, vacant, anvil, blank, deep, venture, star, side and moor folders of texture/ and model/. All but
the manor take only their music, unless they have a track, and their sky, unless SKIES gives them another, from the map
they're listed as a copy of. The minimaps of the official 1@gl_prq, 1@spa2, 1@tcamp, 1@jorlab and 1@thts to 8@thts,
which the client has none for, are drawn from their grounds' textures, and so is un_bunker's, from above."""
import struct
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FIRST_INDEX = 1500  # map IDs of the copies, past the official ones in db/map_index.txt

# Memory Rifts (npc/custom/rifts.txt, deploy/rifts.py): copies of the official maps that the pre-renewal spawn files
# fill with at least 20 monsters, leaving out the novice, job change, quest and prison maps. Each is in the act that
# suited its monsters' average level before renewal raised many of them. Each act's copies are named a<act>_rift<number> by their place
# here, except that Prontera's south field keeps the name a1_rift it had first. Characters save the map they're on, so
# add new maps at the end of an act's list. The keys past the acts are the third-class bands' rifts (BAND_RIFTS), which
# copy maps that only renewal fills.
RIFTS = {
    1: """prt_fild08 gef_fild00 gef_fild07 pay_fild03 prt_fild05 prt_fild06 yuno_fild04 gef_fild04 moc_fild07
        moc_fild12 prt_fild01 moc_fild01 prt_fild00 prt_sewb1 prt_fild02 prt_fild09 gef_fild01 pay_fild04 pay_fild08
        ra_fild11 ra_fild12 ein_fild08 moc_fild02 prt_fild04 prt_sewb2 cmd_fild07 moc_pryd01 pay_dun00 prt_fild07
        yuno_fild01 yuno_fild03 mjo_dun01 anthell01 gef_fild09 pay_fild01 pay_fild06 prt_sewb3 iz_dun00 moc_fild18
        moc_fild20 ein_fild10 gef_fild13 iz_dun01 mjolnir_07 prt_maze01 anthell02 cmd_fild09 mjolnir_06 prt_fild10
        ra_fild13 ve_fild01 yuno_fild05 mjolnir_01 mjolnir_04 mjolnir_09 prt_fild03 prt_sewb4 ayo_fild01 ein_fild09
        moc_fild13 pay_fild07 prt_maze02 ein_fild07 gef_fild02 mjolnir_11 orcsdun01 pay_fild02 pay_fild05 pay_fild09
        treasure01 gef_fild03 lhz_fild02 moc_fild03 xmas_dun01 beach_dun3 gef_fild11 mjolnir_02 moc_fild11
        mosk_fild02 ra_fild08 yuno_fild09 gef_dun00 gef_fild05 hu_fild06 xmas_fild01 yuno_fild02 cmd_fild06 iz_dun02
        lhz_fild01 mjolnir_10 mjolnir_12 moc_fild17 pay_dun02 ve_fild02 mjo_dun02 mjolnir_08 pay_dun03 gef_fild10
        pay_dun01 prt_fild11 gef_fild08 orcsdun02 cmd_fild01 ein_fild03 gon_fild01 in_sphinx1 iz_dun03 lhz_fild03
        moc_fild16 ve_fild04 cmd_fild05 glast_01 lou_fild01 mjolnir_05 um_fild04 ve_fild03 cmd_fild04 in_sphinx2
        moc_pryd02 prt_maze03 ve_fild07 ama_fild01 gef_fild12 mjolnir_03 cmd_fild02 gef_dun03 pay_fild10 ra_fild04
        ra_fild10 cmd_fild08 gef_dun01 mjo_dun03 yuno_fild12 ra_fild07 um_fild02 yuno_fild10 ayo_fild02 gef_fild06
        pay_dun04 xmas_dun02
        """.split(),
    2: """treasure02 ein_fild04 hu_fild03 mosk_dun01 um_fild01 moc_pryd03 ein_dun01 um_dun01 ama_dun01 ayo_dun01
        gef_dun02 in_sphinx3 ra_fild03 ra_fild06 gon_dun01 hu_fild04 hu_fild05 gl_sew01 hu_fild02 hu_fild07
        odin_tem01 ra_fild09 yuno_fild08 alde_dun01 gl_chyard ice_dun01 iz_dun04 lhz_dun01 moc_pryd04 mosk_dun02
        ein_fild06 um_dun02 ama_dun02 ein_fild05 lou_dun01 moc_pryd05 mosk_dun03 niflheim um_fild03 alde_dun04
        gef_fild14 gon_dun02 ra_fild05 yuno_fild11 alde_dun03 lou_dun02 yuno_fild07 beach_dun2 ve_fild05 ayo_dun02
        gl_in01 ein_fild01 gl_church gl_sew02 pay_fild11 c_tower1 cmd_fild03 gl_knt01 gl_step alde_dun02 nif_fild01
        odin_tem03 tur_dun01 c_tower2 gon_dun03 ice_dun02 ra_fild02 ein_fild02 hu_fild01 ice_dun03 tha_t01 thor_v02
        yuno_fild06 gl_prison gl_prison1 ra_fild01 gl_cas01 gl_sew03 gl_sew04 in_sphinx5 moc_pryd06
        """.split(),
    3: """lou_dun03 mag_dun01 c_tower3 gl_knt02 in_sphinx4 tha_t02 gld_dun02 ra_san01 ein_dun02 gl_dun01 nif_fild02
        ra_san02 tha_t04 abyss_01 c_tower4 gl_cas02 lhz_dun02 nameless_n odin_tem02 tha_t03 ama_dun03 gl_dun02
        gld_dun03 ra_san03 beach_dun gld_dun01 tha_t06 tur_dun02 kh_dun01 tha_t05 mag_dun02 kh_kiehl01 abbey01
        abyss_02 gld_dun04 ra_san04 ra_san05 kh_dun02 tur_dun03 tur_dun04 abyss_03 gefenia01 gefenia03 gefenia04
        """.split(),
    4: """gefenia02 arug_dun01 juperos_02 tha_t07 tha_t08 moc_fild21 tha_t09 abbey02 tha_t10 juperos_01 tha_t11
        tha_t12 thor_v01 man_fild01 schg_dun01 abbey03 jupe_core nyd_dun01 spl_fild02
        """.split(),
    5: """lhz_dun03 thor_v03 spl_fild01 moc_fild22 man_fild02 man_fild03 spl_fild03
        """.split(),
    6: """dic_dun01 dic_dun02 dic_dun03 dic_fild01 dic_fild02 bif_fild01 bif_fild02 rockmi1 ba_maison ba_bath
        """.split(),
    7: """c_tower3_ verus02 ba_lost ver_eju sp_rudus2 sp_rudus3 ba_2whs01 ba_2whs02
        """.split(),
    8: """gw_fild01 gl_cas01_ gw_fild02 ein_dun03 ba_pw03
        """.split(),
    9: """oz_dun02 sp_rudus4 nif_dun01 amicitia1 amicitia2 nif_dun02 for_dun01 for_dun02
        """.split(),
    10: """ma_dun01 ma_fild01 ma_fild02 iz_dun05 sp_os sp_rudus gl_chyard_
        """.split(),
    11: """gld_dun01_2 gld_dun02_2 gld_dun03_2 gld_dun04_2 gld2_pay gld2_prt gld2_gef ba_pw01 ba_pw02 verus01 verus03
        ecl_fild01 lhz_dun04 prt_prison gl_cas02_ un_bunker c_tower2_
        """.split(),
}
# Each band's rift: the act whose camp guide opens it, and the band's name. They're in the order they were added, since a
# rift's number is saved (RiftReach, $RiftFeatured$). Emberfall's is the Glassfall's too.
BAND_RIFTS = {6: (3, "The Tidefall"), 7: (5, "Skyfall"), 8: (5, "The Forge's Heart"), 9: (6, "The Unmade"),
              10: (1, "Emberfall"), 11: (4, "Soulfall")}
# The names of rift maps that the client's own table leaves out, or that don't say which map it is there: the four guild
# dungeons' second floors share one, and Glastheim's castle is only "Corridor F2".
RIFT_TITLES = {"ba_maison": "Varmundt's Mansion Garden", "ba_bath": "Varmundt's Great Bath",
               "ba_lost": "Lost Farm", "ba_2whs01": "Second Warehouse F1", "ba_2whs02": "Second Warehouse F2",
               "gw_fild01": "Gray Wolf Forest 1", "gw_fild02": "Gray Wolf Forest 2", "gl_cas01_": "Glast Heim Abyss",
               "ein_dun03": "Einbech Mine F3", "ba_pw03": "Magic Power Plant",
               "oz_dun02": "Oz Labyrinth F2", "sp_rudus4": "Rudus, Experiment Waste Disposal F4",
               "nif_dun01": "Niflheim Dungeon F1", "amicitia1": "Amicitia General Lab",
               "amicitia2": "Amicitia General Lab F2", "nif_dun02": "Niflheim Dungeon F2",
               "for_dun01": "Forgotten Time Zone 1", "for_dun02": "Forgotten Time Zone 2",
               "gld_dun01_2": "Baldur Guild Dungeon F2", "gld_dun02_2": "Luina Guild Dungeon F2",
               "gld_dun03_2": "Valkyrie Guild Dungeon F2", "gld_dun04_2": "Britoniah Guild Dungeon F2",
               "ba_pw01": "Magic Power Plant F1", "ba_pw02": "Sewage Treatment Plant",
               "gl_cas02_": "Nightmare Glastheim F2"}
# Rift maps that keep their pre-renewal monsters and warps (deploy/rifts.py): renewal leaves them without spawns, or, for
# ra_fild10 and ra_fild11, fills them with monsters far too strong for Act 1's rift.
CLASSIC = ['cmd_fild05', 'ein_fild01', 'ein_fild10', 'gef_fild12', 'gef_fild13', 'gef_fild14', 'hu_fild03', 'hu_fild07',
           'pay_fild05', 'pay_fild11', 'ra_fild02', 'ra_fild07', 'ra_fild09', 'ra_fild10', 'ra_fild11', 'ra_fild13',
           'um_dun01', 'um_dun02', 've_fild05', 'yuno_fild05', 'yuno_fild10']


def rift_name(act, i):
    if act in BAND_RIFTS:
        home = BAND_RIFTS[act][0]
        # An act's own rift is the first. Act 6 has none, since 6 is the Tidefall's rift.
        nth = (home not in BAND_RIFTS) + sum(BAND_RIFTS[band][0] == home for band in range(6, act + 1))
        return f"a{home}_rift{nth}_{i:02d}"
    return "a1_rift" if (act, i) == (1, 0) else f"a{act}_rift{i:03d}"


def rift_clones(pool):
    return [(rift_name(pool, i), source, None, None) for i, source in enumerate(RIFTS[pool])]


def rift_title(source, shown):
    """A rift map's name in the client, whose own names are shown (mapnametable.txt)."""
    return RIFT_TITLES.get(source) or shown[f"{source}.rsw"]


# (map, copy of, name shown in the client, or None for "Memory Rift: " plus the original's name, music: a track in
# the client's BGM folder, or None for the original's).
# The client has many tracks that pre-renewal never plays, from later episodes' maps. The server's own tracks (evermore_*)
# ship in client-patch/BGM/.
CLONES = [
    ("a1_camp", "pay_arche", "Hunter's Rest", "evermore_a1_hunters_rest"),
    ("a1_fild01", "pay_fild08", "Greenwood Road", "evermore_a1_road_ahead"),
    ("a1_fild02", "pay_fild01", "Spore Hollow", "evermore_a1_spore_hollow"),
    ("a1_den", "orcsdun01", "Rotwood Den", "evermore_a1_rotwood_den"),
    ("a1_fild03", "pay_fild02", "Wolfrun Hills", "evermore_a1_territory_of_the_wolf"),
    ("a1_fild04", "pay_fild07", "Haunted Woods", "evermore_a1_haunted_woods"),
    # The Moonlit Hollows' first three floors share a track, and the Moonlit Lady's court has its own.
    ("a1_dun01", "bra_dun02", "Moonlit Hollows F1", "evermore_a1_moonlit_hollows"),
    ("a1_dun02", "lou_dun01", "Moonlit Hollows F2", "evermore_a1_moonlit_hollows"),
    ("a1_dun03", "lou_dun02", "Moonlit Hollows F3", "evermore_a1_moonlit_hollows"),
    ("a1_dun04", "lou_dun03", "Moonlit Hollows F4", "evermore_a1_moonlit_lady"),
    # The Lady's guest room (#203), opened by her Moonlit Invitation. Our own: a pavilion in her lake.
    ("a1_guest", "ama_in02", "The Lady's Guest Room", "evermore_a1_moonlit_lady"),
    # Act 2, in the desert: a frontier town, canyon fields and a buried sun temple reached through volcanic caves.
    ("a2_camp", "harboro1", "Dunewatch", "evermore_a2_dunewatch"),
    ("a2_fild01", "rockrdg1", "Sunscorch Flats", "evermore_a2_sunscorch_flats"),
    ("a2_crypt", "abbey03", "Embalmer's Crypt", "evermore_a2_embalmers_crypt"),
    ("a2_fild02", "ve_fild04", "Chittering Canyon", "evermore_a2_chittering_canyon"),
    ("a2_hive01", "dic_dun01", "The Burrow F1", "evermore_a2_burrow"),
    ("a2_hive02", "dic_dun02", "The Burrow F2", "evermore_a2_burrow"),
    ("a2_fild03", "ve_fild01", "Windswept Wastes", "evermore_a2_windswept_wastes"),
    ("a2_fild04", "ve_fild07", "Mirage Oasis", "evermore_a2_mirage_oasis"),
    ("a2_fild05", "ve_fild02", "Valley of Kings", "evermore_a2_valley_of_kings"),
    ("a2_dun01", "thor_v01", "Sun King's Descent F1", "evermore_a2_sun_kings_descent"),
    ("a2_dun02", "thor_v02", "Sun King's Descent F2", "evermore_a2_sun_kings_descent"),
    ("a2_dun03", "thor_v03", "Sun King's Descent F3", "evermore_a2_sun_kings_descent"),
    ("a2_dun04", "ayo_dun02", "Sun King's Sanctum", "evermore_a2_sun_kings_sanctum"),
    # Act 3, on a jungle coast: a treehouse village, jungle fields with caves and roots below, and a turtle temple out
    # at sea.
    ("a3_camp", "umbala", "Vinehaven", "evermore_a3_vinehaven"),
    ("a3_fild01", "um_fild04", "Strangler's Path", "evermore_a3_stranglers_path"),
    ("a3_root01", "um_dun01", "The Rootdeep F1", "evermore_a3_rootdeep"),
    ("a3_root02", "um_dun02", "The Rootdeep F2", "evermore_a3_rootdeep_heart"),
    ("a3_fild02", "um_fild02", "Deep Jungle", "evermore_a3_deep_jungle"),
    ("a3_fild03", "um_fild01", "Webwood", "evermore_a3_webwood"),
    ("a3_nest", "beach_dun2", "Spider Grotto", "evermore_a3_spider_grotto"),
    ("a3_fild04", "um_fild03", "Overgrown Ruins", "evermore_a3_ruins"),
    ("a3_fild05", "cmd_fild01", "Wreckers' Coast", "evermore_a3_wreckers_coast"),
    ("a3_cove", "beach_dun3", "Smugglers' Cove", "evermore_a3_cove"),
    ("a3_isle", "tur_dun01", "Drowned Isle", "evermore_a3_isle"),
    ("a3_dun01", "tur_dun02", "Drowned Temple F1", "evermore_a3_drowned_temple"),
    ("a3_dun02", "tur_dun03", "Drowned Temple F2", "evermore_a3_drowned_temple_fonts"),
    ("a3_dun03", "tur_dun04", "Tyrant's Throne", "evermore_a3_throne"),
    # Act 4, in the underworld: a town of the dead, its fields, a cursed island's abbey, and a sunken demon city with a
    # fire pit to the side.
    ("a4_camp", "niflheim", "Lanternhold", None),
    ("a4_fild01", "nif_fild02", "Gallows Heath", None),
    ("a4_fild02", "nif_fild01", "Weeping Fields", None),
    ("a4_shore", "nameless_n", "Nameless Shore", None),
    ("a4_abbey01", "abbey01", "Ashen Cathedral F1", None),
    ("a4_abbey02", "abbey02", "Ashen Cathedral F2", None),
    ("a4_dun01", "gefenia01", "Damned City F1", None),
    ("a4_fire01", "mag_dun01", "Burning Deep F1", None),
    ("a4_fire02", "mag_dun02", "Burning Deep F2", None),
    ("a4_dun02", "gefenia02", "Damned City F2", None),
    ("a4_dun03", "gefenia03", "Damned City F3", None),
    ("a4_dun04", "gefenia04", "Pale Throne", None),
    # Act 5, the climb to the gods: a mountain town and its heights, a dragon cave to the side, ice caves up to the
    # Allfather's Temple, the forge where the living are remade, and the hall at the top.
    ("a5_camp", "hugel", "Skyreach", None),
    ("a5_fild01", "hu_fild06", "Windscar Heights", None),
    ("a5_fild02", "hu_fild05", "Cloudbreak Ridge", None),
    ("a5_wyrm01", "abyss_02", "Wyrm's Roost F1", None),
    ("a5_wyrm02", "abyss_03", "Wyrm's Roost F2", None),
    ("a5_ice01", "ice_dun01", "Rimeholt F1", None),
    ("a5_ice02", "ice_dun02", "Rimeholt F2", None),
    ("a5_ice03", "ice_dun03", "Rimeholt F3", None),
    ("a5_tem01", "odin_tem01", "Allfather's Temple F1", None),
    ("a5_tem02", "odin_tem02", "Allfather's Temple F2", None),
    ("a5_tem03", "odin_tem03", "Allfather's Temple F3", None),
    ("a5_forge", "lhz_dun03", "Einherjar Forge", None),
    ("a5_dun04", "valkyrie", "Hall of the Slain", None),
    # The Christmas event (npc/custom/christmas.txt): Lutie, its snowfield and the Toy Factory, with their own music.
    ("xm_town", "xmas", "Lutie", None),
    ("xm_fild01", "xmas_fild01", "Lutie Snowfield", None),
    ("xm_toy01", "xmas_dun01", "Toy Factory F1", None),
    ("xm_toy02", "xmas_dun02", "Toy Factory F2", None),
    # The Market Square (npc/custom/market.txt): a trading quay of shops and players' stalls (#153).
    ("market", "mora", "Market Square", "evermore_hub_market_square"),
    # The acts' repeatable instances (npc/custom/instances.txt), on ground of our own made around their objectives: a
    # ring around a flooded mine's lake, a straight procession with a wing on each side, an open cave of coral stacks, a
    # round prison with four blocks, and a dragon's cave that climbs in three steps.
    ("a1_deep", "bra_dun01", "Rotwood Depths", "evermore_a1_rotwood_den"),  # the Rotwood Den's
    ("a2_deep", "2@cata", "Sphinx Vaults", "evermore_a2_sphinx_vaults"),
    ("a3_deep", "mal_dun01", "Coral Depths", "evermore_a3_coral_depths"),
    ("a4_deep", "gl_in01", "Gallows Jail", None),
    ("a5_deep", "lasa_dun01", "Hoard Hollow", None),
] + [(rift_name(act, i), source, None, None) for act, sources in RIFTS.items() if act not in BAND_RIFTS
     for i, source in enumerate(sources)]

# The Star Atlas's Waystone maps (npc/custom/waystones.txt, deploy/waystones.py): instance copies of six Act 4 and 5
# areas, and six classic dungeons on ground of our own, with the monsters of the map each is listed as a copy of. The
# last value is the cell a run starts from, or None for the one nearest the map's middle; those given on the first six
# have twice the ground for objectives within a run's reach, or more. They come after the rifts so that adding them
# keeps every other map's ID.
WAYSTONES = [
    ("ws_heath", "a4_fild01", "Waystone: Gallows Heath", (323, 227)),
    ("ws_abbey", "a4_abbey02", "Waystone: Ashen Cathedral", None),
    ("ws_damned", "a4_dun02", "Waystone: Damned City", (115, 211)),
    ("ws_cloud", "a5_fild02", "Waystone: Cloudbreak Ridge", (227, 313)),
    ("ws_rime", "a5_ice02", "Waystone: Rimeholt", None),
    ("ws_temple", "a5_tem02", "Waystone: Allfather's Temple", (260, 115)),
    ("ws_church", "gl_chyard", "Waystone: Glast Heim Churchyard", (96, 30)),
    ("ws_payon", "pay_dun04", "Waystone: Payon Cave", (94, 30)),
    ("ws_clock", "c_tower4", "Waystone: Clock Tower", (112, 24)),
    ("ws_pyramid", "moc_pryd04", "Waystone: Pyramid", (84, 26)),
    ("ws_ship", "treasure02", "Waystone: Sunken Ship", (98, 26)),
    ("ws_geffen", "gef_dun01", "Waystone: Geffen Dungeon", (94, 24)),
]
CLONES += [(name, source, shown, None) for name, source, shown, _ in WAYSTONES]
# The Limbo band's own (Tiers 31 to 35, #308): the Standstill's five areas, as in WAYSTONES, and the board its guardian
# plays on, a map of our own. They're at the end of CLONES.
LIMBO = [
    ("ws_sea", "a6_sea", "Waystone: The Standing Sea", None),
    ("ws_tarry", "a6_tarry", "Waystone: Tarry", None),
    ("ws_splash", "a6_splash", "Waystone: The Splash", None),
    ("ws_back", "a6_back", "Waystone: The Backwater", None),
    ("ws_last", "a6_last", "Waystone: The Last Second", None),
]
BOARD = ("ws_board", "alberta", "Waystone: The Long Game", (60, 26))
# The Oblivion band's own (Tiers 36 to 40): the Vacancy's five areas, and the sheet of paper its guardian forgets, a map
# of our own with the Bottom Drawer's music. The desk's start has five puddles of ink within reach, and Underfoot's
# three loose ends and two holes; the other three have the most ground.
OBLIVION = [
    ("ws_desk", "a6_desk", "Waystone: The Long Desk", (330, 122)),
    ("ws_folio", "a6_folio", "Waystone: Folio", (90, 202)),
    ("ws_under", "a6_under", "Waystone: Underfoot", (250, 234)),
    ("ws_drawer", "a6_drawer", "Waystone: The Bottom Drawer", (170, 186)),
    ("ws_ink", "a6_ink", "Waystone: The Inkwell", (122, 106)),
]
BLANK = ("ws_blank", "kh_mansion", "Waystone: The Blank Page", (50, 29))
# The Ragnarok band's own (Tiers 41 to 45): the Last Anvil's five areas, and the pitch its guardian has marked out for
# the last battle, a map of our own with the Hammermill's music. Each start has as much as it can within reach of what
# its area is about: Evenfall's houses, two of the mill's hammers, a dozen pieces of scenery and three of the hearths.
RAGNAROK = [
    ("ws_even", "a6_even", "Waystone: Evenfall", (190, 206)),
    ("ws_mill", "a6_mill", "Waystone: The Hammermill", (214, 142)),
    ("ws_small", "a6_small", "Waystone: The Small Country", (238, 286)),
    ("ws_smith", "a6_smith", "Waystone: The Smithy", (118, 222)),
    ("ws_anvil", "a6_anvil", "Waystone: The Last Anvil", (86, 86)),
]
FIELD = ("ws_field", "ein_fild06", "Waystone: The Last Field", (66, 29))

# The Ventures' maps (npc/custom/ventures.txt, INSTANCES.md), after the Waystone maps for the same reason. These two are
# our own: the Poring King's Feast takes place in a mill village at harvest time, overrun by Porings, near Hunter's Rest,
# and the Forgotten Mines in five round chambers on one long way down, in a collapsed mine below Lanternhold.
CLONES += [
    ("a1_feast", "payon", "Mossbrook", "evermore_a1_mossbrook"),
    ("a4_mines", "ein_dun01", "The Forgotten Mines", None),
]

# The Labyrinth's floors (npc/custom/labyrinth.txt, deploy/labyrinth.py): instance copies of three act areas, whose
# monsters they take, last for the same reason.
LABYRINTH = [
    ("lab_f1", "a3_root01", "The Labyrinth F1"),
    ("lab_f2", "a2_fild05", "The Labyrinth F2"),
    ("lab_f3", "a4_dun04", "The Labyrinth F3"),
]
CLONES += [(*floor, "evermore_hub_labyrinth") for floor in LABYRINTH]

# The Dragon's Hoard (npc/custom/ventures.txt), last for the same reason. Our own: tunnels in the shape of a dragon's
# bones, with the nest in its skull.
CLONES += [
    ("dra_hoard", "2@nyd", "The Dragon's Hoard", "evermore_hub_dragons_hoard"),
]

# The Tournament of Champions (npc/custom/ventures.txt), last for the same reason. Our own: a ring of sand in
# Geffen's hills, with stands around three sides.
CLONES += [
    ("tou_ring", "1@ge_st", "The Tournament of Champions", "evermore_hub_tournament"),
]

# The Last Caravan (npc/custom/ventures.txt), last for the same reason. Our own: a road over open dunes, through
# a ridge and a raiders' camp, and along a lake to an oasis.
CLONES += [
    ("a2_caravan", "moc_fild12", "The Caravan Road", "evermore_a2_caravan_road"),
]
# The Sunken Temple (npc/custom/ventures.txt), last for the same reason. Our own: a court in the shape of the moon,
# in dark water inside a ring that shows its phases.
CLONES += [
    ("a3_temple", "1@ma_b", "The Sunken Temple", "evermore_a3_sunken_temple"),
]
# The Fallen Monastery (npc/custom/ventures.txt), last for the same reason. Our own: five round courts around a
# great one, above the clouds.
CLONES += [
    ("a5_abbey", "prt_monk", "The Fallen Monastery", None),
]
# Emberfall (npc/custom/act1.txt): Greenwood Road and Spore Hollow burned by a piece of the Einherjar Forge, for
# characters who have beaten Act 5. They're Act 1's areas, last for the same reason.
CLONES += [
    ("a1_ember01", "pay_fild08", "Emberfall Road", "evermore_a1_emberfall_road"),
    ("a1_ember02", "pay_fild01", "Emberfall Hollow", "evermore_a1_emberfall_hollow"),
    ("a1_ember03", "mag_dun03", "Forgefall Crater", "evermore_a1_forgefall_crater"),  # where the forge's heart came down
]
# Glassfall (npc/custom/act2.txt, #191): Sunscorch Flats and the Windswept Wastes where the forge's fire fused the sand,
# and the Sealed Tomb under them, for third classes. Act 2's, last for the same reason.
CLONES += [
    ("a2_glass01", "rockrdg1", "Glassrain Flats", "evermore_a2_glassrain_flats"),
    ("a2_glass02", "ve_fild01", "Glasstorm Wastes", "evermore_a2_glasstorm_wastes"),
    ("a2_sealed", "moc_prydn1", "The Sealed Tomb", "evermore_a2_sealed_tomb"),
]
# Tidefall (npc/custom/act3.txt, #191): the Deep Jungle and the Wreckers' Coast where the Drowned Tyrant's sea came
# back, for third classes.
CLONES += [
    ("a3_tide01", "um_fild02", "Rotmire Mangrove", "evermore_a3_mangrove"),
    ("a3_tide02", "cmd_fild01", "Stormtide Coast", "evermore_a3_stormtide"),
]
# Fallowfield Farms (npc/custom/act1.txt, #199): a farm off Greenwood Road, Act 1's, last for the same reason.
CLONES += [
    ("a1_fild05", "gef_fild05", "Fallowfield Farms", "evermore_a1_fallowfield_farms"),
]
# Mossgate Gardens (npc/custom/act1.txt, #200): overgrown gardens around an old ruin, between Spore Hollow and Wolfrun
# Hills, Act 1's, last for the same reason.
CLONES += [
    ("a1_fild06", "ayo_fild01", "Mossgate Gardens", "evermore_a1_mossgate_gardens"),
]
# Adderstone Gulch (npc/custom/act1.txt, #211): a frozen canyon off Wolfrun Hills, Act 1's, last for the same reason.
CLONES += [
    ("a1_fild07", "dic_fild01", "Adderstone Gulch", "evermore_a1_adderstone_gulch"),
]
# Mirefen (npc/custom/act1.txt, #212): a drowned village in a marsh off Spore Hollow, Act 1's, last for the same reason.
CLONES += [
    ("a1_fild08", "bra_fild01", "Mirefen", "evermore_a1_mirefen"),
]
# The Coral Sanctum (npc/custom/act3.txt, #205): a drowned temple under the Rotmire Mangrove, Tidefall's dungeon, last
# for the same reason.
CLONES += [
    ("a3_shrine", "iz_dun04", "The Coral Sanctum", "evermore_a3_sanctum"),
]
# The Hangman's Grove (npc/custom/act1.txt, #201): a dead wood off the Haunted Woods, Act 1's, last for the same reason.
CLONES += [
    ("a1_fild09", "nif_fild03", "Hangman's Grove", "evermore_a1_hangmans_grove"),
]
# The Tidefall's Memory Rift, last for the same reason.
CLONES += rift_clones(6)
# Soulfall (npc/custom/act4.txt, #205): Gallows Heath, the Weeping Fields and the Nameless Shore since the Valkyrie
# Queen fell and the dead have nowhere to go, and the crypt under the shore, for third classes, with the originals' music, last so that the maps before
# them keep their IDs.
CLONES += [
    ("a4_soul01", "nif_fild02", "Wakeful Heath", None),
    ("a4_soul02", "nif_fild01", "Burdened Fields", None),
    ("a4_soul03", "nameless_n", "Listening Shore", None),
    ("a4_crypt01", "nif_dun01", "Pale Crypt F1", None),
    ("a4_crypt02", "nif_dun02", "Pale Crypt F2", None),
]
# The Reckoning Ring (npc/custom/reckoning.txt, #205), for fights with the bosses called back there. Our own: a round
# floor of seven wedges, one from each of their lands. Last so that the maps before it keep their IDs.
CLONES += [("a4_ring", "1@pop3", "The Reckoning Ring", "evermore_hub_reckoning_ring")]
# The Gathering Garden (npc/custom/garden.txt, #231), for growing crafting materials. Our own: Fennel's glasshouse and
# the brick house next door. Last for the same reason.
CLONES += [("garden", "job3_gen01", "The Gathering Garden", "evermore_hub_gathering_garden")]
# Skyfall (npc/custom/act5.txt, #236), for third classes: the islands torn off Windscar, the winding pass two armies fight
# over, Rimeholt's caves with the roof gone, and the Vault's halls and courts. The pass plays Cloudbreak Ridge's music. Last
# so that the maps before them keep their IDs.
CLONES += [
    ("a5_isles", "gld2_ald", "Windscar Adrift", None),
    ("a5_coil", "que_qsch01", "Cloudbreak Coil", 99),
    ("a5_rime", "jor_tail", "Rimeholt Asunder", 187),
    ("a5_vault01", "hero_ent1", "Allfather's Vault F1", 123),
    ("a5_vault02", "herosria", "Allfather's Vault F2", 182),
]
# Skyfall's Memory Rift, last for the same reason.
CLONES += rift_clones(7)

# The Forge's Heart (levels 185 to 200, #237), from Act 5's end: the works under the old Einherjar Forge.
CLONES += [
    ("a5_works", "1@mcd", "The Unlit Forge", 160),
    ("a5_beds", "jor_tmple2", "The Restless Hall", 202),
    ("a5_heart", "bl_lava", "The Forge's Heart", 106),
]

# The Whistling Spires (npc/custom/whistling_spires.txt, #217): the country between Sunscorch Flats and Chittering Canyon,
# Act 2's, last for the same reason.
CLONES += [
    ("a2_fild06", "ve_fild05", "Whistling Spires", "evermore_a2_whistling_spires"),
]

# The Bitter Wells (npc/custom/bitter_wells.txt, #220): the Mirage Oasis's poisoned twin, Act 2's, last for the same
# reason.
CLONES += [
    ("a2_fild07", "ein_fild02", "The Bitter Wells", "evermore_a2_bitter_wells"),
]

# The Kings' Road (npc/custom/kings_road.txt, #221), between Dunewatch and the Valley of Kings, last for the same
# reason.
CLONES += [
    ("a2_fild08", "moc_fild16", "The Kings' Road", "evermore_a2_kings_road"),
]

# Reforged (npc/custom/forges_heart.txt, #237): a copy of the Forge's Heart, whose west chamber each player gets to
# themselves for the change to a fourth class. Last for the same reason.
CLONES += [
    ("a5_cast", "a5_heart", "The West Chamber", 106),
]

# The Briarwood (npc/custom/briarwood.txt, #262): the wood between Strangler's Path and the Webwood, Act 3's, last for the
# same reason.
CLONES += [
    ("a3_fild06", "hero_out1", "The Briarwood", "evermore_a3_briarwood"),
]

# The Forge's Heart's Memory Rift, last for the same reason.
CLONES += rift_clones(8)

# The Sinkmire (npc/custom/sinkmire.txt, #262): the bog south of the Deep Jungle's glade, Act 3's, last for the same
# reason.
CLONES += [
    ("a3_fild07", "cmd_fild03", "The Sinkmire", "evermore_a3_sinkmire"),
]

# The Sunken Archive (npc/custom/archive.txt, #262): the library under the Overgrown Ruins, Act 3's, last for the same
# reason.
CLONES += [
    ("a3_lib", "ba_lib", "The Sunken Archive", "evermore_a3_archive"),
]

# The Shipgraveyard (npc/custom/shipgraveyard.txt, #262): the wrecks off the coast's southwest, Act 3's, last for the same
# reason.
CLONES += [
    ("a3_wreck", "treasure01", "The Shipgraveyard", "evermore_a3_shipgraveyard"),
]

# The Training Grounds (npc/custom/training_grounds.txt, #188), last for the same reason. Our own: a clearing by a river.
CLONES += [
    ("drill_yard", "tra_fild", "Training Grounds", "evermore_hub_training_grounds"),
]

# The Unmade (levels 200 to 215, #276), past the hole in the Forge's Heart: the Loose Roots (npc/custom/loose_roots.txt),
# and Selvage, its camp, which has its own ground and takes only its sky and music from the Unknown Ruins. Last for the same
# reason. They keep their own music.
CLONES += [
    ("a6_roots", "jor_root1", "The Loose Roots", None),
    ("a6_camp", "uknw_ruin", "Selvage", None),
    ("a6_vale1", "bl_grass", "The Day Vale", None),
    ("a6_vale2", "bl_grass", "The Dusk Vale", None),
    ("a6_ground", "rockrdg2", "The Raising Ground", None),
    ("a6_draft", "bl_depth1", "First Drafts", None),
    ("a6_gnawed", "jor_sanct", "The Gnawed Heart", None),
]

# Gloamhaven Manor (#269): three floors, each once living (l) and once ruined (r) on the same plan. Last for the same
# reason.
CLONES += [
    ("a1_man1l", "prt_in", "Gloamhaven Manor: The Living Hall", "evermore_a1_living_house"),
    ("a1_man1r", "prt_in", "Gloamhaven Manor: The Ruined Hall", "evermore_a1_ruined_house"),
    ("a1_man2l", "prt_in", "Gloamhaven Manor: The Living Wings", "evermore_a1_living_house"),
    ("a1_man2r", "prt_in", "Gloamhaven Manor: The Ruined Wings", "evermore_a1_ruined_house"),
    ("a1_man3l", "prt_in", "Gloamhaven Manor: The Living Chapel", "evermore_a1_living_house"),
    ("a1_man3r", "prt_in", "Gloamhaven Manor: The Ruined Chapel", "evermore_a1_ruined_house"),
]

# The Unmade's Memory Rift, last for the same reason. Its fourth map came later (#308), so it's at the end of CLONES.
CLONES += rift_clones(9)[:3]

# The World Root (npc/custom/world_root.txt, #276): its three grounds, and the garden at the Other End of the hole. The
# music stands in for tracks of their own. Last for the same reason.
CLONES += [
    ("root_wood", "jor_root1", "The World Root: Under the Greenwood", 156),
    ("root_sand", "jor_root1", "The World Root: Under the Sands", 156),
    ("root_sea", "jor_root1", "The World Root: Under the Sea", 156),
    ("root_end", "jor_root1", "The World Root: The Other End", 121),
]

# The Standstill (#308), last for the same reason. The music stands in for tracks of their own.
CLONES += [
    ("a6_sea", "jor_albe", "The Standing Sea", None),
    ("a6_tarry", "alberta", "Tarry", None),
    ("a6_splash", "prt_fild05", "The Splash", None),
    ("a6_back", "prt_sewb2", "The Backwater", None),
    ("a6_last", "c_tower3", "The Last Second", None),
    ("a6_quay", "a6_tarry", "Clear the Quay", None),
    ("a6_street", "alberta", "Lantern Rise", None),
    ("a6_wind", "aldebaran", "The Winding Room", None),
    ("a6_prove", "valkyrie", "The Proving Hall", None),
]

# The Limbo band's Waystone maps and its guardian's board, last for the same reason.
CLONES += [(name, source, shown, None) for name, source, shown, _ in [*LIMBO, BOARD]]

# The Unmade's Memory Rift's fourth map, last for the same reason.
CLONES += rift_clones(9)[3:4]

# The World Root's fourth ground (#308), last for the same reason.
CLONES += [("root_still", "jor_root1", "The World Root: Under the Standstill", 156)]

# The Vacancy (#312), last for the same reason. The music stands in for tracks of their own.
CLONES += [
    ("a6_desk", "bif_fild01", "The Long Desk", None),
    ("a6_folio", "yuno", "Folio", None),    # a town of books, like Juno
    ("a6_under", "kh_mansion", "Underfoot", 58),    # the Toy Factory's music
    ("a6_drawer", "kh_mansion", "The Bottom Drawer", None),    # an old family's house
]

# The Memory Rifts of Emberfall and the Glassfall, and of Soulfall (#299), last for the same reason.
CLONES += rift_clones(10) + rift_clones(11)

# The Vacancy's last map (#312), last for the same reason: a temple's hall, where every word echoes.
CLONES += [("a6_ink", "kh_mansion", "The Inkwell", 95)]

# The Vacancy's instance (#312), last for the same reason, with Comodo's casino's music.
CLONES += [("a6_house", "cmd_in02", "House Rules", None)]

# The Oblivion band's Waystone maps and its guardian's sheet, last for the same reason.
CLONES += [(name, source, shown, None) for name, source, shown, _ in [*OBLIVION, BLANK]]

# The second floors of two of the Unmade's Memory Rift's maps, for the Vacancy (#312), last for the same reason.
CLONES += rift_clones(9)[4:6]
# The Last Anvil (#313), last for the same reason, with the music of the Hugel fields and of Einbroch. The
# Small Country has all five acts on its floor, and Hunter's Rest's own. The Smithy has Thor's Volcano's, and so has the
# hilltop above it. On top of the anvil there it's Thanatos Tower's.
CLONES += [("a6_even", "hu_fild01", "Evenfall", 99), ("a6_mill", "ein_fild06", "The Hammermill", 86),
           ("a6_small", "pay_arche", "The Small Country", "evermore_a1_hunters_rest"), ("a6_smith", "thor_v03", "The Smithy", 106),
           ("a6_anvil", "thor_v03", "The Last Anvil", 106), ("a6_end", "tha_t12", "The Anvil's Face", 124)]
# Morrow is Evenfall the next morning (#313), so it has Evenfall's own original, and Moscovia's music.
CLONES += [("a6_morrow", "hu_fild01", "Morrow", 114)]
# The Last Anvil's instance (#313), last for the same reason: the same green, at night.
CLONES += [("a6_table", "hu_fild01", "A Table for Twelve", 99)]
# The Ragnarok band's Waystone maps and its guardian's pitch, last for the same reason.
CLONES += [(name, source, shown, None) for name, source, shown, _ in [*RAGNAROK, FIELD]]

# The two Forgotten Time Zones in the Unmade's Memory Rift, for the Last Anvil (#313), last for the same reason.
CLONES += rift_clones(9)[6:]
# The acts' last rooms again, as Harbard meant their villains (#313), last for the same reason.
CLONES += [("a6_lady", "lou_dun03", "The Lady's Garden", "evermore_a1_moonlit_lady"),
           ("a6_sunk", "ayo_dun02", "The Sun King's Dial", "evermore_a2_sun_kings_sanctum"),
           ("a6_tide", "tur_dun04", "The Tyrant's Harbor", "evermore_a3_throne"),
           ("a6_list", "gefenia04", "The Pale King's List", None),
           ("a6_knock", "valkyrie", "The Queen's Hall", None)]
# The Illusion of Underwater (#326), under the Standing Sea's whirlpool: the official map, with its own music. Last for
# the same reason.
CLONES += [("a6_tale", "iz_d05_i", "Illusion of Underwater", None)]
# Cauldron Moor, off Gallows Heath (#278), and Drowner's Ford, off the Weeping Fields (#280), last for the same reason.
CLONES += [("a4_moor", "nif_fild02", "Cauldron Moor", None), ("a4_ford", "nif_fild02", "Drowner's Ford", None)]
# The end of The King and the Bearer (#284)
CLONES += [("a4_heir", "a4_dun04", "Pale Throne: The Bearer", None)]
# The two nights of The Lady's Debt (#269): Wolfrun Hills and the Living Chapel
CLONES += [("a1_run", "a1_fild03", "Bran's Last Night", "evermore_a1_moonlit_lady"), ("a1_wed", "a1_man3l", "The Midnight Wedding", None)]

# Our own maps in open sky whose original has none, or one that doesn't suit them: the official map each takes its sky
# from, or none for the dark.
SKIES = dict.fromkeys(("a5_fild01", "a5_fild02", "a5_tem01", "a5_tem02", "a5_tem03", "a5_abbey"), "yuno") | {
    "a5_vault02": "gonryun", "a6_desk": "", "a6_folio": "", "a6_under": "", "a6_drawer": "", "a6_ink": "",
    "a6_house": "", "a6_even": "", "a6_mill": "", "a6_small": "", "a6_smith": "", "a6_anvil": "", "a6_end": "",
    "a6_table": "", "a6_lady": "", "a6_tide": "", "a6_list": "", "a6_knock": "", "ws_field": ""}

BEGIN = "// --- Custom maps, written by deploy/maps.py ---"
END = "// --- End of custom maps ---"
MINIMAP = "유저인터페이스\\map\\{}.bmp"


def read_cache(path):
    data = path.read_bytes()
    _, count = struct.unpack_from("<IH", data)
    maps, offset = {}, 8
    for _ in range(count):
        name, xs, ys, length = struct.unpack_from("<12shhi", data, offset)
        maps[name.rstrip(b"\0").decode()] = (xs, ys, data[offset + 20:offset + 20 + length])
        offset += 20 + length
    return maps


def write_cache(path, maps):
    body = b"".join(struct.pack("<12shhi", name.encode(), xs, ys, len(cells)) + cells for name, xs, ys, cells in maps)
    path.write_bytes(struct.pack("<IH2x", 8 + len(body), len(maps)) + body)


def read_table(name):
    """{key: value} from a CP949 "key#value#" client table in client-patch/data/, keeping the first of each key."""
    table = {}
    for line in (REPO / "client-patch/data" / name).read_bytes().decode("cp949").splitlines():
        if "#" in line and not line.startswith("//"):
            key, value = line.split("#")[:2]
            table.setdefault(key, value)
    return table


def gat_cells(path):
    """A client .gat file as (width, height, compressed cells), like read_cache's. Open ground that lies wholly below
    the water level in the map's .rsw is water, where skills that need water work."""
    data = path.read_bytes()
    xs, ys = struct.unpack_from("<II", data, 6)
    level = int(struct.unpack_from("<f", path.with_suffix(".rsw").read_bytes(), 166)[0])  # up to version 2.1
    cells = struct.iter_unpack("<4fI", data[14:14 + 20 * xs * ys])  # its corners' heights, which grow downward, and type
    return xs, ys, zlib.compress(bytes(3 if kind == 0 and min(corners) > level else kind for *corners, kind in cells))


def set_block(path, lines):
    """Replaces the block between the markers in a CP949 client table, or appends it."""
    text = path.read_bytes().decode("cp949")
    newline = "\r\n" if "\r\n" in text else "\n"
    block = newline.join([BEGIN] + lines + [END]) + newline
    if BEGIN in text:
        start = text.index(BEGIN)
        end = text.index(END, start) + len(END) + len(newline)
        text = text[:start] + block + text[end:]
    else:
        text = text.rstrip(newline) + newline + block
    path.write_bytes(text.encode("cp949"))


def with_skies(chunk, copies):
    """The client's compiled sky table with each (map, original) of copies given the original's sky, where it has one.

    The chunk is Lua 5.1 bytecode: its main function fills a table in register 0, then stores it as MapSkyData. Before
    that, this adds "table[copy] = table[original]" for each copy, with the names as new constants.
    """
    word = struct.Struct("<I")
    at = 12  # past the header
    at += 4 + word.unpack_from(chunk, at)[0] + 8 + 4  # the source's name, two line numbers, four byte-sized counts
    code_at, count = at + 4, word.unpack_from(chunk, at)[0]
    code = list(struct.unpack_from(f"<{count}I", chunk, code_at))
    constants_at = at = code_at + 4 * count
    constants, at = [], at + 4
    for _ in range(word.unpack_from(chunk, constants_at)[0]):
        kind, at, start = chunk[at], at + 1, at
        length = {0: 0, 1: 1, 3: 8}.get(kind)
        if length is None:  # a string, with its length first
            length = 4 + word.unpack_from(chunk, at)[0]
        at += length
        constants.append(chunk[start:at])
    lines_at = at
    # The functions inside it follow. The chunk ends with one line number for each instruction, after their count, and
    # two zeros: it has no local or upvalue names.
    line_count_at = len(chunk) - 8 - 4 * count - 4
    assert word.unpack_from(chunk, line_count_at)[0] == count and chunk[-8:] == bytes(8)
    text = lambda name: b"\x04" + word.pack(len(name) + 1) + name.encode() + b"\0"  # noqa: E731
    store = next(i for i, op in enumerate(code) if op & 63 == 7 and constants[op >> 14] == text("MapSkyData"))
    added = []
    for name, source in copies:
        if text(f"{source}.rsw") not in constants:
            continue
        constants.append(text(f"{name}.rsw"))
        original, copy = 256 + constants.index(text(f"{source}.rsw")), 256 + len(constants) - 1
        assert copy < 512, "more than 256 constants"
        added += [6 | 1 << 6 | original << 14,  # GETTABLE R1 = R0[original]
                  9 | copy << 23 | 1 << 14]  # SETTABLE R0[copy] = R1
    code[store:store] = added
    lines = list(struct.unpack_from(f"<{count}I", chunk, line_count_at + 4))
    lines[store:store] = [lines[store]] * len(added)
    words = lambda values: word.pack(len(values)) + struct.pack(f"<{len(values)}I", *values)  # noqa: E731
    return (chunk[:code_at - 4] + words(code) + word.pack(len(constants)) + b"".join(constants)
            + chunk[lines_at:line_count_at] + words(lines) + chunk[-8:])


def main():
    official = read_cache(REPO / "db/map_cache.dat") | read_cache(REPO / "db/re/map_cache.dat")
    tables = REPO / "client-patch/data"
    own = {name: gat_cells(tables / f"{name}.gat") for name, *_ in CLONES if (tables / f"{name}.gat").exists()}
    for name, source, _, _ in CLONES:
        assert len(name) <= 11, f"{name}: map names have 11 characters at most"
        assert source in official or source in own, f"{source} isn't in the map cache"
    write_cache(REPO / "db/import/map_cache.dat",
                [(name, *(own.get(name) or own.get(source) or official[source])) for name, source, _, _ in CLONES])

    index = ["// Custom maps, written by deploy/maps.py.", f"{CLONES[0][0]}\t{FIRST_INDEX}"]
    index += [name for name, *_ in CLONES[1:]]
    (REPO / "db/import/map_index.txt").write_text("\n".join(index) + "\n", encoding="utf-8", newline="\n")
    conf = ["// Custom maps, written by deploy/maps.py."] + [f"map: {name}" for name, *_ in CLONES]
    (REPO / "conf/maps_custom.conf").write_text("\n".join(conf) + "\n", encoding="utf-8", newline="\n")

    music = read_table("mp3nametable.txt")
    shown = read_table("mapnametable.txt")  # the client's names for the official maps
    files = read_table("resnametable.txt")
    resources, names, songs = [], [], []
    for name, source, title, track in CLONES:
        title = title or "Memory Rift: " + rift_title(source, shown)
        known = {} if source in own else files  # our own maps' files keep their own names
        # The client keeps some official maps' files under another map's name already, and follows only one step.
        for ext in ("rsw", "gat", "gnd"):
            if not (tables / f"{name}.{ext}").exists():
                resources.append(f"{name}.{ext}#{known.get(f'{source}.{ext}', f'{source}.{ext}')}#")
        minimap = MINIMAP.format(source)
        if not (tables / "texture" / MINIMAP.format(name).replace("\\", "/")).exists():
            resources.append(f"{MINIMAP.format(name)}#{known.get(minimap, minimap)}#")
        names.append(f"{name}.rsw#{title}#")
        song = music.get(f"{source}.rsw") if track is None else f"bgm\\\\{track}.mp3"
        if song:
            music[f"{name}.rsw"] = song  # for the copies of this map, which come after it
            songs.append(f"{name}.rsw#{song}#")
    set_block(tables / "resnametable.txt", resources)
    set_block(tables / "mapnametable.txt", names)
    set_block(tables / "mp3nametable.txt", songs)
    sky = tables / "luafiles514/lua files/mapskydata/mapskydata.lub"
    sky.parent.mkdir(parents=True, exist_ok=True)
    sky.write_bytes(with_skies((REPO / "deploy/client/mapskydata.lub").read_bytes(),
                               [(name, SKIES.get(name, source)) for name, source, *_ in CLONES]))
    print(f"{len(CLONES)} maps")


if __name__ == "__main__":
    main()
