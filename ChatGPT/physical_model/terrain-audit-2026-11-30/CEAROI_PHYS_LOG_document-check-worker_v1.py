"""Validate audit artifact syntax and record this partial documentation snapshot."""
import ast
import csv
import io
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder = a.root / 'ChatGPT/physical_model/terrain-audit-2026-11-30'
    records = []
    errors = []
    style = []
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        record = dict(path=path.relative_to(a.root).as_posix(), **file_identity(path))
        try:
            if path.suffix in ('.py', '.json', '.md', '.csv', '.ps1', '.txt'):
                text = path.read_text(encoding='utf-8-sig')
                if path.suffix == '.py':
                    ast.parse(text, filename=str(path))
                elif path.suffix == '.json':
                    json.loads(text)
                elif path.suffix == '.csv':
                    rows = list(csv.reader(io.StringIO(text)))
                    assert rows and all(len(row) == len(rows[0]) for row in rows)
                    record['data_rows'] = len(rows) - 1
                if path.suffix in ('.md', '.py', '.ps1'):
                    for number, line in enumerate(text.splitlines(), 1):
                        if chr(0x2014) in line:
                            style.append(dict(path=record['path'], line=number))
        except Exception as exc:
            errors.append(dict(path=record['path'], error=repr(exc)))
        records.append(record)
    report = dict(
        status='PASS' if not errors and not style else 'FAIL',
        artifact_count=len(records), syntax_errors=errors,
        em_dash_locations=style, files=records,
        source_only=True, terrain_generation=False,
        phase_a_complete=False, phase_c_started=False,
        limitation='Syntax and exact snapshot identities only. Source review coverage, physical validity and author checkpoints are separate. Concurrently edited artifacts can have later identities.')
    (a.out / 'CEAROI_PHYS_LOG_document-check_v1.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in
                     ('status', 'artifact_count', 'syntax_errors', 'em_dash_locations')}))
    assert not errors and not style


if __name__ == '__main__':
    dispatch(main)
