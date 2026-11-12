"""Bind accepted source evidence to executable, use-limited reference summaries.

REUSE CHECK: extend production_readiness reference records and use the existing
source/mask packages. reference_use implements complete eligible stencils;
the historical context checker intentionally included held context. This CLI
does not place terrain or replace the installed chain/owned-job supervisor.
"""
from pathlib import Path
from copy import deepcopy
from decimal import Decimal
import argparse
import hashlib
import json
import numpy as np
from scipy.ndimage import distance_transform_edt
from world_model.production_readiness import audit_manifest, project_path
from world_model.reference_use import FORBIDDEN, USE, relative_descriptors


def read_frame(frame, rule, bound):
    """Shared exact-source loader and previously qualified role-boundary rule."""
    def array(item, key):
        with np.load(bound(item), allow_pickle=False) as f:
            return f[key]
    z = array(frame['source'], frame['height_key'])
    mask = array(frame['mask'], frame['mask_key'])
    assert mask.dtype == bool and list(mask.shape) == frame['shape'] and z.shape == mask.shape
    transform = frame['transform']
    assert transform[1] == transform[3] == 0 and transform[0] == -transform[4] > 0
    spacing = transform[0]
    roles = uncertain = None
    role_record = dict(meaning=rule.get('unpartitioned_role'))
    if 'roles' in frame:
        roles = array(frame['roles'], frame['role_key'])
        assert {str(v) for v in np.unique(roles[mask])} <= set(rule['role_meanings'])
        with np.load(bound(frame['roles']), allow_pickle=False) as f:
            if 'role_boundary_uncertain' in f:
                uncertain = f['role_boundary_uncertain']
                boundary_method = 'retained uncertain-boundary field'
            else:
                edge = np.zeros(roles.shape, bool)
                edge[1:] |= (roles[1:] != roles[:-1]) & (roles[1:] > 0) & (roles[:-1] > 0)
                edge[:, 1:] |= (roles[:, 1:] != roles[:, :-1]) & (roles[:, 1:] > 0) & (roles[:, :-1] > 0)
                uncertain = distance_transform_edt(~edge) * spacing <= rule['role_boundary_radius_m'] if edge.any() else edge
                boundary_method = 'reconstructed same precedent radius on retained full role field'
        role_record = dict(meanings=rule['role_meanings'], boundary_method=boundary_method,
            boundary_radius_m=rule['role_boundary_radius_m'], uncertain_eligible_cells=int((uncertain & mask).sum()))
    return z, mask, roles, uncertain, role_record


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', type=Path, required=True)
    ap.add_argument('--profile', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    root, out = args.project.resolve(), args.out
    read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    ident = lambda p: dict(path=p.relative_to(root).as_posix(), sha256=sha(p))
    profile = read(args.profile)
    assert profile['schema'] == 'reference-use-qualification-profile-v1'
    mp = project_path(root, profile['manifest'])
    doc = deepcopy(read(mp))
    bank = next(b for b in doc['reference_banks'] if b['id'] == profile['bank_id'])
    assert set(profile['sources']) == {e['id'] for e in bank['examples']}
    out.mkdir()

    def save(name, value):
        p = out / name
        p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        return ident(p)

    identities = {}
    def bound(item):
        p = project_path(root, item['path'])
        if item['path'] not in identities:
            identities[item['path']] = sha(p)
        assert identities[item['path']] == item['sha256'], item['path']
        return p

    approval = save('APPROVAL.json', dict(author_verbatim=profile['author_verbatim'],
        scope='Standing acceptance conditional on established qualifications; existing masks unchanged.',
        authority_profile=ident(args.profile.resolve()), new_resources=False,
        calibrated_error_weights=False, generated_terrain_acceptance=False))
    lineage = ident(project_path(root, profile['source_lineage_record']))
    records = [ident(project_path(root, p)) for p in profile['current_qualification_records']]
    results = []
    for example in bank['examples']:
        sample = example['representative_sample']
        rule = profile['sources'][example['id']]
        assert sample['author_review_status'] in ('confirmed', 'historical_source_mask_confirmed')
        for item in sample['qualification_evidence'] + sample['landscape_context_evidence']:
            bound(item)
        contract = dict(schema='reference-use-v1', permitted_uses=[USE], prohibited_uses=list(FORBIDDEN),
            source_kind=sample['source_kind'], datum=sample['datum'], licence=rule['licence'], attribution=rule['attribution'],
            uncertainty=dict(local_absolute_error_status='unmeasured', local_error_sigma_m=None,
                             inverse_variance_weight=None, provider_accuracy_is_local_measurement=False),
            mask_rule='all_contributing_cells_eligible', role_rule='separate_roles_exclude_uncertain_boundaries',
            no_raw_patch_export=True, limitations=rule['limitations'],
            source_evidence=sample['qualification_evidence'] + [lineage] + records,
            acceptance_evidence=sample.get('author_review_evidence', []) + [approval])
        frames = []
        for index, frame in enumerate(sample['frames']):
            z, mask, roles, uncertain, role_record = read_frame(frame, rule, bound)
            spacing = frame['transform'][0]
            data = relative_descriptors(z, mask, spacing, contract, roles=roles, role_boundary_uncertain=uncertain)
            frames.append(dict(index=index, frame=frame, role_interpretation=role_record, descriptors=data))
        area = sum(Decimal(f['descriptors']['eligible_source_cells']) * Decimal(str(f['descriptors']['source_spacing_m'])) ** 2 / Decimal(1000000) for f in frames)
        assert area == Decimal(str(sample['area_km2']))
        evidence = save(example['id'] + '.json', dict(id=example['id'], consumer_contract=contract, frames=frames,
            qualification_scope=USE, complete_catchment_claim=False, morphology_generation_validated=False))
        sample['previous_qualification_status'] = sample['qualification_status']
        sample.update(qualification_status='qualified', qualification_scope=USE, consumer_contract=contract,
            author_review_status='confirmed', qualification_evidence=sample['qualification_evidence'] + [evidence],
            remaining_checks=['Calibrated error weights, absolute-height fusion and erosion-rate inference remain unqualified.',
                              'Generated-terrain morphology, topology and novelty require actual new terrain.'])
        results.append(dict(id=example['id'], evidence=evidence, area_km2=sample['area_km2'],
            target_comparison_area_km2=sum(f['descriptors']['roles']['landscape_context']['area_km2'] for f in frames),
            frames=len(frames), qualification_scope=USE))
    report = save('QUALIFICATION.json', dict(schema='source-use-qualification-v1', approval=approval,
        source_manifest=ident(mp), sources=results, comparison_use_qualified=True,
        full_terrain_production_qualified=False, new_sources=0, new_layouts=0, source_cells_changed=0,
        consumer_code=ident(root / 'ChatGPT/world_model/reference_use.py'),
        regional_independence='Eight distinct reviewed regions; related US settings and shared Spanish parent remain explicit. Southland is the independent Oceania example with separately retained apron, transition and structural roles.'))
    bank['qualification_status'] = 'qualified_for_relative_landform_comparison_only'
    doc['derived_from'] = ident(mp)
    doc['reference_inventory_revision'] = dict(date='2026-11-12', authority=approval, bank_evidence=report,
        meaning='Use-specific source qualification with unknown absolute errors retained; existing terrain pins/gates unchanged.')
    manifest = save('manifest.json', doc)
    readiness = audit_manifest(doc, root, verify_local_assets=True)
    assert readiness['reference_bank_checks'][0]['metadata_meets_targets']
    assert not readiness['production_ready'] and not readiness['production_authorized']
    save('READINESS.json', readiness)
    save('REPORT.json', dict(passed=True, manifest=manifest, qualification=report, approval=approval,
        inputs=[dict(path=p, sha256=h) for p, h in identities.items()], sources=len(results),
        source_cells_changed=0, layouts=0, terrain_execution=False))
    print(json.dumps(dict(sources=len(results), qualification_scope=USE, production_ready=False)))


if __name__ == '__main__':
    main()
