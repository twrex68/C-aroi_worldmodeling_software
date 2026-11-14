"""Bind a proposed single full-frame attempt to retained controls and accepted method.

REUSE CHECK: full_run_plan_checkpoint_20261112/REQUEST.json, rr14 accepted
recipe and v144 real-unit route. This creates a non-executable proposal only;
no arrays are generated, no old request is edited, and no guard is released.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    def sha(path):
        digest=hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda:f.read(4*1024**2),b''):digest.update(block)
        return digest.hexdigest()
    def item(rel):
        path=a.root/rel;return dict(path=rel,sha256=sha(path),bytes=path.stat().st_size)
    def checked(row):
        assert sha(a.root/row['path'])==row['sha256'],row['path']
        return row
    old=read(a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/full_run_plan_checkpoint_20261112/REQUEST.json')
    prior=read(a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/prepare_r1/out/PROFILE.json')
    component=read(a.root/'ChatGPT/world_model/evidence/rp14/prepare_r1/out/PROPOSED_PROFILE.json')
    controls={k:checked(old[k]) for k in ('profile','controls','interface_verification','scalar_measurements','measurement_verification')}
    terrain=checked(prior['inputs']['terrain'])
    interface=read(a.root/controls['profile']['path']);support=checked(interface['inputs']['support'])
    request=dict(schema='bounded-full-run-proposal-v2',status='PROPOSED_NOT_APPROVED',execution_authorized=False,
        world='cearoi',scope='One inland LP-E024 engineering candidate; not whole LP or marine terrain.',
        metric_frame=old['metric_frame'],main_cells=old['main_cells'],chart_shape=old['chart_shape'],chart_cells=old['chart_cells'],
        **controls,terrain=terrain,support=support,recipe={k:component[k] for k in ('seed','context_taper_m','connectivity')},
        raw_stage_bytes=1186418100,journal_blob_cap_bytes=1186483636,
        requested_guard_amendment=dict(real_unit_v2_only=True,main_cells=11864181,chart_cells=12306987,
            exact_author_approved_request_required=True,unchanged_default_component_max_cells=262144,
            unchanged_default_chart_max_cells=1048576,legacy_real_unit_v1_stays_held=True,
            full_lp_production_stays_held=True),
        worker_memory_bytes=17179869184,project_memory_ceiling_bytes=34359738368,cpu_count=4,numerical_threads=1,
        require_available_host_memory_bytes=25769803776,min_free_disk_bytes=68719476736,serial_owners=True,
        generation_wall_seconds=900,total_owned_envelope_seconds=1500,additional_owned_seconds_requested=1500,
        existing_output_reservation_bytes=3000000000,additional_output_bytes_requested=0,
        generation_logical_output_cap_bytes=2500000000,additional_terrain_attempts_requested=1,
        additional_layouts_requested=1,automatic_retries=0,layout_max_pixels=[5000,4000],layout_max_bytes=30000000,
        source_geometry_input=False,earth_patch_inputs=False,complete_author_feature_census=False,
        complete_sea_connection=False,scientific_acceptance=False,novelty_qualified=False,
        stage_schema='22 primitive fields, 100 bytes/cell, uncompressed file checkpoint',
        stages=[dict(name=name,max_seconds=seconds) for name,seconds in (
            ('identity_and_scope_preflight',40),('guard_integration_and_focused_regressions',60),
            ('complete_local_suite',180),('one_candidate',900),('independent_verification',180),
            ('one_review_layout',60),('retention_publication_checks',40),('diagnosis_no_extra_attempt',40))],
        prelaunch=['Author grants this exact request, one attempt/layout and the narrow v2 guard amendment.',
            'Implement explicit release binding; prove default and v1 refusal plus changed request/control/recipe rejection.',
            'Complete fresh local suite, zero unresolved skips; freeze exact final code identities before candidate.',
            'Check all source identities, resources and real feasibility evidence; no new authored overlap.',
            'No constructor if any prerequisite fails; no automatic timeout or failed-terrain retry.'],
        acceptance=['All fixed heights/ports and registered anchor exact.',
            'Every raw cell and both witness forests reach allowed ports with positive physical drops.',
            'Every displacement/cut interval obeyed; no final conditioning raises.',
            'All 22 saved fields and every measurement support cell independently read back.',
            'Report descriptors without widening reference ranges; inspect full frame for stepped or parallel channels.',
            'Novelty remains unqualified until calibrated; this candidate cannot certify full LP production.'],
        evidence=[item(rel) for rel in (
            'ChatGPT/world_model/evidence/fm14/scale_r1/out/FULL_SCALE.json',
            'ChatGPT/world_model/evidence/fm14/scale_r1_owner.result.json',
            'ChatGPT/world_model/evidence/LP_R04_20261025/fmp12/workspace_r1/out/WORKSPACE.json',
            'ChatGPT/world_model/evidence/fp13/graded_controls_r2/out/REPORT.json',
            'ChatGPT/world_model/evidence/ca14/ACCEPTANCE.json',
            'ChatGPT/world_model/evidence/rp14/prepare_r1/out/PROPOSED_PROFILE.json')],
        cost_basis=['Current full local suite owner123.606757s; reserve180s, below author300s cap.',
            'Earlier real candidate178.200468s used a different algorithm and is not a prediction.',
            'Full-frame single flood3.141455s includes compilation; whole owner6.087320s, peak4981506048B with touched caller reserve.',
            'Two stages can invoke up to70 floods; relief/frontier/search cost differs.900s is a bounded planning allocation, not measured full runtime.',
            'Earlier successful independent real verifier41.610s after fixing the unbounded-distance predicate; reserve180s for added fields and forests.',
            'Peak logical publication includes staging/blob hardlink aliases; 2.5GB candidate cap covers two1.186GB names. Disk payload is not doubled by the hardlink.'])
    assert sum(v['max_seconds'] for v in request['stages'])==1500
    (a.out/'NEXT_ROUND_PLAN.json').write_text(json.dumps(request,indent=2)+'\n',encoding='utf-8')
    (a.out/'PREPARATION.json').write_text(json.dumps(dict(passed=True,terrain_identity_verified=True,
        control_identities_verified=True,no_arrays_generated=True,execution_authorized=False,
        plan_sha256=sha(a.out/'NEXT_ROUND_PLAN.json')),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'ERROR.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
