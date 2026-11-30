"""Render selected source-paper pages for equation and figure inspection."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    source = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/badpaper_r3/out/CEAROI_PHYS_REF_badlands-primary-route-1_v1.pdf')
    expected = '2771f7b37921dbc6f3d16b63739563b5f6f6310abb6ea1c719e1241e2eda570f'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == expected
    renderer = shutil.which('pdftoppm')
    assert renderer, 'bundled_poppler_required'
    outputs = []
    for number in (11, 13, 14, 28, 30, 33, 36, 42):
        dest = a.out / ('CEAROI_PHYS_REF_badlands-visual-page-' + str(number) + '_v1')
        subprocess.run([renderer, '-f', str(number), '-l', str(number), '-scale-to', '1700',
                        '-singlefile', '-png', str(source), str(dest)], check=True, timeout=15)
        path = dest.with_suffix('.png')
        outputs.append(dict(path=str(path), bytes=path.stat().st_size,
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    (a.out / 'CEAROI_PHYS_LOG_paper-visual-custody_v2.json').write_text(
        json.dumps(dict(source=str(source), sha256=expected, outputs=outputs,
                        terrain_generated=False, visual_inspection_pending=True), indent=2) + '\n',
        encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
