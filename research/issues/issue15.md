## Summary
Track No Return playable character **Dina**: detection, skin/prefix mapping, status text, and Discord asset.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release).

## Character data
| Field | Value |
|---|---|
| Character | Dina |
| Canonical key | `dina` |
| Active skin hash (confirmed 2026-11-30) | `57E7AD8E62D36813` = FNV1a(`dina-player`) |
| Small image asset key (planned) | `dina` (reuse story portrait style where possible) |
| Small image hover | `Dina` |
| Line 1 | `Playing as "Dina"` |

## Confirmed evidence
- `cue new_run_identify mode=region -> OK region=0` (`region_new_run_identify.txt`, 2026-11-30 14:27:45).
- `+0x40` = `57E7AD8E62D36813`; exact FNV1a match `dina-player` in `akane_strings.txt` (`decode_new_operator.py`).
- Same dump: `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`, Ellie-aligned hub), `+0xB238` = 0 (planning board).
- The hash is distinct from Ellie `C7B0F9AD15CF8832` and Abby `550CDEBFE56C8265`.
- Dump also contains Ellie/Jesse hashes at history slots; only `+0x40` is the active operator.

## Detection / data needed
- [x] Confirm active skin FNV-1a hash(es) for Dina in fresh run snapshots.
- [x] Map skin-name prefix to `Dina` (do not hardcode a single skin hash as operator identity).
- [ ] Confirm planning-board/fresh-run behavior (operator cannot change on same board).
- [ ] Validate against known 12-operator set.

## Discord assets / app status
| Asset | Key | Status | Notes |
|---|---|---|---|
| Small operator portrait | `dina` | Done | Uploaded/verified in Discord Developer App (512x512 PNG). |

## Verification
- [x] Fresh-run snapshot evidence recorded.
- [ ] Prefix mapping test added.
- [ ] Live smoke test passed.
