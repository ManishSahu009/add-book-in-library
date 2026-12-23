#!/usr/bin/env python3
"""Simple-English + example/diagram check for section pages.
Usage: plaincheck.py FILE...      -> per-file problems, prints OK when clean (exit 1 otherwise)
       plaincheck.py --all        -> per-book summary
Rules (see PLAIN_PASS.md):
  - prose sentence > 25 words                         -> LONG
  - paragraph (<p>) with > 3 sentences or > 70 words  -> PARA
  - concept (element with data-def) whose block has no example -> NOEX
      block = from the concept's element through the following h3 question (stops at the 2nd next h3/h2); example = .example box, or the words
      "for example", "e.g.", "for instance", "imagine", "suppose", "say you", "such as", "like a", "think of"
  - concept whose h2 topic has no figure at all       -> NOFIG
  - page Flesch reading ease < 50                     -> HARD
Markers: <!-- plain-ok: reason --> right after a long sentence's paragraph silences LONG/PARA for that <p>;
         data-noex="reason" on the concept element silences NOEX (e.g. a pure name/acronym)."""
import re, sys, glob, os, html

EXW = re.compile(r"for example|e\.g\.|for instance|\bimagine\b|\bsuppose\b|\bsay you\b|\bsay we\b|such as|\blike a\b|\bthink of\b|\bpicture\b", re.I)
SKIP = re.compile(r"<(figure|pre|code|svg|table|script|style)\b[\s\S]*?</\1>|<div class=\"related\"[\s\S]*?</div>", re.I)

def text(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()

def sentences(t):
    t = re.sub(r"\b(e\.g|i\.e|etc|vs|Fig|Dr|Mr|Mrs|approx|no|al|Inc|St|Jr|cf)\.", lambda m: m.group(1).replace(".", ""), t)
    return [s for s in re.split(r'(?<=[.!?])[”"’]?\s+(?=[A-Z0-9“"(])', t) if len(s.split()) > 2]

def syl(w):
    w = w.lower().strip(".,;:!?()\"'“”’")
    if not w: return 0
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1: n -= 1
    return max(1, n)

def check(fp):
    name = os.path.basename(fp); raw = open(fp).read(); probs = []
    body = SKIP.sub(" ", raw)
    words = sents = sy = 0
    for m in re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>(\s*<!--\s*plain-ok)?", body):
        if m.group(2): continue
        t = text(m.group(1)); ss = sentences(t)
        if not ss: continue
        for s in ss:
            n = len(s.split()); words += n; sents += 1; sy += sum(syl(w) for w in s.split())
            if n > 25: probs.append(f"LONG {n}w: {s[:110]}")
        if len(ss) > 3 or len(t.split()) > 70: probs.append(f"PARA {len(ss)}s/{len(t.split())}w: {t[:90]}")
    for m in re.finditer(r"<li\b[^>]*>([\s\S]*?)</li>", body):
        for s in sentences(text(m.group(1))):
            n = len(s.split()); words += n; sents += 1; sy += sum(syl(w) for w in s.split())
            if n > 25: probs.append(f"LONG {n}w: {s[:110]}")
    fre = 206.835 - 1.015 * (words / max(1, sents)) - 84.6 * (sy / max(1, words)) if words else 100
    if fre < 50: probs.append(f"HARD reading ease {fre:.0f}")
    for seg in re.split(r"(?=<h2\b)", raw)[1:]:
        if 'class="revision"' in seg[:200]: continue
        hasfig = "<figure" in seg
        for m in re.finditer(r"<(\w+)\b([^>]*\bdata-def=\"[^\"]*\"[^>]*)>", seg):
            attrs = m.group(2)
            cid = re.search(r'id="([^"]+)"', attrs); cid = cid.group(1) if cid else "?"
            if not hasfig: probs.append(f"NOFIG {cid}")
            if "data-noex" in attrs: continue
            rest = seg[m.start():]
            hs = [x.start() for x in re.finditer(r"<h[23]\b", rest[5:])]
            block = rest[: hs[1] + 5] if len(hs) > 1 else rest
            if 'class="example' not in block and not EXW.search(text(block)):
                probs.append(f"NOEX {cid}")
    return probs, (words, sents, fre)

if __name__ == "__main__":
    if sys.argv[1:] == ["--all"]:
        for b in sorted(glob.glob("books/*/content")):
            c = {"LONG": 0, "PARA": 0, "NOEX": 0, "NOFIG": 0, "HARD": 0}; bad = 0; fres = []
            files = sorted(glob.glob(b + "/ch*-*-*.html"))
            for fp in files:
                p, (w, s, f) = check(fp); fres.append(f); bad += bool(p)
                for x in p: c[x.split()[0]] += 1
            print(f"{b.split('/')[1]}: pages {len(files)}, pages with issues {bad}, avg reading ease {sum(fres)/max(1,len(fres)):.0f}, " + ", ".join(f"{k} {v}" for k, v in c.items()))
        sys.exit(0)
    allp = []
    for fp in sys.argv[1:]:
        p, (w, s, f) = check(fp)
        allp += [f"{os.path.basename(fp)}: {x}" for x in p]
    print("OK" if not allp else "\n".join(allp))
    sys.exit(1 if allp else 0)
