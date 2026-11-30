# MODLOG — TLOU2 No Return memory RE

Keep all findings here. Never publish this file.

## Environment
- Game: `G:\The Last of Us - Part II Remastered\tlou-ii.exe` (Steam-emulated build, no EAC/BattlEye)
- Process name: `tlou-ii.exe`
- Python scanner: `G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\memscan.py` (read-only, ctypes ReadProcessMemory)
- Cheat Engine installed at `C:\Program Files\Cheat Engine` (fallback)

## Confirmed from save metadata (passive capture 2026-11-21 22:47–23:12)
- No Return slot: `SAVEFILER0A` (subtitle `CURRENT AUTOSAVE`)
- `params.json` detail: `NO CHAPTER NAMES\n<playtime>\nChallenge MODERATE\nCollectibles 0\nSpeedrun WHOLE GAME\n\n[HEX]`
- Trailing 12-byte struct decoded:
  - byte 0: `02` fixed
  - byte 1: `2E` (46) — No Return chapter sentinel (story saves: chapter id)
  - byte 2: `FF` — subchapter sentinel (story saves: subchapter id)
  - byte 3: `03` fixed
  - bytes 4-5: `00 80` — mode flag (story saves: `00 00`)
  - bytes 6-7: u16 collectibles
  - bytes 8-9: `00 00` unused
  - bytes 10-11: u16 playtime seconds (verified: 0x0474=1140s=19:00 ✓)
- `nr.bin` = `20197:0:0` unchanged all run; `ICN-ID` = `D0-15-CC-83` unchanged
- `USR-DATA` encrypted (no ASCII/UTF-16 strings, no compression headers)
- **Not exposed in metadata**: operator, encounter/location, act, score, kills, gamble/mods

## Wiki reference (https://thelastofus.fandom.com/wiki/No_Return)
- 12 operators: Ellie, Abby, Joel, Tommy, Dina, Lev, Manny, Mel, Jesse, Yara, Marlene, Bill
- 24 encounter areas: Brewery, Forest, Gas Station, Gondola Station, Hospital, Houses, Jackson,
  Logging Camp, Motel Lobby, Nest, Office 1F, Office 2F, Overlook, Overpass, Resort, Restaurant,
  School, Shipping Yard, State Street, Subway Station, Supermarket, Streets, TV Station
- 6 bosses: Arcade (Bloater), Theater (Infestation), Resort Farm (Rattler Captain),
  Garage (Bloater), Stripmall (Seraphite Elite), Hospital Basement (Rat King)
- 4 encounter types: Assault, Hunted, Capture, Holdout

## Memory access environment
- `tlou-ii.exe` has `RUNASADMIN` in `HKCU\Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers`
  -> runs elevated. Agent shell is medium integrity, so `OpenProcess(PROCESS_VM_READ)` fails with error 5.
- Agent shell is non-interactive: `Start-Process -Verb RunAs` cannot show UAC, and `schtasks /rl HIGHEST`
  is access-denied. Workaround: user runs `run_discover.bat` via right-click -> Run as administrator.
- `TLOU2DiscordRPC.asi` calls `CreateProcessW` from inside the elevated game, so the spawned
  `pythonw.exe` helper inherits elevation. **Final mod can read memory from its existing Python helper
  without any UAC change.** Important for the shipping design.
- Orphaned helper after a game crash holds the app mutex and blocks new helpers until killed.

## New finding from new-run save (2026-11-21 23:20)
- On starting a fresh No Return run the difficulty changed to GROUNDED, and the struct became
  `[06 2E FF 03 00 80 00 00 00 00 00 0A]`.
- Therefore byte 0 of the 12-byte struct = difficulty id (`02`=MODERATE, `06`=GROUNDED),
  matching the same encoding in story saves (`00`=VERY LIGHT, `01`=LIGHT, `02`=MODERATE, `06`=GROUNDED).

## Tools
- `memscan.py` — read-only scanner (ctypes). Bug fixed: `VirtualQueryEx.argtypes` must use the real
  `MBI` class, not the string `"MBI"`, otherwise native crash. Region enumeration verified locally
  (273 readable regions on a test process).
- `discover.py` — comprehensive dump: struct hits + context, operator/area/boss string scans.
- `run_discover.bat` — user runs elevated to produce `discover_out.txt`.

## Memory RE log

### NR_Probe2 results (2026-11-22 19:49)
- `MenuPTR` anchor is reliable across runs: instruction `00007FF60A1F9310`,
  `[MenuPTR]` -> menu root `00007FF60C0209C0`.
- Menu root children: `+78` = "Quick Menu", `+80` = "Dev Menu", `+88` = "Favorites Menu".
  These are UI objects only. The dev-menu CT writes a visibility byte at `[[MenuPTR]+80]+C0`;
  the whole community table is just 3 menu toggles — it exposes NO character/encounter values.
- **AOBScan for `2E FF 03 00 80` and the full 12-byte save struct returned 0 hits.**
  Conclusion: the `[06 2E FF 03 00 80 00 00 00 00 00 0B]` block is a *save-file serialization*
  assembled when `params.json` is written, not a contiguous live structure in process memory.
  Scanning for those raw bytes is a dead end.
- `AOBScan` works in this CE version; `AOBScanModule` does not (nil global). Always use `AOBScan`.

### Save folder audit (2026-11-22 19:41)
- `savedata` contains only `params.json`, encrypted `USR-DATA`, `ICN-ID` and backups.
- Plaintext strings in `USR-DATA` = the same fields already in `params.json` + `48.png`.
  No operator, encounter, boss, score or level name anywhere on disk.
- Confirms: operator + encounter must come from process memory.

### State caveat
- User is at the No Return planning board with Ellie selected, NOT in an encounter.
  No live encounter state exists yet. The board's *selection* is what we need to diff, which
  is actually easier — no encounter start required.

### Akane 1.7 mod-menu inspection (2026-11-22, read-only, files NOT copied into game)
- Folder: `D:\RE Mods\Akane 710 1.7 2026-10-23T14-53Z 5bW5s4TJc\Akane 1.7`
  (Akane.asi 1,844,736 B; Akane.Loader.asi; AkaneCore.dll; winmm.dll; README.txt).
- README 1.7 (23/10/26): "Model Changer now works in No Return runs". So the binary must
  read the live current character/operator. This is the first concrete proof it is doable.
- Recovered the **complete in-game character model-ID table** from Akane.asi strings
  (offset ~0x0FA0B4..0x0FDF00 in the ASCII dump). Exact model IDs:
  `abby, ellie, joel, dina, tommy, lev, mel, owen, yara, jesse, manny, maria,
  marlene, jerry, isaac, jordan, leah, nick, seth, gustavo, ellie-14, ellie-16, abby-young`.
  Many outfit variants per character (e.g. `abby-tracking`, `ellie-seattle`, `joel-t1-hero`).
- No Return ("rogue"/"survival") evidence in binary:
  `t2r-rogue-encounters-const`, `RogueSwapLook`, `SwapPlayerModel`,
  `[rogue] player respawned as '%s'`, `[survival] run started on %s, %s, %s`,
  `[survival] fight as %s`, `[survival] no model for %s`,
  `backpack-rogue-ellie-base`, `SEC:No Return`, `t2r-hub-character`,
  and all `t2r-*-survival / -assault / -defense / -siege` level names.
- **Key RE finding:** disassembly of Akane.asi shows FNV-1a 64-bit hashing
  (offset basis `0xCBF29CE484222325`, prime `0x100000001B3`) of symbol-name strings,
  then a call into a game-exported resolver at `[gameBase + 0x1357770]` to turn the
  hash into a memory pointer. i.e. the game/SDK uses Naughty-Dog StringIds.
  Therefore the live current operator/encounter is very likely stored as an **8-byte
  FNV-1a StringId**, not as a plaintext string. This gives a much cleaner scan target
  than the earlier string/pointer diffing.
- Built `discover_fnv.py` + `run_fnv.bat`: numpy single-pass scan of writable memory for
  FNV-1a hashes of all operator model IDs, display names, `t2r-*` levels and area names.
  Syntax-checked (numpy 2.4.6). Not yet run (needs elevation).
- Disassembly tooling: installed `capstone` 5.0.7 + `pefile` into isolated
  `re-venv` under the temp diag folder (nothing in the game). Helper scripts:
  `find_xrefs.py`, `raw_xref.py`, `disasm_around.py`, `hash_match.py`, `model_hashes.py`.

## Static telemetry RE (2026-11-22 21:30-22:10)
No Return telemetry field writes are a tight cluster in `.text` around
`0x14039e200`-`0x1403a0900`. Found by xref-scanning the ASCII field-name
strings in `.rdata` around file offset `0x2b24208`-`0x2b247b8` with
`find_telemetry_xrefs.py` + `disasm_range.py`. Tools live in this folder.

- `.pdata` function boundaries (PE exception table, need `fast_load=False`):
  - kills emitter `0x1403a06f0`-`0x1403a08bc` (size `0x1cc`)
  - score emitter `0x14039f4bb`-`0x14039f635` (size `0x17a`)
  - level emitter `0x14039edd0`-`0x14039efb2` (size `0x1e2`)
