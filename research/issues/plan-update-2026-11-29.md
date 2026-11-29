## Planned status layout updated by the user (2026-11-29)

The full No Return layout is now:

| Field | Template |
|---|---|
| Line 1 (`details`) | `Playing as "{character}"` |
| Line 2 (`state`) | `{location} · {mode} · {score}` |
| Large-image hover | `{location}` |
| Small-image hover | `{character}` |

`{kills}` is removed from the planned status line entirely. It is no longer a deliverable for #4, #5 or #6 and must not be rendered even at results screens. The component-record kill values already captured remain research evidence only.

`Fighting {Boss}` is also dropped: despite the user reporting Stalker in the Theater, no runtime boss identity hash was found in any dump or in the full 5,007 MB scan. `{mode}` remains unresolved as well. Both are omitted rather than inferred from the map.

Unknown parts are still omitted on their own; nothing is guessed or carried over from the previous encounter. Planning-board fallback remains `No Return · planning board`.

README and the archived planning notes have been updated to match.
