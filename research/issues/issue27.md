## Summary
Track No Return boss encounter **Resort Farm Rattler Captain**: boss-map hash for derived text, plus optional runtime identity research.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots, complete), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release), #31 (Levels checklist), #40 (boss map lookup).

## Boss data
| Field | Value |
|---|---|
| Boss display name | Rattler Captain |
| Location/map | Resort Farm |
| Internal key (planned) | `resort-farm-rattler-captain` |
| Planned asset key | `nr-boss-resort-farm` (TBD final naming) |
| Planned line 2 | `Fighting Rattler Captain` when map hash is confirmed; otherwise omit |
| Large image hover | Location name (current plan) |

## Confirmed evidence (2026-11-30)
- Cue `resort_farm_rattler_boss_live` -> `OK region=0` (`region_resort_farm_rattler_boss_live.txt`, 15:35:56).
- User ground truth: **Resort Farm / Rattler Captain boss**, Dina.
- `+0xB238` = `1A899F927CA630C0`, labelled `EXE:super-slaver`; exact FNV1a(`super-slaver`) match.
- This hash is distinct from the Resort encounter-area hash `F212577D0893DE4C` (Resort/Assault, same run).
- Tracking table: #40.

## Detection / data needed
- [x] Confirm boss-map hash (`+0xB238`) for the 1:1 map→boss lookup.
- [x] Confirm map hash is distinct from normal Resort encounter map.
- [ ] Optional research only: runtime boss identity/phase (not needed for display).
- [ ] Validate any future runtime value against the known 6-boss set.

## Discord assets / app status
| Asset | Key | Status | Notes |
|---|---|---|---|
| Large boss/location image | `nr-boss-resort-farm` | TODO | Upload/verify in Discord Developer App; fallback to `tlou2`. |

## Derived map lookup (user-confirmed, 2026-11-29)
Boss text may be rendered as `Fighting {Boss}` from a confirmed `+0xB238` map hash. This is a static 1:1 map→boss lookup, not runtime boss-identity detection. Unknown/unmapped hash => omit.

## Status formatting (planned)
- Line 1: `Playing as "{character}"`
- Line 2: `Fighting Rattler Captain`; normal encounters use `{location} · {mode}`
- Large image hover: location name; small hover: character
- Score and kills removed from the status line by user decision; score screens are not needed for this issue.

## Known negative results
- Boss-name FNV1a variants were not found in boss dumps or the 5,007 MB full scan.
- 117 boss-specific hash-like candidates decoded only `infected-theater` (`+0xB238`, map slot).
- `+0x1530..+0x1548` is rolling encounter history, not boss identity.
- No runtime slot has confirmed the Resort Farm boss identity; only the map hash is used for text.

## Verification
- [x] Map hash recorded in this issue, #31, #40 and `research/MODLOG.md`.
- [ ] Discord asset uploaded/verified.
- [ ] Live smoke test of `Fighting Rattler Captain` once assets are ready.
