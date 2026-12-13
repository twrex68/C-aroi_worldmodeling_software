"""Retrieve the public author-hosted review and retain exact reading evidence."""
import importlib.util
import json
import urllib.request
from datetime import datetime, timezone

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


URLS = [
    'https://www.cs.purdue.edu/cgvlab/www/resources/papers/Galin-Computer_Graphics_Forum-2019-A_Review_of_Digital_Terrain_Modeling.pdf',
    'https://perso.liris.cnrs.fr/eric.galin/Articles/2019-star.pdf',
    'https://hal.science/hal-02097510v1/file/A%20Review%20of%20Digital%20Terrain%20Modeling.pdf']


def main(a):
    assert declared.record()['declaration']['no_world_region']
    attempts = []
    target = a.out/'CEAROI_PHYS_REF_galin-2019-review_v1.pdf'
    for url in URLS:
        try:
            request = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 Terrain research reading'})
            with urllib.request.urlopen(request, timeout=45) as response:
                raw = response.read(32*1024*1024+1)
            if not raw.startswith(b'%PDF') or len(raw) > 32*1024*1024:
                raise ValueError('Not a bounded public PDF response')
            target.write_bytes(raw)
            attempts.append(dict(url=url, bytes=len(raw), success=True))
            break
        except Exception as exc:
            attempts.append(dict(url=url, success=False, error=str(exc)))
    record = dict(attempts=attempts, accessed_utc=datetime.now(timezone.utc).isoformat(),
        software={name:bool(importlib.util.find_spec(name)) for name in ('pypdf','pdfplumber','fitz')},
        terrain_generated=False)
    if target.exists():
        record['pdf'] = dict(path=str(target), **file_identity(target))
        if record['software']['pypdf']:
            from pypdf import PdfReader
            reader = PdfReader(target)
            text = '\n\n'.join('PAGE %d\n%s'%(i+1, page.extract_text() or '') for i,page in enumerate(reader.pages))
            text_path = a.out/'CEAROI_PHYS_REF_galin-2019-review-text_v1.txt'
            text_path.write_text(text, encoding='utf-8')
            record['pages'] = len(reader.pages)
            record['text'] = dict(path=str(text_path), **file_identity(text_path))
        if record['software']['fitz']:
            import fitz
            document = fitz.open(target)
            for index in (0, 17, 19, 20, 21):
                if index < len(document):
                    document[index].get_pixmap(matrix=fitz.Matrix(1.5,1.5), alpha=False).save(
                        a.out/('CEAROI_PHYS_REF_galin-review-page-%02d_v1.png'%(index+1)))
    (a.out/'CEAROI_PHYS_LOG_review-access_v1.json').write_text(json.dumps(record, indent=2)+'\n')
    if not target.exists():
        raise RuntimeError('No public PDF copy could be retrieved; access attempts retained')


if __name__ == '__main__':
    dispatch(main)
