> **Plan update (2026-11-30):** `` is removed from the planned presence line. Normal encounters use `{location} · {mode}`; confirmed boss maps use `Fighting {Boss}`; planning board uses `No Return · planning board`. Score arrays/component records remain research evidence only.

# Current build: capture No Return memory snapshots

## Summary
Capture raw region snapshots on the current game build to confirm live No Return slots. This is the immediate RE blocker for current-build support.

## Depends on
- Universal No Return detection plan (#2)

## Constraints
- Read-only memory scanning only.
- No game modification, no save edits.
- No C: drive installs. Use existing tools in `G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag`.
- Operator cannot be changed on the same planning board; each operator comparison requires a fresh run.

## Capture plan
Use `dump_region.bat` (elevated) and label snapshots clearly.

### Minimum set
- `ellie_fresh` - fresh Ellie run, before first encounter
- `ellie_hunted_start` - Hunted encounter started
- `ellie_hunted_5kills` - same/another Hunted run after ~5 kills
- `abby_fresh` - fresh Abby run, before first encounter
- `abby_hunted_start` - Abby Hunted encounter started
- `abby_hunted_5kills` - Abby Hunted after ~5 kills

### Useful follow-ups
- Assault, Capture, Holdout, boss snapshots
- Score-change snapshots
- Encounter/location change snapshots

## What to diff
- `registry + 0x40` active skin slot / prefix mapping
- Unknown state hashes at `+0x50..+0x78`, `+0xF8`
- Score array fields: `+0x6ed8 total`, `+0x6edc encounter`, `+0x6ec8 grade`
- Kills/fired/hit/headshot candidates
- Mode/location/run-active candidates from semantic hash neighborhood

## Acceptance criteria
- [ ] Minimum snapshot set captured.
- [ ] Files stored in diag workspace with clear labels.
- [ ] Diffs recorded in `MODLOG.md`.
- [ ] Candidate fields classified as confirmed / probable / noise / unknown.
- [ ] No wrong slot promoted to "confirmed live" without at least two-state validation.