import importlib.util, json
p = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2_rpc.py"
spec = importlib.util.spec_from_file_location("rpc", p)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
cfg = m.load_config()
details = [
 "Santa Barbara - The Resort\nless than 1 sec\nChallenge MODERATE\nCollectibles 28\nSpeedrun WHOLE GAME\n\n[022B09030000001C00000000]",
 "Seattle Day 1 - Capitol Hill\nNew Game+ (Full Loadout) (3 hr 15 min 21 sec)\nChallenge GROUNDED+\nCollectibles 12\nSpeedrun WHOLE GAME\n\n[060A01030021000C00002DC9]",
 "COMPLETE\n1 hr 46 min 19 sec\nChallenge MODERATE (CHRONOLOGICAL)\nCollectibles 20\nSpeedrun WHOLE GAME\n\n[022EFF0300440014000018EB]",
]
for d in details:
    s = m.parse_save(d, cfg)
    a = m.build_activity(s, cfg)
    print("DIFF=", repr(s["difficulty"]), "MOD=", repr(s["modifiers"]), "PT=", s["playtime"])
    print("  details:", a.get("details"), "| state:", a.get("state"), "| ts:", a.get("timestamps"))
