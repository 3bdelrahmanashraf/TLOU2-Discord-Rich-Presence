## Summary
Track No Return playable character **Jesse**: detection, skin/prefix mapping, status text, and Discord asset.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release).

## Character data
| Field | Value |
|---|---|
| Character | Jesse |
| Canonical key | `jesse` |
| Active skin hash (confirmed 2026-11-30) | `40374FCFF5721B81` = FNV1a(`jesse-player`) |
| Small image asset key (planned) | `jesse` (reuse story portrait style where possible) |
| Small image hover | `Jesse` |
| Line 1 | `Playing as "Jesse"` |

## Confirmed evidence
- `cue jesse_gas_station_assault_live mode=region -> OK region=0` (`region_jesse_gas_station_assault_live.txt`, 2026-11-30 16:07:43).
- `+0x40` = `40374FCFF5721B81`; exact FNV1a match `jesse-player` in `akane_strings.txt` (`decode_jesse_operator.py`).
- Same dump: `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`), `+0xB238` = `C1B4574FE7B02E1B` (Gas Station, Assault).
- Distinct from Ellie `C7B0F9AD15CF8832`, Abby `550CDEBFE56C8265`, Dina `57E7AD8E62D36813`.
- The `{character}-player` prefix rule now covers four operators; do not hardcode a single skin hash as operator identity.

## Detection / data needed
- [x] Confirm active skin FNV-1a hash(es) for Jesse in a live dump.
- [x] Map skin-name prefix to `Jesse` (do not hardcode a single skin hash as operator identity).
- [ ] Confirm planning-board/fresh-run behavior (operator cannot change on same board).
- [ ] Validate against known 12-operator set.

## Discord assets / app status
| Asset | Key | Status | Notes |
|---|---|---|---|
| Small operator portrait | `jesse` | Done | Uploaded/verified in Discord Developer App (512x512 PNG). |

## Verification
- [x] Live snapshot evidence recorded.
- [ ] Prefix mapping test added.
- [ ] Live smoke test passed.
