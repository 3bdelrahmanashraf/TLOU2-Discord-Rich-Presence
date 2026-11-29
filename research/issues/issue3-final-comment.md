## Full run complete — boss score + full-process scan (2026-11-29)

All six encounters captured through the boss. New artifacts:
`region_abby_boss_theater_score.txt`, `nr_abby_boss_theater_live.txt`
(105,350 hits over 5,007 MB; full scan finished `OK region=0 scan=0`),
plus the boss map dump from earlier. All in
[`research/dumps/`](https://github.com/3bdelrahmanashraf/TLOU2-Discord-Rich-Presence/tree/main/research/dumps).

### Boss report (user)

Theater / Boss / **Stalker**: completion 200, time 1:12 (72 s) for 100,
damage 0 for 100, accuracy 91, headshots 3 (15), difficulty 1.50x,
map +0.50x, total score 506, multiplier 2.00x, encounter total 1012
(506 × 2.00), grade S.

### Confirmed

- **Score array index 5**: `+0x7018` = 506 / 1012. Six-state validated:
  426/1065, 311/528, 368/607, 427/640, 454/681, 506/1012.
- **Component record idx5** `+0x2E88` = 72 seconds, damage `+0x2EC8` = 0.
  `0x408` stride holds across all six records.
- **Map slot `+0xB238`** = `infected-theater` at both boss live and boss
  score; it persists at the results screen.
- Progress at final screen: `+0x1978` = 4, `+0x19C8` high = 6, `+0x19D8` low = 5.

### Negative results (important)

- **Boss identity: NOT in memory.** Boss-name FNV1a variants (stalker, theater
  infestation, all six planned bosses) have no hits in any boss dump. 117
  boss-specific hash values brute-forced against 1,033,262 game strings
  decoded only `infected-theater` (the map). The scan has boss-related strings
  (`t2r-assault-theater-fight-boss-audio`, `no-return-boss-health`) but no
  identity hash. So `Fighting {Boss}` must be **omitted**, not inferred from
  the map, even though the user reports Stalker.
- `+0x1530`–`+0x1548` is a rolling encounter-history array, not a mode/boss
  slot (a previous Hunted hash reappeared at `+0x1548` during the boss).
- Active mode remains unresolved. Live kills were dropped from scope earlier.

### Next

Issue #3 capture phase is complete. Recommend moving to #4 (profile/spec)
using confirmed fields only: operator, hub, map, score/kills records, progress
indexes — with explicit omissions for mode and boss.
