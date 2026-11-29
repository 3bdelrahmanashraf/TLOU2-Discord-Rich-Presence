## Runtime note: Theater boss (2026-11-29)

The user completed the Theater boss and reported it as **Stalker**. The wiki name in this issue, "Theater Infestation", is a reference label, not a decoded runtime value.

The full six-encounter capture is now complete, including two boss dumps and a full-process scan (105,350 hits over 5,007 MB). No boss identity slot was found:

- Boss-name FNV1a variants (`stalker`, `theater-infestation`, all six planned bosses) have no hits in any boss dump.
- 117 boss-specific hash values were checked against 1,033,262 game strings; the only decoded value was the map hash `infected-theater` at `+0xB238`.
- Boss-related strings do exist (`no-return-boss-health`, `t2r-assault-theater-fight-boss-audio`), but they are static strings, not a live identity slot.
- The `+0x1530` to `+0x1548` cluster is a rolling encounter-history array, not a boss/mode slot.

Decision: `Fighting {Boss}` must be omitted until a runtime slot is validated. Do not infer the boss from the map, even though the user reported Stalker on this map.

Confirmed boss data from the runtime side: map `+0xB238` = `728547A3A517790D` (`infected-theater`) at both boss live and boss score; score array index 5 `+0x7018` = 506 / 1012; component record idx5 `+0x2E88` = 72 seconds. Evidence: [`research/MODLOG.md`](https://github.com/3bdelrahmanashraf/TLOU2-Discord-Rich-Presence/blob/main/research/MODLOG.md) and [#3](https://github.com/3bdelrahmanashraf/tlou2-discord-rich-presence/issues/3).
