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
LABEL = "logging_camp_capture_jesse_live"
MARKER = "Logging Camp / Capture / Jesse"


def write_utf8(path, text):
    with open(path, "wb") as f:
        f.write(text.encode("utf-8"))


# 1. Archive the raw dump, dumper log and cue status receipt.
copies = [
    (os.path.join(DIAG, "region_%s.txt" % LABEL), os.path.join(RESEARCH, "dumps", "region_%s.txt" % LABEL)),
    (os.path.join(DIAG, "dump_%s.log" % LABEL), os.path.join(RESEARCH, "logs", "dump_%s.log" % LABEL)),
    (os.path.join(DIAG, "cue_%s.status" % LABEL), os.path.join(RESEARCH, "logs", "cue_%s.status" % LABEL)),
]
for src, dst in copies:
    shutil.copyfile(src, dst)
    print("archived", os.path.basename(dst))

# 2. Append the MODLOG entry once, then copy it into the archive.
entry = """## 2026-11-30 - Logging Camp / Capture / Jesse

- User ground truth: **Logging Camp, Capture**, playing Jesse (inferred from
  the confirmed `+0x40` hash, not separately reported).
- `cue logging_camp_capture_jesse_live mode=region -> OK region=0`
  (`region_logging_camp_capture_jesse_live.txt`, 17:36:51).
- **MAP RE-CONFIRMED:** `+0xB238` = `ECC71E9F8DA61CF0`, labelled
  `logging-camp`. This is now confirmed on a second mode and operator (earlier
  logging-camp dumps were Hunted with Abby).
- **OPERATOR RE-CONFIRMED:** `+0x40` = `40374FCFF5721B81` = FNV1a
  (`jesse-player`). Hub `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`).
- Map-ID array (meaning still unknown, not play history): `+0x528` gas station,
  `+0x628` tv-station, `+0x728` resort, `+0x828` `E4673501293E5E42`,
  `+0x928` `6BFE0CA1E6B8F545`, `+0xA28` `9F3CF99CC8DE6390` (the last three
  remain undecoded; an FNV1a search over game strings found no source),
  `+0xB28` supermarket. Only `+0xB238` identifies the active map.
- Progress raw values: `+0x1978` = `0000000000000002`, `+0x19C8` =
  `0000000000000003`, `+0x19D8` = `0000000E00000002`, `+0x1540` =
  `08105494073DDB5E` (rolling history).
- Mode cross-check: `+0xF230` = `0000000300000003` and `+0xF238` =
  `0000000300000004`. Hardware Store/Assault (Ellie) had the **same** raw pair,
  while other Capture samples read `0000000400000004`/`0000000400000002`
  (Gas Station/Ellie) and `0000000200000002`/`0000000200000001`
  (Streets/Abby). Identical pairs across different modes confirm these offsets
  remain rejected as active-mode slots (#39). Mode stays omitted from display.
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

# 3. Write issue comment snapshots.
comments = {
    "31": """## Logging Camp / Capture / Jesse

- User ground truth: **Logging Camp, Capture**, playing Jesse.
- `+0xB238` = `ECC71E9F8DA61CF0` RE-CONFIRMED as `logging-camp` on a second
  mode/operator (earlier logging-camp dumps were Hunted with Abby).
- `+0x40` = `40374FCFF5721B81` (`jesse-player`); `+0x58` =
  `8B579F47592E5421` (`t2r-theater-hub`).
- Map-ID pool: gas station, tv-station, resort, three undecoded IDs and
  supermarket. Pool slots are still not play history; only `+0xB238` is the
  active map. TV Station remains unconfirmed; four boss hashes remain open.
- Dump, dumper log and cue status archived; MODLOG updated and pushed.
""",
    "39": """## Capture sample: Logging Camp / Jesse

- `+0xF230` raw = `0000000300000003`; `+0xF238` raw =
  `0000000300000004`.
- Hardware Store/Assault (Ellie) had the **same** raw pair. Other Capture
  samples read `0000000400000004`/`0000000400000002` (Gas Station/Ellie) and
  `0000000200000002`/`0000000200000001` (Streets/Abby).
- Identical values across Assault and Capture keep `+0xF230`/`+0xF238`
  rejected as active-mode slots. Mode stays omitted from display; no new mode
  candidate from this run.
""",
    "9": """## New Capture evidence: Logging Camp / Jesse

- User ground truth: **Logging Camp, Capture**, playing Jesse.
- Read-only region dump confirms active map `+0xB238` =
  `ECC71E9F8DA61CF0` (`logging-camp`) and operator `+0x40` =
  `40374FCFF5721B81` (`jesse-player`).
- This is the second Capture sample (the first was Gas Station/Ellie). No
  active-mode slot was validated; `+0xF230`/`+0xF238` remain rejected (see
  #39).
- Dump, dumper log and cue status archived; MODLOG updated and pushed.
""",
}
markers = {
    "31": "Logging Camp / Capture / Jesse",
    "39": "Capture sample: Logging Camp / Jesse",
    "9": "New Capture evidence: Logging Camp / Jesse",
}
for num, text in comments.items():
    assert text.isascii(), "comment %s must be ASCII-safe" % num
    path = os.path.join(RESEARCH, "issues", "comment-issue%s-logging-camp-capture-jesse.md" % num)
    write_utf8(path, text)
    print("wrote", os.path.basename(path))

# 4. Archive the analysis and posting scripts.
shutil.copyfile(os.path.join(TMP, "compare_f230_f238.py"), os.path.join(RESEARCH, "tools", "compare_f230_f238.py"))
shutil.copyfile(__file__, os.path.join(RESEARCH, "tools", "post_logging_capture_comments.py"))

# 5. Post comments byte-safely, skipping duplicates.
for num, text in comments.items():
    dup = subprocess.run(
        ["gh", "api", f"repos/{GH_REPO}/issues/{num}/comments", "--paginate", "--jq", ".[].body"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    existing = dup.stdout.decode("utf-8", errors="replace")
    if dup.returncode == 0 and markers[num] in existing:
        print("issue #%s comment already present; skipped" % num)
        continue
    if dup.returncode != 0:
        print("duplicate check failed for #%s; continuing: %s" % (
            num, dup.stderr.decode("utf-8", errors="replace").strip()[:200]))
    payload = os.path.join(TMP, "_payload_comment_issue%s_logging_capture.json" % num)
    with open(payload, "w", encoding="ascii") as f:
        json.dump({"body": text}, f, ensure_ascii=True)
    post = subprocess.run(
        ["gh", "api", "-X", "POST", f"repos/{GH_REPO}/issues/{num}/comments", "--input", payload, "--jq", ".html_url"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if post.returncode == 0:
        print("posted issue #%s comment: %s" % (num, post.stdout.decode("utf-8", errors="replace").strip()))
    else:
        print("FAILED issue #%s comment: %s" % (num, post.stderr.decode("utf-8", errors="replace").strip()))
