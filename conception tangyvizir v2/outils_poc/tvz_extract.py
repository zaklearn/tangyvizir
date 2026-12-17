"""Extracteur déterministe des gabarits TangyVizir v1.0 (preuve de concept)."""
import re, sys, json
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
KEY = re.compile(r'\[([a-z_]+(?::[A-Za-z0-9_.\-]+)?)\]')
def cells(row):
    seen=[];out=[]
    for c in row.cells:
        if c._tc in seen: continue
        seen.append(c._tc); out.append(c)
    return out
def keys_of(text): return KEY.findall(text)
def extract(path):
    d=Document(path); body=d.element.body
    res={'template':None,'lang':None,'sections':{},'tasks':[]}
    ctx=None; pending=None   # pending = clé de légende ([items], [practice]…)
    for ch in body.iterchildren():
        tag=ch.tag.split('}')[1]
        if tag=='p':
            ks=keys_of(Paragraph(ch,d).text)
            for k in ks:
                if k.startswith('template:'): res['template']=k[9:]
                elif k.startswith('lang:'): res['lang']=k[5:]
                elif k.startswith('section:'):
                    ctx={'kind':'section','key':k[8:],'params':{},'tables':{}}; res['sections'][k[8:]]=ctx
                elif k.startswith('task:'):
                    ctx={'kind':'task','type':k[5:],'params':{},'tables':{}}; res['tasks'].append(ctx)
                elif k.startswith('id:') and ctx: ctx['id']=k[3:]
                elif ':' not in k: pending=k
        elif tag=='tbl' and ctx is not None:
            t=Table(ch,d); rows=[cells(r) for r in t.rows]
            first=[keys_of(c.text) for c in rows[0]]
            if all(len(rw)==2 for rw in rows) and keys_of(rows[0][0].text) and not keys_of(rows[0][1].text):
                for rw in rows:                      # tableau de paramètres
                    k=keys_of(rw[0].text)[-1]; ctx['params'][k]='\n'.join(p.text for p in rw[1].paragraphs).strip()
            elif all(first):                         # tableau liste à en-tête clé
                cols=[f[-1] for f in first]
                data=[{c:x.text.strip() for c,x in zip(cols,rw)} for rw in rows[1:]]
                ctx['tables'][pending]=[r for r in data if any(r.values())]
            else:                                    # grille / cellule libre
                vals=[[x.text.strip() for x in rw] for rw in rows]
                ctx['tables'][pending]={'shape':[len(vals),max(map(len,vals))],
                    'items':[v for rw in vals for v in rw if v]}
            pending=None
    return res
if __name__=='__main__':
    print(json.dumps(extract(sys.argv[1]),ensure_ascii=False,indent=1))
