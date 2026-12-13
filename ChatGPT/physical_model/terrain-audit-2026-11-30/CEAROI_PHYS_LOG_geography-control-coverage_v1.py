"""Record the nine manually completed source readings and fresh identities."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


ROLES = {
    'c1_author_circles_extract': 'Red-stroke convex hull and >=60percent whole-component candidate grouping; supplied plate transform, no terrain or acceptance.',
    'c1_range_atlas': 'Historical range-mask PCA/mean-step area/sea bearing and district mixture atlas; no tectonic typing or current height adoption.',
    'c1_range_type_proposal': 'Literal historical type/front/alternative reasoning table plus review plates, explicitly proposals.',
    'c1_range_types_ruled': 'Historical R89/R90 transformer; later seaward provisional-flag correction; no physical relief construction.',
    'c1_rough_country_bindings': 'ODS description intake with hardcoded province/rule bindings and conflict precedence; may write outputs before unknown-ID refusal.',
    'c1_rough_region_bindings': 'Historical37-entry kind/fraction/tilt controls; optional exclusion and later R103 tilt changes; top-level write effects.',
}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    capture = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/geocontrol_r1/out/CEAROI_PHYS_LOG_geography-control-source-capture_v1.json')
    source_rows = json.loads(capture.read_text(encoding='utf-8'))['records']
    assert len(source_rows) == 9
    rows = []
    for row in source_rows:
        raw = Path(row['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['sha256'] and len(raw) == row['bytes']
        family = row['family']
        rows.append(dict(**{k: v for k, v in row.items() if k != 'state'},
                         state='COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ',
                         actual_role=ROLES[family],
                         read_evidence='CEAROI_PHYS_LOG_geography-control-source-evidence_v1.md',
                         target_imported=False, target_executed=False, world_payloads_opened=False,
                         historical_run_success='NOT_ESTABLISHED_BY_SOURCE_READING',
                         present_authority='NOT_ADOPTED_BY_THIS_AUDIT'))
    result = dict(capture=str(capture), records=rows, identities=len(rows),
                  source_bytes=sum(x['bytes'] for x in rows), fresh_hash_matches=len(rows),
                  full_first_bodies=6, complete_forward_deltas=3,
                  semantic_reading_complete=True, target_executions=0,
                  all_project_source_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_geography-control-source-coverage_v1.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
