import json, sys, os, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
jobs = json.load(open("jobs/vjobs.json"))

def counts(b, f):
    out = subprocess.run([sys.executable, "scripts/vizcheck.py", f"books/{b}/content/{f}"], capture_output=True, text=True).stdout
    c = {}
    for line in out.splitlines():
        if line != "OK" and line.strip(): k = line.split()[0]; c[k] = c.get(k, 0) + 1
    return c

def brief(j):
    b = j["book"]; bk = json.load(open(f"books/{b}/book.json")); m = json.load(open(f"books/{b}/manifest.json"))
    lines = []
    for c in m:
        for s in c["sections"]:
            if s["file"] in j["files"]:
                k = counts(b, s["file"])
                ks = ", ".join(f"{a} {n}" for a, n in sorted(k.items())) or "clean on the checker (still review it)"
                lines.append(f'- {s["file"]} — "{s["title"]}" (Chapter {c["n"]}), PDF pages {s["start"]}–{s["end"]}; vizcheck now: {ks}')
    L = "\n".join(lines)
    return f"""You are improving part of a static study-website library: an illustrated, simple-language study edition of "{bk['title']}" by {bk['authors']}.
Root: {R} (run all commands from here). Book slug: {b}.

The reader asked for four things: (1) never change the book's own images — only colour-fill them (already automated);
(2) new diagrams must be innovative and intuitive, using real symbols (hard disk, server, user, …);
(3) sequence diagrams only where a sequence makes sense; (4) explain each topic with the structure
What → Why → Problem → Solution → How it works → Diagram → Example → Pros/cons → Alternatives, where it makes sense.

READ FIRST, fully: docs/VISUAL_PASS.md (this pass — most important), then docs/PLAIN_PASS.md §1–§2 (simple English, still required)
and docs/DIAGRAMS.md "Rubric" (diagram style). docs/AUTHORING.md lists the SVG class vocabulary (search it for "SVG vocabulary").

Your files (finished pages; revise them in place) in books/{b}/content/:
{L}
Source text: books/{b}/pages/NNNN.txt (0-based PDF page numbers above) — check facts, find the book's examples and trade-offs.
Book images: books/{b}/figures/ (original) and books/{b}/figures-color/ (colour-filled version the reader sees, when present).

Method, per file:
1. Run `python3 scripts/vizcheck.py <file>` and `python3 scripts/plaincheck.py <file>`; read the whole page.
2. Book figures with data-recheck: look at the image, rewrite caption/alt/fig-notes for it, remove data-recheck (VISUAL_PASS §1).
3. Every non-book diagram: keep / improve with icons and a more intuitive picture / delete (§2). Sequence diagrams: keep with
   data-seq-why only where they fit, else delete (§3). Each topic keeps at least one useful figure.
4. Give each topic the explanation structure with data-step headings, pros/cons and alternatives where they make sense (§4).
5. Render changed SVGs with `python3 scripts/render_dg.py <file> [ids]` and look at the PNGs; fix problems.
6. Repeat until `python3 scripts/vizcheck.py <file>`, `python3 scripts/plaincheck.py <file>` and
   `python3 scripts/build.py --check <file>` all print OK.
Do not touch files that are not yours. If a heredoc shell command is blocked, use the Edit/Write tools. Report briefly per VISUAL_PASS §7."""

if __name__ == "__main__":
    os.makedirs("jobs/visual", exist_ok=True)
    ids = [int(x) for x in sys.argv[1:]] or [j["id"] for j in jobs]
    for j in jobs:
        if j["id"] in ids: open(f"jobs/visual/v{j['id']}.txt", "w").write(brief(j))
    print("wrote", len(ids), "briefs")
