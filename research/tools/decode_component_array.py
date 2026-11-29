"""Read-only: test whether score components live in a 0x408-stride array."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    out = {}
    with open(os.path.join(HERE, "region_%s.txt" % name), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if len(line) > 8 and line[0] == "+" and line[7] == " ":
                parts = line[8:].split()
                if parts:
                    out[line[1:7]] = int(parts[0], 16)
    return out


names = ("abby_encounter_live", "abby_score_screen", "abby_hunted_live",
         "abby_hunted_score", "abby_hunted2_live", "abby_hunted3_score")
# candidate base offsets for kills/damage/headshots at each encounter index
for idx in range(4):
    kill_off = 0x1E68 + idx * 0x408
    dmg_off = kill_off + 0x40
    head_off = 0x3EA8 + idx * 0x408
    print("idx=%d  kills=+%06X damage=+%06X headshots=+%06X" % (idx, kill_off, dmg_off, head_off))
    for n in names:
        s = load(n)
        k = s.get("%06X" % kill_off)
        d = s.get("%06X" % dmg_off)
        h = s.get("%06X" % head_off)
        print("  %-22s kills=%-8s dmg=%-8s head=%s" % (
            n, "%d" % (k & 0xFFFFFFFF) if k is not None else "-",
            "%d" % (d & 0xFFFFFFFF) if d is not None else "-",
            "%d" % (h & 0xFFFFFFFF) if h is not None else "-"))
