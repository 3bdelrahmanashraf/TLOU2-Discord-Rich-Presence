> **Plan update (2026-11-30):** `` is removed from the planned presence line. Normal encounters use `{location} · {mode}`; confirmed boss maps use `Fighting {Boss}`; planning board uses `No Return · planning board`. Score arrays/component records remain research evidence only.

## Summary
Track No Return boss encounter **Hospital Basement Rat King**: runtime identity detection, hash/data capture, and Discord asset.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots, complete), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release), #31 (Levels checklist).

## Boss data
| Field | Value |
|---|---|
| Boss display name | Rat King |
| Location/map | Hospital Basement |
| Internal key (planned) | `hospital-basement-rat-king` |
| Planned asset key | `nr-boss-hospital-basement` (TBD final naming) |
| Planned line 2 | `Fighting {Boss} Â· ` when map hash is confirmed; otherwise omit |
| Large image hover | Location name (current plan) |

## Detection / data needed
- [ ] Confirm boss encounter identifier/hash/enum/state.
- [ ] Confirm boss phase/state transition if exposed.
- [ ] Confirm score display at boss results.
- [ ] Validate boss value against known 6-boss set.

## Discord assets / app status
| Asset | Key | Status | Notes |
|---|---|---|---|
| Large boss/location image | `nr-boss-hospital-basement` | TODO | Upload/verify in Discord Developer App; fallback to `tlou2`. |


## Derived map lookup (user-confirmed, 2026-11-29)
Boss text may be rendered as `Fighting {Boss}` from a confirmed `+0xB238` map hash. This is a static 1:1 mapâ†’boss lookup, not runtime boss-identity detection. Unknown/unmapped hash => omit.

Tracking: #40
## Status formatting (planned, updated 2026-11-29)
- Line 1: `Playing as "{character}"`
- Line 2: `{location} Â· {mode} Â· ` (omit unknown parts)
- Large image hover: `{location}`; small hover: `{character}`
- **`Fighting {Boss}` is allowed only via confirmed map-hash lookup** (`+0xB238` -> boss table in #40). Do not infer from unconfirmed map, mode, order, or prior encounter.
- Boss encounters show boss name when known.

## Capture phases (boss identity hunt)
Goal: find a runtime slot/value that identifies the active boss. A slot is **confirmed** only when it is constant within the same boss, different across bosses, and stable on a repeat run.

| Phase | What to capture | Why | Status |
|---|---|---|---|
| B0 Baseline | Boss map/encounter start, region dump (2 s) | Fast candidate diff | TODO |
| B1 Boss live full scan | Full process scan (~7 min) during boss fight | Catch values outside 0x10000 region | TODO |
| B2 Boss score | Region dump at score/results screen (2 s) | Check persistence and score-record correlation | TODO |
| B3 Cross-boss diff | At least one different boss, same capture set | Proves slot identifies boss, not map/mode | TODO |
| B4 Repeat same boss | Repeat same boss on another run | Rules out random per-run IDs like `+0x1540` | TODO |

## Hash / data tracking
| Field | Expected / candidate | Value/hash | Source dump | State |
|---|---|---|---|---|
| Active boss slot | unknown | - | - | unknown |
| Boss value/hash/enum | `hospital-basement-rat-king` | - | - | unknown |
| Boss display string | `Hospital Basement Rat King` | - | - | unknown |
| Boss map/location hash | may equal map slot | - | - | unknown |
| Notes |  |  |  | |

## Known negative results
- Boss-name FNV1a variants were not found in boss dumps or the 5,007 MB full scan.
- 117 boss-specific hash-like candidates decoded only `infected-theater` (`+0xB238`, map slot).
- `+0x1530..+0x1548` is rolling encounter history, not boss identity.
- User-reported Theater boss was Stalker, but no runtime slot confirms it; do not infer.

## Verification
- [ ] Two-state validation minimum (live + score/results).
- [ ] Cross-boss disambiguation recorded.
- [ ] Repeat-run stability recorded.
- [ ] Hash/value recorded in this issue and `research/MODLOG.md`.
- [ ] Offline fixture test added before resolver use.
- [ ] Live smoke test passed.
