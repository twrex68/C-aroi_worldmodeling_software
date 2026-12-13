"""Check the final native ODT and its independently reopened PDF."""
import argparse
import hashlib
import importlib.util
import json
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfReader


def identity(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def normal(text):
    text=unicodedata.normalize('NFKC',text).replace('\u00ad','')
    return re.sub(r'\s+','',text).replace('–','-').replace('—','-').replace('’',"'")


def main():
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True)
    p.add_argument('--source',type=Path,required=True);a=p.parse_args()
    spec=importlib.util.spec_from_file_location('architecture_report',a.source)
    source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
    odt=a.base/'architecture_full_final.odt'
    with ZipFile(odt) as z:
        assert z.testzip() is None
        assert z.read('mimetype')==b'application/vnd.oasis.opendocument.text'
        for name in z.namelist():
            if name.endswith('.xml'):ElementTree.fromstring(z.read(name))
    pdf=a.base/'qa-final2/architecture_full_final.pdf'
    reader=PdfReader(pdf);text=normal('\n'.join(page.extract_text() for page in reader.pages))
    missing=[];strings=0
    for i,(title,items) in enumerate(source.PAGES):
        values=[f'{i+1} {title}']
        for kind,value in items:
            if kind in ('p','note'):values.append(value)
            elif kind=='table':
                headers,rows=value;values.extend(headers)
                values.extend(cell for row in rows for cell in row)
            elif kind in ('refs','localrefs'):
                values.extend(part for entry in value for part in entry if not part.startswith('http'))
        for value in values:
            strings+=1
            if normal(value) not in text:missing.append(dict(section=i+1,start=value[:90]))
    links=set()
    for page in reader.pages:
        for a_ref in page.get('/Annots',[]):
            action=a_ref.get_object().get('/A',{})
            if action.get('/URI'):links.add(str(action['/URI']))
    expected={s[4] for s in source.SOURCES}
    assert not missing,missing
    assert expected <= links,expected-links
    assert len(reader.pages)==len(source.PAGES)==25
    pages=sorted((a.base/'qa-final2').glob('page-*.png'),key=lambda f:int(f.stem.split('-')[-1]))
    assert len(pages)==len(reader.pages)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    for group in range((len(pages)+3)//4):
        sheet=Image.new('RGB',(1664,2176),'#D7DBDE');draw=ImageDraw.Draw(sheet)
        for i,path in enumerate(pages[group*4:group*4+4]):
            x=i%2*832+8;y=i//2*1088+28
            sheet.paste(Image.open(path).convert('RGB'),(x,y))
            draw.text((x,y-23),path.stem,font=font,fill='black')
        sheet.save(a.base/f'final-contact-{group+1}.png')
    record=dict(status='PASS',format='OpenDocument Text',pages=len(reader.pages),
        independent_engine='LibreOffice via bundled render_docx.py; also converted/exported in Microsoft Word',
        zip_xml_checked=True,expected_text_strings_checked=strings,missing_text=[],
        references=len(source.SOURCES),expected_source_links_present=True,
        odt=identity(odt),pdf=identity(pdf),builder=identity(a.source),
        scope='Document/package/content checks and all-page visual inspection. No terrain generation, numerical test pass, source admission or architecture adoption.',
        production_software_changed=False)
    (a.base/'FINAL-DOCUMENT-QA.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
