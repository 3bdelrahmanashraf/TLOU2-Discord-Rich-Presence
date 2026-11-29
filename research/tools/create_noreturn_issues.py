import subprocess, tempfile, os, textwrap
from pathlib import Path

REPO = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-gh-repo"
TMP = Path(tempfile.mkdtemp(prefix="nr-issues-"))

MODES = [
    {
        "name": "Assault",
        "objective": "Three waves of a random human faction. Supply cache after each wave.",
        "line2": '`jackson · assault · kills 2/6 · 1,240 pts`',
        "kills": "`kills X/Y` (required count rises with run depth; target must be read from memory, not hardcoded)",
        "notes": "Progressive difficulty: deeper runs require more kills.",
    },
    {
        "name": "Hunted",
        "objective": "Survive continuous infected reinforcements until timer ends; cap on alive enemies. Supply drops after kill thresholds.",
        "line2": '`jackson · hunted · 7 kills · 1,240 pts`',
        "kills": "`7 kills` (live count; kills award 10 score points only in Hunted)",
        "notes": "Progressive difficulty: longer survival timer with run depth.",
    },
    {
        "name": "Capture",
        "objective": "Unlock guarded safe before timer. Reaching unseen works. If timer expires, safe locks and all enemies must be killed.",
        "line2": '`jackson · capture · kills 4 · 1,240 pts`',
        "kills": "`kills N` (no fixed target; timer-expired state means kill all enemies)",
        "notes": "Safe Captured bonus +50. Progressive difficulty: more required kills deeper in run.",
    },
    {
        "name": "Holdout",
        "objective": "Protect AI ally against infected until every enemy is dead. Fails if ally dies.",
        "line2": '`jackson · holdout · kills 11 · 1,240 pts`',
        "kills": "`kills N` (no fixed target; encounter ends when all enemies dead)",
        "notes": "More loot/trap mines spawn; bloater can appear in second half. Progressive difficulty: more required kills deeper in run.",
    },
]

CHARACTERS = [
    ("Ellie", "ellie"),
    ("Abby", "abby"),
    ("Joel", "joel"),
    ("Tommy", "tommy"),
    ("Dina", "dina"),
    ("Lev", "lev"),
    ("Manny", "manny"),
    ("Mel", "mel"),
    ("Jesse", "jesse"),
    ("Yara", "yara"),
    ("Marlene", "marlene"),
    ("Bill", "bill"),
]

# From https://thelastofus.fandom.com/wiki/No_Return (List of levels)
LEVELS = [
    "Brewery", "Forest", "Gas Station", "Gondola Station", "Hardware Store", "Hospital",
    "Houses", "Jackson", "Logging Camp", "Motel Lobby", "Nest", "Office 1F", "Office 2F",
    "Overlook", "Overpass", "Resort", "Restaurant", "School", "Shipping Yard",
    "State Street", "Subway Station", "Supermarket", "Streets", "TV Station",
]

BOSSES = [
    ("Arcade Bloater", "arcade"),
    ("Theater Infestation", "theater"),
    ("Resort Farm Rattler Captain", "resort-farm"),
    ("Garage Bloater", "garage"),
    ("Stripmall Seraphite Elite", "stripmall"),
    ("Hospital Basement Rat King", "hospital-basement"),
]

HIDEOUTS = [
    ("Ellie Hideout (Movie Theater maintenance room)", "hideout-ellie", "Ellie", "Movie Theater maintenance room (Ellie-aligned characters)"),
    ("Abby Hideout (Abandoned Aquarium 2nd floor)", "hideout-abby", "Abby", "Large room on the second floor of the Abandoned Aquarium (Abby-aligned characters)"),
]


def gh_create(title, body):
    p = TMP / "body.md"
    p.write_text(body, encoding="utf-8")
    r = subprocess.run(["gh", "issue", "create", "--title", title, "--body-file", str(p)], cwd=REPO, capture_output=True, text=True)
    if r.returncode != 0:
        print("ERR", title)
        print(r.stdout)
        print(r.stderr)
        return None
    url = r.stdout.strip()
    print(url)
    return url


def mode_issue(m):
    title = f"[No Return][Mode] {m['name']}"
    body = f"""## Summary
Track No Return **{m['name']}** mode detection, status formatting, validation, and Discord assets.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release).

## Mode data
| Field | Value |
|---|---|
| Mode | {m['name']} |
| Objective | {m['objective']} |
| Line 2 example | {m['line2']} |
| Kills/progress text | {m['kills']} |
| Notes | {m['notes']} |

## Detection / data needed
- [ ] Confirm live mode identifier (FNV hash / registry field / state value).
- [ ] Confirm mode can be distinguished at encounter start.
- [ ] Confirm run-depth/progressive-difficulty source for any target count.
- [ ] Validate mode value against known mode set; no guessing.

## Status formatting
- [ ] Line 2 includes lowercase mode name: `{m['name'].lower()}`.
- [ ] Kills/progress follows mode rules above.
- [ ] Omit unknown fields; never show wrong value.

## Discord assets / UI
- [ ] Large image: encounter/location-specific (see levels issue).
- [ ] Small image: operator portrait.
- [ ] Large hover: location name.
- [ ] Small hover: character name.

## Verification
- [ ] Snapshot/diff evidence recorded.
- [ ] Offline fixture test added.
- [ ] Live smoke test passed.
"""
    return gh_create(title, body)


