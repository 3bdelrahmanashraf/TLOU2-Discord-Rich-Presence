# Handoff prompt for Claude — TLOU2 Discord Rich Presence + No Return RE

Paste this whole file to Claude as the first message. Do **not** restart discovery from scratch: read the files listed below first, then continue from the stated state.

---

You are continuing work on **The Last of Us Part II Remastered (PC) Discord Rich Presence** mod and its reverse engineering for **No Return** support.

## 1. Hard constraints — do not violate these

- **v1.1.0 Story support is FINAL/shipped.** No code changes, version bump, packaging, or release until the No Return spec is explicitly approved by the user.
- **No Return status must be automatic.** No manual operator/encounter picker, no config/selection UX.
- **No Return RE is read-only process memory only.** No save edits. Never write to game saves.
- **Operator cannot be changed on the same No Return board.** Comparisons require fresh runs.
- **Story source remains `params.json` + NTFS `USR-DATA` last-access time.** Fields/art are final: chapter/subchapter, `Playing as "<character>"`, difficulty+modifiers, playtime, collectibles; one large mission image, small `ellie`/`abby`/`joel`; Discord app ID `1402372564365475861`; no buttons.
- **Auto-start remains `avrt.dll` proxy + `TLOU2DiscordRPC.asi`.** No ASI loader, no bundled Python runtime.
- **Akane is dev-only RE tooling.** Never bundle, ship, or depend on it.
- **No C: installs/caches.** All work stays under `G:\The Last of Us - Part II Remastered\discord-rpc\...`.
- **Nexus title rule:** `[center][size=6][b]The Last of Us Part II - Discord Rich Presence[/b][/size][/center]`.
- **No Return status layout:** Line 1 `Playing as "{character}"`; Line 2 `{location} · {mode} · {score}`; large hover = location, small hover = character. Kills and `Fighting {Boss}` are removed because no reliable runtime value was found. Omit unknown parts; never guess.
- **Universal/version-resilient plan comes first.** The current-build profile is a separate follow-up.
- Do not fake GitHub stars, co-authors, sponsorships, or accepted answers.

## 2. Repo / GitHub state

