"""lb19 measure worker: referee-identical class measurement of the level bank.

Runs the EXISTING reference code path on the four bare-earth frames: a full
reference-use-v1 contract per example (validated by reference_use), then
district_descriptors.reference_measures -> describe(FLOORS_V2) ->
conditioning_ranges: the same functions, floors, windows, Hurst lags and
stability rule that measured the five rolling-plain references behind the
registered ranges. Produces the measured level-plain class envelope as a
PROPOSAL for the author; registers nothing and changes no production code.
"""
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

from world_model.reference_use import FORBIDDEN, USE
from world_model.district_descriptors import (
    CONDITIONING_KEYS, FLOORS_V2, SCHEMA, conditioning_ranges, describe, reference_measures)

TARGETS = ['us_redriver', 'us_delta', 'us_florida', 'ca_agassiz']

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    ident = lambda p: dict(path=p.relative_to(root).as_posix(), sha256=sha(p))
    frames_dir = root / 'ChatGPT/world_model/evidence/lb19/frame_r1/out'
    acceptance = [ident(root / 'ChatGPT/world_model/evidence/lv18/APPROVAL.json'),
                  ident(root / 'ChatGPT/world_model/evidence/lq18/APPROVAL.json')]
    shared_sources = [ident(root / 'ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json'),
                      ident(root / 'ChatGPT/world_model/evidence/lq18/mask_r1/out/MASKS.json'),
                      ident(root / 'ChatGPT/world_model/evidence/lt18/measure_r1/out/TARGETS.json')]
    examples = {}
    for t in TARGETS:
        info = json.loads((frames_dir / t / 'FRAME.json').read_text(encoding='utf-8-sig'))
        npz_path = frames_dir / t / 'FRAME.npz'
        assert sha(npz_path) == info['frame_sha256']
        with np.load(npz_path, allow_pickle=False) as f:
            height, eligible = f['height_m'], f['eligible']
        assert eligible.dtype == bool and height.shape == eligible.shape
        contract = dict(
            schema='reference-use-v1', permitted_uses=[USE], prohibited_uses=list(FORBIDDEN),
            source_kind='DTM', datum=info['source']['datum'],
            licence=info['source']['licence'],
            attribution=info['source']['provider'],
            uncertainty=dict(local_absolute_error_status='unmeasured', local_error_sigma_m=None,
                             inverse_variance_weight=None,
                             provider_accuracy_is_local_measurement=False),
            mask_rule='all_contributing_cells_eligible',
            role_rule='separate_roles_exclude_uncertain_boundaries',
            no_raw_patch_export=True,
            limitations=[
                'Field-scale works (grading, ditches, levees) are below the 2021 WorldCover screen grain; finer works screening stays open.',
                'Cropland and grassland stay eligible by D-45; land cover is dated 2021 and the elevation survey dates differ.',
                'Mask-aware bilinear resampling to the 10 m local frame; every eligible frame cell has only eligible source contributors.',
                'Local absolute vertical error is unmeasured; constant datum shifts cancel in relative measures.'],
            source_evidence=[ident(frames_dir / t / 'FRAME.json'),
                             ident(npz_path)] + shared_sources,
            acceptance_evidence=acceptance)
        measured = reference_measures(height, eligible, info['transform'][:6], contract)
        assert set(measured) == {'landscape_context'}
        report = describe([measured['landscape_context']], FLOORS_V2)
        ranges = conditioning_ranges(report)
        examples[t] = dict(title=info['title'], frame=ident(npz_path),
                           frame_record=ident(frames_dir / t / 'FRAME.json'),
                           area_km2=info['area_km2'], consumer_contract=contract,
                           descriptors=report, conditioning_ranges=ranges)
        del measured, report
    envelope, unsupported = {}, {}
    for key in CONDITIONING_KEYS:
        rows = {t: examples[t]['conditioning_ranges'][key] for t in TARGETS}
        supported = {t: r for t, r in rows.items() if r['observed_range'] is not None}
        if supported:
            envelope[key] = dict(
                observed_range=[min(r['observed_range'][0] for r in supported.values()),
                                max(r['observed_range'][1] for r in supported.values())],
                per_example={t: r['observed_range'] for t, r in supported.items()},
                examples_with_support=len(supported),
                examples_without_support=sorted(set(rows) - set(supported)),
                complete_split_support=all(r['complete_split_support'] for r in supported.values()))
        else:
            unsupported[key] = ('No complete stencil at this window size in any example: the 2021 '
                                'land-cover exclusions (section-line roads and farmsteads) are denser '
                                'than the window, a measured property of works-dense level plains.')
    bank = dict(
        schema='level-plain-referee-binding-v1', descriptor_schema=SCHEMA,
        written_utc=datetime.now(timezone.utc).isoformat(),
        measurement_use=USE, bank_id='level_interior_plain',
        measurement_code=[ident(root / 'ChatGPT/world_model/reference_use.py'),
                          ident(root / 'ChatGPT/world_model/district_descriptors.py'),
                          ident(root / 'ChatGPT/world_model/evidence/lb19/measure.py')],
        examples=examples, class_envelope_proposal=envelope,
        conditioning_keys_without_support=unsupported,
        referee_grade_examples=len(TARGETS),
        screen_grade_examples=['eu_alfold', 'sa_pampas', 'au_riverine'],
        screen_grade_reason='GLO-30 DSM lineage; the reference-use contract requires a ground model. Their lt18 descriptive values stay context, not referee numbers.',
        condition_targets_requirement='district_carver.condition_targets requires 7 to 15 qualified cores; this bank has 4 referee-grade examples, so target mixing stays unavailable until at least 3 more bare-earth examples qualify.',
        registered=False, acceptance_gate=False, scientific_acceptance=False)
    (a.out / 'LEVEL_BANK.json').write_text(json.dumps(bank, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({k: v['observed_range'] for k, v in envelope.items()}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
