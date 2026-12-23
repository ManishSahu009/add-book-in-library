import json,re
o=json.load(open('outline.json'))
def slug(s):
    s=s.lower().replace("’","").replace("'","")
    return re.sub(r'[^a-z0-9]+','-',s).strip('-')
chap=[];cur=None;sec=None
for i,(d,t,p) in enumerate(o):
    m=re.match(r'Chapter (\d+)\. (.*)',t)
    if d==0:
        cur=None;sec=None
        if m:
            n=int(m.group(1));cur={"n":n,"title":m.group(2),"file":f"chapter-{n:02d}.html","start":p,"sections":[]};chap.append(cur)
        continue
    if not cur: continue
    if d==1:
        if t=="Summary": cur["summary_page"]=p; sec=None; continue
        k=len(cur["sections"])+1
        short="-".join(slug(t).split('-')[:4])
        sec={"title":t,"file":f"ch{cur['n']:02d}-{k}-{short}.html","start":p,"subs":[]}
        cur["sections"].append(sec)
    elif d==2 and sec:
        sec["subs"].append({"title":t,"id":slug(t),"page":p})
# end pages
starts=[c["start"] for c in chap]+[626]
for ci,c in enumerate(chap):
    c["end"]=starts[ci+1]-1
    ss=c["sections"]
    for si,s in enumerate(ss):
        s["end"]=(ss[si+1]["start"] if si+1<len(ss) else c.get("summary_page",c["end"]))
json.dump(chap,open("manifest.json","w"),indent=1)
for c in chap:
    print(c["file"],c["title"],c["start"],c["end"])
    for s in c["sections"]: print("   ",s["file"],s["start"],s["end"],len(s["subs"]))
