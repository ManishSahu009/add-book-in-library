# Master prompt — add a new book to the Learning Library

Copy everything below the line into a new chat. Fill in the `<…>` values at the top.

---

Add a new book to my offline Learning Library and build its full illustrated, simple-English study edition.

- **Book PDF:** `<absolute path to the PDF, wherever it is>` — read it in place. Never copy it into the project, a `pdfs/` folder or the chat/session folder, and never symlink it.
- **Slug:** `<short-lowercase-slug, e.g. system-design-vol1>`
- **Card colour hue (0–360):** `<e.g. 210>`
- **Mode (optional):** `mode=full` (default) or `mode=short` — see section A0.

**Project root:** `/Users/m0s1a4v/code/add-book-in-library` — this is a normal project folder, not the chat's session folder.
Do all work there with absolute paths. Do not copy or create project files in the session folder.
**Run everything from the project root.** **Output:** `library/`. **Zip:** do not create or change `learning-library.zip` unless I explicitly ask for it.

The detailed specs are in `docs/`. Read them before you start: `docs/ADDING_A_BOOK.md`, `docs/AUTHORING2.md`, `docs/AUTHORING.md`
(components and cross-references), `docs/DIAGRAMS.md` (rubric), `docs/PRIORITY.md`, `docs/PLAIN_PASS.md` and `docs/VISUAL_PASS.md`.
**Where they conflict, the rules in this prompt win, then `docs/VISUAL_PASS.md`.** In particular, ignore the old rules that
say "redraw book figures as SVG" and "every topic needs an architecture diagram and a sequence diagram".

## A0. Mode: full (default) or short
`mode=short` can be given in any position in the arguments. If it is missing, the mode is `full`. Save it as `"mode"` in `books/<slug>/book.json`.
Every brief for a content job must state the mode and repeat the short-mode rules below when the mode is `short`.
- **full**: everything in section A, as written.
- **short**: the same site, with shorter theory. **Only the length of the explanatory prose changes.** Nothing else is dropped:
  - **Same as full:** every topic (every h2) and every concept in `concepts.txt`; every book figure (colour-filled, with caption, alt text and fig-notes);
    every new diagram and sequence diagram under the same rules (rule 4); **every code listing in full**, with its caption; the page furniture
    (rule 6), the explanation steps (rule 5), priority tags (rule 7), simple English (rule 2) and all the checks.
  - **Shorter theory (aim for about 60% of the words of a full page):**
    - Write the simple-English summary of each part: `what` in 1–2 sentences, `why` in 1–2, `how` as the key steps only (at most 6 short steps).
    - `.tldr` is one sentence. `proscons` has 2–3 bullets per side. `alternatives` keeps every row, with short cells.
    - Keep each definition, key number, named system/tool/model, warning and edge case that matters. Leave out long background, repeated explanations, side stories and extra analogies.
    - Examples: keep the book's main example for each concept, told briefly (`.example.book`). Add an illustrative one only when the book has none.
    - Code: the listing is never shortened. After it, write a short plain explanation of the key lines, plus the expected input and output where the book gives them.
  - Rule 1 in short mode: every concept appears with at least its definition and its key facts. Minor detail may be summarised, but no topic, figure or listing may be skipped to save space.
  - Do not use short mode to skip a required step part. If a part would be empty, use `steps-skip` honestly (rule 5).

## A. My rules (all of them apply to every page)

### 1. Cover everything
- Do not miss a concept. Go through the source pages in order. Every definition, algorithm, step, trade-off, number,
  named system/tool/model, example, warning and edge case must appear on the site.
- **Never skip a coding example from the book.** Every code listing, snippet, configuration, command, SQL query, API call and
  pseudo-code block must appear on the site in a `<pre><code class="lang-…">` block, in full (escape `< > &`), with the book's
  listing number or caption. Do not shorten or drop any, even if it is long or similar to another. After each listing, add a
  plain-English line-by-line explanation, and the expected input and output where the book gives them. Check at the end that
  the number of listings on the pages matches the book (compare against the source text).
- Before you finish a page, re-read its source pages and tick off each paragraph against what you wrote.
- (In `mode=short`, tick off each topic, figure and listing. Paragraph detail may be summarised, see A0.)
- Never invent facts or numbers. Your own examples and analogies must be correct and marked as illustrative.
- If the book contradicts itself or has a typo, say so on the page in a short note and list it in your report.
- Use the book's real cover.

### 2. Simple English
- Write for a reader who is new to the topic and whose first language may not be English.
- Sentences ≤ 20 words (hard limit 25). One idea per sentence. Use the active voice and everyday words.
- Paragraphs ≤ 3 sentences and ≤ 70 words. Never write a wall of text. Use headings, bullets, step lists, tables and cards.
- Explain every technical term the first time it appears, in plain words. Spell out each acronym once.
- Simplify the words, never the meaning. Keep every fact, number and name from the book.

