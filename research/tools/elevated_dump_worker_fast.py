"""Second cue-driven read-only dumper, isolated cue folder for parallel region dumps.

Same behaviour as elevated_dump_worker.py but watches cues_fast\\*.cue and
writes cue_<label>.status into the main diag folder. Never writes to the game.
"""
import ctypes
import datetime
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CUES = os.path.join(HERE, "cues_fast")
DONE = os.path.join(HERE, "cues_done_fast")
WORKLOG = os.path.join(HERE, "elevated_worker_fast.log")
PY = sys.executable
POLL = 0.5


def log(msg):
    with open(WORKLOG, "a", encoding="utf-8") as fh:
        fh.write("%s  %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg))


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def process(cue_path):
    name = os.path.basename(cue_path)[:-4]
    try:
        with open(cue_path, encoding="utf-8") as fh:
            raw = fh.read().strip().lower()
    except Exception:
        raw = "region"
    mode = raw.split()[0] if raw else "region"
    results = []
    try:
        if mode in ("region", "both"):
            rc = subprocess.run(
                [PY, os.path.join(HERE, "dump_region.py"), name], cwd=HERE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900,
            )
            with open(os.path.join(HERE, "dump_%s.log" % name), "w", encoding="utf-8", errors="replace") as fh:
                fh.write(rc.stdout)
            results.append("region=%d" % rc.returncode)
        if mode in ("scan", "both"):
            rc = subprocess.run(
                [PY, os.path.join(HERE, "nr_scan.py"), name], cwd=HERE,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900,
            )
            with open(os.path.join(HERE, "nr_scan_%s.log" % name), "w", encoding="utf-8", errors="replace") as fh:
                fh.write(rc.stdout)
            results.append("scan=%d" % rc.returncode)
        status = "OK " + " ".join(results)
    except Exception as exc:
        status = "ERROR %s: %s" % (type(exc).__name__, exc)
    with open(os.path.join(HERE, "cue_%s.status" % name), "w", encoding="utf-8") as fh:
        fh.write(status + "\n")
    os.replace(cue_path, os.path.join(DONE, name + ".cue.done"))
    log("cue %s mode=%s -> %s" % (name, mode, status))


def main():
    os.makedirs(CUES, exist_ok=True)
    os.makedirs(DONE, exist_ok=True)
    log("fast worker started pid=%d admin=%s python=%s" % (os.getpid(), is_admin(), PY))
    while True:
        stop = os.path.join(CUES, "stop.cue")
        if os.path.exists(stop):
            os.replace(stop, os.path.join(DONE, "stop.cue.done"))
            log("stop cue seen, exiting")
            return
        for name in sorted(os.listdir(CUES)):
            if name.endswith(".cue"):
                process(os.path.join(CUES, name))
        time.sleep(POLL)


if __name__ == "__main__":
    main()
