"""Read-only memory scanner for TLOU2 No Return RE.

Never writes to the game process. Commands:
  findhex HEX          find exact byte pattern (e.g. 022EFF030080000000000474)
  findint N            find 2/4/8-byte integer value N
  findstr TEXT         find ASCII and UTF-16LE strings
  dump ADDR SIZE       hexdump memory at ADDR
  peek12               find the No Return params struct pattern
  regions              list readable regions
  procinfo             show process/base info
"""
import ctypes
import ctypes.wintypes as wt
import os
import re
import struct
import sys

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
MEM_COMMIT = 0x1000
READABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80, 0x100, 0x200, 0x400}

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.OpenProcess.restype = wt.HANDLE
k32.CloseHandle.argtypes = [wt.HANDLE]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, wt.LPCVOID, wt.LPVOID, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.ReadProcessMemory.restype = wt.BOOL

class MBI(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_void_p),
        ("AllocationBase", ctypes.c_void_p),
        ("AllocationProtect", wt.DWORD),
        ("PartitionId", wt.WORD),
        ("RegionSize", ctypes.c_size_t),
        ("State", wt.DWORD),
        ("Protect", wt.DWORD),
        ("Type", wt.DWORD),
    ]

k32.VirtualQueryEx.argtypes = [wt.HANDLE, wt.LPCVOID, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.VirtualQueryEx.restype = ctypes.c_size_t

TH32CS_SNAPPROCESS = 0x00000002
class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
        ("th32DefaultHeapID", ctypes.c_void_p), ("th32ModuleID", wt.DWORD),
        ("cntThreads", wt.DWORD), ("th32ParentProcessID", wt.DWORD),
        ("pcPriClassBase", ctypes.c_long), ("dwFlags", wt.DWORD),
        ("szExeFile", wt.WCHAR * 260),
    ]

def find_pid(name="tlou-ii.exe"):
    snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    e = PROCESSENTRY32W(); e.dwSize = ctypes.sizeof(e)
    k32.Process32FirstW.argtypes = [wt.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    k32.Process32FirstW.restype = wt.BOOL
    k32.Process32NextW.argtypes = [wt.HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
    k32.Process32NextW.restype = wt.BOOL
    ok = k32.Process32FirstW(snap, ctypes.byref(e))
    while ok:
        if e.szExeFile.lower() == name.lower():
            k32.CloseHandle(snap)
            return e.th32ProcessID
        ok = k32.Process32NextW(snap, ctypes.byref(e))
    k32.CloseHandle(snap)
    return None

def open_game():
    pid = find_pid()
    if not pid:
        raise SystemExit("game not running")
    attempts = [
        ("VM_READ|QUERY_INFO", PROCESS_QUERY_INFORMATION | PROCESS_VM_READ),
        ("VM_READ", PROCESS_VM_READ),
        ("QUERY_LIMITED_INFO", 0x1000),
    ]
    errors = []
    for label, rights in attempts:
        h = k32.OpenProcess(rights, False, pid)
        if h:
            return h, pid
        errors.append("%s=%d" % (label, ctypes.get_last_error()))
    raise SystemExit("OpenProcess failed (pid=%d): %s" % (pid, ", ".join(errors)))

def readable_regions(h):
    addr = 0
    maxaddr = 0x7FFFFFFFFFFF
    while addr < maxaddr:
        mbi = MBI()
        if not k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            break
        base = mbi.BaseAddress or 0
        size = mbi.RegionSize or 0
        if mbi.State == MEM_COMMIT and (mbi.Protect in READABLE) and size:
            yield base, size, mbi.Protect
        nxt = base + size
        if nxt <= addr:
            break
        addr = nxt

def read(h, addr, size):
    buf = ctypes.create_string_buffer(size)
    got = ctypes.c_size_t(0)
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), buf, size, ctypes.byref(got)):
        return None
    return buf.raw[:got.value]

def find_bytes(h, pat):
    out = []
    for base, size, _ in readable_regions(h):
        pos = base
        while pos < base + size:
            chunk = min(2 * 1024 * 1024, base + size - pos)
            data = read(h, pos, chunk)
            if not data:
                pos += chunk; continue
            start = 0
            while True:
                i = data.find(pat, start)
                if i < 0: break
                out.append(pos + i)
                start = i + 1
            pos += chunk
    return out

def print_dump(h, addr, size):
    data = read(h, addr, size)
    if data is None:
        print("read failed"); return
    for off in range(0, len(data), 16):
        b = data[off:off+16]
        hexs = " ".join("%02X" % x for x in b)
        asc = "".join(chr(x) if 32 <= x < 127 else "." for x in b)
        print("%016X  %-47s  %s" % (addr + off, hexs, asc))

def main():
    h, pid = open_game()
    cmd = sys.argv[1].lower() if len(sys.argv) > 1 else "procinfo"
    print("PID=%d" % pid)
    if cmd == "procinfo":
        regs = list(readable_regions(h))
        print("readable regions: %d, total: %.1f MB" % (len(regs), sum(r[1] for r in regs)/1048576))
        for b, s, p in regs[:40]:
            print("  %016X  %10d  protect=%02X" % (b, s, p))
    elif cmd == "regions":
        for b, s, p in readable_regions(h):
            print("%016X %10d %02X" % (b, s, p))
    elif cmd == "findhex":
        pat = bytes.fromhex(sys.argv[2].replace(" ", ""))
        hits = find_bytes(h, pat)
        print("hits: %d" % len(hits))
        for a in hits[:200]:
            print("%016X" % a)
    elif cmd == "peek12":
        # current No Return struct: 02 2E FF 03 00 80 ?? ?? 00 00 ?? ??
        pat = bytes.fromhex("022EFF030080")
        hits = find_bytes(h, pat)
        print("prefix hits: %d" % len(hits))
        for a in hits[:200]:
            nxt = read(h, a, 12) or b""
            print("%016X  %s" % (a, nxt.hex().upper()))
    elif cmd == "findint":
        n = int(sys.argv[2], 0)
        for width, fmt in [(2, "<H"), (4, "<I"), (8, "<Q")]:
            try: pat = struct.pack(fmt, n)
            except Exception: continue
            hits = find_bytes(h, pat)
            print("width=%d hits=%d" % (width, len(hits)))
            for a in hits[:40]:
                print("  %016X" % a)
    elif cmd == "findstr":
        text = sys.argv[2]
        for enc, name in [(text.encode("ascii"), "ascii"), (text.encode("utf-16le"), "utf16")]:
            hits = find_bytes(h, enc)
            print("%s hits=%d" % (name, len(hits)))
            for a in hits[:80]:
                print("  %016X" % a)
    elif cmd == "dump":
        addr = int(sys.argv[2], 0); size = int(sys.argv[3], 0)
        print_dump(h, addr, size)
    k32.CloseHandle(h)

if __name__ == "__main__":
    main()
