import os
import struct
import sys

base = r"G:\The Last of Us - Part II Remastered\discord-rpc"
img_dir = os.path.join(base, "pngs", "Chapters")
sys.path.insert(0, base)
import tlou2_rpc as m

expected = sorted(set(m.MISSION_ASSETS.values()))
print("expected keys (46): %d" % len(expected))

all_files = sorted(os.listdir(img_dir))
png_files = [f for f in all_files if f.lower().endswith(".png") and os.path.isfile(os.path.join(img_dir, f))]
print("root png files    : %d" % len(png_files))

stem_map = {}
for f in png_files:
    stem_map.setdefault(f[:-4].lower().replace(" ", "_").replace("’", "").replace("'", ""), []).append(f)

missing = []
for key in expected:
    if key in stem_map:
        continue
    missing.append(key)
print("missing keys      : %s" % (missing or "none"))

# Case/format mismatches: a file exists under a normalized stem but not the exact key.
mismatch = []
for key in expected:
    if key in [f[:-4] for f in png_files]:
        continue
    norm = key
    if norm in stem_map:
        mismatch.append((key, stem_map[norm]))
print("name mismatch     : %s" % (mismatch or "none"))

bad_size = []
bad_format = []
for f in png_files:
    path = os.path.join(img_dir, f)
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        bad_format.append(f)
        continue
    w, h = struct.unpack(">II", head[16:24])
    if (w, h) != (512, 512):
        bad_size.append((f, w, h))
print("bad format        : %s" % (bad_format or "none"))
print("bad size          : %s" % (bad_size or "none"))

for label, path in [
    ("Packing up.jpg", os.path.join(img_dir, "1- Jackson", "Packing up.jpg")),
    ("Tracking Lesson.png", os.path.join(img_dir, "Tracking Lesson.png")),
]:
    if os.path.isfile(path):
        with open(path, "rb") as fh:
            head = fh.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", head[16:24])
            print("%-20s : %dx%d PNG" % (label, w, h))
        else:
            print("%-20s : non-PNG, %d bytes, header=%r" % (label, os.path.getsize(path), head[:12]))
    else:
        print("%-20s : NOT FOUND" % label)
