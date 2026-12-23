import json, os, sys
from collections import Counter
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1] if len(sys.argv) > 1 else "out2"
src = {"ddia": ["ddia"], "database-internals": ["dbi-a", "dbi-b"], "ai-engineering": ["ai-engineering"], "hands-on-llms": ["hands-on-llms"]}
for slug, parts in src.items():
    keys = [l.split("\t")[0] for l in open(f"jobs/prio/{slug}.tsv").read().splitlines() if l]
    d = {}
    for p in parts:
        for l in open(f"jobs/prio/{OUT}/{p}.tsv").read().splitlines():
            if not l: continue
            k, pr, why = l.split("\t")
            assert pr in ("high", "medium", "low"), l
            d[k] = {"p": pr, "why": why.strip()}
    miss = [k for k in keys if k not in d]
    assert not miss, (slug, miss[:3])
    json.dump({k: d[k] for k in keys}, open(f"books/{slug}/priority.json", "w"), indent=0, ensure_ascii=False)
    print(slug, len(d), dict(Counter(v["p"] for v in d.values())))
