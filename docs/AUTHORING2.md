# Authoring spec v2 — Learning Library (multi-book)

Root: `/Users/m0s1a4v/code/add-book-in-library` (run every command from here).

The site is a **library of illustrated study editions of books**. Each book lives in `books/<slug>/`:

| path | what |
|---|---|
| `books/<slug>/pages/NNNN.txt` | extracted text of PDF page NNNN (0-based, 4 digits). Ignore stray footnote digits and running headers. Skip bibliographic reference lists. |
| `books/<slug>/manifest.json` | chapters → sections → subsections (`start`/`end` PDF pages, subsection `page`). **Output file names and subsection ids come from here.** |
| `books/<slug>/figs.json` | every book figure: `fig` ("4-2"), `file` (fig-4-2.png or .jpg), `page`, `caption`, `w`, `h` |
| `books/<slug>/figures/fig-C-N.png` | the figure images. **Open them with the Read tool and look at each one before you write about it.** |
| `books/<slug>/concepts.txt` | cross-reference vocabulary: `key | owner-section-prefix (e.g. ch04-1) | label` |
| `books/<slug>/content/<file>.html` | **your output** — content fragments (no `<html>/<head>/<body>/<style>/<script>`) |

The book's existing reference pages from the first edition of this site (`books/ddia/content/*.html`) show the component
vocabulary in use; read one if you want an example. `AUTHORING.md` is the older spec (still valid for components and
cross-references); **this file overrides it where they differ.**

Validate every file you write until it prints OK:
```
python3 scripts/build.py --check books/<slug>/content/<file>.html
```
Render and look at your SVG diagrams (the PNG is the truth):
```
python3 scripts/render_dg.py books/<slug>/content/<file>.html [figure-id …]     # → dgpng/<slug>__<page>__<id>.png + lint
```
Do not run the full build. Only write your own files. Use the Write/Edit tools for files (no shell heredocs into content/).

---------------------------------------------------------------------------------------------------------------------
## 1. The reader's three wishes (most important)

The reader said: *“keep the language simple · use more diagrams to explain the concept · don't give me big paragraphs —
add questions or headings so I know what I am reading · do not miss any concept.”* Every rule below serves this.

### 1.1 Simple language
- Short sentences (aim ≤ 20 words). Everyday words. One idea per sentence.
- Explain every technical term the first time you use it, in plain words, in the same sentence or the next one.
- Prefer active voice and concrete examples (“the database writes the row to disk”) over abstractions.
- Keep the book's precision: simplify the *wording*, never the *facts*. Numbers, names, algorithms, edge cases stay exact.

### 1.2 Never a wall of text
- **A paragraph is at most 3 sentences (~60 words).** If you have more, split it, turn it into bullets, a step list, a
  table, `.points` cards, or a diagram.
- **Every 2–4 short paragraphs sit under a heading.** Headings tell the reader what they are about to learn. Prefer
  **question headings** with the `q` class:
  `<h3 class="q">What problem does a write-ahead log solve?</h3>` · `<h4 class="q">Why not just write pages in place?</h4>`
  Good questions: *What is it? · Why do we need it? · How does it work? · What happens step by step? · What can go
  wrong? · How is it different from X? · When should I use it? · Which real systems use it?*
  Plain (non-question) headings are fine for names of things (“Leveled compaction”), but most h3/h4s should be questions.
- **Start every h2 with an “In short” box**: `<div class="tldr"><p>One or two plain sentences: the core idea of this part.</p></div>`
- Lists of parallel items → `<ul class="points"><li><b>Name</b>One or two sentences.</li>…</ul>` (renders as cards).
- Comparisons → a `<table>` or `<div class="compare">`.
- Everyday analogy where it truly helps → `<div class="analogy"><p>…</p></div>` (sparingly: ≤ 1 per h2).

### 1.3 Diagrams everywhere
- **At least one diagram per h2**, usually 2–3; any process with steps, any data structure, any architecture, any
  comparison deserves a picture. A typical section page has 5–12 diagrams (book figures + new SVGs).
- **Every book figure that belongs to your pages must appear** (see §3) — none may be dropped.
- New diagrams are inline SVG (§4) or small HTML flows. They must be accurate and readable at 1:1.

### 1.4 Don't miss a concept
- Walk through your source pages **in order**, page by page. Every concept, definition, algorithm, step, trade-off,
  number, named system/tool/model, example, warning and edge case in the book must appear on the site.
- Before you finish, re-read your source pages once more and tick off each paragraph against your page. Add anything
  missing. Code listings in the book: never skip or shorten any. Keep every one in full and explain what it does line by line.
- Do not invent facts. Your own additions (examples, analogies) must be correct and clearly marked as illustrative.

