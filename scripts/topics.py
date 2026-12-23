"""List book outline headings per section page and flag those not found among the page's headings/text."""
import json, re, glob, os, sys, html as H
def norm(s): return re.sub(r"[^a-z0-9]+", " ", H.unescape(s).lower()).strip()
def run(b, verbose=False):
    B = f"books/{b}"; o = json.load(open(f"{B}/outline.json")); m = json.load(open(f"{B}/manifest.json"))
    miss_all = {}
    secs = {norm(x["title"]) for c in m for x in c["sections"]} | {norm(c["title"]) for c in m}
    owned = {}
    for c in m:
        for x in c["sections"]:
            for sb in x["subs"]: owned[norm(sb["title"])] = x["file"]
    for c in m:
        for s in c["sections"]:
            fp = f"{B}/content/{s['file']}"
            if not os.path.exists(fp): continue
            t = open(fp).read()
            heads = norm(" | ".join(re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>", t, re.S)))
            body = norm(re.sub(r"<[^>]+>", " ", t))
            want = [x for x in o if s["start"] <= x[2] <= s["end"] and x[1].strip() != s["title"].strip()
                    and not re.match(r"(Chapter \d+|Part [IVX]+|Summary|Conclusion|References|Further Reading)", x[1])]
            miss = []
            for d, title, p in want:
                k = norm(title)
                if k in secs or (k in owned and owned[k] != s["file"]): continue
                if k and k not in heads:
                    miss.append((title, p, "in text" if k in body else "ABSENT"))
            if miss: miss_all[s["file"]] = miss
    return miss_all
if __name__ == "__main__":
    for b in sys.argv[1:] or ["ddia", "database-internals", "ai-engineering", "hands-on-llms"]:
        r = run(b); n = sum(len(v) for v in r.values()); a = sum(1 for v in r.values() for x in v if x[2] == "ABSENT")
        print(f"[{b}] headings not used as a heading: {n} (absent from page entirely: {a})")
        for f, v in r.items():
            for x in v:
                if x[2] == "ABSENT": print("   ", f, "|", x[0], "| p", x[1])
