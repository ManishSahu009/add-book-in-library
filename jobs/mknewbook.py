#!/usr/bin/env python3
"""Plan and brief the WRITING of a new book (content written from scratch).
  python3 jobs/mknewbook.py <slug> --plan [--pages 14] [--sections 3]   add jobs to jobs/jobs.json (section jobs + chapter-overview jobs)
  python3 jobs/mknewbook.py <slug> [ids...]                             write briefs to jobs/new/<slug>/n<id>.txt
Brief = book facts (files, pages, h2 ids, priorities, owned concepts, figures, listings) + the reader's rules
(docs/NEW_BOOK_PROMPT.md rules 1-6) + pointers to the specs and to finished example pages."""
import json, os, re, sys, glob
from briefmode import mode_block
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
JOBS = "jobs/jobs.json"

def load(slug):
    B = f"books/{slug}"
    d = {"B": B, "book": json.load(open(f"{B}/book.json")), "man": json.load(open(f"{B}/manifest.json")),
         "figs": json.load(open(f"{B}/figs.json")) if os.path.exists(f"{B}/figs.json") else [],
         "prio": json.load(open(f"{B}/priority.json")) if os.path.exists(f"{B}/priority.json") else {}}
    cs = []
    for line in open(f"{B}/concepts.txt"):
        if line.startswith("#") or "|" not in line: continue
        k, o, l = [x.strip() for x in line.split("|", 2)]; cs.append((k, o, l))
    d["concepts"] = cs
    pages = {}
    for p in glob.glob(f"{B}/pages/*.txt"): pages[int(os.path.basename(p)[:4])] = open(p).read()
    d["pages"] = pages
    return d

def first_page(d, pat, lo, hi):
    for p in range(lo, hi + 1):
        if re.search(pat, d["pages"].get(p, "")): return p
    return None

def plan(slug, maxpages, maxsec):
    d = load(slug); jobs = json.load(open(JOBS)); jobs = [j for j in jobs if j.get("book") != slug]
    nid = max([j["id"] for j in jobs] + [-1]) + 1; new = []
    for c in d["man"]:
        cur = []; pg = 0
        def flush():
            nonlocal cur, pg, nid
            if cur:
                new.append({"book": slug, "files": [s["file"] for s in cur], "chapters": [c["n"]], "overviews": [], "id": nid, "pages": pg}); nid += 1
            cur = []; pg = 0
        for s in c["sections"]:
            n = max(1, s["end"] - s["start"])
            if cur and (pg + n > maxpages or len(cur) >= maxsec): flush()
            cur.append(s); pg += n
        flush()
    ch = [c["n"] for c in d["man"]]
    for i in range(0, len(ch), 3):
        new.append({"book": slug, "files": [], "chapters": ch[i:i + 3], "overviews": ch[i:i + 3], "id": nid, "pages": 0}); nid += 1
    json.dump(jobs + new, open(JOBS, "w"), indent=1)
    print(f"{len(new)} jobs added for {slug}: " + ", ".join(f"{j['id']}({len(j['files']) or 'ov'})" for j in new))

