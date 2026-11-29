import os
import re
import sys

base = r"G:\The Last of Us - Part II Remastered\discord-rpc"
sys.path.insert(0, base)
import tlou2_rpc as m

cfg = m.load_config()

# Parse the checklist: lines are "  key   mission name".
check = os.path.join(base, "DISCORD-ASSETS.txt")
pairs = []
in_missions = False
for raw in open(check, encoding="utf-8"):
    line = raw.rstrip("\n")
    if line.startswith("BASE ART") or line.startswith("CHARACTER ART"):
        in_missions = False
    if line.startswith("JACKSON / PROLOGUE"):
        in_missions = True
    if not in_missions:
        continue
    match = re.match(r"^  ([a-z0-9_]+)\s{2,}(.+)$", line)
    if match:
        pairs.append((match.group(1), match.group(2).strip()))

print("checklist mission entries: %d" % len(pairs))
failures = []
for expected_key, label in pairs:
    mission = re.sub(r"\s*\((Ellie|Abby)\)\s*$", "", label)
    chapter = "Seattle Day 3" if expected_key == "the_farm_abby" else "Seattle Day 1"
    detail = "%s - %s\n1 hr 0 min 0 sec\nChallenge MODERATE\nCollectibles 1" % (chapter, mission)
    state = m.parse_save(detail, cfg)
    activity = m.build_activity(state, cfg)
    actual = state["mission_asset"]
    large = activity["assets"]["large_image"]
    large_text = activity["assets"].get("large_text")
    if actual != expected_key or large != expected_key or large_text != mission:
        failures.append((expected_key, mission, actual, large, large_text))

if failures:
    print("FAILURES:")
    for row in failures:
        print("  expected=%-24s mission=%-28s got=%-24s large=%-24s text=%r" % row)
else:
    print("all %d mission keys resolved correctly" % len(pairs))

# Fallback + special states.
for chapter_raw in ("COMPLETE", "NO CHAPTER NAMES", ""):
    detail = "%s\n1 hr 0 min 0 sec" % chapter_raw
    state = m.parse_save(detail, cfg)
    activity = m.build_activity(state, cfg)
    print("fallback %-18r -> asset=%r large=%r text=%r" % (
        chapter_raw, state["mission_asset"],
        activity["assets"]["large_image"], activity["assets"].get("large_text")))

print("mission table entries: %d" % len(m.MISSION_ASSETS))
