import sys
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
def blocks(doc):
    body=doc.element.body
    for ch in body.iterchildren():
        t=ch.tag.split('}')[1]
        if t=='p': yield Paragraph(ch,doc)
        elif t=='tbl': yield Table(ch,doc)
d=Document(sys.argv[1]); lim=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
i=0; np=nt=0
for b in blocks(d):
    i+=1
    if isinstance(b,Paragraph):
        tx=b.text.strip()
        if not tx: continue
        np+=1
        bold=any(r.bold for r in b.runs if r.text.strip())
        print(f"B{i} P[{b.style.name}{',B' if bold else ''}] {tx[:160]}")
    else:
        nt+=1
        rows=[]
        for r in b.rows:
            seen=[];cells=[]
            for c in r.cells:
                if c._tc in seen: continue
                seen.append(c._tc); cells.append(c.text.strip().replace('\n',' / '))
            rows.append(cells)
        ncol=max(len(r) for r in rows)
        print(f"B{i} T {len(rows)}x{ncol}")
        for r in rows[:lim]: print("    | "+" | ".join(x[:40] for x in r))
        if len(rows)>lim: print(f"    ... (+{len(rows)-lim} rows)")
print(f"== {np} paragraphes, {nt} tables")
