import sys
sys.path.insert(0, r"G:\The Last of Us - Part II Remastered\discord-rpc")
import tlou2_rpc as m
cfg = m.load_config()
for detail in ["Seattle Day 3 - The Farm\n1 hr 0 min 0 sec", "Flashback - Tracking Lesson\n1 hr 0 min 0 sec", "Santa Barbara - The Beach\n1 hr 0 min 0 sec"]:
    s = m.parse_save(detail, cfg)
    a = m.build_activity(s, cfg)
    print("%-34s -> %-18s %s" % (detail.split("\n")[0], s["mission_asset"], a["assets"]["large_image"]))