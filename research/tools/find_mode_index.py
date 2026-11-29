"""Read-only: find a stable slot distinguishing Assault from Hunted snapshots."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

ASSAULT = ("abby_encounter_live", "abby_wave1_3kills", "abby_6kills_wave2",
           "abby_complete_paused", "abby_score_screen")
HUNTED = ("abby_hunted_live", "abby_hunted_score", "abby_hunted2_live", "abby_hunted3_score")


def load(name):
    out = {}
    with open(os.path.join(HERE, "region_%s.txt" % name), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if len(line) > 8 and line[0] == "+" and line[7] == " ":
                parts = line[8:].split()
                if parts:
                    out[line[1:7]] = int(parts[0], 16)
    return out


A = [load(n) for n in ASSAULT]
H = [load(n) for n in HUNTED]
offsets = sorted(set().union(*[set(s) for s in A + H]))

print("=== slots CONSTANT across all Assault snaps and CONSTANT across all Hunted snaps, but differ ===")
for off in offsets:
    av = [s.get(off) for s in A]
    hv = [s.get(off) for s in H]
    if None in av or None in hv:
        continue
    if len(set(av)) == 1 and len(set(hv)) == 1 and av[0] != hv[0]:
        a, b = av[0], hv[0]
        lo_a, hi_a, lo_b, hi_b = a & 0xFFFFFFFF, a >> 32, b & 0xFFFFFFFF, b >> 32
        # report small ints or anything plausibly an index
        if max(lo_a, hi_a, lo_b, hi_b) < 256:
            print("  +%s  A=%016X(hi=%d lo=%d)  H=%016X(hi=%d lo=%d)" % (
                off, a, hi_a, lo_a, b, hi_b, lo_b))

print("\n=== slots differing in low dword between first assault live and first hunted live, small ints ===")
al, hl = A[0], H[0]
for off in offsets:
    a, b = al.get(off), hl.get(off)
    if a is None or b is None or a == b:
        continue
    la, lb = a & 0xFFFFFFFF, b & 0xFFFFFFFF
    ha, hb = a >> 32, b >> 32
    if la != lb and la < 64 and lb < 64 and ha == hb:
        print("  +%s  lo %d -> %d  hi=%d" % (off, la, lb, ha))
