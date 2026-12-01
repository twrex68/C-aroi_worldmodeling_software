"""Format the author's ODT review through a disposable DOCX intermediate."""
from pathlib import Path
import argparse
import json
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    text=a.source.read_text(encoding='utf-8')
    doc=Document();sec=doc.sections[0]
    sec.top_margin=sec.bottom_margin=Inches(.7);sec.left_margin=sec.right_margin=Inches(.8)
    normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(10)
    normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.04
    for style in ('Title','Heading 1','Heading 2'):
        doc.styles[style].font.name='Arial';doc.styles[style].font.color.rgb=RGBColor(0,0,0)
    footer=sec.footer.paragraphs[0];footer.alignment=2
    footer.add_run('LP terrain | 1 December 2026 | ')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    for page_no,page in enumerate(text.split('\f')):
        if page_no:doc.add_page_break()
        paragraphs=page.strip().split('\n\n')
        for i,paragraph in enumerate(paragraphs):
            value=' '.join(paragraph.splitlines())
            style='Normal'
            if page_no==0 and i==0:style='Title'
            elif i==0 or (page_no==0 and i==1):style='Heading 1'
            para=doc.add_paragraph(value,style)
            if value.startswith('http'):
                para.runs[0].font.size=Pt(9)
    output=a.out/'architecture.docx';doc.save(output)
    (a.out/'DOCUMENT.json').write_text(json.dumps(dict(source=str(a.source),docx=str(output),planned_pages=7),indent=2))
    print(output)


if __name__=='__main__':main()
