import sys
sys.path.insert(0, r"G:\The Last of Us - Part II Remastered\discord-rpc")
import tlou2_rpc as m
keys = list(m.MISSION_ASSETS.values()) + list(m.MISSION_ASSET_OVERRIDES.values())
print("COUNT", len(keys))
for k in keys:
    print(k)