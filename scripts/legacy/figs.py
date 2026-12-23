import sys, pypdf, zlib, struct, re, os, json
r = pypdf.PdfReader(sys.argv[1])
os.makedirs("figs", exist_ok=True)
def png(fn,w,h,raw,ch):
    stride=w*ch
    rows=b"".join(b"\x00"+raw[y*stride:(y+1)*stride] for y in range(h))
    def chunk(t,d): return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    open(fn,"wb").write(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,{3:2,4:6}[ch],0,0,0))+chunk(b"IDAT",zlib.compress(rows,9))+chunk(b"IEND",b""))
meta=[]
for i,pg in enumerate(r.pages):
    if i<20 or i>625: continue
    res=pg.get("/Resources")
    if not res: continue
    xo=res.get_object().get("/XObject")
    if not xo: continue
    txt=open(f"pages/{i:04d}.txt").read()
    caps=re.findall(r"Figure (\d+-\d+)\.\s*([^\n]*)",txt)
    imgs=[]
    for k,v in xo.get_object().items():
        v=v.get_object()
        if v.get("/Subtype")!="/Image" or v.get("/Filter")!="/FlateDecode" or v.get("/ColorSpace")!="/DeviceRGB": continue
        w,h=v["/Width"],v["/Height"]
        if (w,h)==(394,514) or w<300: continue
        raw=v.get_data()
        if len(raw)!=w*h*3: continue
        if "/SMask" in v:
            sm=v["/SMask"].get_object(); a=sm.get_data()
            if len(a)==w*h:
                raw=b"".join(raw[j*3:j*3+3]+a[j:j+1] for j in range(w*h)); ch=4
            else: ch=3
        else: ch=3
        imgs.append((w,h,raw,ch))
    for n,(w,h,raw,ch) in enumerate(imgs):
        if n<len(caps): fid,cap=caps[n]; name="fig-"+fid
        else: fid,cap=None,""; name=f"p{i:04d}-{n}"
        png(f"figs/{name}.png",w,h,raw,ch)
        meta.append({"file":name+".png","page":i,"fig":fid,"caption":cap.strip(),"w":w,"h":h})
json.dump(meta,open("figs.json","w"),indent=1)
print(len(meta), sum(1 for m in meta if m["fig"]))
