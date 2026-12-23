#!/usr/bin/env python3
"""Assemble the static site from content fragments.

usage:
  python3 build.py            # full build into ../../ddia-site
  python3 build.py --check F  # validate one or more fragments (no output written)
"""
import json, re, os, sys, html, glob
from html.parser import HTMLParser

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # _work
SITE = os.path.join(os.path.dirname(W), "ddia-site")
CONTENT = os.path.join(W, "content")
MAN = json.load(open(os.path.join(W, "manifest.json")))
FIGS = {m["fig"]: m for m in json.load(open(os.path.join(W, "figs.json")))}

# ---------------------------------------------------------------- vocabulary
VOCAB = {}
for line in open(os.path.join(W, "concepts.txt")):
    if line.startswith("#") or "|" not in line: continue
    k, owner, label = [x.strip() for x in line.split("|", 2)]
    VOCAB[k] = {"owner": owner, "label": label}

# ---------------------------------------------------------------- page list
PAGES = []   # ordered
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
SECPREFIX = {}  # "ch04-1" -> file
for c in MAN:
    for s in c["sections"]:
        SECPREFIX["-".join(s["file"].split("-")[:2])] = s["file"]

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

def glossary_ids():
    p = frag_path("glossary.html")
    if not os.path.exists(p): return set()
    return set(re.findall(r'id="g-([a-z0-9-]+)"', open(p).read()))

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
JS = open(os.path.join(W, "src", "runtime.js")).read()
PREPAINT = ("(function(){try{var p=JSON.parse(localStorage.getItem('ddia:prefs')||'{}'),r=document.documentElement;"
            "r.setAttribute('data-theme',p.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));"
            "if(p.accent)r.setAttribute('data-accent',p.accent);if(p.font)r.setAttribute('data-font',p.font);"
            "if(p.width)r.setAttribute('data-width',p.width);if(p.fs)r.style.setProperty('--fs',p.fs+'px')}catch(e){}})();")
MARKERS = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>' +
    "".join(f'<marker id="arw{s}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="var({v})"/></marker>'
            for s, v in [("", "--muted"), ("1", "--c1"), ("2", "--c2"), ("3", "--c3"), ("4", "--c4"), ("5", "--c5"), ("6", "--c6")]) +
    '</defs></svg>')

def page_html(p, body, nav_js, search_js, body_class=""):
    title = p["label"] if p["kind"] != "home" else "Designing Data-Intensive Applications — Interactive Learning Edition"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · DDIA Learning Edition</title>
<meta name="description" content="{html.escape(p['label'])} — an illustrated study guide to Designing Data-Intensive Applications (2nd ed.)">
<script>{PREPAINT}</script>
<style>{CSS}</style>
</head>
<body class="{body_class}">
{MARKERS}
<main id="content"><article class="doc">
{body}
</article></main>
<script>{nav_js}</script>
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
        if not os.path.exists(os.path.join(SITE, src)): probs.append(f"image not found: {src}")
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

PARTS = [(1, "Part I · Foundations of Data Systems"), (6, "Part II · Distributed Data"), (11, "Part III · Derived Data")]

