> **Plan update (2026-11-30):** `` is removed from the planned presence line. Normal encounters use `{location} · {mode}`; confirmed boss maps use `Fighting {Boss}`; planning board uses `No Return · planning board`. Score arrays/component records remain research evidence only.

## Summary
Track boss-map hashes and the derived `Fighting {Boss}` status. Each No Return boss is tied to a specific map/location. Once the map hash is confirmed via `+0xB238`, the boss name can be shown deterministically from a static mapâ†’boss table.

**This is a derived map lookup, not runtime boss-identity detection.** It is allowed only because the user confirmed the 1:1 boss-map mapping. If a map hash is unknown/unmapped, omit boss text.

## Planned boss status (derived from map)
- Line 1: `Playing as "{character}"`
- Line 2: `Fighting {Boss} Â· ` (omit score if unknown)
- Large image: boss/location map art key
- Large hover: location name
- Small image/hover: character

Non-boss encounters keep: `{location} Â· {mode} Â· `.

## Boss map tracking

| Boss display name | Location/map | Hash (`+0xB238`) | Decoded | Large-image key | Capture | Status |
|---|---|---|---|---|---|---|
| Bloater | Arcade | TBD | - | `nr-boss-arcade` | region start + score | TODO |
| Stalker | Theater / infected-theater | `728547A3A517790D` | `infected-theater` | `nr-boss-theater` | captured in run | MAP CONFIRMED; boss label confirmed by user |
| Rattler Captain | Resort Farm | TBD | - | `nr-boss-resort-farm` | region start + score | TODO |
| Bloater | Garage | TBD | - | `nr-boss-garage` | region start + score | TODO |
| Seraphite Elite | Stripmall | TBD | - | `nr-boss-stripmall` | region start + score | TODO |
| Rat King | Hospital Basement | TBD | - | `nr-boss-hospital-basement` | region start + score | TODO |

## Capture needed
For each missing boss map:
1. Enter the boss encounter.
2. Take a region dump at boss start and at boss score screen (2 s each).
3. Record `+0xB238` value, decoded name, dump labels, and screenshot/report.
4. Update this issue, #31, and the corresponding boss issue.

Optional but useful: full scan only if we ever revisit true runtime boss identity; not required for the derived map lookup.

## Validation rules
- Only use this mapping when `+0xB238` exactly matches a confirmed boss-map hash.
- If map is unknown, do not show `Fighting {Boss}`.
- Do not infer boss from mode, encounter order, or prior encounter.
- Keep the mapping table data-only and version/profile-aware.

## Related
#25 #26 #27 #28 #29 #30 #31 #39 #6