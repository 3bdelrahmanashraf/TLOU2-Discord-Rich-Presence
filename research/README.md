# No Return research archive

Read-only reverse-engineering evidence for the automatic No Return status work.
Nothing in this folder is bundled into the released mod; it is source evidence
so findings can be reproduced, reviewed and updated after every capture.

## Layout

| Path | Contents |
| --- | --- |
| `MODLOG.md` | Chronological findings, classifications, accepted/rejected slots and next steps. **This is the source of truth.** |
| `MODDING_PLAN.md` | universal-modder recon: engine, loader, version, saves, anti-cheat and the chosen native route. |
| `UNIVERSAL_MODDER_SETUP.md` | OpenCode 2 plugin, CLI, Skills-only install and redirected config/cache/data paths. |
| `tlou2_scan.json` | Read-only `um scan` report for this install, converted to UTF-8. |
| `dumps/` | Raw labelled memory dumps (`region_*.txt`, `nr_*.txt`, `global_*.txt`) plus telemetry/registry text extracts. |
| `tools/` | Read-only dumper, scanner and analysis scripts used to produce and decode the dumps. |
| `logs/` | Worker/capture logs and cue-status receipts proving each dump completed. |
| `issues/` | Issue bodies and comment snapshots from the tracking repo. |
| `notes/` | Planning docs, wiki extracts and the handoff note. |

## Method

1. `elevated_dump_worker.py` runs with administrator rights. A small cue file in
   `cues/` requests `region` (about 2 s), `scan` (about 7 min) or `both`.
2. `dump_region.py` writes a 0x10000-byte labelled qword dump of the script
   registry area; `nr_scan.py` performs the full labelled process scan.
3. Every dump is classified in `MODLOG.md` only after a second (preferably
   third) independent state confirms it. Single-state matches are marked
   PROBABLE and are never used by the shipped resolver.
4. No game files are modified. No save edits, no manual picker, no config UX.

## Safety / exclusions

- `akane_strings.txt` (large extracted game string table) is **intentionally
  not published**. Some dev-only decoders in `tools/` expect a local copy;
  they are research conveniences, never runtime dependencies.
- `github-token.ps1` (credential-manager helper) is excluded. It reads a token
  at runtime and contains no secret, but has no research value.
- Tool caches, virtualenvs, pip caches, downloaded release zips and scratch
  images are excluded.
- The game process is opened read-only. The mod itself never reads process
  memory on a player's machine unless a validated guarded resolver ships.

## Current status (short version)

- Confirmed: operator `+0x40`, hub `+0x58`, **map location `+0xB238`** (FNV1a of
  the map name; eleven maps validated with user ground truth: jackson, hospital,
  logging-camp, streets, shipping yard, infected-theater, hardware store
  `C3AC1A5D82CFFD39`, gas station `C1B4574FE7B02E1B`, state street
  `362FD33B64553DB0`, supermarket `AC6AD481438C9064`, office-2f
  `E4673501293E5E42`), score history array at
  `+0x6ED8` with stride `0x40`
  (seven encounters, through `+0x7058`; research evidence only — score was
  removed from the status line by user decision), component
  records at bases `+0x1A60`/`+0x1E68`/`+0x2270`/`+0x2678`/`+0x2A80`/`+0x2E88`
  (stride `0x408`), encounter/stage index `+0x19D8` low dword (0 -> 5).
- Rejected: the 12/13-slot mode track as live mode, `+0xF238` as kills,
  `+0x3698` as melee kills, `+0x6ED8` as the only/current score slot,
  `+0x1540`'s per-encounter hashes as mode.
- Rejected as mode: `+0x1978` (the first Assault read 0 but the pre-boss
  Assault read 3; it tracks encounter progress, not mode), `+0x1540`
  (changes per encounter even for the same mode), and `+0xF230`/`+0xF238`
  (always 1 on board/results dumps and varying within one mode: Assault live
  reads 1, 2 and 3; Capture reads 2 and 4) plus `+0x1530` (per-encounter hash
  shared across modes).
- Out of scope by user decision: a live in-combat kill counter. Do not spend
  further captures on it; kills may only come from validated post-encounter
  component records.
- Corrected: the `+0x528..+0xB28` array (0x100 stride) is a persistent map-ID
  pool of unknown meaning, **not** recent-play history. Only `+0xB238`
  identifies the active map; array slots must not be used to infer visits.
- Open: active-mode pointer and runtime boss identity. Mode remains omitted.
  Boss text can be derived from confirmed `+0xB238` map→boss lookup (#40):
  Arcade->Bloater, Theater->Stalker, Resort Farm->Rattler Captain,
  Garage->Bloater, Stripmall->Seraphite Elite, Hospital Basement->Rat King.
  4 boss map hashes still need capture; Theater/infected-theater and Resort
  Farm/`super-slaver` are confirmed.

See `MODLOG.md` for the full evidence and exact offsets.

## Update rule

After **every** new capture:

1. Append findings to `discord-rpc/tlou2-diag/MODLOG.md`.
2. Copy the updated `MODLOG.md`, new dumps, new logs and new analysis scripts
   into this folder.
3. Update this README's status list if a field changes state.
4. Update the related GitHub issue(s) with a progress comment.
5. Commit and push the repo.