def character_issue(name, key):
    title = f"[No Return][Character] {name}"
    body = f"""## Summary
Track No Return playable character **{name}**: detection, skin/prefix mapping, status text, and Discord asset.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release).

## Character data
| Field | Value |
|---|---|
| Character | {name} |
| Canonical key | `{key}` |
| Small image asset key (planned) | `{key}` (reuse story portrait style where possible) |
| Small image hover | `{name}` |
| Line 1 | `Playing as "{name}"` |

## Detection / data needed
- [ ] Confirm active skin FNV-1a hash(es) for {name} in fresh run snapshots.
- [ ] Map skin-name prefix to `{name}` (do not hardcode a single skin hash as operator identity).
- [ ] Confirm planning-board/fresh-run behavior (operator cannot change on same board).
- [ ] Validate against known 12-operator set.

## Discord assets / app status
| Asset | Key | Status | Notes |
|---|---|---|---|
| Small operator portrait | `{key}` | TODO | Upload/verify in Discord Developer App; fallback to existing portrait style. |

## Verification
- [ ] Fresh-run snapshot evidence recorded.
- [ ] Prefix mapping test added.
- [ ] Live smoke test passed.
"""
    return gh_create(title, body)


def boss_issue(name, slug):
    title = f"[No Return][Boss] {name}"
    body = f"""## Summary
Track No Return boss encounter **{name}**: detection, status formatting, and Discord asset.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release).

## Boss data
| Field | Value |
|---|---|
| Boss | {name} |
| Planned asset key | `nr-boss-{slug}` (TBD final naming) |
| Boss phase line 2 | `{{location}} · boss · {{score}}` |
| Boss fight status text | `Fighting {name}` (when in boss phase / if used by final status layout) |
| Large image hover | Location/boss name as finalized |

## Detection / data needed
- [ ] Confirm boss encounter identifier/hash/state.
- [ ] Confirm boss phase/state transition.
- [ ] Confirm score display; no kills part in boss encounters.
- [ ] Validate boss value against known 6-boss set.

## Discord assets / app status
| Asset | Key | Status | Notes |
|---|---|---|---|
| Large boss/location image | `nr-boss-{slug}` | TODO | Upload/verify in Discord Developer App; fallback to `tlou2`. |

## Verification
- [ ] Snapshot/diff evidence recorded.
- [ ] Offline fixture test added.
- [ ] Live smoke test passed.
"""
    return gh_create(title, body)


def hideout_issue(name, key, character, location_desc):
    title = f"[No Return][Hideout] {name}"
    body = f"""## Summary
Track No Return hideout **{name}** ({character}): detection, status formatting, and Discord asset.

Source: https://thelastofus.fandom.com/wiki/No_Return
Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release).

## Hideout data
| Field | Value |
|---|---|
| Hideout | {name} |
| Character alignment | {character}-aligned characters |
| In-game location | {location_desc} |
| Planned asset key | `{key}` (TBD final naming) |
| Planning board fallback | `No Return · planning board` |

## Detection / data needed
- [ ] Confirm hideout/planning-board state identifier.
- [ ] Confirm whether hideout can be distinguished by character/alignment.
- [ ] Ensure no stale encounter kills/score shown in hideout.

## Discord assets / app status
| Asset | Key | Status | Notes |
|---|---|---|---|
| Large hideout image | `{key}` | TODO | Upload/verify in Discord Developer App; fallback to `tlou2`. |
| Small operator portrait | `{character.lower()}` | TODO | Reuse character portrait. |

## Verification
- [ ] Snapshot/diff evidence recorded.
- [ ] Live smoke test passed.
"""
    return gh_create(title, body)


def levels_issue():
    title = "[No Return][Levels] Encounter areas, hideouts, bosses - asset/data checklist"
    rows = []
    for l in LEVELS:
        key = "nr-" + l.lower().replace(" ", "-").replace("/", "-")
        rows.append(f"| {l} | Encounter area | `{key}` | TODO | TODO | Fallback `tlou2` |")
    for h in HIDEOUTS:
        rows.append(f"| {h[0]} | Hideout | `{h[1]}` | TODO | TODO | {h[3]}; fallback `tlou2` |")
    for b in BOSSES:
        rows.append(f"| {b[0]} | Boss | `nr-boss-{b[1]}` | TODO | TODO | Fallback `tlou2`; boss phase `Fighting {b[0]}` |")
    table = "\n".join(rows)
    body = f"""## Summary
Master checklist for No Return levels/areas, hideouts, and bosses. Track data identification, Discord Developer App asset upload status, and runtime detection status.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2, #3, #4, #5, #6 and individual No Return issues.

## Status legend
- **Data ID**: hash/name/address/source identified
- **Discord asset**: uploaded and named correctly in Discord Developer App
- **Runtime**: detected and shown correctly in presence

## Checklist
| Location | Type | Planned asset key | Data ID | Discord asset | Notes |
|---|---|---|---:|---:|---|
{table}

## Rules
- Large image hover shows location/boss name.
- Missing/unknown assets fall back to `tlou2`.
- Boss phase status text: `Fighting {{Boss}}` where applicable.
- No wrong location; omit/fallback on validation failure.

## Acceptance criteria
- [ ] All locations have confirmed data identifiers or explicit TBD.
- [ ] All asset keys finalized and documented.
- [ ] Discord Developer App assets uploaded/verified.
- [ ] Runtime detection validated per location/boss/hideout.
"""
    return gh_create(title, body)


if __name__ == "__main__":
    created = []
    for m in MODES:
        created.append(mode_issue(m))
    for n,k in CHARACTERS:
        created.append(character_issue(n,k))
    for n,k,c,desc in HIDEOUTS:
        created.append(hideout_issue(n,k,c,desc))
    for n,s in BOSSES:
        created.append(boss_issue(n,s))
    created.append(levels_issue())
    print("TOTAL", len([x for x in created if x]))