- Kills emitter (entry `rcx`=source state, `rdx`=telemetry builder):
  - `call 0x14126cc80(9)` allocates a 9-int stats buffer
  - `rdx = [source+0x50]`, `call 0x14033c320` resolves a per-source stats entry
    (`0x14033c320` searches a table at `[container+0x14380]` with stride `0x50`)
  - writes `kills` <- `dword [stats+8]`, `fired` <- `+0x10`,
    `hit` <- `+0x1c`, `headshot` <- `+0x20`
  - 0 direct callers: registered in a function-pointer table; kills emitter
    pointer at file offset `0x2b25ef8` (RVA `0x2b274f8`). No xrefs found to
    that VA (dispatch via computed base), so this path needs runtime confirmation.
- Score emitter:
  - element index `r12`; container stride `0x408`
  - `performance`/`bonus` sub-blocks at container +`0x1a08` / +`0x3640`
  - `multiplier` at +`0x5278`; nested count at +`0x5678`, stride `0x40`
  - `encounter_score` (float) at +`0x6edc`, `total_score` (float) +`0x6ed8`,
    `encounter_grade` (int) +`0x6ec8`
  - global base VA `0x14415aa30` (RVA `0x415aa30`, `.data` +`0xc21a30`)
    from three `lea rip` instructions in the function.
- Level emitter: `level_id` <- `qword [qword [source+0x50]]`; also passes six
  `movabs` constants through a virtual call `[rax+0x28]`:
  `0x7772876571845ebb`, `0xd3deba2c41dadb2`, `0xcb5cd7669b7203d`,
  `0x43fbc3741068ce62`, `0x467f35a74c6e4a70`, `0x766634e967eb2328`.
  Two more at `0x1403a2e4a`: `0xc50c831e7d7755ed`, `0xda00f2403e1feed5`.
  `match_fnv_consts.py` hashed ~3.5M variants (FNV-1a/FNV-1, ASCII/UTF-16,
  +/-NUL, all strings in the exe + generated name variants) with NO match ->
  these are StringIds of names stored only in the game data archives, not
  plaintext in the exe.
- Telemetry field names present in exe: `game_id`, `level_id`, `challenge_id`,
  `end_reason`, `previous_run_id`, `duration_secs`, `kills`, `encounter_score`,
  `total_score`, `encounter_grade`, `time_since_encounterstart`,
  `time_since_runstart`, `character_track`, `character_skin_id`, `modes`,
  `factions`, `bosses`, `mods_enabled`.
- Game archives: `build\pc\main\world-rogue.psarc` (4.75 GB) is the No Return
  world; `bin.psarc` 77 MB; `common.psarc` 4.99 GB; `core.psarc` 2.78 GB.
  `paks.txt` lists asset names incl. `t2r-*-survival/-assault/-defense/-siege`,
  `*-player-rogue-ui`, `t2r-rogue-modifiers`. No PSARC extractor installed.
- **Decision:** static analysis has given the schema but live addresses still
  need runtime confirmation. The final mod is injected into the game so it can
  read these directly once offsets are confirmed; the elevated scanner is only
  a discovery tool.

## IMPORTANT constraint (user, 2026-11-22)
- The live operator CANNOT be changed on the No Return board; a **new run must
  be started** to change character. Do not plan any A/B scan that assumes you
  can swap Ellie->Abby on the same board. Each operator comparison requires a
  separate fresh run.

## Correction to earlier note
- `run_fnv.bat` / `nr_scan.py` use the SYSTEM `python` (Python 3.11 at
  `C:\Users\3bdelrahman\AppData\Local\Programs\Python\Python311\python.exe`),
  which DOES have numpy 2.4.6. The `re-venv` python has pefile/capstone but
  NO numpy and must not be used for the scanners. (Earlier claim it would
  fail was wrong.)

## Next
- Differential scan must compare two FRESH RUN STARTS (before any encounter):
  one run as Ellie, exit, new run as Abby. Scan each immediately at run start.
- Then repeat inside Hunted/Assault/Capture/Holdout and boss states for score/kills.

## 2026-11-22 late: script-native registry decoded (big breakthrough)
- Abby fresh-run dump (`global_abby.txt`) decoded: `+0x40 = 0x550CDEBFE56C8265`
  = FNV1a(`abby-holster`) via `brute_hash.py`. So `+0x40` is the **active skin id**,
  not a plain operator field. Ellie's value is `ellie` (default skin). Operator
  can still be derived from the skin-name prefix, but do NOT hardcode the exact
  hash: skins vary. `+0x1D8` stayed `ellie` in both dumps (run/menu history noise).
- `diff_global.py`: only 15 offsets differ between Ellie/Abby runs. Most are the
  map/encounter roster (`dina`, `jesse`, `yara`, `manny`, `lev`, `t2r-assault`,
  `t2r-survival`, `time-limit`, `hardware`) — encounter generation noise, not
  stable state.
- The 0x10000 region at `module_base + 0x415aa30` is the **script-native registry**:
  entries at 0x18-byte stride with layout `{func_ptr, name_hash, next}`.
  Confirmed by hashes like `rogue-get-player-character`, `rogue-get-overall-mode`,
  `rogue-get-run-active`, `rogue-get-all-score-data`, `track-rogue-encounter-score`
  at +0xC000..+0xD000, and by the register routine at `0x141352100`:
  `mov rax,[rdx]; mov [rcx],rax; mov [rcx+8],r8; mov [rcx+0x10],global`
  with registry list head at VA `0x14823f600`, counter at `0x14823f608`.
- `recover_thunks.py`: 248 tiny registration thunks at `0x140185ba0`-`0x140187fxx`.
  Each does `lea rax,[rip+...]` (runtime .data slot), `movabs r8,<name hash>`,
  `lea rcx,[rip+...]` (registry entry), `call 0x141352100`.
  Key script natives (name hash lives at registry entry+8):
    - `rogue-get-player-character`      entry `0x1441677a8` hash `0x1352EF2B4731BAB8`
    - `rogue-get-player-character-look` entry `0x144167648`
    - `rogue-get-overall-mode`          entry `0x144166d18`
    - `rogue-get-run-active`            entry `0x144166c70`
    - `rogue-get-all-score-data`        entry `0x144166e80`
    - `rogue-get-most-recent-character` entry `0x1441670c8`
    - `rogue-get-run-structure`         entry `0x144166d70`
    - `rogue-player-in-encounter?`      entry `0x1441675f0`
  Function pointers are stored in runtime-initialised `.data` slots, so they
  cannot be read statically. `dump_slots.py` / `dump_slots.bat` now resolve them
  live and dump every `.text` pointer adjacent to each hash in the registry.
- `nr_ellie.txt` also pins live hash addresses for script names and No Return HUD
  names (`no-return-encounter-info`, `no-return-count-down`, `no-return-header`,
  `get-no-return-*`), plus `t2r-assault`/`t2r-survival` in `.data`.
- Next: run `dump_slots.bat` elevated, then disassemble the recovered getters to
  find the true roots/offsets for operator, mode, location, kills and score.
- Tooling note: PowerShell `python -c @'...'@` mangles embedded double quotes.
  Always save a `.py` file and run it instead.

## 2026-11-22: slots_live.txt results
- Every thunk slot resolves to the SAME generic script-VM trampoline
  `0x7ff60b136270` (RVA `0x2e36270`) — individual getters are dispatched by
  name hash inside the VM, so static getter disasm via those slots is a dead end.
- But raw `+0xC1D8..+0xC278` shows per-hash code pointers around each registry
  hash (e.g. `rogue-set-custom-run-type` hash at +0xC1F0 with code ptrs at
  +0xC1E0/+0xC1E8/+0xC1F8/+0xC200, stride 0x18). Need the full region raw to
  extract the same for the getters we care about -> `dump_region.py/.bat`.
- `disasm_score_global.py` confirmed the RVA `0x415aa30` global is a large static
  score array: element stride `0x408`, sub-blocks `+0x1a08`, `+0x3640`, `+0x5278`,
  nested stride `0x40`; `encounter_score` float `+0x6edc`, `total_score` float
  `+0x6ed8`, `encounter_grade` int `+0x6ec8`, all reachable inside our 0x10000
  region. So a full raw dump gives us the score fields directly.
- The 7 unknown hashes at state-struct offsets +0x50..+0x78 and +0xF8 did NOT
  match ~11.5M FNV variants from pak/actor name lists (`brute_state.py`).
- `dump_region.bat` now asks for a snapshot label; run it in different No Return
  states (fresh run, encounter start, after N kills, different modes) and diff
  `region_<label>.txt` to locate mode/location/kills without full VM reversing.

## 2026-11-22: workspace relocated to G: (user request)
- User has no space left on C: and asked that ALL work live in the Discord mod
  folder. Both workspaces were copied to G: and the C: originals deleted:
  - diagnostics: `G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag`
  - GitHub clone: `G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-gh-repo`
    (git intact, `main` still at `3d8966b`)
- All hardcoded `C:\...\opencode\tlou2-diag` path strings in scripts/docs were
  rewritten to the new G: path. `dump_*.bat` / `run_*.bat` use `%~dp0`, so they
  run from the new folder without changes.
- Verified after move: `recover_thunks.py` (system Python) and
  `re-venv\Scripts\python.exe` (capstone/pefile) both still work.
