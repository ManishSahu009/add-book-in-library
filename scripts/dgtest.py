"""usage: dgtest.py OUT.html [file#id ...]  — renders the given diagrams (or all) on one page with site CSS"""
import re,glob,os,sys,importlib.util
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec=importlib.util.spec_from_file_location('b',os.path.join(W,'scripts/build.py'));b=importlib.util.module_from_spec(spec);sv=sys.argv;sys.argv=['x'];spec.loader.exec_module(b);sys.argv=sv
want=sys.argv[2:]; parts=[]
for f in sorted(glob.glob(os.path.join(W,'books/*/content/*.html'))):
    h=open(f).read(); base=f.split('/books/')[1].replace('/content/','/')[:-5]
    for m in re.finditer(r'<figure class="diagram[^"]*"(?: id="([^"]*)")?[\s\S]*?</figure>',h):
        key=base+'#'+(m.group(1) or '')
        if want and key not in want: continue
        parts.append(f'<section class="dgwrap" data-src="{key}" style="margin:0 auto 40px;max-width:760px"><div style="font:12px monospace;color:#888">{key}</div>{m.group(0)}</section>')
open(sys.argv[1],'w').write(f'<!doctype html><html data-theme="{os.environ.get("THEME","light")}"><head><meta charset="utf-8"><style>{b.CSS}</style></head><body style="padding:20px">{b.MARKERS}<main class="doc" style="max-width:760px;margin:auto">{"".join(parts)}</main></body></html>')
print(len(parts))
