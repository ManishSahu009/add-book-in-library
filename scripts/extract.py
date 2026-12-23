import sys, json, pypdf
r = pypdf.PdfReader(sys.argv[1])
print("pages", len(r.pages))
out=[]
def walk(items, depth):
    for it in items:
        if isinstance(it, list): walk(it, depth+1)
        else:
            try: p = r.get_destination_page_number(it)
            except Exception: p=-1
            out.append((depth, it.title, p))
walk(r.outline, 0)
json.dump(out, open("outline.json","w"), indent=0)
import os
os.makedirs("pages", exist_ok=True)
for i,pg in enumerate(r.pages):
    open(f"pages/{i:04d}.txt","w").write(pg.extract_text() or "")
