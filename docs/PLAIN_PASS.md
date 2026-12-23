# Simple-English + examples pass

The reader asked: **"make sure 1. we are using simple English to explain each concept, 2. we have added examples and
diagrams to explain any concept (if applicable)."** This pass revises finished pages in place. AUTHORING2.md,
DIAGRAMS.md and VIZ_PASS.md still apply (every h2 keeps its architecture + sequence diagram).

A **concept** = any element with `data-def` (a defined term), plus any named technique/algorithm/metric/system that a
reader must understand to follow the page (even if it has no `data-def`).

## 1. Simple English (first priority)
Write for a reader whose first language may not be English and who is new to the topic.
- Sentences ≤ 20 words (hard limit 25). One idea per sentence. Active voice ("the leader sends…").
- Paragraphs ≤ 3 sentences and ≤ 70 words. Split long ones, or turn them into `ul.points` / step lists.
- Everyday words: use → not "utilise", so → not "consequently", about → not "approximately", "start" not "commence".
- Explain every technical word the first time it appears on the page, in plain words, in the same or next sentence
  ("…a **quorum**, which means a minimum number of nodes that must agree…"). Acronyms: spell out once.
- No idioms, no long noun stacks ("write-ahead log segment compaction policy" → say it step by step).
- Each concept is explained in this order: **what it is (1 plain sentence) → why it exists / what problem it solves
  → how it works (steps) → example → trade-off/when to use.** Check each concept on your pages has at least the first
  three and an example.
- Keep every fact, number and name from the book. Simplify the words, never the meaning. Do not drop content.

## 2. Examples (for every concept)
- Every concept needs at least one concrete example near it (inside the concept's own question block or the next one).
- Prefer the book's own example (`<div class="example book">`). If the book has none, add a short illustrative one:
  ```html
  <div class="example illustrative"><div class="example-head">Example</div><div class="example-body">
  <p>Short, concrete scenario with real-looking values (users, keys, numbers, prompts).</p></div></div>
  ```
  Or one sentence starting "For example, …" when that is enough. Look at existing `example` blocks on your page and
  match their markup exactly.
- Examples must be correct and consistent with the book. Everyday analogies are welcome (a library card catalogue for an
  index) but must be followed by the real technical example.
- If a concept is only a name or acronym that is fully explained by the next concept, add `data-noex="reason"` to its
  element instead (rare).

## 3. Diagrams (if applicable)
Every h2 already has architecture + sequence diagrams. Now check **each concept**: if it is a structure, a process, a
comparison or a data layout, is there a figure on the page that actually shows *this* concept? If not, add a small
diagram (`figure.diagram`, SVG in the DIAGRAMS.md style, `<span class="fig-tag new">New diagram</span>`) or an
illustrative before/after or comparison figure. Skip when a picture would add nothing (a pure definition, a policy).
Render and look at every new diagram (`python3 scripts/render_dg.py <file>`); fix overlaps.

## 4. Constraints
- Do NOT change or remove ids (h2 ids, `c-` concept anchors, figure ids). New ids unique within the page.
- Keep every book figure exactly once; keep `.tldr` boxes, question headings (h3.q), takeaways, related lists.
- Do not touch `books/*/priority.json`, other people's files, or the build scripts.

## 5. Checks (all must pass for each of your files)
- `python3 scripts/plaincheck.py books/<slug>/content/<file>` → `OK`.
  (LONG = sentence > 25 words; PARA = paragraph > 3 sentences / 70 words; NOEX = concept without example;
  HARD = page reading ease < 50.) Use `<!-- plain-ok: reason -->` right after a `</p>` only for a quoted definition
  or a list of names that cannot be split — rare.
- `python3 scripts/vizcheck.py books/<slug>/content/<file>` → `OK`.
- `python3 scripts/build.py --check books/<slug>/content/<file>` → `OK`.

## 6. Report (short)
Per file: LONG/PARA/NOEX counts before → after; examples added (book / illustrative); diagrams added; anything from the
book you found unclear or inconsistent.
