"""Decode selected hashes from the fresh-run region diff. Read-only, diag only."""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

TARGETS = {
    0x550CDEBFE56C8265: "diff +0x40 Abby",
    0x8B579F47592E5421: "diff +0x58 Ellie",
    0x453772ACDC7E118F: "diff +0x58 Abby",
    0xE39279C9DABB5286: "diff +0x68 Abby",
    0xE39FF9C9DAC6B662: "diff +0x70 Abby",
    0xE3A382C9DAC9D504: "diff +0x78 Abby",
    0x9C762D7360CD85FD: "Ellie mode slots +0x638/+0x6B8/+0x738",
    0x5FB13418FCB27A5D: "diff +0x528 Ellie",
    0x0C1DA58956BF2094: "diff +0x528 Abby",
    0x3DEE6CB26FC774FF: "diff +0x5A8 Ellie",
    0xC3AC1A5D82CFFD39: "diff +0x5A8 Abby (labelled hardware)",
    0xA0EFFA498C7EB732: "diff +0x5C8 Abby (labelled yara)",
}

bases = [
    "ellie", "abby", "joel", "dina", "tommy", "lev", "mel", "owen",
    "yara", "jesse", "manny", "maria", "marlene", "jerry", "isaac",
    "hunted", "assault", "capture", "holdout", "boss", "survival",
    "rogue", "encounter", "encounters", "no-return", "noreturn",
    "track", "track-a", "track-b", "track-c", "hub", "planning",
    "hardware", "astro", "holster", "default", "none", "null",
    "ellie-holster", "abby-holster", "ellie-astro", "abby-astro",
    "ellie-young", "abby-young", "abby-tracking",
]
prefixes = ["", "t2r-", "t2-", "rogue-", "survival-", "op-", "char-",
            "character-", "player-", "level-", "encounter-", "skin-",
            "player-rogue-", "t2r-rogue-", "t2r-survival-", "t2r-hub-"]
suffixes = ["", "-survival", "-assault", "-defense", "-siege", "-boss",
            "-encounter", "-rogue", "-hub", "-track", "-skin", "-holster",
            "-astro", "-default", "-player", "-young", "-tracking"]

seen = set()
for base, prefix, suffix in itertools.product(bases, prefixes, suffixes):
    s = prefix + base + suffix
    for variant in (s, s.upper()):
        b = variant.encode("ascii")
        if b in seen:
            continue
        seen.add(b)
        h = nr_scan.fnv1a(b)
        if h in TARGETS:
            print("%016X  %-45s  %s" % (h, variant, TARGETS[h]))

print("candidates=%d" % len(seen))
