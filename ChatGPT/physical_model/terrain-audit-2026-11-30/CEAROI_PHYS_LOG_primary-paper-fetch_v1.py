"""Bounded retrieval of a public author-linked paper, without target execution."""
import hashlib
import io
import json
import urllib.request

from pypdf import PdfReader
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    urls = [
        'https://drive.google.com/uc?export=download&id=11uMfn5wnPII5yVdu3uKbDN09y5L2J-lA',
        'https://drive.usercontent.google.com/download?id=11uMfn5wnPII5yVdu3uKbDN09y5L2J-lA&export=download',
    ]
    rows = []
    for number, url in enumerate(urls, 1):
        row = dict(source_url=url, author_link='https://www.oargudo.com/research.html',
                   auth_supplied=False, maximum_bytes=15000000)
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, timeout=18) as response:
                raw = response.read(15000001)
                row['http_status'] = response.status
                row['content_type'] = response.headers.get('Content-Type')
            assert len(raw) <= 15000000, 'response_exceeds_bounded_capture'
            is_pdf = raw.startswith(b'%PDF-')
            suffix = '.pdf' if is_pdf else '.html'
            dest = a.out / ('CEAROI_PHYS_REF_argudo-super-resolution-route-' + str(number) + '_v1' + suffix)
            dest.write_bytes(raw)
            row.update(path=str(dest), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), pdf=is_pdf)
            if is_pdf:
                reader = PdfReader(io.BytesIO(raw))
                row['pages'] = len(reader.pages)
                for page_number, page in enumerate(reader.pages, 1):
                    (a.out / ('CEAROI_PHYS_REF_argudo-page-' + str(page_number) + '_v1.txt')).write_text(
                        page.extract_text() or '', encoding='utf-8')
                rows.append(row)
                break
        except Exception as exc:
            row['error'] = type(exc).__name__ + ': ' + str(exc)
        rows.append(row)
    result = dict(records=rows, terrain_generated=False, target_imports=0,
                  paper_semantically_reviewed=False, authentication_or_circumvention=False)
    (a.out / 'CEAROI_PHYS_LOG_primary-paper-fetch_v1.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(routes=len(rows), pdf_recovered=any(x.get('pdf') for x in rows))))


if __name__ == '__main__':
    dispatch(main)