HINTS = {
 "microservices-patterns": ('This book\'s diagrams are colourful and clear: use the book\'s own image for every book figure (option "book figure with reading guide"; never redraw it). Add new icon diagrams only where the book explains something in words or code with no picture.', 'Code: this is a Java and microservices book. Put every code listing in `<pre><code class="lang-java">` (or lang-xml, lang-yaml, lang-sql, lang-json, lang-bash, lang-text), reproduced exactly with its indentation, caption "Listing N.M …" and a line-by-line plain-English explanation after it. Keep Java identifiers and the book\'s example names (FTGO, Order Service, Kitchen Service, Consumer, Restaurant, Ticket, …) exactly.\nIMPORTANT: the extracted page text LOSES THE INDENTATION of code. Before you write any code listing, look at its page as an image to get the real layout and line breaks: `python3 scripts/pageimg.py microservices-patterns <page> [<page>…]` writes /tmp/pageimg/microservices-patterns-NNNN.png (0-based PDF page, same numbers as pages/NNNN.txt); open it with the Read tool. Copy the code exactly as printed (indentation, line breaks, the book\'s own typos too, with a short note on the page where the book has an obvious error).'),
 "software-architecture-hard-parts": (
  "This book's diagrams are mostly coloured and clear: use the book's own image for every book figure (never redraw, crop or rearrange it). A few black-and-white figures have a colour-filled copy in books/@SLUG@/figures-color/ that the build uses automatically; you still reference assets/figures/fig-C-N.png. Add new icon diagrams only where the book explains something in words or code with no picture, and for chapter concept maps.",
  "Code: the book has few listings (captioned 'Example N-M'): Java and C# annotations/attributes, pseudocode, SQL (DDL views), JSON documents, a NetArchTest (C#) rule and similar. Put every listing in `<pre><code class=\"lang-java\">` (or lang-csharp, lang-sql, lang-json, lang-text for pseudocode, lang-xml, lang-yaml, lang-bash), reproduced exactly with its indentation, caption 'Example N-M …' and a line-by-line plain-English explanation after it. Keep the book's own example names (Sysops Squad, Ticket, Survey Service, Notification Service, Customer Registration, Ticket Assignment, …) exactly.\nIMPORTANT: the extracted page text LOSES THE INDENTATION of code. Before you write any listing, look at its page as an image: `python3 scripts/pageimg.py @SLUG@ <page> [<page>…]` writes /tmp/pageimg/@SLUG@-NNNN.png (0-based PDF page, same numbers as pages/NNNN.txt); open it with the Read tool. Copy the code exactly as printed (the book's own typos too, with a short note on the page where the book has an obvious error).\nThe book's tables (trade-off tables, scoring tables, comparison grids) must also appear on the page as real HTML tables with every row and number. Several chapters are dense Sysops Squad story sections ('Sysops Squad Saga'): they contain the book's worked examples, discussions, ADRs and trade-off tables; keep every decision, option, score and consequence. Known book typo: 'Quantative' in a heading on p421 (keep the book's spelling in the heading, add a note)."
 ),
}

HINTS["fundamentals-of-software-architecture"] = (
 "This book's diagrams are colourful and clear (most are drawn in colour; a few are star-rating tables, risk matrices, checklists, photos and one scanned legacy diagram): use the book's own image for every book figure (never redraw, crop or rearrange it). Only fig-6-1 has a colour-filled copy in books/@SLUG@/figures-color/ that the build uses automatically; you still reference assets/figures/fig-C-N.png. The star-rating tables (the 'Architecture characteristics ratings' sections) and risk matrices are images: ALSO write the ratings/values as a real HTML table (every row and star count) so they can be read and searched; the book figure stays as the image. Add new icon diagrams only where the book explains something in words with no picture, and for chapter concept maps.",
 "Code: this book has very few listings: Examples 6-1 to 6-5 (Java/C# fitness functions: cyclomatic complexity, component cycles, distance from the main sequence, ArchUnit, NetArchTest) plus a few small snippets and formulas (LCOM, abstractness, instability, distance D, the collision-rate formula in chapter 15, ADR text templates). Put every listing in `<pre><code class=\"lang-java\">` (or lang-csharp, lang-text for pseudocode, ADR templates and formulas), reproduced exactly with its indentation, caption 'Example N-M ...' and a line-by-line plain-English explanation after it. Keep the book's own names exactly.\nIMPORTANT: the extracted page text LOSES THE INDENTATION of code and garbles formulas (division bars, absolute-value bars, subscripts). Before you write any listing or formula, look at its page as an image: `python3 scripts/pageimg.py @SLUG@ <page> [<page>...]` writes /tmp/pageimg/@SLUG@-NNNN.png (0-based PDF page, same numbers as pages/NNNN.txt); open it with the Read tool. Copy code exactly as printed (the book's own typos too, with a short note on the page where the book has an obvious error). The book's tables (Tables 2-1, 4-1, 4-2, 4-3, 5-1, 14-1, 14-2, 14-3, 15-1, 22-1, 22-2, 23-1 and the ratings tables) must also appear as real HTML tables with every row and number.\nThe book is a first edition (2020) with these known slips: 'BPEL or BMP' (should be BPM) in chapter 14; 'impractically of building' in chapter 16; Table 22-2 scenario 2 ratings (-20, +20, +20, +20, -20) do not sum as printed and the text defines 'large team' as more than 12 while the table labels 12 members Large; the 100-500 MB range is unclassified in Table 15-1; the artwork of fig 14-19 says 'recieved'. Mention such slips in a short note on the page where you meet them. The page number printed on a page is not the PDF page number; always use the 0-based PDF numbers given here."
)

