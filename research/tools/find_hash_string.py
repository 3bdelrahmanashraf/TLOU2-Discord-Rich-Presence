"""Find source strings for selected hashes using game asset lists and exe strings.

Read-only, diag workspace only. Prints exact FNV1a matches.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

TARGETS = {
    0x8B579F47592E5421: "+0x58 Ellie",
    0x453772ACDC7E118F: "+0x58 Abby",
    0xE39279C9DABB5286: "+0x68 Abby",
    0xE39FF9C9DAC6B662: "+0x70 Abby",
    0xE3A382C9DAC9D504: "+0x78 Abby",
    0x9C762D7360CD85FD: "Ellie mode slots +0x638/+0x6B8/+0x738",
    0x5FB13418FCB27A5D: "+0x528 Ellie",
    0x0C1DA58956BF2094: "+0x528 Abby",
}

FILES = [
    r"G:\The Last of Us - Part II Remastered\build\pc\main\paks.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\pak68.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\actor97.txt",
    r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\akane_strings.txt",
    r"G:\The Last of Us - Part II Remastered\tlou-ii.exe",
]

count = 0
for path in FILES:
    try:
        data = open(path, "rb").read()
    except OSError:
        continue
    for mm in re.finditer(rb"[A-Za-z0-9_./\\ -]{2,120}", data):
        raw = mm.group().strip()
        variants = {raw, raw.lower(), raw.upper()}
        if raw.startswith(b"t2r-"):
            variants.add(raw[4:])
            variants.add(raw[4:].lower())
        for s in variants:
            count += 1
            if nr_scan.fnv1a(s) in TARGETS:
                print("%016X  %-70r  %s  [%s]" % (
                    nr_scan.fnv1a(s), s, TARGETS[nr_scan.fnv1a(s)],
                    os.path.basename(path),
                ))
print("variants=%d" % count)
