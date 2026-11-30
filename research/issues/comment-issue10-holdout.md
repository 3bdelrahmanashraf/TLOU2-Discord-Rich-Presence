First Holdout sample captured (2026-11-30, Ellie, State Street).

- Cue `state_street_holdout_live` -> `OK region=0` (`region_state_street_holdout_live.txt`).
- Map `+0xB238` = `362FD33B64553DB0` (State Street) — new map hash for #31.
- `+0x1540` = `7B4644DA446B65E1` — rolling history, not mode.
- No active-mode slot in the 0x10000 region: a controlled new-run diff between Capture and four Assault dumps found only score/map/history values.
- A full scan was running during the Gas Station -> State Street transition and is mixed-state; it cannot confirm Holdout identity.

More Holdout samples on a different map are still needed before any mode value can be considered confirmed.
