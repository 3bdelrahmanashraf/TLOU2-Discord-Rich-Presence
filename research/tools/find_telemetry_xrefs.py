"""Find code xrefs to No Return telemetry strings in tlou-ii.exe.

Static, offline, read-only. Uses pefile to map file offsets to RVAs and a
RIP-relative instruction scan over .text, then capstone to show context.

Run: .\re-venv\Scripts\python.exe find_telemetry_xrefs.py
"""

from __future__ import annotations

import struct

import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

EXE = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"

TARGETS = [
    b"kills\x00",
    b"encounter_score\x00",
    b"total_score\x00",
    b"encounter_grade\x00",
    b"level_id\x00",
    b"modes\x00",
    b"factions\x00",
    b"bosses\x00",
    b"character_track\x00",
    b"character_skin_id\x00",
    b"time_since_encounterstart\x00",
    b"time_since_runstart\x00",
    b"previous_run_id\x00",
    b"end_reason\x00",
    b"challenge_id\x00",
    b"mods_enabled\x00",
    b"game_id\x00",
]


def main() -> None:
    pe = pefile.PE(EXE, fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    data = open(EXE, "rb").read()

    text = next(s for s in pe.sections if s.Name.rstrip(b"\0") == b".text")
    text_raw = data[text.PointerToRawData : text.PointerToRawData + text.SizeOfRawData]
    text_rva = text.VirtualAddress
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    md.detail = False

    # Map target RVA -> label, using exact string+null matches in the file.
    want: dict[int, str] = {}
    for s in TARGETS:
        label = s[:-1].decode("ascii")
        start = 0
        while True:
            off = data.find(s, start)
            if off < 0:
                break
            want[pe.get_rva_from_offset(off)] = label
            start = off + 1

    print(f"ImageBase {base:#x}, .text RVA {text_rva:#x} len {len(text_raw):#x}")
    print(f"Tracking {len(want)} unique string RVAs\n")

    hits: dict[int, list[tuple[str, int]]] = {}
    n = len(text_raw)
    # RIP-relative LEA (8D) / MOV (8B) with REX prefix and mod=00 rm=101.
    for i in range(1, n - 6):
        op = text_raw[i]
        if op not in (0x8D, 0x8B):
            continue
        rex = text_raw[i - 1]
        if not 0x48 <= rex <= 0x4F:
            continue
        modrm = text_raw[i + 1]
        if modrm & 0xC5 != 0x05:
            continue
        disp = struct.unpack_from("<i", text_raw, i + 2)[0]
        end_rva = text_rva + (i + 6)
        target_rva = (end_rva + disp) & 0xFFFFFFFF
        if target_rva in want:
            insn_rva = text_rva + (i - 1)
            hits.setdefault(insn_rva, []).append((want[target_rva], target_rva))

    for insn_rva in sorted(hits):
        labels = ", ".join(sorted({l for l, _ in hits[insn_rva]}))
        print(f"=== xref {base + insn_rva:#x} (RVA {insn_rva:#x}) -> {labels} ===")
        start = max(0, insn_rva - 0x30)
        chunk = text_raw[start - text_rva : insn_rva - text_rva + 0x40]
        for ins in md.disasm(chunk, base + start):
            mark = ">>" if ins.address == base + insn_rva else "  "
            print(f"{mark} {ins.address:#x}  {ins.bytes.hex():<20} {ins.mnemonic:<8} {ins.op_str}")
        print()

    print(f"Total xref sites: {len(hits)}")


if __name__ == "__main__":
    main()
