from pathlib import Path
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'ChatGPT/physical_model/terrain-audit-2026-11-30'
SOURCE = BASE / 'CEAROI_PHYS_LOG_audit-checkpoint_v1.md'
OUT = ROOT / '.tmp-audit-document/checkpoint.docx'
OUT.parent.mkdir(parents=True, exist_ok=True)
doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Inches(8.5), Inches(11)
section.left_margin = section.right_margin = Inches(.8)
section.top_margin = section.bottom_margin = Inches(.7)
for name, size in [('Normal', 11), ('Title', 21), ('Heading 1', 16), ('Heading 2', 12)]:
    style = doc.styles[name]
    style.font.name = 'Arial'
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.underline = False
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.08
    style.paragraph_format.widow_control = True
    if name != 'Normal':
        style.font.bold = name != 'Title'
        style.paragraph_format.space_before = Pt(11 if name != 'Title' else 0)
        style.paragraph_format.keep_with_next = True
for borders in list(doc.styles.element.xpath('.//w:pBdr')):
    borders.getparent().remove(borders)

token = re.compile(r'\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`')

def plain(value):
    value = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', value)
    return value.replace('**', '').replace('`', '')

def add_inline(p, value):
    pos = 0
    for match in token.finditer(value):
        p.add_run(value[pos:match.start()])
        if match.group(1) is not None:
            label, target = plain(match.group(1)), match.group(2)
            if not target.startswith(('http:', 'https:')):
                target = (BASE / target).resolve().as_uri()
            hyperlink = OxmlElement('w:hyperlink')
            hyperlink.set(qn('r:id'), p.part.relate_to(target, RT.HYPERLINK, is_external=True))
            run = OxmlElement('w:r')
            props = OxmlElement('w:rPr')
            color = OxmlElement('w:color'); color.set(qn('w:val'), '174B75')
            under = OxmlElement('w:u'); under.set(qn('w:val'), 'single')
            props.extend([color, under]); run.append(props)
            text = OxmlElement('w:t'); text.text = label; run.append(text)
            hyperlink.append(run); p._p.append(hyperlink)
        elif match.group(3) is not None:
            p.add_run(match.group(3)).bold = True
        else:
            run = p.add_run(match.group(4)); run.font.name = 'Consolas'; run.font.size = Pt(9)
        pos = match.end()
    p.add_run(value[pos:])

def paragraph(value, lead=None):
    p = doc.add_paragraph()
    if lead:
        p.add_run(lead + ' ').bold = True
    add_inline(p, value)
    return p

method_heads = ['Early global terrain', 'Uplift and mountain pipeline',
 'Rift glacial island and polar recipes', 'Plains construction',
 'District joins and attempts', 'Coastal joins and marine contacts',
 'Approved F3 construction', 'F75 and r6 bounded successes', 'Raised LP terrain',
 'Three family reconstruction', 'Process experiments', 'Lake and cargo waterway fields']
suggest_heads = ['Separate readiness claims', 'Bound investigations by the decision',
 'Evaluate existing complete components', 'Require evidence for model claims']
table_no = -1
row_no = 0
source_fragments = []
source_text = SOURCE.read_text(encoding='utf-8').replace(
    'The application column is an explicit inference to be reviewed',
    'Each proposed application is an explicit inference for review')
for line in source_text.splitlines():
    if not line.strip():
        continue
    if line.startswith('|'):
        cells = [x.strip() for x in line.strip().strip('|').split('|')]
        if all(re.fullmatch(r'[-:]+', x) for x in cells):
            continue
        if cells[0] in ['Method, source and period', 'Finding', 'Domain', 'Suggestion', 'Gap']:
            table_no += 1; row_no = 0; continue
        source_fragments.extend(plain(x) for x in cells)
        if table_no == 0:
            head = method_heads[row_no]
            doc.add_heading(head, level=2)
            paragraph(cells[0], 'Sources and period.')
            paragraph(cells[1], 'What was built.')
            paragraph(cells[2], 'Result and limit.')
        elif table_no == 1:
            doc.add_heading(re.sub(r'[^\w\s]', ' ', plain(cells[0])), level=2)
            paragraph(cells[1], 'Evidence.')
            paragraph(cells[2], 'Assessment and limit.')
        elif table_no == 2:
            doc.add_heading(re.sub(r'[^\w\s]', ' ', plain(cells[0])), level=2)
            paragraph(cells[1], 'Coverage.')
            paragraph(cells[2], 'Limit.')
        elif table_no == 3:
            doc.add_heading(suggest_heads[row_no], level=2)
            paragraph(cells[0])
            paragraph(cells[1], 'External basis.')
            paragraph(cells[2], 'Application and limit.')
        else:
            doc.add_heading(re.sub(r'[^\w\s]', ' ', plain(cells[0])), level=2)
            paragraph(cells[1])
        row_no += 1
    elif line.startswith('# '):
        doc.add_paragraph('Terrain audit inventory and bibliography checkpoint', 'Title')
    elif line.startswith('## '):
        title = re.sub(r'[^\w\s]', '', line[3:])
        doc.add_heading(title, level=1)
    elif line.startswith('### '):
        doc.add_heading(re.sub(r'[^\w\s]', '', line[4:]), level=2)
    else:
        source_fragments.append(plain(line))
        paragraph(line)

footer = section.footer.paragraphs[0]
footer.alignment = 2
footer.add_run('Page ').font.size = Pt(9)
field = OxmlElement('w:fldSimple'); field.set(qn('w:instr'), 'PAGE')
run = OxmlElement('w:r'); text = OxmlElement('w:t'); text.text = '1'; run.append(text)
field.append(run); footer._p.append(field)
doc.core_properties.title = 'Terrain audit inventory and bibliography checkpoint'
doc.core_properties.subject = 'Methods failures approved successes bibliography and unresolved gaps'
doc.core_properties.author = 'Codex'
doc.save(OUT)
all_text = ' '.join(''.join(t.text or '' for t in p.iter(qn('w:t')))
                    for p in doc.element.iter(qn('w:p')))
normalized = re.sub(r'[^\w]', '', all_text.casefold())
for fragment in source_fragments:
    assert re.sub(r'[^\w]', '', fragment.casefold()) in normalized, fragment[:120]
assert not doc.tables
assert chr(0x2014) not in all_text
print(f'Created {OUT}; all {len(source_fragments)} normalized source fragments preserved; no tables')
