"""Finite source-only patcher/verifier capture. Never execute captured code."""
import csv, hashlib, json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = Path(__file__).parent
    source = audit / 'CEAROI_PHYS_LOG_remaining-hint-coverage_v1.csv'
    records = []
    with source.open(encoding='utf-8-sig', newline='') as f:
        selected = [r for r in csv.DictReader(f) if r['category_heuristic_not_semantic'] in ('patcher_or_builder_recipe', 'verification_measurement_or_reference')]
    assert len(selected) == 49, len(selected)
    with (a.out / 'CEAROI_PHYS_LOG_patch-verify-source-view_v1.txt').open('w', encoding='utf-8') as out:
        for r in sorted(selected, key=lambda v: (v['category_heuristic_not_semantic'], v['path'])):
            p = Path(r['path'])
            raw = p.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == r['sha256'], str(p)
            text = raw.decode('utf-8-sig')
            record = dict(path=str(p), sha256=r['sha256'], category=r['category_heuristic_not_semantic'], bytes=len(raw), lines=len(text.splitlines()), status='PENDING_ACTUAL_BODY_READ')
            out.write('\n### ' + json.dumps(record, ensure_ascii=False) + '\n')
            out.write(text + '\n')
            records.append(record)
    (a.out / 'CEAROI_PHYS_LOG_patch-verify-source-map_v1.json').write_text(json.dumps(dict(records=records, captured_sources_executed=False, world_cells_read=False), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(source_count=len(records), lines=sum(r['lines'] for r in records), world_cells_read=False)))


if __name__ == '__main__':
    dispatch(main)
