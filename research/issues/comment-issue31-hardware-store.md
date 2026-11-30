Hardware Store map hash confirmed (new run, 2026-11-30, Ellie/Assault).

- `+0xB238` = `C3AC1A5D82CFFD39`, labelled `EXE:hardware`, at both encounter start and score screen.
- Cues: `hardware_store_assault_live` and `hardware_store_assault_score` -> both `OK region=0`.
- Large-image key planned: `nr-hardware-store`; Discord asset still TODO.
- Row and runtime-map table updated in the issue body; dumps/logs archived in `research/`.

Score state cross-check: `+0x6ED8` = 400.0 / `+0x6EE0` = 720.0, matching the reported 400 score, 1.80x multiplier, 720 encounter total, rank A. This extends the confirmed score array to seven entries (`+0x7058`).