def build_home(existing):
    nsec = sum(len(c["sections"]) for c in MAN)
    nsub = sum(len(s["subs"]) for c in MAN for s in c["sections"])
    h = f"""<section class="hero">
<div class="eyebrow">Interactive learning edition · 2nd edition</div>
<h1>Designing Data-Intensive Applications</h1>
<p>The big ideas behind reliable, scalable and maintainable systems — rewritten as an illustrated, interlinked study guide. Every chapter of Martin Kleppmann &amp; Chris Riccomini’s book, explained step by step with diagrams, practical examples, and quick-revision notes.</p>
<div class="hero-actions"><a class="btn primary" href="chapter-01.html">Start with Chapter 1 →</a><button class="btn" type="button" onclick="DDIA_search()">Search the book <kbd>/</kbd></button><a class="btn" href="revision.html">Quick revision</a><a class="btn" href="glossary.html">Glossary</a></div>
<div class="stats"><div><b>{len(MAN)}</b><span>chapters</span></div><div><b>{nsec}</b><span>section pages</span></div><div><b>{nsub}</b><span>sub-topics</span></div><div><b>{len(VOCAB)}</b><span>linked concepts</span></div><div><b>{len(FIGS)}</b><span>book figures</span></div></div>
</section>
<div class="continue" id="continue"><span>Continue where you left off:</span><a href="chapter-01.html">Chapter 1</a></div>
<div class="card" style="margin-bottom:10px"><b style="font-family:var(--font-sans)">Your progress</b><div class="meter" id="overall-progress"><i></i></div><small id="progress-label" style="color:var(--muted);font-family:var(--font-sans)"></small></div>
"""
    for c in MAN:
        for start, title in PARTS:
            if c["n"] == start: h += f'<div class="part-title">{title}</div><div class="chapter-list">'
        chips = "".join(f'<a href="{s["file"]}">{html.escape(s["title"])}</a>' for s in c["sections"])
        h += f"""<div class="ch-card"><div class="ch-badge">{c['n']}</div><div><h3><a href="{c['file']}">{html.escape(c['title'])}</a></h3><p>{html.escape(chap_lead(c['n']))}</p><div class="ch-topics">{chips}</div></div></div>"""
        if c["n"] in (5, 10, 14): h += "</div>"
    h += """<div class="part-title">How to use this site</div>
<div class="compare">
<div class="c1"><h4>Navigate</h4><p>Sidebar for chapters, the right-hand outline for the current page, breadcrumbs on top, and previous/next at the bottom of each page.</p></div>
<div class="c4"><h4>Follow concepts</h4><p><a data-ref="b-tree">Dotted links</a> jump to the page that explains a concept (hover for a preview). A “Back to” pill returns you to exactly where you were.</p></div>
<div class="c2"><h4>Search</h4><p>Press <kbd>/</kbd> or <kbd>⌘K</kbd> to search topics, concepts, glossary terms and figures. Use full-text search to find any phrase.</p></div>
<div class="c3"><h4>Personalise</h4><p>Use the sliders icon for light/sepia/dark mode, accent colour, typeface, font size and reading width. Settings are saved locally.</p></div>
</div>
<p style="font-family:var(--font-sans);font-size:14px;color:var(--muted)"><span class="fig-tag book">From the book</span> marks figures and examples taken from the book. <span class="fig-tag new">New diagram</span> and amber “Illustrative example” tags mark additions made for this guide.</p>"""
    return h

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
    for h in frags.values(): figs_used |= set(re.findall(r'assets/figures/(fig-\d+-\d+)\.png', h))
    concepts_ok = sum(1 for k in VOCAB if k in reg)
    rep = "".join(f"<li>{html.escape(r)}</li>" for r in report) or "<li>None — all checks passed.</li>"
    h = f"""<h1>Coverage Checklist &amp; Build Report</h1>
<p class="lead">A generated audit of this site against the original book’s table of contents. It is rebuilt every time the site is built, so it reflects what is actually here.</p>
<div class="compare"><div class="c2"><h4>{ok} / {tot}</h4><p>book chapters, sections and subsections mapped to a page or anchor</p></div>
<div class="c4"><h4>{concepts_ok} / {len(VOCAB)}</h4><p>cross-referenced concepts with a dedicated explanation anchor</p></div>
<div class="c1"><h4>{len(figs_used)} / {len(FIGS)}</h4><p>original book figures reused (with annotations)</p></div></div>
<h2 id="notes">Build notes and incomplete items</h2><ul>{rep}</ul>
<p>Not reproduced: the book’s per-chapter bibliographic reference lists, its index (replaced by search and the glossary), the preface’s publisher boilerplate, and the cover/colophon.</p>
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
        ch = p["chapter"]; chap = MAN[ch-1]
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
            if href.startswith(("http:", "https:", "mailto:")): continue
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

# ---------------------------------------------------------------- main
def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--check":
        bad = 0
        for fp in sys.argv[2:]:
            f = os.path.basename(fp); h = open(fp).read()
            pr = check_fragment(f, h)
            print(f"== {f}: {'OK' if not pr else str(len(pr))+' problem(s)'}")
            for x in pr: print("   -", x)
            bad += len(pr)
        sys.exit(1 if bad else 0)

    frags = {}
    for p in PAGES:
        fp = frag_path(p["file"])
        if os.path.exists(fp): frags[p["file"]] = open(fp).read()
    reg = collect_concepts(frags)
    gl = glossary_ids()
    report = []
    for p in PAGES:
        if p["kind"] in ("chapter", "section") and p["file"] not in frags:
            report.append(f"MISSING page content: {p['file']} ({p['label']})")
    for k, v in VOCAB.items():
        if k not in reg: report.append(f"concept '{k}' ({v['label']}) has no anchor; links fall back to glossary or plain text")
    for f, h in frags.items():
        for x in check_fragment(f, h, reg, gl):
            if "must define concept" in x or "data-ref" in x: continue
            report.append(f"{f}: {x}")

    # nav data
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
        if p["kind"] in ("chapter", "section"):
            words = len(text_of(body).split())
            a, b = p["pdf"]
            eyebrow = f'<div class="eyebrow">Chapter {p["chapter"]}' + (f' · Section {p["label"].split(" ")[0]}' if p["kind"] == "section" else " · Overview") + '</div>'
            meta = (f'<div class="page-meta"><span class="chip"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>{max(1, round(words/230))} min read</span>'
                    f'<span class="chip"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/></svg>Book pp. {a+1}–{b+1} (PDF)</span>'
                    + (f'<span class="chip"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 3 8l9 5 9-5z"/><path d="m3 13 9 5 9-5"/></svg>{len(p["subs"])} sub-topics</span>' if p["subs"] else "") + '</div>')
            body = re.sub(r"(<h1\b)", eyebrow + r"\1", body, count=1)
            body = re.sub(r'(</p>)', r"\1" + meta, body, count=1) if '<p class="lead"' in body else body
        def dims(m):
            tag = m.group(0); f = re.search(r'fig-(\d+-\d+)\.png', tag)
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
    # rewrite coverage with link results
    if probs:
        report += probs
        emit(BYFILE["coverage.html"], build_coverage(frags, reg, report))
    print(f"pages: {len(glob.glob(os.path.join(SITE,'*.html')))}  concepts: {len(reg)}/{len(VOCAB)}  glossary: {len(gl)}  search entries: {len(full)}")
    print(f"report items: {len(report)}  link problems: {len(probs)}")
    for r in report[:80]: print("  -", r)

if __name__ == "__main__":
    main()
