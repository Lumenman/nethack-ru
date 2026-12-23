"""Side-by-side English/Russian text of dat/data.base for proofreading:
  git show 8f0f1ee:dat/data.base > en.base
  python -X utf8 tools/dbpair.py en.base OUT.txt
Prose is joined into one line, verse lines are separated by " / "."""
import re,sys
def parse(b):
    t=b.decode('cp1251').replace('\r\n','\n').split('\n'); out=[]; keys=[]; body=[]
    for l in t:
        if l.startswith('#'): continue
        if l and not l[0].isspace():
            if body: out.append((keys,body)); keys=[];body=[]
            keys.append(l)
        else: body.append(l)
    out.append((keys,body)); return out
def show(body):
    r=[];
    for l in body:
        l=l.replace('\t',' ').rstrip()
        r.append(l.strip())
    return '\n'.join(r).strip()
en=parse(open(sys.argv[1],'rb').read()); ru=parse(open('dat/data.base','rb').read())
print(len(en),len(ru))
bad=[i for i,(a,b) in enumerate(zip(en,ru)) if a[0][0]!=b[0][0]]
print('misaligned',bad[:5])
import textwrap
def prose(s):
    ps=s.split('\n\n'); o=[]
    for p in ps:
        L=p.split('\n'); n=L[:-1]
        if n and sum(len(x) for x in n)/len(n)>50: p=' '.join(L)
        else: p=' / '.join(L)
        o.append(p)
    return '\n'.join(o)
with open(sys.argv[2],'w',encoding='utf-8') as f:
    for i,(a,b) in enumerate(zip(en,ru)):
        f.write('## %d %s\nE %s\nR %s\n'%(i,b[0][0],prose(show(a[1])),prose(show(b[1]))))
