## Summary
Track boss-map hashes and the derived `Fighting {Boss}` status. Each No Return boss is tied to a specific map/location. Once the map hash is confirmed via `+0xB238`, the boss name can be shown deterministically from a static map→boss table.

**This is a derived map lookup, not runtime boss-identity detection.** It is allowed only because the user confirmed the 1:1 boss-map mapping. If a map hash is unknown/unmapped, omit boss text.

## Planned boss status (derived from map)
- Line 1: `Playing as "{character}"`
- Line 2: `Fighting {Boss}` (score and kills removed by user decision)
- Large image: boss/location map art key
- Large hover: location name
- Small image/hover: character

Non-boss encounters keep: `{location} · {mode}`. Planning board uses `No Return · planning board`.

## Boss map tracking

| Boss display name | Location/map | Hash (`+0xB238`) | Decoded | Large-image key | Capture | Status |
|---|---|---|---|---|---|---|
| Bloater | Arcade | TBD | - | `nr-boss-arcade` | region start | TODO |
| Stalker | Theater / infected-theater | `728547A3A517790D` | `infected-theater` | `nr-boss-theater` | captured in run | MAP CONFIRMED; boss label confirmed by user |
| Rattler Captain | Resort Farm | `1A899F927CA630C0` | `super-slaver` | `nr-boss-resort-farm` | `region_resort_farm_rattler_boss_live` (2026-11-30, Dina) | MAP CONFIRMED; boss label confirmed by user |
| Bloater | Garage | TBD | - | `nr-boss-garage` | region start | TODO |
| Seraphite Elite | Stripmall | TBD | - | `nr-boss-stripmall` | region start | TODO |
| Rat King | Hospital Basement | TBD | - | `nr-boss-hospital-basement` | region start | TODO |

## Confirmed evidence
- **Resort Farm / Rattler Captain:** `+0xB238` = `1A899F927CA630C0` with label `EXE:super-slaver`; verified exactly as FNV1a(`super-slaver`). Dump `region_resort_farm_rattler_boss_live.txt`, 2026-11-30 15:35:56. Distinct from the Resort encounter-area map hash `F212577D0893DE4C`.
- **Theater / Stalker:** `+0xB238` = `728547A3A517790D` (`infected-theater`); boss label from user ground truth; runtime boss identity not found in region dumps or a 5,007 MB full scan.

Score screens are not needed for this lookup. A full scan is only relevant to the unresolved runtime-identity hunt, not to map-derived boss text.

## Capture needed
For each missing boss map:
1. Enter the boss encounter.
2. Take a region dump at boss start (2 s).
3. Record `+0xB238`, decoded name, dump label, and user-reported boss name.
4. Update this issue, #31, and the corresponding boss issue.

## Validation rules
- Only use this mapping when `+0xB238` exactly matches a confirmed boss-map hash.
- If map is unknown, do not show `Fighting {Boss}`.
- Do not infer boss from mode, encounter order, or prior encounter.
- Keep the mapping table data-only and version/profile-aware.

## Related
#25 #26 #27 #28 #29 #30 #31 #39 #6
