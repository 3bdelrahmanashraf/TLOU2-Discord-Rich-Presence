## New Capture evidence: Logging Camp / Jesse

- User ground truth: **Logging Camp, Capture**, playing Jesse.
- Read-only region dump confirms active map `+0xB238` =
  `ECC71E9F8DA61CF0` (`logging-camp`) and operator `+0x40` =
  `40374FCFF5721B81` (`jesse-player`).
- This is the second Capture sample (the first was Gas Station/Ellie). No
  active-mode slot was validated; `+0xF230`/`+0xF238` remain rejected (see
  #39).
- Dump, dumper log and cue status archived; MODLOG updated and pushed.