HINTS["redis-in-action"] = (
 "This book's diagrams are small vector pictures of Redis data (STRING / LIST / SET / HASH / ZSET boxes, trees, Venn diagrams, a few charts and two screenshots). Use the book's own image for every book figure (never redraw, crop or rearrange it). A few have a colour-filled copy in books/@SLUG@/figures-color/ that the build uses automatically; you still reference assets/figures/fig-C-N.png. Add new icon diagrams only where the book explains something in words or code with no picture (for example how a lock, a queue, a timeline or replication behaves); draw the Redis data itself (rows, keys, boxes) rather than generic boxes.",
 "Code: this is a CODE-HEAVY book. Almost every section has Python listings (redis-py client, the book's own helper functions and API style, e.g. conn.zadd(key, member, score) in the old argument order), plus redis-cli style sessions (lines starting with '>>>' or the Python console), Lua scripts (chapter 11) and a few shell commands (appendix A). Put every code listing, console session, snippet, configuration line and command in `<pre><code class=\"lang-python\">` (or lang-lua, lang-bash, lang-text), reproduced exactly with its indentation and the caption 'Listing N.M ...'. After EACH listing add a line-by-line plain-English explanation and the expected input and output where the book gives them. Keep the book's identifiers, key names (e.g. 'article:92617', 'score:', 'inv:273') and numbers exactly. If a short 'modern note' about a newer redis-py or Redis version is genuinely useful, label it 'Not from the book' and keep it factual; never replace the book's code.\nIMPORTANT: the extracted page text LOSES THE INDENTATION of code and the margin annotations (the book puts small bold side notes next to code lines). Before you write any code listing, look at its page as an image to get the real layout and line breaks: `python3 scripts/pageimg.py @SLUG@ <page> [<page>...]` writes /tmp/pageimg/@SLUG@-NNNN.png (0-based PDF page, same numbers as pages/NNNN.txt); open it with the Read tool. Copy the code exactly as printed (indentation, line breaks, the book's own typos too, with a short note on the page where the book has an obvious error). Include the side notes in your explanation. The book also has tables of commands (chapter 3, e.g. 'Table 3.1 ...'): reproduce each as a real HTML table with every row and command. The page-number printed on a page is not the PDF page number; always use the 0-based PDF numbers given here."
)

