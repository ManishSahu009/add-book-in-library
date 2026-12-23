#!/usr/bin/env python3
"""Assemble the static site from content fragments.

usage:
  python3 build.py            # full build into ../../ddia-site
  python3 build.py --check F  # validate one or more fragments (no output written)
"""
import json, re, os, sys, html, glob
from html.parser import HTMLParser

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # project root
BOOKS_DIR = os.path.join(W, "books")
LIB = os.path.join(W, "library")
FIGRE = r"fig-(\d+-\d+)\.(?:png|jpg)"

def all_books():
    out = []
    for d in sorted(os.listdir(BOOKS_DIR)):
        p = os.path.join(BOOKS_DIR, d, "book.json")
        if os.path.exists(p): out.append(json.load(open(p)))
    return sorted(out, key=lambda b: (b.get("order", 99), b["id"]))

def setup(slug):
    """load one book's data into module globals"""
    global BOOK, BDIR, SITE, CONTENT, MAN, FIGS, VOCAB, PAGES, BYFILE, SECPREFIX, PRIO
    BDIR = os.path.join(BOOKS_DIR, slug)
    pp = os.path.join(BOOKS_DIR, slug, "priority.json")
    PRIO = json.load(open(pp)) if os.path.exists(pp) else {}
    BOOK = json.load(open(os.path.join(BDIR, "book.json")))
    SITE = os.path.join(LIB, slug)
    CONTENT = os.path.join(BDIR, "content")
    MAN = json.load(open(os.path.join(BDIR, "manifest.json")))
    FIGS = {m["fig"]: m for m in json.load(open(os.path.join(BDIR, "figs.json")))}
    VOCAB = {}
    cp = os.path.join(BDIR, "concepts.txt")
    if os.path.exists(cp):
        for line in open(cp):
            if line.startswith("#") or "|" not in line: continue
            k, owner, label = [x.strip() for x in line.split("|", 2)]
            VOCAB[k] = {"owner": owner, "label": label}
    PAGES = []
    def add(file, title, kind, chapter=None, label=None, subs=None, pdf=None):
        PAGES.append({"file": file, "title": title, "kind": kind, "chapter": chapter,
                      "label": label or title, "subs": subs or [], "pdf": pdf})
    add("index.html", "Home", "home")
    for c in MAN:
        add(c["file"], c["title"], "chapter", c["n"], f"Chapter {c['n']}: {c['title']}", pdf=(c["start"], c["end"]))
        for i, s in enumerate(c["sections"], 1):
            add(s["file"], s["title"], "section", c["n"], f"{c['n']}.{i} {s['title']}",
                [{"id": x["id"], "title": x["title"]} for x in s["subs"]], pdf=(s["start"], s["end"]))
    add("glossary.html", "Glossary", "glossary")
    add("revision.html", "Quick Revision Notes", "revision")
    add("search.html", "Full-Text Search", "search")
    add("coverage.html", "Coverage Checklist & Report", "coverage")
    BYFILE = {p["file"]: p for p in PAGES}
    SECPREFIX = {}
    for c in MAN:
        for s in c["sections"]:
            SECPREFIX["-".join(s["file"].split("-")[:2])] = s["file"]

PRIO_LABEL = {"high": "High priority", "medium": "Medium priority", "low": "Low priority"}
H2RE = re.compile(r'<h2\b([^>]*\bid="([^"]+)"[^>]*)>([\s\S]*?)</h2>')

STEP_LABEL = {"what": "What", "why": "Why", "problem": "Problem", "solution": "Solution", "how": "How it works",
              "diagram": "Diagram", "example": "Example", "proscons": "Pros & cons", "alternatives": "Alternatives"}
def apply_steps(body):
    return re.sub(r'(<h[34]\b[^>]*\bdata-step="([a-z]+)")', lambda m: m.group(1) + f' data-steplabel="{STEP_LABEL.get(m.group(2), m.group(2))}"', body)

def apply_prio(file, body):
    """tag every rated h2 with data-prio and a priority row; returns (body, counts)"""
    counts = {"high": 0, "medium": 0, "low": 0}
    def rep(m):
        r = PRIO.get(f"{file}#{m.group(2)}")
        if not r: return m.group(0)
        counts[r["p"]] += 1
        return (f'<h2{m.group(1)} data-prio="{r["p"]}">{m.group(3)}</h2>'
                f'<div class="prio-row"><span class="prio p-{r["p"]}">{PRIO_LABEL[r["p"]]}</span><span class="prio-why">{html.escape(r["why"])}</span></div>')
    return H2RE.sub(rep, body), counts

def prio_home(frags):
    if not PRIO: return ""
    groups = {"high": [], "medium": [], "low": []}
    for c in MAN:
        for i, s in enumerate(c["sections"], 1):
            for m in H2RE.finditer(frags.get(s["file"], "")):
                r = PRIO.get(f'{s["file"]}#{m.group(2)}')
                if r: groups[r["p"]].append((s["file"], m.group(2), text_of(m.group(3)).strip(), f'{c["n"]}.{i}', r["why"]))
    h = ('<div class="part-title">Study by priority</div><p class="prio-intro">Every topic is tagged by how important it is for interviews and for growing as an engineer. '
         'Start with <span class="prio p-high">High priority</span>, then <span class="prio p-medium">Medium priority</span>; <span class="prio p-low">Low priority</span> topics are background and depth.</p><div class="prio-lists">')
    for k in ("high", "medium", "low"):
        items = "".join(f'<li><a href="{f}#{i}">{html.escape(t)}</a><small>{n} · {html.escape(w)}</small></li>' for f, i, t, n, w in groups[k])
        h += f'<details class="prio-list p-{k}"{" open" if k == "high" else ""}><summary><span class="prio p-{k}">{PRIO_LABEL[k]}</span><b>{len(groups[k])} topics</b></summary><ol>{items}</ol></details>'
    return h + "</div>"

