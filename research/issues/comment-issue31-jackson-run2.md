Jackson re-confirmed in a second independent run (2026-11-30, Assault, Ellie).

- Cue `jackson_assault_run2_live` -> `OK region=0`.
- `+0xB238` = `EBF58F494A7501A6` (`jackson`) again; large-image mapping `nr-jackson` is stable across runs.
- Important resolver correction: the score array at `+0x6ED8` is a **completed-encounter history**. It still showed the previous Hardware Store result (400/720) while this Jackson encounter was live; the next slot `+0x7058` was 0. Do not present `+0x6ED8` as the current score without a validated active-index rule.

Dumps/logs archived in `research/`.
