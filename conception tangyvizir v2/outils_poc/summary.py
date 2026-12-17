import sys,zipfile,re
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
for path in sys.argv[1:]:
    d=Document(path); body=d.element.body
    np=0; tabs=[]; heads=[]
    for ch in body.iterchildren():
        t=ch.tag.split('}')[1]
        if t=='p':
            p=Paragraph(ch,d); 
            if p.text.strip():
                np+=1
                if len(heads)<4: heads.append(p.text.strip()[:70])
        elif t=='tbl':
            tb=Table(ch,d); rows=len(tb.rows)
            cols=max(len({c._tc for c in r.cells}) for r in tb.rows) if rows else 0
            tabs.append(f"{rows}x{cols}")
    x=zipfile.ZipFile(path).read('word/document.xml').decode()
    media=len([n for n in zipfile.ZipFile(path).namelist() if 'media/' in n])
    print(f"## {path.split('/')[-1]}\n  paras={np} tables={len(tabs)} [{', '.join(tabs[:12])}{'…' if len(tabs)>12 else ''}] media={media} rtl={x.count('<w:rtl')} chars={len(re.sub(r'<[^>]+>','',x))}\n  début: {heads}")