def chapter(n):
    for c in MAN:
        if c["n"] == n: return c

# ---------------------------------------------------------------- tiny HTML tools
VOID = {"area","base","br","col","embed","hr","img","input","link","meta","source","track","wbr","path","circle","rect","line","polyline","polygon","ellipse","use","stop"}
class Check(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.stack=[]; s.errors=[]; s.ids=[]; s.refs=[]; s.hrefs=[]; s.imgs=[]
    def handle_starttag(s, tag, attrs):
        a = dict(attrs)
        if a.get("id"): s.ids.append(a["id"])
        if tag == "a":
            if "data-ref" in a: s.refs.append(a["data-ref"])
            elif a.get("href"): s.hrefs.append(a["href"])
        if tag == "img": s.imgs.append(a.get("src", ""))
        if tag not in VOID: s.stack.append((tag, s.getpos()))
    def handle_startendtag(s, tag, attrs):
        a = dict(attrs)
        if a.get("id"): s.ids.append(a["id"])
        if tag == "img": s.imgs.append(a.get("src", ""))
    def handle_endtag(s, tag):
        if tag in VOID: return
        for i in range(len(s.stack)-1, -1, -1):
            if s.stack[i][0] == tag:
                if i != len(s.stack)-1:
                    s.errors.append(f"line {s.getpos()[0]}: </{tag}> closes over unclosed <{s.stack[-1][0]}> (opened line {s.stack[-1][1][0]})")
                del s.stack[i:]; return
        if tag not in ("p", "li"): s.errors.append(f"line {s.getpos()[0]}: stray </{tag}>")

def text_of(h):
    h = re.sub(r"<(script|style|svg)[\s\S]*?</\1>", " ", h)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()

def frag_path(f): return os.path.join(CONTENT, f)

# ---------------------------------------------------------------- registry of concepts
def collect_concepts(frags):
    reg = {}
    for f, h in frags.items():
        for m in re.finditer(r'<([a-z0-9]+)\b([^>]*\bid="c-([a-z0-9-]+)"[^>]*)>', h):
            k, attrs = m.group(3), m.group(2)
            d = re.search(r'data-def="([^"]*)"', attrs)
            if d: definition = html.unescape(d.group(1))
            else:
                definition = text_of(h[m.end(): m.end() + 1500])[:230]
            label = VOCAB.get(k, {}).get("label")
            if not label:
                lm = re.search(r'data-label="([^"]*)"', attrs)
                label = html.unescape(lm.group(1)) if lm else k.replace("-", " ").capitalize()
            if k in reg and reg[k]["file"] != f:
                own = SECPREFIX.get(VOCAB.get(k, {}).get("owner", ""), "")
                if own != f: continue
            reg[k] = {"file": f, "label": label, "def": definition}
    return reg


def resolve_refs(f, h, reg, gl, log):
    def rep(m):
        attrs, inner = m.group(1), m.group(2)
        key = re.search(r'data-ref="([^"]+)"', attrs).group(1)
        if key in reg:
            tgt = reg[key]["file"]
            href = ("" if tgt == f else tgt) + "#c-" + key
            return f'<a class="xref" data-key="{key}" href="{href}">{inner}</a>'
        if key in gl:
            href = ("" if f == "glossary.html" else "glossary.html") + "#g-" + key
            return f'<a class="xref" data-key="{key}" href="{href}">{inner}</a>'
        log.append(f"{f}: unresolved data-ref '{key}' (unlinked)")
        return inner
    return re.sub(r'<a\b([^>]*\bdata-ref="[^"]+"[^>]*)>([\s\S]*?)</a>', rep, h)

# ---------------------------------------------------------------- page template
CSS = open(os.path.join(W, "src", "site.css")).read()
ICONS = open(os.path.join(W, "src", "icons.svg")).read()
JS = open(os.path.join(W, "src", "runtime.js")).read()
PREPAINT = ("(function(){try{var p=JSON.parse(localStorage.getItem('lib:prefs')||'{}'),r=document.documentElement;"
            "r.setAttribute('data-theme',p.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));"
            "if(p.accent)r.setAttribute('data-accent',p.accent);if(p.font)r.setAttribute('data-font',p.font);"
            "if(p.width)r.setAttribute('data-width',p.width);if(p.fs)r.style.setProperty('--fs',p.fs+'px')}catch(e){}})();")
MARKERS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>' +
    "".join(f'<marker id="arw{s}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="var({v})"/></marker>'
            for s, v in [("", "--muted"), ("1", "--c1"), ("2", "--c2"), ("3", "--c3"), ("4", "--c4"), ("5", "--c5"), ("6", "--c6")]) +
    '</defs></svg>')

