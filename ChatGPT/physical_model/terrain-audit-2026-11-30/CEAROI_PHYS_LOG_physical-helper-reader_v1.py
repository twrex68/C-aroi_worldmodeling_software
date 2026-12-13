"""Capture eight finite, specifically referenced historical physical helpers."""
import difflib
import json
from pathlib import Path
import re

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    roster = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/importscope_r3/out/CEAROI_PHYS_LOG_import-linked-proposed-next-scope_v1.json')
    rows = json.loads(roster.read_text(encoding='utf-8'))['identities']
    assert len(rows) == 8
    groups = {}
    for row in rows:
        path = Path(row['path'])
        assert file_identity(path) == dict(sha256=row['sha256'], bytes=row['bytes'])
        groups.setdefault(re.sub(r'_v\d+$', '', path.stem), []).append(row)
    records = []
    for family, members in sorted(groups.items()):
        previous = None
        dest = a.out / ('CEAROI_PHYS_LOG_helper-' + family.replace('_', '-') + '_v1.txt')
        with dest.open('w', encoding='utf-8') as stream:
            for row in sorted(members, key=lambda value: value['path']):
                body = Path(row['path']).read_text(encoding='utf-8-sig').splitlines()
                stream.write('\nSOURCE_PATH ' + row['path'] + '\nSHA256 ' + row['sha256'] + '\n')
                if previous is None:
                    stream.write('COMPLETE_LITERAL_BASELINE\n' + '\n'.join(body) + '\n')
                else:
                    stream.write('COMPLETE_LITERAL_DELTA\n' + '\n'.join(difflib.unified_diff(previous, body, n=3, lineterm='')) + '\n')
                records.append(dict(path=row['path'], sha256=row['sha256'], bytes=row['bytes'],
                                    family=family, capture=str(dest), state='CAPTURED_PENDING_BODY_REVIEW'))
                previous = body
    result = dict(roster=dict(path=str(roster), **file_identity(roster)), records=records,
                  target_imports=0, target_executions=0, semantic_completion=False)
    (a.out / 'CEAROI_PHYS_LOG_physical-helper-capture_v1.json').write_text(
        json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(identities=len(records), families=len(groups))))


if __name__ == '__main__':
    dispatch(main)
