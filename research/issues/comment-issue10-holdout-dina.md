Second Holdout sample captured (2026-11-30, State Street, Dina, cue `state_street_holdout_dina`, `OK region=0`).

- `+0xB238` = `362FD33B64553DB0` — identical to the earlier Ellie Holdout dump, so the State Street hash is stable across operators/runs.
- `+0x528` = supermarket, `+0x628` = streets, `+0x728` = state street: the recent-map history slots are confirmed again; only `+0xB238` is active.
- `+0x1978` = 2, `+0x19C8` high = 14, `+0x19D8` low = 2, `+0x1540` = `2E9B14849D434E35` (changed again).
- `+0xF230` = 2 in both Holdout dumps, but cross-dump validation rejected it as mode: it is 1 on every board/results dump and varies within Assault (1/2/3) and Capture (2/4). See #39.
- Still no validated mode slot; Holdout display stays omitted. Both samples are on State Street — a different-map Holdout sample remains useful if a candidate is found.
