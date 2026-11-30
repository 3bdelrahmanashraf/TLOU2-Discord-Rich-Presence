# universal-modder setup on this machine (OpenCode 2)

Date: 2026-11-30. Goal: use the repo's tools/skills without writing installs or
caches under C:.

## What was installed

- OpenCode CLI: `C:\Users\3bdelrahman\AppData\Local\Programs\@opencode-aidesktop\resources\opencode-cli.exe`
  (v2.2.6). It is bundled with the desktop app and is not on PATH by default.
- OpenCode 2 plugin, installed with the exact command:
  `opencode plugin add 'github:rehan-remade/universal-modder#main::path:plugins/opencode'`
  - Adds the `um_run` tool and the fal MCP server (fal MCP only when `FAL_KEY`
    is set and no `fal` server is configured).
  - Does **not** add skills; those were added separately with Skills only.
  - Config entry was patched to use the Windows CLI explicitly:
    `options.command = G:\The Last of Us - Part II Remastered\discord-rpc\uv-xdg\bin\um.exe`
    because the repo's `bin/um` is a bash script.
- `um` CLI: `uv tool install git+https://github.com/rehan-remade/universal-modder`
  installed universal-modder 0.2.0 at the pinned upstream commit
  `a34eae75732d7fd5e7810abde188063e72829525`.
- Skills: `npx skills add https://github.com/rehan-remade/universal-modder -a opencode -s '*' --copy -y`
  installed 13 skills under `.agents/skills/` in the workspace. OpenCode
  detected the new `blitz3d-decomp` skill live; the other 12 were already
  available from the earlier skill set.

## Redirected paths (no C: installs/caches)

Set these before running `opencode` or `um` from a shell:

```powershell
$base = "G:\The Last of Us - Part II Remastered\discord-rpc"
$env:XDG_CONFIG_HOME = "$base\opencode-xdg\config"
$env:XDG_CACHE_HOME  = "$base\opencode-xdg\cache"
$env:XDG_DATA_HOME   = "$base\opencode-xdg\data"
$env:XDG_STATE_HOME  = "$base\opencode-xdg\state"
$env:npm_config_cache = "$base\opencode-xdg\npm-cache"
$env:npm_config_prefix = "$base\opencode-xdg\npm-prefix"
$env:UV_CACHE_DIR    = "$base\uv-xdg\cache"
$env:UV_TOOL_DIR     = "$base\uv-xdg\tools"
$env:UV_TOOL_BIN_DIR = "$base\uv-xdg\bin"
$env:UM_HOME         = "$base\um-home"
$env:PATH            = "$base\uv-xdg\bin;$env:PATH"
```

Resulting plugin config:
`G:\The Last of Us - Part II Remastered\discord-rpc\opencode-xdg\config\opencode\opencode.json`

Note: the first `um kb search` before `UM_HOME` was set created a small cache at
`C:\Users\3bdelrahman\.universal-modder\kb`. Future runs use `UM_HOME` above.
No game files, saves, or mod artifacts were changed.

## Verification

- `opencode --version` (via bundled CLI) -> `opencode v2.2.6`
- `um --version` -> `universal-modder 0.2.0`
- `um scan --list` -> installed games found; TLOU2 is a standalone folder, not
  in a store library on this machine.
- `um scan "G:\The Last of Us - Part II Remastered" --json` -> read-only report,
  archived in the GitHub repo as `research/tlou2_scan.json`.
- `um kb search "naughty dog"` and `um kb search "tlou"` -> no field note yet;
  this project's recon is now written in `MODDING_PLAN.md`.

## Session note

The current OpenCode session was started before the plugin was installed, so
`um_run` may not appear as a tool until OpenCode is restarted. The `um` CLI is
available immediately and was used directly for all recon in this pass.
