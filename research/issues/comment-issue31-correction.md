Correction (2026-11-30): the earlier `recent-map history` / `map-history slots` wording was wrong.

- The user challenged the TV Station claim: they did not play TV Station. Verified that `894DC97508E0F34A` (`tv-station`) has **never** appeared in the active `+0xB238` slot in any of our dumps.
- `+0x528`, `+0x628`, ... `+0xB28` (0x100 stride) hold a persistent set of map IDs whose meaning is unknown. `tv-station` appears in every inspected run at a *different* offset (`+0x828` Abby, `+0xB28` Ellie, `+0x928` Dina, `+0x628` Jesse), and the array contains maps not played in those runs. It is a map-ID pool, not recent-play history.
- Only `+0xB238` identifies the active map. TV Station stays **unconfirmed** and its Data ID stays TODO.
- The Streets vs State Street distinction is unaffected: it rests on two different `+0xB238` values with different user-reported map names, not on array slots.
- This supersedes the `recent-map history` phrasing in the earlier #31 comments. `MODLOG.md` and the checklist body are corrected.
