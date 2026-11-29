"""Find direct CALL xrefs to a VA in tlou-ii.exe (offline, read-only).

Usage: .\re-venv\Scripts\python.exe find_calls.py 0x1403a06f0
"""

from __future__ import annotations

import struct
import sys

import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

EXE = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"


def main() -> None:
    target = int(sys.argv[1], 16)
    pe = pefile.PE(EXE, fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    data = open(EXE, "rb").read()
    text = next(s for s in pe.sections if s.Name.rstrip(b"\0") == b".text")
    raw = data[text.PointerToRawData : text.PointerToRawData + text.SizeOfRawData]
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    md.skipdata = True

    found = []
    for i in range(len(raw) - 5):
        if raw[i] != 0xE8:
            continue
        disp = struct.unpack_from("<i", raw, i + 1)[0]
        if base + text.VirtualAddress + i + 5 + disp == target:
            found.append(text.VirtualAddress + i)

    print(f"Callers of {target:#x}: {len(found)}")
    for rva in found:
        va = base + rva
        print(f"\n=== caller {va:#x} ===")
        start = max(text.VirtualAddress, rva - 0x50)
        chunk = raw[start - text.VirtualAddress : rva - text.VirtualAddress + 0x10]
        for ins in md.disasm(chunk, base + start):
            mark = ">>" if ins.address == va else "  "
            print(f"{mark} {ins.address:#x}  {ins.bytes.hex():<20} {ins.mnemonic:<8} {ins.op_str}")


if __name__ == "__main__":
    main()
