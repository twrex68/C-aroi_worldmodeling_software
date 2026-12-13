"""Document QA only; imports document builders, never terrain/model code."""
import argparse
import hashlib
import importlib.util
import json
import re
import unicodedata
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def normal(text):
    value = unicodedata.normalize('NFKC', text).replace('\u00ad', '')
    return re.sub(r'\s+', '', value).replace('–', '-').replace('—', '-').replace('’', "'")


def identity(path):
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def main(out):
    here = Path(__file__).resolve().parent
    current = module(here / 'CEAROI_PHYS_LOG_full-architecture-document_v2.py', 'current_plan')
    previous = module(here / 'CEAROI_PHYS_LOG_full-architecture-document_v1.py', 'previous_plan')
    old = dict(previous.PAGES)
    new = dict(current.PAGES)
    protected = ['Goals and the first full LP benchmark',
                 'Remaining LP classes and marine contacts',
                 'Definition of LP completion',
                 'Delivery preservation and transfer beyond LP']
    for title in protected:
        assert old[title] == new[title], title
    water = 'Water storage sediment and fixed controls'
    assert old[water][1:] == new[water][1:]
    assert previous.SOURCES == current.SOURCES
    odt = out / 'architecture_revised.odt'
    with ZipFile(odt) as package:
        assert package.testzip() is None
        assert package.read('mimetype') == b'application/vnd.oasis.opendocument.text'
        for name in package.namelist():
            if name.endswith('.xml'):
                ElementTree.fromstring(package.read(name))
    pdf = out / 'qa/architecture_revised.pdf'
    reader = PdfReader(pdf)
    assert len(reader.pages) == len(current.PAGES) == 28
    page_text = [normal(p.extract_text()) for p in reader.pages]
    all_text = ''.join(page_text)
    strings = 0
    for index, (title, items) in enumerate(current.PAGES):
        assert normal(f'{index+1} {title}') in page_text[index], title
        values = []
        for kind, value in items:
            if kind in ('p', 'note'):
                values.append(value)
            elif kind == 'table':
                headers, rows = value
                values.extend(headers)
                values.extend(cell for row in rows for cell in row)
            elif kind in ('refs', 'localrefs'):
                values.extend(part for row in value for part in row if not part.startswith('http'))
        for value in values:
            assert normal(value) in all_text, value[:100]
            strings += 1
    links = set()
    for page in reader.pages:
        for annotation in page.get('/Annots', []):
            action = annotation.get_object().get('/A', {})
            if action.get('/URI'):
                links.add(str(action['/URI']))
    assert {s[4] for s in current.SOURCES} <= links
    pages = sorted((out / 'qa').glob('page-*.png'), key=lambda p: int(p.stem.split('-')[-1]))
    assert len(pages) == 28
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 18)
    for group in range(7):
        sheet = Image.new('RGB', (1664, 2176), '#D7DBDE')
        draw = ImageDraw.Draw(sheet)
        for index, path in enumerate(pages[group*4:group*4+4]):
            x, y = index % 2 * 832 + 8, index // 2 * 1088 + 28
            sheet.paste(Image.open(path).convert('RGB'), (x, y))
            draw.text((x, y-23), path.stem, font=font, fill='black')
        sheet.save(out / f'contact-{group+1}.png')
    record = dict(status='PASS', date='2026-12-02', pages=28,
                  scope='Document package, text, page-heading and preserved-control comparisons only; no terrain/numerical tests.',
                  expected_text_strings_checked=strings, external_sources=20,
                  protected_sections_unchanged=protected,
                  water_rulings_and_cargo_paragraphs_unchanged=True,
                  bibliography_unchanged=True, source_links_present=True,
                  independent_reopen='LibreOffice after Microsoft Word ODT conversion',
                  odt=identity(odt), rendered_pdf=identity(pdf),
                  builders={p.name: identity(p) for p in [
                      here/'CEAROI_PHYS_LOG_full-architecture-document_v1.py',
                      here/'CEAROI_PHYS_LOG_full-architecture-document_v2.py']},
                  visual_inspection='Pending human/model inspection of all rendered page images',
                  new_terrain_runs=0, new_numerical_tests=0, terrain_source_changed=False)
    (out / 'DOCUMENT-QA.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    main(parser.parse_args().out)
