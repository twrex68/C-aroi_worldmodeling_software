"""Build a local Writer review copy and verify PDF readback. No terrain work."""
import sys,subprocess,re,hashlib,json
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pypdf import PdfReader
from PIL import Image
home=Path(__file__).resolve().parent
target=Path(sys.argv[1]).resolve()
target.mkdir(parents=True,exist_ok=False)
doc=Document()
sec=doc.sections[0]
sec.page_height=Inches(11);sec.page_width=Inches(8.5)
sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
for key,size in [('Normal',12),('Heading 1',16),('Heading 2',13)]:
    st=doc.styles[key]
    st.font.name='Times New Roman';st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0)
    font=st.element.get_or_add_rPr().rFonts
    for name in list(font.attrib):
        if 'theme' in name.lower():del font.attrib[name]
    fmt=st.paragraph_format;fmt.space_after=Pt(6);fmt.space_before=Pt(8 if key=='Heading 2' else 0)
    fmt.line_spacing=1.08
header=sec.header.paragraphs[0]
r=header.add_run('CËAROI      /      TERRAIN RESEARCH                                      16 DECEMBER 2026')
r.font.size=Pt(9);r.font.name='Times New Roman';r.font.color.rgb=RGBColor(75,84,89)
p=sec.footer.paragraphs[0];p.alignment=1
el=OxmlElement('w:fldSimple');el.set(qn('w:instr'),'PAGE');p._p.append(el)
pages=[]
for line in (home/'REPORT.md').read_text(encoding='utf-8-sig').splitlines():
    if not line.strip():continue
    if line.startswith('# '):
        p=doc.add_heading(line[2:],1)
        if pages:p.paragraph_format.page_break_before=True
        else:p.runs[0].font.size=Pt(18)
        pages.append([])
    elif line.startswith('## '):p=doc.add_heading(line[3:],2)
    else:p=doc.add_paragraph(line)
    pages[-1].append(p.text)
title='Cearoi-terrain-progress-2026-12-16'
doc.core_properties.title=pages[0][0];doc.core_properties.author='Cëaroi terrain project'
doc.save(target/(title+'.docx'))
def convert(a,b):
    subprocess.run(['C:/Program Files/LibreOffice/program/soffice.com','-env:UserInstallation='+(target/'office').as_uri(),'--headless','--norestore','--nofirststartwizard','--convert-to',b,'--outdir',str(target),str(target/(title+'.'+a))],check=True)
convert('docx','odt');convert('odt','pdf')
pdf=target/(title+'.pdf')
sheets=PdfReader(pdf).pages
def norm(v):return re.sub(r'[^a-z0-9]','',v.lower())
missing=[]
for n,page in enumerate(sheets):
    text=norm(page.extract_text())
    if n<len(pages):
        for s in pages[n]:
            if norm(s) not in text:missing.append((n+1,s[:40]))
print('pages',len(sheets),'unmatched',len(missing),missing[:18])
subprocess.run(['pdftoppm','-scale-to','570','-png',str(pdf),str(target/'page')],check=True)
renders=sorted(target.glob('page-*.png'))
for n in range(0,len(renders),4):
    view=Image.new('RGB',(908,1150),'#cccccc')
    for j,path in enumerate(renders[n:n+4]):
        with Image.open(path) as im:view.paste(im,(j%2*454,j//2*575))
    view.save(target/f'proof{n}.png')
if not missing and len(sheets)==len(pages):
    files=[home/'REPORT.md',home/'INDEX.md',home/'RESEARCH.md',target/(title+'.odt'),pdf]
    result={'pages':len(sheets),'paragraphs':sum(map(len,pages)),'normalized_missing':missing,'sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}}
    (home/'READBACK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
