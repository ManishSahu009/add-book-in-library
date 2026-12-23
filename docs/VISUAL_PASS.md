# Visual + explanation-structure pass

The reader's rules (verbatim intent):
1. **Do not change any image the book gives for a topic — only fill colours.** Use the same image, beautified.
2. **If the book has no image for a topic and you create one, make it innovative and intuitive** — a hard disk drawn
   as a hard-disk symbol, a server as a server symbol, a user as a user symbol, etc.
3. **Do not add sequence diagrams randomly** — only where a sequence really explains the topic.
4. **Explain each topic with this structure where it makes sense** (not every part applies to every topic):
   What is it → Why do we need it → What is the problem → What is the solution → How does it work →
   Architecture / diagram → Example / implementation → Advantages and disadvantages → Alternatives and trade-offs.

PLAIN_PASS.md still applies (simple English: sentences ≤ 20 words, hard limit 25; paragraphs ≤ 3 sentences; every term
explained; an example for every concept). `plaincheck.py` must stay OK.

## 1. Book figures — always the book's own image
- Every book figure appears as the book's own image: `<figure class="book-fig" id="fig-C-N">` with
  `<img src="assets/figures/fig-C-N.png">`. The build automatically serves a **colour-filled** version for black-and-white
  figures (identical lines, labels and layout; only box interiors tinted). You never edit images.
- **Never redraw a book figure as an SVG**, never crop or rearrange it, never replace it with your own diagram.
- Figures marked `data-recheck="1"` were SVG redraws and have just been switched back to the original image, keeping the
  redraw's caption and notes. For each one:
  1. Look at the image with the Read tool: `books/<slug>/figures-color/fig-C-N.png` if it exists (what the reader sees),
     otherwise `books/<slug>/figures/fig-C-N.png`.
  2. Rewrite the `<figcaption>` (keep `<span class="fig-tag book">Book figure C-N</span>`) and the `fig-notes` so they
     describe **this image**: refer to positions and labels you can see ("the top row", "the box labelled *Leader*",
     "the arrow marked *Extract*"). Remove anything that only existed in the redraw (numbered badges, colour names,
     legends, "redrawn" wording). Give the figure a good `alt` text and a `fig-notes` reading guide (ordered list, 3–6 steps).
  3. Remove `data-recheck="1"`.
- Also fix page text that says a figure is "redrawn", "the original is one click away", etc.
- You may add a *new* diagram next to a book figure only if it shows something the book figure does not (e.g. a zoom
  into one step). It must not be a copy of the book figure.

## 2. New diagrams — innovative, intuitive, icon-based
Applies to every `<figure class="diagram">` that is not a book figure (tags `New diagram`, `Architecture`, `Sequence`).
For each one decide: **keep** (good, adds something), **improve**, or **delete** (repeats the text or another figure,
or is a generic boxes-and-arrows picture that teaches nothing).

Make diagrams look like the thing they explain:
- **Use icons for every real-world thing**: people, machines, storage, networks, models. Icons live in `src/icons.svg`
  (gallery: open `icongallery.html`). Ids:
  `ic-user ic-users ic-admin ic-laptop ic-phone ic-browser ic-server ic-node ic-cluster ic-leader ic-cloud ic-globe
  ic-network ic-lb ic-datacenter ic-database ic-disk ic-ssd ic-memory ic-cpu ic-gpu ic-cache ic-file ic-files ic-log
  ic-table ic-page ic-tree ic-hash ic-shard ic-replica ic-vector ic-queue ic-stream ic-message ic-event ic-gear ic-api
  ic-code ic-batch ic-search ic-filter ic-chart ic-clock ic-lock ic-key ic-shield ic-check ic-cross ic-warning ic-crash
  ic-power ic-sync ic-transaction ic-version ic-model ic-llm ic-robot ic-chat ic-token ic-embedding ic-dataset
  ic-prompt ic-judge ic-tool ic-image ic-money`
  - In an SVG: `<use href="#ic-disk" class="ic i3" x="40" y="30" width="44" height="44"/>` then a label `<text>` under
    it. Colour classes `i1`…`i7` match `b1`…`b7` / `c1`…`c7`. Typical size 36–56px. Icons may sit inside a rounded
    box (`rect.b1`) or stand alone with a label.
  - In an HTML flow: `<div class="node n1"><svg class="ni"><use href="#ic-user"/></svg>Client<small>browser</small></div>`.
- **Draw the mechanism, not just boxes**: a log as rows appended at the bottom, memory as a row of cells, a B-tree as a
  tree of pages, a hash ring as a circle, a queue as items in a pipe, tokens as chips, embeddings as points/arrows in
  space, a timeline with a clock, replicas as copies of the same icon, a failed node with `ic-crash`/red, success with
  `ic-check`. Use before/after pairs, side-by-side comparisons, numbered steps, and colour with meaning (+ legend).
- Keep the DIAGRAMS.md rubric (readable 14px text, ≤ 6 words per line, no sentences in the SVG, ≥ 24px gaps, classes only).
- Render every new or changed SVG and **look at it**: `python3 scripts/render_dg.py books/<slug>/content/<file>.html [ids]`
  then Read the PNGs in `dgpng/`. Fix overlaps and cramped layouts.

