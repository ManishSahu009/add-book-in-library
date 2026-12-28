#!/usr/bin/env python3
"""Generic figure extractor (run inside books/<slug>/, needs pages/, manifest.json and env BOOK_PDF = path of the original PDF; nothing is copied into the project).
Writes figures/fig-C-N.(png|jpg) + figs.json, cover.jpg. Prints per-chapter image/caption counts."""
import sys, pypdf, zlib, struct, re, os, json, subprocess
import os, sys
BOOK_PDF = os.environ.get("BOOK_PDF")
if not BOOK_PDF or not os.path.isfile(BOOK_PDF):
    sys.exit("Set BOOK_PDF to the path of the original PDF, e.g. BOOK_PDF=\"/path/to/Book.pdf\" python3 %s" % sys.argv[0])
from collections import Counter, defaultdict
r = pypdf.PdfReader(BOOK_PDF)
man = json.load(open("manifest.json"))
MINW = int(os.environ.get("MINW", "200"))

def chap_of(p):
    for c in man:
        if c["start"] <= p <= c["end"]: return c["n"]

def png(fn, w, h, raw, ch):
    stride = w * ch
    rows = b"".join(b"\x00" + raw[y*stride:(y+1)*stride] for y in range(h))
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    ct = {1: 0, 2: 4, 3: 2, 4: 6}[ch]
    open(fn, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))

def decode(v):
    """return (kind, payload): ('jpg', bytes) or ('png', (w,h,raw,ch)) or None"""
    w, h = v["/Width"], v["/Height"]
    filt = v.get("/Filter")
    if isinstance(filt, pypdf.generic.ArrayObject): filt = filt[-1] if len(filt) else None
    cs = v.get("/ColorSpace"); cs = cs.get_object() if hasattr(cs, "get_object") else cs
    bpc = v.get("/BitsPerComponent", 8)
    if filt == "/DCTDecode":
        if cs == "/DeviceCMYK": return None
        return ("jpg", v._data)
    if filt not in ("/FlateDecode", None) or bpc != 8: return None
    data = v.get_data()
    ncomp = None; palette = None
    if cs == "/DeviceRGB": ncomp = 3
    elif cs == "/DeviceGray": ncomp = 1
    elif cs == "/DeviceCMYK": ncomp = 4
    elif isinstance(cs, list) or isinstance(cs, pypdf.generic.ArrayObject):
        kind = cs[0]
        if kind == "/ICCBased": ncomp = int(cs[1].get_object().get("/N", 3))
        elif kind == "/Indexed":
            base = cs[1].get_object() if hasattr(cs[1], "get_object") else cs[1]
            if base != "/DeviceRGB" and not (isinstance(base, (list, pypdf.generic.ArrayObject)) and base[0] == "/ICCBased"): return None
            lut = cs[3].get_object()
            lut = lut.get_data() if hasattr(lut, "get_data") else bytes(lut)
            palette = lut; ncomp = 1
    if ncomp is None: return None
    if len(data) < w * h * ncomp: return None
    if palette is not None:
        raw = b"".join(palette[b*3:b*3+3] for b in data[:w*h]); ch = 3
    elif ncomp == 4:
        out = bytearray(w * h * 3)
        for j in range(w * h):
            c_, m_, y_, k_ = data[j*4:j*4+4]
            out[j*3] = 255 - min(255, c_ + k_); out[j*3+1] = 255 - min(255, m_ + k_); out[j*3+2] = 255 - min(255, y_ + k_)
        raw = bytes(out); ch = 3
    else:
        raw = data[:w*h*ncomp]; ch = ncomp
    if "/SMask" in v and ch in (1, 3):
        a = v["/SMask"].get_object().get_data()
        if len(a) >= w * h:
            raw = b"".join(raw[j*ch:j*ch+ch] + a[j:j+1] for j in range(w * h)); ch += 1
    return ("png", (w, h, raw, ch))

