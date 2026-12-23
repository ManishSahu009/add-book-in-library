# Visualization + coverage pass (v3) — architecture & sequence diagram for every topic

The reader asked: **"do not miss any topic, and add images of architecture and sequence diagrams for each topic for
better visualization."** This pass revises existing, finished pages. AUTHORING2.md and DIAGRAMS.md still apply.

## 1. What "each topic" means
Every **h2** on a section page (`chNN-K-*.html`) is a topic. Each h2 must contain BOTH:

1. **An architecture diagram** — the *structure*: which components/actors/data structures exist and how they connect.
   Examples: client → leader → followers; tokenizer → embedding layer → transformer blocks → LM head;
   B-tree root/internal/leaf pages; RAG: query → retriever → vector DB → LLM; guardrails around a model API;
   memtable + WAL + SSTables; organisations/people/regulators for a policy topic.
2. **A sequence diagram** — the *behaviour over time*: who does what, in which order.
   UML-style: participant boxes on top, dashed lifelines, time flows down, horizontal numbered messages, replies
   dashed, optional activation bars and notes. Examples: a write being replicated and acknowledged; a request
   through a cache miss; a page split; tokens generated one by one with the KV cache; a 2PC prepare/commit round;
   an agent's plan → tool call → observe loop; a user exercising a data-deletion right.

A topic with no interacting parties still has a process: show its steps as a sequence between the things involved
(e.g. "Developer → Training job → Model → Evaluator"). Only if a topic is truly static (e.g. a pure list of named
definitions) may you skip one kind — then put `<!-- viz-skip: seq — reason -->` (or `arch`) right after the h2's
`.tldr`. Keep skips rare (target < 10% of h2s).

**Reuse before adding.** If the h2 already has an SVG that *is* a proper architecture or sequence view, retag it
instead of drawing a duplicate: add the class (`<figure class="diagram arch" …>` / `class="diagram seq"`) and change
its tag to `<span class="fig-tag arch">Architecture</span>` / `<span class="fig-tag seq">Sequence</span>`. A book
figure (option A image or option B redraw) that is clearly an architecture/sequence view can count too: add
`data-viz="arch"` or `data-viz="seq"` to its `<figure>` and keep its book tag. An existing diagram that is cramped,
inaccurate or unclear should be improved, not kept as is. HTML flows (`html-dg`) do NOT count — these two must be SVG.

## 2. Templates — copy this exact style
Open `templates/viz-examples.html` and its rendered PNGs
`dgpng/viz-examples__dg-arch-leader-replication.png` and `dgpng/viz-examples__dg-seq-leader-replication.png`.
```html
<figure class="diagram arch" id="dg-arch-SHORT">
<svg class="dg" viewBox="0 0 720 H" role="img" aria-label="Architecture: …">…</svg>
<figcaption><span class="fig-tag arch">Architecture</span><b>Short title.</b> 1–2 sentences: what the parts are and how they connect.</figcaption>
<div class="legend">…</div></figure>

<figure class="diagram seq" id="dg-seq-SHORT">
<svg class="dg" viewBox="0 0 720 H" role="img" aria-label="Sequence: …">…</svg>
<figcaption><span class="fig-tag seq">Sequence</span><b>Short title.</b> What happens, in order; point out the key step.</figcaption>
<div class="legend">…</div></figure>
```
Architecture style: group related parts in `rect.zone` containers (dashed, light) with a small bold uppercase
`t-sm t-mute t-b` label at the top-left; components are `b1..b7` boxes (bold name + optional `t-sm t-mute` second
line); arrows `ln1..ln6` + matching `arr1..arr6`; dashed lines for async/optional; numbered `circle.step` badges on
the main path; a legend that explains colours.
Sequence style: participant boxes (140×44) along the top; `path.life` lifelines (`M x 64 V bottom`); optional
`rect.act` activation bars (12 px wide) on the busy participant; each message is a horizontal `ln* arr*` path ending
2 px before the target lifeline, with a `t-sm` label 8 px above the line centred between the two lifelines (never
across a third lifeline — move the label into a free gap); replies are dashed; steps numbered in a left gutter
(`circle.step` at x = 34); a `b3` note box for an important outcome; 36–50 px between messages; 3–5 participants
(max 6). Colours keep their meaning (blue client/app · purple coordinator/process · green storage/success/reply ·
orange warning/in-flight · red failure · cyan network/stream).

Placement: put the architecture diagram right after the h2's `.tldr` (or after the first explanatory question it
illustrates) and the sequence diagram next to the "How does it work / step by step" part of that h2. Keep them the
same width as the text (the CSS does this — do not add widths). Mention each new diagram in the text in one short
sentence if it helps ("The sequence below shows …").

## 3. Accuracy rules
- Diagrams must match the book: the same components, the same order of steps, the same names, numbers and outcomes.
  Re-read the source pages for the topic before you draw. Illustrative values (x = 5, user names) are fine.
- No new claims hidden in a diagram. If the book does not specify an order, show only the order it implies.

## 4. "Don't miss any topic" — coverage audit (do this first, per file)
1. Read your source pages (PDF page range in the brief) in order and write a private topic list: every heading or
   minor heading in the book text, every sidebar/box (Note, Tip, Warning, "X Versus Y" boxes), every named
   algorithm, system, model, metric, table and code listing.
2. Your brief lists *candidate book headings whose text does not appear on your page* (machine-detected, may
   include noise like "Summary" or quotes). For each: confirm the topic is covered on your page (perhaps under another
   name). If it is missing or thin, ADD it — usually as an `h3.q` question heading with short paragraphs, and with a
   diagram if it is a process or structure. Sidebars become `<div class="block note" data-label="Book sidebar: …">`
   or a `details.deep`. "Summary" of a chapter belongs on the chapter overview page, not here — ignore it unless your
   file is the chapter overview.
3. Then tick off every topic in your list against the page. Add anything missing. Do not invent facts.

## 5. Constraints
- Do NOT change or remove existing h2 ids, `c-` concept anchors, figure ids or other ids that are link targets.
  New ids must be unique within the page (`dg-arch-…`, `dg-seq-…`).
- Keep every existing book figure exactly once. Keep the v2 reading structure (tldr, question headings, ≤ 3-sentence
  paragraphs).
- Chapter overview pages (`chapter-NN.html`) in your brief: make sure the chapter map is a clean architecture-style
  overview (retag it `arch` if it fits); no per-h2 requirement there.

## 6. Checks (all must pass)
- `python3 scripts/vizcheck.py books/<slug>/content/<file>.html` → prints `OK` (every h2 has arch + seq or a skip).
- `python3 scripts/render_dg.py books/<slug>/content/<file>.html` → open **every new or changed PNG** and fix all
  overflow, overlap, cramped labels, arrows crossing text; re-render until clean; 0 lint warnings where possible.
- `python3 scripts/build.py --check books/<slug>/content/<file>.html` → `OK`.

## 7. Report (short)
Per file: number of h2s; architecture diagrams added / retagged; sequence diagrams added / retagged; skips (with
reason); topics added by the coverage audit (list them); any book inconsistencies found.
