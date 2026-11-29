"""Fast single-pass read-only No Return memory discovery. Run elevated.

One pass over the game's writable private memory. Searches all target patterns
at once instead of scanning the whole address space 90+ times.
"""
import ctypes
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memscan as m

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "discover_out.txt")
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "discover_progress.txt")

OPERATORS = ["Ellie", "Abby", "Joel", "Tommy", "Dina", "Lev", "Manny",
             "Mel", "Jesse", "Yara", "Marlene", "Bill"]
AREAS = ["Brewery", "Forest", "Gas Station", "Gondola Station", "Hardware Store",
         "Hospital", "Houses", "Jackson", "Logging Camp", "Motel Lobby", "Nest",
         "Office 1F", "Office 2F", "Overlook", "Overpass", "Resort", "Restaurant",
         "School", "Shipping Yard", "State Street", "Subway Station", "Supermarket",
         "Streets", "TV Station"]
BOSSES = ["Arcade", "Theater", "Resort Farm", "Garage", "Stripmall", "Hospital Basement",
          "Bloater", "Rattler Captain", "Seraphite Elite", "Rat King"]

MEM_PRIVATE = 0x20000
WRITABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}

def progress(s):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")

def main():
    open(LOG, "w").close()
    h, pid = m.open_game()
    progress("PID=%d attached" % pid)

    # Build all patterns once
    pats = {}
    pats["STRUCT"] = bytes.fromhex("2EFF030080")
    for name in OPERATORS:
        for enc, tag in [("ascii", "a"), ("utf16", "u")]:
            pats["OP:%s:%s" % (name, tag)] = name.encode("ascii" if enc == "a" else "utf-16le")
    for name in AREAS + BOSSES:
        for enc, tag in [("ascii", "a"), ("utf16", "u")]:
            pats["AR:%s:%s" % (name, tag)] = name.encode("ascii" if enc == "a" else "utf-16le")

    hits = {k: [] for k in pats}
    regions = [(b, s) for b, s, prot in m.readable_regions(h)
               if prot in WRITABLE and s <= 512 * 1024 * 1024]
    total = sum(s for _, s in regions)
    progress("scanning %d writable regions, %.1f MB" % (len(regions), total / 1048576))

    done = 0
    for base, size in regions:
        pos = base
        while pos < base + size:
            chunk = min(4 * 1024 * 1024, base + size - pos)
            data = m.read(h, pos, chunk)
            if data:
                for key, pat in pats.items():
                    start = 0
                    while True:
                        i = data.find(pat, start)
                        if i < 0:
                            break
                        if len(hits[key]) < 200:
                            hits[key].append(pos + i)
                        start = i + 1
            pos += chunk
        done += size
        if done % (256 * 1024 * 1024) < size:
            progress("  %.0f / %.0f MB" % (done / 1048576, total / 1048576))

    with open(OUT, "w", encoding="utf-8", errors="replace") as f:
        def w(s=""):
            f.write(str(s) + "\n")
        w("=== No Return memory discovery %s ===" % datetime.datetime.now())
        w("PID=%d  scanned=%d regions  %.1f MB" % (pid, len(regions), total / 1048576))
        w("\n--- STRUCT hits ---")
        for a in hits["STRUCT"][:80]:
            w("  %016X" % a)
        w("\n--- STRUCT context dumps ---")
        for a in hits["STRUCT"][:15]:
            w("\n### around %016X" % a)
            lo = max(0, a - 192)
            data = m.read(h, lo, 512)
            if data is None:
                w("  read failed"); continue
            for off in range(0, len(data), 16):
                b = data[off:off+16]
                hx = " ".join("%02X" % x for x in b)
                asc = "".join(chr(x) if 32 <= x < 127 else "." for x in b)
                mark = " <<<" if lo + off <= a < lo + off + 16 else ""
                w("%016X  %-47s  %s%s" % (lo+off, hx, asc, mark))
        for section, names in [("OPERATORS", OPERATORS), ("AREAS", AREAS), ("BOSSES", BOSSES)]:
            w("\n--- %s ---" % section)
            for name in names:
                a = hits.get("OP:%s:a" % name, []) or hits.get("AR:%s:a" % name, [])
                u = hits.get("OP:%s:u" % name, []) or hits.get("AR:%s:u" % name, [])
                if a or u:
                    w("  %-16s ascii=%s utf16=%s" % (
                        name,
                        " ".join("%016X" % x for x in a[:6]) or "-",
                        " ".join("%016X" % x for x in u[:6]) or "-"))
        w("\n=== DONE ===")

    progress("DONE - wrote %s" % OUT)
    m.k32.CloseHandle(h)
    print("done")

if __name__ == "__main__":
    main()