### 3. Examples
- Every concept gets at least one concrete example near it.
- Code examples in the book are examples too: keep them all (see rule 1). Add your own small code example only when the book has none for a concept that is easier to understand with one.
- Use the book's own example first (`.example.book`). If the book has none, add a short illustrative one
  (`.example.illustrative`) with real-looking values.
- An everyday analogy is welcome, but it must be followed by the real technical example.

### 4. Images and diagrams
- **Never change an image the book gives for a topic. Only fill in colours.** Use the same image, made nicer to look at.
  - Book figures always appear as the book's own image: `<figure class="book-fig" id="fig-C-N"><img src="assets/figures/fig-C-N.png">`.
  - Never redraw, crop, rearrange or replace a book figure.
  - Colour filling is automatic: `node scripts/colorize.mjs --book <slug>` writes `figures-color/`, and the build uses it.
    Check the result. Delete any colour version that tints chart or grid cells, so the original is used instead.
  - Look at every figure with the Read tool before you write its caption, alt text and `fig-notes`. The fig-notes are
    a reading guide of 3–6 ordered steps that refer to what you can actually see in the image.
  - Every book figure appears exactly once, on the page whose topic it belongs to.
- **If the book has no image for a topic and you create one, make it innovative and intuitive.**
  - Draw a hard disk as a hard-disk symbol, a server as a server symbol, a user as a user symbol, and so on.
  - Use the icon library in `src/icons.svg` (67 icons; you can see them all in `docs/icongallery.html`):
    - In an SVG: `<use href="#ic-disk" class="ic i3" x y width height/>`.
    - In an HTML flow: `<svg class="ni"><use href="#ic-user"/></svg>`.
  - Draw the mechanism, not just boxes:
    - A log is rows appended at the bottom. A B-tree is a tree of pages. A hash ring is a circle.
    - Tokens are chips. A failed node gets a crash icon. Before/after pairs and side-by-side comparisons work well.
  - Use colour with meaning: green = success, orange = in progress or warning, red = failure. Add a legend.
  - Follow the DIAGRAMS.md rubric: 14px text, ≤ 6 words per line, no sentences inside the SVG, ≥ 24px gaps.
  - Render every new SVG with `python3 scripts/render_dg.py <file>` and look at the PNG. Fix overlaps.
  - Delete generic boxes-and-arrows pictures that teach nothing or repeat a book figure.
- **Only use a sequence diagram when it really helps explain the topic.** Good fits are exchanges or orderings over
  time between parties: a protocol, a request path, replication, consensus, a lock or transaction timeline, a failure
  or retry scenario, an agent loop, a RAG request.
  - Never use one for a definition, a data layout, a comparison, a metric, a list or a history note.
  - Be strict: most topics need none, and a page usually has 0–3. Each one you keep carries `data-seq-why="reason"`.
- Every topic (h2) has at least one useful figure: the book's own image or a good new diagram.

### 5. How to explain each topic (only the parts that make sense for that topic)
Use question headings `<h3 class="q" data-step="…">`, in this order:

| data-step | Part | What to write |
|---|---|---|
| `what` | **What is it?** (definition) | A clear, simple definition. |
| `why` | **Why do we need it?** (motivation) | What problem or limitation made it necessary. |
| `problem` | **What is the problem?** | The problem, why it is hard, and its impact. |
| `solution` | **What is the solution?** | The high-level idea of the approach. |
| `how` | **How does it work?** | Step by step: components, flow, algorithm. |
| `diagram` | **Architecture / diagram** | A visual (usually placed inside `how`). |
| `example` | **Example / implementation** | The book's example, or a real scenario or code. |
| `proscons` | **Advantages and disadvantages** | Use `div.proscons > div.pros + div.cons`, each with an h4 and a ul. |
| `alternatives` | **Alternatives and trade-offs** | Use `table.alts` (Approach / How it differs / Choose it when), with the topic's own row as `tr.this`. |

- When `problem` and `solution` would be one sentence each, fold them into `why` and `how`.
- Required parts: high and medium topics need what, why, how, example, proscons and alternatives. Low topics need
  what, how and example.
- If a part truly makes no sense for a topic (a history note, a benchmark list, a wrap-up), add
  `<!-- steps-skip: part,part: reason -->`. Use this honestly, not to save work.

