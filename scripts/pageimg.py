#!/usr/bin/env python3
"""Render PDF pages of a book to PNG so you can LOOK at them (code indentation, tables, layout). macOS only.
usage: python3 scripts/pageimg.py <slug> <page> [<page> ...]      (0-based PDF page numbers, same as pages/NNNN.txt)
writes /tmp/pageimg/<slug>-NNNN.png (2x scale) and prints the paths; open them with the Read tool."""
import os, subprocess, sys, json
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SW = os.path.join(W, "scripts", "pdfcrop.swift"); BIN = "/tmp/pdfcrop_bin"
if not os.path.exists(BIN) or os.path.getmtime(BIN) < os.path.getmtime(SW): subprocess.run(["swiftc", "-O", SW, "-o", BIN], check=True)
slug = sys.argv[1]; pdf = os.environ.get("BOOK_PDF") or sys.exit("Set BOOK_PDF to the path of the original PDF"); os.makedirs("/tmp/pageimg", exist_ok=True)
import pypdf, logging; logging.disable(logging.CRITICAL)
r = pypdf.PdfReader(pdf); tasks = []
for p in map(int, sys.argv[2:]):
    pg = r.pages[p]; tasks.append({"page": p, "out": f"/tmp/pageimg/{slug}-{p:04d}.png", "x0": 0, "y0": 0, "x1": float(pg.mediabox.width), "y1": float(pg.mediabox.height)})
json.dump(tasks, open("/tmp/pageimg/tasks.json", "w"))
out = subprocess.run([BIN, pdf, "/tmp/pageimg/tasks.json", "2"], capture_output=True, text=True).stdout
print(out.strip())
