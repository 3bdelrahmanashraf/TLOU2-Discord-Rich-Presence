import os
import re
import sys

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
sys.path.insert(0, HERE)
import nr_scan

TARGETS = {
    0x40374FCFF5721B81: "jesse run +0x40",
    0x894DC97508E0F34A: "map-ID array slot +0x628 (meaning unknown)",
}
FILES = [
    r"G:\The Last of Us - Part II Remastered\build\pc\main\paks.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\pak68.txt",
    r"G:\The Last of Us - Part II Remastered\build\pc\main\actor97.txt",
    os.path.join(HERE, "akane_strings.txt"),
    r"G:\The Last of Us - Part II Remastered\tlou-ii.exe",
]

found = {}
count = 0
for path in FILES:
    try:
        data = open(path, "rb").read()
    except OSError:
        continue
    for mm in re.finditer(rb"[A-Za-z0-9_./\\ -]{2,120}", data):
        raw = mm.group().strip()
        for s in {raw, raw.lower(), raw.upper()}:
            count += 1
            h = nr_scan.fnv1a(s)
            if h in TARGETS and h not in found:
                found[h] = (s, os.path.basename(path))
                print("%016X  %-70r  %s" % (h, s, os.path.basename(path)))
print("variants=%d found=%d" % (count, len(found)))
