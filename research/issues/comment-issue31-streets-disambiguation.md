Streets map hash re-confirmed and disambiguated from State Street (2026-11-30, Dina, Assault).

- Cue `streets_assault_live` -> `OK region=0` (`region_streets_assault_live.txt`, 14:44:24).
- `+0xB238` = `29EF30DB2D305A17` — the earlier Streets hash, now confirmed on a second operator/run.
- **Streets and State Street are distinct maps.** In the same dump `+0x628` = `29EF30DB2D305A17` (Streets) and `+0x728` = `362FD33B64553DB0` (State Street, previous map). Together with the earlier `+0x528` = Hardware Store observation, `+0x528`/`+0x628`/`+0x728` are recent-map history slots; only `+0xB238` is the active map.
- Operator `+0x40` = `57E7AD8E62D36813` (`dina-player`); hub `+0x58` = `t2r-theater-hub`.
- Large-image key `nr-streets` planned; Discord asset TODO.
- `+0x1540` changed again (`E4704B1DCEF1FDEC`) — rolling history, not a mode slot.

Issue body updated: removed stale score/boss wording, removed duplicate State Street row, and recorded the map-history rule.
