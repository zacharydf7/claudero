"""Makes the server's custom maps: copies of existing maps under new names, for areas of our own (see DESIGN.md).

A copy starts empty: no official NPCs, warps, monsters or quests are tied to its name. Run this after changing
CLONES; it rewrites, from db/map_cache.dat and the client tables in client-patch/data/:
- db/import/map_cache.dat and db/import/map_index.txt, the copies' walkable cells and map IDs on the server
- conf/maps_custom.conf, the list of maps the map server loads (imported by conf/map_athena.conf)
- the block between the markers in client-patch/data/resnametable.txt, which points the client at the original
  map's files (ground, cells, minimap), mapnametable.txt (the name shown) and mp3nametable.txt (the music)
A copy that has its own client-patch/data/<map>.rsw uses that file instead of pointing at the original's.
a1_fild04.rsw is pay_fild07.rsw with darker, blue-green diffuse and ambient light.
"""
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FIRST_INDEX = 1500  # map IDs of the copies, past the official ones in db/map_index.txt

# (map, copy of, name shown in the client, music: a track in the client's BGM folder, or None for the original's).
# The client has many tracks that pre-renewal never plays, from later episodes' maps.
CLONES = [
    ("a1_camp", "pay_arche", "Hunter's Rest", 126),  # New World Order (Midgard expedition camp)
    ("a1_fild01", "pay_fild08", "Greenwood Road", 205),  # Root and Root and Another Root (Yggdrasil roots)
    ("a1_fild02", "pay_fild01", "Spore Hollow", 143),  # Mother Earth (Dewata's jungle)
    ("a1_den", "orcsdun01", "Rotwood Den", 127),  # Mystic Haze (Manuk's fields)
    ("a1_fild03", "pay_fild02", "Wolfrun Hills", 179),  # Echoes of Nature
    ("a1_fild04", "pay_fild07", "Haunted Woods", 84),  # Niflheim's theme
    # The Moonlit Hollows: a cave (Brasilis' waterfall caves) that leads down into a royal tomb (Luoyang's).
    ("a1_dun01", "bra_dun02", "Moonlit Hollows F1", None),
    ("a1_dun02", "lou_dun01", "Moonlit Hollows F2", None),
    ("a1_dun03", "lou_dun02", "Moonlit Hollows F3", None),
    ("a1_dun04", "lou_dun03", "Moonlit Hollows F4", 166),  # Brutal Ritual
    # Act 2, in the desert: a frontier town, canyon fields and a buried sun temple reached through volcanic caves.
    ("a2_camp", "harboro1", "Dunewatch", None),
    ("a2_fild01", "rockrdg1", "Sunscorch Flats", None),
    ("a2_crypt", "abbey03", "Embalmer's Crypt", None),
    ("a2_fild02", "ve_fild04", "Chittering Canyon", None),
    ("a2_hive01", "dic_dun01", "The Burrow F1", None),
    ("a2_hive02", "dic_dun02", "The Burrow F2", None),
    ("a2_fild03", "ve_fild01", "Windswept Wastes", None),
    ("a2_fild04", "ve_fild07", "Mirage Oasis", None),
    ("a2_fild05", "ve_fild02", "Valley of Kings", None),
    ("a2_dun01", "thor_v01", "Sun King's Descent F1", None),
    ("a2_dun02", "thor_v02", "Sun King's Descent F2", None),
    ("a2_dun03", "thor_v03", "Sun King's Descent F3", None),
    ("a2_dun04", "ayo_dun02", "Sun King's Sanctum", None),
    # Act 3, on a jungle coast: a treehouse village, jungle fields with caves and roots below, and a turtle temple out
    # at sea.
    ("a3_camp", "umbala", "Vinehaven", None),
    ("a3_fild01", "um_fild04", "Strangler's Path", None),
    ("a3_root01", "um_dun01", "The Rootdeep F1", None),
    ("a3_root02", "um_dun02", "The Rootdeep F2", None),
    ("a3_fild02", "um_fild02", "Deep Jungle", None),
    ("a3_fild03", "um_fild01", "Webwood", None),
    ("a3_nest", "beach_dun2", "Spider Grotto", None),
    ("a3_fild04", "um_fild03", "Overgrown Ruins", None),
    ("a3_fild05", "cmd_fild01", "Wreckers' Coast", None),
    ("a3_cove", "beach_dun3", "Smugglers' Cove", None),
    ("a3_isle", "tur_dun01", "Drowned Isle", None),
    ("a3_dun01", "tur_dun02", "Drowned Temple F1", None),
    ("a3_dun02", "tur_dun03", "Drowned Temple F2", None),
    ("a3_dun03", "tur_dun04", "Tyrant's Throne", None),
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
    # The Guild Hall (npc/custom/hall.txt): a War of Emperium castle, never used for sieges under this name.
    ("guild_hall", "prtg_cas05", "Guild Hall", None),
    # Act 1's repeatable instance (npc/custom/act1_instance.txt): flooded caverns under the Rotwood Den.
    ("a1_deep", "orcsdun02", "Rotwood Depths", 127),  # Mystic Haze, like the Rotwood Den
    # Memory Rifts (npc/custom/rifts.txt): official maps, apart from the rest of the world, for the classic monsters.
    ("a1_rift", "prt_fild08", "Memory Rift: Prontera Field", None),
]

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


def main():
    official = read_cache(REPO / "db/map_cache.dat") | read_cache(REPO / "db/pre-re/map_cache.dat")
    for name, source, _, _ in CLONES:
        assert len(name) <= 11, f"{name}: map names have 11 characters at most"
        assert source in official, f"{source} isn't in the map cache"
    write_cache(REPO / "db/import/map_cache.dat", [(name, *official[source]) for name, source, _, _ in CLONES])

    index = ["// Custom maps, written by deploy/maps.py.", f"{CLONES[0][0]}\t{FIRST_INDEX}"]
    index += [name for name, *_ in CLONES[1:]]
    (REPO / "db/import/map_index.txt").write_text("\n".join(index) + "\n", encoding="utf-8", newline="\n")
    conf = ["// Custom maps, written by deploy/maps.py."] + [f"map: {name}" for name, *_ in CLONES]
    (REPO / "conf/maps_custom.conf").write_text("\n".join(conf) + "\n", encoding="utf-8", newline="\n")

    tables = REPO / "client-patch/data"
    music = {}
    for line in (tables / "mp3nametable.txt").read_bytes().decode("cp949").splitlines():
        if "#" in line and not line.startswith("//"):
            key, value = line.split("#")[:2]
            music.setdefault(key, value)
    resources, names, songs = [], [], []
    for name, source, title, track in CLONES:
        for ext in ("rsw", "gat", "gnd"):
            if not (ext == "rsw" and (tables / f"{name}.rsw").exists()):
                resources.append(f"{name}.{ext}#{source}.{ext}#")
        resources.append(f"{MINIMAP.format(name)}#{MINIMAP.format(source)}#")
        names.append(f"{name}.rsw#{title}#")
        if track is not None:
            songs.append(f"{name}.rsw#bgm\\\\{track}.mp3#")
        elif f"{source}.rsw" in music:
            songs.append(f"{name}.rsw#{music[source + '.rsw']}#")
    set_block(tables / "resnametable.txt", resources)
    set_block(tables / "mapnametable.txt", names)
    set_block(tables / "mp3nametable.txt", songs)
    print(f"{len(CLONES)} maps")


if __name__ == "__main__":
    main()
