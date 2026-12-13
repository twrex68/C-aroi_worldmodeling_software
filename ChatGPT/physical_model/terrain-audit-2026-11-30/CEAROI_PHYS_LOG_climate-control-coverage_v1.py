"""Record the twelve manually completed source readings and fresh identities."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


ROLES = {
    'c1_climate_stage_freeze': 'Versioned historical input-graph writer; hashes/schema/status declarations, experiment overrides, later thermal/lag/code-closure entries. Does not execute or physically validate consumers.',
    'c1_physics_mask': 'Historical native-window dry/fresh/ocean fraction aggregation, binary polar/world-only additions and off-grid cap fraction report. Approximate sampling, not exact polygon-area integration or relief recovery.',
    'c1_warming_screen': 'Perturbed annual/seasonal EBM and zonal shifts onto a retained two-dimensional field; explicitly screening, no ocean/circulation rerun or adoption.',
    'l45_ebm': 'Early equal-sine-latitude annual EBM with relaxed ice albedo and mean-target OLR bisection; top-level solve/save/plot side effects; no proof of unique equilibrium.',
    'l45_ebm_figure': 'Independent fixed-albedo EBM parameter comparison and plotting, not merely a renderer of the other saved EBM.',
    'l45b_temp2d': 'Early mean-tuned annual EBM plus fixed lapse and grid-EDT maritime warming, Polnaria excluded; coarse pre-v2 direct inputs and top-level output writes.',
    'l45c_temp2d': 'Latitude-dependent diffusivity EBM plus inherited lapse/maritime formulas; positional defaults and top-level saves share the older l45b output paths.',
}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    capture = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/climatecontrol_r1/out/CEAROI_PHYS_LOG_climate-control-source-capture_v1.json')
    source_rows = json.loads(capture.read_text(encoding='utf-8'))['records']
    assert len(source_rows) == 12
    rows = []
    for row in source_rows:
        raw = Path(row['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['sha256'] and len(raw) == row['bytes']
        family = row['family']
        rows.append(dict(**{k: v for k, v in row.items() if k != 'state'},
                         state='COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ',
                         actual_role=ROLES[family],
                         read_evidence='CEAROI_PHYS_LOG_climate-control-source-evidence_v1.md',
                         target_imported=False, target_executed=False, world_payloads_opened=False,
                         historical_run_success='NOT_ESTABLISHED_BY_SOURCE_READING',
                         present_authority='NOT_ADOPTED_BY_THIS_AUDIT'))
    result = dict(capture=str(capture), records=rows, identities=len(rows),
                  source_bytes=sum(x['bytes'] for x in rows), fresh_hash_matches=len(rows),
                  full_first_bodies=7, complete_forward_deltas=5,
                  semantic_reading_complete=True, target_executions=0,
                  all_project_source_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_climate-control-source-coverage_v1.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
