import struct

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()

targets = {
    "rogue-get-player-character": 0x1352EF2B4731BAB8,
    "rogue-get-overall-mode": 0x7D8C15B0E602F4E8,
    "rogue-get-run-active": 0xAD5D475DF69EFD65,
    "rogue-player-in-encounter?": 0x021D6E4114B8AC1C,
    "track-rogue-encounter-score": 0xE8035E04E1197D3C,
    "rogue-get-all-score-data": 0x516C8542ED6AD1B4,
    "rogue-get-player-character-look": 0xA43B4BC284B58694,
    "track-rogue-skin-selected": 0xB579C6707CFBF32F,
    "rogue-set-player-character": 0x4846FFB420172C82,
    "ellie": 0xC7B0F9AD15CF8832,
    "abby": 0xFC149E83EE04ED53,
}

for name, h in targets.items():
    pat = struct.pack("<Q", h)
    hits = []
    i = 0
    while len(hits) < 20:
        j = d.find(pat, i)
        if j < 0:
            break
        hits.append(j)
        i = j + 1
    print("%-36s %s" % (name, " ".join(hex(x) for x in hits) or "-"))
