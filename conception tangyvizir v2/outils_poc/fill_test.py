# Simule le remplissage par l'équipe : données réelles du test arabe 2025
import sys
from docx import Document
src=Document('/home/claude/corpus/in/Test_Arabe_TUN_EGRA_2025_281125_Tangerine.docx')
syl=[[c.text.strip() for c in r.cells] for r in src.tables[3].rows]
d=Document(sys.argv[1]); T=d.tables
def find_table_after(key):
    body=d.element.body; nxt=False
    for ch in body.iterchildren():
        if ch.tag.endswith('}p') and f'[{key}]' in ''.join(t.text or '' for t in ch.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')): nxt=True
        elif ch.tag.endswith('}tbl') and nxt:
            from docx.table import Table; return Table(ch,d)
# identification : pub_priv
idt=find_table_after('section:identification')
for t in d.tables:
    if '[condition]' in t.rows[0].cells[-1].text:
        r=t.rows[1].cells; r[0].text='pub_priv'; r[1].text='هل أن هذه المدرسة؟'; r[2].text='خيار واحد'; r[3].text='1 = عموميّة\n2 = خاصّة'; break
# T04 : grille des syllabes (10e tableau-grille 10x10 après [id:T04])
body=d.element.body; seen=False; grids=0
from docx.table import Table
for ch in body.iterchildren():
    if ch.tag.endswith('}p') and '[id:T04]' in ''.join(t.text or '' for t in ch.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')): seen=True
    if seen and ch.tag.endswith('}tbl'):
        t=Table(ch,d)
        if len(t.rows)==10 and len(t.rows[0].cells)==10:
            for i,r in enumerate(t.rows):
                for j,c in enumerate(r.cells): c.text=syl[i][j]
            break
d.save(sys.argv[2])
