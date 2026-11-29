# Current build: profile, validation, and memory spec

## Summary
Turn confirmed current-build snapshot findings into a build-specific profile and validation spec. This is the "current plan in another version" after the universal plan.

## Depends on
- Universal No Return detection plan (#TBD / issue 01)
- Current build snapshot capture (#TBD / issue 02)

## Deliverables
- `NO_RETURN_CURRENT_BUILD_PLAN.md` (or approved equivalent) in diag/repo design location.
- Current-build profile JSON draft.
- Field validation table.
- Fallback matrix.

## Current-build profile must include
- Build fingerprint (exe size, PE timestamp, SizeOfImage, optional version).
- Confirmed anchors/RVAs/offsets only where validated.
- Semantic hash anchors used for discovery.
- Active skin hash -> operator prefix mapping rules.
- Mode/location/boss hash maps or resolver rules.
- Score/kills/grade field offsets and types.
- Confidence/verification status per field.

## Validation rules
- Operator derived from skin prefix; no hardcoded single skin hash as "the operator".
- Kills/score/grade ranges sanity-checked.
- Mode/location hashes must resolve to known sets.
- Encounter-inactive state must not show stale encounter stats.
- Any invalid read => omit field / last known good by rule.

## Acceptance criteria
- [ ] Current-build fingerprint recorded.
- [ ] Confirmed live slots documented with evidence.
- [ ] Profile schema instance drafted for current build.
- [ ] Unknown/unconfirmed fields explicitly marked.
- [ ] Safe fallback behavior specified per field.
- [ ] Ready for implementation review; no code shipped yet.