#!/usr/bin/env python3
"""Render site diagrams to PNG (macOS Quick Look) and lint their layout.

usage:
  python3 scripts/render_dg.py books/<slug>/content/<file>.html            # all diagrams on that page
  python3 scripts/render_dg.py books/<slug>/content/<file>.html dg-lsm-write-path [more ids]
Writes dgpng/<slug>__<page>__<id>.png (rendered at 1.25x, light theme) and prints lint warnings:
  - text likely overflowing its enclosing box / the viewBox
  - text likely overlapping other text
  - text smaller than 12.5px, too many words on one line
"""
import re, os, sys, subprocess, html

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = open(os.path.join(W, "src", "site.css")).read()
ICONDEFS = re.search(r"<defs>([\s\S]*)</defs>", open(os.path.join(W, "src", "icons.svg")).read()).group(1)
OUT = os.path.join(W, "dgpng"); os.makedirs(OUT, exist_ok=True)

root = re.search(r":root\{([\s\S]*?)\n\}", CSS).group(1)
rules = "\n".join(l for l in CSS.splitlines() if l.startswith("svg.dg"))
STYLE = ("<style>svg{" + root + ";--text:#1a1d24;--muted:#6b7280;--bg-raise:#fff;--border:#e6e8ec;--border-2:#d6d9df;"
         "--accent:hsl(243 75% 58%);--font-sans:-apple-system,'Helvetica Neue',Helvetica,Arial,sans-serif;--font-mono:Menlo,monospace}" + rules + "</style>")
MARK = "".join(f'<marker id="arw{s}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var({v})"/></marker>'
               for s, v in [("", "--dg-line"), ("1", "--c1"), ("2", "--c2"), ("3", "--c3"), ("4", "--c4"), ("5", "--c5"), ("6", "--c6")])

def size(cls):
    if "t-xl" in cls: return 19
    if "t-lg" in cls: return 16.5
    if "t-sm" in cls or "t-mono" in cls or "step-t" in cls: return 12.5
    return 14

def width(txt, cls):
    fs = size(cls)
    per = 0.62 if "t-mono" in cls else (0.58 if "t-b" in cls or "t-xl" in cls else 0.54)
    w = 0
    for ch in txt:
        w += fs * (0.3 if ch in " .,:;'|!il" else (0.75 if ch in "MWmw@%" else per))
    return w

def num(a, k, d=0.0):
    m = re.search(r'\b' + k + r'="(-?[\d.]+)"', a); return float(m.group(1)) if m else d

def lint(svg):
    probs = []
    vb = re.search(r'viewBox="([\d.\- ]+)"', svg)
    vx, vy, vw, vh = [float(x) for x in vb.group(1).split()] if vb else (0, 0, 720, 300)
    rects = []
    for m in re.finditer(r"<rect\b([^>]*)/?>", svg):
        a = m.group(1)
        if 'width="100%"' in a: continue
        rects.append((num(a, "x"), num(a, "y"), num(a, "width"), num(a, "height")))
    boxes = []
    for m in re.finditer(r"<text\b([^>]*)>([\s\S]*?)</text>", svg):
        a, inner = m.group(1), m.group(2)
        if re.search(r"transform=", a): continue
        cls = (re.search(r'class="([^"]*)"', a) or [None, ""])[1]
        x, y = num(a, "x"), num(a, "y")
        spans = re.findall(r"<tspan\b([^>]*)>([^<]*)</tspan>", inner) or [("", inner)]
        for sa, t in spans:
            t = html.unescape(re.sub(r"<[^>]+>", "", t))
            if not t.strip(): continue
            sx = num(sa, "x", x); sy = num(sa, "y", y) if 'y="' in sa else y + num(sa, "dy", 0)
            w = width(t, cls); fs = size(cls)
            anchor = "mid" if ("mid" in cls.split() or "step-t" in cls or 'text-anchor="middle"' in a) else ("end" if "end" in cls.split() or 'text-anchor="end"' in a else "start")
            x0 = sx - w / 2 if anchor == "mid" else (sx - w if anchor == "end" else sx)
            box = (x0, sy - fs * 0.8, w, fs)
            if "step-t" not in cls: boxes.append((box, t))
            if fs < 12.4: probs.append(f'text smaller than 12.5px: "{t[:40]}"')
            if len(t.split()) > 9: probs.append(f'long line ({len(t.split())} words) – move prose to the caption or wrap: "{t[:50]}"')
            if x0 < vx + 2 or x0 + w > vx + vw - 2 or box[1] < vy or sy + fs * 0.25 > vy + vh:
                probs.append(f'text may extend outside the viewBox: "{t[:40]}"')
            cx, cy = x0 + w / 2, sy - fs * 0.3
            enc = [r for r in rects if r[0] < cx < r[0] + r[2] and r[1] < cy < r[1] + r[3]]
            if enc:
                r = min(enc, key=lambda r: r[2] * r[3])
                if x0 < r[0] + 3 or x0 + w > r[0] + r[2] - 3:
                    probs.append(f'text may overflow its box (~{int(w)}px text in {int(r[2])}px box): "{t[:40]}"')
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            (a, ta), (b, tb) = boxes[i], boxes[j]
            ox = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]); oy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
            if ox > 4 and oy > 3: probs.append(f'texts may overlap: "{ta[:25]}" / "{tb[:25]}"')
    return probs, vw, vh

def main():
    f = sys.argv[1]; ids = sys.argv[2:]
    h = open(f).read(); base = os.path.basename(f)[:-5]
    bm = re.search(r"books/([^/]+)/content/", os.path.abspath(f)); base = (bm.group(1) + "__" if bm else "") + base
    total = 0
    for m in re.finditer(r'<figure class="diagram[^"]*"(?: id="([^"]*)")?[^>]*>([\s\S]*?)</figure>', h):
        fid = m.group(1) or "noid"
        if ids and fid not in ids: continue
        sm = re.search(r'<svg class="dg"[\s\S]*?</svg>', m.group(2))
        if not sm: continue
        svg = sm.group(0)
        probs, vw, vh = lint(svg)
        s2 = svg.replace('<svg class="dg"', '<svg xmlns="http://www.w3.org/2000/svg" class="dg"', 1)
        s2 = re.sub(r"(<svg[^>]*>)", lambda x: x.group(1) + STYLE + "<defs>" + MARK + ICONDEFS + '</defs><rect width="100%" height="100%" fill="#ffffff"/>', s2, 1)
        s2 = s2.replace("&nbsp;", "&#160;")
        sp = os.path.join(OUT, f"{base}__{fid}.svg"); open(sp, "w").write(s2)
        px = int(max(vw, vh) * 1.25)
        subprocess.run(["qlmanage", "-t", "-s", str(px), "-o", OUT, sp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        png = sp + ".png"; final = os.path.join(OUT, f"{base}__{fid}.png")
        if os.path.exists(png): os.replace(png, final)
        os.remove(sp)
        total += 1
        print(f"== {fid}: {final if os.path.exists(final) else 'RENDER FAILED'}  ({len(probs)} lint warning(s))")
        for p in sorted(set(probs)): print("   -", p)
    if not total: print("no matching diagrams")

if __name__ == "__main__":
    main()
