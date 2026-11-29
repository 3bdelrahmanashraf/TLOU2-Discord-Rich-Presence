"""Comprehensive No Return live-state discovery scan (read-only, run elevated).

What it does:
  1. Finds tlou-ii.exe module base in the game process.
  2. Dumps the score global at module_base + 0x415aa30 (RVA 0x415aa30) and a
     surrounding window, interpreted as floats/ints where useful.
  3. Builds a large FNV-1a 64 target set from:
       - asset names in paks.txt / pak68.txt / actor97.txt
       - all printable strings in tlou-ii.exe
       - generated operator/mode/level variants
  4. Scans all writable committed regions for those 8-byte StringIds.
  5. Writes a labelled, address-sorted report for diffing between game states.

Usage (elevated):
  nr_scan.py <label>            e.g. nr_scan.py board_ellie
Output:
  nr_<label>.txt

Run two states (e.g. board_ellie, board_abby) and diff the reports.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import datetime
import os
import re
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memscan as m

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
MAIN = r"G:\The Last of Us - Part II Remastered\build\pc\main"

OFF = 0xCBF29CE484222325
PRIME = 0x100000001B3
MASK = (1 << 64) - 1
SCORE_GLOBAL_RVA = 0x415AA30

WRITABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}


def fnv1a(s: bytes) -> int:
    h = OFF
    for b in s:
        h = ((h ^ b) * PRIME) & MASK
    return h


def module_base(h: ctypes.c_void_p) -> int | None:
    """Get tlou-ii.exe base address in the target process via psapi."""
    class MODULEINFO(ctypes.Structure):
        _fields_ = [("lpBaseOfDll", ctypes.c_void_p),
                    ("SizeOfImage", wt.DWORD),
                    ("EntryPoint", ctypes.c_void_p)]
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    psapi.EnumProcessModulesEx.argtypes = [wt.HANDLE, ctypes.POINTER(ctypes.c_void_p),
                                           wt.DWORD, ctypes.POINTER(wt.DWORD), wt.DWORD]
    psapi.EnumProcessModulesEx.restype = wt.BOOL
    psapi.GetModuleInformation.argtypes = [wt.HANDLE, ctypes.c_void_p,
                                           ctypes.POINTER(MODULEINFO), wt.DWORD]
    psapi.GetModuleInformation.restype = wt.BOOL
    psapi.GetModuleBaseNameW.argtypes = [wt.HANDLE, ctypes.c_void_p,
                                        wt.LPWSTR, wt.DWORD]
    psapi.GetModuleBaseNameW.restype = wt.DWORD
    mods = (ctypes.c_void_p * 2048)()
    needed = wt.DWORD()
    if not psapi.EnumProcessModulesEx(h, mods, ctypes.sizeof(mods),
                                      ctypes.byref(needed), 0x03):
        return None
    for i in range(needed.value // ctypes.sizeof(ctypes.c_void_p)):
        namebuf = ctypes.create_unicode_buffer(260)
        psapi.GetModuleBaseNameW(h, mods[i], namebuf, 260)
        if namebuf.value.lower() == "tlou-ii.exe":
            info = MODULEINFO()
            if psapi.GetModuleInformation(h, mods[i], ctypes.byref(info),
                                          ctypes.sizeof(info)):
                return info.lpBaseOfDll or 0
    return None


def build_targets() -> dict[int, str]:
    """Return hash -> label for a broad but No Return-focused name set."""
    labels: dict[int, str] = {}
    seen: set[int] = set()

    def add(s: bytes, prefix: str) -> None:
        if not (2 <= len(s) <= 96):
            return
        h = fnv1a(s)
        if h in seen:
            return
        seen.add(h)
        labels[h] = prefix + s.decode("ascii", "replace")

    # Asset index names (filter to plausible symbol-like ASCII tokens)
    for fname, prefix in [("paks.txt", "PAK:"), ("pak68.txt", "PAK:"),
                          ("actor97.txt", "ACT:")]:
        path = os.path.join(MAIN, fname)
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                s = line.strip()
                if not s or any(c.isspace() for c in s):
                    continue
                try:
                    add(s.encode("ascii"), prefix)
                    if s.lower() != s:
                        add(s.lower().encode("ascii"), prefix)
                except UnicodeEncodeError:
                    pass

    # All printable strings in the exe (name-like only)
    data = open(EXE, "rb").read()
    for mm in re.finditer(rb"[\x20-\x7e]{2,96}", data):
        s = mm.group()
        if b" " in s or b"\\" in s or b"/" in s:
            continue
        add(s, "EXE:")
        add(s.lower(), "EXE:")
        if s.startswith(b"t2r-"):
            add(s[4:], "EXE:")
            add(s[4:].lower(), "EXE:")

    # Generated No Return variants
    names = [
        "ellie", "abby", "joel", "dina", "tommy", "lev", "mel", "owen",
        "yara", "jesse", "manny", "maria", "marlene", "jerry", "isaac",
        "jordan", "leah", "nick", "seth", "gustavo", "ellie-14", "ellie-16",
        "abby-young", "hunted", "assault", "capture", "holdout", "boss",
        "survival", "rogue", "encounter", "encounters", "no-return",
        "noreturn", "fight-as", "operator", "track", "skin",
    ]
    prefixes = ["", "t2r-", "rogue-", "survival-", "op-", "char-", "level-",
                "encounter-", "t2r-rogue-", "t2r-survival-", "t2r-hub-",
                "character-", "player-"]
    suffixes = ["", "-survival", "-assault", "-defense", "-siege", "-boss",
                "-encounter", "-rogue", "-hub", "-track", "-skin"]
    for n in names:
        for p in prefixes:
            for s in suffixes:
                try:
                    add(f"{p}{n}{s}".encode("ascii"), "GEN:")
                except UnicodeEncodeError:
                    pass
    return labels


def dump_global(w, h, base_va: int) -> None:
    w(f"\n--- SCORE GLOBAL @ {base_va:#x} ---")
    size = 0x8000
    data = m.read(h, base_va, size)
    if data is None:
        w("  read failed")
        return
    # Raw hex of first 0x400 bytes
    for off in range(0, 0x400, 16):
        b = data[off:off + 16]
        w("  %08X  %-47s  %s" % (off, " ".join("%02X" % x for x in b),
                                 "".join(chr(x) if 32 <= x < 127 else "." for x in b)))
    # Interpret each 0x408-byte element: floats at +0x6edc/+0x6ed8 are far
    # beyond one element, so also scan the whole window for plausible float
    # scores and non-zero ints.
    w("\n  Non-zero float slots (first 80):")
    n = 0
    for off in range(0, len(data) - 4, 4):
        f = struct.unpack_from("<f", data, off)[0]
        if f == f and 0.0 < f < 100000.0 and f == int(f):
            w("    +0x%X: %g (bits %08X)" % (off, f, struct.unpack_from("<I", data, off)[0]))
            n += 1
            if n >= 80:
                break


def main() -> None:
    label = sys.argv[1] if len(sys.argv) > 1 else "scan"
    outpath = os.path.join(HERE, f"nr_{label}.txt")
    h, pid = m.open_game()

    base = module_base(h)
    if base is None:
        raise SystemExit("could not find tlou-ii.exe module base")

    labels = build_targets()
    target_arr = np.array(sorted(labels), dtype="<u8")

    regions = [(b, sz) for b, sz, prot in m.readable_regions(h)
               if prot in WRITABLE and sz <= 512 * 1024 * 1024]
    total = sum(sz for _, sz in regions)

    with open(outpath, "w", encoding="utf-8", errors="replace") as f:
        def w(s=""):
            f.write(str(s) + "\n")
        w(f"=== NR scan {label} {datetime.datetime.now()} ===")
        w(f"PID={pid} module_base={base:#x} targets={len(labels)} "
          f"regions={len(regions)} {total/1048576:.1f} MB")

        dump_global(w, h, base + SCORE_GLOBAL_RVA)

        hits: dict[int, list[int]] = {}
        done = 0
        next_report = 256 * 1024 * 1024
        for rbase, size in regions:
            pos = rbase
            while pos < rbase + size:
                chunk = min(8 * 1024 * 1024, rbase + size - pos)
                data = m.read(h, pos, chunk)
                if data:
                    n = len(data)
                    # Struct u64 fields are naturally 8-byte aligned. Scanning
                    # all 8 alignments is 8x slower; start with alignment 0.
                    for align in (0,):
                        count = (n - align) // 8
                        if count <= 0:
                            continue
                        arr = np.frombuffer(data, dtype="<u8", count=count, offset=align)
                        lo = np.searchsorted(target_arr, arr, side="left")
                        hi = np.searchsorted(target_arr, arr, side="right")
                        idx = np.nonzero(lo < hi)[0]
                        for i in idx:
                            v = int(arr[i])
                            addr = pos + align + int(i) * 8
                            hits.setdefault(v, []).append(addr)
                pos += chunk
            done += size
            if done >= next_report:
                print("  scanned %.0f / %.0f MB, %d distinct hits" %
                      (done / 1048576, total / 1048576, len(hits)), flush=True)
                next_report += 256 * 1024 * 1024

        w("\n--- FNV HITS (address-sorted) ---")
        flat = sorted((addr, v) for v, addrs in hits.items() for addr in addrs)
        w(f"total hits: {len(flat)}")
        for addr, v in flat[:4000]:
            rva = addr - base
            w("  %016X  RVA=%09X  %016X  %s" %
              (addr, rva if rva >= 0 else 0, v, labels.get(v, "?")))

        w("\n--- CONTEXT (No Return-relevant label hits) ---")
        keywords = ("rogue", "survival", "hunted", "assault", "capture",
                    "holdout", "boss", "ellie", "abby", "t2r-", "encounter",
                    "operator", "character", "skin", "track", "no-return")
        shown: dict[str, int] = {}
        for addr, v in flat:
            lab = labels.get(v, "?")
            low = lab.lower()
            if not any(kw in low for kw in keywords):
                continue
            if shown.get(lab, 0) >= 2:
                continue
            shown[lab] = shown.get(lab, 0) + 1
            lo = addr - 48
            cd = m.read(h, lo, 128)
            w(f"\n### {lab} @ {addr:#x}")
            if cd is None:
                w("  read failed")
                continue
            for off in range(0, len(cd), 16):
                b = cd[off:off + 16]
                mark = " <<<" if lo + off <= addr < lo + off + 16 else ""
                w("  %016X  %-47s  %s%s" %
                  (lo + off, " ".join("%02X" % x for x in b),
                   "".join(chr(x) if 32 <= x < 127 else "." for x in b), mark))
        w("\n=== DONE ===")

    m.k32.CloseHandle(h)
    print(f"done -> {outpath} ({len(flat)} hits)")


if __name__ == "__main__":
    main()
