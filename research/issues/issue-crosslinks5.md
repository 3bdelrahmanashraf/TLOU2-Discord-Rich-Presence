Final capture update (2026-11-29): all six No Return encounters are complete and archived, including the boss score screen and the full 5,007 MB process scan.

Confirmed: map location `+0xB238` (six maps), operator `+0x40`, score array `+0x6ED8` stride `0x40` (six states through `+0x7018` = 506 / 1012), component records stride `0x408` (idx5 = 72 s), and progress indexes. Live in-combat kills remain out of scope by user decision.

Negative results: active mode and boss identity are still not present in any validated memory slot, so both must be omitted instead of inferred from the map. The user reported the Theater boss as Stalker, but no runtime identity hash was found.

Full evidence: [`research/MODLOG.md`](https://github.com/3bdelrahmanashraf/TLOU2-Discord-Rich-Presence/blob/main/research/MODLOG.md) and [#3](https://github.com/3bdelrahmanashraf/tlou2-discord-rich-presence/issues/3). Next step is the current-build profile/spec (#4) using confirmed fields only, once #3 is accepted.
