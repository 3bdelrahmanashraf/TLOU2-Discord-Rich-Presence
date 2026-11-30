"""Read-only cross-dump validation of candidate mode slots (+0xF230 etc.).

Labels come from the user-reported state at capture time, encoded in the
dump filename. Unknown/ambiguous dumps are marked '?' and cannot confirm.
"""
import os
import re

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})")

LABELS = {
    "region_abby_6kills_wave2.txt": "assault?",
    "region_abby_assault2_live.txt": "assault",
    "region_abby_assault2_score.txt": "assault",
    "region_abby_assault2_wave1_6kills.txt": "assault",
    "region_abby_boss_theater_live.txt": "boss",
    "region_abby_boss_theater_score.txt": "boss",
    "region_abby_capture_live.txt": "capture",
    "region_abby_capture_score.txt": "capture",
    "region_abby_complete_paused.txt": "?",
    "region_abby_encounter_live.txt": "?",
    "region_abby_encounter_ready.txt": "?",
    "region_abby_hunted2_live.txt": "hunted",
    "region_abby_hunted3_score.txt": "hunted",
    "region_abby_hunted_live.txt": "hunted",
    "region_abby_hunted_score.txt": "hunted",
    "region_abby_score_screen.txt": "?",
    "region_abby_start.txt": "board",
    "region_abby_wave1_3kills.txt": "assault?",
    "region_ellie_start.txt": "board",
    "region_fresh_run_identify2.txt": "board",
    "region_gas_station_capture_live.txt": "capture",
    "region_hardware_store_assault_live.txt": "assault",
    "region_hardware_store_assault_score.txt": "assault",
    "region_jackson_assault_run2_live.txt": "assault",
    "region_jackson_assault_run2_score.txt": "assault",
    "region_new_run_identify.txt": "board",
    "region_relaunch_smoke.txt": "?",
    "region_run2_identify.txt": "board",
    "region_smoke_menu.txt": "?",
    "region_state_street_holdout_dina.txt": "holdout",
    "region_state_street_holdout_live.txt": "holdout",
    "region_streets_assault_live.txt": "assault",
    "region_supermarket_hunted_live.txt": "hunted",
    "region_worker_alive_check.txt": "?",
}

KEYS = ["00F230", "00F238", "001530", "001538", "001978", "0019D8", "00B238"]

rows = []
for name, label in LABELS.items():
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        continue
    vals = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.match(line.rstrip())
            if m:
                vals[m.group(1)] = m.group(2)
    rows.append((label, name, [vals.get(k, "--------") for k in KEYS]))

order = {"assault": 0, "assault?": 1, "hunted": 2, "capture": 3, "holdout": 4,
         "boss": 5, "board": 6, "?": 7}
rows.sort(key=lambda r: (order[r[0]], r[1]))
print("label        " + "  ".join("+%s" % k for k in KEYS) + "  dump")
for label, name, vals in rows:
    print(f"{label:<12} " + "  ".join(vals) + f"  {name}")

print("\n== distinct values per confirmed mode ==")
for label in ("assault", "hunted", "capture", "holdout", "boss", "board"):
    selected = [v for lab, _, v in rows if lab == label]
    if not selected:
        continue
    print(label + ":")
    for i, k in enumerate(KEYS):
        print(f"  +{k}: {sorted(set(v[i] for v in selected))}")
