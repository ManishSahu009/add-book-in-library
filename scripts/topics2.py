import json, re, os, sys, html as H
sys.path.insert(0, "scripts"); from textheads import cands
def norm(s): return re.sub(r"[^a-z0-9]+", " ", H.unescape(s).lower()).strip()
def gaps(b):
    m = json.load(open(f"books/{b}/manifest.json")); res = {}
    allsec = {norm(x["title"]) for c in m for x in c["sections"]} | {norm(c["title"]) for c in m}
    pages = {}
    for c in m:
        for s in c["sections"]:
            fp = f"books/{b}/content/{s['file']}"
            if os.path.exists(fp): pages[s["file"]] = (s, norm(re.sub(r"<[^>]+>", " ", open(fp).read())))
    for f, (s, body) in pages.items():
        miss = []
        for p, h in cands(b, s["start"], s["end"]):
            if h.startswith("•"): continue
            k = norm(re.sub(r"^Step \d+\.\s*", "", h))
            if not k or k in allsec or k in body: continue
            # shared boundary page: present on neighbour page?
            if any(k in pb for g, (sx, pb) in pages.items() if g != f and (sx["start"] <= p <= sx["end"])): continue
            miss.append(f"p{p}: {h}")
        if miss: res[f] = miss
    return res
if __name__ == "__main__":
    for b in sys.argv[1:] or ["ddia", "database-internals", "ai-engineering", "hands-on-llms"]:
        r = gaps(b); print(f"[{b}] pages with possible gaps: {len(r)}  candidate headings: {sum(map(len, r.values()))}")
        for f, v in r.items(): print("   ", f, "->", "; ".join(v)[:300])
