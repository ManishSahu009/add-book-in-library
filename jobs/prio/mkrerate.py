import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("out2", exist_ok=True)
for name in ("ddia", "dbi-a", "dbi-b", "ai-engineering", "hands-on-llms"):
    src = {"dbi-a": "dbi-a", "dbi-b": "dbi-b"}.get(name, name)
    topics = [l.split("\t") for l in open(f"{src}.tsv").read().splitlines() if l]
    rated = {l.split("\t")[0]: l.split("\t")[1:] for l in open(f"out/{name}.tsv").read().splitlines() if l}
    with open(f"re-{name}.tsv", "w") as f:
        for t in topics:
            f.write("\t".join(t + rated[t[0]]) + "\n")
    print(name, len(topics))
