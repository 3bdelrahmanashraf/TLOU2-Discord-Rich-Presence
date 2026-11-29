# No Return Universal Detection Plan

Status: draft  
Scope: version-resilient No Return detection design. This is **not** a current-build implementation spec and **not** approved for shipping.  
Date: 2026-11-24

## 1. Goal

Make future No Return support work across multiple game builds without hardcoding one build's absolute memory layout. The shipped v1.1.0 story path remains unchanged and metadata-only.

## 2. Non-goals

- No guarantee of compatibility with every unknown future game build.
- No memory writes, hooks, save edits, or gameplay modification.
- No manual operator/encounter picker, config selection UI, or user prompt.
- No ASI loader, no bundled Python/runtime, no Akane dependency.
- No install or cache on C: drive. Any local cache lives in the mod folder.
- No version bump, packaging, or release until a build-specific implementation spec is approved.

## 3. Compatibility Contract

The mod supports No Return through **tested build profiles + best-effort discovery + safe fallback**.

| Result | Behavior |
|---|---|
| Tested profile matches and validates | Show No Return status fields that pass validation. |
| Unknown build, discovery succeeds and validates | Show status; log as unverified build; may cache profile in mod folder. |
| Unknown build, discovery fails or validation fails | Do not guess. Fall back to safe No Return/story metadata state; omit unknown live fields. |
| Story mode | Always uses existing metadata path; unaffected by No Return memory support. |

Never show a wrong operator, location, mode, kills, or score. Omit unknown fields instead.

## 4. Build Fingerprint

Every runtime attach computes a build fingerprint before reading No Return memory.

Candidate fingerprint inputs:

- executable file size
- PE `TimeDateStamp`
- PE `SizeOfImage`
- optional file/product version string
- optional stable hash of selected PE headers/text metadata (not a full expensive hash unless needed)

The fingerprint selects a profile and is written to logs. It must not include personal data.

## 5. Detection Layers

Resolve in order. Stop at the first layer that produces a validated result.

### Layer A - Tested Profile

A shipped or locally cached profile keyed by build fingerprint. Contains resolved RVAs/offsets/signature IDs and validation rules. Fast path.

### Layer B - Signature Discovery

Find anchors by byte/structure patterns in code, not hardcoded VAs. Use only after current-build snapshots confirm stable instruction shapes.

Possible signature targets:

- script-native registration routine / registry list head
- score telemetry emitter constants (`0x408`, `0x6ed8`, `0x6edc`, `0x6ec8`)
- kills telemetry emitter shape
- registry region references

Signatures must be versioned and validated; a pattern match alone is not enough.

### Layer C - Semantic Hash Discovery

Scan for known FNV-1a script-native name hashes and verify structure. This is the preferred cross-version anchor because names are semantic.

Examples of semantic anchors:

- `rogue-get-run-active`
- `rogue-get-overall-mode`
- `rogue-get-player-character`
- `rogue-get-player-character-look`
- `rogue-get-all-score-data`
- `track-rogue-encounter-score`

Validation for a registry candidate:

- expected hashes present
- 0x18-stride entry shape looks plausible
- nearby/linked values resolve safely
- derived fields pass value validation

### Layer D - Safe Fallback

If no layer validates, disable live No Return memory fields. Story continues normally. No Return may degrade to metadata-only/generic state if that can be done without guessing.

## 6. Profile Schema

Profiles are data, not code. Suggested shape:

```json
{
  "schema_version": 1,
  "build_id": "sha256-or-composite-id",
  "display_name": "tlou-ii.exe <version/build>",
  "fingerprint": {
    "exe_size": 0,
    "pe_timestamp": "0x0",
    "size_of_image": "0x0",
    "file_version": ""
  },
  "status": "tested|unverified|broken",
  "anchors": {
    "registry_rva": "0x0",
    "registry_size": "0x10000",
    "registry_stride": "0x18",
    "active_skin_offset": "0x40",
    "score_element_stride": "0x408",
    "score_total_offset": "0x6ed8",
    "score_encounter_offset": "0x6edc",
    "score_grade_offset": "0x6ec8"
  },
  "signatures": {
    "registry_registration": "",
    "score_emitter": "",
    "kills_emitter": ""
  },
  "hashes": {
    "rogue_get_run_active": "0xAD5D475DF69EFD65",
    "rogue_get_overall_mode": "0x7D8C15B0E602F4E8"
  },
  "validation": {
    "known_skin_prefixes": ["ellie", "abby", "joel", "tommy", "dina", "lev", "manny", "mel", "jesse", "yara", "marlene", "bill"],
    "max_reasonable_score": 999999,
    "max_reasonable_kills": 999
  },
  "notes": ""
}
```

Notes:

- RVAs/offsets above are examples/placeholders; current-build values belong in the current-build profile, not as universal constants.
- Cache discovered profiles in the mod folder, e.g. `profiles/cache/`.
- Shipped profiles may live in `profiles/` inside the mod package.

## 7. Runtime Rules

- Read-only `ReadProcessMemory`/equivalent access only.
- All addresses computed from live module base.
- Every pointer/value read is bounds-checked and type/range-checked.
- No busy polling beyond normal helper cadence; reuse existing poll model.
- On read failure, keep last known good value for a short grace period, then drop unknown fields.
- Never block story status because No Return memory lookup failed.

## 8. Validation Rules

A value is publishable only when valid:

- **Operator/skin**: hash resolves to known skin or known prefix; active operator derived by prefix mapping.
- **Mode**: hash/value maps to known No Return mode.
- **Location/boss**: hash/value maps to known area or boss; otherwise omit location.
- **Kills**: integer, non-negative, within sane bound; mode-specific target only shown when confirmed.
- **Score**: float/int in sane range; grade in known set.
- **State**: if run not active / not in encounter, do not show stale encounter kills/score.

If validation fails, log the reason once per transition and degrade safely.

## 9. Offline Test Strategy

Build a snapshot-based test harness before shipping memory logic.

Fixtures:

- `region_ellie_fresh.txt`
- `region_abby_fresh.txt`
- `region_ellie_hunted_start.txt`
- `region_ellie_hunted_5kills.txt`
- additional Assault/Capture/Holdout/boss snapshots

Tests:

- profile selection by fingerprint
- semantic hash discovery
- field extraction and validation
- fallback on corrupted/missing/unknown profile
- no-wrong-value guarantee

## 10. Observability

Log to existing mod log, with clear labels:

- build fingerprint
- selected profile/source (tested/signature/semantic/cache/fallback)
- validation failures (rate-limited)
- discovered-but-unverified profile path

Do not spam logs every poll when state is unchanged.

## 11. Release Policy

- v1.1.0 remains story-only shipped behavior.
- Universal plan must be accepted before current-build implementation is treated as final.
- Current-build profile/implementation becomes a separate versioned plan/spec.
- No version bump or Nexus/GitHub release until implementation, tests, docs, and asset checklist are complete and approved.

## 12. Current-Build Plan (Separate, Next Version)

The current game build is the first profile candidate, not the universal model.

Next document: `NO_RETURN_CURRENT_BUILD_PLAN.md` (or equivalent), after this universal plan is accepted. It should cover:

1. Capture fresh-run snapshots on the current build (`dump_region.bat`).
2. Diff Ellie/Abby fresh runs and Hunted/other mode snapshots.
3. Confirm live slots for skin/operator, mode, location, kills, score, target values.
4. Produce a current-build profile JSON with fingerprint and validated offsets.
5. Define implementation scope for a future release (proposed v1.2.0, no bump until approved).
6. Run offline fixture tests and live smoke checks before release.