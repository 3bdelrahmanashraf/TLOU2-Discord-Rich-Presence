import json
issues = json.load(open(r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\all_issues.json", encoding="utf-8"))
by = {i["number"]: i for i in issues}
for n in [11, 31]:
    body = by[n]["body"] or ""
    orig = body
    body = body.replace(" ??? ", " — ")
    body = body.replace(" ?? ", " · ")
    lines = body.splitlines()
    out = []
    for l in lines:
        if out and l.strip() and l == out[-1] and l.startswith("Source: "):
            continue
        out.append(l)
    body2 = "\n".join(out)
    if orig.endswith("\n"):
        body2 += "\n"
    print(n, body2 != orig, body2.replace('\r\n','\n') != orig.replace('\r\n','\n'))
    print(' orig has crlf', '\r\n' in orig)
