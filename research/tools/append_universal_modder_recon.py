import json
import os
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"G:\The Last of Us - Part II Remastered\discord-rpc"
DIAG = os.path.join(BASE, "tlou2-diag")
REPO = os.path.join(BASE, "tlou2-gh-repo")
RESEARCH = os.path.join(REPO, "research")
GH_REPO = "3bdelrahmanashraf/TLOU2-Discord-Rich-Presence"
MARKER = "universal-modder recon: install, scan, route pinning"
COMMENT_MARKER = "Universal-modder recon archived"


def read_utf8(path):
    return open(path, "rb").read().decode("utf-8")


def write_utf8(path, text):
    with open(path, "wb") as f:
        f.write(text.encode("utf-8"))


# 1. Archive the two recon docs as UTF-8 bytes.
for name in ("MODDING_PLAN.md", "UNIVERSAL_MODDER_SETUP.md"):
    src = os.path.join(DIAG, name)
    data = open(src, "rb").read()
    data.decode("utf-8")  # validate before copying
    dst = os.path.join(RESEARCH, name)
    with open(dst, "wb") as f:
        f.write(data)
    print("copied", name, len(data), "bytes")

# 2. Convert the UTF-16 scan JSON to UTF-8 and validate it.
scan_src = os.path.join(BASE, "um-work", "tlou2_scan.json")
scan_obj = json.loads(open(scan_src, "rb").read().decode("utf-16"))
scan_out = json.dumps(scan_obj, indent=2, ensure_ascii=False) + "\n"
write_utf8(os.path.join(RESEARCH, "tlou2_scan.json"), scan_out)
print("scan engine:", scan_obj["engine"]["key"], "indexed:", scan_obj["files_indexed"])

# 3. Append the MODLOG entry once, then copy it into the archive.
entry = """## 2026-11-30 - universal-modder recon: install, scan, route pinning

- User asked for the exact OpenCode 2 install command:
  `opencode plugin add 'github:rehan-remade/universal-modder#main::path:plugins/opencode'`
  (um tool + fal MCP), with skills added separately using Skills only.
- Bundled OpenCode CLI v2.2.6 was used. Config/cache/data/state, npm, uv and
  UM_HOME were redirected under `discord-rpc/opencode-xdg`, `discord-rpc/uv-xdg`
  and `discord-rpc/um-home`. The first `um kb search` created a small C: KB cache
  before UM_HOME was redirected; future runs use the redirected home. No game,
  save or mod artifacts were changed.
- Installed universal-modder 0.2.0 at upstream commit
  `a34eae75732d7fd5e7810abde188063e72829525`; 13 skills were copied under
  `.agents/skills/`. The plugin config points at the local `um.exe`. `um_run`
  and the fal MCP need an OpenCode restart to load in this session; the `um`
  CLI worked directly.
- `um kb search` found no TLOU2 / Naughty Dog field note. This project's recon
  is written up in `MODDING_PLAN.md` instead of claiming an upstream note.
- Read-only `um scan`: native x64, "Unknown native engine" (confidence 10), no
  anti-cheat and no managed runtime. `winmm.dll` is Ultimate-ASI-Loader-x64
  7.7.0, `modloader.asi` is present, ReShade is installed, and `mods/` holds
  `.psarc` packages. Local build from crash dumps: v1.0.10402.1014. Save root,
  registry config and log paths are documented in `MODDING_PLAN.md`.
- Route pinned: shipped v1.2.0 stays metadata-only. Full No Return remains
  read-only native research; only 1:1 runtime-validated fields may display,
  Akane is never bundled or depended on, and there is no manual picker or save
  edit. Active mode and runtime boss identity stay omitted.
- Archived `MODDING_PLAN.md`, `UNIVERSAL_MODDER_SETUP.md`, the UTF-8-converted
  `tlou2_scan.json` and this comment snapshot in `research/`. No detection
  decision changed; next captures still prioritize TV Station as active
  `+0xB238`, the four missing boss hashes, and same-map mode contrasts.
"""
log_path = os.path.join(DIAG, "MODLOG.md")
log = read_utf8(log_path)
if MARKER not in log:
    if not log.endswith("\n"):
        log += "\n"
    log += "\n" + entry
    write_utf8(log_path, log)
    print("appended MODLOG entry")
