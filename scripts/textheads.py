"""Heuristic: candidate in-text headings from pages/NNNN.txt in a page range."""
import re, sys
SMALL = {"a","an","the","and","or","of","to","in","on","for","with","vs","versus","by","at","from","as","is","its","into","per","via","when","how","why","what"}
def cands(b, start, end):
    out = []
    for p in range(start, end + 1):
        try: L = open(f"books/{b}/pages/{p:04d}.txt").read().split("\n")
        except FileNotFoundError: continue
        for i, l in enumerate(L):
            s = l.strip()
            if not (3 <= len(s) <= 70) or s.endswith((".", ",", ";", ":", "-", "‐")) or re.match(r"^(Figure|Table|Example) \d", s): continue
            w = re.findall(r"[A-Za-z][\w’'\-]*", s)
            if not (1 <= len(w) <= 9) or re.search(r"\d{2,}|[=(){}\[\]<>/#@$]|\bhttps?\b", s): continue
            if not all(x[0].isupper() or x.lower() in SMALL for x in w) or not w[0][0].isupper(): continue
            nxt = L[i + 1].strip() if i + 1 < len(L) else ""
            if len(nxt) < 30: continue
            if re.match(r"^[A-Z]", s) and len(w) == 1 and s.isupper(): continue
            if p > start and i < 1 and len(w) > 6: continue
            out.append((p, s))
    return out
if __name__ == "__main__":
    for p, s in cands(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])): print(p, s)
