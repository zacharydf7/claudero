"""Writes npc/custom/band_tunes.txt: the music of every act's areas, which the band in Morrow (morrow.txt) can play.

    python deploy/morrow/band.py

It reads the areas from the acts' scripts ($@A<act>Maps$) and their music from the client's table, so run it after
deploy/maps.py or after adding an area.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import maps  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "npc/custom"
OUT = SCRIPTS / "band_tunes.txt"


def tunes():
    """Every act's areas and what's played there: {act: [(map, file without its ending)]}."""
    music = maps.read_table("mp3nametable.txt")
    text = "\n".join(path.read_text(encoding="utf-8") for path in sorted(SCRIPTS.glob("act*.txt")))
    return {int(act): [(name, music[name + ".rsw"].split("\\")[-1].removesuffix(".mp3"))
                       for name in re.findall(r'"(\w+)"', areas)]
            for act, areas in re.findall(r"(?s)setarray \$@A(\d+)Maps\$,(.*?);", text)}


def main():
    lines = ["// What the band in Morrow can play (morrow.txt): the music of each act's areas, in the order of $@A<act>Maps$.",
             "// Written by deploy/morrow/band.py. Don't edit it.", "-\tscript\tBandTunes\t-1,{", "OnInit:"]
    for act, areas in tunes().items():
        line = f"\tsetarray $@BandTune{act}$[0],"
        for k, (_, tune) in enumerate(areas):
            bit = f' "{tune}"' + ("," if k + 1 < len(areas) else ";")
            if len(line.expandtabs(4)) + len(bit) > 119:
                lines.append(line)
                line = "\t\t" + bit.strip()
            else:
                line += bit
        lines.append(line)
    OUT.write_text("\n".join(lines + ["\tend;", "}"]) + "\n", encoding="utf-8", newline="\n")
    print(f"{sum(map(len, tunes().values()))} tunes")


if __name__ == "__main__":
    main()
