Second Capture sample added (2026-11-30, Ellie, Gas Station).

- Cue `gas_station_capture_live` -> `OK region=0`.
- Map `+0xB238` = `C1B4574FE7B02E1B` (Gas Station).
- Controlled diff against four new-run Assault dumps (same character/hub/run) found no mode slot in the 0x10000 region; only score sentinels differed at qword level.
- Candidate `+0x96B8` was rejected: it matched the old Abby run, not mode (new-run Capture = 0, same as new-run Assault).
- Full scan at Gas Station was started but the player transitioned to State Street during it, so it is mixed-state and not usable as Capture evidence.

Capture remains unvalidated as a runtime mode value.
