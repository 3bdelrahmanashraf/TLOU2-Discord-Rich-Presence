## Universal-modder recon archived

Installed the OpenCode 2 plugin with the requested command
`opencode plugin add 'github:rehan-remade/universal-modder#main::path:plugins/opencode'`
(um tool + fal MCP). Skills were added separately with Skills only (13 skills
under `.agents/skills/`).

- `um` CLI: universal-modder 0.2.0 at upstream commit `a34eae7`. Plugin config
  points at the local `um.exe`; `um_run` and fal MCP need an OpenCode restart to
  load in this session. CLI recon worked immediately.
- All config/cache/data/state, npm, uv and UM_HOME paths are redirected under
  `discord-rpc/`. The first KB search made a small C: KB cache before UM_HOME
  was set; no game files, saves or mod artifacts were changed.
- `um kb search` found no TLOU2 / Naughty Dog field note. The project recon is
  the field note.
- Read-only `um scan`: native x64 / Unknown native engine (confidence 10), no
  anti-cheat, no managed runtime. Loader = `winmm.dll` Ultimate-ASI-Loader-x64
  7.7.0; `modloader.asi`, ReShade and `mods/` `.psarc` packages are present.
  Local build: v1.0.10402.1014.
- Route pinned: v1.2.0 stays metadata-only. Full No Return stays read-only
  native research with only 1:1 validated fields displayed; no Akane in the
  shipped mod, no manual picker, no save edits. Active mode and runtime boss
  identity remain omitted.
- Archived: `research/MODDING_PLAN.md`,
  `research/UNIVERSAL_MODDER_SETUP.md`, `research/tlou2_scan.json` (UTF-8),
  this comment snapshot and the append script. MODLOG updated. No detection
  decision changed; next captures still prioritize TV Station as active
  `+0xB238`, the four missing boss hashes, and same-map mode contrasts.
