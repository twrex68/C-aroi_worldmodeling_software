"""Audit and locally commit source-only fitting preparation during live erosion."""
import datetime
import json
import subprocess
from plan_carrand_native_assembly_v1 import ROOT, E, read, ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current

T = 'ChatGPT/model_update_review_20261009/tools/'
chain = E+'carrand_continuation_chain_v3/'
plan_ref = ref(E+'carrand_whole_fit_source_plan_v1.json')
proof_ref = ref(E+'carrand_postgrowth_packet_verified_v1.json')
plan, proof = read(plan_ref), read(proof_ref)
assert plan['passed'] and not plan['numerical_execution_admissible']
assert proof['passed'] and proof['inputs']['plan'] == plan_ref
assert not proof['numerical_execution_performed'] and not proof['numerical_equivalence_proven']
assert all(proof['checks'].values())
assert ref(plan['inputs']['driver']['path']) == plan['inputs']['driver']
assert ref(plan['inputs']['adapter']['path']) == plan['inputs']['adapter']
identity = current()
release_ref = ref(chain+'RELEASE_large_native_return_qualification_v1.json')
release = read(release_ref)
assert release['controller_pid'] == identity['pid'] and release['creation_filetime'] == identity['creation_filetime']
results = sorted((ROOT/chain).glob('JOB_*_RESULT.json'))
last_ref = ref(results[-1].relative_to(ROOT).as_posix())
last = read(last_ref)
assert last['passed'] and last['initial_region'] == 121 and last['completed_steps'] >= 211
step = last['completed_steps']
sources = [T+n for n in (
    'read_carrand_source_slice_v1.py', 'carrand_original_postgrowth_v1.py',
    'inspect_carrand_postgrowth_packet_v1.py', 'repair_carrand_postgrowth_packet_v1.py',
    'plan_carrand_whole_fit_v1.py', 'verify_carrand_postgrowth_packet_v1.py',
    'record_carrand_whole_fit_preparation_v1.py')]
for path in sources:
    compile((ROOT/path).read_text(encoding='utf-8'), path, 'exec')
docs = ['ChatGPT/world_model/'+n for n in (
    'README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md',
    'CARRAND_RELIEF_METHOD.md', 'RUN_CONTROL.md', 'SARAL_INTEGRATION_AUDIT_2026-10-11.md')]
old = 'Region121 has completed210/600 steps; chainv3 is held before211 until its matching committed release.'
new = f'Contract117 was committed and released; Region 121 has completed {step}/600 steps at the saved observation. Later immutable job receipts govern live progress.'
changes = {}
for path in docs[:4]:
    data = (ROOT/path).read_bytes().decode('utf-8')
    assert data.count(old) == 1
    data = data.replace(old, new)
    if path.endswith('HANDOFF_CARRAND_PILOT.md'):
        a = 'Controller21708 / FILETIME134366516296682302 is held before Region121211.'
        b = f'Controller 21708 / FILETIME 134366516296682302 resumed at 211 and has completed through {step} at the saved observation.'
        assert data.count(a) == 1
        data = data.replace(a, b)
        a = 'Final delivery/local commit precedes RELEASE_large_native_return_qualification_v1.'
        assert data.count(a) == 1
        data = data.replace(a, 'Final delivery and local commit passed; RELEASE_large_native_return_qualification_v1 was committed and continuation observed.')
        data += '''

## 16 October: original whole-fitting source prepared during continued erosion

Contract117 remains the numerical milestone. SI-299 and evidence/carrand_whole_fit_source_plan_v1.json bind the complete original post-growth sequence: 61 enclosing-body statements in 13 ordered stages, plus 16 transitive driver helpers. The staged adapter retains every arithmetic operation and branch, changing only the nested summit counter's explicit scope declaration for a private execution namespace. Independent AST comparison passes seven structural checks. This is not a numerical equivalence proof or permission to run partial surfaces as finished terrain.

The bound operands cover all 55 fitting groups and 5,300,166 core cells, 556,183 plateau-following cells and 18,664 plateau-hill cells. Preserve the original 15 km group spread, 10 km follower propagation and the active 30 km global block adjustment for groups 40004 and 40005. Complete global components, pass records, held context and the composed texture support remain necessary; a crop must not redefine identities, group statistics or coordinate origin.

After four terminal native returns and complete ownership assembly, assemble and verify the actual fitting state, qualify the staged scope adapter numerically against the original enclosing function, measure bounded memory/time/output, then execute the original fitting sequence with independent terrain gates. Source preparation has not run fits, downstream integration or hydrology. Continue the live controller unchanged.
'''
    changes[path] = data
