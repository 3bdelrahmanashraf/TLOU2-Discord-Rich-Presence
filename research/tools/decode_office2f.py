"""Read-only: try to decode the active +0xB238 hash from the Office 2F run."""
import itertools
import os
import re
import sys

sys.path.insert(0, r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-gh-repo\research\tools")
import nr_scan

TARGET = 0xE4673501293E5E42
BASES = [
    "office 2f", "office-2f", "office_2f", "office2f",
    "office floor 2", "office-floor-2", "office", "2f office", "2f-office",
]
PREFIXES = ["", "t2r-", "t2r_", "nr-", "map-", "level-", "encounter-", "tlou2-", "hospital-", "theater-"]
SUFFIXES = ["", "-map", "-level", "-area", "-encounter", "-hub", "-t2r", "-nr", "-office", "-2f"]
FILES = [
    r"G:\The Last of Us - Part II Remastered\build\pc\main\paks.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\pak68.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\actor97.txt",
    r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\akane_strings.txt",
    r"G:\The Last of Us - Part II Remastered\tlou-ii.exe",
]

cands = set()
for base in BASES:
    for prefix, suffix in itertools.product(PREFIXES, SUFFIXES):
        for value in (base, base.lower(), base.upper(), base.replace(" ", "-"),
                      base.replace(" ", "_"), base.replace(" ", "").replace("-", "")):
            cands.add(prefix + value + suffix)
for value in sorted(cands):
    if nr_scan.fnv1a(value.encode()) == TARGET:
        print("VARIANT MATCH:", value)

count = 0
for path in FILES:
    try:
        data = open(path, "rb").read()
    except OSError:
        continue
    for match in re.finditer(rb"[A-Za-z0-9_./\\ -]{2,120}", data):
        raw = match.group().strip()
        variants = {raw, raw.lower(), raw.upper()}
        if raw.lower().startswith(b"t2r-"):
            variants.add(raw[4:])
            variants.add(raw[4:].lower())
        for value in variants:
            count += 1
            if nr_scan.fnv1a(value) == TARGET:
                print("STRING MATCH:", value, "[%s]" % os.path.basename(path))
print("variants=%d string_variants=%d" % (len(cands), count))
print("result: no FNV source string found; label comes from user ground truth")
