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
    source = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/paper_r1/out/CEAROI_PHYS_REF_argudo-super-resolution-route-1_v1.pdf')
    expected = 'df62eb57644a03018b5ea8131fd0774cf113292e4366bff34333d8fe3b3f64a5'
    assert hashlib.sha256(source.read_bytes()).hexdigest() == expected
    renderer = shutil.which('pdftoppm')
    assert renderer, 'bundled_poppler_required'
    outputs = []
    for number in (4, 6, 8, 9):
        dest = a.out / ('CEAROI_PHYS_REF_argudo-visual-page-' + str(number) + '_v1')
        subprocess.run([renderer, '-f', str(number), '-l', str(number), '-scale-to', '1700',
                        '-singlefile', '-png', str(source), str(dest)], check=True, timeout=15)
        path = dest.with_suffix('.png')
        outputs.append(dict(path=str(path), bytes=path.stat().st_size,
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    (a.out / 'CEAROI_PHYS_LOG_paper-visual-custody_v1.json').write_text(
        json.dumps(dict(source=str(source), sha256=expected, outputs=outputs,
                        terrain_generated=False, visual_inspection_pending=True), indent=2) + '\n',
        encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
