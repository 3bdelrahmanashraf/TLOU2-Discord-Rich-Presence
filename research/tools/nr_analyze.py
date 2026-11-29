import re
import sys
from collections import defaultdict

SCORE_RVA = 0x415AA30

def main():
    for path in sys.argv[1:]:
        hits = []
        in_hits = False
        for line in open(path, encoding="utf-8", errors="replace"):
            if line.startswith("--- FNV HITS"):
                in_hits = True
                continue
            if line.startswith("--- CONTEXT"):
                in_hits = False
            if in_hits:
                m = re.match(r"\s*([0-9A-F]{16})\s+RVA=([0-9A-F]{9})\s+([0-9A-F]{16})\s+(.*)", line)
                if m:
                    a, r, v, l = m.groups()
                    hits.append((int(a, 16), int(r, 16), int(v, 16), l.strip()))
        print("===== %s  hits=%d =====" % (path, len(hits)))
        near = [h for h in hits if abs(h[1] - SCORE_RVA) <= 0x10000]
        print("-- near score global: %d" % len(near))
        for a, r, v, l in near[:100]:
            print("  %016X RVA=%09X %016X %s" % (a, r, v, l))
        print("-- bare operator hits:")
        ops = ("ellie", "abby", "joel", "dina", "tommy", "lev", "mel")
        for a, r, v, l in hits:
            if l.split(":")[-1] in ops:
                print("  %016X RVA=%09X %016X %s" % (a, r, v, l))
        pages = defaultdict(int)
        for _, r, _, _ in hits:
            pages[r & ~0xFFF] += 1
        print("-- densest pages:")
        for page, n in sorted(pages.items(), key=lambda x: -x[1])[:20]:
            print("  RVA %09X : %d" % (page, n))

if __name__ == "__main__":
    main()