### 6. Page furniture (from AUTHORING2.md)
- Each section page has an h1, a lead paragraph and a "What you will learn" block.
- Each h2 starts with a `.tldr` "In short" box.
- Each section page ends with takeaways and related-concept links.
- Each chapter gets an overview page with a concept map, section cards, a summary and quick revision with a quiz.
- h2 ids come from the manifest, and the `data-ref` cross-links come from `concepts.txt`. There must be no broken links.
- **No count tags.** Do not add tags, chips or stats that show numbers of chapters, sections, figures or concepts, on the library index, the book cards or the book home page. The build script no longer makes them. Do not add them back by hand.
- **Book order and groups.** The library shelf groups books by theme and numbers them in one recommended reading order. In `book.json` set `group` (a short theme name such as "Software architecture", "Data and databases" or "AI and LLMs"; reuse an existing group when the book fits, otherwise add a new one) and `order` (the recommended reading order across the whole library: more basic books first). Decide where the new book fits in its group. Renumber `order` in the other books' `book.json` only as much as needed to keep one clean 1..N sequence, back those files up first, and say so in the report. Do not change a book's group or order otherwise.

### 7. Priority tags
- Give every h2 topic a priority of high, medium or low, using `PRIORITY.md`. Save it in `books/<slug>/priority.json`.
- **Weighting:** A comes first: how likely the topic is to come up in technical interviews (system design,
  backend/data, ML/LLM). B (career growth) only breaks ties. A topic that is valuable at work but rarely asked is at
  most medium.
- Aim for about 30% high, 45% medium and 25% low.
- The `why` is one short sentence that leads with the interview angle.

### 8. Back up before every change, so it is easy to roll back
The library sits inside the home-folder git repo, so there is no useful git history. Make your own backups:
- **Before any step that changes files** (setup, colour filling, priorities, each wave of content jobs, any fix pass,
  build), take a timestamped snapshot of what that step can touch. Use the snapshot script **from the root**, with
  root-relative paths. It makes an instant copy-on-write clone (no compression, almost no extra disk), so it is fast even for `library/`,
  and it writes the `backups/BACKUPS.md` line for you:
  `python3 scripts/snapshot.py make <slug> <step> "<reason>" <paths>` (the snapshot lands in `backups/snap/<slug>-<step>-<timestamp>/`).
  - Content and book data: `books/<slug>`.
  - Shared files, if you change them: `src`, `scripts`, `docs/*.md`, `jobs/jobs.json`.
  - The built site: `library`. It is generated from `books/`, so snapshot it once, before the first build of the run (not at every step). (Only if I explicitly ask for a zip: also `learning-library.zip`, before re-zipping.)
- **Never change another book's files.** If a shared file such as `site.css`, `build.py` or `icons.svg` must change,
  back it up first and say so in your report.
- **Before editing a single file by hand**, copy it to `backups/files/<name>.<timestamp>.bak`.
- Keep a log in `backups/BACKUPS.md`. Add one line per backup: time, file name, what it covers, and the reason
  (e.g. "before wave 3 of the content jobs"). `snapshot.py make` adds this line itself; add the line by hand only for the `backups/files/*.bak` copies.
- Never delete or overwrite an existing backup. The only exception is step B.10: after I confirm, delete the backups made in this run.
- Keep a list of the backup files made in this run (the `backups/BACKUPS.md` lines you added), so step B.10 can delete exactly those and nothing else.
- **Roll back a snapshot:** `python3 scripts/snapshot.py restore backups/snap/<dir>` from the root. It first takes a fresh snapshot of the
  current state, then restores the paths the snapshot holds to the state when it was taken. (Old `.tgz` backups of earlier runs still restore with
  `tar xzf backups/<file>.tgz` from the root.)
- In your final report, list the backups you made and the command to roll back to the state before you started.
- Remember the mode: every book has `"mode": "full"` or `"short"` in its `book.json`. Books made before modes existed are `full`.

## B. Pipeline (run from ``)
1. **Set up the book** (see ADDING_A_BOOK.md steps 1–5):
   - Use the PDF at the path I gave, in place and read-only. **Do not copy it, move it or symlink it** into the project.
     Do not create or use a `pdfs/` folder or a `books/<slug>/book.pdf`, and put no other PDF under the project root.
     Put the path in an environment variable for the scripts that need it: `export BOOK_PDF="<the path I gave>"` (quote it; it may contain spaces).
   - Create `books/<slug>/book.json` (include `"mode": "full"` or `"short"`). Make the cover as well (`figs3.py` writes `cover.jpg`).
   - **Put the book in its category.** Read `group` and `order` in every `books/*/book.json`. Pick the existing group whose theme the new book matches (same subject area, e.g. software architecture, data and databases, AI and LLMs). Only if none fits, create a new group with a short theme name. Set `"group"` and `"order"` in the new `book.json` so the book sits inside its category group, in recommended reading order (more basic first). Keep each group's books next to each other in `order`, so the numbers stay one clean 1..N sequence. If you must renumber other books, back up their `book.json` first.
     Make sure the cover and every figure are PNG/JPG files inside `books/<slug>/`, never PDF links.
   - Run `extract.py "$BOOK_PDF"`, `manifest2.py` and `figs3.py` (it reads `BOOK_PDF`; `figs_vector.py` and `pageimg.py` do the same).
   - Write `concepts.txt`.
