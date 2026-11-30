Two more map hashes confirmed in the 2026-11-30 run (Ellie):

| Map | Hash (`+0xB238`) | Capture | Mode |
|---|---|---|---|
| Gas Station | `C1B4574FE7B02E1B` | `gas_station_capture_live` | Capture |
| State Street | `362FD33B64553DB0` | `state_street_holdout_live` | Holdout |

Both are stable with the operator/hub slots unchanged. Large-image keys `nr-gas-station` and `nr-state-street` are planned; Discord assets remain TODO.

**Disambiguation note:** the earlier `Streets` hash `29EF30DB2D305A17` (2026-11-29) is NOT the same as State Street `362FD33B64553DB0`. Both rows are kept separately until we confirm whether they are two different maps or a relabel.

Also: a full scan (`gas_station_capture_scan`, 75,393 hits) completed but spanned the Gas Station -> State Street transition, so it is mixed-state and excluded from mode evidence. The game crashed shortly after the State Street dump; no tool writes were involved.
