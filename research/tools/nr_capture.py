"""Passive capture of save metadata changes during a No Return run.

Reads only params.json / USR-DATA timestamps. No game memory, no writes to saves.
Run in background, play a run, then stop it. Log goes to nr_capture.log.
"""
import datetime
import json
import os
import time

ROOT = r"C:\Users\3bdelrahman\Documents\The Last of Us Part II\76561197960271872\savedata"
LOG = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\nr_capture.log"
INTERVAL = 1.0


def snapshot():
    out = {}
    try:
        names = os.listdir(ROOT)
    except OSError:
        return out
    for name in names:
        d = os.path.join(ROOT, name)
        if not name.upper().startswith("SAVEFILE") or not os.path.isdir(d):
            continue
        p = os.path.join(d, "params.json")
        if not os.path.isfile(p):
            continue
        try:
            with open(p, "rb") as fh:
                raw = fh.read()
        except OSError:
            continue
        try:
            atime = os.path.getatime(os.path.join(d, "USR-DATA"))
        except OSError:
            atime = None
        out[name] = (raw, atime)
    return out


def describe(raw, atime, slot, ts):
    try:
        data = json.loads(raw.decode("utf-8", "replace"))
    except Exception:
        data = {}
    detail = str(data.get("detail", "") or "")
    return (
        "%s  slot=%s  atime=%s\n"
        "  title=%r  subTitle=%r\n"
        "  detail:\n%s\n"
        % (ts, slot, atime, data.get("title", ""), data.get("subTitle", ""),
           "\n".join("    | " + line for line in detail.split("\n")))
    )


def main():
    prev = {}
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("\n\n=== capture started %s ===\n" % datetime.datetime.now())
        fh.flush()
        while True:
            cur = snapshot()
            for slot in sorted(cur):
                raw, atime = cur[slot]
                old = prev.get(slot)
                if old is None or old[0] != raw or old[1] != atime:
                    ts = datetime.datetime.now().strftime("%H:%M:%S")
                    fh.write(describe(raw, atime, slot, ts))
                    fh.flush()
            prev = cur
            time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
