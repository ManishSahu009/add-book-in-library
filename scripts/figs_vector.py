#!/usr/bin/env python3
"""Figure extractor for books whose diagrams are VECTOR drawings (nothing to extract with figs3.py).
Run inside books/<slug>/ (needs pages/, manifest.json and env BOOK_PDF = path of the original PDF). macOS only (PDFKit via scripts/pdfcrop.swift).
Layout assumed (Manning style): the figure sits directly above its caption "Figure C.N ..." (caption font = sans demi),
body text is serif, diagram labels use other fonts. For each caption the crop band runs from the last text line above
the figure down to the caption, then the renderer trims the white margins.
Writes figures/fig-C-N.png + figs.json (same format as figs3.py). Env: SCALE (default 3), CAPFONT (default FranklinGothic-Demi),
BODYFONTS (comma list of font-name fragments that block the figure top; default NewBaskerville,FranklinGothic)."""
import os, re, sys, json, subprocess, pypdf
import os, sys
BOOK_PDF = os.environ.get("BOOK_PDF")
if not BOOK_PDF or not os.path.isfile(BOOK_PDF):
    sys.exit("Set BOOK_PDF to the path of the original PDF, e.g. BOOK_PDF=\"/path/to/Book.pdf\" python3 %s" % sys.argv[0])
SCALE = os.environ.get("SCALE", "3")
CAPFONT = os.environ.get("CAPFONT", "FranklinGothic-Demi")
BODY = tuple(os.environ.get("BODYFONTS", "NewBaskerville,FranklinGothic").split(","))
FULLWIDTH = set(filter(None, os.environ.get("FULLWIDTH", "").split(",")))   # figs whose caption is indented but the figure is not beside it (e.g. 4-7: caption in the empty corner beside a wide, tall figure)
HEADER_Y = 20          # points from the page top that hold the running header
SW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pdfcrop.swift")
BIN = "/tmp/pdfcrop_bin"
if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(SW):
    subprocess.run(["swiftc", "-O", SW, "-o", BIN], check=True)

r = pypdf.PdfReader(BOOK_PDF)
man = json.load(open("manifest.json"))
chapters = {c["n"] for c in man}

def frags(pg):
    out = []
    def v(text, cm, tm, fd, fs):
        if not text.strip(): return
        a, b, c, d, e, f = tm; A, B, C, D, E, F = cm
        x = e * A + f * C + E; y = e * B + f * D + F
        font = (fd or {}).get("/BaseFont", "?") if fd else "?"
        out.append((y, x, font, text.strip()))
    pg.extract_text(visitor_text=v)
    return out

tasks = []; meta = []; os.makedirs("figures", exist_ok=True)
for i, pg in enumerate(r.pages):
    txt = open(f"pages/{i:04d}.txt").read()
    if not re.search(r"Figure (?:\d+|[A-E])\.\d+ +[A-Z0-9“\"(]", txt): continue
    H = float(pg.mediabox.height); W = float(pg.mediabox.width)
    fr = frags(pg)
    caps = [(y, x, t) for y, x, f, t in fr if CAPFONT in f and re.match(r"Figure (\d+|[A-E])\.(\d+)\b", t)]
    for y, x, t in sorted(caps, reverse=True):
        m = re.match(r"Figure (\d+|[A-E])\.(\d+)\b", t); C, N = (int(m.group(1)) if m.group(1).isdigit() else 8 + ord(m.group(1)) - 65), int(m.group(2))   # appendix A..E -> chapters 8..12 (books whose manifest numbers appendices after the chapters)
        if C not in chapters: continue
        # caption text = this line + following caption-font lines with ~12pt spacing
        lines = sorted([(yy, tt) for yy, xx, ff, tt in fr if CAPFONT in ff and yy <= y + 1 and abs(xx - x) < 40], reverse=True)
        cap = []; last = y
        for yy, tt in lines:
            if yy > y + 1: continue
            if last - yy > 14: break
            cap.append(tt); last = yy
        caption = re.sub(r"\s+", " ", " ".join(cap)); caption = re.sub(r"^Figure (?:\d+|[A-E])\.\d+\s*", "", caption).replace("- ", "")
        # text that is NOT part of the figure (prose, headings, other captions)
        capset = {id(1)}
        def is_block(ff, tt): return any(b in ff for b in BODY) and not re.match(r"Figure (?:\d+|[A-E])\.\d+\b", tt)
        capy = {yy for yy, tt in lines if last <= yy <= y + 1} | {y}
        above = [yy for yy, xx, ff, tt in fr if yy > y + 12 and yy < H - HEADER_Y and is_block(ff, tt)]
        top = (min(above) - 6) if above else H - HEADER_Y
        side = x > 150   # caption sits beside the figure (right column): figure is to its left
        if side:
            below = [yy for yy, xx, ff, tt in fr if yy < last - 8 and is_block(ff, tt) and not (CAPFONT in ff and abs(xx - x) < 40)]
            bottom = (max(below) + 11) if below else 40
            x1 = W if f"{C}-{N}" in FULLWIDTH else x - 5
        else:
            bottom = y + 11; x1 = W
        if top - bottom < 20: print(f"  figure {C}-{N}: band too small ({top - bottom:.0f}pt) on page {i}"); continue
        name = f"fig-{C}-{N}"
        tasks.append({"page": i, "out": os.path.abspath(f"figures/{name}.png"), "x0": 0, "x1": x1, "y0": bottom, "y1": top})
        meta.append({"file": name + ".png", "page": i, "fig": f"{C}-{N}", "caption": caption, "cap_page": i})
json.dump(tasks, open("/tmp/figtasks.json", "w"))
res = subprocess.run([BIN, os.path.abspath(BOOK_PDF), "/tmp/figtasks.json", SCALE], capture_output=True, text=True)
sizes = {}
for line in res.stdout.splitlines():
    p = line.rsplit(" ", 2)
    if len(p) == 3 and p[1].isdigit(): sizes[os.path.basename(p[0])] = (int(p[1]), int(p[2]))
    else: print("  render problem:", line)
final = []
for m in meta:
    if m["file"] in sizes: m["w"], m["h"] = sizes[m["file"]]; final.append(m)
final.sort(key=lambda m: [int(x) for x in m["fig"].split("-")])
json.dump(final, open("figs.json", "w"), indent=1)
caps_total = sum(len(re.findall(r"Figure (?:\d+|[A-E])\.\d+ +[A-Z0-9“\"(]", open(f"pages/{i:04d}.txt").read())) for i in range(len(r.pages)))
print(f"figures rendered: {len(final)} (caption-like lines in text: {caps_total})")