---------------------------------------------------------------------------------------------------------------------
## 2. Page structure

### Section page (`chNN-K-*.html`), one per manifest section
```html
<h1>Section title from the manifest</h1>
<p class="lead">2–3 simple sentences: what this page covers and why it matters.</p>
<div class="block key" data-label="What you will learn"><ul><li>question-style goal 1</li><li>…</li></ul></div>   <!-- 3–6 items -->

<h2 id="EXACT-manifest-sub-id">Subsection title</h2>
<div class="tldr"><p>The core idea in one or two sentences.</p></div>
<h3 class="q">What is …?</h3>  <p>…</p>
<figure …>…</figure>
<h3 class="q">How does it work, step by step?</h3>  <ol class="steps"><li>…</li></ol>
…
<div class="takeaways"><ul><li>…</li></ul></div>          <!-- end of page, 5–10 bullets -->
<div class="related"><h3>Related concepts</h3><p><a data-ref="key">Label</a> · …</p></div>
```
- h2 ids MUST equal the manifest `subs[].id` of that section, in manifest order. If the section has text before the first
  subsection, or no subsections, add your own h2s (own ids) — every page needs h2s.
- Learning blocks from v1 are still available and useful for important concepts — use them where they fit, not
  mechanically: `<div class="block what|why|how|when|key|note|tip|warn|danger|definition">`, `<ol class="steps">`,
  `.example.book` (from the book) / `.example.illustrative` (yours) with `data-title`, `.io` input/output,
  `.procon` pros/cons, `<details class="deep"><summary>Deep dive: …</summary><div>…</div></details>` for optional detail,
  `<pre><code class="lang-sql|python|js|json|bash|yaml|text">…</code></pre>` (escape `< > &`).
- Practical examples: realistic scenarios (e-commerce, banking, chat app, search, support bot…). Show
  problem → apply the concept → steps → input/expected output.

### Chapter overview page (`chapter-NN.html`)
```html
<h1>Chapter title</h1>
<p class="lead">≤ 60-word hook (shown on the book home page).</p>
<h2 id="big-picture">The big picture</h2>   … the chapter's opening pages (before its first section), simplified …
<figure class="diagram" id="dg-chNN-map">… a clean concept map / roadmap SVG of the chapter …</figure>
<h2 id="sections">What’s in this chapter</h2>
<div class="card-grid">
  <a class="sec-card" href="chNN-1-….html"><span class="num">N.1</span><span class="title">Title</span><span class="desc">One line</span><span class="subs">Sub · sub · sub</span></a> …
</div>
<h2 id="summary">Chapter summary</h2>   … faithful, simple rewrite of the book's chapter summary/conclusion …
<section class="revision" id="revision">
  <h2>Quick revision</h2>
  <ul>…8–15 crisp bullets…</ul>
  <h4>Key terms</h4><p><a data-ref="…">…</a> · …</p>
  <h4>Check yourself</h4>
  <div class="quiz"><details class="deep"><summary>Question?</summary><div><p>Answer.</p></div></details> … 4–6 …</div>
</section>
```
If the book has a Part introduction or Part conclusion (e.g. Database Internals “Part I Conclusion”), put it into the
overview page of the first / last chapter of that part as an extra h2 (`id="part-intro"` / `id="part-conclusion"`).

---------------------------------------------------------------------------------------------------------------------
## 3. Book figures — reuse them, in better colour

For **each** figure in your page range (see `figs.json`), open the PNG, understand it, then choose:

**A. The original is colourful and clearly readable** (typical for *Hands-On LLMs* and much of *AI Engineering*):
show it, with a reading guide.
```html
<figure class="book-fig" id="fig-4-2"><div class="fig-frame"><img src="assets/figures/fig-4-2.png" alt="describe the content" loading="lazy"></div>
<figcaption><span class="fig-tag book">Book figure 4-2</span>Caption rewritten simply.</figcaption>
<div class="fig-notes"><ol><li>What to look at first…</li><li>…the insight.</li></ol></div></figure>
```
**B. The original is black-and-white / grey, dense, or its text is small** (typical for *Database Internals* and *DDIA*):
**redraw it as a colour SVG and make the redraw the main figure**, keeping the original one click away:
```html
<figure class="diagram" id="fig-4-2">
<svg class="dg" viewBox="0 0 720 300" role="img" aria-label="…">…same content as the book figure, clearer, coloured, numbered…</svg>
<figcaption><span class="fig-tag book">Book figure 4-2 · redrawn in colour</span><b>Short title.</b> Simple explanation.</figcaption>
<div class="legend"><span><i class="l1"></i>…</span>…</div>
<details class="orig"><summary>View the original book figure</summary><div class="fig-frame"><img src="assets/figures/fig-4-2.png" alt="…" loading="lazy"></div></details>
</figure>
```
The redraw must contain the same technical content as the original (all nodes, labels, values, arrows that matter),
corrected for clarity: consistent colours with a legend, numbered steps for flows, larger text, no clutter.
Photographs, screenshots, charts with many data points and code-output images → always option A.
Keep figure ids exactly `fig-C-N` so links work. Use the `.jpg` extension when `figs.json` says so.

