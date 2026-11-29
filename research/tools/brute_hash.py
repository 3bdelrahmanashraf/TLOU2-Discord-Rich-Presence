import re
import sys
import itertools

sys.path.insert(0, ".")
import nr_scan

TARGET = 0x550CDEBFE56C8265
KNOWN = {
    0xC7B0F9AD15CF8832: "ellie",
    0xFC149E83EE04ED53: "abby",
    0xD250D6A58BDE8112: "abby-young",
    0x48DD2CA7D9A36C57: "abby-tracking",
    0xEBCE53DE89C1EBE5: "t2r-assault",
    0xC71AF6B131B27D98: "t2r-survival",
}

files = [
    r"G:\The Last of Us - Part II Remastered\build\pc\main\paks.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\pak68.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\actor97.txt",
    r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\akane_strings.txt",
    r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\global_abby.txt",
    r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\global_ellie.txt",
    r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\nr_ellie.txt",
]

raw = set()
for fn in files:
    try:
        data = open(fn, "rb").read()
    except OSError:
        continue
    for m in re.finditer(rb"[A-Za-z0-9_./-]{3,96}", data):
        s = m.group()
        low = s.lower()
        if any(k in low for k in (b"abby", b"ellie", b"skin", b"rogue", b"track", b"char", b"player")):
            raw.add(s)
            raw.add(low)

print("raw candidates:", len(raw))

suffixes = [
    "", "-skin", "-player", "-rogue", "-player-rogue", "-ui", "-player-rogue-ui",
    "-young", "-tracking", "-default", "-base", "-model", "-char", "-character",
    "-outfit", "-costume", "-t2r", "-t2", "-no-return", "-nr", "-abby", "-ellie",
    "-skin-default", "-young-abby", "-abby-young", "-tracking-abby", "-abby-tracking",
]
prefixes = ["", "abby-", "ellie-", "t2r-", "t2-", "char-", "character-", "skin-", "player-", "rogue-", "player-rogue-", "gui-", "ui-"]

cands = set(raw)
for s in list(raw):
    t = s.decode("utf-8", "replace")
    for p, sx in itertools.product(prefixes, suffixes):
        cands.add((p + t + sx).encode("utf-8", "replace"))
        cands.add((p + t + sx).upper().encode("utf-8", "replace"))

# explicit Abby/ellie variants
for base in ("abby", "ellie", "abby-young", "abby-tracking", "young-abby", "tracking-abby", "abby-rogue", "ellie-rogue"):
    for p, sx in itertools.product(prefixes, suffixes):
        cands.add((p + base + sx).encode())

print("total candidates:", len(cands))

found = False
for s in cands:
    h = nr_scan.fnv1a(s)
    if h == TARGET:
        print("MATCH TARGET:", s.decode("utf-8", "replace"))
        found = True
    if h in KNOWN:
        print("known:", KNOWN[h], "<-", s.decode("utf-8", "replace"))

if not found:
    print("NO MATCH for target")