def book_js():
    credit = (f"Study companion based on <i>{html.escape(BOOK['title'])}</i>, {html.escape(BOOK.get('edition',''))}, by {html.escape(BOOK['authors'])} ({html.escape(BOOK.get('publisher',''))}). "
              "Blue “From the book” tags mark the book’s own figures and examples; violet “New diagram” and amber “Illustrative example” tags mark additions made for this guide.")
    return "window.BOOK=" + json.dumps({"id": BOOK["id"], "short": BOOK["short"], "title": BOOK["title"], "subtitle": BOOK.get("subtitle", ""), "credit": credit}, ensure_ascii=False) + ";"

def page_html(p, body, nav_js, search_js, body_class=""):
    title = p["label"] if p["kind"] != "home" else BOOK["title"] + " — Interactive Learning Edition"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="assets/cover.jpg">
<title>{html.escape(title)} · {html.escape(BOOK['short'])} Learning Edition</title>
<meta name="description" content="{html.escape(p['label'])} — an illustrated study guide to {html.escape(BOOK['title'])}">
<script>{PREPAINT}</script>
<style>{CSS}</style>
</head>
<body class="{body_class}">
{MARKERS}
{ICONS if 'href="#ic-' in body else ""}
<main id="content"><article class="doc">
{body}
</article></main>
<script>{book_js()}{nav_js}</script>
<script>{search_js}</script>
<script>{JS}</script>
</body>
</html>
"""

# ---------------------------------------------------------------- checks for one fragment
def check_fragment(f, h, reg=None, gl=None):
    probs = []
    c = Check(); c.feed(h); c.close()
    probs += c.errors
    for t, pos in c.stack:
        if t not in ("p", "li", "html", "body"): probs.append(f"unclosed <{t}> opened line {pos[0]}")
    dup = {i for i in c.ids if c.ids.count(i) > 1}
    if dup: probs.append("duplicate ids: " + ", ".join(sorted(dup)))
    p = BYFILE.get(f)
    if p and p["kind"] == "section":
        for s in p["subs"]:
            if s["id"] not in c.ids: probs.append(f"missing required subsection id '{s['id']}' ({s['title']})")
        pref = "-".join(f.split("-")[:2])
        for k, v in VOCAB.items():
            if v["owner"] == pref and ("c-" + k) not in c.ids:
                probs.append(f"must define concept anchor id=\"c-{k}\" ({v['label']})")
    if p and p["kind"] == "chapter" and "revision" not in c.ids:
        probs.append('chapter page must contain <section class="revision" id="revision">')
    for r in c.refs:
        if r not in VOCAB and ("c-" + r) not in c.ids and not (reg and r in reg) and not (gl and r in gl):
            probs.append(f"data-ref '{r}' is not in concepts.txt nor defined on this page")
    for src in c.imgs:
        if not os.path.exists(os.path.join(BDIR, src.replace("assets/figures/", "figures/"))): probs.append(f"image not found: {src}")
    for hr in c.hrefs:
        if hr.startswith(("http:", "https:", "mailto:")): continue
        file, _, frag = hr.partition("#")
        if file and file not in BYFILE: probs.append(f"link to unknown page: {hr}")
        elif not file and frag and frag not in c.ids: probs.append(f"in-page link to missing id: #{frag}")
    if re.search(r"<h1\b", h) is None and p and p["kind"] in ("chapter", "section"): probs.append("missing <h1>")
    if re.search(r'href="#"', h): probs.append('placeholder href="#" found')
    return probs

# ---------------------------------------------------------------- generated pages
def chap_lead(n):
    p = frag_path(f"chapter-{n:02d}.html")
    if not os.path.exists(p): return ""
    m = re.search(r'<p class="lead"[^>]*>([\s\S]*?)</p>', open(p).read())
    t = text_of(m.group(1)) if m else ""
    return t if len(t) < 260 else t[:250].rsplit(" ", 1)[0] + "…"

def parts():
    """[(first chapter n, title)] from book.json or manifest part info"""
    if BOOK.get("parts"): return [tuple(x) for x in BOOK["parts"]]
    out = []; seen = set()
    for c in MAN:
        pt = c.get("part")
        if pt and pt["num"] not in seen:
            seen.add(pt["num"]); out.append((c["n"], f"Part {pt['num']} · {pt['title']}"))
    return out

def build_home(existing):
    nsec = sum(len(c["sections"]) for c in MAN)
    nsub = sum(len(s["subs"]) for c in MAN for s in c["sections"])
    first = MAN[0]
    h = f"""<section class="hero"><div class="book-hero"><div class="hero-cover"><img src="assets/cover.jpg" alt="Cover of {html.escape(BOOK['title'])}" width="685" height="900"></div><div>
