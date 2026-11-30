import os
import re
from collections import Counter

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})(?:\s+(.*))?$")

GROUPS = {
    "capture": [
        "region_abby_capture_live.txt",
        "region_abby_capture_score.txt",
        "region_gas_station_capture_live.txt",
    ],
    "assault": [
        "region_abby_assault2_live.txt",
        "region_hardware_store_assault_live.txt",
        "region_jackson_assault_run2_live.txt",
    ],
    "hunted": [
        "region_abby_hunted_live.txt",
        "region_abby_hunted2_live.txt",
        "region_abby_hunted3_score.txt",
    ],
}


def load(name):
    vals = {}
    labels = {}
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


data = {}
for group, files in GROUPS.items():
    data[group] = [load(f) for f in files]

all_sets = []
for group, dumps in data.items():
    for vals, labels in dumps:
        all_sets.append(set(vals.keys()))
offsets = set.intersection(*all_sets)

results = []
for off in sorted(offsets):
    group_vals = {}
    for group, dumps in data.items():
        counter = Counter(d[0][off] for d in dumps)
        value, count = counter.most_common(1)[0]
        group_vals[group] = (value, count, len(dumps))
    vals = {g: v[0] for g, v in group_vals.items()}
    if len(set(vals.values())) != len(vals):
        continue
    # Require capture and assault to agree internally; hunted is informational.
    if any(group_vals[g][1] < 2 for g in ("capture", "assault")):
        continue
    labels = []
    for group, dumps in data.items():
        lab = dumps[0][1].get(off, "")
        if lab:
            labels.append(f"{group}:{lab}")
    results.append((off, vals, group_vals, labels))

print(f"candidate offsets: {len(results)}")
print("\n== all candidates ==")
for off, vals, gv, labels in results:
    print(f"+{off} capture={vals['capture']} assault={vals['assault']} hunted={vals['hunted']} agree={ {g: v[1:3] for g, v in gv.items()} } {' | '.join(labels)}")

print("\n== strong (all 3 agree in every group) ==")
strong = [r for r in results if all(v[1] == v[2] for v in r[2])]
for off, vals, gv, labels in strong:
    print(f"+{off} capture={vals['capture']} assault={vals['assault']} hunted={vals['hunted']} {' | '.join(labels)}")

print("\n== small-integer candidates (<= 0x100 in every group), 2/3 ok ==")
for off, vals, gv, labels in results:
    try:
        nums = [int(v, 16) for v in vals.values()]
    except ValueError:
        continue
    if all(n <= 0x100 for n in nums):
        print(f"+{off} capture={vals['capture']} assault={vals['assault']} hunted={vals['hunted']} {' | '.join(labels)}")