- No new software installed on C:; the `.bat` files still invoke the *existing*
  system Python at `C:\Users\3bdelrahman\AppData\Local\Programs\Python\Python311\python.exe`.

## 2026-11-29: issue #3 capture setup (user plays, agent captures)
- Passive `nr_capture.py` is running (save `params.json` + `USR-DATA` atime only);
  log marker `=== capture started ===` written to `nr_capture.log`.
- Without elevation `OpenProcess` only grants `PROCESS_QUERY_LIMITED_INFORMATION`;
  `ReadProcessMemory` and `EnumProcessModulesEx` fail (error 5). `procinfo`
  listing regions is NOT proof memory can be read - always test an actual read.
- One elevated, cue-driven worker is used so UAC is approved once:
  `elevated_dump_worker.py` watches `cues\*.cue` (`region`, `scan`, `both`),
  writes `dump_<label>.log` / `nr_scan_<label>.log`, `cue_<label>.status`, and
  moves cues to `cues_done\`. Stop with `cues\stop.cue`.
- `py -3` has NO numpy; `dump_region.py` / `nr_scan.py` MUST use the system
  Python `C:\Users\3bdelrahman\AppData\Local\Programs\Python\Python311\python.exe`
  (numpy 2.4.6). The elevated worker uses that interpreter explicitly.
- Smoke dump `region_smoke_menu.txt` succeeded at game PID 3928, module base
  `0x7ff7bb5a0000` (ASLR, not `0x140000000`), region `base+0x415aa30`. At the
  menu `+0x40` already labels `EXE:ellie`, so that slot is default skin state
  and must not be read as an operator picker without fresh-run comparison.
- Next: capture `ellie_start` and `abby_start` as two FRESH run starts before
  any encounter, then mode/boss states. Diff before promoting any slot.

## 2026-11-29: fresh-run diff (ellie_start vs abby_start)
- Files: `region_ellie_start.txt`, `region_abby_start.txt` (both ~0.8 MB),
  `nr_ellie_start.txt` (1.45 MB full labelled scan, 417,215 targets,
  4,180 MB writable, ~7 min). Region dumps take ~2 s; use them for state series.
- CONFIRMED operator: `+0x40`. Ellie `C7B0F9AD15CF8832` = FNV1a(`ellie`);
  Abby `550CDEBFE56C8265` = FNV1a(`abby-holster`). Two-state validated. Derive
  operator from the skin-name prefix; never hardcode one exact hash.
- CONFIRMED hub/location: `+0x58`. Ellie `8B579F47592E5421` =
  FNV1a(`t2r-theater-hub`); Abby `453772ACDC7E118F` = FNV1a(`t2r-aquarium-hub`).
  Two-state validated and decoded. Strong candidate for the `{location}` field.
- PROBABLE encounter-mode slots: `+0x638`, `+0x6B8`, `+0x738`. Ellie has
  `9C762D7360CD85FD` = FNV1a(`t2r-siege`) in all three; Abby has
  `EBCE53DE89C1EBE5` = FNV1a(`t2r-assault`) at `+0x638` and
  `C71AF6B131B27D98` = FNV1a(`t2r-survival`) at `+0x6B8`/`+0x738`. Validate
  inside live encounters before calling any of these confirmed live mode.
- REJECT as operator (constant across both fresh runs despite different
  operators): `+0x1B8` = `abby-holster`, `+0x1D8` = `ellie`,
  `+0x1F8` = `ellie-astro`. These are stale/default slots.
- UNKNOWN / session-specific, not promoted: `+0x38`, `+0x480` (49 vs 100),
  `+0x520`, `+0x528`, `+0x560`, `+0x568`, `+0x5A8`, `+0x5C8` (`yara`),
  `+0x68`, `+0x70`, `+0x78`. Some may be kills/score/session ids; need
  encounter-state and after-kill snapshots.
- Passive-capture caution: at Abby run start the autosave briefly showed
  `NEW MANUAL SAVE` with struct `[000000010000000000000000]` (mode flag
  `00 00` = Story). Mode flips can be transient; guard transitions in resolver.
- Decoders used: `decode_diff_hashes.py`, `find_hash_string.py` (read-only).
- Next: start the encounter from Abby's current planning screen, capture at
  encounter start before kills (`abby_encounter_start`), then after N kills
  (`abby_after_kills`), then repeat for Ellie and for each requested mode/boss.

## 2026-11-29: Abby encounter / kill captures
- Snapshots: `region_abby_encounter_ready.txt`, `region_abby_encounter_live.txt`,
  `region_abby_wave1_3kills.txt`, `region_abby_6kills_wave2.txt`.
- `+0x40` (`abby-holster`) and `+0x58` (`t2r-aquarium-hub`) stayed stable from
  planning screen through live combat. Operator/hub confirmed live.
- Encounter track is 12 mode slots `+0x538` to `+0xB38`, stride `0x80`. In all
  four captures: `t2r-assault` at `+0x538`/`+0x5B8`/`+0xAB8`/`+0xB38`,
  `t2r-survival` and `t2r-siege` in the rest. User reported Assault, so the
  track content is plausible, but no active-slot pointer was found yet - do
  NOT promote one slot as "current mode" without a mode-change diff.
- REJECT `+0xF238` as kill counter: packed low dword went `1 -> 3 -> 2` while
  user kills went `0 -> 3 -> 6`. It is wave/enemy state, not cumulative kills.
- No qword or low dword in this region equals 6 at 6 kills; a cumulative kill
  field was not located here. May live in another region or be derived.
- PROBABLE score, needs display correlation before confirming: doubles at
  `+0x4A8` = 207.288 -> 378.045 -> 541.271 and `+0x4B0` = 122.595 ->
  176.034 -> 228.6 across the same three states. Fixed-point slots `+0xF240`,
  `+0xFA48`, `+0xFA60` also increase; units unknown.
- PROBABLE wave counters: packed high dwords at `+0x1998` (0/1/2), `+0x8ED8`
  (0/1/2) track wave clears.
- Next: capture end of this encounter with the user's reported final score and
  kills, then cover Hunted/Capture/Holdout/boss modes.

## 2026-11-29: Abby score screen correlation
- User-reported display at `region_abby_score_screen.txt`: melee kills 7,
  total score 426, total multiplier 2.50x, encounter total 1065, total kills 9.
- CONFIRMED (display-correlated): `+0x6ED8` packs two f32 values -
  high dword `0x43D50000` = 426.0 (total score), low dword `0x44852000` =
  1065.0 (encounter total). Both exact matches. Slack in `dump_global.py` was
  right about `+0x6ed8`; this is the score slot. Validate on a second encounter
  before treating as universally live.
- PROBABLE: `+0x3698` low dword = 7 at score screen, 0 in all earlier states,
  matches reported melee kills 7. Needs a second melee-kill value.
- REJECT as kill counter: `+0x1968` low dword = 9 from encounter start through
  score screen (total enemies/roster, not kills). `+0x1998` high dword goes
  0/1/2/2/3 across waves - wave counter, not kills.
- Cumulative kills still NOT located as a plain integer in this region. Do not
  invent one. Multiplier 2.50x was not found as an f32 in this region.
- Next: capture one encounter each for Hunted, Capture, Holdout and a boss;
  record the user's displayed mode at each so the track-mode slots can be tied
  to the active mode.

## 2026-11-29: Abby Hunted encounter
- `region_abby_hunted_live.txt`, user-confirmed mode Hunted.
- All 12 track mode slots `+0x538`..`+0xB38` are IDENTICAL to the Assault
  encounter dump. They describe the whole run's encounter list, not the
  currently active mode. Do NOT use one track slot as the live mode.
- Active-mode pointer still not found. `+0x1998` high dword is 0 at Assault
  start, 3 at Assault score screen and 3 at Hunted start - it tracks completed
  waves across the run, not the active mode.
- STALE SCORE WARNING: at Hunted encounter start `+0x6ED8` still held the
  previous screen's 426 / 1065 floats. The score slot is not reset on entry;
  a resolver must not report it as current encounter score without a reset
  signal or active-encounter guard.
- `+0x480` holds an encounter id string (random hex), not a mode name.
- Next: capture Capture, Holdout and a boss encounter and look for a slot whose
  hash follows the user-reported mode across encounters.

## 2026-11-29: Hunted score screen (SECOND score sample) - score slot corrected
- `region_abby_hunted_score.txt`, user report: kills 7 (70 pts), damage taken 92
  (54), accuracy 52.63 (52), completion 100, no ally 20, melee kills 2 (10),
  headshots 1 (5), difficulty 1.50x, map +0.20x, total score 311,
  total multiplier 1.70x, encounter total 528, grade B.
- CORRECTION: `+0x6ED8` FAILED two-state validation as "current score". It still
  held Assault's `43D5000044852000` (1065/426) at Hunted live AND Hunted score.
  It is not a universal live-score slot; treat as a per-encounter/history slot.
- NEW CONFIRMED (display-correlated, 2nd sample): `+0x6F18` =
  `439B800044040000`, high f32 311.0 (total score), low f32 528.0 (encounter
  total). Zero in every earlier snapshot, so it was written by the Hunted
  score screen. Slots `+0x6ED8` and `+0x6F18` are 0x40 apart -> likely a
  per-encounter score history array. Need a THIRD score screen to confirm the
  slot advances (expected next around `+0x6F58`) before promoting a resolver.
- Score math confirmed from user's component report: 70+54+52+100+20+10+5 = 311
  (total score); 311 * 1.70 = 528.7 -> 528 (encounter total). Assault:
  426 * 2.50 = 1065. So low f32 = total*multiplier, high f32 = component sum.
- PROBABLE from Hunted score: `+0x1E68` low = 7 (total kills), `+0x1EA8` low =
  92 (damage taken), `+0x3A78` high = 20 (no ally), `+0x56A8` f32 = 1.5
  (difficulty), `+0x56E8` f32 = 0.2 (map bonus). All 0 in earlier states.
  `+0x3698` low = 7 is STALE (Assault melee 7), not Hunted melee 2 - REJECT as
  melee-kill slot. Melee kills 2 not located as a clean slot yet.
- Melee/kill values must not be inferred from `+0x3698` or `+0x6ED8` without a
  sign that the current encounter's score block is the active one.
- Next: third score screen (Capture/Holdout/boss) to confirm score-array index
  and to find a live cumulative-kill slot. Capture immediately when the score
  appears - the Hunted capture landed minutes later but still held the data.

## 2026-11-29: third score screen - score array CONFIRMED
- User report (Hunted #2, encounter 3): completion 100, kills 13 (130),
  damage taken 117 (42), accuracy 51.19 (51), no ally 20, headshots 5 (25),
  difficulty 1.50x, map +0.20x, mods -0.05x, total score 368,
  multiplier 1.65x, encounter total 607, grade B.
- CONFIRMED score history array, stride 0x40, one entry per completed encounter:
  - `+0x6ED8` encounter 1 (Assault): high f32 426, low f32 1065
  - `+0x6F18` encounter 2 (Hunted): high f32 311, low f32 528
  - `+0x6F58` encounter 3 (Hunted): high f32 368, low f32 607
  - All later slots (`+0x6F98`, `+0x6FD8`, ...) are 0. Three-state validated.
  - high f32 = total score (sum of components), low f32 = total*multiplier.
- CONFIRMED component records, stride 0x408:
  - kills: `+0x1E68` = 7 (encounter 2), `+0x2270` = 13 (encounter 3)
  - damage: `+0x1EA8` = 92 (encounter 2), `+0x22B0` = 117 (encounter 3)
  - headshots: `+0x3EA8` = 5 (encounter 3); encounter 2's record is elsewhere
    (likely `+0x3AA0`), so intra-record layout needs one more sample.
  - Assault's record (encounter 1) is at a lower index than `+0x1E68`; the
    component array does not start at `+0x1E68`. Do not assume index 0.
  - These records are written at the score screen. They were 0 during combat,
    so kills/score are NOT available live - only at results.
- REJECT as mode candidates after exhaustive diff:
  - 12/13-slot track `+0x538`..`+0xB38` is static across Assault and both
    Hunted encounters; never contains a `t2r-hunted` hash.
  - `+0x15B0` oscillates 5 during Assault live, 4 during Hunted live, 5 at
    every score screen regardless of mode - screen-state, not mode.
  - `+0xA0`/`+0xA8` change within a single Hunted encounter (17->27, 70->125).
  - Brute-forcing 216 changed hash-like qwords against 1,033,262 game strings
    decoded only `jackson` and `time`; no mode name.
- Active mode pointer is NOT in the 0x10000-byte region. Boss identity also
  unknown. Resolver must omit `{mode}` and boss text until found.
- `+0x19D8` low dword = completed-encounter counter (0 during Assault,
  1 at Assault score, 2 at Hunted score, 3 at Hunted #2 score). Usable as a
  freshness signal for score/kill records.
- Next: decide whether to keep hunting mode/boss (full process scan during a
  live encounter, ~7 min) or proceed to issue #4 profile/spec with confirmed
  fields only and explicit omissions.

## 2026-11-29: Capture encounter (4th encounter), user continuing run to boss
- `region_abby_capture_live.txt`, user-reported mode Capture, modifier "open a
  safe". Operator/hub unchanged; completed-encounter counter `+0x19D8` low = 3.
- Three-mode stable-differing slots: `+0x1978` = 0 (Assault live) / 1 (both
  Hunted lives) / 2 (Capture live); `+0x1540` has three distinct 64-bit hashes.
  `+0x1540` hashes are UNDECODED against 1,033,262 game strings -> likely a
  random per-encounter id, REJECT as mode.
- `+0x1978` AMBIGUOUS: score screens show 1 after Assault, 1 after Hunted #1,
  2 after Hunted #2. It may be a distinct-mode index or encounter-depth value,
  not a mode name. Do NOT use for `{mode}` until a 4th mode (Holdout/boss)
  disambiguates it. If boss sets it to 3, still ambiguous between mode-index
  and encounter-index; a Holdout sample after Capture would be decisive.
- Plan agreed with user: continue the run to the boss. Capture each remaining
  score screen, then at boss start run a fast region dump + full ~7 min scan
  to hunt boss identity and active mode.

## 2026-11-29: Capture score screen (4th encounter) - score array index 3 CONFIRMED
- `region_abby_capture_score.txt`, user returned to hub afterwards. User report:
  completion 100, time 1 min 14 sec for 100 score, enemies killed not shown,
  difficulty 1.50x, total score 427, multiplier 1.50x, encounter total 640,
  grade A. (427 * 1.50 = 640.5 -> 640.)
- Score array confirmed to index 3: `+0x6F98` high f32 427, low f32 640.
  `+0x6FD8` and later remain 0. Four-state validated now:
  `+0x6ED8`=426/1065, `+0x6F18`=311/528, `+0x6F58`=368/607, `+0x6F98`=427/640.
- Completed-encounter counter `+0x19D8` low = 4 at this screen (0 -> 1 -> 2 ->
  3 -> 4). IMPORTANT: a query that looks up key `19D8` instead of `0019D8`
  falsely returns 0; all dump keys are 6-char zero-padded uppercase.
- Component record for Capture at `+0x2678` holds integer 74 = the reported
  time in seconds; `+0x2688` and `+0x26C8` hold f32 100 (completion and time
  score). Damage `+0x26B8` = 0. For Capture, "enemies killed" is not shown.
- Component record base is offset by one encounter from the score array:
  Assault `+0x1A60`, Hunted #1 `+0x1E68` (7 kills / 92 dmg), Hunted #2
  `+0x2270` (13 kills / 117 dmg), Capture `+0x2678` (74 seconds / 0 dmg).
  Stride 0x408 confirmed across four records.
- `+0x1978` PROGRESSION (candidate active/selected mode index, NOT yet safe):
  Assault live 0; Assault complete/score 1; both Hunted lives 1; Hunted #1
  score 1; Hunted #2 score 2; Capture live 2; Capture score 3. This matches
  "current mode index during combat, next mode index at results". Alternative
  encounter-depth reading fails because Hunted #1's score stayed at 1.
  Do NOT use for `{mode}` until the boss live sample is captured and decoded.
- Still open: boss identity, boss score record, confirmation that `+0x1978`
  maps 0=Assault / 1=Hunted / 2=Capture / 3=boss-or-Holdout. Next: `in boss`
  cue -> fast region dump + full ~7 min process scan.

## 2026-11-29: fifth encounter (Assault, immediately before boss) - `+0x1978` REJECTED
- `region_abby_assault2_live.txt`, user reported "in assault mode now, this is
  the one before the boss". Operator/hub unchanged (`+0x40`, `+0x58`).
- DECISIVE NEGATIVE RESULT: `+0x1978` = 3 during THIS Assault live, but the
  first Assault live was 0. Therefore `+0x1978` is NOT a mode index. Reject.
  It tracks encounter progress instead: it matches completed-encounter counter
  `+0x19D8` minus one from Hunted #1's score screen onward (0,1,1,1,2,2,3,3),
  so it is a results-array index / depth, not a mode name.
- `+0x1540` = `EAEDB7187C4E95B5` here, different from the first Assault's
  `4BADAE4504FDE494`; confirms it is a random per-encounter id, not a mode.
- `+0x19D8` low = 4 (unchanged from Capture score). Score array slots and
  component records still hold the four completed encounters unchanged; none
  reset on returning to the hub or starting encounter 5.
- Active mode pointer and boss identity remain UNRESOLVED. Do not use any
  mode field in the shipped resolver until the boss full scan provides an
  independently decoded slot.
- Next: capture this Assault's score screen (expect score array `+0x6FD8`
  and a fifth component record at `+0x2AB0`), then `in boss` -> fast region
  dump + full ~7 min process scan.

## 2026-11-29: wave-one 6 kills (pre-boss Assault) - no live kill slot in region
- `region_abby_assault2_wave1_6kills.txt`, user reported "wave one cleared now,
  killed 6". Only 21 qwords changed from `abby_assault2_live`:
  - `+0x16B8` 0 -> 3 (wave/phase related, not kills)
  - `+0x1978` 3 -> 4, `+0x19D8` low 4 -> 5, `+0x72B0` 4 -> 5
  - `+0x00F230` 3/3 -> 2/2, `+0x00F238` 2/3 -> 4/2 (still oscillates; reject)
  - NEW nonzero at `+0x15B8`/`+0x15C0`/`+0x15C8` (three 64-bit hashes, likely
    spawned-enemy handles), `+0x6FE0`/`+0x6FE8` cleared from -1 to 0.
- CORRECTION: `+0x19D8` low is NOT "completed encounters"; it incremented
  4 -> 5 DURING this live encounter, as it did 0 -> 1 during the first
  Assault's wave 1. It is a current encounter/stage index. Same for `+0x1978`
  (3 -> 4 here). Both are progress counters, never mode. Still useful as a
  freshness signal, but do not label them "completed" in the resolver.
- NO slot in the 0x10000 region holds 6 in either dword or as a float at this
  known 6-kill state. Live in-combat kills are NOT in the registry region.
  The boss full-process scan is now the only route to that field too.
- Next: this Assault's score screen, then `in boss` region dump + full scan.

## 2026-11-29: fifth score screen - score array index 4 CONFIRMED; live kills DROPPED
- `region_abby_assault2_score.txt`, user report: completion 100, time 3 min 55
  sec (235 s) for 89, damage taken none for 100, accuracy 60, no ally 20,
  start in combat 20, gambit complete 20, stun 10, stealth kills 5, melee
  kills 20, headshots 20, total score 454, multiplier 1.50x, encounter total
  681 (454 * 1.50 = 681), grade S.
- Score array confirmed to index 4: `+0x6FD8` high f32 454, low f32 681.
  Five-state validated: 426/1065, 311/528, 368/607, 427/640, 454/681.
  `+0x7018` and later are 0.
- Component record idx4 at base `+0x2A80`: 235 = the reported 3 min 55 sec in
  seconds; `+0x2A90` f32 89 = time score; `+0x2AD0` f32 100 = no-damage bonus.
  Damage `+0x2AC0` = 0. Stride 0x408 confirmed across five records.
- Progress slots at this screen: `+0x1978` = 4, `+0x19D8` low = 5.
- SCOPE DECISION (user): "we can forget about live kills forever, we don't
  need it". Stop hunting a live in-combat kill counter entirely. The boss
  full-process scan is now only for boss identity and active mode. Any kills
  text must come from validated post-encounter component records, never from
  an unvalidated live slot. This supersedes the earlier open item.
- Next: `in boss` -> fast region dump + full ~7 min process scan, then boss
  score screen. Open items now: boss identity, active mode.

## 2026-11-29: MAP LOCATION SLOT FOUND - `+0xB238` six-state validated
- User supplied ground truth for the run order:
  1 Jackson / Assault / infected
  2 Hospital / Hunted / seraphites
  3 Logging Camp / Hunted / seraphites
  4 Streets / Capture / seraphites
  5 Shipping yard / Assault / WLF
  6 Theater / boss (current).
- `region_abby_boss_theater_live.txt` captured at 16:58:19 as a `both` cue
  (region + full scan). `+0x58` is still the hub, unchanged.
- FOUND `+0xB238` = FNV1a(map name), and it changes for every one of the six
  maps while staying constant across each map's live/score snapshots:
  - `EBF58F494A7501A6` = `jackson` (decoded from game strings)
  - `B54C5D3E3853F133` = `hospital` (decoded by name variant)
  - `ECC71E9F8DA61CF0` = `logging-camp` (decoded by name variant)
  - `29EF30DB2D305A17` = Streets (user-labelled; undecoded from strings)
  - `3DEE6CB26FC774FF` = Shipping yard (user-labelled; undecoded)
  - `728547A3A517790D` = `infected-theater` (decoded from `global_abby.txt`)
- This is the `{location}` field. The earlier `jackson` hit at `+0xB238` in
  the changed-hash decode was the map all along; it was misread as noise.
- `+0x19C8` high dword = encounter index 1..6, matching the user's order
  exactly. Useful as ordering/freshness, not a map or mode name.
- Six maps were not all separately decoded from strings, but the mapping is
  grounded in the user's own reports, so it is safe to use for display.
- Next: full scan still running; use it to hunt boss identity/active mode.

## 2026-11-29: RUN COMPLETE - boss score + full scan, boss identity UNRESOLVED
- `region_abby_boss_theater_score.txt` and `nr_abby_boss_theater_live.txt`
  captured. Full scan cue finished `OK region=0 scan=0` at 17:03:08, 105,350
  hits over 5,007 MB. User report: Theater / Boss / **Stalker**, completion
  200, time 1 min 12 sec (72 s) for 100, damage 0 for 100, accuracy 91,
  headshots 3 (15), difficulty 1.50x, map +0.50x, total score 506,
  multiplier 2.00x (1.50 + 0.50), encounter total 1012 (506 × 2.00), grade S.
- Score array confirmed to index 5: `+0x7018` high f32 506, low f32 1012.
  Six-state validated: 426/1065, 311/528, 368/607, 427/640, 454/681, 506/1012.
  `+0x7058` and later are 0.
- Component record idx5 at `+0x2E88` = 72 (the reported 1:12 in seconds),
  damage `+0x2EC8` = 0. Stride 0x408 confirmed across six records.
- Map slot `+0x00B238` = `728547A3A517790D` (`infected-theater`) at BOTH boss
  live and boss score; it does not clear at the results screen. (An earlier
  apparent 0 was a lookup-key bug: keys are 6-char, not 7-char.)
- Progress at final screen: `+0x1978` = 4, `+0x19C8` high = 6, `+0x19D8` low = 5.
- BOSS IDENTITY: NOT FOUND. `find_boss_hash.py` checked stalker/boss-name FNV1a
  variants in all three boss dumps: no hits. `decode_boss_hashes.py` brute-forced
  117 boss-specific hash values against 1,033,262 game strings: only
  `infected-theater` at `+0xB238` decoded. The full scan contains boss-related
  *strings* (`PAK:t2r-assault-theater-fight-boss-audio`,
  `PAK:t2r-rogue-boss-const-ingame`, `EXE:no-return-boss-health`) but no boss
  identity hash. The `+0x1530`..`+0x1548` hash cluster is a rolling encounter
  history, not a mode/boss slot (Hunted's old `+0x1540` hash reappeared at
  `+0x1548` during boss).
- User ground truth boss = Stalker, but with no runtime slot the resolver must
  omit `Fighting {Boss}` rather than infer it from the map. `Fighting Theater
  Infestation` in issue #26 is a wiki name, not a decoded runtime value.
- ACTIVE MODE remains unresolved too. Run capture is complete; next step is
  issue #4 profile/spec with confirmed fields only and explicit omissions,
  unless the user wants another run to hunt mode/boss.

## 2026-11-30 — new run, Hardware Store Assault (Ellie)

Fresh game process (PID 9020). Elevated worker was restarted; the worker now
catches `SystemExit` at startup (`except BaseException`) so it survives being
started before the game is running. Cue `worker_alive_check` -> `OK region=0`
confirmed cue processing with the new process.

- `cue hardware_store_assault_live mode=region -> OK region=0`
  (`region_hardware_store_assault_live.txt`, 13:48:58).
- `cue hardware_store_assault_score mode=region -> OK region=0`
  (`region_hardware_store_assault_score.txt`, 13:52:33).
- User ground truth: **Hardware Store / Assault**, encounter finished with
  total score 400, multiplier 1.80x, encounter total 720, rank **A**.
- **MAP SLOT CONFIRMED (7th map):** `+0x00B238` =
  `C3AC1A5D82CFFD39`, labelled `EXE:hardware`, at both live and score states.
  This is the Hardware Store large-image selector (`nr-hardware-store`).
- Operator `+0x40` = `C7B0F9AD15CF8832` (`ellie`); hub `+0x58` =
  `8B579F47592E5421` (`t2r-theater-hub`) in both dumps.
- Progress at live state: `+0x19C8` high = 4, `+0x19D8` low = 14,
  `+0x1978` = 0. At score state: high = 5, low = 15, `+0x1978` = 1.
- **SCORE ARRAY EXTENDED:** `+0x6ED8` (index 6, stride `0x40`) holds
  `0x43C80000` (400.0) / `0x44340000` (720.0), matching user ground truth.
  Confirmed seven states now: 426/1065, 311/528, 368/607, 427/640, 454/681,
  506/1012, 400/720.
- `+0x1540` = `5C7AF24EDCDBEAC9` (live) and `B88EEA7C14A54041` (score):
  changes within the same encounter/mode, so it remains rejected as mode.
- No live mode slot found yet from this pair alone; Assault sample added to
  the mode hunt. Do not treat Hardware Store as a boss map.

## 2026-11-30 — Jackson Assault (same run, live state)

- `cue jackson_assault_run2_live mode=region -> OK region=0`
  (`region_jackson_assault_run2_live.txt`, 14:00:02).
- User ground truth: **Jackson / Assault**, Ellie.
- Map slot `+0xB238` = `EBF58F494A7501A6` (`jackson`) — re-confirmed in a
  second, independent run, so the large-image mapping is stable.
- `+0x40` = `C7B0F9AD15CF8832` (ellie), `+0x58` = `8B579F47592E5421`
  (t2r-theater-hub).
- Progress: `+0x19C8` high = 9, `+0x19D8` low = 14, `+0x1978` = 1.
- **CORRECTION — score array is completed-encounter history, not live score.**
  `+0x6ED8` still held `0x43C80000` (400) / `0x44340000` (720) from the
  just-finished Hardware Store encounter while this Jackson encounter was
  live. The next slot `+0x7058` was 0. The resolver must not present
  `+0x6ED8` as the current score without a validated active-index rule.
- `+0x1540` = `B88EEA7C14A54041`, identical to the Hardware Store score dump;
  it did not follow the new encounter, further confirming it is not a live
  mode/encounter identity slot.
- Static pool labels at `+0x538`/`+0x638`/`+0x6B8`/`+0x938`/`+0xAB8`/`+0xB38`
  are `t2r-assault` and `+0x5B8`/`+0x838`/`+0xA38` are `t2r-survival`; this
  pool does not identify the active mode (already rejected).
- No active-mode slot found in this dump. Awaiting Jackson score screen.

## 2026-11-30 — plan change: score removed from status line

User decision: `{score}` is removed from the planned presence line; it does not
matter for the final status and the live-score index is not resolved anyway.

- Normal encounters: `{location} · {mode}` (omit unknown parts).
- Confirmed boss maps: `Fighting {Boss}` (no score).
- Planning board: `No Return · planning board`.
- Images unchanged: large = map/hub, small = character.
- The score array (`+0x6ED8`, stride `0x40`) and component records stay in the
  research archive as evidence only; they are not resolver inputs for display.
- Updated: README, issues #3 #4 #5 #6 #7 #8 #9 #10 #25 #26 #27 #28 #29 #30
  #31 #39 #40 and the research archive.

## 2026-11-30 — Jackson Assault score screen (final state of that encounter)

- `cue jackson_assault_run2_score mode=region -> OK region=0`
  (`region_jackson_assault_run2_score.txt`).
- User ground truth (ignored for display now): total 461, multiplier 1.45x,
  encounter total 668, rank S. Score is no longer a status-line field.
- Map `+0xB238` = `EBF58F494A7501A6` (jackson) again — stable across live and
  score states in the new run.
- Progress: `+0x19C8` high = 10, `+0x19D8` low = 14, `+0x1978` = 2.
- `+0x1540` changed again (`4EF14C6A3D4DCAB7`); still rolling history, not mode.
- Score slots `+0x6ED8` (400/720) and `+0x7058` (0) do not reflect the reported
  461/668, so the completed-score index rule remains unresolved. This is now
  harmless because score was removed from the display plan.
- No active-mode slot found. Mode hunt continues on future encounters.

## 2026-11-30 — Gas Station / Capture (Ellie, new run)

- `cue gas_station_capture_live mode=region -> OK region=0`
  (`region_gas_station_capture_live.txt`, 14:11:53).
- User ground truth: **Gas Station / Capture**, Ellie.
- **MAP SLOT CONFIRMED (8th map):** `+0x00B238` =
  `C1B4574FE7B02E1B` (no `EXE:` label; user ground truth supplies the name).
  Large-image key `nr-gas-station`, Discord asset TODO.
- `+0x40` = `C7B0F9AD15CF8832` (ellie), `+0x58` = `8B579F47592E5421`
  (t2r-theater-hub).
- Progress: `+0x19C8` high = 14, `+0x19D8` low = 14, `+0x1978` = 2.
- `+0x1540` = `4EF14C6A3D4DCAB7` (same as Jackson score) — rolling history,
  not mode.
- `+0x528` = `C3AC1A5D82CFFD39` (Hardware Store map hash from two encounters
  ago): this is a previous-map/history slot, not the active map. Active map is
  only `+0xB238`.
- **MODE SLOT SEARCH — controlled new-run diff:** compared this Capture dump
  against all four new-run Assault dumps (Hardware Store live/score, Jackson
  live/score; same character, hub and run). Only two qword differences exist in
  the whole 0x10000 region: `+0x6F60`/`+0x6F68` score sentinels. A byte-level
  diff produced 19 candidates, all traceable to map/history/random GUID-like
  values (`+0x490`, `+0x6F60`, `+0x82F0`, `+0xC1C0`). None is a mode slot.
- Rejected candidate `+0x96B8`: looked like capture=1/assault=0/hunted=2 when
  mixing old and new runs, but new-run Capture is 0, same as new-run Assault.
  It followed the old Abby run, not mode.
- A full process scan (`gas_station_capture_scan`) was queued while staying in
  Capture mode; this is the M5 step from #39.

## 2026-11-30 — State Street / Holdout, game crash, mixed-state scan

- A second elevated worker (`elevated_dump_worker_fast.py`, separate
  `cues_fast/`) was started so region dumps could run in parallel with the
  full scan. `cue state_street_holdout_live -> OK region=0`
  (`region_state_street_holdout_live.txt`, 14:18:28).
- User ground truth: **State Street / Holdout**, Ellie.
- **MAP SLOT CONFIRMED (9th map):** `+0x00B238` =
  `362FD33B64553DB0` (no `EXE:` label; user ground truth supplies the name).
  Large-image key `nr-state-street`, Discord asset TODO.
- `+0x40` = `C7B0F9AD15CF8832` (ellie), `+0x58` = `8B579F47592E5421`
  (t2r-theater-hub).
- Progress: `+0x19C8` high = 19, `+0x19D8` low = 14, `+0x1978` = 1.
- `+0x1540` = `7B4644DA446B65E1` — rolling history again, not mode.
- The game crashed shortly after this dump (two `tlou-ii` processes appeared,
  then exited). No writes were made by the dump tools; this is recorded only
  so the capture sequence is reproducible.
- `gas_station_capture_scan` completed with 75,393 hits over ~5,031 MB, but
  the user transitioned Gas Station -> State Street during the scan. It is a
  **MIXED-STATE scan** and must not be used as evidence for a mode slot.
- Holdout is now captured once (Ellie/State Street); more Holdout samples are
  still needed for cross-map validation.

## 2026-11-30 — new run after crash: Dina identified

- Game relaunched (PID 19256); both dump workers still alive.
- `cue new_run_identify mode=region -> OK region=0`
  (`region_new_run_identify.txt`, 14:27:45).
- `+0x00B238` = 0 -> planning board / no active map.
- `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`, Ellie-aligned hub).
- **OPERATOR CONFIRMED:** `+0x40` = `57E7AD8E62D36813`. `decode_new_operator.py`
  found an exact FNV1a match: `dina-player` -> **Dina**. This is a new operator
  hash, distinct from Ellie `C7B0F9AD15CF8832` and Abby `550CDEBFE56C8265`.
- Dump also contains Ellie/Jesse skin hashes at history slots (`+0x1D8`,
  `+0x748`, etc.); those are not the active operator. Only `+0x40` is active.
- This confirms the skin-name-prefix rule can identify additional operators:
  `dina-player` follows the `{character}-player` naming pattern, so no
  hardcoded hash is needed for Dina in the profile.

## 2026-11-30 — Supermarket / Hunted (Dina, new run)

- `cue supermarket_hunted_live mode=region -> OK region=0`
  (`region_supermarket_hunted_live.txt`, 14:39:20).
- User ground truth: **Supermarket / Hunted**, Dina.
- **MAP SLOT CONFIRMED (10th map):** `+0x00B238` =
  `AC6AD481438C9064`. No exact FNV1a match in `akane_strings.txt`, so the
  name comes from user ground truth. Large-image key `nr-supermarket`,
  Discord asset TODO.
- `+0x40` = `57E7AD8E62D36813` (`dina-player`); `+0x58` =
  `8B579F47592E5421` (t2r-theater-hub) — Dina's first encounter in this run.
- Progress: `+0x19C8` high = 4, `+0x19D8` low = 14, `+0x1978` = 0.
- `+0x1540` = `6B33EA01C71AEF1F` — same as the planning-board dump in this
  run, so still rolling/persistent history, not an active-mode slot.
- Hunted sample added on a second operator (Dina); still no validated mode
  slot. Cross-mode/cross-map work continues.

## 2026-11-30 — Streets / Assault (Dina): map disambiguation resolved

- `cue streets_assault_live mode=region -> OK region=0`
  (`region_streets_assault_live.txt`, 14:44:24).
- User ground truth: **Streets / Assault**, Dina.
- `+0x00B238` = `29EF30DB2D305A17` — the earlier Streets hash re-confirmed on
  a different operator/run. It is stable and distinct from State Street.
- **DISAMBIGUATION:** Streets (`29EF30DB2D305A17`) and State Street
  (`362FD33B64553DB0`) are different maps. In this dump `+0x628` =
  `29EF30DB2D305A17` (current Streets) and `+0x728` = `362FD33B64553DB0`
  (previous State Street). Together with the earlier `+0x528` = Hardware
  Store observation, `+0x528`/`+0x628`/`+0x728` are a rolling **recent-map
  history**. Only `+0xB238` is the active map selector.
- `+0x40` = `57E7AD8E62D36813` (dina-player), `+0x58` = `8B579F47592E5421`
  (t2r-theater-hub).
- `+0x1540` = `E4704B1DCEF1FDEC` — changed again; rolling history, not mode.
- Assault sample added on Dina; still no active-mode slot.

## 2026-11-30 — State Street / Holdout (Dina) + `+0xF230` rejected as mode

- `cue state_street_holdout_dina mode=region -> OK region=0`
  (`region_state_street_holdout_dina.txt`, 14:49:57).
- User ground truth: **State Street / Holdout**, Dina.
- **MAP RE-CONFIRMED:** `+0x00B238` = `362FD33B64553DB0` (State Street),
  identical to the earlier Ellie dump — stable across operators/runs.
- Recent-map history in this dump: `+0x528` = `AC6AD481438C9064`
  (supermarket), `+0x628` = `29EF30DB2D305A17` (streets), `+0x728` =
  `362FD33B64553DB0` (state street). Confirms the history-slot classification;
  only `+0xB238` is the active map.
- `+0x40` = `57E7AD8E62D36813` (`dina-player`), `+0x58` =
  `8B579F47592E5421` (t2r-theater-hub).
- Progress: `+0x19C8` high = 14, `+0x19D8` low = 2, `+0x1978` = 2;
  `+0x1540` = `2E9B14849D434E35` (changed again).
- **MODE HUNT — candidate rejected:** `compare_dina_modes.py` compared the
  board, Hunted, Assault and Holdout dumps from this same Dina run and found
  `+0xF230` / `+0xF238` / `+0x1530` initially promising: `+0xF230` was
  `3`(hunted), `1`(assault), `2`(holdout), and matched the earlier Ellie
  Holdout dump (`2`). `validate_f230_mode.py` then checked all 34 region dumps:
  - `+0xF230` is **1 on every planning-board and results-screen dump**, and
    varies *within* one mode (Assault live dumps read 1, 2 and 3; Capture
    reads 2 and 4; Hunted reads 1 and 3). It is a state/progress value, not
    mode.
  - `+0xF238` varies the same way and was already rejected as kills.
  - `+0x1530` is a per-encounter hash shared across different modes
    (e.g. `C75D8AF215327058` appears in Assault score, Hunted score and both
    Holdout dumps) — rolling history, not mode.
  - `+0x1978`, `+0x19D8`, `+0x19C8`, `+0x72B0` track encounter progress/index.
  - **Result:** no active-mode slot; mode stays omitted. Do not reuse these
    offsets as evidence.
- Holdout now has two samples, both on State Street but on two operators
  (Ellie, Dina). Another Holdout on a different map is still needed if a mode
  candidate is found.

## 2026-11-30 — Hospital / Assault (Dina): cross-map Assault sample

- `cue hospital_assault_dina mode=region -> OK region=0`
  (`region_hospital_assault_dina.txt`, 14:55:51).
- User ground truth: **Hospital / Assault**, Dina.
- **MAP RE-CONFIRMED:** `+0x00B238` = `B54C5D3E3853F133` (`hospital`, decoded
  earlier) on a second operator. Large-image key `nr-hospital`, Discord asset
  TODO.
- `+0x40` = `57E7AD8E62D36813` (`dina-player`), `+0x58` =
  `8B579F47592E5421` (t2r-theater-hub).
- Recent-map history is unchanged from the previous dump (`+0x528` supermarket,
  `+0x628` streets, `+0x728` state street) — history slots lag the active map,
  so do not use them as the current map.
- Progress: `+0x19C8` high = 19, `+0x19D8` low = 2, `+0x1978` = 3;
  `+0x1540` = `9FB4332DA5B50E8B` (changed again).
- Mode cross-check: this dump and Streets/Assault (same operator, same run,
  different map) both read `+0xF230` = 1 and `+0xF238` = 1, but earlier Assault
  live dumps read 2 or 3, so the offsets remain rejected as mode (#39).
- Assault now has cross-map samples on Dina; active-mode slot still unresolved.

## 2026-11-30 — Resort / Assault (Dina): new map hash

- `cue resort_assault_dina mode=region -> OK region=0`
  (`region_resort_assault_dina.txt`, 15:32:19).
- User ground truth: **Resort / Assault**, Dina. This is the encounter area
  `Resort`, not the `Resort Farm` boss map (#27/#40).
- **MAP SLOT CONFIRMED (11th map):** `+0x00B238` = `F212577D0893DE4C`.
  No exact FNV1a match in `akane_strings.txt`, so the name comes from user
  ground truth. Large-image key `nr-resort`, Discord asset TODO.
- `+0x40` = `57E7AD8E62D36813` (`dina-player`), `+0x58` =
  `8B579F47592E5421` (t2r-theater-hub).
- Recent-map history again lags (`+0x528` supermarket, `+0x628` streets,
  `+0x728` state street); only `+0xB238` is active.
- Progress: `+0x19C8` high = 24, `+0x19D8` low = 3, `+0x1978` = 4;
  `+0x1540` = `E4704B1DCEF1FDEC` (repeat value, still rolling history).
- Mode cross-check: this **Assault** dump reads `+0xF230` = 3 / `+0xF238` = 2,
  the same pair seen in Hunted dumps and different from the other Dina Assault
  dumps (1/1). Further confirmation that these offsets are not mode (#39).
- Third Assault capture on Dina (Streets, Hospital, Resort); no active-mode
  slot validated.

## 2026-11-30 — Resort Farm / Rattler Captain boss: map hash confirmed

- User ground truth: **Resort Farm / Rattler Captain boss**, Dina.
- `cue resort_farm_rattler_boss_live mode=region -> OK region=0`
  (`region_resort_farm_rattler_boss_live.txt`, 15:35:56). No score dump needed
  (score screens are not needed by user decision; boss text comes from the
  map lookup).
- **BOSS MAP CONFIRMED (2nd of 6):** `+0x00B238` = `1A899F927CA630C0`,
  labelled `EXE:super-slaver`. Verified exactly:
  FNV1a(`super-slaver`) = `1A899F927CA630C0`. This is the Resort Farm boss
  map hash for the 1:1 map→boss lookup (#40). It is distinct from the Resort
  encounter-area hash `F212577D0893DE4C` captured minutes earlier.
- Derived display for this hash: `Fighting Rattler Captain`; large-image key
  `nr-boss-resort-farm`, Discord asset TODO. Runtime boss identity remains
  unresolved and is not required for this text.
- `+0x40` = `57E7AD8E62D36813` (`dina-player`), `+0x58` =
  `8B579F47592E5421` (t2r-theater-hub).
- Progress: `+0x19C8` high = 29, `+0x19D8` low = 4, `+0x1978` = 5;
  `+0x1540` = `4EF14C6A3D4DCAB7` (rolling history).
- No score screen and no full scan were taken; a full scan is only useful for
  the abandoned runtime-identity hunt, not for the map-derived boss text.

## 2026-11-30 — new run: Jesse identified; Gas Station / Assault

- User ground truth: playing **Jesse**, in **Gas Station / Assault**.
- `cue jesse_gas_station_assault_live mode=region -> OK region=0`
  (`region_jesse_gas_station_assault_live.txt`, 16:07:43).
- **OPERATOR CONFIRMED:** `+0x40` = `40374FCFF5721B81`. `decode_jesse_operator.py`
  found exact FNV1a matches in `akane_strings.txt`: `jesse-player` -> **Jesse**.
  Distinct from Ellie/Abby/Dina; the `{character}-player` prefix rule holds.
- `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`).
- **MAP RE-CONFIRMED:** `+0xB238` = `C1B4574FE7B02E1B` (Gas Station), same as
  the earlier Ellie/Capture dump. Same map, different mode and operator.
- **HASH CANDIDATE (not active; classification corrected below):** `+0x628` =
  `894DC97508E0F34A`, exact FNV1a(`tv-station`). This slot was initially called
  recent-map history, but it is actually a map-ID array slot of unknown meaning.
  TV Station is **not** confirmed and stays TODO until `+0xB238` is observed
  with that hash in an active encounter. `+0x728` = `F212577D0893DE4C` (Resort)
  is also an array slot.
- Progress: `+0x19C8` high = 1, `+0x19D8` low = 0, `+0x1978` = 0;
  `+0x1540` = `8AFC05E9A3173B08`.
- Mode cross-check: Gas Station/Capture (Ellie) read `+0xF230` = 4 / `+0xF238`
  = 2; Gas Station/Assault (Jesse) reads 2 / 1. Same map, different values, but
  earlier Assault dumps also read 1/1 and 3/2, so the offsets remain rejected
  as mode (#39). No active-mode slot.

## 2026-11-30 — CORRECTION: `+0x528..+0xB28` is a map-ID array, not play history

- User challenged the TV Station claim: they did not play TV Station. Verified:
  `894DC97508E0F34A` (`tv-station`) has **never** appeared in the active
  `+0xB238` slot in any of our 34 dumps.
- `inspect_map_pool.py` showed the 0x100-stride slots `+0x528`, `+0x628`,
  `+0x728`, `+0x828`, `+0x928`, `+0xA28`, `+0xB28` hold a persistent set of
  map IDs. `tv-station` appears in **all** inspected runs at *different*
  offsets: `+0x828` (Abby run), `+0xB28` (Ellie run), `+0x928` (Dina run),
  `+0x628` (Jesse run). The array also contains maps never played in the
  captured runs (e.g. logging camp and shipping yard in the Dina run).
- **Correction:** do not call these slots "recent-map history" and do not use
  them to infer which maps were visited. They are a map-ID array/pool whose
  meaning is still unknown. Only `+0xB238` identifies the active map.
- The Streets vs State Street distinction is unaffected: it rests on two
  different `+0xB238` values with different user-reported map names, not on
  the pool slots.
- TV Station stays unconfirmed: the hash decodes to `tv-station`, but no active
  `+0xB238` observation exists. The #31 Data ID remains TODO.

## 2026-11-30 — GitHub issue-body layout/encoding cleanup

- User asked to audit every table in every issue and fix incorrect layout.
- Byte-safe audit of all 36 issues found **67 markdown tables**. Structural check
  (valid separator row + consistent column count per table) found **0** malformed
  tables.
- Found a code-page corruption in 20 issue bodies: UTF-8 punctuation had been
  decoded as OEM cp437. Replacements: `┬╖`/`├é┬╖` -> `·`, `ΓåÆ` -> `→`,
  `ΓÇö` -> `—`, `├óΓé¼ΓÇ¥` -> `—`, `├óΓÇáΓÇÖ` -> `→`.
- Fixed the empty inline-code artifact in the plan-update banner by naming the
  removed field explicitly as `· {score}`.
- Removed stale score from planned status rows: normal encounters read
  `{location} · {mode}`; boss rows read `Fighting {Boss}` (no trailing `· `).
  #39 now states `Fighting {Boss}` is allowed only from confirmed map→boss
  lookups (#40); kills remain removed.
- Affected issues: #3, #4, #5, #6, #7, #8, #9, #10, #23, #24, #25, #26, #27,
  #28, #29, #30, #31, #32, #39, #40. All were updated via the GitHub API with
  ASCII-only `\uXXXX` JSON payloads to avoid any further code-page corruption.
- Post-edit byte-safe verification: 36 issues, 67 tables, **0** mojibake,
  **0** empty banner code spans, **0** table structure problems.
- Documentation-only change; no map/mode/operator data or detection decision
  changed. Comment posted on #6; scripts and snapshots archived in `research/`.

## 2026-11-30 — Hardware Store / Hunted (Jesse)

- User ground truth: **Hardware Store, Hunted**, playing Jesse (inferred from
  the confirmed operator hash, not separately reported).
- `cue hardware_store_hunted_live mode=region -> OK region=0`
  (`region_hardware_store_hunted_live.txt`, 17:14:35).
- **MAP RE-CONFIRMED:** `+0xB238` = `C3AC1A5D82CFFD39`, labelled
  `EXE:hardware` — same hash as the earlier Hardware Store/Assault sample,
  now on a different mode and operator.
- **OPERATOR:** `+0x40` = `40374FCFF5721B81` = FNV1a(`jesse-player`) (Jesse).
  Hub `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`).
- Map-ID array: `+0x528` gas station, `+0x628` tv-station, `+0x728` resort,
  `+0x828`/`+0x928`/`+0xA28` unknown, `+0xB28` supermarket. These are pool
  slots of unknown meaning, not play history (see correction above).
- Progress: `+0x1978` = 1, `+0x19C8` high = 2, `+0x19D8` low = 1;
  `+0x1540` = `406F1DE4DB5AA882` (rolling history).
- Mode cross-check: `+0xF230`/`+0xF238` = 1/1 here. Other Hunted dumps read
  3/2 (live) and 1/1, 1/3 (score); Assault/Capture dumps also vary within
  mode. The offsets remain rejected as active-mode slots (#39). Mode stays
  omitted from display.

## 2026-11-30 - universal-modder recon: install, scan, route pinning

- User asked for the exact OpenCode 2 install command:
  `opencode plugin add 'github:rehan-remade/universal-modder#main::path:plugins/opencode'`
  (um tool + fal MCP), with skills added separately using Skills only.
- Bundled OpenCode CLI v2.2.6 was used. Config/cache/data/state, npm, uv and
  UM_HOME were redirected under `discord-rpc/opencode-xdg`, `discord-rpc/uv-xdg`
  and `discord-rpc/um-home`. The first `um kb search` created a small C: KB cache
  before UM_HOME was redirected; future runs use the redirected home. No game,
  save or mod artifacts were changed.
- Installed universal-modder 0.2.0 at upstream commit
  `a34eae75732d7fd5e7810abde188063e72829525`; 13 skills were copied under
  `.agents/skills/`. The plugin config points at the local `um.exe`. `um_run`
  and the fal MCP need an OpenCode restart to load in this session; the `um`
  CLI worked directly.
- `um kb search` found no TLOU2 / Naughty Dog field note. This project's recon
  is written up in `MODDING_PLAN.md` instead of claiming an upstream note.
- Read-only `um scan`: native x64, "Unknown native engine" (confidence 10), no
  anti-cheat and no managed runtime. `winmm.dll` is Ultimate-ASI-Loader-x64
  7.7.0, `modloader.asi` is present, ReShade is installed, and `mods/` holds
  `.psarc` packages. Local build from crash dumps: v1.0.10402.1014. Save root,
  registry config and log paths are documented in `MODDING_PLAN.md`.
- Route pinned: shipped v1.2.0 stays metadata-only. Full No Return remains
  read-only native research; only 1:1 runtime-validated fields may display,
  Akane is never bundled or depended on, and there is no manual picker or save
  edit. Active mode and runtime boss identity stay omitted.
- Archived `MODDING_PLAN.md`, `UNIVERSAL_MODDER_SETUP.md`, the UTF-8-converted
  `tlou2_scan.json` and this comment snapshot in `research/`. No detection
  decision changed; next captures still prioritize TV Station as active
  `+0xB238`, the four missing boss hashes, and same-map mode contrasts.

## 2026-11-30 - Logging Camp / Capture / Jesse

- User ground truth: **Logging Camp, Capture**, playing Jesse (inferred from
  the confirmed `+0x40` hash, not separately reported).
- `cue logging_camp_capture_jesse_live mode=region -> OK region=0`
  (`region_logging_camp_capture_jesse_live.txt`, 17:36:51).
- **MAP RE-CONFIRMED:** `+0xB238` = `ECC71E9F8DA61CF0`, labelled
  `logging-camp`. This is now confirmed on a second mode and operator (earlier
  logging-camp dumps were Hunted with Abby).
- **OPERATOR RE-CONFIRMED:** `+0x40` = `40374FCFF5721B81` = FNV1a
  (`jesse-player`). Hub `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`).
- Map-ID array (meaning still unknown, not play history): `+0x528` gas station,
  `+0x628` tv-station, `+0x728` resort, `+0x828` `E4673501293E5E42`,
  `+0x928` `6BFE0CA1E6B8F545`, `+0xA28` `9F3CF99CC8DE6390` (the last three
  remain undecoded; an FNV1a search over game strings found no source),
  `+0xB28` supermarket. Only `+0xB238` identifies the active map.
- Progress raw values: `+0x1978` = `0000000000000002`, `+0x19C8` =
  `0000000000000003`, `+0x19D8` = `0000000E00000002`, `+0x1540` =
  `08105494073DDB5E` (rolling history).
- Mode cross-check: `+0xF230` = `0000000300000003` and `+0xF238` =
  `0000000300000004`. Hardware Store/Assault (Ellie) had the **same** raw pair,
  while other Capture samples read `0000000400000004`/`0000000400000002`
  (Gas Station/Ellie) and `0000000200000002`/`0000000200000001`
  (Streets/Abby). Identical pairs across different modes confirm these offsets
  remain rejected as active-mode slots (#39). Mode stays omitted from display.

## 2026-11-30 - Office 2F / Hunted / Jesse

- User ground truth: **Office 2F, Hunted**, playing Jesse (inferred from the
  confirmed `+0x40` hash, not separately reported).
- `cue office_2f_hunted_jesse_live mode=region -> OK region=0`
  (`region_office_2f_hunted_jesse_live.txt`, 17:43:51).
- **NEW MAP CONFIRMED:** `+0xB238` = `E4673501293E5E42` = **Office 2F**. The
  label comes from user ground truth: FNV1a variants and a game-string search
  found no source string, so this is **not** claimed as a decoded name. The
  same hash was previously an undecoded map-ID pool slot at `+0x828`; only the
  active `+0xB238` observation makes it a confirmed map.
- **OPERATOR RE-CONFIRMED:** `+0x40` = `40374FCFF5721B81` = FNV1a
  (`jesse-player`). Hub `+0x58` = `8B579F47592E5421` (`t2r-theater-hub`).
- Map-ID array: gas station, tv-station, resort, **office-2f** (`+0x828`),
  two still-undecoded IDs `6BFE0CA1E6B8F545` (`+0x928`) and
  `9F3CF99CC8DE6390` (`+0xA28`), supermarket. Meaning still unknown; not play
  history. Only `+0xB238` selects the active map.
- Progress raw values: `+0x1978` = `0000000100000001`, `+0x19C8` =
  `0000000000000004`, `+0x19D8` = `0000000E00000003`, `+0x1540` =
  `8BB1F131D5978CA4` (rolling history).
- Mode cross-check: `+0xF230` = `0000000100000001` and `+0xF238` =
  `0000000100000001`, exactly the same raw pair as Hardware Store/Hunted
  (Jesse) and many non-Hunted samples. These offsets remain rejected as
  active-mode slots (#39). Mode stays omitted from display.
- #31 runtime map table and checklist updated with Office 2F. No boss change:
  TV Station still lacks an active `+0xB238` observation and four boss hashes
  remain open.