else:
    print("MODLOG entry already present")
write_utf8(os.path.join(RESEARCH, "MODLOG.md"), log)

# 4. Write the issue #2 comment snapshot.
comment = """## Universal-modder recon archived

Installed the OpenCode 2 plugin with the requested command
`opencode plugin add 'github:rehan-remade/universal-modder#main::path:plugins/opencode'`
(um tool + fal MCP). Skills were added separately with Skills only (13 skills
under `.agents/skills/`).

- `um` CLI: universal-modder 0.2.0 at upstream commit `a34eae7`. Plugin config
  points at the local `um.exe`; `um_run` and fal MCP need an OpenCode restart to
  load in this session. CLI recon worked immediately.
- All config/cache/data/state, npm, uv and UM_HOME paths are redirected under
  `discord-rpc/`. The first KB search made a small C: KB cache before UM_HOME
  was set; no game files, saves or mod artifacts were changed.
- `um kb search` found no TLOU2 / Naughty Dog field note. The project recon is
  the field note.
- Read-only `um scan`: native x64 / Unknown native engine (confidence 10), no
  anti-cheat, no managed runtime. Loader = `winmm.dll` Ultimate-ASI-Loader-x64
  7.7.0; `modloader.asi`, ReShade and `mods/` `.psarc` packages are present.
  Local build: v1.0.10402.1014.
- Route pinned: v1.2.0 stays metadata-only. Full No Return stays read-only
  native research with only 1:1 validated fields displayed; no Akane in the
  shipped mod, no manual picker, no save edits. Active mode and runtime boss
  identity remain omitted.
- Archived: `research/MODDING_PLAN.md`,
  `research/UNIVERSAL_MODDER_SETUP.md`, `research/tlou2_scan.json` (UTF-8),
  this comment snapshot and the append script. MODLOG updated. No detection
  decision changed; next captures still prioritize TV Station as active
  `+0xB238`, the four missing boss hashes, and same-map mode contrasts.
"""
assert comment.isascii(), "comment must be ASCII-safe before JSON payload"
comment_path = os.path.join(RESEARCH, "issues", "comment-issue2-universal-modder-recon.md")
write_utf8(comment_path, comment)
print("wrote", os.path.basename(comment_path))

# 5. Archive this script, then post the comment byte-safely via the GitHub API.
shutil.copyfile(__file__, os.path.join(RESEARCH, "tools", "append_universal_modder_recon.py"))
payload = os.path.join(DIAG, "tmp", "_payload_comment_issue2_universal_modder_recon.json")
with open(payload, "w", encoding="ascii") as f:
    json.dump({"body": comment}, f, ensure_ascii=True)

dup = subprocess.run(
    ["gh", "api", f"repos/{GH_REPO}/issues/2/comments", "--paginate", "--jq", ".[].body"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
existing = dup.stdout.decode("utf-8", errors="replace")
if dup.returncode == 0 and COMMENT_MARKER in existing:
    print("issue #2 comment already present; skipped")
else:
    if dup.returncode != 0:
        print("duplicate check failed; continuing:", dup.stderr.decode("utf-8", errors="replace").strip()[:200])
    post = subprocess.run(
        ["gh", "api", "-X", "POST", f"repos/{GH_REPO}/issues/2/comments", "--input", payload, "--jq", ".html_url"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    out = post.stdout.decode("utf-8", errors="replace").strip()
    if post.returncode == 0:
        print("posted issue #2 comment:", out)
    else:
        print("FAILED issue #2 comment:", post.stderr.decode("utf-8", errors="replace").strip())
