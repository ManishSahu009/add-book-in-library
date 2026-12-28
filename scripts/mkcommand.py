#!/usr/bin/env python3
"""Regenerate the global Wibey /add-book-in-library command from docs/NEW_BOOK_PROMPT.md (run after editing the prompt)."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "docs", "NEW_BOOK_PROMPT.md")).read()
body = src.split("\n---\n", 1)[1].strip()
ARGS = """Arguments given: `$ARGUMENTS`
First, look for a token `mode=full` or `mode=short` anywhere in them and take it out of the list. Read what is left as:
**1) Book PDF path** (quote it; it may contain spaces), **2) slug** (short, lowercase, dashes), **3) card colour hue (0–360)**.
- Mode: if there is no `mode=` token, the mode is `full`. If the value is not `full` or `short`, stop and say so. Short mode is only used when I pass `mode=short`. Save the mode as `"mode"` in `books/<slug>/book.json` and follow section A0.
- If the PDF path is missing, ask for it once, then go on without more questions.
- If the slug is missing, make one from the book title.
- If the hue is missing, pick one that no other book in `books/*/book.json` uses.
- Work directly from the PDF at the path I gave (read-only). **Never copy, move or symlink it** into the project, a `pdfs/` folder or the chat/session folder, and never create `books/<slug>/book.pdf`. Export `BOOK_PDF="<that path>"` for the scripts that need it. The project and the built site must contain no PDF.
- Check that the PDF exists and that `books/<slug>` does not already exist. Stop and say so if either check fails.
"""
body, n = re.subn(r"- \*\*Book PDF:\*\*.*\n- \*\*Slug:\*\*.*\n- \*\*Card colour hue.*\n- \*\*Mode \(optional\):\*\*.*\n", ARGS, body)
assert n == 1, "placeholder block not found"
FM = """---
name: add-book-in-library
description: Add a new book (PDF) to the offline Learning Library and build its full illustrated, simple-English study edition with all of the reader's rules (book figures colour-filled only, icon-based new diagrams, strict sequence diagrams, What/Why/How/Example/Pros-cons/Alternatives structure, interview-first priority tags). Usage: /add-book-in-library <pdf-path> <slug> <hue> [mode=short]  (mode=full is the default; short keeps every topic, figure and code listing but has shorter theory)
---

"""
out = os.path.expanduser("~/.wibey/commands/add-book-in-library.md")
open(out, "w").write(FM + body + "\n")
print("wrote", out)
