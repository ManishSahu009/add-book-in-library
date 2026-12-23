#!/usr/bin/env python3
"""Replace every 'Book figure N · redrawn in colour' SVG with the book's own figure (img), keeping id, data-viz,
caption text and fig-notes. Converted figures get data-recheck="1" so the caption/notes are reviewed against the
original. Usage: unredraw.py [--dry]"""
import re, glob, sys

FIG = re.compile(r'<figure class="diagram[^"]*"([^>]*)>((?:(?!</figure>)[\s\S])*?redrawn in colour(?:(?!</figure>)[\s\S])*?)</figure>')

def convert(m):
    attrs, body = m.group(1), m.group(2)
    fid = re.search(r'id="([^"]+)"', attrs)
    viz = re.search(r'data-viz="([^"]+)"', attrs)
    img = re.search(r'<img\b[^>]*>', body)
    if not img: return m.group(0)
    imgtag = re.sub(r'alt="Book figure [\d-]+:\s*', 'alt="', img.group(0))
    cap = re.search(r'<figcaption>([\s\S]*?)</figcaption>', body)
    cap = cap.group(1) if cap else ""
    cap = re.sub(r'\s*·\s*redrawn in colour', '', cap)
    notes = re.search(r'<div class="fig-notes">[\s\S]*?</div>', body)
    out = f'<figure class="book-fig"{" id=%s" % chr(34) + fid.group(1) + chr(34) if fid else ""}{" data-viz=%s" % chr(34) + viz.group(1) + chr(34) if viz else ""} data-recheck="1">'
    out += f'<div class="fig-frame">{imgtag}</div>\n<figcaption>{cap}</figcaption>'
    if notes: out += "\n" + notes.group(0)
    return out + "</figure>"

if __name__ == "__main__":
    tot = 0
    for fp in sorted(glob.glob("books/*/content/*.html")):
        s = open(fp).read()
        n = len(FIG.findall(s))
        if not n: continue
        s2 = FIG.sub(convert, s); tot += n
        left = s2.count("redrawn in colour")
        print(f"{fp}: {n} converted" + (f", {left} LEFT" if left else ""))
        if "--dry" not in sys.argv: open(fp, "w").write(s2)
    print("total", tot)
