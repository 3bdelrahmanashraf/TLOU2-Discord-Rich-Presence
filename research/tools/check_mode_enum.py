import os
import re

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})(?:\s+(.*))?$")
OFFSETS = ["0096A8", "0096B0", "0096B8", "0096C0", "0096C8", "0096D0"]

FILES = [
    "region_fresh_run_identify2.txt",
    "region_run2_identify.txt",
    "region_worker_alive_check.txt",
    "region_abby_encounter_live.txt",
    "region_abby_wave1_3kills.txt",
    "region_abby_6kills_wave2.txt",
    "region_abby_assault2_live.txt",
    "region_abby_assault2_wave1_6kills.txt",
    "region_abby_assault2_score.txt",
    "region_hardware_store_assault_live.txt",
    "region_hardware_store_assault_score.txt",
    "region_jackson_assault_run2_live.txt",
    "region_jackson_assault_run2_score.txt",
    "region_abby_capture_live.txt",
    "region_abby_capture_score.txt",
    "region_gas_station_capture_live.txt",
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
    vals = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.match(line.rstrip())
            if m and m.group(1) in OFFSETS:
                vals[m.group(1)] = m.group(2)
    print(f"{name:44s} " + " ".join(vals.get(o, "--------")[:8] for o in OFFSETS))
