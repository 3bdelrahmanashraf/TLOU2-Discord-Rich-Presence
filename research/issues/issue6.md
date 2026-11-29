## v1.2.0 status update (small placeholder step)

The approved minimal No Return step is shipped in v1.2.0:

- No Return is detected automatically from the save's trailing 12-byte struct in `params.json` (bytes 4-5 `00 80`; Story uses `00 00`). No picker, config change, save edit or memory read.
- The presence shows exactly `Playing NO RETURN` on the only text line, plus the `no_return` large image (hover `No Return`). No state line, no small image and no timer.
- `assets\no_return.png` is a real 512×512 PNG converted from the original 400×400 WebP. It still needs a manual upload to the Discord app under the key `no_return`; until then the status is text-only and never falls back to Story's `tlou2` art.
- The mode flag is part of the state key, so switching between Story and No Return saves updates the presence on the next poll. Story status and artwork are unchanged.
- README, source README, shipped README, Nexus page text, changelog, `DISCORD-ASSETS.txt`, progress chart and issue templates are updated. `dist\TLOU2-Discord-Rich-Presence-1.2.0.zip` is built and smoke-tested.

**The planned full No Return version is unchanged and still needed.** Operator, location, mode, kills and score are not implemented in v1.2.0; the memory resolver, snapshot validation, per-location/per-boss art and full status layout remain open here and in #2-#5. The release gates below still apply to that full version; this v1.2.0 step only closes the placeholder design/asset/doc items needed to ship the single large image.
