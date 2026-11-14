"""Bind the fresh local pass and prepare one explicit, unapproved real test."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,runpy
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
runpy.run_path(str(D/'check_test_scope.py'))
current=read(D/'checks_r1/out/TESTS.json');owner=read(D/'checks_r1_owner.result.json')
assert current['passed'] and current['tests_run']==421 and not current['skipped']
assert owner['exit_code']==0 and owner['accounting']['active_processes']==0
assert read(D/'pooling_r1/out/VERIFY.json')['passed'] and read(D/'focused_r1/out/FOCUSED.json')['passed']
def bodies(path):
    result={}
    for node in ast.parse(path.read_text(encoding='utf-8')).body:
        if isinstance(node,ast.FunctionDef):
            if node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):
                node.body=node.body[1:]
            result[node.name]=ast.dump(node)
    return result
prototype=bodies(D/'pooling_prototype.py');production=bodies(R/'ChatGPT/world_model/drainage_contracts.py')
assert all(production[k]==v for k,v in prototype.items())
save(D/'INTEGRATION_PROOF.json',dict(passed=True,prototype_bodies_match_production=True,
    excluded_from_ast_comparison='docstrings and comments only',functions=list(prototype),
    production_sha256=sha(R/'ChatGPT/world_model/drainage_contracts.py'),prototype_sha256=sha(D/'pooling_prototype.py'),
    constructor_default_bit_exact=True,explicit_recipe_required=True,source= 'focused_r1/out/FOCUSED.json'))
snapshot=read(D/'TEST_INPUTS.json');stamp=datetime.now(timezone.utc).isoformat()
paths=[D/'TEST_INPUTS.json',D/'INTEGRATION_PROOF.json',D/'SELECTION_DESIGN.md',D/'pooling_prototype.py']
for pattern in ('*_owner.start.json','*_owner.result.json','*/out/*.json','*/out/*LOG.txt','*/out/TEST_PROGRESS.txt'):
    paths.extend(sorted(D.glob(pattern)))
attp=R/'ChatGPT/world_model/attestations/20261114_ib14_local.json'
att=dict(schema='local-test-attestation-v1',written_utc=stamp,attested_by='Codex integrating session',
    tested_source_revision=None,source_base_revision=snapshot['source_base_revision'],source_committed_before_run=False,
    source_identity_authority='Exact pre-run file hashes and complete file set, checked after testing and commit.',
    suite=current['suite'],passed=True,tests_run=421,failures=0,errors=0,skips=[],
    dependency_preflight_passed=current['dependency_preflight_passed'],required_dependencies=current['required_dependencies'],
    python=current['python'],platform=current['platform'],suite_seconds=current['seconds'],owner_seconds=owner['elapsed_seconds'],
    limits=read(D/'checks_r1_owner.start.json')['limits'],test_sources=current['test_sources'],
    source_identity=dict(snapshot_captured_before_run=True,all_recorded_input_hashes_match_after_run=True,
        input_files=len(snapshot['files']),file_set_unchanged=True,pathspecs=snapshot['pathspecs']),
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(set(paths))],
    full_suite_rerun=True,hosted_ci_used=False,production_acceptance=False,scientific_acceptance=False,new_layouts=0,new_terrain_attempts=0,
    limits_of_claim=['43 small independent solver comparisons and one abstract262144-node forest verify the selection algorithm.',
        'Six integrated regressions cover defaults, exact constraints, stored readback/resume and explicit recipe/code custody.',
        'The 33x33 fixture improves request error/bias/median slope, not every measure of variation.',
        'No new real terrain, morphology acceptance, qualified bank, marine terrain or full LP release.'])
save(attp,att)
prior=read(R/'ChatGPT/world_model/evidence/ft14/preflight_r1/out/PROFILE.json')
request=read(R/prior['authority']['request']['path'])
from world_model.district_carver import REAL_L2_BOUNDED_CODE_PATHS
request={k:request[k] for k in ('schema','world','scope','metric_frame','main_cells','chart_shape','chart_cells',
    'profile','controls','interface_verification','scalar_measurements','measurement_verification','terrain','support',
    'raw_stage_bytes','journal_blob_cap_bytes','requested_guard_amendment','worker_memory_bytes','project_memory_ceiling_bytes',
    'cpu_count','numerical_threads','require_available_host_memory_bytes','min_free_disk_bytes','serial_owners',
    'layout_max_pixels','layout_max_bytes','source_geometry_input','earth_patch_inputs','complete_author_feature_census',
    'complete_sea_connection','scientific_acceptance','novelty_qualified','stage_schema','acceptance','recipe')}
request.update(status='PROPOSED_NOT_APPROVED',execution_authorized=False,
    additional_owned_seconds_requested=0,additional_output_bytes_requested=0,
    additional_terrain_attempts_requested=1,additional_layouts_requested=1,
    total_owned_envelope_seconds=500,reserved_existing_seconds=500,reserved_existing_output_bytes=1300000000,
    existing_output_reservation_bytes=1300000000,generation_logical_output_cap_bytes=1250000000,
    generation_wall_seconds=420,automatic_retries=0,automatic_retry=False,replacement_layout=False,
    expected_code={rel:sha(R/rel) for rel in REAL_L2_BOUNDED_CODE_PATHS},
    current_local_attestation=dict(path=attp.relative_to(R).as_posix(),sha256=sha(attp)),
    source_snapshot=dict(path=(D/'TEST_INPUTS.json').relative_to(R).as_posix(),sha256=sha(D/'TEST_INPUTS.json')),
    stages=[dict(name=name,max_seconds=seconds) for name,seconds in (
        ('identity_and_available_memory_preflight',10),('one_candidate',420),('independent_verification',45),('one_review',20),('retention_close',5))],
    baseline=dict(attempt=19,record='ChatGPT/world_model/FULL_FRAME_DRAINAGE_RETRY_2026-11-14.md',
        owner_seconds=323.3161561,peak_job_memory_bytes=5070622720,raw_retained_bytes=1186418100),
    selection_memory=dict(named_extra_bytes_upper_bound=72*11864181+256,complete_process_memory_bound=False,
        job_limit_bytes=16*1024**3,minimum_available_host_bytes=24*1024**3,cpus=4),
    pass_conditions=['Exact fixed controls, all raw drainage, every witness drop and all local cut/displacement bounds pass.',
        'Unchanged reference ranges pass and the one review shows no systematic stepped or parallel drainage.',
        'Mean displacement, demeaned variation and initialization slope are reported separately; RMS alone is not retained detail.',
        'Novelty and full LP bank/marine/shoreline requirements remain separate holds.'],
    failure_action='Retain failed outputs, account actual usage and stop. No automatic terrain retry or wider targets.',
    cost_basis=['The previous complete frame took323.3161561 seconds. The420-second candidate cap includes96.68 seconds of headroom; it is not a runtime promise.',
        'Named selection workspace plus return adds at most854221288 bytes before caller/runtime overlap; the existing16GiB owner cap is retained.',
        'Prior independent verification took32.78 seconds and rendering7.52 seconds; reserve45 and20 seconds respectively.',
        'The saved schema is unchanged at1186418100 raw bytes. Reserve1.3GB total including owner caches, checks and the single layout.',
        'Only one candidate is authorized if this proposal is approved. A timeout is retained and does not release a retry.'],
    prelaunch=['A fresh author receipt must bind this new method and this exact request, one terrain attempt and one review layout.',
        'Carry the421-test local pass only while every captured input identity and the full file set match.',
        'Recheck unchanged controls, source targets, seed, bounds, available host memory, free disk and both remaining budgets.',
        'Full LP and legacy route holds remain. The previous attempt/layout allowance is exhausted.'],
    interpretation='One inland morphology test of an explicit new selector; no approval of the full LP plate or scientific acceptance.')
request['recipe']=dict(request['recipe'],connectivity=dict(request['recipe']['connectivity'],method='bounded_l2_witness'))
save(D/'NEXT_ROUND_PLAN.json',request)
save(D/'DESIGN_REVIEW.json',dict(review='Read-only independent design and code review by the narrowly scoped selection_review runner',
    numerical_jobs_run_by_reviewer=False,actionable_code_findings=[],
    findings=['Keep original target sums; clipping targets before fitting changes the objective.',
        'Pool minimum frontier child first; arbitrary pooling order is wrong on trees.',
        'Closed bounds and singleton controls permit bounded block minimization; separate roots stay independent.',
        'Explicit float32 conversion and final invariant checks distinguish the continuous fit from a representable optimum.',
        'Current default path, explicit method/code custody and unchanged authority checks were inspected.'],
    limitations=['Reviewer did not execute tests or independently reproduce numeric cases.',
        'Real terrain performance and morphology remain unverified.']))
print(json.dumps(dict(passed=True,tests=421,input_files=len(snapshot['files']),next_proposal_seconds=500)))
