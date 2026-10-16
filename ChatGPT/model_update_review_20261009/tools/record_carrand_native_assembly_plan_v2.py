"""Record and locally commit assembly preparation while erosion continues.

Only immutable planning files and the six maintained documents are staged.
Live controller outputs remain on disk for their next numerical milestone.
"""
import datetime
import json
import subprocess
from pathlib import Path
from plan_carrand_native_assembly_v1 import ROOT, E, read, ref
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current

T = 'ChatGPT/model_update_review_20261009/tools/'
P = 'ChatGPT/world_model/profiles/'
chain = E+'carrand_continuation_chain_v3/'
plan_ref = ref(E+'carrand_native_assembly_plan_v1.json')
check_ref = ref(E+'carrand_native_assembly_admission_v1.json')
plan, check = read(plan_ref), read(check_ref)
assert plan['passed'] and not plan['assembly_admissible']
assert check['passed'] and check['assembly_plan'] == plan_ref
for row in check['checks']:
    assert ref(row['worker']['path']) == row['worker'] and row['no_array_access']
identity = current()
release_ref = ref(chain+'RELEASE_texture_working_growth_v1.json')
release = read(release_ref)
assert release['controller_pid'] == identity['pid']
assert release['creation_filetime'] == identity['creation_filetime']
results = sorted((ROOT / chain).glob('JOB_*_RESULT.json'))
latest_ref = ref(results[-1].relative_to(ROOT).as_posix())
latest = read(latest_ref)
assert latest['passed'] and latest['initial_region'] == 121 and latest['completed_steps'] >= 167
step = latest['completed_steps']
source_paths = [T+n for n in (
    'inspect_carrand_assembly_inputs_v1.py', 'plan_carrand_native_assembly_v1.py',
    'assemble_carrand_owned_native_v1.py', 'verify_carrand_owned_native_v1.py',
    'check_carrand_assembly_admission_v1.py', 'record_carrand_native_assembly_plan_v1.py',
    'prepare_carrand_assembly_record_v2.py', 'record_carrand_native_assembly_plan_v2.py')]
for path in source_paths:
    compile((ROOT/path).read_text(encoding='utf-8'), path, 'exec')
old = 'Region 121 completed step 166 and chain v3 is held before 167 at HOLD_texture_working_growth_v1 until its matching release.'
new = f'The milestone is committed and chain v3 has resumed; Region 121 completed step {step} at this saved observation. Later immutable job receipts govern live progress.'
docs = ['ChatGPT/world_model/'+n for n in (
    'README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md',
    'CARRAND_RELIEF_METHOD.md', 'RUN_CONTROL.md', 'SARAL_INTEGRATION_AUDIT_2026-10-11.md')]
for path in docs[:4]:
    data = (ROOT/path).read_bytes().decode('utf-8')
    assert data.count(old) == 1
    data = data.replace(old, new)
    if path.endswith('HANDOFF_CARRAND_PILOT.md'):
        prior = 'Controller21708 / FILETIME134366516296682302 is held before Region121167.'
        assert data.count(prior) == 1
        data = data.replace(prior, f'Controller21708 / FILETIME134366516296682302 resumed at167 and completed through{step} at this saved observation.')
        prior = 'Final delivery/commit precedes RELEASE_texture_working_growth_v1.'
        assert data.count(prior) == 1
        data = data.replace(prior, 'Final delivery and local commits passed; RELEASE_texture_working_growth_v1 was published and actual continuation observed.')
        data += '''

## 16 October: native assembly staged while larger erosion continues

Contract116 remains the numerical milestone. The metadata plan at evidence/carrand_native_assembly_plan_v1.json binds all126 required regional preparations,7,098,556 original owned native cells and every completed return. The122 completed regions cover716,394 cells; regions4 (northern),12,121 and143 still need terminal native returns. Regional counts are not an area or project completion percentage.

The new assemble_carrand_owned_native_v1.py and verify_carrand_owned_native_v1.py workers are staged, not numerically qualified. Their actual entry gates reject the incomplete inventory before array access, as recorded in evidence/carrand_native_assembly_admission_v1.json. After all four terminal returns and their independent proofs, refresh the plan, bind a normal serial bounded profile, run full assembly and its fresh-process verifier, then continue whole fitting. Never change assembly_admissible by hand or feed partial checkpoints. The sparse vector preserves original float32 heights only at owned cells; source arrays supply unowned/protected context. SI-297 records scope and limitations.
'''
    (ROOT/path).write_bytes(data.encode('utf-8'))
