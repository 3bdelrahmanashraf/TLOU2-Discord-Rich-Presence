## Summary
Single tracking issue for **all Discord Developer App Rich Presence art assets** required by this mod (Story shipped + No Return planned).

Discord application: **1402372564365475861**  
https://discord.com/developers/applications/1402372564365475861/rich-presence/assets

Related: #2 #3 #4 #5 #6 #31 and individual No Return issues.

## Rules
- Asset keys must match exactly (lowercase, underscores/hyphens as listed).
- Missing keys fall back to `tlou2` (large) or character portrait/safe fallback where applicable; missing assets must never break status text.
- Large image hover: mission/location/boss name as defined by the status template.
- Small image hover: character/operator name.
- Story assets are required for v1.1.0. No Return assets are required before No Return ships.

## Status legend
- [ ] Not uploaded / not verified
- [x] Uploaded and verified in Discord Developer App

---

## 1. Base asset (Story + fallback)
- [x] `tlou2` — The Last of Us Part II box art / main fallback

## 2. Story small character portraits (shipped)
- [x] `ellie` — Ellie
- [x] `abby` — Abby
- [x] `joel` — Joel

## 3. Story mission large images (shipped, 46 keys)

### Jackson / Prologue - Ellie
- [x] `prologue` — Prologue
- [x] `waking_up` — Waking Up
- [x] `the_overlook` — The Overlook
- [x] `patrol` — Patrol
- [x] `the_horde` — The Horde
- [x] `the_chalet` — The Chalet
- [x] `packing_up` — Packing Up

### Seattle Day 1 - Ellie
- [x] `the_gate` — The Gate
- [x] `downtown` — Downtown
- [x] `eastbrook_elementary` — Eastbrook Elementary
- [x] `capitol_hill` — Capitol Hill
- [x] `channel_13` — Channel 13
- [x] `the_tunnels` — The Tunnels
- [x] `the_theatre` — The Theatre
- [x] `the_birthday_gift` — The Birthday Gift

### Seattle Day 2 - Ellie
- [x] `hillcrest` — Hillcrest
- [x] `finding_strings` — Finding Strings
- [x] `the_seraphites` — The Seraphites
- [x] `st_marys_hospital` — St Mary's Hospital

### Seattle Day 3 - Ellie
- [x] `road_to_the_aquarium` — Road to the Aquarium
- [x] `the_flooded_city` — The Flooded City
- [x] `infiltration` — Infiltration

### The Park - Ellie
- [x] `tracking_lesson` — Tracking Lesson

### Seattle Day 1 - Abby
- [x] `the_stadium` — The Stadium
- [x] `on_foot` — On Foot
- [x] `the_forward_base` — The Forward Base
- [x] `the_aquarium` — The Aquarium
- [x] `hostile_territory` — Hostile Territory
- [x] `winter_visit` — Winter Visit
- [x] `the_forest` — The Forest
- [x] `the_coast` — The Coast
- [x] `return_to_the_coast` — Return to the Coast

### Seattle Day 2 - Abby
- [x] `the_shortcut` — The Shortcut
- [x] `the_descent` — The Descent
- [x] `ground_zero` — Ground Zero
- [x] `return_to_the_aquarium` — Return to the Aquarium

### Seattle Day 3 - Abby
- [x] `the_marina` — The Marina
- [x] `the_island` — The Island
- [x] `the_escape` — The Escape
- [x] `the_confrontation` — The Confrontation

### The Farm
- [x] `the_farm` — The Farm (shared key)

### Santa Barbara
- [x] `2425_constance` — 2425 Constance
- [x] `pushing_inland` — Pushing Inland
- [x] `the_resort` — The Resort
- [x] `the_beach` — The Beach

### Epilogue
- [x] `epilogue` — Epilogue

---

## 4. No Return small operator portraits (planned)
Reuse existing portraits where available; verify all 12 operators have Discord assets before No Return ships.

- [x] `ellie` — Ellie (existing)
- [x] `abby` — Abby (existing)
- [x] `joel` — Joel (existing)
- [x] `tommy` — Tommy
- [x] `dina` — Dina
- [x] `lev` — Lev
- [x] `manny` — Manny
- [x] `mel` — Mel
- [x] `jesse` — Jesse
- [x] `yara` — Yara
- [x] `marlene` — Marlene
- [x] `bill` — Bill

## 5. No Return large location images (planned)
Source: https://thelastofus.fandom.com/wiki/No_Return

- [ ] `nr-brewery` — Brewery
- [ ] `nr-forest` — Forest
- [ ] `nr-gas-station` — Gas Station
- [ ] `nr-gondola-station` — Gondola Station
- [ ] `nr-hardware-store` — Hardware Store
- [ ] `nr-hospital` — Hospital
- [ ] `nr-houses` — Houses
- [ ] `nr-jackson` — Jackson
- [ ] `nr-logging-camp` — Logging Camp
- [ ] `nr-motel-lobby` — Motel Lobby
- [ ] `nr-nest` — Nest
- [ ] `nr-office-1f` — Office 1F
- [ ] `nr-office-2f` — Office 2F
- [ ] `nr-overlook` — Overlook
- [ ] `nr-overpass` — Overpass
- [ ] `nr-resort` — Resort
- [ ] `nr-restaurant` — Restaurant
- [ ] `nr-school` — School
- [ ] `nr-shipping-yard` — Shipping Yard
- [ ] `nr-state-street` — State Street
- [ ] `nr-subway-station` — Subway Station
- [ ] `nr-supermarket` — Supermarket
- [ ] `nr-streets` — Streets
- [ ] `nr-tv-station` — TV Station

## 6. No Return hideout large images (planned)
- [ ] `hideout-ellie` — Ellie Hideout (Movie Theater maintenance room)
- [ ] `hideout-abby` — Abby Hideout (Abandoned Aquarium 2nd floor)

## 7. No Return boss large images (planned)
Boss phase status text: `Fighting {Boss}` where applicable.

- [ ] `nr-boss-arcade` — Arcade Bloater
- [ ] `nr-boss-theater` — Theater Infestation
- [ ] `nr-boss-resort-farm` — Resort Farm Rattler Captain
- [ ] `nr-boss-garage` — Garage Bloater
- [ ] `nr-boss-stripmall` — Stripmall Seraphite Elite
- [ ] `nr-boss-hospital-basement` — Hospital Basement Rat King

---

## Verification checklist
- [x] All shipped story keys are uploaded/verified in Discord Dev App.
- [ ] All No Return keys are finalized before implementation ships.
- [ ] All No Return keys uploaded/verified before release.
- [ ] Fallback behavior confirmed for missing keys (`tlou2` / portrait).
- [ ] `DISCORD-ASSETS.txt` / docs updated when keys change.