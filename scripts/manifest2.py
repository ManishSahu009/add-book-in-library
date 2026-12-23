#!/usr/bin/env python3
"""Generic manifest from outline.json (run inside books/<slug>/).
Chapters = outline entries titled "Chapter N. Title" (any depth); sections = their direct children;
subsections = grandchildren. Parts ("Part I. ...") are recorded on chapters.
"""
import json, re, os
o = json.load(open("outline.json"))
def slug(s):
    s = s.lower().replace("’", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
SKIP = {"summary", "conclusion", "conclusions", "chapter summary"}
chap = []; cur = None; sec = None; part = None; cdepth = None
for i, (d, t, p) in enumerate(o):
    t = re.sub(r"\s+", " ", t).strip()
    pm = re.match(r"Part ([IVX]+)\. (.*)", t)
    if pm: part = {"num": pm.group(1), "title": pm.group(2)}; cur = None; continue
    m = re.match(r"Chapter (\d+)\. (.*)", t) or re.match(r"(\d+)(?![\d.]) (?!\d)(.+)$", t)   # "Chapter N. Title" or Manning-style "N Title"
    if m:
        n = int(m.group(1)); cdepth = d
        cur = {"n": n, "title": m.group(2), "file": f"chapter-{n:02d}.html", "start": p, "sections": []}
        if part: cur["part"] = part
        chap.append(cur); sec = None; continue
    if cur is None or cdepth is None: continue
    if d <= cdepth:
        cur["end_hint"] = p; cur = None; continue
    t = re.sub(r"^\d+\.\d+(\.\d+)* ", "", t)   # drop "1.2 " / "1.2.3 " numbering
    if d == cdepth + 1:
        if t.lower() in SKIP: cur["summary_page"] = p; sec = None; continue
        k = len(cur["sections"]) + 1
        short = "-".join(slug(t).split("-")[:4]) or f"s{k}"
        sec = {"title": t, "file": f"ch{cur['n']:02d}-{k}-{short}.html", "start": p, "subs": []}
        cur["sections"].append(sec)
    elif d == cdepth + 2 and sec is not None:
        sid = slug(t); ids = {x["id"] for x in sec["subs"]}
        while sid in ids: sid += "-2"
        sec["subs"].append({"title": t, "id": sid, "page": p})
# ends
for ci, c in enumerate(chap):
    nxt = chap[ci + 1]["start"] if ci + 1 < len(chap) else c.get("end_hint", c["start"] + 30)
    c["end"] = min(nxt, c.get("end_hint", nxt)) - 1 if ci + 1 < len(chap) else c.get("end_hint", nxt) - 1
    if ci + 1 < len(chap): c["end"] = max(c["end"], chap[ci + 1]["start"] - 1) if c.get("end_hint", 10**6) >= chap[ci + 1]["start"] else c["end"]
    ss = c["sections"]
    for si, s in enumerate(ss):
        s["end"] = ss[si + 1]["start"] if si + 1 < len(ss) else c.get("summary_page", c["end"])
    c.pop("end_hint", None)
json.dump(chap, open("manifest.json", "w"), indent=1)
for c in chap:
    print(c["file"], c["title"][:50], c["start"], c["end"], "part " + c["part"]["num"] if "part" in c else "")
    for s in c["sections"]: print("   ", s["file"], s["start"], s["end"], len(s["subs"]))