HINTS["llm-from-scratch"] = (
 "This book's diagrams are clear Manning-style vector drawings (boxes, arrows, token rows, matrices, loss curves); each is saved as a PNG. Use the book's own image for every book figure (never redraw, crop or rearrange it). About 73 have a colour-filled copy in books/@SLUG@/figures-color/ that the build uses automatically; you still reference assets/figures/fig-C-N.png. Figures of the appendices are named by chapter number: appendix A = chapter 8 (fig-8-N = 'Figure A.N'), B = 9, C = 10, D = 11 (fig-11-N = 'Figure D.N'), E = 12 (fig-12-N = 'Figure E.N'). Add new icon diagrams only where the book explains something in words or code with no picture (for example a token-to-ID pipeline, the attention steps or the training loop), and for chapter concept maps.",
 "Code: this is a CODE-HEAVY PyTorch book (Python 3, PyTorch, tiktoken, TensorFlow/OpenAI weights loading, pandas, urllib, matplotlib). Captioned 'Listing N.M' (appendices: 'Listing A.N', 'Listing D.N', 'Listing E.N') AND many uncaptioned snippets, Python-console sessions ('>>>' lines and their printed output), tensor printouts, shell commands and JSON/text examples. Put every one in `<pre><code class=\"lang-python\">` (or lang-bash, lang-json, lang-text for printed output), reproduced exactly with its indentation, the book's listing number and caption, and a plain-English explanation after it (line by line for the key lines), plus the expected output shown by the book (put printed output in a separate `lang-text` block labelled 'Output'). Keep the book's names (GPTModel, TransformerBlock, MultiHeadAttention, SelfAttention_v2, GPTDatasetV1, create_dataloader_v1, generate_text_simple, SimpleTokenizerV1/V2, calc_loss_batch, train_model_simple, SpamDataset, InstructionDataset, LoRALayer, and so on) exactly.\nIMPORTANT: the extracted page text LOSES THE INDENTATION of code and may merge lines. Before you write any code listing, look at its page as an image to get the real layout and line breaks: `python3 scripts/pageimg.py llm-from-scratch <page> [<page>…]` (with env BOOK_PDF set as given below) writes /tmp/pageimg/llm-from-scratch-NNNN.png (0-based PDF page, same numbers as pages/NNNN.txt); open it with the Read tool. Copy the code exactly as printed (the book's own typos too, with a short note on the page where the book has an obvious error). Tensor printouts such as `tensor([[0.43, 0.15, 0.89], ...])` must keep every number.\nThe code in this book is built up step by step across sections: say in one line what each snippet adds to the model so far, and link to the related section with data-ref where a concept was defined earlier."
)

PARTNOTE = {
 ("llm-from-scratch", 8): "This overview covers Appendix A (PyTorch). In this manifest the book appendices A..E are chapters 8..12 (see the figure naming rule above); appendix pages are part of the study edition, not optional.",
 ("llm-from-scratch", 1): "Front matter (pages 12-21: preface, about this book with the roadmap, about the code, about the author) sits before Chapter 1. Summarise the roadmap (which chapter builds what) and the link to the code repository in the 'big picture' of THIS overview page in a short block; keep it accurate to pages/0016.txt-0019.txt.",
 ("software-architecture-hard-parts", 2): "Part I intro: PDF pages 40-41 ('Part I: Pulling Things Apart', with its epigraph and the Part I overview) sit between Chapter 1 and Chapter 2 in the PDF. Cover that text in the 'big picture' of THIS overview page (it introduces the part that Chapters 2-7 belong to). Also note that chapter-01.html must not repeat it.",
 ("software-architecture-hard-parts", 8): "Part II intro: PDF page 234 ('Part II: Putting Things Back Together', with its epigraph) and the Chapter 8 opening pages 236-237 (DRY/WET, 'reuse is abuse', 'share nothing') belong in the 'big picture' of THIS overview page. The section pages already use some of the 236-237 ideas; keep your text short and point to them.",
 ("software-architecture-hard-parts", 9): "The chapter opening page 266 has a Sysops Squad dialogue; the section page ch09-1 already covers it inside its example. Do not repeat it in detail; summarise it in one or two sentences and link to ch09-1.",
}

def rules():
    s = open("docs/NEW_BOOK_PROMPT.md").read()
    a = s.index("## A. My rules"); b = s.index("### 7. Priority tags")
    return s[a:b].strip()

