> **Plan update (2026-11-30):** `` is removed from the planned presence line. Normal encounters use `{location} · {mode}`; confirmed boss maps use `Fighting {Boss}`; planning board uses `No Return · planning board`. Score arrays/component records remain research evidence only.

## Summary
Track the two remaining No Return runtime-identification hunts as explicit phases. This issue exists because `{mode}` and boss identity are still unresolved; they must not be guessed from the map.

Planned status line (updated 2026-11-29): `Playing as "{character}"` / `{location} Â· {mode} Â· `. Kills and `Fighting {Boss}` are removed.

## Phase A â€” Mode identity hunt (all encounter modes)

**Goal:** identify a runtime slot/value for the active mode: `assault`, `hunted`, `capture`, `holdout` (and `boss` if exposed as a mode).

**Why unresolved:** the six-encounter run gave one mode per map. Rejected candidates: `+0x1978` (progress), `+0x1540` (rolling encounter history), `+0x538..+0xB38` static pool labels, and FNV1a mode-name hashes with no live active slot.

### Minimum capture matrix
| Capture | Map | Mode | State | Purpose |
|---|---|---|---|---|
| A1 | jackson | Hunted | start + score | Same map, different mode vs prior Assault |
| A2 | jackson | Capture | start + score | Same map, different mode |
| A3 | any Holdout map | Holdout | start + score | Holdout never captured |
| A4 | hospital | Hunted | start + score | Same mode, different map |
| A5 | shipping yard | Assault | start + score | Same mode, different map (control) |
| A6 | any boss map | Boss | live + score (+ full scan only if needed) | Confirm whether boss is exposed as mode |

Each capture is a **region dump** (~2 s). Add a full scan only if candidates fall outside the 0x10000 registry region.

### Acceptance criteria
- [ ] Constant for same mode across different maps.
- [ ] Different for different modes on same map (or strongest available disambiguation).
- [ ] Planning-board state does not leak as fake mode.
- [ ] Value validates against known mode set; unknown => omitted.
- [ ] At least two independent states per confirmed mode.
- [ ] Hashes/offsets/enums recorded in per-mode issues (#7 #8 #9 #10) and `research/MODLOG.md`.

### Per-mode tracking
- [ ] #7 Assault
- [ ] #8 Hunted
- [ ] #9 Capture
- [ ] #10 Holdout

## Phase B â€” Boss identity hunt (all bosses)

**Goal:** identify runtime boss identity where possible. For display, `Fighting {Boss}` may be derived from a confirmed 1:1 `+0xB238` mapâ†’boss lookup (#40). Runtime identity remains useful for validation/future-proofing; unknown/unmapped map hashes still omit boss text.

**Why unresolved:** one boss run (Theater, user reported Stalker) produced no boss identity hash/enum in region dumps or the 5,007 MB full scan. 117 boss-specific hash candidates decoded only map hash `infected-theater` (`+0xB238`). `+0x1530..+0x1548` is rolling encounter history.

### Boss capture matrix
| Capture | Boss | Map | Evidence needed | Status |
|---|---|---|---|---|
| B1 | Arcade Bloater | Arcade | region start + full scan + score | TODO |
| B2 | Stalker | Theater / infected-theater | region start + full scan + score | MAP HASH CONFIRMED (`728547A3A517790D`); runtime identity unresolved |
| B3 | Resort Farm Rattler Captain | Resort Farm | region start + full scan + score | TODO |
| B4 | Garage Bloater | Garage | region start + full scan + score | TODO |
| B5 | Stripmall Seraphite Elite | Stripmall | region start + full scan + score | TODO |
| B6 | Hospital Basement Rat King | Hospital Basement | region start + full scan + score | TODO |
| B7 | Repeat any boss | same | region start + score | TODO (rules out random per-run IDs) |

### Acceptance criteria
- [ ] Constant within same boss (live + score).
- [ ] Different across different bosses.
- [ ] Repeat run gives same value (not random like `+0x1540`).
- [ ] Validates against known 6-boss set; unknown => omitted.
- [ ] No inference from map name alone.
- [ ] Hashes/offsets/enums recorded in per-boss issues (#25-#30), #31 and `research/MODLOG.md`.

### Per-boss tracking
- [ ] #25 Arcade Bloater
- [ ] #26 Theater - Stalker
- [ ] #27 Resort Farm Rattler Captain
- [ ] #28 Garage Bloater
- [ ] #29 Stripmall Seraphite Elite
- [ ] #30 Hospital Basement Rat King

## Implementation guardrails
- Read-only memory only; no game writes, no save edits.
- Never hardcode operator skin hashes; derive operator from skin-name prefix.
- Never show unvalidated mode/boss. Omit on failure.
- Keep dumps/caches under `discord-rpc\...`; no C: installs/caches.
- Akane/dev tools are research-only, never shipped/runtime dependencies.

## Related
#2 #3 #4 #5 #6 #7 #8 #9 #10 #25 #26 #27 #28 #29 #30 #31