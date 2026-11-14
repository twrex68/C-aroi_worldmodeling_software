"""Bind fresh complete tests and analytical memory evidence; retain prior failures."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def replace(p,old,new):
    raw=p.read_bytes();old=old.encode();new=new.encode()
    if b'\r\n' in raw:new=new.replace(b'\n',b'\r\n')
    assert raw.count(old)==1,p
    p.write_bytes(raw.replace(old,new))
subprocess.run([str(R/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(D/'check_test_scope.py')],check=True,cwd=R)
t=read(D/'checks_r1/out/TESTS.json');owner=read(D/'checks_r1_owner.result.json');start=read(D/'checks_r1_owner.start.json')
assert t['passed'] and t['tests_run']==413 and not t['skipped'] and not t['failures'] and not t['errors']
assert owner['exit_code']==0 and owner['accounting']['active_processes']==0
mem=[read(D/(name+'/out/MEMORY.json')) for name in ('memory_r1','memory_bracket_r1')]
assert all(v['passed'] and not v['terrain_candidate_saved'] and not v['full_size_measured'] for v in mem)
assert mem[0]['flood_entries']==4 and mem[1]['flood_entries']>4 and mem[1]['search_iterations']==dict(initial_witness=32,witness=32)
for report in mem:
    for rel,digest in report['code'].items():assert sha(R/rel)==digest,rel
snapshot=read(D/'TEST_INPUTS_BEFORE.json');stamp=datetime.now(timezone.utc).isoformat()
helper='v3_new_world/modeling/scripts/l3_plains_stage_v141.py'
assert any(v['path']==helper and v['sha256']==sha(R/helper) for v in snapshot['files'])
save(D/'INTEGRITY_REVIEW.json',dict(written_utc=stamp,full_dependency_closure=False,full_size_hold_preserved=True,
    profile_binding_followup=dict(path=helper,sha256=sha(R/helper),current_full_test_snapshot_binds_identity=True,
        issue='REAL_BOUNDED_CODE_PATHS does not explicitly list the v141 helper called by authority validation and descriptor v5.',
        disposition='Add the helper to the explicit profile binding and add mutation-refusal coverage before releasing a full-size v2 profile.'),
    memory_followup='Call/return census and named flood allocation are not a whole-producer/native-workspace upper bound; full-size measurement remains open.',
    production_ready=False,new_source_admissions=0))
paths=[D/x for x in ('APPROVAL.json','TEST_INPUTS_BEFORE.json','checks_r1/out/TESTS.json','checks_r1/out/TEST_LOG.txt',
    'checks_r1/out/TEST_PROGRESS.txt','checks_r1/out/VALIDATOR.json','checks_r1_owner.result.json','checks_r1_owner.start.json',
    'memory_r1/out/MEMORY.json','memory_r1_owner.result.json','BRACKET_PROBE_PLAN.json','memory_bracket_r1/out/MEMORY.json',
    'memory_bracket_r1_owner.result.json','INTEGRITY_REVIEW.json')]
att=dict(schema='local-test-attestation-v1',written_utc=stamp,attested_by='Codex integrating session',
    tested_source_revision=snapshot['tested_revision'],suite=t['suite'],passed=True,tests_run=t['tests_run'],failures=0,errors=0,skips=[],
    dependency_preflight_passed=t['dependency_preflight_passed'],required_dependencies=t['required_dependencies'],
    python=t['python'],platform=t['platform'],suite_seconds=t['seconds'],owner_seconds=owner['elapsed_seconds'],
    limits=start['limits'],run_started_utc=start['written_utc'],run_closed_utc=owner['written_utc'],
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],
    test_sources=t['test_sources'],source_identity=dict(snapshot_captured_before_run=True,all_recorded_input_hashes_match_after_run=True,
        input_files=len(snapshot['files']),file_set_unchanged=True,pathspecs=snapshot['pathspecs']),
    full_suite_rerun=True,evidence_only_carry_forward=False,hosted_ci_used=False,production_acceptance=False,scientific_source_admission=False,
    prior_incomplete_record='ChatGPT/world_model/attestations/20261114_si14_incomplete.json',
    limits_of_claim=['Fresh complete Windows pass; no new Linux or clean-clone claim. Earlier si14 timeouts remain retained.',
        'Scoped requested-path route, raw drainage, custody, stored publication/resume and full-size refusal tested on temporary analytical fixtures.',
        'Both memory probes pass; linear visible-array projections and named allocations do not establish full-size runtime or a complete memory upper bound.',
        'The v141 helper is bound by the full test snapshot but still needs explicit inclusion in the v2 per-profile binding before full-size release.',
        'No saved terrain attempt, layout, source admission or full LP release. Accepted rr14 component judgment remains closed.'])
save(R/'ChatGPT/world_model/attestations/20261114_sv14_local.json',att)
small,branch=[v['full_size_projection']['flood_entry_visible_plus_named_kernel_bytes'] for v in mem]
record=R/'ChatGPT/world_model/SCOPED_INTEGRATION_VALIDATION_2026-11-14.md'
assert not record.exists()
record.write_text(f'''# Scoped integration validation and memory evidence

The unchanged si14 implementation now passes the complete local Windows suite: **413 tests, zero skips**, with the required Clarabel import. The software publication hold is cleared for this checked engineering increment. Full-size terrain construction remains held, and no real terrain attempt, layout, source admission or new scientific acceptance occurred. The author-approved 200 seconds were credited once; the earlier two timeouts remain intact.

REUSE CHECK: existing v5 suite, owned-process controller, v143 algorithm, v144 scoped entry, descriptor v5 and file checkpoint journal. The progress worker adds only a flushed copy of normal unittest output. The numerical source was unchanged throughout this pass; all **{len(snapshot['files']):,} input identities and the exact file set** match. [Local attestation](attestations/20261114_sv14_local.json).

## Verified software behavior

The three new regressions complete successfully. They check exact agreement between the accepted algorithm and its scoped constructor, invalid limits, all-cell raw drainage, fixed controls, zero final conditioning raises, all 22 uncompressed retained fields, journal resume, denied approval and refusal of the full-size request before any constructor/output. Historical routes remain covered by the complete suite. The corrected full-inland checkpoint budget is **1,186,483,636 bytes**, including 65,536 bytes of archive headroom; the new route validates every field name, shape and dtype before writing.

The suite took **{t['seconds']:.6f} seconds**; its owned job took **{owner['elapsed_seconds']:.6f} seconds**, including startup/imports and shutdown. The earlier 120-second allocation was too close to the actual whole-job duration. That timeout was not evidence of a numerical failure. The earlier buffered report provides no completed-test count; this pass does not rewrite it as successful. Future allocations should use whole-job timing and retain headroom, within the author's 300-second maximum.

## Memory findings and limits

Both probes use temporary 121 by 121 analytical fixtures, independently check all 14,641 cells for raw receiving reachability, and preserve fixed controls and the cut bound. They save only diagnostics. The first fixture made four floods and did not exercise search-certificate overlap. The bounded follow-up increased requested relief while retaining the same hard displacement/cut limits, completing **32 search iterations in each stage** and **{mem[1]['flood_entries']} flood entries**. It also included the called v141 geometry helper in the observed files. This follow-up used existing approved resources and changed no production code or tests.

Deduplicated visible arrays at Python call/return boundaries project linearly to **{mem[1]['full_size_projection']['visible_call_return_bytes']:,} bytes** on the 11,864,181-cell inland frame. Visible flood-entry callers plus the separately counted 141 bytes/cell of named flood allocations project to **{branch:,} bytes**, compared with **{small:,} bytes** in the gentle fixture. The **{branch-small:,}-byte difference** equals 32 bytes per full-size cell, exposing the retained search-certificate overlap missed by the first probe.

These are planning quantities, not measured full-size RSS or a complete upper bound. Between-call expression temporaries, unobserved objects, native tree/FFT/filter/descriptor workspaces, runtime/compiler and publication, and different real frontier populations remain outside the census. The global 32 GiB memory ceiling and earlier 16 GiB full-run allocation are unchanged; these small jobs used 4 GiB limits. No additional memory or storage allowance is requested for this completed pass.

## Remaining preflight work

The [integrity review](evidence/sv14/INTEGRITY_REVIEW.json) identifies a specific dependency-binding follow-up: real-unit v2's explicit code list should include `l3_plains_stage_v141.py`, which its authority validator and descriptor consumer call. The full 10,945-file test snapshot already binds that exact helper; the per-profile list does not yet provide complete dependency closure. Add the explicit identity and a changed-helper refusal regression before releasing a full-size profile. The adapter already reports incomplete dependency closure and retains its full-size construction hold. This report does not claim production readiness.

Next complete that binding and measure representative full-size native workspace/runtime within the existing 32 GiB project ceiling, then prepare an exact full-size candidate/review proposal after the required scientific gates. Missing banks, broader morphology/novelty, receiving/marine/export and the hydrology/climate refinement cycle remain separate. The accepted rr14 component judgment is not reopened. No additional resource approval is requested for the completed validation pass.

Wall-clock: pending close.
''',encoding='utf-8')
replace(R/'README.md','Validation is incomplete after local test timeouts; the changes are not released and the full-size construction hold remains.',
    'The [completed validation](ChatGPT/world_model/SCOPED_INTEGRATION_VALIDATION_2026-11-14.md) now passes 413 local tests with zero skips. Both analytical memory probes pass, including iterative-search overlap; their approximately 4.95 GB full-frame planning projection is not a complete memory bound. Explicit v141 dependency binding and full-size workspace/runtime checks remain before release; the construction hold stays active.')
replace(R/'README.md','The latest Windows run passes 410 tests with zero skips;','The latest Windows run passes 413 tests with zero skips;')
replace(R/'ChatGPT/world_model/attestations/README.md',
    'Current validation: [14 November si14 incomplete record](20261114_si14_incomplete.json). The changed scoped integration has no complete local pass: the full run and focused diagnostic timed out. Publication is held. The earlier 410-test pass does not cover these changed inputs.',
    'Current evidence: [14 November sv14 complete local pass](20261114_sv14_local.json), 413 tests with zero skips on the unchanged scoped-integration source. Both analytical memory checks pass. All 10,945 input identities and the file set match. Full-size release and complete per-profile dependency closure remain open.\n\nRetained prior failure: [14 November si14 incomplete record](20261114_si14_incomplete.json), preserving the earlier full/focused timeouts without a passing claim.')
replace(R/'ChatGPT/world_model/TESTING.md',
    'Its si14 execution is incomplete after timeouts; no pass is claimed for this changed source. The 410-test pass predates this integration. The prepared next run uses the same v5 suite with a flushed progress copy, preserving diagnostics if interrupted.',
    'After the retained si14 timeouts, the unchanged source passes all 413 tests in sv14, including these three regressions. The same v5 suite used a flushed progress copy. The pass covers the tested behavior; explicit v141 helper binding and full-size memory/runtime readiness remain open.')
(D/'PR_BODY.md').write_text(f'''Connect the accepted requested-path algorithm to the registered-frame adapter through v144, retaining historical routes and the full-size construction hold. The v2 route uses physical descriptors and stored journal publication/resume, budgets all 22 fields at 100 bytes/cell plus archive headroom, and checks actual field layout before writing.

Validation: 413 local Windows tests pass with zero skips ({t['seconds']:.2f} suite seconds); all 10,945 source identities and the file set match. Three new regressions cover exact algorithm agreement, custody/raw drainage, stored fields/resume, authority and full-size refusal. Earlier full/focused timeouts remain retained; hosted tests were not used.

Both analytical memory probes pass, including 32 search iterations in each stage. Visible caller arrays plus named flood allocations project to 4.95 GB for the inland frame, not a complete peak-memory or runtime certification. The explicit per-profile list still needs the called v141 helper and mutation-refusal coverage before full-size release; its identity is covered by the complete test snapshot. No saved terrain, layout, source admission or production release.
''',encoding='utf-8')
print(json.dumps(dict(tests=413,skips=0,inputs=len(snapshot['files']),flood_entries=mem[1]['flood_entries'],projection_bytes=branch)))