- Repo: `https://github.com/3bdelrahmanashraf/TLOU2-Discord-Rich-Presence` (renamed from lowercase `tlou2-discord-rich-presence`; local `origin` updated).
- Local clone: `G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-gh-repo`, branch `main`, clean, up to date at `75fbb7a` (merge of PR #36).
- `gh` authenticated as `3bdelrahmanashraf`; scopes: `gist`, `read:org`, `repo`, `workflow` (no `delete_repo`).
- Repo description: *Discord Rich Presence for The Last of Us Part II Remastered on PC - automatic Story status, with No Return support in development.*
- Topics: `tlou2`, `the-last-of-us-part-ii`, `discord-rich-presence`, `game-mod`, `pc-modding`, `python`, `windows`, `naughty-dog`.
- Added: MIT `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `.github/ISSUE_TEMPLATE/{bug_report.yml,feature_request.yml,config.yml}`, `.github/workflows/ci.yml`, README CI/license/Nexus badges.
- CI is green (Windows, Python 3.11, `py_compile` + JSON validation); latest runs `45465764339`, `45465481282`, `45423273059`, `45409385346` all success.
- `good first issue` label applied to #31 and #32.
- **Social preview still needs manual upload** — GitHub API endpoint returned 404. Upload `promo/TLOU2-Discord-RPC-promo-1280x720.png` (or the 1920×1080 variant) via repo Settings → Social preview.
- Secret-history scan found **no** secrets; no history rewrite was done. `config.json` contains only the public Discord app ID.
- Pushed commits of note: `407d23d`, `03842ff`, `ddbd275`, `b33e811`, `23f330d` (merge #35), `75fbb7a` (merge #36). PR branch commits: `dadfe71` (SECURITY.md), `56f77c7` (README badges).
- Character PNGs converted to real 512×512 RGBA and renamed to Discord asset keys; user uploaded them. Keys: `ellie`, `abby`, `joel`, `tommy`, `dina`, `lev`, `manny`, `mel`, `jesse`, `yara`, `marlene`, `bill`.

## 3. Issues / discussions state

- Issues #2–#32 track No Return universal plan, snapshots, current build, resolver, status/release, modes, characters, hideouts, bosses, levels, assets.
- Issue #33 (Story) created and closed as completed.
- All 33 issue bodies were cleaned: no `??`, `#TBD`, duplicate Source lines, or corrupted `\r\r\n`; verified `CLEAN`. Cleanup scripts: `tlou2-diag\fix_issue_text.py`, `debug_issue_diff.py`, `debug11.py`.
- Issue #34 (add SECURITY.md) was opened and auto-closed in **36 seconds** when PR #35 merged → Quickdraw.
- PR #35 `Add SECURITY.md and link it from CONTRIBUTING.md` merged with **zero reviews**.
- PR #36 `Add CI, license and Nexus badges to README` merged with **zero reviews**.
- Discussions enabled. Two Q&A FAQs created with accepted answers:
  - #37 `FAQ: ASI plugin vs standalone launcher`
  - #38 `FAQ: what No Return data is automatic?`
- **Achievement status:** only **Quickdraw** is showing on the profile. Pull Shark (2 merged PRs), YOLO (merge without review), Galaxy Brain (2 accepted answers) have qualifying events recorded but are not yet displayed — likely GitHub processing delay and/or filtering of self-merged PRs and self-accepted answers. Do not pursue more achievements unless the user explicitly asks.
- An external-repo PR route was started then abandoned per user ("forget it"). The empty fork `3bdelrahmanashraf/rust-anything` still exists because the token lacks `delete_repo`; user can delete manually. Do not recreate it.

## 4. Shipped v1.1.0 release facts

- Release asset replaced (not version-bumped) with the "less than 1 sec" fix.
- ZIP size 56,963 bytes; SHA-256 `2EBB5A6ED0EF92B1CC84F81F9ECE9C28EC8B6091D4C8146F5B6DE5AA3620467F`.
- Unknown/missing story mission keys fall back to `tlou2`; status text never breaks.

## 5. No Return RE findings (private, never publish)

Master notes: `G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\MODLOG.md` (never publish).
Design draft: `tlou2-diag\NO_RETURN_UNIVERSAL_PLAN.md`.

Key facts:

- Registry anchor: VA `0x14415aa30` / RVA `0x415aa30`, stride `0x18`.
- Score emitter `0x14039f4bb–0x14039f635`: `total+0x6ed8`, `encounter+0x6edc`, `grade+0x6ec8`, stride `0x408`.
- Kills emitter `0x1403a06f0–0x1403a08bc`: `kills+8`, `fired+0x10`, `hit+0x1c`, `headshot+0x20`.
- Level emitter `0x14039edd0–0x14039efb2`: `level_id = *[source+0x50]`.
- `score_global + 0x40` is the active skin slot; map by skin-name prefix, **not** a hardcoded hash. `+0x1D8` is **not** active operator.
- Fresh Ellie active skin: `C7B0F9AD15CF8832` / `ellie`. Fresh Abby: `550CDEBFE56C8265` / `abby-holster`.
- Script-native getter slots resolve to generic VM trampoline `0x7ff60b136270` (RVA `0x2e36270`) — getter disassembly is a dead end; use raw region dumps/state diffs.
- Raw save-struct byte scan is a dead end; FNV-1a 64-bit StringId scanning is preferred.
- Semantic hashes:
  - `rogue-get-player-character=1352EF2B4731BAB8`
  - `rogue-get-player-character-look=A43B4BC284B58694`
  - `rogue-get-overall-mode=7D8C15B0E602F4E8`
  - `rogue-get-run-active=AD5D475DF69EFD65`
  - `rogue-get-all-score-data=516C8542ED6AD1B4`
  - `rogue-get-most-recent-character=FE160BBBBCE6998A`
  - `rogue-get-run-structure=ACDF9E15E3CC7E30`
  - `rogue-player-in-encounter?=021D6E4114B8AC1C`
  - `track-rogue-encounter-score=E8035E04E1197D3C`
- Compatibility approach: tested build profiles + best-effort discovery/fingerprint/semantic hash + safe fallback; **never absolute addresses**.
- Wiki source for No Return data: `https://thelastofus.fandom.com/wiki/No_Return`.

## 6. No Return metadata readability (already documented in README)

**Readable from metadata/static data:** No Return vs Story save flag (`00 80` vs `00 00`), difficulty/playtime/collectibles, catalogues (12 operators, areas, 4 modes, 6 bosses, scoring rules), character/level IDs as FNV-1a StringIds, script registry getter names.

**Not readable from metadata (needs live memory):** active operator, current location/level/boss phase, overall mode, kills/targets/score, run-active/planning-board state, boss-phase text. Unknown values are omitted or fall back safely.

## 7. Current blockers

- No `region_*.txt` snapshots captured yet; game was not running at last check.
- Snapshots require an **elevated user-run `.bat`** because the game runs elevated.
- No PSARC extractor installed; `build\pc\main\world-rogue.psarc` (4.75 GB) not parsed.
- Social preview upload is manual (API 404).
- Achievement display pending/filtered as described above.

## 8. Exact next steps (in order)

1. If the user wants achievements revisited, ask first — current instruction was "forget it".
2. Manually set the social preview in GitHub Settings → Social preview with `promo/TLOU2-Discord-RPC-promo-1280x720.png` (or 1920×1080).
3. Capture current-build snapshots with `tlou2-diag\dump_region.bat`: `ellie_fresh`, `abby_fresh`, `*_hunted_start`, `*_hunted_5kills`, then Assault/Capture/Holdout/boss.
4. Diff snapshots, confirm stable live slots for mode/location/kills/score/target/boss/planning-board, update `MODLOG.md`, draft the current-build plan/profile.
5. Get No Return spec approval from the user **before** any implementation, docs/assets changes for No Return, version bump, packaging, or release.
6. After approval: implement guarded profile-driven resolver, update docs/assets, bump/package/release.

## 9. Key files

- Public repo README: `tlou2-gh-repo\README.md` (docs, No Return findings, metadata readability, stages tracker).
- `tlou2-gh-repo\DISCORD-ASSETS.txt`, `tlou2-gh-repo\CONTRIBUTING.md`, `tlou2-gh-repo\SECURITY.md`, `tlou2-gh-repo\.github\workflows\ci.yml`.
- Promo: `tlou2-gh-repo\promo\make_progress.py`, `progress-dark.svg`, `TLOU2-Discord-RPC-promo-1280x720.png`, `TLOU2-Discord-RPC-promo-1920x1080.png`.
- Private RE: `tlou2-diag\MODLOG.md`, `NO_RETURN_UNIVERSAL_PLAN.md`, `dump_region.bat`, `dump_region.py`, `issues\`, `create_noreturn_issues.py`, `fix_issue_text.py`.
- Character art source: `tlou2-diag\pngs\No Return\characters\512x512\`.

## 10. Style / operating notes

- Keep v1.1.0 untouched until approval.
- Prefer small, focused, docs-only changes for repo housekeeping.
- All issue/PR/discussion work has been done via `gh` CLI and GitHub GraphQL; browser is not signed into GitHub, so achievement detail fragments are not readable there.
- Never publish `MODLOG.md` or private RE details that could identify addresses/build internals beyond what is already in the public README.
