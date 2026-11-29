import re

lines = open("slots_live.txt", encoding="utf-8").read().splitlines()
qwords = {}
for line in lines:
    m = re.match(r"\+(0x[0-9A-F]+) ([0-9A-F]{16})$", line)
    if m:
        qwords[int(m.group(1), 16)] = int(m.group(2), 16)

# raw dumps only cover 0..0x100, 0xC000..0xC100, 0xC180..0xC280
# Re-read full region is needed for +0xCB80 etc. Use nr hash offsets from dump instead.
hashes = {}
for line in lines:
    m = re.match(r"\+(0x[0-9A-F]+) ([0-9A-F]{16})\s+EXE:(\S+)", line)
    if m:
        hashes[int(m.group(1), 16)] = m.group(3)

for off, name in sorted(hashes.items()):
    if any(k in name for k in ("rogue-get-player-character", "rogue-get-overall-mode",
                               "rogue-get-all-score-data", "rogue-get-run-active",
                               "rogue-player-in-encounter", "track-rogue-encounter-score",
                               "rogue-get-most-recent-character", "rogue-get-run-structure",
                               "track-rogue-encounter-start", "track-rogue-encounter-end",
                               "rogue-get-player-character-look")):
        print("\n%s  hash_off=%#x" % (name, off))
        for d in (-0x20, -0x18, -0x10, -8, 8, 0x10, 0x18, 0x20):
            v = qwords.get(off+d)
            if v is not None:
                print("  %+4d: %016X" % (d, v))
