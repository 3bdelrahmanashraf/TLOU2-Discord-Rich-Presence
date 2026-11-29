import os
import struct
import sys

base = r"G:\The Last of Us - Part II Remastered\discord-rpc"
img_dir = os.path.join(base, "pngs", "Chapters")
sys.path.insert(0, base)
import tlou2_rpc as m

expected = sorted(set(list(m.MISSION_ASSETS.values()) + list(m.MISSION_ASSET_OVERRIDES.values())))
found = sorted(f[:-4] for f in os.listdir(img_dir) if f.lower().endswith(".png") and os.path.isfile(os.path.join(img_dir, f)))

print("expected keys : %d" % len(expected))
print("png files      : %d" % len(found))
missing = [k for k in expected if k not in found]
extra = [k for k in found if k not in expected]
print("missing        : %s" % (missing or "none"))
print("extra          : %s" % (extra or "none"))

bad_size = []
bad_format = []
for key in expected:
    path = os.path.join(img_dir, key + ".png")
    if not os.path.isfile(path):
        continue
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        bad_format.append(key)
        continue
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (512, 512):
        bad_size.append((key, width, height))

print("bad format     : %s" % (bad_format or "none"))
print("bad size       : %s" % (bad_size or "none"))
print("RESULT         : %s" % ("PASS" if not (missing or extra or bad_format or bad_size) else "FAIL"))
