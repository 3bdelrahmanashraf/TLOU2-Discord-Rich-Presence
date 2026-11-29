"""Read-only: look for boss identity hashes in the boss dumps."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))

BOSS_NAMES = [
    "stalker", "Stalker", "boss-stalker", "t2r-stalker", "infected-stalker",
    "theater-stalker", "stalker-boss", "boss_stalker", "stalker_theater",
    "Arcade Bloater", "arcade-bloater", "arcade_bloater", "t2r-arcade-bloater",
    "Theater Infestation", "theater-infestation", "theater_infestation",
    "Resort Farm Rattler Captain", "resort-farm-rattler-captain",
    "Garage Bloater", "garage-bloater", "garage_bloater",
    "Stripmall Seraphite Elite", "stripmall-seraphite-elite",
    "Hospital Basement Rat King", "hospital-basement-rat-king",
    "rat-king", "rat_king", "bloater", "infected", "seraphite", "wlf",
]
targets = {}
for n in BOSS_NAMES:
    for v in (n, n.lower(), n.upper(), n.replace(" ", "-"), n.replace(" ", "_")):
        targets.setdefault(nr_scan.fnv1a(v.encode()), v)

files = ("region_abby_boss_theater_live.txt", "region_abby_boss_theater_score.txt",
         "nr_abby_boss_theater_live.txt")
print("=== boss-name FNV1a hashes found in dumps ===")
hits = {}
for fn in files:
    p = os.path.join(HERE, fn)
    if not os.path.exists(p):
        continue
    for line in open(p, encoding="utf-8", errors="replace"):
        for tok in line.replace("+", " ").replace("=", " ").split():
            if len(tok) >= 16 and tok[:16].upper() == tok[:16]:
                try:
                    v = int(tok[:16], 16)
                except ValueError:
                    continue
                if v in targets:
                    hits.setdefault(v, set()).add(fn)
for v, names in sorted(hits.items()):
    print("  %016X  %-32s in %s" % (v, targets[v], ",".join(sorted(names))))

print("\n=== boss region slots vs previous encounters ===")


def load(name):
    out = {}
    p = os.path.join(HERE, "region_%s.txt" % name)
    for x in open(p, encoding="utf-8", errors="replace"):
        if len(x) > 8 and x[0] == "+" and x[7] == " ":
            q = x[8:].split()
            if q:
                out[x[1:7]] = q[0]
    return out


names = ("abby_assault2_score", "abby_boss_theater_live", "abby_boss_theater_score")
S = [load(n) for n in names]
for off in ("001540", "000B238", "001978", "0019C8", "0019D8", "00BDC8"):
    print("  +%s  %s" % (off, "  ".join("%s=%s" % (n, s.get(off, "-"))
                                       for n, s in zip(names, S))))

print("\n=== boss-specific values in boss live region (not in assault2 score) ===")
a, b = S[0], S[1]
changed = [(o, a.get(o, "-"), b.get(o, "-")) for o in sorted(set(a) | set(b))
           if a.get(o) != b.get(o)]
print("total changed=%d" % len(changed))
# show qwords whose boss value decodes as a boss-name hash
for off, va, vb in changed:
    if vb == "-" or len(vb) < 16:
        continue
    try:
        v = int(vb, 16)
    except ValueError:
        continue
    if v in targets:
        print("  +%s  %s -> %s = %s" % (off, va, vb, targets[v]))
