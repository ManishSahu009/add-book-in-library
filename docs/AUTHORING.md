# Authoring spec — DDIA Interactive Learning Edition

You are writing part of a premium static study website that replaces reading the book
*Designing Data-Intensive Applications, 2nd ed.* (Kleppmann & Riccomini). Readers should be able to
learn **everything important** from the site without the PDF.

Root: `/Users/m0s1a4v/code/add-book-in-library`

## Inputs
- `pages/NNNN.txt` — extracted text of PDF page NNNN (0-based, 4 digits). Your page ranges are in `manifest.json`
  (`start`/`end` per chapter and section; subsection `page`). The chapter-end "References" list (numbered citations) is NOT content — skip it.
  Footnote markers in the text show up as stray digits; ignore them.
- `manifest.json` — chapters → sections → subsections. **The output file names and subsection ids come from here.**
- `figs.json` + `../ddia-site/assets/figures/fig-C-N.png` — every original book figure as a PNG, with caption.
  You may open PNGs with the Read tool to see them.
- `concepts.txt` — the site-wide cross-reference vocabulary: `key | owner-section | label`.

## Output
Write **content fragments** (NOT full HTML documents — no `<html>`, `<head>`, `<body>`, `<style>`, `<script>`)
into `content/<file name from manifest>`. The build wraps them with layout, sidebar, breadcrumbs, TOC,
search, theme, prev/next, reading time etc. All CSS is predefined — **use only the classes below; no inline
`style=` except rare layout tweaks, and never hard-coded colours.**

Validate every file you write and fix all problems until it reports OK:
```
python3 scripts/build.py --check content/<file>.html
```
Do not run the full build and do not edit anything outside your own files.

### Section page (`chNN-K-*.html`) — one per manifest section
```html
<h1>Storage and Indexing for OLTP</h1>
<p class="lead">2–3 sentence orientation: what this section covers and why it matters.</p>
... intro ...
<h2 id="log-structured-storage">Log-Structured Storage</h2>     <!-- one h2 per manifest subsection, id EXACTLY = manifest subs[].id -->
<h3 id="c-sstable" data-def="A sorted, immutable file of key-value pairs…">SSTables</h3>   <!-- concept anchor -->
...
<div class="takeaways"><ul><li>…</li></ul></div>                 <!-- end of page -->
<div class="related"><h3>Related concepts</h3><p><a data-ref="b-tree">B-trees</a> · …</p></div>
```
- h2 ids MUST equal the manifest subsection ids. You may add further h2s (e.g. an intro h2 before the first
  subsection, or a section-wide comparison) with your own ids. Use h3/h4 inside.
- If the section has no manifest subsections, structure it with your own h2s.

### Chapter overview page (`chapter-NN.html`)
```html
<h1>Storage and Retrieval</h1>
<p class="lead">One-paragraph hook: what the chapter is about and why an engineer should care (≤ 60 words; shown on the home page).</p>
<h2 id="big-picture">The big picture</h2>  … chapter intro content from the book's opening pages (before the first section) …
<figure class="diagram">… a NEW concept-map / roadmap SVG of the chapter …</figure>
<h2 id="sections">What’s in this chapter</h2>
<div class="card-grid">
  <a class="sec-card" href="ch04-1-storage-and-indexing-for.html"><span class="num">4.1</span><span class="title">Storage and Indexing for OLTP</span><span class="desc">One-line description</span><span class="subs">Log-structured storage · B-trees · …</span></a>
  …
</div>
<h2 id="summary">Chapter summary</h2>  … faithful rewrite of the book's Summary section …
<section class="revision" id="revision">
  <h2>Quick revision</h2>
  <ul>…8–15 crisp bullets that a reader must remember…</ul>
  <h4>Key terms</h4><p><a data-ref="lsm-tree">LSM-tree</a> · <a data-ref="b-tree">B-tree</a> · …</p>
  <h4>Check yourself</h4>
  <div class="quiz"><details class="deep"><summary>Question?</summary><div><p>Answer.</p></div></details> … 4–6 questions …</div>
</section>
```

## Content rules (most important)
1. **Completeness & accuracy first.** Walk through the source pages in order. Every concept, algorithm, trade-off,
   edge case, performance consideration, named system/product and example in the book must appear. Do not skip
   or invent facts. Rewrite in clear, simple, natural English; keep the book's logical progression.
   Target depth: roughly 250–350 words of explanation per book page of source (more for dense algorithmic parts).
2. For every **important** concept use the learning structure (adapt naturally, don't be robotic — small concepts
   need only a paragraph or two):
   - `<div class="block what">` What is it (simple language)
   - `<div class="block why">` Why it's needed / problem solved
   - `<div class="block how">` How it works internally, plus `<ol class="steps">` step-by-step
   - a practical example (`.example`)
   - `<div class="procon"><div class="pro"><ul>…</ul></div><div class="con"><ul>…</ul></div></div>`
   - `<div class="block when">` when to use it / real-world systems
   - key takeaways (short `.block.key` inline, or the end-of-page `.takeaways`)
3. **Mark provenance.** Examples from the book: `<div class="example book" data-title="…">`. Your own added examples:
   `<div class="example illustrative" data-title="…">`. Never present an invented example as the book's.
   Book figures get `<span class="fig-tag book">Book figure 4-2</span>`; your new diagrams get `<span class="fig-tag new">New diagram</span>`.
