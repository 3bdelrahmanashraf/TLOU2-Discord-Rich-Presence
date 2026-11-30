Same-map Assault contrast added (2026-11-30, Gas Station, Jesse, cue `jesse_gas_station_assault_live`, `OK region=0`).

- `+0xB238` = `C1B4574FE7B02E1B` — same map as the earlier Gas Station/Capture dump (Ellie), different mode and operator.
- `+0xF230` = 2 / `+0xF238` = 1 here; the Capture dump read 4 / 2. But earlier Assault dumps read 1/1, 3/2 and 2/3, so these offsets remain rejected as mode slots (#39).
- Progress: `+0x1978` = 0, `+0x19C8` high = 1, `+0x19D8` low = 0; `+0x1540` = `8AFC05E9A3173B08`.
- Assault still has no validated runtime mode value; display stays omitted.