audit = f'''

## SI-299: original whole-fitting source packet and operand bindings prepared

Contract117 was committed as 6a7515048946e653e09d90115e358a6974da98ff and its boundary release as 5104bab728a39532011d2eedf2ca2af33a6e56e1. Controller 21708 / FILETIME 134366516296682302 resumed at 211 and remains live. Immutable result {last_ref['path']} records Region 121 through step {step}/600. No auxiliary numerical job was launched during this source work; the running controller, pinned driver, policyv4 and terrain arrays are unchanged.

The complete original post-growth suffix is now extracted into a staged private-namespace packet: 61 enclosing-body statements, 13 ordered stages, and 16 transitive driver helper identities. The order remains raw snapshot, range envelopes, nearest-range margins, upland groups and followers, lone setup/deferment, ordinary hills, plateau hills, pass approaches, lone prominence/cones, soft ceilings and held cells, pass ramps, guarded texture, and actual SARAL.restore. All original branches remain in source. The only scope adaptation changes the nested lone_fit counter declaration from nonlocal n_sec to global n_sec in the private execution namespace; numerical operations and source locations are unchanged. This namespace must be private per execution and must not leak state between jobs.

The independent verifier reconstructs the original main-body slice directly and reverses only that explicit declaration. It compares every AST field and location, compiles both the original enclosing-function form and the adapted namespace form, and rejects dynamic scope introspection. Seven structural checks pass. These checks prove source structure, not numerical equivalence: the actual state bindings, original helper environments, complete-input numerical comparison, memory and final terrain gates are still required before production fitting.

The saved operand bindings are the previously verified 55 complete groups / 5,300,166 core cells, 556,183 follower cells and 18,664 plateau-hill cells. They retain the original 15 km spread (29-pixel finite radius), 10 km follower operator (20-pixel radius), and selected type counts 4,174,079 fjord, 1,125,713 lone-cluster, 374 island and zero canyon-upland cells. The inherited hill-headroom option is margin=150;sloc=30; groups 40004 and 40005 require complete-group statistics on the sheet's global 30 km block grid. This is existing numerical behavior, not a new terrain decision. The original small-cell and extra fjord-detail branches remain inactive for this LP configuration; all approved peak, hill, pass, lone and guarded-texture flags remain enabled. Legacy inherited workers=14 is provenance, not execution authority; policyv4 still governs serial work.

The first source-inspection attempt stopped at an overly strict assertion that the suffix contains no imports. The original optional type-4 canyon branch contains from scipy.interpolate import PchipInterpolator at line 3477. The failed adapter source/hash and observed exception are retained in evidence/carrand_postgrowth_packet_failure_v1.json. The corrected extractor preserves and checks that exact statement; parsing and compilation do not execute it. No numerical defect or geography change is inferred from this inspection failure.

The source plan keeps numerical_execution_admissible=false. Four terminal returns, full ownership assembly, actual prepared/held state, complete component and pass context, adapter numerical qualification and resource measurements remain explicit gates. Replacing native coordinates, full reductions or outside-crop terrain with local approximations is not authorized by this preparation. The original driver byte hash and normalized source-text hash are recorded separately; CRLF normalization for Python parsing is not a file mutation.

Catalogue65 remains the verified 7,030-asset snapshot at the preceding numerical milestone. Later controller checkpoints remain on disk for the next substantive preservation audit. This source/metadata-only preparation does not justify repeating the full asset read or claiming new terrain completion. Whole fitting, integrated review, catchments, forcing and connected hydraulics remain unfinished; the goal stays active.
'''
for path, note in ((docs[-1],audit), (docs[-2],f'''

## 16 October: whole-fitting source preparation while chain v3 runs

Contract117 was committed and released. Region 121 completed through {step}/600 at the saved observation. SI-299 records the original 13-stage fitting packet, seven independent structural checks and the retained source-inspection failure/fix. No auxiliary numerical job ran. Continue live erosion; after terminal returns and complete assembly, qualify actual fitting state and numerical scope equivalence under unchanged policyv4. The source-only plan cannot admit unfinished checkpoints.
''')):
    changes[path] = (ROOT/path).read_bytes().decode('utf-8') + note
# Validate all expected edits before publishing any document change.
for path, data in changes.items():
    (ROOT/path).write_bytes(data.encode('utf-8'))
selected = sources + [plan_ref['path'], proof_ref['path'], E+'carrand_postgrowth_packet_failure_v1.json'] + docs
delivery = E+'carrand_whole_fit_source_preparation_v1.json'
save(delivery, dict(schema='carrand-whole-fit-source-preparation-v1',passed=True,
    written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),controller=identity,
    last_complete=last_ref,release=release_ref,files=[ref(p) for p in selected],
    source_structural_verification=proof_ref,numerical_work_performed=False,
    whole_fits_complete=False,audit='SI-299'))
selected.append(delivery)


def git(*args):
    return subprocess.run(['git',*args],cwd=ROOT,capture_output=True,check=True).stdout


assert git('branch','--show-current').decode().strip()=='codex/carrand-input-inventory-20261010'
assert not git('diff','--cached','--name-only','-z')
git('add','--',*selected)
staged={p.decode('utf-8') for p in git('diff','--cached','--name-only','-z').split(b'\0') if p}
assert staged==set(selected)
git('-c','core.whitespace=cr-at-eol','diff','--cached','--check')
git('commit','-q','-m','Prepare original Carrand whole-fitting sequence and verified operand bindings')
print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),files=len(selected),
                     latest_completed_region121_step=step,audit='SI-299',numerical_work_performed=False)))
