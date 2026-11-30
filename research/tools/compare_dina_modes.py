"""Read-only comparison of same-run Dina dumps: Hunted / Assault / Holdout.

A real active-mode slot should hold one value for a mode and change when the
mode changes. Map, progress, score and rolling history slots are expected to
change too, so any hit here is a candidate only, never confirmed.
"""
import os
import re

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})(?:\s+(.*))?$")

DUMPS = {
    "board": "region_new_run_identify.txt",
    "hunted": "region_supermarket_hunted_live.txt",
    "assault": "region_streets_assault_live.txt",
    "holdout": "region_state_street_holdout_dina.txt",
}
OLD_HOLDOUT = "region_state_street_holdout_live.txt"  # Ellie, earlier run


def load(name):
    vals, labels = {}, {}
    with open(os.path.join(HERE, name), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.match(line.rstrip())
            if not m:
                continue
            off, val, label = m.group(1), m.group(2), (m.group(3) or "").strip()
            vals[off] = val
            if label:
                labels[off] = label
    return vals, labels


data = {k: load(v) for k, v in DUMPS.items()}
old_vals, _ = load(OLD_HOLDOUT)
offsets = set.intersection(*[set(d[0]) for d in data.values()])

small = []
hashlike = []
holdout_match = []
for off in sorted(offsets):
    vals = {k: d[0][off] for k, d in data.items()}
    h, a, hu = vals["holdout"], vals["assault"], vals["hunted"]
    if len({h, a, hu}) != 3:
        continue
    labels = []
    for d in data.values():
        lab = d[1].get(off, "")
        if lab and lab not in labels:
            labels.append(lab)
    try:
        if all(int(v, 16) <= 0x100 for v in (h, a, hu)):
            small.append((off, vals, labels))
    except ValueError:
        pass
    if not labels and old_vals.get(off) == h:
        holdout_match.append((off, vals))
    if not labels:
        hashlike.append((off, vals))

print("offsets compared:", len(offsets))
print("\n== small-integer values distinct in all three modes ==")
for off, vals, labels in small:
    print(f"+{off} hunted={vals['hunted']} assault={vals['assault']} holdout={vals['holdout']} board={vals['board']} {' | '.join(labels)}")
print("\n== unlabeled offsets where both Holdout runs match but differ from other modes ==")
for off, vals in holdout_match:
    print(f"+{off} hunted={vals['hunted']} assault={vals['assault']} holdout={vals['holdout']} old_holdout={old_vals.get(off)} board={vals['board']}")
print("\n== unlabeled hash-like offsets distinct in all three modes (first 100) ==")
for off, vals in hashlike[:100]:
    print(f"+{off} hunted={vals['hunted']} assault={vals['assault']} holdout={vals['holdout']} board={vals['board']}")
print("hash-like total:", len(hashlike))
