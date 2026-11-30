## Summary
Master checklist for No Return levels/areas, hideouts, and bosses. Track data identification, Discord Developer App asset upload status, and runtime detection status.

Source: https://thelastofus.fandom.com/wiki/No_Return
Related: #2, #3, #4, #5, #6, #39 (phase tracking), and individual No Return issues.

## Status legend
- **Data ID**: hash/name/address/source identified
- **Discord asset**: uploaded and named correctly in Discord Developer App
- **Runtime**: detected and shown correctly in presence

## Planned status line (updated 2026-11-30)
- Line 1: `Playing as "{character}"`
- Line 2: `{location} · {mode}` (omit unknown parts); confirmed boss maps: `Fighting {Boss}`; planning board: `No Return · planning board`
- **Large image = map/location** (Discord asset key per map/boss). Large hover = location name.
- Small image = character. Small hover = character name.
- **Kills and score removed** from the status line by user decision; score arrays remain research evidence only.
- **`Fighting {Boss}`** only from the confirmed 1:1 map→boss lookup (#40); never infer a boss from an unconfirmed map. Runtime boss identity remains unresolved.

## Runtime map identity (confirmed slot `+0xB238`)
`+0xB238` holds FNV1a of the current map name. It is constant within a map, changes across maps, and persists at the results screen. Use it as the large-image selector once mapped.

| Map (display) | Hash | Decoded | Large-image key | Discord asset | Notes |
|---|---|---|---|---:|---|
| Jackson | `EBF58F494A7501A6` | `jackson` | `nr-jackson` | TODO | |
| Hospital | `B54C5D3E3853F133` | `hospital` (variant) | `nr-hospital` | TODO | Re-confirmed 2026-11-30 (Assault, Dina) |
| Logging Camp | `ECC71E9F8DA61CF0` | `logging-camp` (variant) | `nr-logging-camp` | TODO | |
| Streets | `29EF30DB2D305A17` | user ground truth, re-confirmed 2026-11-30 (Dina) | `nr-streets` | TODO | Distinct from State Street (separate `+0xB238` hashes from user-reported maps) |
| Gas Station | `C1B4574FE7B02E1B` | user ground truth | `nr-gas-station` | TODO | Confirmed 2026-11-30, Capture, Ellie; re-confirmed Assault, Jesse |
| State Street | `362FD33B64553DB0` | user ground truth | `nr-state-street` | TODO | Confirmed 2026-11-30, Holdout, Ellie; re-confirmed Holdout, Dina |
| Supermarket | `AC6AD481438C9064` | user ground truth | `nr-supermarket` | TODO | Confirmed 2026-11-30, Hunted, Dina |
| Resort | `F212577D0893DE4C` | user ground truth | `nr-resort` | TODO | Confirmed 2026-11-30, Assault, Dina; hash undecoded from strings; encounter area, not Resort Farm boss |
| Shipping Yard | `3DEE6CB26FC774FF` | user ground truth | `nr-shipping-yard` | TODO | Hash not decoded from strings |
| Theater / infected-theater | `728547A3A517790D` | `infected-theater` | `nr-boss-theater` (TBD) | TODO | Boss map; user reported Stalker, identity unresolved |
| Hardware Store | `C3AC1A5D82CFFD39` | `hardware` (`EXE:hardware`) | `nr-hardware-store` | TODO | Confirmed 2026-11-30 at encounter start + score screen; re-confirmed Hunted, Jesse |
| Office 2F | `E4673501293E5E42` | user ground truth, source string undecoded | `nr-office-2f` | TODO | Confirmed 2026-11-30 (Hunted, Jesse); previously an undecoded pool slot at `+0x828` |

**Map-ID array — corrected 2026-11-30:** `+0x528`, `+0x628`, ... `+0xB28`
(0x100 stride) hold a persistent set of map IDs whose meaning is unknown. They
are **not** recent-play history and must not be used to infer which maps were
visited. `894DC97508E0F34A` = FNV1a(`tv-station`) appeared in every inspected
run at a different offset and has **never** been in the active `+0xB238` slot.
`E4673501293E5E42` was confirmed as Office 2F by an active `+0xB238` run on
2026-11-30, but its presence in the array still does not imply a visit.
Only `+0xB238` selects the active map/large image.

**Rule:** every new map encounter must record: map name, hash, dump label, decoded string (or "undecoded"), and planned large-image key.

## Checklist
| Location | Type | Planned asset key | Data ID | Discord asset | Runtime | Notes |
|---|---|---|---:|---:|---:|---|
| Brewery | Encounter area | `nr-brewery` | TODO | TODO | TODO | Fallback `tlou2` |
| Forest | Encounter area | `nr-forest` | TODO | TODO | TODO | Fallback `tlou2` |
| Gas Station | Encounter area | `nr-gas-station` | `C1B4574FE7B02E1B` | TODO | TODO | Confirmed 2026-11-30 (Capture, Ellie; re-confirmed Assault, Jesse); large image key planned |
| Gondola Station | Encounter area | `nr-gondola-station` | TODO | TODO | TODO | Fallback `tlou2` |
| Hardware Store | Encounter area | `nr-hardware-store` | `C3AC1A5D82CFFD39` | TODO | TODO | Hash confirmed 2026-11-30 (Assault, Ellie); re-confirmed Hunted, Jesse; large image key planned |
| Hospital | Encounter area | `nr-hospital` | `B54C5D3E3853F133` | TODO | TODO | `hospital` (variant decode); re-confirmed 2026-11-30 (Assault, Dina) |
| Houses | Encounter area | `nr-houses` | TODO | TODO | TODO | Fallback `tlou2` |
| Jackson | Encounter area | `nr-jackson` | `EBF58F494A7501A6` | TODO | TODO | `jackson` (decoded) |
| Logging Camp | Encounter area | `nr-logging-camp` | `ECC71E9F8DA61CF0` | TODO | TODO | `logging-camp` (decoded) |
| Motel Lobby | Encounter area | `nr-motel-lobby` | TODO | TODO | TODO | Fallback `tlou2` |
| Nest | Encounter area | `nr-nest` | TODO | TODO | TODO | Fallback `tlou2` |
| Office 1F | Encounter area | `nr-office-1f` | TODO | TODO | TODO | Fallback `tlou2` |
| Office 2F | Encounter area | `nr-office-2f` | `E4673501293E5E42` | TODO | TODO | Confirmed 2026-11-30 (Hunted, Jesse); label from user ground truth, source string undecoded |
| Overlook | Encounter area | `nr-overlook` | TODO | TODO | TODO | Fallback `tlou2` |
| Overpass | Encounter area | `nr-overpass` | TODO | TODO | TODO | Fallback `tlou2` |
| Resort | Encounter area | `nr-resort` | `F212577D0893DE4C` | TODO | TODO | Hash confirmed 2026-11-30 (Assault, Dina); distinct from Resort Farm boss map |
| Restaurant | Encounter area | `nr-restaurant` | TODO | TODO | TODO | Fallback `tlou2` |
| School | Encounter area | `nr-school` | TODO | TODO | TODO | Fallback `tlou2` |
| Shipping Yard | Encounter area | `nr-shipping-yard` | `3DEE6CB26FC774FF` | TODO | TODO | Name from user ground truth, hash undecoded from strings |
| Subway Station | Encounter area | `nr-subway-station` | TODO | TODO | TODO | Fallback `tlou2` |
| Supermarket | Encounter area | `nr-supermarket` | `AC6AD481438C9064` | TODO | TODO | Hash confirmed 2026-11-30 (Hunted, Dina); large image key planned |
| Streets | Encounter area | `nr-streets` | `29EF30DB2D305A17` | TODO | TODO | Re-confirmed 2026-11-30 (Assault, Dina); distinct from State Street `362FD33B64553DB0` |
| State Street | Encounter area | `nr-state-street` | `362FD33B64553DB0` | TODO | TODO | Hash confirmed 2026-11-30 (Holdout, Ellie); re-confirmed (Holdout, Dina) |
| TV Station | Encounter area | `nr-tv-station` | TODO | TODO | TODO | `894DC97508E0F34A` decodes to `tv-station` but has only appeared in the `+0x528..+0xB28` map-ID array; no active `+0xB238` observation, so Data ID stays TODO |
| Ellie Hideout (Movie Theater maintenance room) | Hideout | `hideout-ellie` | `8B579F47592E5421` | TODO | TODO | Hub `+0x58` = `t2r-theater-hub` (Ellie-aligned) |
| Abby Hideout (Abandoned Aquarium 2nd floor) | Hideout | `hideout-abby` | `453772ACDC7E118F` | TODO | TODO | Hub `+0x58` = `t2r-aquarium-hub` (Abby-aligned) |
| Arcade (Bloater) | Boss | `nr-boss-arcade` | TODO | TODO | TODO | Boss name confirmed by user; map hash TBD; see #25 #40 |
| Theater (Stalker) | Boss | `nr-boss-theater` | `728547A3A517790D` | TODO | TODO | `infected-theater`; boss name confirmed by user; see #26 #40 |
| Resort Farm (Rattler Captain) | Boss | `nr-boss-resort-farm` | `1A899F927CA630C0` (`super-slaver`) | TODO | TODO | Boss map hash confirmed 2026-11-30 (`region_resort_farm_rattler_boss_live`); boss name confirmed by user; see #27 #40 |
| Garage (Bloater) | Boss | `nr-boss-garage` | TODO | TODO | TODO | Boss name confirmed by user; map hash TBD; see #28 #40 |
| Stripmall (Seraphite Elite) | Boss | `nr-boss-stripmall` | TODO | TODO | TODO | Boss name confirmed by user; map hash TBD; see #29 #40 |
| Hospital Basement (Rat King) | Boss | `nr-boss-hospital-basement` | TODO | TODO | TODO | Boss name confirmed by user; map hash TBD; see #30 #40 |

## Rules
- Large image hover shows location name.
- Missing/unknown assets fall back to `tlou2`.
- Boss text is allowed only from a confirmed 1:1 map→boss lookup (#40); never infer from an unconfirmed map. Otherwise omit.
- No wrong location; omit/fallback on validation failure.

## Acceptance criteria
- [ ] All locations have confirmed data identifiers or explicit TBD.
- [ ] All asset keys finalized and documented.
- [ ] Discord Developer App assets uploaded/verified.
- [ ] Runtime detection validated per location/boss/hideout.
