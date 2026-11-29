import json
issues = json.load(open(r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\all_issues.json", encoding="utf-8"))
by = {i["number"]: i for i in issues}
n = 11
orig = by[n]["body"] or ""
body = orig.replace(" ??? ", " — ").replace(" ?? ", " · ")
lines = body.splitlines()
out = []
for l in lines:
    if out and l.strip() and l == out[-1] and l.startswith("Source: "):
        continue
    out.append(l)
body2 = "\n".join(out)
if orig.endswith("\n"):
    body2 += "\n"
o = orig.replace("\r\n", "\n").splitlines()
b = body2.replace("\r\n", "\n").splitlines()
for i, (x, y) in enumerate(zip(o, b)):
    if x != y:
        print(i + 1)
        print("O", repr(x))
        print("N", repr(y))
print("len", len(o), len(b))
if len(o) != len(b):
    print("tail O", repr(o[-5:]))
    print("tail N", repr(b[-5:]))
