#!/usr/bin/env python3
"""Write jobs/prio/<slug>.tsv: key, chapter, section, topic title, tldr — every h2 topic on section pages."""
import re, json, glob, os, html, sys
def clean(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
def topics(slug):
    man = json.load(open(f"books/{slug}/manifest.json")); out = []
    for c in man:
        for s in c["sections"]:
            fp = f"books/{slug}/content/{s['file']}"
            if not os.path.exists(fp): continue
            for seg in re.split(r"(?=<h2\b)", open(fp).read())[1:]:
                if 'class="revision"' in seg[:200]: continue
                m = re.match(r'<h2[^>]*id="([^"]+)"[^>]*>(.*?)</h2>', seg, re.S)
                if not m: continue
                t = re.search(r'<div class="tldr">(.*?)</div>', seg, re.S)
                out.append([f"{s['file']}#{m.group(1)}", f"Ch{c['n']} {c['title']}", s["title"], clean(m.group(2)), clean(t.group(1))[:220] if t else ""])
    return out
if __name__ == "__main__":
    for slug in (sys.argv[1:] or [os.path.basename(d) for d in sorted(glob.glob("books/*")) if os.path.isdir(d)]):
        rows = topics(slug)
        open(f"jobs/prio/{slug}.tsv", "w").write("\n".join("\t".join(r) for r in rows) + "\n")
        print(slug, len(rows))
