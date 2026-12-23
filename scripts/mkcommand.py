#!/usr/bin/env python3
"""Regenerate the global Wibey /add-book-in-library command from docs/NEW_BOOK_PROMPT.md (run after editing the prompt)."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "docs", "NEW_BOOK_PROMPT.md")).read()
body = src.split("\n---\n", 1)[1].strip()
ARGS = """Arguments given: `$ARGUMENTS`
Read them as: **1) Book PDF path**, **2) slug** (short, lowercase, dashes), **3) card colour hue (0–360)**.
- If the PDF path is missing, ask for it once, then go on without more questions.
- If the slug is missing, make one from the book title.
- If the hue is missing, pick one that no other book in `books/*/book.json` uses.
- Copy the PDF into `/Users/m0s1a4v/code/add-book-in-library/pdfs/` (keep my original where it is) and work only from that copy, so the book can be consulted later. Never leave a copy in the chat or session folder.
- Check that the PDF exists and that `books/<slug>` does not already exist. Stop and say so if either check fails.
"""
body, n = re.subn(r"- \*\*Book PDF:\*\*.*\n- \*\*Slug:\*\*.*\n- \*\*Card colour hue.*\n", ARGS, body)
assert n == 1, "placeholder block not found"
FM = """---
name: add-book-in-library
description: Add a new book (PDF) to the offline Learning Library and build its full illustrated, simple-English study edition with all of the reader's rules (book figures colour-filled only, icon-based new diagrams, strict sequence diagrams, What/Why/How/Example/Pros-cons/Alternatives structure, interview-first priority tags). Usage: /add-book-in-library <pdf-path> <slug> <hue>
---

"""
out = os.path.expanduser("~/.wibey/commands/add-book-in-library.md")
open(out, "w").write(FM + body + "\n")
print("wrote", out)