<div class="eyebrow">Interactive learning edition · {html.escape(BOOK.get('edition',''))}</div>
<h1>{html.escape(BOOK['title'])}</h1>
<p>{html.escape(BOOK.get('blurb',''))} Every chapter of {html.escape(BOOK['authors'])}’s book, explained in simple language with colour diagrams, practical examples and quick-revision notes.</p>
<div class="hero-actions"><a class="btn primary" href="{first['file']}">Start with Chapter {first['n']} →</a><button class="btn" type="button" onclick="DDIA_search()">Search the book <kbd>/</kbd></button><a class="btn" href="revision.html">Quick revision</a><a class="btn" href="glossary.html">Glossary</a></div>
</div></div>
<div class="stats"><div><b>{len(MAN)}</b><span>chapters</span></div><div><b>{nsec}</b><span>section pages</span></div><div><b>{nsub}</b><span>sub-topics</span></div><div><b>{len(VOCAB)}</b><span>linked concepts</span></div><div><b>{len(FIGS)}</b><span>book figures</span></div></div>
</section>
<div class="continue" id="continue"><span>Continue where you left off:</span><a href="{first['file']}">Chapter {first['n']}</a></div>
<div class="card" style="margin-bottom:10px"><b style="font-family:var(--font-sans)">Your progress</b><div class="meter" id="overall-progress"><i></i></div><small id="progress-label" style="color:var(--muted);font-family:var(--font-sans)"></small></div>
"""
    P = dict(parts()); open_list = False
    for c in MAN:
        if c["n"] in P or not open_list and c is first:
            if open_list: h += "</div>"
            h += (f'<div class="part-title">{html.escape(P[c["n"]])}</div>' if c["n"] in P else '<div class="part-title">Chapters</div>') + '<div class="chapter-list">'
            open_list = True
        chips = "".join(f'<a href="{s["file"]}">{html.escape(s["title"])}</a>' for s in c["sections"])
        h += f"""<div class="ch-card"><div class="ch-badge">{c['n']}</div><div><h3><a href="{c['file']}">{html.escape(c['title'])}</a></h3><p>{html.escape(chap_lead(c['n']))}</p><div class="ch-topics">{chips}</div></div></div>"""
    if open_list: h += "</div>"
    h += prio_home(existing)
    ex = next(iter(VOCAB), None)
    h += f"""<div class="part-title">How to use this site</div>
<div class="compare">
<div class="c1"><h4>Navigate</h4><p>Sidebar for chapters, the right-hand outline for the current page, breadcrumbs on top, and previous/next at the bottom of each page. The <b>Library</b> button returns to all books.</p></div>
<div class="c4"><h4>Follow concepts</h4><p>{f'<a data-ref="{ex}">Dotted links</a>' if ex else 'Dotted links'} jump to the page that explains a concept (hover for a preview). A “Back to” pill returns you to exactly where you were.</p></div>
<div class="c2"><h4>Search</h4><p>Press <kbd>/</kbd> or <kbd>⌘K</kbd> to search topics, concepts, glossary terms and figures. Use full-text search to find any phrase.</p></div>
<div class="c3"><h4>Personalise</h4><p>Use the sliders icon for light/sepia/dark mode, accent colour, typeface, font size and reading width. Settings are saved locally and shared by all books.</p></div>
</div>
<p style="font-family:var(--font-sans);font-size:14px;color:var(--muted)"><span class="fig-tag book">From the book</span> marks figures and examples taken from the book. <span class="fig-tag new">New diagram</span> and amber “Illustrative example” tags mark additions made for this guide.</p>"""
    return h

def build_glossary(reg):
    """generated glossary (used when the book has no hand-written glossary fragment)"""
    items = sorted(((v["label"], k, v) for k, v in reg.items()), key=lambda x: x[0].lower())
    letters = []; body = ""; cur = None
    for label, k, v in items:
        L = label[0].upper() if label[0].isalpha() else "#"
        if L != cur:
            if cur is not None: body += "</dl>"
            cur = L; lid = "letter-" + ("num" if L == "#" else L.lower()); letters.append((L, lid))
            body += f'<h2 class="gl-letter" id="{lid}">{L}</h2><dl class="glossary">'
        body += (f'<div id="g-{k}"><dt>{html.escape(label)}</dt><dd>{html.escape(v["def"])} '
                 f'<span class="see">Explained in depth: <a data-ref="{k}">{html.escape(label)}</a> ({html.escape(BYFILE[v["file"]]["label"])})</span></dd></div>')
    if cur is not None: body += "</dl>"
    nav = " ".join(f'<a href="#{lid}">{L}</a>' for L, lid in letters)
    return (f'<h1>Glossary</h1><p class="lead">Short, plain-English definitions of the key concepts in <i>{html.escape(BOOK["title"])}</i>. '
            'Each entry gives the core idea; follow the “Explained in depth” link for the full explanation with diagrams.</p>'
            '<input id="gl-filter" class="gl-filter" type="search" placeholder="Filter terms…" aria-label="Filter glossary terms">'
            f'<nav class="gl-letters" aria-label="Jump to letter">{nav}</nav>{body}')

def build_revision(frags):
    h = '<h1>Quick Revision Notes</h1><p class="lead">The essential points of every chapter on one page — ideal for review before an interview, exam or design discussion. Each block links back to the full explanation.</p>'
    for c in MAN:
        fr = frags.get(c["file"], "")
        m = re.search(r'<section class="revision"[^>]*>([\s\S]*?)</section>', fr)
        body = m.group(1) if m else "<p>(Revision notes not available.)</p>"
        body = re.sub(r"<h2\b[^>]*>[\s\S]*?</h2>", "", body, count=1)
        body = re.sub(r'\sid="[^"]*"', "", body)
        body = re.sub(r'href="#', f'href="{c["file"]}#', body)
        h += f'<h2 id="ch{c["n"]:02d}">Chapter {c["n"]}: {html.escape(c["title"])}</h2><div class="revision">{body}<p style="margin-top:1em"><a href="{c["file"]}">Open chapter {c["n"]} →</a></p></div>'
    return h

def build_search():
    return '<h1>Full-Text Search</h1><p class="lead">This page carries the complete text index of the site, so it can find any phrase in any paragraph. Type in the search box (it opens automatically), or press <kbd>/</kbd>.</p><p><button class="btn" type="button" onclick="DDIA_search()">Open search</button></p>'

def build_coverage(frags, reg, report):
    rows = ""
    tot = ok = 0
    for c in MAN:
        cf = frags.get(c["file"])
        rows += f'<h3 id="cov-ch{c["n"]:02d}">Chapter {c["n"]}: {html.escape(c["title"])}</h3><div class="table-wrap"><table><thead><tr><th>Book section / subsection</th><th>Book pages</th><th>Site location</th><th>Status</th></tr></thead><tbody>'
        tot += 1; good = cf is not None; ok += good
        rows += f'<tr><td><b>Chapter overview, summary &amp; revision</b></td><td>{c["start"]+1}–{c["end"]+1}</td><td><a href="{c["file"]}">{c["file"]}</a></td><td>{"✅ Covered" if good else "❌ Missing"}</td></tr>'
        for s in c["sections"]:
            sf = frags.get(s["file"]); tot += 1; good = sf is not None; ok += good
            rows += f'<tr><td><b>{html.escape(s["title"])}</b></td><td>{s["start"]+1}–{s["end"]+1}</td><td><a href="{s["file"]}">{s["file"]}</a></td><td>{"✅ Covered" if good else "❌ Missing"}</td></tr>'
            for x in s["subs"]:
                tot += 1; good = bool(sf) and f'id="{x["id"]}"' in sf; ok += good
                loc = f'<a href="{s["file"]}#{x["id"]}">#{x["id"]}</a>' if good else "—"
                rows += f'<tr><td style="padding-left:28px">↳ {html.escape(x["title"])}</td><td>{x["page"]+1}</td><td>{loc}</td><td>{"✅ Covered" if good else "❌ Missing"}</td></tr>'
        rows += "</tbody></table></div>"
    figs_used = set()
    for h in frags.values(): figs_used |= {"fig-" + x for x in re.findall(r'assets/figures/' + FIGRE, h)}
    concepts_ok = sum(1 for k in VOCAB if k in reg)
    rep = "".join(f"<li>{html.escape(r)}</li>" for r in report) or "<li>None — all checks passed.</li>"
    h = f"""<h1>Coverage Checklist &amp; Build Report</h1>
