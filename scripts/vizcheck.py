#!/usr/bin/env python3
"""Visual + structure check for section pages (rules: VISUAL_PASS.md).
Usage: vizcheck.py FILE...   -> OK or problems (exit 1 on problems)
       vizcheck.py --all     -> per-book totals
Problems:
  NOFIG    h2 topic with no figure at all (book figure or diagram), unless <!-- viz-skip: reason -->
  REDRAW   a book figure is still redrawn / mentions a redraw, or data-recheck="1" is still set
  SEQWHY   a sequence diagram without data-seq-why="…" (sequence diagrams only where order over time teaches the topic)
  NOICON   a new diagram that shows people/machines/storage/models but uses no icon (<use href="#ic-…">)
  BADICON  an icon id that does not exist in src/icons.svg
  STEPS    a topic missing parts of the explanation structure (what/why/how/example/pros-cons/alternatives),
           unless <!-- steps-skip: part,part: reason --> is in that topic"""
import re, sys, glob, os, json, html as H

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = set(re.findall(r'<symbol id="(ic-[^"]+)"', open(os.path.join(W, "src", "icons.svg")).read()))
FIG = re.compile(r"<figure\b([^>]*)>(.*?)</figure>", re.S)
ENTITY = re.compile(r"\b(users?|clients?|customers?|servers?|nodes?|leaders?|followers?|replicas?|databases?|DB|disks?|SSD|HDD|"
                    r"memory|RAM|caches?|CPU|GPU|browsers?|apps?|laptops?|phones?|LLM|models?|agents?|data ?centers?|"
                    r"datacenters?|network|queues?|brokers?|load balancer|files?|logs?)\b", re.I)
NEED = {"high": ["what", "why", "how", "example", "proscons", "alternatives"],
        "medium": ["what", "why", "how", "example", "proscons", "alternatives"],
        "low": ["what", "how", "example"]}

def text(h): return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

def prio_for(fp):
    pj = os.path.join(os.path.dirname(os.path.dirname(fp)), "priority.json")
    try: return json.load(open(pj))
    except Exception: return {}

def check(fp):
    name = os.path.basename(fp); t = open(fp).read(); probs = []; n = 0
    if name.startswith("chapter-"): return n, probs
    prio = prio_for(fp)
    for seg in re.split(r"(?=<h2\b)", t)[1:]:
        if 'class="revision"' in seg[:200]: continue
        n += 1
        hid = re.search(r'<h2[^>]*id="([^"]+)"', seg); hid = hid.group(1) if hid else "?"
        tag = f"{name}#{hid}"
        figs = FIG.findall(seg)
        if not figs and "viz-skip:" not in seg: probs.append(f"NOFIG {tag}")
        for attrs, body in figs:
            fid = re.search(r'id="([^"]+)"', attrs); fid = fid.group(1) if fid else "?"
            if "redrawn" in body or 'data-recheck' in attrs or '<details class="orig"' in body and "book-fig" not in attrs:
                probs.append(f"REDRAW {tag} {fid}")
            is_seq = re.search(r'data-viz="[^"]*\bseq\b', attrs) or "fig-tag seq" in body
            if is_seq and "data-seq-why=" not in attrs: probs.append(f"SEQWHY {tag} {fid}")
            new = "book-fig" not in attrs and ("<svg" in body or "html-dg" in attrs)
            uses = re.findall(r'href="#(ic-[^"]+)"', body)
            for u in uses:
                if u not in ICONS: probs.append(f"BADICON {tag} {fid} {u}")
            if new and not uses:
                labels = " ".join(re.findall(r"<text\b[^>]*>([\s\S]*?)</text>", body)) + " " + " ".join(re.findall(r'<div class="node[^"]*">([\s\S]*?)</div>', body))
                m = ENTITY.search(text(labels))
                if m: probs.append(f"NOICON {tag} {fid} (shows “{m.group(0)}”)")
        p = prio.get(f"{name}#{hid}", {}).get("p", "medium")
        have = set(re.findall(r'data-step="([a-z]+)"', seg))
        if 'class="example' in seg: have.add("example")
        if 'class="proscons' in seg: have.add("proscons")
        if 'class="alts' in seg: have.add("alternatives")
        for sk in re.findall(r"<!--\s*steps-skip:\s*([a-z ,]+):", seg): have |= {x.strip() for x in sk.split(",")}
        miss = [x for x in NEED[p] if x not in have]
        if miss: probs.append(f"STEPS {tag} ({p}) missing: {', '.join(miss)}")
    return n, probs

if __name__ == "__main__":
    if sys.argv[1:] == ["--all"]:
        for b in sorted(glob.glob("books/*/content")):
            tot = 0; c = {}
            for fp in sorted(glob.glob(b + "/ch*.html")):
                k, p = check(fp); tot += k
                for x in p: c[x.split()[0]] = c.get(x.split()[0], 0) + 1
            print(f"{b.split('/')[1]}: h2 topics {tot}, " + (", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "all OK"))
        sys.exit(0)
    allp = []
    for fp in sys.argv[1:]: allp += check(fp)[1]
    print("OK" if not allp else "\n".join(allp))
    sys.exit(1 if allp else 0)
