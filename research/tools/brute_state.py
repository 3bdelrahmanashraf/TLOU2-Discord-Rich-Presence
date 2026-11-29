import itertools
import os
import re
import sys

sys.path.insert(0, ".")
import nr_scan

TARGETS = {
    0x79188F61DF79A70A: "+0x50",
    0x453772ACDC7E118F: "+0x58",
    0x6F2C9257FF7C2639: "+0x60",
    0xE44323430439488C: "+0x68",
    0xB683FAB39B5A64A4: "+0x70",
    0x9BBCE1F790B28601: "+0x78",
    0xD85E81CF16542038: "+0xF8",
}

files = [
    r"G:\The Last of Us - Part II Remastered\build\pc\main\paks.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\pak68.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\actor97.txt",
]

raw = set()
for fn in files:
    try:
        data = open(fn, "rb").read()
    except OSError:
        continue
    for m in re.finditer(rb"[A-Za-z0-9_./-]{2,96}", data):
        raw.add(m.group())
        raw.add(m.group().lower())

prefixes = ["", "t2r-", "t2-", "rogue-", "no-return-", "nr-", "game-", "modes-", "mode-", "boss-", "mod-", "character-", "char-", "skin-", "player-", "encounter-", "location-", "map-"]
suffixes = ["", "-mode", "-modes", "-boss", "-bosses", "-mod", "-mods", "-track", "-skin", "-character", "-encounter", "-location", "-map", "-t2r", "-rogue", "-no-return", "-nr", "-enabled", "-id"]

cands = set(raw)
words = [b"hunted", b"assault", b"capture", b"holdout", b"survival", b"defense", b"siege", b"boss", b"normal", b"grounded", b"hard", b"moderate", b"light", b"easy", b"custom", b"daily", b"standard", b"infected", b"rattlers", b"wlf", b"scars", b"theater", b"hospital", b"bus", b"school", b"diner", b"museum", b"city", b"seattle", b"jackson", b"ellie", b"abby", b"joel", b"dina", b"tommy", b"jesse", b"yara", b"lev", b"mel", b"manny", b"owen", b"nail"]
for w in words:
    for p, s in itertools.product(prefixes, suffixes):
        cands.add((p + w.decode() + s).encode())

for s in list(raw):
    t = s.decode("utf-8", "replace")
    for p, sx in itertools.product(prefixes, suffixes):
        cands.add((p + t + sx).encode("utf-8", "replace"))

print("candidates:", len(cands))
found = set()
for s in cands:
    h = nr_scan.fnv1a(s)
    if h in TARGETS:
        print("MATCH", TARGETS[h], hex(h), s.decode("utf-8", "replace"))
        found.add(h)
for h, off in TARGETS.items():
    if h not in found:
        print("unidentified", off, "%016X" % h)