def page_images(pg):
    out = []
    def walk(res, depth=0):
        if not res or depth > 3: return
        res = res.get_object()
        xo = res.get("/XObject")
        if not xo: return
        for k, v in xo.get_object().items():
            v = v.get_object()
            if v.get("/Subtype") == "/Image": out.append(v)
            elif v.get("/Subtype") == "/Form": walk(v.get("/Resources"), depth + 1)
    walk(pg.get("/Resources"))
    return out

# captions
caps = {}
for i in range(len(r.pages)):
    txt = open(f"pages/{i:04d}.txt").read()
    for m in re.finditer(r"^\s*Figure (\d+)-(\d+)\.\s*(.*)$", txt, re.M):
        caps.setdefault((int(m.group(1)), int(m.group(2))), (i, m.group(3).strip()))
    # Manning style "Figure 1.8 The ..." (no period after the number; caption text starts with a capital letter)
    for m in re.finditer(r"^\s*Figure (\d+)\.(\d+) +([A-Z0-9\u201c\"(].*)$", txt, re.M):
        caps.setdefault((int(m.group(1)), int(m.group(2))), (i, m.group(3).strip()))
# images in chapter pages
cand = []; dimc = Counter()
for c in man:
    for i in range(c["start"], c["end"] + 1):
        for v in page_images(r.pages[i]):
            w, h = v["/Width"], v["/Height"]
            if w < MINW and h < MINW: continue
            cand.append((i, v)); dimc[(w, h)] += 1
deco = {d for d, n in dimc.items() if n >= 4}   # repeated icons (notes/tips/warnings)
os.makedirs("figures", exist_ok=True)
byc = defaultdict(list)
for i, v in cand:
    if (v["/Width"], v["/Height"]) in deco: continue
    byc[chap_of(i)].append((i, v))
meta = []; problems = []
for c in man:
    n = c["n"]; lst = byc.get(n, [])
    nums = sorted(k for (cc, k) in caps if cc == n)
    flag = "" if len(lst) == len(nums) else "  <-- MISMATCH"
    print(f"ch {n}: images {len(lst)} captions {len(nums)}{flag}")
    if flag:
        problems.append(n)
        print("    image pages:", [i for i, _ in lst]); print("    caption pages:", [caps[(n, k)][0] for k in nums])
    # align by page: assign each caption to the nearest unused image on same/previous/next page
    used = set()
    for k in nums:
        cp = caps[(n, k)][0]
        best = None
        for j, (i, v) in enumerate(lst):
            if j in used: continue
            dist = abs(i - cp) + (0 if i <= cp else 0.5)
            if best is None or dist < best[0]: best = (dist, j)
        if best is None or best[0] > 1.5: print(f"    no image for figure {n}-{k} (caption page {cp})"); continue
        j = best[1]; used.add(j); i, v = lst[j]
        d = decode(v)
        if not d: print(f"    cannot decode figure {n}-{k}"); continue
        name = f"fig-{n}-{k}"
        if d[0] == "jpg": fn = name + ".jpg"; open("figures/" + fn, "wb").write(d[1])
        else: fn = name + ".png"; png("figures/" + fn, *d[1])
        meta.append({"file": fn, "page": i, "fig": f"{n}-{k}", "caption": caps[(n, k)][1], "cap_page": cp, "w": v["/Width"], "h": v["/Height"]})
# multiple images for one figure (e.g. split panels) are left unused; report them
json.dump(meta, open("figs.json", "w"), indent=1)
print("figures:", len(meta), "captions:", len(caps), "decorative dims skipped:", sorted(deco))
# cover
for v in page_images(r.pages[0]):
    d = decode(v)
    if d and d[0] == "jpg":
        open("cover-full.jpg", "wb").write(d[1])
        subprocess.run(["sips", "-Z", "900", "cover-full.jpg", "--out", "cover.jpg"], stdout=subprocess.DEVNULL)
        os.remove("cover-full.jpg"); print("cover.jpg written"); break