---------------------------------------------------------------------------------------------------------------------
## 4. SVG diagrams — rules (read DIAGRAMS.md for the full rubric)

```html
<figure class="diagram" id="dg-short-name">
<svg class="dg" viewBox="0 0 720 280" role="img" aria-label="one-sentence description">
  <rect class="b1" x="20" y="40" width="160" height="56" rx="10"/><text class="mid t-b" x="100" y="66">Memtable</text><text class="mid t-sm t-mute" x="100" y="84">in memory, sorted</text>
  <path class="ln arr" d="M180 68 H 260"/>
  <circle class="step" cx="220" cy="54" r="11"/><text class="step-t" x="220" y="58">1</text>
</svg>
<figcaption><span class="fig-tag new">New diagram</span><b>Title.</b> One or two sentences.</figcaption>
<div class="legend"><span><i class="l1"></i>Memory</span><span><i class="l3"></i>Disk</span></div>
</figure>
```
Vocabulary (classes only — **never** colour literals, fonts or inline styles inside SVG):
boxes `b0` neutral · `b1` blue · `b2` green · `b3` orange · `b4` purple · `b5` red · `b6` cyan · `b7` slate; solid fills `f1..f7`;
lines `ln` (grey) `ln1..ln6`, add `dash`, `thick`; arrowheads `arr` / `arr1..arr6` on the line/path;
text: `mid` (centred), `end`, `t-b` bold, `t-sm` 12.5px, default 14px, `t-lg` 16.5px, `t-xl` 19px bold, `t-mute`, `t-mono`,
`t-c1..t-c6`, `t-acc`; step badges `circle.step` + `text.step-t`; `grid` light grid lines; legend swatches `l1..l7`.
- viewBox width 640–760 (usually 720); height as needed. ≥ 20px margin to the edges, ≥ 24px between boxes.
- Text sizes: labels 14px (default), never below `t-sm`. ≤ 5–6 words per line, ≤ 3 lines per box, ≥ 10px padding.
  Width estimate: ~7.6px per character at 14px, ~6.8px at 12.5px, ~8.2px for bold. Size boxes generously.
- No sentences inside the SVG — explanations go in the caption or the text.
- Colour carries meaning (blue client/app · green storage/success · orange in-flight/warning · red failure ·
  purple coordination/process · cyan network/stream · slate neutral) + a `.legend` whenever colour encodes meaning.
- Arrows start/end on box edges, never cross text; sequence diagrams: dashed lifelines, time flows downward, numbered steps.
- Render every SVG with `render_dg.py`, **look at the PNG**, fix every overflow/overlap, re-render until clean.
- Simple flows can be HTML: `<figure class="diagram html-dg"><div class="flow"><div class="node n1">Client<small>browser</small></div><div class="arrow">→</div>…</div><figcaption>…</figcaption></figure>` (≤ 6 nodes per row, ≤ 8 words per node).

---------------------------------------------------------------------------------------------------------------------
## 5. Cross-references (no broken links)
- Link concepts with `<a data-ref="KEY">text</a>`; KEY from **your book's** `concepts.txt`. Link the first mention of a
  concept owned by another section (not every mention). Never write `href` to other pages for concepts; never `href="#"`.
- You **must define every concept owned by your sections** (owner prefix = `chNN-K` of your file): put
  `id="c-KEY"` and a one-sentence plain-English `data-def="…"` on the heading/paragraph that explains it.
- Extra local concepts: `id="c-newkey" data-label="Label" data-def="…"`.
- Plain `href` only for same-page `#id` anchors and for other pages/anchors of the same book listed in the manifest
  (e.g. `href="ch06-1-….html#sub-id"`). No links to other books.

## 6. Provenance & style
- Book examples: `.example.book`; your own: `.example.illustrative`. Book figures: `fig-tag book`; your diagrams: `fig-tag new`.
- Friendly, precise, professional. No emojis, no hype, no “In this section we will”. Authors' names only where the book uses them.
- IDs lowercase-hyphenated and unique per page.
- Write big pages in chunks (Write the first part, then append with Edit), but make sure the final file validates.

## 7. Your final report (keep it short)
Per file: word count, number of book figures used (which as redraws), number of new diagrams, `--check` result,
and anything from the source you could not cover.
