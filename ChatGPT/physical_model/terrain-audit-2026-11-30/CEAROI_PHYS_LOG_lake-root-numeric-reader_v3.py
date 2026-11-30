"""Capture the assigned historical bodies as complete baselines and exact deltas."""
import difflib
import json
from pathlib import Path
import re

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    roster = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/lakefollowups_r1/out/CEAROI_PHYS_LOG_lake-cohort_root_followup_v3.json')
    original = json.loads(roster.read_text(encoding='utf-8'))
    assert isinstance(original, list) and len(original) == 50
    families = {}
    for row in original:
        path = Path(row['path'])
        identity = file_identity(path)
        assert identity == dict(sha256=row['sha256'], bytes=row['source_bytes'])
        family = re.sub(r'_v\d+$', '', path.stem)
        families.setdefault(family, []).append((path, identity))
    records = []
    for family, members in sorted(families.items()):
        def version(member):
            match = re.search(r'_v(\d+)$', member[0].stem)
            return int(match[1]) if match else 0, str(member[0])
        previous = None
        output = a.out / ('CEAROI_PHYS_LOG_numeric-' + family.replace('_', '-') + '_v1.txt')
        with output.open('w', encoding='utf-8') as stream:
            for path, identity in sorted(members, key=version):
                body = path.read_text(encoding='utf-8-sig').splitlines()
                stream.write('\nSOURCE_PATH ' + str(path) + '\nSHA256 ' + identity['sha256'] + '\n')
                if previous is None:
                    stream.write('COMPLETE_LITERAL_BASELINE\n' + '\n'.join(body) + '\n')
                else:
                    stream.write('COMPLETE_LITERAL_DELTA\n')
                    for line in difflib.unified_diff(previous, body, n=3, lineterm=''):
                        stream.write(line + '\n')
                records.append(dict(path=str(path), **identity, family=family,
                                    capture=str(output), state='CAPTURED_PENDING_BODY_REVIEW'))
                previous = body
    (a.out / 'CEAROI_PHYS_LOG_root-numeric-capture_v1.json').write_text(
        json.dumps(dict(roster=dict(path=str(roster), **file_identity(roster)),
                        records=records, target_executions=0), indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(identities=len(records), families=len(families), source_only=True)))


if __name__ == '__main__':
    dispatch(main)
