import json, subprocess, tempfile
from pathlib import Path

repo = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-gh-repo"

# Update #32 verification checkbox
r = subprocess.run(["gh", "issue", "view", "32", "--json", "body"], cwd=repo, capture_output=True, text=True, encoding="utf-8")
body = json.loads(r.stdout)["body"]
old = "- [ ] All shipped story keys are uploaded/verified in Discord Dev App."
new = "- [x] All shipped story keys are uploaded/verified in Discord Dev App."
if old in body:
    body2 = body.replace(old, new)
    p = Path(tempfile.gettempdir()) / "issue-32.md"
    p.write_text(body2, encoding="utf-8")
    r2 = subprocess.run(["gh", "issue", "edit", "32", "--body-file", str(p)], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    print("GH", "OK" if r2.returncode == 0 else "ERR")
else:
    print("GH SKIP")

# Update local draft
local = Path(r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\issues\06-discord-dev-app-assets-master.md")
if local.exists():
    t = local.read_text(encoding="utf-8")
    replacements = [
        ("- [ ] `ellie` — Ellie (existing)", "- [x] `ellie` — Ellie (existing)"),
        ("- [ ] `abby` — Abby (existing)", "- [x] `abby` — Abby (existing)"),
        ("- [ ] `joel` — Joel (existing)", "- [x] `joel` — Joel (existing)"),
        ("- [ ] `tommy` — Tommy", "- [x] `tommy` — Tommy"),
        ("- [ ] `dina` — Dina", "- [x] `dina` — Dina"),
        ("- [ ] `lev` — Lev", "- [x] `lev` — Lev"),
        ("- [ ] `manny` — Manny", "- [x] `manny` — Manny"),
        ("- [ ] `mel` — Mel", "- [x] `mel` — Mel"),
        ("- [ ] `jesse` — Jesse", "- [x] `jesse` — Jesse"),
        ("- [ ] `yara` — Yara", "- [x] `yara` — Yara"),
        ("- [ ] `marlene` — Marlene", "- [x] `marlene` — Marlene"),
        ("- [ ] `bill` — Bill", "- [x] `bill` — Bill"),
        ("- [ ] All shipped story keys are uploaded/verified in Discord Dev App.", "- [x] All shipped story keys are uploaded/verified in Discord Dev App."),
    ]
    for o, n in replacements:
        t = t.replace(o, n)
    local.write_text(t, encoding="utf-8")
    print("LOCAL OK")
