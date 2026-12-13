from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import re,json,csv
d=Document()
sec=d.sections[0]
sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
for name,size in [('Normal',12),('Heading 1',18),('Heading 2',15),('Heading 3',13)]:
 s=d.styles[name]
 s.font.name='Times New Roman'; s.font.size=Pt(size); s.font.color.rgb=RGBColor.from_string('111C21')
 s.font.bold=name!='Normal';s.paragraph_format.space_after=Pt(7);s.paragraph_format.space_before=Pt(9 if name!='Normal' else 0)
 s.paragraph_format.line_spacing=1.08;s.paragraph_format.widow_control=True
def label(p,t):
 r=p.add_run(t);r.font.name='Times New Roman';r.font.size=Pt(10);r.bold=True;r.font.color.rgb=RGBColor.from_string('256360')
label(sec.header.paragraphs[0],'CËAROI     /     TERRAIN AND BATHYMETRY                                      PRODUCTION STUDY')
ft=sec.footer.paragraphs[0];label(ft,'12 DECEMBER 2026        •        RESEARCH RECOMMENDATION                                       ')
n=E('w:fldSimple');n.set(qn('w:instr'),'PAGE');ft._p.append(n)
refs=[]
def inline(p,t):
 t=t.replace(chr(96),'')
 for term in re.split(r'(\[[^\]]+\]\([^)]+\)|\*\*[^*]*\*\*)',t):
  if not term:continue
  m=re.fullmatch(r'\[([^\]]+)\]\(([^)]+)\)',term)
  if m:
   title,url=m.groups();refs.append((chapter,title,url))
   if not url.startswith('http'):
    file=url.split('#')[0];assert Path(file).exists(),file
    url=Path(file).resolve().as_uri()
   h=E('w:hyperlink');h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
   r=p.add_run(title);r.underline=True;r.font.color.rgb=RGBColor.from_string('175D64')
   h.append(r._r);p._p.append(h)
  else:p.add_run(term.strip('*')).bold=term.startswith('**')
def para(t):
 p=d.add_paragraph();inline(p,t);return p
def table(rows):
 widths={2:[1.5,5],3:[1.5,2.35,2.65],5:[1.1,1.1,1.4,1.45,1.45]}[len(rows[0])]
 t=d.add_table(rows=0,cols=len(widths));t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Inches(w)
 for i,row in enumerate(rows):
  cells=t.add_row().cells
  pr=t.rows[-1]._tr.get_or_add_trPr();pr.append(E('w:cantSplit'))
  if not i:pr.append(E('w:tblHeader'))
  for cell,w,v in zip(cells,widths,row):
   cell.width=Inches(w)
   rule=E('w:shd');rule.set(qn('w:fill'),'D4E6E5' if not i else ('F0F4F3' if i%2 else 'FAF9F5'))
   cell._tc.get_or_add_tcPr().append(rule)
   p=cell.paragraphs[0]; inline(p,v)
   p.paragraph_format.space_before=Pt(4);p.paragraph_format.space_after=Pt(5)
   for r in p.runs:r.font.size=Pt(11);r.bold=not i
heading=['The production decision','Delivery sequence and measured costs','Plains and residual terrain','Canyons, islands and world sheets','Mountains and structural relief','Rivers, lakes and sediment','Coasts and the ocean floor','Integration, verification and release']
pages=json.loads(Path('pages.json').read_text()) if Path('pages.json').exists() else ['–']*8
chapter=0
p=d.add_paragraph();label(p,'DECISION REPORT     /     12 DECEMBER 2026')
d.add_heading('Cëaroi terrain and bathymetry',1)
para('**Production recommendation for Lishan–Palantine and the wider world**')
para('Begin with the P12 receiving chain, transfer the method unchanged to P14 and test one continuous coast-to-basin strip. Protect the best existing work. Fund an outside method only where a visible defect survives a controlled comparison.')
para('The latest reconciled checkpoint examined covers **1,174,341 km² of distinct dry ground**. The main uncertainty is how much complete, visually credible terrain can be delivered per hour across different terrain families.')
d.add_heading('Reading guide',2)
for i,(title,page) in enumerate(zip(heading,pages)):
 p=d.add_paragraph();p.paragraph_format.space_after=Pt(5);p.paragraph_format.tab_stops.add_tab_stop(Inches(5.95))
 label(p,f'{i+1:02}     ');p.add_run(title+'\t'+str(page))
d.add_heading('Companion files',2)
para('Use [Capacity.ods](Capacity.ods) for the build inventory and adjustable time and storage scenarios. The source register accompanies the report. External citations open the original publications or code. Project citations refer to the obligations-registry checkout.')
para('This is a proposal for review. Construction, independent verification and final acceptance are recorded separately.')
for name in ['PLAN','LOWLAND','WORLD','RELIEF','WATER','MARINE','DELIVERY']:
 lines=Path(name+'.md').read_text('utf-8-sig').splitlines()
 while lines:
  a=lines.pop(0).strip()
  if not a:continue
  if a.startswith('# '):
   chapter+=1
   p=d.add_paragraph();p.paragraph_format.page_break_before=True;p.paragraph_format.keep_with_next=True
   label(p,'CHAPTER  %02d'%chapter)
   d.add_heading(a[2:],1)
  elif a.startswith('##'):
   t=a.lstrip('# ').replace('The first purchase should be time spent joining what exists','Start by joining existing work')
   if t.startswith('Minimum production sequence'):
    d.add_page_break()
   d.add_heading(t,3 if a.startswith('###') else 2)
  elif a.startswith('|'):
   rr=[a]
   while lines and lines[0].startswith('|'):rr.append(lines.pop(0))
   rows=[[v.strip() for v in ln.strip('|').split('|')] for ln in rr if not ln.startswith('|---')]
   assert all(len(b)==len(rows[0]) for b in rows)
   if name in ('RELIEF','MARINE'):
    for b in rows[1:]:
     p=d.add_paragraph(style='Heading 3');inline(p,b[0])
     para(b[1]);para('**Check.** '+b[2])
   else:table(rows)
  else:
   para(a)
   if a.startswith('Capacity.ods opens'):
    d.add_picture('Footprint.png',width=Inches(6.43))
    note=para('The map shows work blocks on the original sheet grid. A block can contain both dry land and water. Mixed denotes windows requiring the io28 masks. Bars use actual dry areas by latitude. The map is not a shoreline or a coverage claim.')
    for run in note.runs:run.font.size=Pt(10);run.italic=True
   if a.startswith('**World scale.**'):
    d.add_picture('Rates.png',width=Inches(6.37))
    note=para('Historical km² per summed owner-hour versus the required accepted km² per active hour. The bars exclude unrecorded review and waiting. Crossing the line does not prove a feasible schedule.')
    for run in note.runs:run.font.size=Pt(10);run.italic=True
assert chapter==8
d.core_properties.title='Cëaroi terrain and bathymetry • Production study'
d.save('Terrain.docx')
with open('Citations.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Chapter','Citation','Target relative to report or online'])
 w.writerows(refs)
print(len(refs),len(set(url for no,t,url in refs if url.startswith('http'))))


