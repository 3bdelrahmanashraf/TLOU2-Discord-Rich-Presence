"""Disassemble a VA range from tlou-ii.exe, annotating rip-relative strings.

Offline, read-only.

Usage: .\re-venv\Scripts\python.exe disasm_range.py 0x1403a0600 0x1403a0900
"""

from __future__ import annotations

import re
import sys

import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86 import X86_OP_IMM, X86_OP_MEM, X86_REG_RIP

EXE = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"


def main() -> None:
    start = int(sys.argv[1], 16)
    end = int(sys.argv[2], 16) if len(sys.argv) > 2 else start + 0x100
    pe = pefile.PE(EXE, fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    data = open(EXE, "rb").read()
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    md.skipdata = True
    md.detail = True

    def read_cstr(va: int) -> str | None:
        for s in pe.sections:
            sva = base + s.VirtualAddress
            if sva <= va < sva + s.Misc_VirtualSize:
                off = s.PointerToRawData + (va - sva)
                raw = data[off : off + 120]
                m = re.match(rb"[ -~]{2,}", raw)
                if m:
                    return m.group().decode("ascii", "replace")
        return None

    for s in pe.sections:
        va = base + s.VirtualAddress
        if va <= start < va + s.Misc_VirtualSize:
            off = s.PointerToRawData + (start - va)
            chunk = data[off : off + (end - start)]
            print(f"# {s.Name.rstrip(bytes([0])).decode()} VA {start:#x}-{end:#x}")
            for ins in md.disasm(chunk, start):
                note = ""
                if ins.mnemonic in ("lea", "mov") and ins.operands:
                    op = ins.operands[-1]
                    target = None
                    if op.type == X86_OP_IMM:
                        target = op.imm
                    elif op.type == X86_OP_MEM and op.mem.base == X86_REG_RIP:
                        target = ins.address + ins.size + op.mem.disp
                    if target is not None:
                        txt = read_cstr(target)
                        if txt:
                            note = f'   ; "{txt}" @ {target:#x}'
                print(f"{ins.address:#x}  {ins.bytes.hex():<24} {ins.mnemonic:<8} {ins.op_str}{note}")
            return
    raise SystemExit(f"VA {start:#x} not in a section")


if __name__ == "__main__":
    main()
