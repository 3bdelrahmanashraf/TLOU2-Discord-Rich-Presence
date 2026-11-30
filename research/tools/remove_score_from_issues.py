import json
import os
import subprocess

REPO = "3bdelrahmanashraf/TLOU2-Discord-Rich-Presence"
TMP = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\tmp"
NUMBERS = [3, 4, 5, 6, 7, 8, 9, 10, 25, 26, 27, 28, 29, 30, 31, 39, 40]

NOTE = (
    "> **Plan update (2026-11-30):** `{score}` is removed from the planned "
    "presence line. Normal encounters use `{location} · {mode}`; confirmed boss "
    "maps use `Fighting {Boss}`; planning board uses `No Return · planning board`. "
    "Score arrays/component records remain research evidence only.\n\n"
)

REPLACEMENTS = [
    ("{location} · {mode} · {score}", "{location} · {mode}"),
    ("Fighting {Boss} · {score}", "Fighting {Boss}"),
    ("`{location} · {mode} · {score}`", "`{location} · {mode}`"),
    ("`Fighting {Boss} · {score}`", "`Fighting {Boss}`"),
    ("`jackson · hunted · 1,240 pts`", "`jackson · hunted`"),
    ("`jackson · assault · 1,240 pts`", "`jackson · assault`"),
    ("`Fighting Stalker · 1,012 pts`", "`Fighting Stalker`"),
    (" · {score}", ""),
    ("{score}", ""),
    ("score only", "boss name"),
    ("score if known", "boss name from confirmed map hash"),
    ("Kills and `Fighting {Boss}` are removed from the status line: no reliable runtime value was found. Boss encounters use score only if known.",
     "Kills and score are removed from the status line by user decision. "
     "`Fighting {Boss}` is allowed only via a confirmed 1:1 map→boss lookup (#40); "
     "unknown/unmapped hashes omit it."),
    ("Kills removed from status line", "Kills and score removed from status line"),
    ("**Kills removed from status line.**", "**Kills and score removed from status line.**"),
    ("**`Fighting {Boss}` removed from status line**", "**`Fighting {Boss}` via confirmed map-hash lookup only**"),
    ("no kills, no `Fighting {Boss}`", "no kills and no score; boss text may be derived from confirmed map hash"),
    ("kills/progress text", "progress text (research only)"),
]


def main():
    for n in NUMBERS:
        out = subprocess.run(
            ["gh", "issue", "view", str(n), "--repo", REPO, "--json", "body"],
            capture_output=True, text=True, check=True,
        )
        data = json.loads(out.stdout)
        body = data.get("body") or ""
        new = NOTE + body
        for old, replacement in REPLACEMENTS:
            new = new.replace(old, replacement)
        path = os.path.join(TMP, f"nr_no_score_issue{n}.md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
        print(n, len(body), "->", len(new))


if __name__ == "__main__":
    main()
