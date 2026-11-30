import os
import re
from collections import Counter

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})(?:\s+(.*))?$")

ASSAULT = [
    "region_hardware_store_assault_live.txt",
    "region_hardware_store_assault_score.txt",
    "region_jackson_assault_run2_live.txt",
    "region_jackson_assault_run2_score.txt",
]
CAPTURE = ["region_gas_station_capture_live.txt"]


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


a = [load(f) for f in ASSAULT]
c = load(CAPTURE[0])
offsets = set(c[0]) & set.intersection(*[set(d[0]) for d in a])

rows = []
for off in sorted(offsets):
    ac = Counter(d[0][off] for d in a)
    av, count = ac.most_common(1)[0]
    cv = c[0][off]
    if av == cv:
        continue
    # Prefer the assault samples being unanimous.
    if count != len(a):
        continue
    labels = []
    for label in (d[1].get(off, "") for d in a + [c]):
        if label and label not in labels:
            labels.append(label)
    rows.append((off, av, cv, count, labels))

print(f"candidates: {len(rows)}")
print("\n== all ==")
for off, av, cv, count, labels in rows:
    print(f"+{off} assault={av} capture={cv} {' | '.join(labels)}")
print("\n== small integers (<= 0x100), capture value first ==")
for off, av, cv, count, labels in rows:
    try:
        if int(cv, 16) <= 0x100 and int(av, 16) <= 0x100:
            print(f"+{off} assault={av} capture={cv} {' | '.join(labels)}")
    except ValueError:
        pass

print("\n== hash-like candidates with labels ==")
for off, av, cv, count, labels in rows:
    if labels:
        print(f"+{off} assault={av} capture={cv} {' | '.join(labels)}")