## 3. Sequence diagrams only where a sequence teaches the topic
A sequence diagram fits when the topic *is* an exchange or ordering over time between parties: a protocol, a request
path, replication, consensus/leader election, a transaction or lock timeline, a failure scenario, a retry/timeout,
an agent loop, a RAG request.
It does **not** fit a definition, a data layout, a comparison, a metric, a list of options, or a history note.
- For each existing sequence diagram (`data-viz` contains `seq`, or tag `Sequence`): keep it **only** if it fits —
  then add `data-seq-why="short reason"` to the `<figure>` — otherwise delete it.
- Never add one just to have one. (The old rule "every topic needs an architecture + a sequence diagram" is gone.)
- **Be strict.** Most topics need no sequence diagram; a page typically keeps 0–3 in total. Keep one only if deleting
  it would make the topic clearly harder to understand. A formula, a one-step request/reply, a setup checklist, or a
  sequence that repeats what a book figure already shows are *not* reasons to keep it — delete it, or turn the content
  into a better non-sequence picture if the topic needs one.
- Every topic (h2) still needs at least one useful figure: the book's figure, or a good new diagram. If a topic truly
  needs no picture, add `<!-- viz-skip: reason -->` (rare).

## 4. Explanation structure (per topic, where it makes sense)
Each h2 topic explains its main concept through question headings (`h3.q`) tagged with `data-step`. The build shows a
small label chip ("What", "Why", "How it works", …) before each tagged heading.

| data-step | Heading (natural question) | Content |
|---|---|---|
| `what` | What is X? | 1–3 plain sentences defining it. |
| `why` | Why do we need X? | The need or limitation that made it necessary. |
| `problem` | What problem does X solve? | The actual problem, its impact, why it is hard. |
| `solution` | How does X solve it? | The high-level idea of the solution. |
| `how` | How does X work? | Step-by-step flow, components, algorithm (`ol`, diagram). |
| `diagram` | (optional own heading) | Usually the figure sits inside `how`; use only if the picture deserves its own block. |
| `example` | Example: … / What does X look like in practice? | Book example first (`.example.book`), SQL / code / real scenario. |
| `proscons` | What are the advantages and disadvantages of X? | `div.proscons` (markup below). |
| `alternatives` | What are the alternatives to X? | `table.alts` (markup below) + 1–2 sentences on when to choose X. |

- Tag existing `h3.q` headings that already do a job (`<h3 class="q" data-step="why">…`), merge or reorder sections so
  the order follows the table, and add the parts that are missing. Keep every existing id. Fold `problem` + `solution`
  into `why`/`how` when they would be one sentence each.
- **Required by the checker**: priority high/medium topics → what, why, how, example, proscons, alternatives;
  priority low → what, how, example. (Priority is in `books/<slug>/priority.json`; the build shows it — do not edit it.)
  If a part truly does not make sense for a topic (e.g. a history note, a list of benchmarks, a chapter wrap-up), put
  `<!-- steps-skip: proscons,alternatives: reason -->` inside that topic. Use this honestly, not to save work.
- Facts come from the book (`books/<slug>/pages/NNNN.txt`). Trade-offs and alternatives are usually discussed in the
  book — use them. General knowledge is fine if standard and accurate; never invent numbers.

Pros/cons markup:
```html
<h3 class="q" data-step="proscons">What are the advantages and disadvantages of a write-ahead log?</h3>
<div class="proscons"><div class="pros"><h4>Advantages</h4><ul><li>…</li></ul></div>
<div class="cons"><h4>Disadvantages</h4><ul><li>…</li></ul></div></div>
```
Alternatives markup (mark the row for the topic's own approach with `class="this"`):
```html
<h3 class="q" data-step="alternatives">What are the alternatives to a write-ahead log?</h3>
<table class="alts"><thead><tr><th>Approach</th><th>How it differs</th><th>Choose it when</th></tr></thead><tbody>
<tr class="this"><td>Write-ahead log</td><td>…</td><td>…</td></tr><tr><td>Shadow paging</td><td>…</td><td>…</td></tr></tbody></table>
```

## 5. Constraints
- Do not change or remove ids (h2 ids, `c-` concept anchors, `fig-` ids). New ids unique within the page.
- Every book figure stays exactly once. Keep `.tldr`, takeaways, related lists.
- Do not add priority badges (the build adds them). Do not touch `priority.json`, other files, scripts, or images.

## 6. Checks (all must print OK for each of your files)
- `python3 scripts/vizcheck.py books/<slug>/content/<file>`  (NOFIG / REDRAW / SEQWHY / NOICON / BADICON / STEPS)
  NOICON is a heuristic: if a diagram mentions e.g. "log" only as a word and an icon would not help, add an icon anyway
  where natural, or rename the label — never leave the problem.
- `python3 scripts/plaincheck.py books/<slug>/content/<file>`
- `python3 scripts/build.py --check books/<slug>/content/<file>`
- Every new/changed SVG rendered with `render_dg.py` and looked at.

## 7. Report (short)
Per file: book figures re-captioned; new diagrams kept / improved / deleted / added; sequence diagrams kept / removed;
topics given the full structure vs steps-skip (with reasons); anything from the book that was unclear.
