> **Plan update (2026-11-30):** `` is removed from the planned presence line. Normal encounters use `{location} · {mode}`; confirmed boss maps use `Fighting {Boss}`; planning board uses `No Return · planning board`. Score arrays/component records remain research evidence only.

## Summary
Track No Return **Capture** mode detection, validation, and hash/data capture for the planned `{location} Â· {mode} Â· ` status line.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2 (Universal plan), #3 (Current build snapshots, complete), #4 (Current build profile), #5 (Resolver implementation), #6 (Status/art/release).

## Mode data
| Field | Value |
|---|---|
| Mode | Capture |
| Internal key (planned) | `capture` |
| Objective | Unlock guarded safe before timer. Reaching unseen works. If timer expires, safe locks and all enemies must be killed. |
| Planned line 2 example | `jackson Â· capture Â· 1,240 pts` |
| Kills/progress text | **Removed from status line.** Kills remain research-only component-record evidence. |

## Detection / data needed
- [ ] Confirm live mode identifier (hash / enum / state value).
- [ ] Confirm mode can be distinguished at encounter start and at score screen.
- [ ] Confirm slot is not map/progress/history.
- [ ] Validate mode value against known mode set; no guessing.

## Status formatting (planned, updated 2026-11-29)
- Line 1: `Playing as "{character}"`
- Line 2: `{location} Â· {mode} Â· ` (omit unknown parts)
- Large image hover: `{location}`; small hover: `{character}`
- **Kills and score removed from status line** (no reliable live runtime value; component-record kills are research evidence only).
- Unknown fields are omitted; never guess or carry over from previous encounter.

## Capture phases (mode identity hunt)
Goal: find a runtime slot/value that identifies the active mode. A slot is **confirmed** only when it is constant for the same mode across different maps, different for different modes on the same map, and validated on at least two independent states.

| Phase | What to capture | Why | Status |
|---|---|---|---|
| M0 Baseline | Planning board / no active encounter | Exclude stale/idle values | TODO |
| M1 Mode start | Region dump at encounter start (2 s) | Capture initial mode state before score noise | TODO |
| M2 Mode score | Region dump at score screen (2 s) | Check persistence/transition | TODO |
| M3 Cross-map same mode | Same mode on a different map | Proves slot follows mode, not map | TODO |
| M4 Same-map different mode | Different mode on same map (if possible) | Strongest disambiguation | TODO |
| M5 Full scan (only if needed) | ~7 min scan when M1-M4 isolate candidates | Resolve hash/enum outside 0x10000 region | TODO |

## Hash / data tracking
| Field | Expected / candidate | Value/hash | Source dump | State |
|---|---|---|---|---|
| Active mode slot | unknown | - | - | unknown |
| Mode value/hash | `capture` | - | - | unknown |
| Mode display string | `Capture` | - | - | unknown |
| Run-active / planning-board flag | unknown | - | - | unknown |
| Notes |  |  |  | |

## Known negative results (do not reuse as mode)
- `+0x1978` tracks encounter progress, not mode.
- `+0x1540` is rolling encounter history/random per encounter, not mode.
- `+0x538..+0xB38` 12/13-slot track is static pool labels (`t2r-assault`, `t2r-survival`), not active mode.
- FNV1a of mode-name strings did not appear as a live active-mode slot in existing dumps.

## Verification
- [ ] Two-state validation minimum.
- [ ] Cross-map / cross-mode disambiguation recorded.
- [ ] Hash/value recorded in this issue and `research/MODLOG.md`.
- [ ] Offline fixture test added before resolver use.
- [ ] Live smoke test passed.
