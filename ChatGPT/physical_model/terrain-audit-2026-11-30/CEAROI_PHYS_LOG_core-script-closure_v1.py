"""Bind complete source readings to exact captured identities, without running targets."""
import csv
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = a.root / 'ChatGPT/physical_model/terrain-audit-2026-11-30'
    prefix = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/corefreeze_r2/out')
    index_path = prefix / 'CEAROI_PHYS_LOG_core-script-source-reading-index_v1.json'
    idx = json.loads(index_path.read_text(encoding='utf-8'))
    rows = idx['identities']
    assert len(rows) == 39 and not idx['capture_errors']
    with (audit / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv').open(encoding='utf-8-sig', newline='') as f:
        prior = {r['sha256'] for r in csv.DictReader(f)}
    complete = set(prior)
    records = []
    for i, row in enumerate(rows):
        payload = Path(row['path']).read_bytes()
        assert len(payload) == row['bytes']
        assert hashlib.sha256(payload).hexdigest() == row['sha256']
        baseline = row['baseline_sha256']
        if row['mode'] == 'ALL_LITERAL_SOURCE_DELTAS':
            assert baseline in complete, (i, baseline)
        else:
            assert row['mode'] == 'FULL_BASELINE' and baseline is None
        complete.add(row['sha256'])
        records.append(dict(sha256=row['sha256'], path=row['path'], bytes=row['bytes'],
                            aliases=row['original']['aliases'], baseline_sha256=baseline,
                            review_mode=row['mode'], state='COMPLETE_LITERAL_BODY_READ',
                            actual_role='See exact named source and semantic limits in core-script-reading-progress_v1.md',
                            evidence='CEAROI_PHYS_LOG_core-script-reading-progress_v1.md',
                            target_execution='NOT_RUN_BY_AUDIT', physical_acceptance='NOT_INFERRED'))
    result = dict(identities=len(records), records=records,
                  source_bytes=sum(r['bytes'] for r in records),
                  complete_body_reading=True, semantic_basis='Root read all packets000-016; whole baseline plus every literal delta where indicated.',
                  fresh_source_hashes=39, target_imports=0, target_executions=0,
                  world_cells_read=0, all_project_source_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_core-script-source-coverage_v1.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
