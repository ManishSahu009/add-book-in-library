# Diagram quality pass — standard and workflow

Root: `/Users/m0s1a4v/code/add-book-in-library` (run commands from here).
The site is a study guide for *Designing Data-Intensive Applications*. Read `AUTHORING.md` (Diagrams section) for the
SVG class vocabulary. The user reported that several diagrams are "not very clear and readable". Your job: make every
diagram in your files genuinely excellent — clear at a glance, readable, accurate, attractive.

## What changed globally (already done)
- SVG font sizes grew: default text 14px, `t-sm` 12.5px, `t-lg` 16.5px, new `t-xl` 19px bold, `t-mono` 12.5px.
  Many existing boxes were sized for the old 13/11px text, so **text may now overflow** — fix every case.
- Diagrams now render up to ~1.3x larger on wide screens and have an "Enlarge" button, but must be readable at 1:1.

## Workflow (for EVERY `<figure class="diagram">` in your files)
1. Render + lint: `python3 scripts/render_dg.py books/<slug>/content/<file>.html` → writes `dgpng/<slug>__<page>__<id>.png` and prints warnings.
2. **Look at every PNG with the Read tool.** Judge it against the rubric below, and read the surrounding text so you know
   what the diagram must teach. Check it is technically accurate against the page/book (source text in `books/<slug>/pages/NNNN.txt`).
3. Rewrite / redesign the SVG (Edit the file) where it falls short. Small fixes for good diagrams; a full redesign
   for weak ones. Keep the figure `id`, `<figcaption>` (improve it if useful) and legend.
4. Re-render, look again, iterate until the PNG is clean and lint shows no real problems (lint is heuristic; the PNG is
   the truth — but treat overflow/overlap warnings seriously).
5. `python3 scripts/build.py --check books/<slug>/content/<file>.html` must print OK.

Also scan `<figure class="diagram html-dg">` (HTML flows, not rendered by the tool): make sure they are short, clear,
and not cramped (≤ 6 nodes per row, ≤ ~8 words per node).

## Rubric — a diagram is done when
- **One idea, obvious in 5 seconds.** A clear visual hierarchy: a title-like headline only if it helps, main nodes
  prominent, secondary info quieter. Reading order is obvious (left→right or top→bottom, numbered steps for flows).
- **Readable text.** Minimum 12.5px (`t-sm`); prefer 14px for node labels. Max ~5–6 words per line, max 3 lines per box.
  **No sentences/paragraphs inside the SVG** — move explanations into the `<figcaption>` or the page text. Every label
  fits inside its box with ≥ 10px padding. No text over lines/arrows; label arrows with short words placed beside them.
- **Generous space.** Increase the viewBox height freely (width stays 640–760, typically 720). ≥ 24px gap between boxes,
  ≥ 20px margin to the viewBox edge. Don't cram several sub-diagrams side by side if stacking reads better.
- **Purposeful colour.** Colours carry meaning consistently within a diagram (e.g. blue = client/app, green = storage /
  success, orange = in-flight / warning, red = failure/conflict, purple = coordination/process, cyan = network/streams,
  slate = neutral). Add a `.legend` whenever colour encodes meaning. Don't rainbow everything.
- **Clear connectors.** Arrows have heads (`arr`, `arr1..6`), don't cross needlessly, start/end on box edges (not inside
  text), are straight or clean orthogonal paths. Sequence diagrams: lifelines dashed, messages horizontal-ish with
  labels above the arrow, time flowing downward, numbered steps.
- **Accurate.** Matches the book and the surrounding explanation exactly (numbers, names, ordering, semantics).
  Fix anything wrong or misleading (e.g. a "sliding window" must be shown as a window that slides relative to events).
- **Consistent style** with the rest of the site: rounded rects `rx="10"`, classes only (no hard-coded colours/fonts,
  no inline style), theme-aware so it works in dark mode.
- Chapter "concept map" diagrams: make them clean hub-and-spoke or top-down maps with short labels (2–5 words per
  node); details belong in the section cards below them.

## Book figures
Follow AUTHORING2.md §3: colourful, readable originals stay as `figure.book-fig` with good `fig-notes`;
black-and-white / dense / small-text originals become a colour SVG redraw (`figure.diagram id="fig-C-N"`, tag
"Book figure C-N · redrawn in colour") with the original inside `<details class="orig">`.

## Rules
- Only edit your own files (listed in your task). Don't touch other content files, CSS, JS or scripts.
- Use the Edit/Write tools for file changes (no shell heredocs writing into content/).
- Don't remove content; don't change h2/h3 ids or `c-` concept anchors.
- When finished, report: per file, which diagrams were redesigned vs touched up vs left as-is, redraws added, and
  any accuracy fixes.
