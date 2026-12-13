"""Render retained primary-paper figures for the paused audit, without terrain IO."""
import json
from pathlib import Path

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    import pypdfium2 as pdfium
    source = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/star_r1/out/CEAROI_PHYS_REF_galin-2019-review_v1.pdf')
    outputs = []
    with pdfium.PdfDocument(str(source)) as document:
        for number in (14, 18, 20, 21, 22):
            page = document[number-1]
            bitmap = page.render(scale=1.7)
            target = a.out / ('CEAROI_PHYS_REF_galin-review-page-%02d_v1.png' % number)
            bitmap.to_pil().save(target)
            outputs.append(dict(page=number, path=str(target), **file_identity(target)))
            bitmap.close()
            page.close()
    (a.out/'CEAROI_PHYS_LOG_review-figures_v1.json').write_text(
        json.dumps(dict(source=dict(path=str(source), **file_identity(source)),
                        outputs=outputs, terrain_generated=False), indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
