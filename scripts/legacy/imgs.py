import sys, pypdf, os
r = pypdf.PdfReader(sys.argv[1])
os.makedirs("imgs", exist_ok=True)
n=0
for i,pg in enumerate(r.pages):
    try:
        for im in pg.images:
            n+=1
            fn=f"imgs/p{i:04d}_{im.name}"
            open(fn,"wb").write(im.data)
    except Exception as e: print(i,e)
print("images",n)
