# Universal No Return detection plan (version-resilient)

## Summary
Define a version-resilient architecture for future No Return support so the mod does not depend on one game's absolute memory layout. This is a design/spec issue, not a shipping implementation.

## Background
- v1.1.0 story support is shipped and metadata-only (`params.json` + `USR-DATA` last access). It must remain unchanged.
- No Return operator/encounter/score/kills are not exposed in save metadata; live values require read-only process memory.
- Current RE findings are build-specific and documented as research-only. A game update can move RVAs/offsets.

## Goals
- Support No Return through **tested build profiles + best-effort discovery + safe fallback**.
- Never show wrong operator/location/mode/kills/score.
- Keep story behavior unaffected.
- Keep all work/cache in mod folder; no C: drive installs/caches.

## Non-goals
- Guarantee compatibility with every unknown future build.
- Memory writes, hooks, save edits, gameplay modification.
- Manual operator/encounter picker or config selection UI.
- Bundling Akane or any dev-only RE tooling.
- Version bump/release before spec approval and implementation validation.

## Proposed design
### Build fingerprint
- Identify build by exe size, PE timestamp, `SizeOfImage`, optional file/product version.
- Log fingerprint; no personal data.

### Layered resolution
1. **Tested profile** - fingerprinted profile with validated RVAs/offsets/signatures.
2. **Signature discovery** - pattern-scan for stable code/data anchors.
3. **Semantic hash discovery** - locate script-native registry by known FNV-1a name hashes and validate 0x18-stride structure.
4. **Safe fallback** - omit unknown live fields; never guess.

### Validation
- All reads from `module_base + resolved_rva`.
- Validate skin/mode/location hashes against known sets/prefixes.
- Validate score/grade/kills ranges and state transitions.
- On failure: keep last known good briefly, then omit unknown field.

### Profile format/cache
- Data-only JSON profiles.
- Shipped profiles in package; discovered unverified cache in mod folder (not `%LOCALAPPDATA%`).

## Acceptance criteria
- [ ] Universal plan/spec document approved.
- [ ] Profile schema defined.
- [ ] Fingerprint fields defined.
- [ ] Resolver layers and validation rules defined.
- [ ] Fallback behavior defined.
- [ ] Offline snapshot test strategy defined.
- [ ] Current-build work split into a separate issue/spec.