def section_block(d, s, c):
    B = d["B"]; fn = s["file"]; pre = fn.split("-")[0] + "-" + fn.split("-")[1]
    out = [f'### {fn} — "{s["title"]}" (Chapter {c["n"]} "{c["title"]}"), PDF pages {s["start"]}–{s["end"]} (0-based; text in {B}/pages/NNNN.txt; the first/last page may be shared with the neighbouring section: cover only your section)']
    subs = s["subs"]
    if subs:
        out.append("h2 topics (ids are fixed; write them in this order). Priority decides the required explanation parts:")
        sid = re.sub(r"[^a-z0-9]+", "-", s["title"].lower().replace("’", "").replace("'", "")).strip("-")
        if f"{fn}#{sid}" in d["prio"]:
            out.append(f'- id="{sid}" — {s["title"]} (opening part, starts PDF page {s["start"]}) — priority {d["prio"][f"{fn}#{sid}"]["p"]} — write this FIRST as an h2 that covers the text before the first sub-topic below')
        for b in subs:
            pr = d["prio"].get(f"{fn}#{b['id']}", {}).get("p", "medium")
            out.append(f'- id="{b["id"]}" — {b["title"]} (starts PDF page {b["page"]}) — priority {pr}')
    else:
        slugid = re.sub(r"[^a-z0-9]+", "-", s["title"].lower().replace("’", "").replace("'", "")).strip("-")
        out.append(f'This section has no subsections in the manifest: write your own h2 topics. Use h2 id="{slugid}" for the main topic (priority {d["prio"].get(f"{fn}#{slugid}", {}).get("p", "low")} — see books/{d["B"].split("/")[-1]}/priority.json; the steps your topic needs depend on it) and more h2s only if the text clearly has separate topics (then also add them as low in your report).')
    own = [(k, l) for k, o, l in d["concepts"] if o == pre]
    if own:
        out.append(f"Concepts you must DEFINE (put id=\"c-KEY\" and a one-sentence data-def on the heading or paragraph that explains it): " + "; ".join(f"{k} ({l})" for k, l in own))
    figs = []
    for f in d["figs"]:
        cn, nn = f["fig"].split("-")
        if int(cn) != c["n"]: continue
        ref = first_page(d, rf"[Ff]igure (?:{cn}|{chr(65 + int(cn) - 8) if int(cn) >= 8 else cn})[-.]{nn}\b", c["start"], f["page"]) or f["page"]
        if s["start"] <= ref < s["end"] or (s is c["sections"][-1] and ref == s["end"]): figs.append(f)
    if figs:
        out.append(f"Book figures to include (each exactly once, on this page; first mentioned on the listed page): " + "; ".join(f'fig-{f["fig"]} ({f["file"]}, p{f["page"]}: {f["caption"][:70]})' for f in figs))
    else: out.append("Book figures: none assigned to this section (check the pages anyway).")
    def owned(p, m_line):
        """True if the caption at line m_line of page p belongs to section s (not to a neighbour sharing the page)."""
        lines = d["pages"].get(p, "").split("\n"); ss = c["sections"]; i = ss.index(s)
        def hline(sec, k):
            for n, l in enumerate(lines):
                if re.match(rf"^{c['n']}\.{k}\s+\S", l) and sec["title"][:8].lower() in l.lower(): return n
            return None
        if p == s["start"] and i > 0 and ss[i - 1]["end"] == p:
            h = hline(s, i + 1)
            if h is not None and m_line < h: return False
        if p == s["end"] and i + 1 < len(ss) and ss[i + 1]["start"] == p:
            h = hline(ss[i + 1], i + 2)
            if h is not None and m_line >= h: return False
        return True
    lst = []; tb = []
    for p in range(s["start"], s["end"] + 1):
        for n, l in enumerate(d["pages"].get(p, "").split("\n")):
            m = re.match(r"^(Listing|Example) ((?:\d+|[A-E])[-.]\d+)\b", l)
            if m and owned(p, n):
                k = m.group(1) + " " + m.group(2)
                if k not in lst: lst.append(k)
            m = re.match(r"^Table ((?:\d+|[A-E])[-.]\d+)\b", l)
            if m and owned(p, n) and "Table " + m.group(1) not in tb: tb.append("Table " + m.group(1))
    if tb: out.append("Tables with a caption in your pages (reproduce each as a real HTML table with every row): " + ", ".join(tb) + ".")
    out.append("Code listings with a caption in your pages (include EVERY one in full, with its number): " + (", ".join(lst) if lst else "none captioned") + ". Also include every uncaptioned snippet, command, configuration, SQL and pseudo-code block in the text.")
    return "\n".join(out)

