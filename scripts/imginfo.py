import sys, pypdf
from collections import Counter
r = pypdf.PdfReader(sys.argv[1])
c=Counter(); pages=set()
for i,pg in enumerate(r.pages):
    res=pg.get("/Resources")
    if not res: continue
    res=res.get_object()
    xo=res.get("/XObject")
    if not xo: continue
    xo=xo.get_object()
    for k,v in xo.items():
        v=v.get_object()
        if v.get("/Subtype")=="/Image":
            c[(str(v.get("/Filter")),str(v.get("/ColorSpace"))[:30],v.get("/BitsPerComponent"))]+=1; pages.add(i)
        elif v.get("/Subtype")=="/Form": c["form"]+=1
print(c.most_common(10)); print(len(pages), sorted(pages)[:30])
