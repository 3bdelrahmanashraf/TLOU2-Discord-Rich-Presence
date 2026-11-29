"""Read-only debug: why nr_scan.module_base() fails. Diag workspace only."""
import ctypes
import ctypes.wintypes as wt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memscan as m
import nr_scan


class MODULEINFO(ctypes.Structure):
    _fields_ = [
        ("lpBaseOfDll", ctypes.c_void_p),
        ("SizeOfImage", wt.DWORD),
        ("EntryPoint", ctypes.c_void_p),
    ]


def main():
    pid = m.find_pid()
    print("PID", pid)
    for label, rights in [
        ("QUERY|READ", 0x0400 | 0x0010),
        ("READ", 0x0010),
        ("QUERY_LIMITED", 0x1000),
    ]:
        ctypes.set_last_error(0)
        hh = m.k32.OpenProcess(rights, False, pid)
        print("  %s: handle=%s err=%d" % (label, hh, ctypes.get_last_error()))
        if hh:
            m.k32.CloseHandle(hh)
    h, pid = m.open_game()
    print("open_game handle", h)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    psapi.EnumProcessModulesEx.argtypes = [
        wt.HANDLE, ctypes.POINTER(ctypes.c_void_p), wt.DWORD,
        ctypes.POINTER(wt.DWORD), wt.DWORD,
    ]
    psapi.EnumProcessModulesEx.restype = wt.BOOL
    psapi.GetModuleBaseNameW.argtypes = [
        wt.HANDLE, ctypes.c_void_p, ctypes.c_wchar_p, wt.DWORD,
    ]
    psapi.GetModuleInformation.argtypes = [
        wt.HANDLE, ctypes.c_void_p, ctypes.POINTER(MODULEINFO), wt.DWORD,
    ]
    mods = (ctypes.c_void_p * 4096)()
    needed = wt.DWORD()
    for flag in (0x03, 0x01, 0x02):
        ok = psapi.EnumProcessModulesEx(
            h, mods, ctypes.sizeof(mods), ctypes.byref(needed), flag
        )
        count = needed.value // ctypes.sizeof(ctypes.c_void_p)
        print("flag=%#x ok=%s count=%d err=%d" % (flag, ok, count, ctypes.get_last_error()))
        for i in range(min(count, 20)):
            name = ctypes.create_unicode_buffer(260)
            psapi.GetModuleBaseNameW(h, mods[i], name, 260)
            info = MODULEINFO()
            psapi.GetModuleInformation(h, mods[i], ctypes.byref(info), ctypes.sizeof(info))
            print("  %d %#x %r size=%#x" % (
                i, mods[i] or 0, name.value, info.SizeOfImage
            ))
        break
    print("nr_scan.module_base:", hex(nr_scan.module_base(h) or 0))
    print("MZ at 0x140000000:", m.read(h, 0x140000000, 2))
    print("MEM_IMAGE regions / MZ headers:")
    addr = 0
    found = 0
    while addr < 0x7FFFFFFFFFFF and found < 30:
        mbi = m.MBI()
        if not m.k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            break
        base = mbi.BaseAddress or 0
        size = mbi.RegionSize or 0
        if base and size and mbi.Type == 0x1000000:
            head = m.read(h, base, 2)
            print("  IMAGE %#x size=%#x protect=%#x MZ=%r" % (base, size, mbi.Protect, head))
            found += 1
        nxt = base + size
        if nxt <= addr:
            break
        addr = nxt


if __name__ == "__main__":
    main()
