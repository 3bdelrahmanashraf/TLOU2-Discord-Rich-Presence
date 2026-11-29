"""Read-only: find a slot that separates Assault from both Hunted score screens."""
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


A = load("abby_score_screen")    # Assault, completed=1
H1 = load("abby_hunted_score")   # Hunted,  completed=2
H2 = load("abby_hunted3_score")  # Hunted,  completed=3

print("=== slots where H1 == H2 (stable across both Hunted) but A differs ===")
cands = []
for off in sorted(set(A) & set(H1) & set(H2)):
    if H1[off] == H2[off] and A[off] != H1[off]:
        a, h = A[off], H1[off]
        la, ha, lh, hh = a & 0xFFFFFFFF, a >> 32, h & 0xFFFFFFFF, h >> 32
        if max(la, ha, lh, hh) < 4096:
            cands.append((off, a, h))
for off, a, h in cands[:120]:
    print("  +%s  A=%016X(hi=%d lo=%d)  H=%016X(hi=%d lo=%d)" % (
        off, a, a >> 32, a & 0xFFFFFFFF, h, h >> 32, h & 0xFFFFFFFF))
print("count=%d" % len(cands))
