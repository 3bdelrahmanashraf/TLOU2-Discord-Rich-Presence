import json
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"G:\The Last of Us - Part II Remastered\discord-rpc"
DIAG = os.path.join(BASE, "tlou2-diag")
TMP = os.path.join(DIAG, "tmp")
REPO = os.path.join(BASE, "tlou2-gh-repo")
RESEARCH = os.path.join(REPO, "research")
GH_REPO = "3bdelrahmanashraf/TLOU2-Discord-Rich-Presence"
LABEL = "office_2f_hunted_jesse_live"
MARKER = "Office 2F / Hunted / Jesse"


def write_utf8(path, text):
    with open(path, "wb") as f:
        f.write(text.encode("utf-8"))


def replace_once(text, old, new, label):
    if new in text:
        print(label, "already present")
        return text, False
    if old in text:
        return text.replace(old, new, 1), True
    raise AssertionError("could not find replacement anchor: " + label)


# 1. Archive dump, dumper log and cue status.
copies = [
    (os.path.join(DIAG, "region_%s.txt" % LABEL), os.path.join(RESEARCH, "dumps", "region_%s.txt" % LABEL)),
    (os.path.join(DIAG, "dump_%s.log" % LABEL), os.path.join(RESEARCH, "logs", "dump_%s.log" % LABEL)),
    (os.path.join(DIAG, "cue_%s.status" % LABEL), os.path.join(RESEARCH, "logs", "cue_%s.status" % LABEL)),
]
for src, dst in copies:
    shutil.copyfile(src, dst)
    print("archived", os.path.basename(dst))

# 2. Append MODLOG once, then copy it into the archive.
entry = """## 2026-11-30 - Office 2F / Hunted / Jesse

- User ground truth: **Office 2F, Hunted**, playing Jesse (inferred from the
  confirmed `+0x40` hash, not separately reported).
- `cue office_2f_hunted_jesse_live mode=region -> OK region=0`
  (`region_office_2f_hunted_jesse_live.txt`, 17:43:51).
- **NEW MAP CONFIRMED:** `+0xB238` = `E4673501293E5E42` = **Office 2F**. The
  label comes from user ground truth: FNV1a variants and a game-string search
  found no source string, so this is **not** claimed as a decoded name. The
  same hash was previously an undecoded map-ID pool slot at `+0x828`; only the
  active `+0xB238` observation makes it a confirmed map.
- **OPERATOR RE-CONFIRMED:** `+0x40` = `40374FCFF5721B81` = FNV1a
  (`jesse-player`). Hub `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`).
- Map-ID array: gas station, tv-station, resort, **office-2f** (`+0x828`),
  two still-undecoded IDs `6BFE0CA1E6B8F545` (`+0x928`) and
  `9F3CF99CC8DE6390` (`+0xA28`), supermarket. Meaning still unknown; not play
  history. Only `+0xB238` selects the active map.
- Progress raw values: `+0x1978` = `0000000100000001`, `+0x19C8` =
  `0000000000000004`, `+0x19D8` = `0000000E00000003`, `+0x1540` =
  `8BB1F131D5978CA4` (rolling history).
- Mode cross-check: `+0xF230` = `0000000100000001` and `+0xF238` =
  `0000000100000001`, exactly the same raw pair as Hardware Store/Hunted
  (Jesse) and many non-Hunted samples. These offsets remain rejected as
  active-mode slots (#39). Mode stays omitted from display.
- #31 runtime map table and checklist updated with Office 2F. No boss change:
  TV Station still lacks an active `+0xB238` observation and four boss hashes
  remain open.
"""
log_path = os.path.join(DIAG, "MODLOG.md")
log = open(log_path, "rb").read().decode("utf-8")
if MARKER not in log:
    if not log.endswith("\n"):
        log += "\n"
    log += "\n" + entry
    write_utf8(log_path, log)
    print("appended MODLOG entry")
else:
    print("MODLOG entry already present")
write_utf8(os.path.join(RESEARCH, "MODLOG.md"), log)

# 3. Update issue #31 body in both local and archived copies.
old_row = "| Hardware Store | `C3AC1A5D82CFFD39` | `hardware` (`EXE:hardware`) | `nr-hardware-store` | TODO | Confirmed 2026-11-30 at encounter start + score screen; re-confirmed Hunted, Jesse |\n"
new_row = old_row + "| Office 2F | `E4673501293E5E42` | user ground truth, source string undecoded | `nr-office-2f` | TODO | Confirmed 2026-11-30 (Hunted, Jesse); previously an undecoded pool slot at `+0x828` |\n"
old_check = "| Office 2F | Encounter area | `nr-office-2f` | TODO | TODO | TODO | Fallback `tlou2` |\n"
new_check = "| Office 2F | Encounter area | `nr-office-2f` | `E4673501293E5E42` | TODO | TODO | Confirmed 2026-11-30 (Hunted, Jesse); label from user ground truth, source string undecoded |\n"
old_note = "run at a different offset and has **never** been in the active `+0xB238` slot.\nOnly `+0xB238` selects the active map/large image.\n"
new_note = "run at a different offset and has **never** been in the active `+0xB238` slot.\n`E4673501293E5E42` was confirmed as Office 2F by an active `+0xB238` run on\n2026-11-30, but its presence in the array still does not imply a visit.\nOnly `+0xB238` selects the active map/large image.\n"
issue31_paths = [os.path.join(TMP, "issue31_body.md"), os.path.join(RESEARCH, "issues", "issue31.md")]
for path in issue31_paths:
    body = open(path, "rb").read().decode("utf-8")
    for label, old, new in (("runtime row", old_row, new_row),
                            ("checklist row", old_check, new_check),
                            ("array note", old_note, new_note)):
        body, changed = replace_once(body, old, new, label)
        if path == issue31_paths[0] and changed:
            print("updated issue31 body:", label)
    write_utf8(path, body)