def brief(d, j):
    book = d["book"]; B = d["B"]; slug = B.split("/")[-1]; chap = {c["n"]: c for c in d["man"]}
    head = f"""You are writing part of a static study-website library: an illustrated, simple-English study edition of "{book['title']}" ({book['subtitle']}) by {book['authors']}.
Root: {R} (run all commands from here; use absolute paths). Book slug: {d['B'].split('/')[-1]}. The pages are written FROM SCRATCH by you (nothing exists yet for your files).

READ FIRST, fully (in this order): docs/AUTHORING2.md (page structure, components, SVG rules; where it conflicts with the rules below, the rules below and docs/VISUAL_PASS.md win),
docs/VISUAL_PASS.md (book figures, icon diagrams, strict sequence rule, explanation steps), docs/PLAIN_PASS.md §1–§2 (simple English), docs/DIAGRAMS.md (rubric), docs/AUTHORING.md (component and cross-reference vocabulary; search it for "SVG vocabulary").
Finished example pages to copy the markup from (look at them before you write): {R}/books/ddia/content/ch08-3-serializability.html (section page: steps, proscons, alternatives, book figures with fig-notes, icon diagrams, sequence with data-seq-why) and {R}/books/ddia/content/chapter-08.html (chapter overview).
Book source text: {B}/pages/NNNN.txt (0-based PDF pages). Book figures: {B}/figures/fig-C-N.png (the images the reader sees; LOOK at each with the Read tool before you caption it) and {B}/figs.json. Concept vocabulary for data-ref links: {B}/concepts.txt. Manifest: {B}/manifest.json. Priorities: {B}/priority.json (do not edit).
{HINTS.get(slug, HINTS["microservices-patterns"])[0].replace("@SLUG@", slug)}
{HINTS.get(slug, HINTS["microservices-patterns"])[1].replace("@SLUG@", slug)}

THE READER'S RULES (all apply):
{rules()}
"""
    body = []
    if j["files"]:
        body.append("YOUR FILES (write each as books/%s/content/<file>; one section page per file):\n" % d["B"].split("/")[-1])
        for fn in j["files"]:
            for c in d["man"]:
                for s in c["sections"]:
                    if s["file"] == fn: body.append(section_block(d, s, c) + "\n")
    if j["overviews"]:
        body.append("YOUR CHAPTER OVERVIEW PAGES (docs/AUTHORING2.md §2 'Chapter overview page'; copy the markup of the example chapter-08.html). Write them AFTER reading the finished section pages of the chapter in %s/content/ (list the sections as cards in manifest order, summarise the chapter, add a concept-map diagram with icons, quick revision, key terms and 4–6 quiz questions). Section pages already exist; do not edit them.\n" % d["B"])
        for n in j["overviews"]:
            c = chap[n]; first = c["sections"][0]["start"]
            opening = []
            for f in d["figs"]:
                cn, nn = f["fig"].split("-")
                if int(cn) != n: continue
                ref = first_page(d, rf"[Ff]igure (?:{cn}|{chr(65 + int(cn) - 8) if int(cn) >= 8 else cn})[-.]{nn}\b", c["start"], f["page"]) or f["page"]
                if ref < first: opening.append(f)
            body.append(f'### {c["file"]} — Chapter {n} "{c["title"]}", PDF pages {c["start"]}–{c["end"]}; the chapter opening ("big picture") is pages {c["start"]}–{first}; the chapter summary page is {c.get("summary_page", "near " + str(c["end"]))}. Sections (manifest order): ' + "; ".join(f'{s["file"]} "{s["title"]}"' for s in c["sections"]) + ". The overview page has its own h2 ids (big-picture, sections, summary, revision); it carries no priority tags.")
            body.append(PARTNOTE.get((d["B"].split("/")[-1], n), ""))
            if opening:
                body.append(f"Book figures on the chapter opening pages (put each exactly once in the 'big picture' part of the overview page, as a book figure with caption, alt text and fig-notes): " + "; ".join(f'fig-{f["fig"]} ({f["file"]}, p{f["page"]}: {f["caption"][:70]})' for f in opening))
    tail = f"""
CHECKS (all must print OK for every one of your files; fix and repeat). Fastest: `python3 scripts/checkpages.py <file> [<file> ...]` runs all three at once; the three scripts below give the same result one by one:
  python3 scripts/build.py --check {B}/content/<file>.html
  python3 scripts/plaincheck.py {B}/content/<file>.html
  python3 scripts/vizcheck.py {B}/content/<file>.html        (section pages only: NOFIG / REDRAW / SEQWHY / NOICON / BADICON / STEPS)
Render every new SVG with `python3 scripts/render_dg.py {B}/content/<file>.html` and LOOK at the PNGs in dgpng/ (delete dgpng/ files you created when done). HTML flows are not rendered by that tool; check their markup.
SHARED PAGES: the extracted text order can differ from the printed order. A listing or figure that the text shows just after the next section's heading may really be printed ABOVE that heading (end of the previous section). Look at the page image. A listing printed above your section's heading belongs to the previous section: do not reproduce it, only link to that page. A listing printed under your heading is yours even if the list above omits it. Never leave a listing of the book out, and never put one on two pages.
LISTING MARKUP: caption line exactly `<p class="listing-cap"><b>Listing N.M</b> Caption text</p>` placed directly before the `<pre><code class="lang-...">` block (use `Example` instead of `Listing` only if the book does); tables use the book caption in a `<caption>` or a `<p class="listing-cap"><b>Table N.M</b> ...</p>` line.
Do not run the full build. Only write your own files; do not touch other pages, priority.json, concepts.txt, figures, scripts or docs. Other agents write other pages at the same time and share the dgpng/ folder: delete only the dgpng PNGs you created, by exact file name (never a wildcard like ch05-*). If you must add an h2 that is not listed above, report its id so it can be rated. Write big pages in chunks (Write the first part, then append with Edit) and validate at the end.
Before you finish: (1) re-read your source pages and tick every paragraph off against your page; (2) count the code listings in your pages and confirm each is on your page; (3) confirm each book figure assigned to you appears exactly once.
REPORT (short): per file — topics written, book figures used, new diagrams / sequence diagrams kept, code listings included (count vs the book), concepts defined, checks result, and anything unclear or inconsistent in the book."""
    return head + mode_block(book) + "\n" + "\n".join(body) + tail

if __name__ == "__main__":
    a = sys.argv[1:]; slug = a[0]
    if "--plan" in a:
        mp = int(a[a.index("--pages") + 1]) if "--pages" in a else 14
        ms = int(a[a.index("--sections") + 1]) if "--sections" in a else 3
        plan(slug, mp, ms)
    else:
        d = load(slug); jobs = [j for j in json.load(open(JOBS)) if j["book"] == slug]
        ids = [int(x) for x in a[1:]] or [j["id"] for j in jobs]
        os.makedirs(f"jobs/new/{slug}", exist_ok=True)
        for j in jobs:
            if j["id"] in ids: open(f"jobs/new/{slug}/n{j['id']}.txt", "w").write(brief(d, j))
        print("wrote", len([j for j in jobs if j["id"] in ids]), "briefs to", f"jobs/new/{slug}/")
