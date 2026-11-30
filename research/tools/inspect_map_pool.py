"""Read-only: inspect the +0x528..+0xB38 0x100-stride map-id array."""
import os
import re

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})")

KNOWN = {
    "EBF58F494A7501A6": "jackson",
    "B54C5D3E3853F133": "hospital",
    "ECC71E9F8DA61CF0": "logging-camp",
    "29EF30DB2D305A17": "streets",
    "362FD33B64553DB0": "state-street",
    "3DEE6CB26FC774FF": "shipping-yard",
    "728547A3A517790D": "infected-theater",
    "C3AC1A5D82CFFD39": "hardware-store",
    "C1B4574FE7B02E1B": "gas-station",
    "AC6AD481438C9064": "supermarket",
    "F212577D0893DE4C": "resort",
    "1A899F927CA630C0": "resort-farm/super-slaver",
    "894DC97508E0F34A": "tv-station (FNV decoded)",
}

FILES = [
    "region_jesse_gas_station_assault_live.txt",
    "region_resort_farm_rattler_boss_live.txt",
    "region_resort_assault_dina.txt",
    "region_state_street_holdout_live.txt",
]

for name in FILES:
    path = os.path.join(HERE, name)
    vals = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = LINE.match(line.rstrip())
        if m:
            vals[int(m.group(1), 16)] = m.group(2)
    print("\n==", name, "==")
    for base in range(0x528, 0xB38 + 1, 0x100):
        v = vals.get(base, "--------")
        print(f"+0x{base:04X}: {v} {KNOWN.get(v, '')}")
    active = vals.get(0xB238, "--------")
    print("ACTIVE +0xB238:", active, KNOWN.get(active, ""))
