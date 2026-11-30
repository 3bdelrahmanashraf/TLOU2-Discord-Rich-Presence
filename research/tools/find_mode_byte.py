import os
import re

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
            vals[int(off, 16)] = bytes.fromhex(val)[::-1]  # little-endian bytes
            if label:
                labels[int(off, 16)] = label
    return vals, labels


a = [load(f) for f in ASSAULT]
c = load(CAPTURE[0])
base_offsets = set(c[0]) & set.intersection(*[set(d[0]) for d in a])

rows = []
for qoff in sorted(base_offsets):
    for i in range(8):
        off = qoff + i
        avs = [d[0][qoff][i] for d in a]
        if len(set(avs)) != 1:
            continue
        cv = c[0][qoff][i]
        if cv == avs[0]:
            continue
        labels = []
        for d in a + [c]:
            lab = d[1].get(qoff, "")
            if lab and lab not in labels:
                labels.append(lab)
        rows.append((off, avs[0], cv, labels))

print(f"byte candidates: {len(rows)}")
for off, av, cv, labels in rows:
    print(f"+{off:06X} assault=0x{av:02X} capture=0x{cv:02X} {' | '.join(labels)}")
