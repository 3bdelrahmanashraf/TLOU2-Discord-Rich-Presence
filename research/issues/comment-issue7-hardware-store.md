New Assault sample added to the mode hunt (Hardware Store, Ellie, 2026-11-30).

- Cues: `hardware_store_assault_live` (start) and `hardware_store_assault_score` (results), both `OK region=0`.
- `+0xB238` = `C3AC1A5D82CFFD39` (Hardware Store) at both states; map slot is stable, mode slot still not found.
- `+0x1540` changed within the same encounter (`5C7AF24EDCDBEAC9` -> `B88EEA7C14A54041`), so it is rejected as an active-mode slot again.
- `+0x1978` went 0 -> 1 across the encounter, consistent with progress rather than mode.

No mode value is confirmed yet from this pair; Assault display remains omitted. Cross-map/cross-mode captures are still required per #39.
