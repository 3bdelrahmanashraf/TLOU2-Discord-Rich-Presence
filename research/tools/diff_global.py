import re

def load(fn):
    out = {}
    for line in open(fn, encoding="utf-8", errors="replace"):
        m = re.match(r"\+0x([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{16})\s+(.*)", line.strip())
        if m:
            out[int(m.group(1), 16)] = (m.group(2), m.group(3).strip())
    return out

a = load("global_ellie.txt")
b = load("global_abby.txt")
keys = sorted(set(a) | set(b))
print("ellie hits:", len(a), "abby hits:", len(b), "union:", len(keys))
print()
print("=== DIFFERENT ===")
for k in keys:
    if a.get(k) != b.get(k):
        va = a.get(k, ("-", "-"))
        vb = b.get(k, ("-", "-"))
        print(f"+0x{k:04X}  E:{va[0]} {va[1]:<28} A:{vb[0]} {vb[1]}")
print()
print("=== SAME (interesting names) ===")
for k in keys:
    if a.get(k) == b.get(k) and k in a:
        v, name = a[k]
        if name and not name.startswith("?"):
            print(f"+0x{k:04X}  {v} {name}")
