import json, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
jobs = json.load(open(os.path.join(R, "jobs", "jobs.json")))
FIGHINT = {
"database-internals": "This book's figures are black-and-white line drawings: redraw essentially every one as a colour SVG (option B, original inside details.orig). Only keep option A for a figure that is a plain photo/chart.",
"ai-engineering": "This book's figures are mixed: many are colourful and readable (option A with a good reading guide); redraw (option B) those that are greyscale, dense, or have small text. Screenshots, charts and tables of numbers stay option A.",
"hands-on-llms": "This book's figures are colourful, clear illustrations: use option A (original + reading guide) for nearly all of them. Add new SVG diagrams where the book explains something with words or code only.",
"ddia": "DDIA's figures are black-and-white: every book figure must end up as a colour SVG redraw (option B) with the original inside details.orig. Some already have a separate 'Improved redraw of Book figure C-N' figure next to a book-fig: merge them into ONE option-B figure with id fig-C-N (keep the better SVG, retag it 'Book figure C-N · redrawn in colour', move the original into details.orig, keep useful fig-notes as text after the figure or in the caption). Fix any href/xref that pointed to the old dg-fig-C-N-redraw id.",
}

def prompt(j):
    b = j["book"]; B = os.path.join(R, "books", b)
    bk = json.load(open(os.path.join(B, "book.json"))); m = json.load(open(os.path.join(B, "manifest.json")))
    figs = json.load(open(os.path.join(B, "figs.json")))
    lines = []; allf = []
    for c in m:
        for s in c["sections"]:
            if s["file"] in j["files"]:
                subs = ", ".join(x["id"] for x in s["subs"]) or "(none: create your own h2s)"
                lines.append(f'- {s["file"]} — "{s["title"]}" (Chapter {c["n"]}), PDF pages {s["start"]}–{s["end"]}; required h2 ids in order: {subs}')
                allf += [x["fig"] for x in figs if s["start"] <= x["page"] <= s["end"]]
        if c["file"] in j["overviews"]:
            first = c["sections"][0]["start"] if c["sections"] else c["start"]
            summ = c.get("summary_page")
            ln = (f'- {c["file"]} — chapter overview of Chapter {c["n"]} "{c["title"]}": opening pages {c["start"]}–{first} for "The big picture"; '
                  + (f'summary pages {summ}–{c["end"]}' if summ else f'no separate summary heading — summarise the chapter yourself from its pages {c["start"]}–{c["end"]}'))
            if c.get("part"):
                ol = json.load(open(os.path.join(B, "outline.json")))
                num = c["part"]["num"]; same = [x for x in m if x.get("part", {}).get("num") == num]
                if c is same[0]:
                    ps = [p for d, t, p in ol if t.startswith(f"Part {num}.")]
                    if ps: ln += f'; ALSO include the Part {num} introduction ("{c["part"]["title"]}", PDF pages {ps[0]}–{c["start"]-1}) as an extra h2 id="part-intro" near the top'
                if c is same[-1]:
                    ps = [p for d, t, p in ol if t.startswith(f"Part {num} Conclusion")]
                    if ps: ln += f'; ALSO include the Part {num} conclusion (PDF pages {ps[0]}–{ps[0]+1}, check the text) as an extra h2 id="part-conclusion" before the revision section'
            lines.append(ln)
    allf = sorted(set(allf), key=lambda x: [int(t) for t in x.split("-")])
    owners = sorted({f.split("-")[0] + "-" + f.split("-")[1] for f in j["files"]})
    fl = ", ".join(allf) if allf else "none"
    L = "\n".join(lines)
    if j.get("rework"):
        return f"""You are improving part of a static study-website library: an illustrated, simple-language study edition of "{bk['title']}" by {bk['authors']}.
Root: {R} (run all commands from here). Book slug: {b}.

READ FIRST, fully: docs/AUTHORING2.md (the v2 spec — it overrides docs/AUTHORING.md) and docs/DIAGRAMS.md (diagram rubric).

Your files already exist (written with the older v1 spec) in books/{b}/content/:
{L}
Source text: books/{b}/pages/NNNN.txt. Book figures in your range: {fl} (images in books/{b}/figures/, metadata in books/{b}/figs.json).

The reader's feedback on these pages: "I do not like big paragraphs — add questions or headings so I know what I am reading; keep the language simple; use more diagrams; reuse the book diagrams with better colour; keep text and diagram width and alignment the same; do not miss any concept; revalidate all the info."
Your job: revise each file in place to fully meet docs/AUTHORING2.md §1–§4 while keeping ALL existing content and facts.
1. Re-read the source pages for each file and check every fact on the page against the book (numbers, names, algorithm steps, claims). Fix errors. Add any concept, example, edge case or named system from the book that is missing.
2. Restructure for easy reading: add a "What you will learn" block after the lead (if absent), an "In short" `.tldr` at the start of every h2, and question headings (`h3.q`/`h4.q`) so that every 2–4 short paragraphs sit under a heading. Split every paragraph longer than 3 sentences / ~60 words; turn lists of parallel ideas into bullets or `.points` cards and comparisons into tables. Simplify wording (short sentences, plain words, jargon explained) without losing precision.
3. Figures: {FIGHINT['ddia']} Every redraw must be accurate against the original image (open it with Read) and rendered/checked with render_dg.py.
4. Add new SVG diagrams where an h2 has none or an idea is still explained only in words (aim ≥ 1 per h2). Improve any existing SVG that is cramped or unclear.
5. Do NOT change or remove existing h2 ids, `c-` concept anchors (id="c-…" with data-def), or other ids that are link targets. Keep the chapter overview structure (big-picture, sections cards, summary, revision section with quiz).
6. `python3 scripts/build.py --check books/{b}/content/<file>.html` must print OK for every file; render every SVG with `python3 scripts/render_dg.py books/{b}/content/<file>.html`, look at the PNGs, and fix all overflow/overlap.
Report briefly per docs/AUTHORING2.md §7, plus a list of factual corrections you made."""
    return f"""You are writing part of a static study-website library: an illustrated, simple-language study edition of "{bk['title']}" by {bk['authors']} ({bk.get('edition','')}). Readers must be able to learn everything important from the site without the PDF.
Root: {R} (run all commands from here). Book slug: {b}.

READ FIRST, fully: docs/AUTHORING2.md (the v2 spec — it overrides docs/AUTHORING.md) and docs/DIAGRAMS.md (diagram rubric). For a feel of the component vocabulary, skim one finished page of another book, e.g. books/ddia/content/ch04-1-storage-and-indexing-for.html (but follow v2: shorter paragraphs, question headings, tldr boxes).

Write these content fragments into books/{b}/content/ (create the directory if needed):
{L}
Source text: books/{b}/pages/NNNN.txt (0-based PDF page numbers as above). Concept vocabulary: books/{b}/concepts.txt — you must define (id="c-KEY" + data-def) every concept whose owner is one of {", ".join(owners)}, and link (data-ref) concepts owned elsewhere at their first mention.
Book figures in your range (all must appear; a figure on a page shared with a neighbouring section belongs to the section whose text refers to it — skip it if the text that refers to it is outside your pages): {fl} — images in books/{b}/figures/ (open each with the Read tool), captions in books/{b}/figs.json. {FIGHINT[b]}

Method:
1. For each file, read its source pages in order. Plan the page: h2s (manifest ids), and under each the reader's questions (h3.q) in the book's order.
2. Write in simple language with short paragraphs (≤ 3 sentences), tldr boxes, question headings, bullets/cards/tables, worked practical examples (mark book vs illustrative), and code where the book has code (shortened, explained). Keep every concept, number, step, trade-off and named system/model/tool from the book. Do not invent facts.
3. Diagrams: all book figures (per the policy above) plus new SVG diagrams so that every h2 has at least one picture; render each SVG with `python3 scripts/render_dg.py books/{b}/content/<file>.html`, look at every PNG, fix overflow/overlap/cramping until clean.
4. Re-read the source pages once more and tick off every paragraph against your page; add anything missing; double-check facts.
5. `python3 scripts/build.py --check books/{b}/content/<file>.html` must print OK for every file.
Report briefly per docs/AUTHORING2.md §7."""

if __name__ == "__main__":
    if sys.argv[1] == "list":
        for x in jobs: print(x["id"], x["book"][:8], [f.split('-')[0] + '-' + f.split('-')[1] for f in x["files"]], x["overviews"])
    else:
        print(prompt(jobs[int(sys.argv[1])]))
