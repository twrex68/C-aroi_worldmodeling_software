"""Read bounded public literature files and record access, without world data."""
import importlib.util
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


PDFS = {
    'strahler-1952': [
        'https://www.unc.edu/courses/2010spring/geog/591/001/students/nmey13/GEOL483/Lab5/pdfs/Strahler_1952_hypsometry.pdf',
        'https://archive.org/download/DTIC_ADA297778/ADA297778.pdf'],
}
QUERIES = {
    'strahler-1952-archive': 'https://archive.org/metadata/DTIC_ADA297778',
}
PAGES = {}


def fetch(url, cap):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 Public terrain literature audit'})
    with urllib.request.urlopen(request, timeout=35) as response:
        raw = response.read(cap + 1)
        final = response.url
    if len(raw) > cap:
        raise ValueError('Public response exceeded the declared byte cap')
    return raw, final


def main(a):
    assert declared.record()['declaration']['no_world_region']
    record = dict(accessed_utc=datetime.now(timezone.utc).isoformat(), attempts=[],
                  software={key: bool(importlib.util.find_spec(key)) for key in ('pypdf', 'pdfplumber', 'fitz')},
                  terrain_generated=False, world_cells_read=False)
    log = a.out/'CEAROI_PHYS_LOG_process-paper-access_v1.json'

    def save():
        log.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')

    for key, urls in PDFS.items():
        for url in urls:
            entry = dict(key=key, url=url)
            record['attempts'].append(entry)
            try:
                raw, final = fetch(url, 32 * 1024 * 1024)
                if not raw.startswith(b'%PDF'):
                    raise ValueError('Response is not a PDF')
                path = a.out/('CEAROI_PHYS_REF_' + key + '_v1.pdf')
                path.write_bytes(raw)
                entry.update(success=True, final_url=final, pdf=dict(path=str(path), **file_identity(path)))
                text = None
                if record['software']['pypdf']:
                    from pypdf import PdfReader
                    pdf = PdfReader(path)
                    text = '\n\n'.join('PAGE %d\n%s' % (i+1, page.extract_text() or '')
                                       for i, page in enumerate(pdf.pages))
                    entry['pages'] = len(pdf.pages)
                elif record['software']['fitz']:
                    import fitz
                    pdf = fitz.open(path)
                    text = '\n\n'.join('PAGE %d\n%s' % (i+1, page.get_text()) for i, page in enumerate(pdf))
                    entry['pages'] = len(pdf)
                if text is not None:
                    text_path = a.out/('CEAROI_PHYS_REF_' + key + '-text_v1.txt')
                    text_path.write_text(text, encoding='utf-8')
                    entry['text'] = dict(path=str(text_path), characters=len(text), **file_identity(text_path))
                save()
                break
            except Exception as exc:
                entry.update(success=False, error=type(exc).__name__ + ': ' + str(exc))
                save()
    for key, url in QUERIES.items():
        entry = dict(key=key, url=url)
        record['attempts'].append(entry)
        try:
            raw, final = fetch(url, 2 * 1024 * 1024)
            data = json.loads(raw)
            path = a.out/('CEAROI_PHYS_LOG_' + key + '_v1.json')
            path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
            entry.update(success=True, final_url=final, metadata=dict(path=str(path), **file_identity(path)))
        except Exception as exc:
            entry.update(success=False, error=type(exc).__name__ + ': ' + str(exc))
        save()
    for key, url in PAGES.items():
        entry = dict(key=key, url=url)
        record['attempts'].append(entry)
        try:
            raw, final = fetch(url, 2 * 1024 * 1024)
            path = a.out/('CEAROI_PHYS_LOG_' + key + '_v1.html')
            path.write_bytes(raw)
            entry.update(success=True, final_url=final, metadata=dict(path=str(path), **file_identity(path)))
        except Exception as exc:
            entry.update(success=False, error=type(exc).__name__ + ': ' + str(exc))
        save()


if __name__ == '__main__':
    dispatch(main)
