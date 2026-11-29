"""Match hardcoded movabs constants in telemetry code against strings in tlou-ii.exe.

Tries multiple hash variants: FNV-1a / FNV-1, with/without trailing NUL, ASCII and
UTF-16LE, over all printable strings in the binary plus generated name variants.

Offline, read-only.
"""

from __future__ import annotations

import re

EXE = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"

CONSTS = {
    0x7772876571845EBB: "level_emitter_a",
    0x0D3DEBA2C41DADB2: "level_emitter_b",
    0x0CB5CD7669B7203D: "level_emitter_c",
    0x43FBC3741068CE62: "level_emitter_d",
    0x467F35A74C6E4A70: "level_emitter_e",
    0x766634E967EB2328: "level_emitter_f",
    0xC50C831E7D7755ED: "switch_a",
    0xDA00F2403E1FEED5: "switch_b",
}

BASIS = 0xCBF29CE484222325
PRIME = 0x100000001B3
MASK = (1 << 64) - 1


def fnv(data: bytes, one_a: bool = True) -> int:
    h = BASIS
    for b in data:
        if one_a:
            h ^= b
            h = (h * PRIME) & MASK
        else:
            h = (h * PRIME) & MASK
            h ^= b
    return h


def candidates() -> set[bytes]:
    data = open(EXE, "rb").read()
    out: set[bytes] = set()
    for m in re.finditer(rb"[\x20-\x7e]{2,96}", data):
        s = m.group()
        out.add(s)
        out.add(s.lower())
        out.add(s.upper())
        if s.startswith(b"t2r-"):
            out.add(s[4:])
            out.add(s[4:].lower())
    names = [
        "ellie", "abby", "joel", "dina", "tommy", "lev", "mel", "owen",
        "yara", "jesse", "manny", "maria", "marlene", "jerry", "isaac",
        "jordan", "leah", "nick", "seth", "gustavo", "ellie-14", "ellie-16",
        "abby-young", "hunted", "assault", "capture", "holdout", "boss",
        "survival", "rogue", "encounter", "encounters", "no-return",
        "noreturn", "t2r-rogue", "t2r-survival", "fight-as",
    ]
    prefixes = ["", "t2r-", "rogue-", "survival-", "op-", "char-", "level-",
                "encounter-", "t2r-rogue-", "t2r-survival-", "t2r-hub-"]
    suffixes = ["", "-survival", "-assault", "-defense", "-siege", "-boss",
                "-encounter", "-rogue", "-hub"]
    for n in names:
        for p in prefixes:
            for s in suffixes:
                out.add(f"{p}{n}{s}".encode())
    return out


def main() -> None:
    rev = {v: k for k, v in CONSTS.items()}
    base_cands = list(candidates())
    # Expand with NUL-terminated and UTF-16LE forms
    forms: list[tuple[str, bytes]] = []
    for s in base_cands:
        forms.append(("a", s))
        forms.append(("a+nul", s + b"\x00"))
        forms.append(("1", s))
        forms.append(("1+nul", s + b"\x00"))
        try:
            forms.append(("a-utf16", s.decode("ascii").encode("utf-16le")))
        except UnicodeDecodeError:
            pass
    print(f"testing {len(forms)} forms from {len(base_cands)} base strings...")

    def check(h: int, form: str, s: bytes) -> bool:
        if h in rev:
            print(f"MATCH  {rev[h]:<18} {h:#018x} [{form}] <- {s[:80]!r}")
            return True
        return False

    found = 0
    for form, s in forms:
        one_a = form.startswith("a")
        if check(fnv(s, one_a), form, s):
            found += 1
    if not found:
        print("No matches across all variants. Constants are likely hashes of names")
        print("stored only in game data files, not plaintext in the exe.")
    print("\nTarget constants:")
    for c, n in CONSTS.items():
        print(f"  {n:<18} {c:#018x}")


if __name__ == "__main__":
    main()
