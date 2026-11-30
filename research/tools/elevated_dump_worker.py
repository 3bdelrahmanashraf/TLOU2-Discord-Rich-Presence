"""Elevated, cue-driven read-only memory dumper worker.

Runs only from the diag workspace. Watches cues\\*.cue for requests:
  region   -> dump_region.py <label>  -> dump_<label>.log
  scan     -> nr_scan.py <label>       -> nr_scan_<label>.log
  both     -> both of the above
Writes cue_<label>.status and moves the cue into cues_done\\. Stop via stop.cue.
Never writes to the game process.
"""
import ctypes
import datetime
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CUES = os.path.join(HERE, "cues")
DONE = os.path.join(HERE, "cues_done")
WORKLOG = os.path.join(HERE, "elevated_worker.log")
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


def mem_check():
    sys.path.insert(0, HERE)
    import memscan as m
    h, pid = m.open_game()
    regions = list(m.readable_regions(h))
    readable = False
    for base, size, _ in regions[:10]:
        if m.read(h, base, 2) is not None:
            readable = True
            break
    m.k32.CloseHandle(h)
    return pid, len(regions), readable


def run_cmd(script, label, outpath):
    cmd = [PY, os.path.join(HERE, script), label]
    proc = subprocess.run(
        cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, timeout=900,
    )
    with open(outpath, "w", encoding="utf-8", errors="replace") as fh:
        fh.write(proc.stdout)
    return proc.returncode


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
            rc = run_cmd("dump_region.py", name, os.path.join(HERE, "dump_%s.log" % name))
            results.append("region=%d" % rc)
        if mode in ("scan", "both"):
            rc = run_cmd("nr_scan.py", name, os.path.join(HERE, "nr_scan_%s.log" % name))
            results.append("scan=%d" % rc)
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
    log("worker started pid=%d admin=%s python=%s" % (os.getpid(), is_admin(), PY))
    try:
        pid, count, readable = mem_check()
        log("mem_check pid=%d regions=%d readable=%s" % (pid, count, readable))
    except BaseException as exc:
        log("mem_check FAILED %s: %s" % (type(exc).__name__, exc))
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
