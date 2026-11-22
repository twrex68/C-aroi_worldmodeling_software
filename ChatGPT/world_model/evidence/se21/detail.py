"""Check the two existing Illustrator detail maps for a registered Corprey locator."""
import argparse
import hashlib
import json
from pathlib import Path

from pypdf import PdfReader
import pypdfium2 as pdfium

def main():
    parser=argparse.ArgumentParser()
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    out=parser.parse_args().out
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for path in sorted((Path.home()/'Pictures/Cëaroi').glob('Cëaroi - Detail Map*.ai')):
        reader=PdfReader(path)
        catalog=reader.trailer['/Root']
        groups=catalog['/OCProperties'].get('/OCGs',[])
        layer_names=[str(g.get_object().get('/Name','')) for g in groups]
        doc=pdfium.PdfDocument(path)
        pages=[]
        for page,original in zip(doc,reader.pages):
            textpage=page.get_textpage()
            text=textpage.get_text_bounded().casefold()
            pages.append(dict(characters=len(text),matches=[s for s in ('corprey','kunis','lishan','palantine') if s in text],
                              measurement_viewport='/VP' in original,geo_dictionary='/LGIDict' in original))
            textpage.close()
            page.close()
        doc.close()
        with path.open('rb') as f:
            digest=hashlib.file_digest(f,'sha256').hexdigest()
        rows.append(dict(path=str(path),sha256=digest,layer_names=layer_names,pages=pages))
    (out/'DETAIL.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    main()
