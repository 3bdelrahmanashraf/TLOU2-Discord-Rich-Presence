# Implement No Return memory resolver (guarded, profile-driven)

## Summary
Implement the No Return memory resolver after universal plan and current-build profile are approved. Code must be profile-driven, read-only, and safe on failure.

## Depends on
- Universal No Return detection plan (#TBD / issue 01)
- Current build profile and validation (#TBD / issue 03)

## Scope
- Add build fingerprinting.
- Add profile loading (shipped + mod-folder cache; no C: cache).
- Add layered resolver: profile -> signature -> semantic hash discovery -> fallback.
- Add read-only memory reader with bounds/type/range validation.
- Add No Return state model for operator, mode, location, kills, score, grade/targets as confirmed.

## Implementation constraints
- No memory writes.
- No absolute addresses.
- No blocking story path.
- No wrong status values; omit/fallback on validation failure.
- No Akane/bundled RE tooling/runtime.
- No ASI loader changes beyond existing architecture unless separately approved.
- Keep logs rate-limited and useful.

## Acceptance criteria
- [ ] Resolver returns validated fields or safe empty/partial result.
- [ ] Unknown build does not crash helper.
- [ ] Story v1.1.0 behavior unchanged.
- [ ] Offline fixture tests pass.
- [ ] Live smoke test on current build passes.
- [ ] Profile/cache written only in mod folder.
- [ ] Code and docs clearly mark No Return memory support as build-profile-based.