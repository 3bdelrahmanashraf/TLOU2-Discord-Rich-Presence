Cross-map Assault sample added (2026-11-30, Hospital, Dina, cue `hospital_assault_dina`, `OK region=0`).

- `+0xB238` = `B54C5D3E3853F133` (Hospital, re-confirmed on Dina; hash decoded earlier as `hospital` variant).
- Same operator and run as the Streets/Assault dump, different map — useful for M3 (same mode, different map).
- `+0xF230` = 1 and `+0xF238` = 1 here and in Streets/Assault, but earlier Assault live dumps read 2 or 3, so those offsets remain rejected as a mode slot (#39).
- Progress: `+0x1978` = 3, `+0x19C8` high = 19, `+0x19D8` low = 2; `+0x1540` changed again.
- No active-mode slot yet; Assault text stays omitted until a value passes validation across all runs.
