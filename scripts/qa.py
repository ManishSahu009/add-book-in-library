import json, re, glob, os, collections
for b in sorted(d for d in os.listdir("books") if os.path.exists(f"books/{d}/figs.json")):
    figs = {x["fig"] for x in json.load(open(f"books/{b}/figs.json"))}
    where = collections.defaultdict(list); cdef = collections.defaultdict(list)
    for f in sorted(glob.glob(f"books/{b}/content/*.html")):
        t = open(f).read(); n = os.path.basename(f)
        for m in set(re.findall(r'id="fig-(\d+-\d+)"', t)) | set(re.findall(r'figures/fig-(\d+-\d+)\.', t)):
            where[m].append(n)
        for m in re.findall(r'id="(c-[\w-]+)"[^>]*data-def', t):
            cdef[m].append(n)
    miss = sorted(figs - set(where), key=lambda x: [int(i) for i in x.split('-')])
    dup = {k: v for k, v in where.items() if len(set(v)) > 1}
    cd = {k: v for k, v in cdef.items() if len(v) > 1}
    print(b, "missing figs:", miss)
    print("  dup figs:", dup)
    print("  dup concepts:", cd)
