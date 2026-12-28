import json, sys, os, subprocess
from briefmode import mode_block
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
jobs = json.load(open("jobs/jobs.json"))

def counts(b, f):
    out = subprocess.run([sys.executable, "scripts/plaincheck.py", f"books/{b}/content/{f}"], capture_output=True, text=True).stdout
    c = {}
    for line in out.splitlines():
        if ": " in line and line != "OK":
            k = line.split(": ", 1)[1].split()[0]; c[k] = c.get(k, 0) + 1
    return c

def brief(j):
    total, text = _brief(j)
    return total, text + mode_block(json.load(open(f"books/{j['book']}/book.json")))

def _brief(j):
    b = j["book"]; bk = json.load(open(f"books/{b}/book.json")); m = json.load(open(f"books/{b}/manifest.json"))
    lines = []; total = 0
    for c in m:
        for s in c["sections"]:
            if s["file"] in j["files"]:
                k = counts(b, s["file"]); total += sum(k.values())
                ks = ", ".join(f"{a} {n}" for a, n in sorted(k.items())) or "already clean on the checker (still read it for simple English, examples and diagrams)"
                lines.append(f'- {s["file"]} — "{s["title"]}" (Chapter {c["n"]}), PDF pages {s["start"]}–{s["end"]}; checker now: {ks}')
    L = "\n".join(lines)
    return total, f"""You are improving part of a static study-website library: an illustrated, simple-language study edition of "{bk['title']}" by {bk['authors']}.
Root: {R} (run all commands from here). Book slug: {b}.

The reader's request: "make sure 1. we are using simple English to explain each concept, 2. we have added examples and diagrams to explain any concept (if applicable)." Simple English is the first priority.

READ FIRST, fully: docs/PLAIN_PASS.md (this pass — most important), then docs/AUTHORING2.md §1–§4 and docs/DIAGRAMS.md (style rules). docs/VIZ_PASS.md §1–§2 if you add diagrams.

Your files (finished pages; revise them in place) in books/{b}/content/:
{L}
Source text: books/{b}/pages/NNNN.txt (0-based PDF page numbers above) — use it to check facts and to find the book's own examples.

Method, per file:
1. Run `python3 scripts/plaincheck.py <file>` to see the problems.
2. Read the whole page top to bottom as a beginner. Rewrite hard or long sentences and split long paragraphs (PLAIN_PASS §1). Make sure each concept is explained what → why → how → example.
3. Add an example for every concept that lacks one (book example first, else illustrative; PLAIN_PASS §2).
4. For each concept, decide if a diagram would help and none on the page shows it; if so add one and render it (PLAIN_PASS §3).
5. Re-run plaincheck until OK; then `python3 scripts/vizcheck.py <file>` and `python3 scripts/build.py --check <file>` must print OK.
Do not touch files that are not yours. If a heredoc shell command is blocked, use the Edit/Write tools. Report briefly per PLAIN_PASS §6."""

if __name__ == "__main__":
    os.makedirs("jobs/plain", exist_ok=True)
    order = []
    for j in jobs:
        t, txt = brief(j)
        open(f"jobs/plain/x{j['id']}.txt", "w").write(txt)
        order.append((t, j["id"], j["book"]))
    json.dump(order, open("jobs/plain/order.json", "w"))
    print("wrote", len(jobs), "briefs; clean jobs:", sum(1 for t, _, _ in order if t == 0))
