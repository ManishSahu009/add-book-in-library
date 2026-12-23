import sys, pypdf, zlib, struct, re, os, json
r = pypdf.PdfReader(sys.argv[1])
man=json.load(open("manifest.json"))
def chap_of(p):
    for c in man:
        if c["start"]<=p<=c["end"]: return c["n"]
def png(fn,w,h,raw,ch):
    stride=w*ch
    rows=b"".join(b"\x00"+raw[y*stride:(y+1)*stride] for y in range(h))
    def chunk(t,d): return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    open(fn,"wb").write(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,{3:2,4:6}[ch],0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b""))
caps={}
for i in range(len(r.pages)):
    for m in re.finditer(r"^Figure (\d+)-(\d+)\. ?(.*)$",open(f"pages/{i:04d}.txt").read(),re.M):
        caps.setdefault((int(m.group(1)),int(m.group(2))),(i,m.group(3).strip()))
imgs=[]
for i,pg in enumerate(r.pages):
    if i<24 or i>625: continue
    res=pg.get("/Resources")
    if not res: continue
    xo=res.get_object().get("/XObject")
    if not xo: continue
    for k,v in xo.get_object().items():
        v=v.get_object()
        if v.get("/Subtype")!="/Image" or v.get("/Filter")!="/FlateDecode" or v.get("/ColorSpace")!="/DeviceRGB": continue
        w,h=v["/Width"],v["/Height"]
        if (w,h)==(394,514) or w<300: continue
        imgs.append((i,k,v))
from collections import defaultdict
byc=defaultdict(list)
for t in imgs: byc[chap_of(t[0])].append(t)
os.makedirs("figs2",exist_ok=True); meta=[]
for c,lst in sorted(byc.items()):
    nums=sorted(n for (cc,n) in caps if cc==c)
    print("ch",c,"images",len(lst),"captions",len(nums), "pages",[t[0] for t in lst] if len(lst)!=len(nums) else "")
    for (i,k,v),n in zip(lst,nums):
        w,h=v["/Width"],v["/Height"];raw=v.get_data();ch=3
        if "/SMask" in v:
            a=v["/SMask"].get_object().get_data()
            if len(a)==w*h: raw=b"".join(raw[j*3:j*3+3]+a[j:j+1] for j in range(w*h)); ch=4
        name=f"fig-{c}-{n}"
        png(f"figs2/{name}.png",w,h,raw,ch)
        meta.append({"file":name+".png","page":i,"fig":f"{c}-{n}","caption":caps[(c,n)][1],"cap_page":caps[(c,n)][0],"w":w,"h":h})
json.dump(meta,open("figs2.json","w"),indent=1)
