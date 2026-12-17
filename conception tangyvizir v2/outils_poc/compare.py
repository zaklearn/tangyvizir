import sys,re,html
from docx import Document
from lxml import etree, html as lh
def grid(path):
    d=Document(path); t=d.tables[0]; rows=[]
    for r in t.rows[1:]:
        seen=[];cs=[]
        for c in r.cells:
            if c._tc in seen: continue
            seen.append(c._tc); cs.append(c.text.strip())
        rows.append(cs)
    out={}; sec=None; order=[]
    for cs in rows:
        if cs[0]: sec=cs[0]
        code=cs[1] if len(cs)>1 else ''
        if not code: continue
        opts=[x for x in cs[3:] if x]
        out[code]=dict(sec=sec,label=cs[2],opts=opts); order.append(code)
    return out,order
def form(path):
    doc=lh.fromstring(open(path,encoding='utf-8').read())
    res={};order=[];secs=[]
    for it in doc.iter('tangy-form-item'):
        secs.append(it.get('title'))
        for el in it.iter():
            n=el.get('name')
            if n and el.tag.startswith('tangy-'):
                res[n]=dict(tag=el.tag,type=el.get('type'),label=el.get('label') or '',opts=[o.text or '' for o in el.findall('option')],sec=it.get('title'))
                order.append(n)
    return res,order,secs
g,go=grid(sys.argv[1]); f,fo,secs=form(sys.argv[2])
print(f"grille: {len(go)} codes | sortie: {len(fo)} champs, {len(secs)} sections")
gl={k.lower():k for k in go}
miss=[c for c in go if c not in f and c.lower() not in {x.lower() for x in f}]
extra=[c for c in fo if c.lower() not in gl]
print("absents de la sortie:",miss[:20]); print("en trop:",extra[:20])
trunc=lab=opt=0; ex=[]
for c in fo:
    k=gl.get(c.lower()); 
    if not k: continue
    G=g[k];F=f[c]
    if F['label']!=G['label']:
        if G['label'].startswith(F['label']) and len(F['label'])<len(G['label']): trunc+=1
        else: lab+=1; ex.append(('label',c,G['label'][:60],F['label'][:60]))
    if F['opts']!=G['opts'] and F['opts']:
        opt+=1; ex.append(('opts',c,G['opts'],F['opts']))
print(f"libellés tronqués: {trunc} | libellés différents: {lab} | options différentes: {opt}")
mx=max((len(f[c]['label']) for c in fo),default=0); print("longueur max libellé sortie:",mx)
for e in ex[:8]: print("  ",e)
types={}
for c in fo:
    k=gl.get(c.lower())
    if k: types.setdefault((f[c]['tag'],f[c]['type']),[]).append(c)
print({k:len(v) for k,v in types.items()})
