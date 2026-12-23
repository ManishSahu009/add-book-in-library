import json, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R); sys.path.insert(0, os.path.join(R, "scripts"))
from topics2 import gaps
jobs = json.load(open("jobs/jobs.json"))
_g = {}

def brief(j):
    b = j["book"]; bk = json.load(open(f"books/{b}/book.json")); m = json.load(open(f"books/{b}/manifest.json"))
    if b not in _g: _g[b] = gaps(b)
    lines = []
    for c in m:
        for s in c["sections"]:
            if s["file"] in j["files"]:
                g = [x for x in _g[b].get(s["file"], []) if not x.endswith(": Summary")]
                gl = ("; candidate book headings not found on the page: " + "; ".join(g)) if g else "; no candidate gaps detected (still do the audit)"
                lines.append(f'- {s["file"]} — "{s["title"]}" (Chapter {c["n"]}), PDF pages {s["start"]}–{s["end"]}{gl}')
        if c["file"] in j["overviews"]:
            lines.append(f'- {c["file"]} — chapter overview of Chapter {c["n"]} (only §5 overview rule applies)')
    L = "\n".join(lines)
    return f"""You are improving part of a static study-website library: an illustrated, simple-language study edition of "{bk['title']}" by {bk['authors']}.
Root: {R} (run all commands from here). Book slug: {b}.

The reader's new request: "do not miss any topic, and add images of architecture and sequence diagrams for each topic for better visualization."

READ FIRST, fully: docs/VIZ_PASS.md (this pass — most important), then docs/AUTHORING2.md §1–§4 and docs/DIAGRAMS.md (style and diagram rubric). Open templates/viz-examples.html and look at its two rendered PNGs in dgpng/ (viz-examples__dg-arch-leader-replication.png, viz-examples__dg-seq-leader-replication.png): match that look.

Your files (already finished pages; revise them in place) in books/{b}/content/:
{L}
Source text: books/{b}/pages/NNNN.txt (0-based PDF page numbers as above). Book figures: books/{b}/figures/ + books/{b}/figs.json.

Method, per file:
1. Coverage audit (VIZ_PASS §4): read the source pages in order; check every candidate heading listed above and every topic in the pages against the page; add what is missing (simple language, question headings, short paragraphs).
2. For every h2: make sure it has one architecture and one sequence SVG diagram (VIZ_PASS §1–§3) — retag good existing ones, improve weak ones, draw the rest. Diagrams must match the book exactly.
3. Run `python3 scripts/vizcheck.py <file>` until OK; render with `python3 scripts/render_dg.py <file>` and look at every new/changed PNG, fixing every overlap/overflow; `python3 scripts/build.py --check <file>` must print OK.
Do not touch files that are not yours. Report briefly per VIZ_PASS §7."""

if __name__ == "__main__":
    os.makedirs("jobs/viz", exist_ok=True)
    for j in jobs:
        open(f"jobs/viz/v{j['id']}.txt", "w").write(brief(j))
    print("wrote", len(jobs), "briefs")
