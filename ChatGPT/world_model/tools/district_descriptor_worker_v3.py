"""Measure accepted reference roles without relaxing the v6 source-use rules.

REUSE CHECK: integrates the retained district extractor, shared reference-use
support and source loader. Historical v1/v2 measurements remain evidence, not
qualified carver targets. No source, terrain or manifest is written.
"""
import argparse
import hashlib
import json
from pathlib import Path

from world_model.district_descriptors import (
    SCHEMA, FLOORS_V2, conditioning_ranges, describe, reference_measures, summarize_frames)
from world_model.production_readiness import project_path
from world_model.reference_use import USE, relative_descriptors, validate_use_contract
from world_model.tools.qualify_reference_use import read_frame


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', required=True, type=Path)
    ap.add_argument('--manifest', required=True)
    ap.add_argument('--profile', required=True)
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()
    root = args.project.resolve()
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
    ident = lambda p: dict(path=p.relative_to(root).as_posix(), sha256=sha(p))
    checked = {}

    def bound(item):
        p = project_path(root, item['path'])
        if item['path'] not in checked:
            checked[item['path']] = sha(p)
        assert checked[item['path']] == item['sha256'], item['path']
        return p

    manifest_path, profile_path = project_path(root, args.manifest), project_path(root, args.profile)
    manifest, profile = read(manifest_path), read(profile_path)
    bank = next(b for b in manifest['reference_banks'] if b['id'] == profile['bank_id'])
    assert bank['qualification_status'] == 'qualified_for_relative_landform_comparison_only'
    args.out.mkdir()
    sources = {}
    frame_count = 0
    for example in bank['examples']:
        sample, rule = example['representative_sample'], profile['sources'][example['id']]
        contract = validate_use_contract(sample['consumer_contract'])
        assert sample['qualification_scope'] == USE
        for item in contract['source_evidence'] + contract['acceptance_evidence']:
            bound(item)
        previous = read(bound(sample['qualification_evidence'][-1]))
        assert previous['consumer_contract'] == contract
        assert len({f['crs'] for f in sample['frames']}) == 1
        groups, frame_reports = {}, []
        for index, frame in enumerate(sample['frames']):
            z, mask, roles, uncertain, interpretation = read_frame(frame, rule, bound)
            relative = relative_descriptors(z, mask, frame['transform'][0], contract,
                roles=roles, role_boundary_uncertain=uncertain)
            old = previous['frames'][index]
            assert old['frame'] == frame and old['role_interpretation'] == interpretation
            assert old['descriptors'] == relative, 'Shared support changed the qualified measurements'
            measured = reference_measures(z, mask, frame['transform'], contract,
                roles=roles, role_boundary_uncertain=uncertain)
            frame_reports.append(dict(index=index, frame=frame, role_interpretation=interpretation,
                summaries={role: summarize_frames([fm], [fm.mask]) for role, fm in measured.items()}))
            for role, fm in measured.items():
                assert int(fm.mask.sum()) == relative['roles'][role]['target_cells']
                groups.setdefault(role, []).append(fm)
            frame_count += 1
        reports = {role: describe(fms, FLOORS_V2) for role, fms in groups.items()}
        if 'role_meanings' in rule:
            core_codes = {f['core_role'] for f in sample['frames']}
            assert len(core_codes) == 1
            core_role = 'role_' + str(core_codes.pop())
            assert core_role in reports
            meaning = rule['role_meanings'][core_role[5:]]
        elif rule['unpartitioned_role'] == 'reviewed_district_core':
            core_role, meaning = 'landscape_context', 'Previously reviewed core, no new role inference'
        else:
            core_role, meaning = None, rule['unpartitioned_role']
        sources[example['id']] = dict(continent=sample['continent'],
            consumer_contract=contract, frames=frame_reports, roles=reports,
            core_role=core_role, core_meaning=meaning,
            conditioning_ranges=conditioning_ranges(reports[core_role]) if core_role else None,
            source_area_km2=sample['area_km2'],
            complete_50m_area_km2=reports['landscape_context']['full']['area_km2'])
        # Release the frame arrays before loading the next landscape.
        del groups, measured, reports, frame_reports
    code = [root / 'ChatGPT/world_model' / p for p in (
        'reference_use.py', 'district_descriptors.py', 'tools/qualify_reference_use.py',
        'tools/district_descriptor_worker_v3.py')]
    report = dict(schema='qualified-district-descriptor-report-v3', descriptor_schema=SCHEMA,
        manifest=ident(manifest_path), profile=ident(profile_path), code=[ident(p) for p in code],
        inputs=[dict(path=p, sha256=h) for p, h in sorted(checked.items())],
        sources=sources, verified_source_use_frames=frame_count,
        source_use_regression_unchanged=True, measurement_use=USE,
        all_contributing_cells_eligible=True, role_boundaries_excluded=True,
        raw_source_patch_exported=False, complete_catchment_claim=False, carver_ready=False,
        historical_envelope_qualified=False,
        limitations=['Routing quantities describe truncated eligible-mask graphs only and are not conditioning targets.',
            'Missing complete windows remain missing; no 75 percent coverage substitution.',
            'Split summaries assign supported observations by centre/start, not independent catchments.',
            'Per-example ranges are observed variation, not calibrated uncertainty or universal acceptance limits.',
            'Uruguay is mixed landscape context, with no inferred district core.',
            'A1/A2 separation and novelty are unvalidated; no generated terrain exists in this run.'])
    (args.out / 'DESCRIPTORS.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(sources=len(sources), frames=frame_count, carver_ready=False)))


if __name__ == '__main__':
    main()
