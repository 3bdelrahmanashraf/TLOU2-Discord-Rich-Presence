import json
import os

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\tmp"
SRC = os.path.join(HERE, "fixed_issue_bodies")
OUT = os.path.join(HERE, "api_payloads")
os.makedirs(OUT, exist_ok=True)

NUMS = [40, 39, 32, 31, 30, 29, 28, 27, 26, 25, 24, 23, 10, 9, 8, 7, 6, 5, 4, 3]
for n in NUMS:
    body = open(os.path.join(SRC, f"issue{n}.md"), encoding="utf-8").read()
    payload = {"body": body}
    with open(os.path.join(OUT, f"issue{n}.json"), "w", encoding="ascii") as f:
        json.dump(payload, f, ensure_ascii=True)
print("payloads:", len(NUMS))
