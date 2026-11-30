Mode hunt update (2026-11-30): new cross-dump validation rejected the strongest candidate so far.

- `compare_dina_modes.py` compared board/Hunted/Assault/Holdout dumps from the same Dina run. `+0xF230` initially looked mode-like: Hunted = 3, Assault = 1, Holdout = 2, and the earlier Ellie Holdout dump also = 2.
- `validate_f230_mode.py` then checked all 34 region dumps with user-reported state labels:
  - `+0xF230` = 1 on **every** planning-board and results-screen dump; Assault live dumps read 1, 2 and 3, Capture reads 2 and 4, Hunted reads 1 and 3. It tracks state/progress, not mode.
  - `+0xF238` varies the same way (also previously rejected as kills).
  - `+0x1530` is a per-encounter hash shared across different modes (`C75D8AF215327058` appears in Assault score, Hunted score and both Holdout dumps).
  - `+0x1978`, `+0x19D8`, `+0x19C8`, `+0x72B0` track progress/encounter index.
- **Conclusion:** still no active-mode slot. Do not reuse these offsets as mode evidence. Phase A stays open; mode remains omitted from presence.
- Scripts and dump table are archived in `research/tools/` and `research/MODLOG.md`.