2. **Colour-fill the figures:** run `node scripts/colorize.mjs --book <slug>` and review the results. Remove colour
   versions that spoil charts. It colours the figures in parallel and skips figures that are already done (`--force` redoes all),
   so it takes seconds. Start it as a background shell command and do step 3 while it runs; look at the results before step 4.
3. **Priorities:** run `scripts/topiclist.py <slug>`, rate each topic, and save `priority.json`. Priority sets which
   steps each topic must have, so do this before writing.
4. **Write the content:**
   - Add the jobs with `python3 jobs/mknewbook.py <slug> --plan`, then write the briefs with `python3 jobs/mknewbook.py <slug>` (they land in `jobs/new/<slug>/`).
     Do not use the old `jobs/mkprompt.py`: its rules are out of date and it ignores the mode.
   - One agent per job, in waves of up to 10. Agents use effort xhigh and run blocking. A wave ends when its slowest job ends, so put the
     biggest jobs (most pages) in the first wave and keep the jobs in one wave about the same size (`--plan --pages N --sections M` sets the size).
   - Each agent runs the page checks on its own files before it reports (the brief says so), so a finished job should already be clean.
   - Each brief must point to this prompt's rules: AUTHORING2 + DIAGRAMS for writing, PLAIN_PASS for language,
     VISUAL_PASS for figures, icons, sequence diagrams and steps. Generate the briefs with `BOOK_PDF` set, so each brief carries the PDF path (read-only, for `pageimg.py`) and the mode.
5. **Check every page.** Run `python3 scripts/checkpages.py --book <slug>` (or list files). It runs the three checks for all pages at once; every page must print OK:
   - `python3 scripts/build.py --check <file>`
   - `python3 scripts/plaincheck.py <file>`
   - `python3 scripts/vizcheck.py <file>` (it checks for NOFIG, REDRAW, SEQWHY, NOICON, BADICON and STEPS problems)
   Fix the problems, or re-run the job, until all three are OK. (Running the three scripts one file at a time gives the same result, only slower.)
6. **Check the whole book:**
   - `python3 scripts/plaincheck.py --all` and `python3 scripts/vizcheck.py --all` must show 0 issues, and `python3 scripts/qa.py` must show no missing or duplicate figures.
     `python3 scripts/checkpages.py --whole` runs these three at once.
   - `python3 scripts/build.py <slug>` (snapshot `library/` first, rule A.8) must print `report items: 0  link problems: 0`.
     Build only the new book: the other books are not rebuilt, and the library index is still refreshed. Run a full `python3 scripts/build.py` only if a shared file (`build.py`, `site.css`, `icons.svg`) changed.
7. **Check in the browser:** use the in-app browser on `library/index.html` and the new book. Look at the cover, the
   colour book figures, the icons, the step chips, pros/cons, the alternatives tables, the priority badges and dark mode.
8. **Ship:**
   - **Do not create or update `learning-library.zip`.** Only if I explicitly ask for a zip, run from the root `rm -f learning-library.zip && zip -qr learning-library.zip library` (back up the old zip first, rule A.8).
   - `library/` was snapshotted before the first build (step B.6). Take a final snapshot of `books/<slug>`.
9. **Report:** list the pages and topics written, the figures used and colour-filled, the new diagrams and sequence
   diagrams kept, the priority counts, the issues found in the book, and any check that is not clean. Also say which category group the book went into and its reading-order position.

10. **Clean up the backups (always ask, never delete on your own):** after the report, ask me this question and wait for my answer:
    "Does everything look good? Shall I clear the backups made in this run?" Show how many backup files there are and their total size.
    - Only after I say yes: delete exactly the backup files made in this run (the `backups/snap/*` snapshot folders, any `.tgz` files and the `backups/files/*.bak` copies you made).
      Never touch the backups of earlier runs or of other books. Mark those lines in `backups/BACKUPS.md` as `cleared <date>`, and say that rolling back is no longer possible.
    - If I say no or do not answer, keep them and say where they are and how to roll back.

Work through the whole thing without stopping to ask me (the only question is the backup question in step B.10). Keep me updated with short progress notes after each wave.
