# v1.2.0 - No Return placeholder

Minimal first No Return step: automatic save-mode detection and a single-line `Playing NO RETURN` status with one large image. Full Story support is unchanged. The planned full No Return version is still needed and unchanged.

[![CI](https://github.com/3bdelrahmanashraf/TLOU2-Discord-Rich-Presence/actions/workflows/ci.yml/badge.svg)](https://github.com/3bdelrahmanashraf/TLOU2-Discord-Rich-Presence/actions/workflows/ci.yml)

## Quick setup

Upload `assets/no_return.png` from this repository to the Discord application (`1402372564365475861`) under the exact key `no_return`. Until it is uploaded, No Return shows text only and never falls back to the Story `tlou2` art. Story asset keys are unchanged.

ZIP SHA-256: `8C9EBC0B3573376DD879B81C01F87A0B91EE79A44F1726587ABD0DD08E0833A3`

## [1.2.0] - 2026-11-26

### Added
- Automatic No Return detection from the save's own metadata: the trailing
  12-byte struct in `params.json` has a mode flag at bytes 4-5 (`00 80` for
  No Return, `00 00` for Story). No picker, config change or save edit.
- A deliberately small No Return status: `Playing NO RETURN` on the only text
  line, with the `no_return` large image (hover: `No Return`) and no state line,
  no timestamps and no small image yet.
- `assets\no_return.png`: the placeholder art, kept as a real 512×512 RGB PNG
  that Discord accepts. The original 400×400 WebP is no longer bundled.
- `no_return` added to `DISCORD-ASSETS.txt`; the upload checklist is now 51 keys.

### Changed
- A missing `no_return` asset drops images entirely for that status instead of
  falling back to the Story `tlou2` art. The text line still works.
- The mode flag is part of the state key, so switching between a Story save and
  a No Return save updates the presence immediately.
- README, source README, Nexus page text, progress chart, security policy,
  contributing guide and issue templates updated for v1.2.0.

### Notes
- The `no_return` image must be uploaded manually to the Discord application
  (`1402372564365475861`) under Rich Presence → Art Assets. Until then, No
  Return shows text only; Story art and status are unchanged.
- This is a placeholder step, not full No Return support. Operator, location,
  mode, kills and score are still in development and are not guessed.