# 4. Patch issue #31 on GitHub with an ASCII-only JSON payload.
issue31_text = open(issue31_paths[0], "rb").read().decode("utf-8")
# The body may contain UTF-8; ensure_ascii=True escapes it in the JSON payload.
patch_payload = os.path.join(TMP, "_payload_edit_issue31_office2f.json")
with open(patch_payload, "w", encoding="ascii") as f:
    json.dump({"body": issue31_text}, f, ensure_ascii=True)
patch = subprocess.run(
    ["gh", "api", "-X", "PATCH", f"repos/{GH_REPO}/issues/31", "--input", patch_payload, "--jq", ".number"],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
)
print("patched issue #31:", patch.stdout.decode("utf-8", errors="replace").strip() if patch.returncode == 0
      else patch.stderr.decode("utf-8", errors="replace").strip())

# 5. Update the research README status list.
readme_path = os.path.join(RESEARCH, "README.md")
readme = open(readme_path, "rb").read().decode("utf-8")
old_status = """the map name; ten maps validated with user ground truth: jackson, hospital,
  logging-camp, streets, shipping yard, infected-theater, hardware store
  `C3AC1A5D82CFFD39`, gas station `C1B4574FE7B02E1B`, state street
  `362FD33B64553DB0`, supermarket `AC6AD481438C9064`), score history array at
"""
new_status = """the map name; eleven maps validated with user ground truth: jackson, hospital,
  logging-camp, streets, shipping yard, infected-theater, hardware store
  `C3AC1A5D82CFFD39`, gas station `C1B4574FE7B02E1B`, state street
  `362FD33B64553DB0`, supermarket `AC6AD481438C9064`, office-2f
  `E4673501293E5E42`), score history array at
"""
readme, changed = replace_once(readme, old_status, new_status, "README status list")
if changed:
    write_utf8(readme_path, readme)
    print("updated research README")

# 6. Write issue comment snapshots.
comments = {
    "31": """## Office 2F / Hunted / Jesse

- **NEW MAP CONFIRMED:** `+0xB238` = `E4673501293E5E42` = **Office 2F**, from
  user ground truth. FNV variant and game-string searches found no source
  string, so this is not claimed as a decoded name.
- The same hash was previously an undecoded map-ID pool slot at `+0x828`; only
  the active `+0xB238` observation confirms it as the current map.
- Operator: Jesse (`+0x40` = `40374FCFF5721B81`). Hub:
  `8B579F47592E5421` (`t2r-theater-hub`).
- #31 body updated: runtime map table and checklist now carry
  `E4673501293E5E42`. TV Station still unconfirmed; four boss hashes open.
- Dump, dumper log and cue status archived; MODLOG updated and pushed.
""",
    "39": """## Hunted sample: Office 2F / Jesse

- `+0xF230` raw = `0000000100000001`; `+0xF238` raw =
  `0000000100000001`.
- This is the same raw pair as Hardware Store/Hunted (Jesse) and many
  non-Hunted samples, so `+0xF230`/`+0xF238` remain rejected as active-mode
  slots. Mode stays omitted from display; no new mode candidate.
""",
    "8": """## New Hunted evidence: Office 2F / Jesse

- User ground truth: **Office 2F, Hunted**, playing Jesse.
- Active map confirmed at `+0xB238` = `E4673501293E5E42` (Office 2F). Operator
  `+0x40` = `40374FCFF5721B81` (`jesse-player`).
- `+0xF230`/`+0xF238` = `0000000100000001`/`0000000100000001`, still rejected
  as active-mode slots (see #39).
- Dump, dumper log and cue status archived; MODLOG updated and pushed.
""",
}
markers = {
    "31": "Office 2F / Hunted / Jesse",
    "39": "Hunted sample: Office 2F / Jesse",
    "8": "New Hunted evidence: Office 2F / Jesse",
}
for num, text in comments.items():
    assert text.isascii(), "comment %s must be ASCII-safe" % num
    path = os.path.join(RESEARCH, "issues", "comment-issue%s-office-2f-hunted-jesse.md" % num)
    write_utf8(path, text)
    print("wrote", os.path.basename(path))

# 7. Archive scripts and post comments byte-safely.
for name in ("decode_office2f.py", "post_office2f_comments.py"):
    shutil.copyfile(os.path.join(TMP, name), os.path.join(RESEARCH, "tools", name))

for num, text in comments.items():
    dup = subprocess.run(
        ["gh", "api", f"repos/{GH_REPO}/issues/{num}/comments", "--paginate", "--jq", ".[].body"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    existing = dup.stdout.decode("utf-8", errors="replace")
    if dup.returncode == 0 and markers[num] in existing:
        print("issue #%s comment already present; skipped" % num)
        continue
    if dup.returncode != 0:
        print("duplicate check failed for #%s; continuing: %s" % (
            num, dup.stderr.decode("utf-8", errors="replace").strip()[:200]))
    payload = os.path.join(TMP, "_payload_comment_issue%s_office2f.json" % num)
    with open(payload, "w", encoding="ascii") as f:
        json.dump({"body": text}, f, ensure_ascii=True)
    post = subprocess.run(
        ["gh", "api", "-X", "POST", f"repos/{GH_REPO}/issues/{num}/comments", "--input", payload, "--jq", ".html_url"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if post.returncode == 0:
        print("posted issue #%s comment: %s" % (num, post.stdout.decode("utf-8", errors="replace").strip()))
    else:
        print("FAILED issue #%s comment: %s" % (num, post.stderr.decode("utf-8", errors="replace").strip()))
