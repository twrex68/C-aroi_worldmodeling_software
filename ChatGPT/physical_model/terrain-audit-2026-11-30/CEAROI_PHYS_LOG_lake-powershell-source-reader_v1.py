"""Expose exact remaining historical PowerShell sources, never execute them."""
import difflib
import json
from pathlib import Path
import re

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    index = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/lakeclosure_r5/out/CEAROI_PHYS_LOG_lake-wrapper-residual_v1.json')
    record = json.loads(index.read_text(encoding='utf-8'))
    groups = {}
    for row in record['residual']:
        path = Path(row['path'])
        if path.suffix.lower() != '.ps1':
            continue
        family = re.sub(r'_v\d+$', '', path.stem)
        groups.setdefault(family, []).append(path)
    rows = []
    for family, paths in sorted(groups.items()):
        paths.sort(key=lambda p: (int(re.search(r'_v(\d+)$', p.stem).group(1)), str(p)))
        previous = None
        out = a.out / ('CEAROI_PHYS_LOG_ps-' + family.replace('_', '-') + '_v1.txt')
        with out.open('w', encoding='utf-8') as stream:
            for path in paths:
                identity = file_identity(path)
                body = path.read_text(encoding='utf-8-sig').splitlines()
                stream.write('\nSOURCE_PATH ' + str(path) + '\nSHA256 ' + identity['sha256'] + '\n')
                if previous is None:
                    stream.write('COMPLETE_LITERAL_BASELINE\n' + '\n'.join(body) + '\n')
                else:
                    stream.write('COMPLETE_LITERAL_DELTA\n')
                    for line in difflib.unified_diff(previous, body, n=3, lineterm=''):
                        stream.write(line + '\n')
                rows.append(dict(path=str(path), identity=identity, family=family,
                                 review='PENDING_ROOT_READING', lines=len(body)))
                previous = body
    assert len(rows) == 178, 'Reconcile assigned source roster'
    (a.out / 'CEAROI_PHYS_LOG_lake-powershell-source-roster_v1.json').write_text(
        json.dumps(dict(records=rows, index=dict(path=str(index), **file_identity(index)),
                        target_executions=0), indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
