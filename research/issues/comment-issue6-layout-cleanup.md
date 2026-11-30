Issue-body layout/encoding audit completed across all 36 open issues (67 markdown tables).

- Structural check: every table has a valid separator row and a consistent column count. No malformed tables found.
- Fixed 20 issue bodies that contained mojibake from a code-page mismatch (`┬╖`/`├é┬╖` -> `·`, `ΓåÆ` -> `→`, `ΓÇö` -> `—`, etc.). Affected: #3, #4, #5, #6, #7, #8, #9, #10, #23, #24, #25, #26, #27, #28, #29, #30, #31, #32, #39, #40.
- Fixed the empty inline-code artifact in the plan-update banner by naming the removed field explicitly as `· {score}`.
- Removed stale score from planned status examples: mode rows now read `{location} · {mode}` and boss rows read `Fighting {Boss}` (no trailing separator).
- Corrected #39 to state that `Fighting {Boss}` is allowed only from a confirmed map→boss lookup (#40); kills remain removed.
- Verified after the edits via a byte-safe API read: 36 issues, 67 tables, 0 mojibake, 0 empty banner code spans, 0 table structure problems.

No data or detection decisions changed; this is formatting/documentation only.