4. **Practical examples**: realistic scenarios (e-commerce, banking, social network, microservices, REST APIs, cloud).
   Use the site-wide running example where natural: **"ShopNow"**, an online marketplace with `users`, `products`,
   `orders`, `payments`, `inventory`, a product-search service and an analytics warehouse; for money/transactions you
   may use **"Acme Bank"** accounts. Show problem → applying the concept → step-by-step → input/expected output.
   Use code/SQL/pseudocode/config where relevant: `<pre><code class="lang-sql">…</code></pre>`
   (langs: sql, js, python, json, bash, yaml, cypher, text). For input/output: `<div class="io"><div><b>Input</b>…</div><div><b>Output</b>…</div></div>`.
   Escape `<`, `>` and `&` inside code and text.

## Diagrams (highly visual — every page needs several)
- **Reuse book figures**: include each relevant figure of your chapter (all of them, unless genuinely redundant) as
  ```html
  <figure class="book-fig" id="fig-4-2"><div class="fig-frame"><img src="assets/figures/fig-4-2.png" alt="…describe…" loading="lazy"></div>
  <figcaption><span class="fig-tag book">Book figure 4-2</span>Caption rewritten clearly.</figcaption>
  <div class="fig-notes"><ol><li>Step-by-step reading guide / annotations that make the figure easy to understand…</li></ol></div></figure>
  ```
  The notes are where you "improve" the figure: explain what to look at, number the flow, add the insight.
  Where an original figure is hard to read or incomplete, ALSO draw an improved colourful SVG version.
- **New diagrams**: inline SVG, theme-aware, accurate, labelled. Types: architecture, sequence, flowchart, data-flow,
  state, timeline, decision tree, memory/disk layout, comparison. Template:
  ```html
  <figure class="diagram" id="dg-lsm-write-path">
  <svg class="dg" viewBox="0 0 720 260" role="img" aria-label="LSM-tree write path">
    <rect class="b1" x="20" y="40" width="150" height="56" rx="10"/><text class="mid t-b" x="95" y="66">Memtable</text><text class="mid t-sm t-mute" x="95" y="84">in-memory, sorted</text>
    <path class="ln arr" d="M170 68 H 250"/>
    <circle class="step" cx="210" cy="56" r="10"/><text class="step-t" x="210" y="60">1</text>
    …
  </svg>
  <figcaption><span class="fig-tag new">New diagram</span><b>LSM write path.</b> Explanation…</figcaption>
  <div class="legend"><span><i class="l1"></i>Memory</span><span><i class="l3"></i>Disk</span></div>
  </figure>
  ```
  SVG vocabulary (use classes, never fill/stroke colour literals):
  boxes `b0` (neutral) `b1` blue `b2` green `b3` orange `b4` purple `b5` red `b6` cyan `b7` slate; solid fills `f1..f7`;
  lines `ln` (grey) `ln1..ln6` coloured, add `dash`, `thick`; arrowheads: add class `arr` (grey) or `arr1..arr6`
  (matching colours) to the line/path; text default inherits theme, modifiers `mid` (centered) `end`, `t-b` bold,
  `t-sm`, `t-lg`, `t-mute`, `t-mono`, `t-c1..t-c6`, `t-acc`; numbered step badges `circle.step` + `text.step-t`;
  `grid` for light grid lines. Keep text ≥ 11px in viewBox units, viewBox width 640–760, leave padding so nothing clips.
  Make sure text fits inside its boxes (≈7px per character at 13px).
- **HTML/CSS diagrams** for simple flows: `<figure class="diagram html-dg"><div class="flow"><div class="node n1">Client<small>browser</small></div><div class="arrow">→</div>…</div><figcaption>…</figcaption></figure>`
  (`node n1..n6`, `.flow.vertical`). Timelines: `<div class="timeline"><div><b>Step / time</b>text</div>…</div>`.
- Comparisons: `<div class="compare"><div class="c1"><h4>…</h4>…</div><div class="c2">…</div></div>` or `<table>` (plain table; build wraps it).

## Other components
`<div class="block note|tip|warn|danger|key|definition">` (optional `data-label="Custom label"`),
`<div class="block quote">`, `<details class="deep"><summary>Deep dive: …</summary><div>…</div></details>`,
`<dfn>term</dfn>` for first use of a term, `<code>`, `<mark>` sparingly. Use `<strong>` for important phrases.

## Cross-references (critical — no broken links)
- Link concepts with `<a data-ref="KEY">visible text</a>` where KEY is from `concepts.txt`. The build turns it into a
  real link to the owner page (with hover preview and a "back to where you were" pill). Use them generously the first
  time a concept from elsewhere is mentioned in a section (not every occurrence). Never write `href` to other pages for
  concepts; never use `href="#"`.
- **You must define every concept whose owner is one of your sections**: put `id="c-KEY"` and a one-sentence
  `data-def="…"` on the heading or `<p>`/`<div>` where that concept is explained, in the owner section's page.
  The checker enforces this.
- You may add extra concepts of your own: define `id="c-newkey" data-label="Label" data-def="…"` and reference them with
  `data-ref="newkey"` (other chapters won't know them, so only for local use).
- Plain `href` is fine for: `#id` anchors on the same page, and section/chapter pages from the manifest
  (e.g. `href="ch06-1-single-leader-replication.html#solutions-for-replication-lag"` — only use manifest subsection ids or
  `c-KEY` ids for anchors on other pages).
- Avoid duplicating full explanations of concepts owned elsewhere: give a one-line reminder + data-ref link.

## Style
Natural, friendly, precise prose; short paragraphs; lots of structure. Professional — no emojis in text, no hype,
no "In this section we will". Use the authors' names only where the book does. Keep IDs lowercase-hyphenated and unique per page.
Write big pages in several chunks if needed (create the file, then append with Edit), but ensure the final file validates.
