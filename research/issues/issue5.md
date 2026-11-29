## v1.2.0 note

No memory resolver shipped in v1.2.0. The helper still reads only save metadata; it uses the `00 80` mode flag in `params.json` to publish the minimal `Playing NO RETURN` status with one large image.

All acceptance criteria here remain open for the planned full version. Nothing in v1.2.0 reads process memory, uses absolute addresses or guesses an operator, location, mode, kills or score. The guarded, profile-driven resolver is still required and the plan is unchanged.
