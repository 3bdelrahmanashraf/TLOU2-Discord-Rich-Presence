import json, subprocess, tempfile, re, sys
from pathlib import Path

repo = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-gh-repo"
issues = json.load(open(r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\all_issues.json", encoding="utf-8"))
by = {i["number"]: i for i in issues}

TBD_MAP = {
    3: [("- Universal No Return detection plan (#TBD / issue 01)", "- Universal No Return detection plan (#2)")],
    4: [("- Universal No Return detection plan (#TBD / issue 01)", "- Universal No Return detection plan (#2)"),
        ("- Current build snapshot capture (#TBD / issue 02)", "- Current build snapshot capture (#3)")],
    5: [("- Universal No Return detection plan (#TBD / issue 01)", "- Universal No Return detection plan (#2)"),
        ("- Current build profile and validation (#TBD / issue 03)", "- Current build profile and validation (#4)")],
    6: [("- No Return memory resolver implementation (#TBD / issue 04)", "- No Return memory resolver implementation (#5)")],
}

dry = "--dry" in sys.argv
changed = []
for iss in sorted(issues, key=lambda x: x["number"]):
    n = iss["number"]
    body = iss["body"] or ""
    orig = body
    # TBD replacements
    for old, new in TBD_MAP.get(n, []):
        body = body.replace(old, new)
    # normalize corrupted line endings first
    body = body.replace("\r\r\n", "\n").replace("\r\n", "\n").replace("\r", "\n")
    # encoding fixes: ??? (em dash) before ?? (middle dot)
    body = body.replace(" ??? ", " — ")
    body = body.replace(" ?? ", " · ")
    # dedup consecutive identical Source lines
    lines = body.splitlines()
    out = []
    for l in lines:
        if out and l.strip() and l == out[-1] and l.startswith("Source: "):
            continue
        out.append(l)
    body = "\n".join(out)
    if orig.endswith("\n") or orig.endswith("\r"):
        body += "\n"
    if body != orig:
        changed.append((n, iss["title"], orig, body))

print(f"CHANGED {len(changed)}")
for n, title, orig, body in changed:
    print(f"#{n} {title}")
    if dry:
        for o,nl in zip(orig.splitlines(), body.splitlines()):
            if o != nl:
                print(f"  - {o}")
                print(f"  + {nl}")
        # show length diffs if line counts differ
        o_lines = orig.splitlines(); n_lines = body.splitlines()
        if len(o_lines) != len(n_lines):
            print(f"  (line count {len(o_lines)} -> {len(n_lines)})")
    else:
        p = Path(tempfile.gettempdir()) / f"issue-fix-{n}.md"
        p.write_text(body, encoding="utf-8")
        r = subprocess.run(["gh", "issue", "edit", str(n), "--body-file", str(p)], cwd=repo, capture_output=True, text=True, encoding="utf-8")
        print("  OK" if r.returncode == 0 else f"  ERR {r.stderr.strip()}")
