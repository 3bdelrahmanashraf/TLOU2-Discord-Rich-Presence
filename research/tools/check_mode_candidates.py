import os
import re

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})(?:\s+(.*))?$")
OFFSETS = ["000490", "000498", "006F60", "006F68", "0082F0", "0082F8", "00C1C0", "00C1C8"]

FILES = [
    "region_fresh_run_identify2.txt",
    "region_run2_identify.txt",
    "region_hardware_store_assault_live.txt",
    "region_hardware_store_assault_score.txt",
    "region_jackson_assault_run2_live.txt",
    "region_jackson_assault_run2_score.txt",
    "region_gas_station_capture_live.txt",
    "region_abby_encounter_live.txt",
    "region_abby_assault2_live.txt",
    "region_abby_assault2_score.txt",
    "region_abby_capture_live.txt",
    "region_abby_capture_score.txt",
    "region_abby_hunted_live.txt",
    "region_abby_hunted2_live.txt",
    "region_abby_hunted3_score.txt",
    "region_abby_boss_theater_live.txt",
    "region_abby_boss_theater_score.txt",
]

print("offsets:", " ".join("+" + o for o in OFFSETS))
for name in FILES:
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        continue
    vals, labels = {}, {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.match(line.rstrip())
            if m and m.group(1) in OFFSETS:
                vals[m.group(1)] = m.group(2)
                if m.group(3):
                    labels[m.group(1)] = m.group(3).strip()
    cells = []
    for o in OFFSETS:
        cell = vals.get(o, "--------")[:8]
        if o in labels:
            cell += "*"
        cells.append(cell)
    print(f"{name:44s} " + " ".join(cells))