<p class="lead">A generated audit of this site against the original book’s table of contents. It is rebuilt every time the site is built, so it reflects what is actually here.</p>
<div class="compare"><div class="c2"><h4>{ok} / {tot}</h4><p>book chapters, sections and subsections mapped to a page or anchor</p></div>
<div class="c4"><h4>{concepts_ok} / {len(VOCAB)}</h4><p>cross-referenced concepts with a dedicated explanation anchor</p></div>
<div class="c1"><h4>{len(figs_used)} / {len(FIGS)}</h4><p>original book figures reused (with annotations)</p></div></div>
<h2 id="notes">Build notes and incomplete items</h2><ul>{rep}</ul>
<p>Not reproduced: the book’s bibliographic reference lists, its index (replaced by search and the glossary), the preface’s publisher boilerplate, and the colophon.</p>
<h2 id="checklist">Chapter-by-chapter checklist</h2>{rows}"""
    return h

# ---------------------------------------------------------------- search index
def index_entries(frags, reg):
    full, compact = [], []
    def add(e, xlen=150):
        full.append(e)
        c = dict(e); c["x"] = e.get("x", "")[:xlen]
        if not c["x"]: del c["x"]
        compact.append(c)
    for p in PAGES:
        f = p["file"]; h = frags.get(f)
        if not h or p["kind"] not in ("chapter", "section"): continue
        ch = p["chapter"]; chap = chapter(ch)
        path = f"Chapter {ch} · {chap['title']}" + (f" › {p['title']}" if p["kind"] == "section" else "")
        lead = re.search(r'<p class="lead"[^>]*>([\s\S]*?)</p>', h)
        add({"k": "page" if p["kind"] == "chapter" else "section", "t": p["label"], "u": f, "p": path,
             "x": text_of(lead.group(1)) if lead else ""}, 110)
        parts = re.split(r'(<h[23]\b[^>]*>[\s\S]*?</h[23]>)', h)
        for i in range(1, len(parts), 2):
            hm = re.match(r'<h([23])\b[^>]*?(?:id="([^"]+)")?[^>]*>([\s\S]*?)</h[23]>', parts[i])
            if not hm: continue
            hid = hm.group(2) or re.sub(r"[^a-z0-9]+", "-", text_of(hm.group(3)).lower()).strip("-")
            body = text_of(parts[i+1] if i+1 < len(parts) else "")
            add({"k": "section", "t": text_of(hm.group(3)), "u": f"{f}#{hid}", "p": path, "x": body[:6000]}, 0)
    for k, v in reg.items():
        P = BYFILE[v["file"]]
        add({"k": "concept", "t": v["label"], "u": f'{v["file"]}#c-{k}', "p": P["label"], "x": v["def"]}, 90)
    g = frags.get("glossary.html", "")
    for m in re.finditer(r'<div[^>]*id="g-([a-z0-9-]+)"[^>]*>\s*<dt[^>]*>([\s\S]*?)</dt>\s*<dd[^>]*>([\s\S]*?)</dd>', g):
        add({"k": "glossary", "t": text_of(m.group(2)), "u": f"glossary.html#g-{m.group(1)}", "p": "Glossary", "x": text_of(m.group(3))}, 90)
    for f, h in frags.items():
        for m in re.finditer(r'<figure[^>]*?(?:id="([^"]+)")?[^>]*>([\s\S]*?)</figure>', h):
            cap = re.search(r"<figcaption[^>]*>([\s\S]*?)</figcaption>", m.group(2))
            if not cap: continue
            fid = m.group(1)
            add({"k": "figure", "t": text_of(cap.group(1))[:140], "u": f + (f"#{fid}" if fid else ""), "p": BYFILE[f]["label"] if f in BYFILE else f, "x": ""}, 0)
    return full, compact

# ---------------------------------------------------------------- link check on output
def link_check():
    probs = []; ids = {}
    files = sorted(glob.glob(os.path.join(SITE, "*.html")))
    for fp in files:
        ids[os.path.basename(fp)] = set(re.findall(r'\bid="([^"]+)"', open(fp).read()))
    for fp in files:
        f = os.path.basename(fp); h = open(fp).read()
        h = re.sub(r"<script>[\s\S]*?</script>", "", h)
        for href in re.findall(r'href="([^"]+)"', h):
            if href.startswith(("http:", "https:", "mailto:", "assets/")): continue
            file, _, frag = href.partition("#"); file = file.split("?")[0] or f
            if file not in ids: probs.append(f"{f}: broken link {href}"); continue
            if frag and frag not in ids[file]: probs.append(f"{f}: missing anchor {href}")
        for src in re.findall(r'src="([^"]+)"', h):
            if not os.path.exists(os.path.join(SITE, src)): probs.append(f"{f}: missing image {src}")
    # nav data + search targets
    for p in PAGES:
        if p["file"] not in ids: probs.append(f"nav: page {p['file']} not generated")
        for s in p["subs"]:
            if p["file"] in ids and s["id"] not in ids[p["file"]]: probs.append(f"nav: {p['file']}#{s['id']} missing")
    return probs

# ---------------------------------------------------------------- assets
def sync_assets():
    import shutil
    dst = os.path.join(SITE, "assets", "figures"); os.makedirs(dst, exist_ok=True)
    src = os.path.join(BDIR, "figures")
    want = set(os.listdir(src)) if os.path.isdir(src) else set()
    col = os.path.join(BDIR, "figures-color")
    for f in want:
        s_, d_ = os.path.join(src, f), os.path.join(dst, f)
        if os.path.exists(os.path.join(col, f)): s_ = os.path.join(col, f)
        if not os.path.exists(d_) or os.path.getmtime(d_) < os.path.getmtime(s_) or os.path.getsize(d_) != os.path.getsize(s_): shutil.copy2(s_, d_)
    for f in os.listdir(dst):
        if f not in want: os.remove(os.path.join(dst, f))
    cov = os.path.join(BDIR, "cover.jpg")
    if os.path.exists(cov): shutil.copy2(cov, os.path.join(SITE, "assets", "cover.jpg"))

# ---------------------------------------------------------------- one book
def build_book(slug):
    setup(slug)
    os.makedirs(SITE, exist_ok=True); sync_assets()
    frags = {}
    for p in PAGES:
        fp = frag_path(p["file"])
        if os.path.exists(fp): frags[p["file"]] = open(fp).read()
    reg = collect_concepts(frags)
    if "glossary.html" not in frags: frags["glossary.html"] = build_glossary(reg); gen_gloss = True
    else: gen_gloss = False
    gl = set(re.findall(r'id="g-([a-z0-9-]+)"', frags["glossary.html"]))
    report = []
    for p in PAGES:
        if p["kind"] in ("chapter", "section") and p["file"] not in frags:
            report.append(f"MISSING page content: {p['file']} ({p['label']})")
    for k, v in VOCAB.items():
        if k not in reg: report.append(f"concept '{k}' ({v['label']}) has no anchor; links fall back to glossary or plain text")
    for f, h in frags.items():
        if gen_gloss and f == "glossary.html": continue
        for x in check_fragment(f, h, reg, gl):
            if "must define concept" in x or "data-ref" in x: continue
            report.append(f"{f}: {x}")

    for k, v in reg.items(): v["where"] = BYFILE[v["file"]]["label"]
    nav = {"pages": [{k: p[k] for k in ("file", "title", "kind", "chapter", "label", "subs")} for p in PAGES],
           "chapters": [{"n": c["n"], "title": c["title"], "file": c["file"], "sections": [s["file"] for s in c["sections"]]} for c in MAN],
           "concepts": {k: {"label": v["label"], "def": v["def"], "where": v["where"]} for k, v in reg.items()}}
    gen_frags = dict(frags)
    gen_frags["index.html"] = build_home(frags)
    gen_frags["revision.html"] = build_revision(frags)
    gen_frags["search.html"] = build_search()
    full, compact = index_entries(gen_frags, reg)
    nav_js = "window.NAV=" + json.dumps(nav, separators=(",", ":"), ensure_ascii=False) + ";window.DDIA_search=function(){document.getElementById('search-btn').click()};"
    ptab = sorted({e["p"] for e in compact if e.get("p")})
    pidx = {v: i for i, v in enumerate(ptab)}
    for e in compact:
        if e.get("p"): e["p"] = pidx[e["p"]]
        if e["k"] == "figure": e["t"] = e["t"][:90]
    compact_js = ("window.SEARCH=(function(P,E){E.forEach(function(e){if(typeof e.p==='number')e.p=P[e.p]});return E})(" +
                  json.dumps(ptab, separators=(",", ":"), ensure_ascii=False) + "," + json.dumps(compact, separators=(",", ":"), ensure_ascii=False) + ");")
    full_js = "window.SEARCH_FULL=" + json.dumps(full, separators=(",", ":"), ensure_ascii=False) + ";"

    for old in glob.glob(os.path.join(SITE, "*.html")): os.remove(old)
    log = []
    def emit(p, body, cls=""):
        body = resolve_refs(p["file"], body, reg, gl, log)
        pc = None
        body = apply_steps(body)
        if p["kind"] == "section" and PRIO: body, pc = apply_prio(p["file"], body)
        if p["kind"] in ("chapter", "section"):
            words = len(text_of(body).split())
            a, b = p["pdf"]
            eyebrow = f'<div class="eyebrow">Chapter {p["chapter"]}' + (f' · Section {p["label"].split(" ")[0]}' if p["kind"] == "section" else " · Overview") + '</div>'
            meta = (f'<div class="page-meta"><span class="chip"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>{max(1, round(words/230))} min read</span>'
                    f'<span class="chip"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/></svg>Book pp. {a+1}–{b+1} (PDF)</span>'
                    + (f'<span class="chip"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 3 8l9 5 9-5z"/><path d="m3 13 9 5 9-5"/></svg>{len(p["subs"])} sub-topics</span>' if p["subs"] else "")
                    + ("".join(f'<span class="chip prio-chip p-{k}"><i></i>{pc[k]} {k}</span>' for k in ("high", "medium", "low") if pc[k]) if pc and any(pc.values()) else "") + '</div>')
            body = re.sub(r"(<h1\b)", eyebrow + r"\1", body, count=1)
            body = re.sub(r'(</p>)', r"\1" + meta, body, count=1) if '<p class="lead"' in body else body
        def dims(m):
            tag = m.group(0); f = re.search(FIGRE, tag)
            if f and f.group(1) in FIGS and "width=" not in tag:
                d = FIGS[f.group(1)]; tag = tag[:-1].rstrip("/").rstrip() + f' width="{d["w"]}" height="{d["h"]}">'
            return tag
        body = re.sub(r'<img\b[^>]*>', dims, body)
        sj = full_js if p["kind"] == "search" else compact_js
        open(os.path.join(SITE, p["file"]), "w").write(page_html(p, body, nav_js, sj, cls))
    for p in PAGES:
        if p["kind"] == "coverage": continue
        if p["file"] in gen_frags: emit(p, gen_frags[p["file"]], "wide-page no-toc" if p["kind"] == "home" else ("no-toc" if p["kind"] == "search" else ""))
        else:
            emit(p, f'<h1>{html.escape(p["title"])}</h1><p class="lead">This page has not been written yet.</p>')
    report += log
    emit(BYFILE["coverage.html"], build_coverage(frags, reg, report))
    probs = link_check()
    if probs:
        report += probs
        emit(BYFILE["coverage.html"], build_coverage(frags, reg, report))
    done = sum(1 for p in PAGES if p["kind"] in ("chapter", "section") and p["file"] in frags)
    total = sum(1 for p in PAGES if p["kind"] in ("chapter", "section"))
    print(f"[{slug}] pages: {len(glob.glob(os.path.join(SITE,'*.html')))}  written: {done}/{total}  concepts: {len(reg)}/{len(VOCAB)}  glossary: {len(gl)}  search entries: {len(full)}")
    print(f"[{slug}] report items: {len(report)}  link problems: {len(probs)}")
    for r in report[:60]: print("  -", r)
    return {"book": BOOK, "chapters": len(MAN), "sections": total - len(MAN), "written": done, "total": total,
            "figures": len(FIGS), "concepts": len(reg), "pages": [p["file"] for p in PAGES if p["kind"] in ("chapter", "section")]}

# ---------------------------------------------------------------- library home
LIB_JS = r"""(function(){var r=document.documentElement;function g(k,d){try{var v=localStorage.getItem(k);return v===null?d:JSON.parse(v)}catch(e){return d}}
var p=g('lib:prefs',{});var tb=document.getElementById('theme-btn');
function paint(){var dark=r.getAttribute('data-theme')==='dark';tb.innerHTML=dark?'☀':'☾';tb.setAttribute('aria-label',dark?'Switch to light mode':'Switch to dark mode')}
tb.onclick=function(){var t=r.getAttribute('data-theme')==='dark'?'light':'dark';r.setAttribute('data-theme',t);p.theme=t;try{localStorage.setItem('lib:prefs',JSON.stringify(p))}catch(e){}paint()};paint();
document.querySelectorAll('.book-card').forEach(function(c){var id=c.getAttribute('data-book'),pages=JSON.parse(c.getAttribute('data-pages')),read=g('lib:'+id+':read',{}),n=0;
pages.forEach(function(f){if(read[f])n++});var pct=pages.length?Math.round(100*n/pages.length):0;c.querySelector('.bar i').style.width=pct+'%';
c.querySelector('.prog').textContent=n?(pct+'% read · '+n+' of '+pages.length+' pages'):'Not started yet';
var last=g('lib:'+id+':last',null);if(last&&last.file){c.href=id+'/'+last.file+'?resume=1';var b=c.querySelector('.resume');b.style.display='block';b.textContent='Continue →'}});})();"""

def build_library(stats):
    os.makedirs(LIB, exist_ok=True)
    cards = ""
    for st in stats:
        b = st["book"]
        cards += (f'<a class="book-card" href="{b["id"]}/index.html" data-book="{b["id"]}" data-pages=\'{json.dumps(st["pages"])}\' style="--bh:{b.get("hue",243)}">'
                  f'<span class="resume"></span><div class="cover"><img src="{b["id"]}/assets/cover.jpg" alt="Cover of {html.escape(b["title"])}" loading="lazy"></div>'
                  f'<div class="info"><span class="topic">{html.escape(b.get("topic",""))}</span><h2>{html.escape(b["title"])}</h2>'
                  f'<span class="by">{html.escape(b["authors"])} · {html.escape(b.get("edition",""))}</span>'
                  f'<p class="blurb">{html.escape(b.get("blurb",""))}</p>'
                  f'<div class="meta"><span>{st["chapters"]} chapters</span><span>{st["sections"]} sections</span><span>{st["figures"]} figures</span><span>{st["concepts"]} concepts</span></div>'
                  f'<div class="bar"><i></i></div><span class="prog">Not started yet</span></div></a>')
    nb = len(stats); nch = sum(s["chapters"] for s in stats); nsec = sum(s["sections"] for s in stats); nfig = sum(s["figures"] for s in stats)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Learning Library · Illustrated study editions</title>
<meta name="description" content="Illustrated, interactive study editions of engineering books.">
<script>{PREPAINT}</script><style>{CSS}</style></head>
<body class="library"><div class="lib-wrap">
<div class="lib-top"><div class="lib-brand"><span class="brand-mark">LIB</span>Learning Library</div><button class="icon-btn" id="theme-btn" type="button" aria-label="Toggle dark mode">☾</button></div>
<section class="lib-hero"><h1>Learn the books, <em>one picture at a time</em>.</h1>
<p>Each book here is rewritten as a simple, visual study guide: short sections that each answer a clear question, colour diagrams, practical examples, a glossary and quick-revision notes. Pick a book to open it.</p></section>
<div class="lib-stats"><span><b>{nb}</b> books</span><span><b>{nch}</b> chapters</span><span><b>{nsec}</b> section pages</span><span><b>{nfig}</b> book figures</span><span>Works offline</span></div>
<div class="shelf">{cards}</div>
<div class="lib-foot">Study companions based on the original books. Your reading progress and appearance settings are stored only in this browser.</div>
</div><script>{LIB_JS}</script></body></html>"""
    open(os.path.join(LIB, "index.html"), "w").write(page)
    open(os.path.join(W, "index.html"), "w").write('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Learning Library</title><meta http-equiv="refresh" content="0; url=library/index.html"></head><body><p>Opening the <a href="library/index.html">Learning Library</a>…</p></body></html>')
    print(f"[library] {nb} books -> {os.path.join(LIB, 'index.html')}")

# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    if args and args[0] == "--check":
        bad = 0
        for fp in args[1:]:
            ap = os.path.abspath(fp)
            m = re.search(r"/books/([^/]+)/content/", ap)
            if not m: print(f"== {fp}: cannot tell which book (expected books/<slug>/content/<file>)"); bad += 1; continue
            setup(m.group(1))
            f = os.path.basename(ap); h = open(ap).read()
            pr = check_fragment(f, h)
            print(f"== {m.group(1)}/{f}: {'OK' if not pr else str(len(pr))+' problem(s)'}")
            for x in pr: print("   -", x)
            bad += len(pr)
        sys.exit(1 if bad else 0)
    books = all_books()
    want = args or [b["id"] for b in books]
    stats = []
    for b in books:
        if b["id"] in want: stats.append(build_book(b["id"]))
        else:
            setup(b["id"])
            frags = {p["file"] for p in PAGES if os.path.exists(frag_path(p["file"]))}
            stats.append({"book": BOOK, "chapters": len(MAN), "sections": sum(len(c["sections"]) for c in MAN), "figures": len(FIGS),
                          "concepts": len(VOCAB), "pages": [p["file"] for p in PAGES if p["kind"] in ("chapter", "section")]})
    build_library(stats)

if __name__ == "__main__":
    main()