note = f'''

## SI-297: complete native ownership assembly prepared, admission held by missing terminal returns

The contract116 milestone passed final metadata verification and was committed locally as a0e0404bf8f37e2e638520bd0bf80cdd7b14e826. Its exact boundary release was committed as c4e237d913d884f444d9fea1b5c0ad4a80d128c8. Controller21708 / FILETIME134366516296682302 resumed at167; immutable result {latest_ref['path']} records Region121 through{step}. The main controller remains live and no numerical auxiliary job was launched for this preparation.

The new metadata-only assembly planner follows every independently verified return batch, checks reference hashes, original preparation identity, ownership counts and return-proof bindings, and matches the combined original67 plus additional59 preparations. It finds126 required regions and7,098,556 owned native cells. Completed122 regions cover716,394 cells; the6,382,162 pending cells belong to regions4 (northern),12,121 and143. This confirms why122/126 is not a useful area or overall completion percentage. No missing height or unfinished checkpoint is substituted.

The staged producer will concatenate only original owned native samples, sort global indices, reject overlaps, and retain float32 heights exactly. It checks every original preparation mask, protected-cell exclusion, return-proof identity and present shore minimum. The independent verifier gathers the complete sorted vector against each original mask and terminal native array, including bit-exact heights, restored heights, ownership identity and no extra cells. The planned three vectors require99,379,784 uncompressed data bytes, before container/metadata overhead; actual bounded memory/time/output must still be measured. Unowned or held context is not fabricated or zero-filled and remains in preserved sources. Whole fits and later terrain stages are separate.

Both real worker bodies passed syntax checks and rejected the current incomplete plan at their explicit admission statement before any NumPy or array access. The admission harness uses actual current missing-region metadata and an array-access sentinel; it does not run numerical assembly and does not qualify the complete-input path. After the four terminal native returns are independently verified, regenerate a fresh immutable plan and run both workers through the normal bounded launcher, serially at an acknowledged boundary. This source preparation does not alter the running controller or any source it pins.

The northern per-step float64-direct floor check was reviewed while preparing the terminal-return boundary. This is the already-recorded SI-190 omission, resolved by the original dtype-sequence limiting-surface proof: all1,555 native floors pass, minimum clearance0.00994873046875m. No new numerical defect or source change is inferred; actual terminal native return still must use the original float32 delivery and independent full-array verification.

The first recorder stopped before writing documents or staging files because it used the held-boundary identity key controller_pid on the live observer, whose key is pid. The fresh v2 recorder corrects that metadata lookup; the failed source is retained. No numerical worker, array or controller state was changed.

All new work here is small metadata and staged source. Catalogue64 remains the verified asset snapshot through the preceding held milestone; new live large-region checkpoints are retained and enter the next catalogue. No second full asset audit was run merely for this nonnumerical preparation. Full terrain integration, visual review, hydrology and reuse validation remain unfinished; the goal stays active.
'''
with (ROOT/docs[-1]).open('ab') as stream:
    stream.write(note.encode('utf-8'))
with (ROOT/docs[-2]).open('ab') as stream:
    stream.write((f'\n\n## 16 October: assembly preparation during live growth\n\nContract116 was committed and released; Region121 completed through{step} at the saved observation. All126 preparations are bound by the assembly plan. Four terminal native returns remain. Both staged assembly workers reject incomplete input before array access; no additional numerical job ran. Continue chainv3 unchanged, then complete native returns, refresh the plan and run bounded assembly plus independent verification. See SI-297.\n').encode('utf-8'))
delivery_path = E+'carrand_native_assembly_preparation_v1.json'
selected = source_paths + [plan_ref['path'], check_ref['path']] + docs
save(delivery_path, dict(schema='carrand-native-assembly-preparation-v1',
    written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), passed=True,
    scope='Source and metadata preparation only; complete-input numerical execution remains pending.',
    controller=identity, last_complete=latest_ref, release=release_ref,
    files=[ref(path) for path in selected], numerical_assembly_executed=False))
selected.append(delivery_path)


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, check=True).stdout


assert git('branch', '--show-current').decode().strip() == 'codex/carrand-input-inventory-20261010'
assert not git('diff', '--cached', '--name-only', '-z')
git('add', '--', *selected)
staged = {p.decode('utf-8') for p in git('diff', '--cached', '--name-only', '-z').split(b'\0') if p}
assert staged == set(selected)
git('-c', 'core.whitespace=cr-at-eol', 'diff', '--cached', '--check')
git('commit', '-q', '-m', 'Stage complete Carrand native ownership assembly behind terminal-return gates')
print(json.dumps(dict(commit=git('rev-parse', 'HEAD').decode().strip(), files=len(selected),
    latest_completed_region121_step=step, assembly_admissible=False, audit='SI-297')))
