# The Last of Us Part II Remastered - modding plan (universal-modder recon)

Date: 2026-11-30
Sources: `um scan` (local, read-only), universal-modder `game-recon` skill,
PCGamingWiki, community loader pages, and the project's existing `MODLOG.md`.

## Install / identity

- Install: `G:\The Last of Us - Part II Remastered` (standalone/cracked copy).
  `um scan` reports `store: null`, `appid: null`; PCGamingWiki lists Steam appid
  `2531310` for the retail PC release.
- Binaries: `tlou-ii.exe` (63,592,568 bytes), `tlou-ii-l.exe` (63,823,984 bytes),
  `launcher.exe`; all PE x64, native, **not** managed (.NET/IL2CPP not present).
- Crash dumps in the save root are named
  `The Last of Us Part II-v1.0.10402.1014 ...mdmp`. PE `ProductVersion` is only
  `1.0`; use the dump string as the precise local build label:
  **v1.0.10402.1014**.
- Host: Windows 10.0.26200 x64, native (no WSL/translation). Game x64 on x64.

## Engine / runtime

- `um scan`: engine `native` / "Unknown native engine", confidence 10, evidence
  "no known engine signature".
- PCGamingWiki: **Naughty Dog Game Engine**; Direct3D 12; middleware Havok
  Physics, Bink Video 2, libscepad / Windows.Gaming.Input.
- No Unity, Godot, GameMaker, Unreal, or .NET signature in the game executables.
- D3D12 render path. ReShade addon API is available as a present/draw hook
  surface if an overlay is ever needed.

## Anti-cheat / online

- Single-player/offline only (PCGamingWiki taxonomy). `um scan` detected no
  anti-cheat.
- No live-service/PvP component in scope. Read-only runtime research and local
  ASI work stay inside universal-modder's safety rules.

## Loaders / mod folders

- `winmm.dll` = **Ultimate-ASI-Loader-x64 v7.7.0** (proxy DLL; confirms the
  `um scan` "ASI loader" signal).
- `modloader.asi` is present (ndmodloader family). Community install is
  `modloader.asi` + `winmm.dll` in the game root, with custom `.psarc` packages
  in `mods/`. Nexus: https://www.nexusmods.com/thelastofuspart2/mods/32
  PCGamingWiki documents the same layout.
- ReShade is installed.
- `mods/` already contains cosmetic `.psarc` files and a `disabled/` folder.
- Akane `.asi`/loader files are present for **dev-only** runtime dumps. They
  must never be bundled, shipped, or made a runtime dependency of the mod.

## Saves / config / logs

- Saves: `C:\Users\3bdelrahman\Documents\The Last of Us Part II\76561197960271872\savedata\`
  (PCGamingWiki template: `%USERPROFILE%\Documents\The Last of Us Part II\<user-id>\savedata\`).
- Slot files: `params.json`, encrypted `USR-DATA`, `ICN-ID`, backups.
- Config: `HKCU\SOFTWARE\Naughty Dog\The Last of Us Part II` (registry);
  `graphics-settings.txt` lives in the save root.
- Log: `C:\Users\3bdelrahman\Documents\The Last of Us Part II\The Last of Us Part II.log`.
- Crash dumps in the same folder expose the exact build string.

## Chosen route for this project

- **Shipped v1.2.0:** metadata-only Discord presence. No process reads, no
  writes, no mod-loader dependency. No Return is detected from the trailing
  12-byte struct in `params.json`: bytes 4-5 `00 80` = No Return, `00 00` =
  Story. Story source remains `params.json` + NTFS `USR-DATA` last access.
- **Full No Return (planned):** native read-only route via the existing dev-only
  ASI host, used only as a research instrument. Live memory captures validate
  each displayed field; the shipped mod must not depend on Akane or any loader.
  Display only values with 1:1 runtime evidence; omit unknown mode/boss
  identity. Boss text comes only from the confirmed `+0xB238` map->boss lookup.
- **Why:** native x64 with no official API and no managed runtime; the needed
  No Return values are in process memory, not in save metadata. The community
  route is proxy-DLL ASI + native hooks, so that is also the correct route for
  research. Discord presence itself can stay metadata-only.

## Lab / safety

- No save edits, no config/selection UX, no manual operator/encounter picker.
- Runtime dumps are read-only. Work/caches stay under
  `G:\The Last of Us - Part II Remastered\discord-rpc\...` and
  `discord-rpc\tlou2-gh-repo\research\`.
- If a future write test is ever needed, run `um backup create` on the save
  folder first. Not done: current work is strictly read-only.
- Pin build `v1.0.10402.1014`; use AOB/signatures, never absolute addresses.

## Unknowns to resolve first

1. Active mode slot: all tested offsets rejected; mode stays omitted from display.
2. Runtime boss identity: unresolved; not needed for map-derived boss text.
3. Four boss maps still need `+0xB238` hashes: Arcade, Garage, Stripmall,
   Hospital Basement.
4. TV Station: `894DC97508E0F34A` decodes to `tv-station` but was only seen in
   the `+0x528..+0xB28` map-ID pool, never as active `+0xB238`.
5. Discord asset `no_return` still needs manual upload.

## References

- `um scan "G:\The Last of Us - Part II Remastered" --json` -> archived as
  `research/tlou2_scan.json`.
- universal-modder Skills-only install: 13 skills including `game-recon`,
  `mod-any-game`, `reverse-engineering`, `fal-assets`.
- OpenCode 2 plugin: `um_run` + fal MCP (restart required to load in the
  current session; fal MCP only registers when `FAL_KEY` is set).
- https://www.pcgamingwiki.com/wiki/The_Last_of_Us_Part_II_Remastered
- https://www.nexusmods.com/thelastofuspart2/mods/32
