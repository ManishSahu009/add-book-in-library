# Adding a new book to the library

Project root: `/Users/m0s1a4v/code/add-book-in-library`. Run everything from the project root.

1. **Create the book folder**
   `mkdir -p books/<slug>` and copy the PDF into the project (`cp "/path/to/Book.pdf" ../pdfs/`) and symlink that copy: `ln -s "$PWD/../pdfs/Book.pdf" books/<slug>/book.pdf`. Every book's PDF stays in `pdfs/` for later reference.
   Write `books/<slug>/book.json` (copy one from another book and edit: order, short, title, subtitle,
   authors, edition, publisher, topic, hue 0-360 for the card colour, blurb).
2. **Extract text and outline** — `cd books/<slug> && mkdir -p pages && python3 ../../scripts/extract.py book.pdf`
   → `pages/NNNN.txt`, `outline.json`.
3. **Manifest** — still inside `books/<slug>`: `python3 ../../scripts/manifest2.py` → `manifest.json`
   (chapters, sections, h2 ids, page ranges). Then `cd ../..`.
4. **Figures + cover** — `cd books/<slug> && python3 ../../scripts/figs3.py && cd ../..`
   → `figures/fig-C-N.*`, `figs.json`. Render a cover: `qlmanage -t -s 1000 -o /tmp book.pdf`, then
   `sips -s format jpeg -Z 900 /tmp/book.pdf.png --out books/<slug>/cover.jpg`.
5. **Concepts** — write `books/<slug>/concepts.txt` (`key | owner-section | label`, one per line).
6. **Content** — add the book's jobs to `jobs/jobs.json`, generate briefs with
   `python3 jobs/mkprompt.py <id> > jobs/p<id>.txt`, and have one agent write each brief
   (spec: `AUTHORING2.md` + `DIAGRAMS.md`). Each fragment must pass
   `python3 scripts/build.py --check books/<slug>/content/<file>.html`.
7. **Build** — `python3 scripts/build.py` (all books) or `python3 scripts/build.py <slug>`.
   Must report `report items: 0  link problems: 0`. `python3 scripts/qa.py` checks figure coverage and duplicates.
8. **Ship** — `library/index.html` lists every book automatically. Zip the `library/` folder.

## Topic priorities (interview / career)
1. `python3 scripts/topiclist.py <slug>` → `jobs/prio/<slug>.tsv` (every h2 topic with its tldr).
2. Rate each line with the rubric in `PRIORITY.md`; write `key<TAB>high|medium|low<TAB>why` lines.
3. Save as `books/<slug>/priority.json` (`{"file.html#h2-id": {"p": "high", "why": "…"}}`).
4. Rebuild. The build adds the badge + reason under every rated h2, priority counts in the page header,
   coloured dots in the "On this page" outline, and a "Study by priority" list on the book home page.

## Simple English, examples and diagrams
After the content is written, run the plain-language pass (spec: `PLAIN_PASS.md`):
1. `python3 jobs/mkplain.py` writes one brief per job to `jobs/plain/x<id>.txt`, with the current checker counts.
2. One agent per brief revises its pages: short sentences and paragraphs, every term explained,
   an example for every concept, and a diagram where it helps.
3. `python3 scripts/plaincheck.py --all` must show 0 issues for every book (LONG / PARA / NOEX / NOFIG / HARD),
   and `python3 scripts/vizcheck.py --all` must show 0 missing. Then rebuild.
