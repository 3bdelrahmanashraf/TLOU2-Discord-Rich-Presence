> **Plan update (2026-11-30):** `· {score}` is removed from the planned presence line. Normal encounters use `{location} · {mode}`; confirmed boss maps use `Fighting {Boss}`; planning board uses `No Return · planning board`. Score arrays/component records remain research evidence only.

# No Return status, art, docs, and release readiness

## Summary
Once No Return live fields are reliably resolved, integrate them into Discord presence, assets, docs, and release process. No release until approved.

## Depends on
- No Return memory resolver implementation (#5)

## Status layout (planned, updated 2026-11-29)
- Line 1: `Playing as "{character}"`
- Line 2: `{location} · {mode}` (omit unknown parts)
- Large image hover: `{location}`
- Small image hover: `{character}`
- Kills and `Fighting {Boss}` are removed from the status line: no reliable runtime value was found. Boss encounters use boss name if known.
- Planning board/no encounter: `No Return · planning board` or approved equivalent.

## Art/tasks
- Large image keys per location/boss.
- [x] Small operator portrait keys - 12 operators uploaded/verified in Discord Developer App (512x512 PNG).
- Fallback to `tlou2` + character portrait.
- Update `DISCORD-ASSETS.txt` and upload checklist.

## Docs/tasks
- Update README No Return section from "in development" to actual shipped state only when true.
- Add build/profile compatibility notes.
- Update progress chart and changelog.
- Add troubleshooting for unknown build/profile fallback.

## Release gates
- [ ] Spec approved.
- [ ] Current build validated.
- [ ] Offline tests pass.
- [ ] Live smoke tests pass (Ellie/Abby, Hunted, Assault/Capture/Holdout, boss, planning board).
- [ ] No wrong-value cases observed in smoke tests.
- [ ] Art keys/fallbacks verified.
- [ ] Docs/changelog/package updated.
- [ ] Version bump decided/approved (v1.2.0 only proposed until approved).
- [ ] Nexus/GitHub release prepared after approval.
