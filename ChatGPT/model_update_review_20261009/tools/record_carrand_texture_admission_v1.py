"""Record complete original small returns and admitted additional source data."""
import copy
import datetime
import re
from prepare_carrand_region143_context_v3 import ROOT, P, E, read, ref, passed
from carrand_durable_metadata_v1 import save

hold = 'texture_admission_v1'
ack_path = E+'carrand_continuation_chain_v2/ACK_'+hold+'.json'
ack = read(ack_path)
assert ack['controller_pid']==21780 and not ack['worker_active']
assert ack['next_task']['region']==121 and ack['next_task']['step']==115
assert not (ROOT/E/('carrand_continuation_chain_v2/RELEASE_'+hold+'.json')).exists()
stems = ('carrand_texture_admission_dependencies_v1', 'carrand_texture_source_plans_v1',
         'carrand_texture_source_plans_verified_v1', 'carrand_texture_numeric_sources_verified_v1',
         'carrand_incremental_native_returns_v3', 'carrand_incremental_native_returns_v3_verified',
         'carrand_texture_admission_metadata_v1', 'carrand_texture_context_reuse_v1', 'carrand_bounded_preservation_v4')
receipts = {stem: passed(stem)[0] for stem in stems}
controls = {stem: r['result']['control'] for stem, r in receipts.items()}
docs = {stem: read(r['path']) for stem, r in controls.items()}
source = docs['carrand_texture_numeric_sources_verified_v1']
native = docs['carrand_incremental_native_returns_v3_verified']
reuse = docs['carrand_texture_context_reuse_v1']
support_path = E+'carrand_texture_preparation_support_v1.work/CARRAND_REMAINING_PREPARATION_SUPPORT_v1.json'
support = read(support_path)
assert not support['passed'] and reuse['saddle_context_regions']==[180,181,182,184,185]
assert len(source['regions'])==59 and source['owned_cells']==28670 and source['source_cells']==438912
assert len(native['combined_regions'])==63 and native['combined_native_owned_cells']==687724
membership = read(E+'carrand_prepared_fit_membership_v2.work/CARRAND_PREPARED_FIT_MEMBERSHIP_v1.json')
assert sorted(native['combined_regions'])==sorted(r['initial_region'] for r in membership['regions'] if r['initial_region'] not in (4,12,121,143))
catalogue_path = E+'carrand_data_preservation_v60.json'
catalogue_control = controls['carrand_bounded_preservation_v4']
assert docs['carrand_bounded_preservation_v4']['passed']
raw = (ROOT/catalogue_control['path']).read_bytes()
with (ROOT/catalogue_path).open('xb') as f:
    f.write(raw); f.flush()
assert (ROOT/catalogue_path).read_bytes()==raw
catalogue = read(catalogue_path)
old_path = P+'carrand_system_contract_v111.json'; old = read(old_path); new = copy.deepcopy(old)
new['supersedes'] = ref(old_path)
new['status'] = ('All63 original smaller regions have completed300-step erosion and independently verified native returns,687724 owned cells. '
    'All59 additional texture donor source components are independently admitted and serialized:28670 owned cells in438912 source-buffer cells,2953 source checks. '
    'Their driver preparation and erosion are not complete. The wider-context attempt correctly fails for five saddle overlaps; all five fit inside the existing verified Region121 saddle application. '
    'Metadata proves full current-terrain source coverage for22 contexts;37 need coverage/reconciliation. The unchanged large-region queue resumes at Region121 step115 after delivery. '
    'Whole fitting, terrain integration, hydrology and author final review remain.')
new['texture_admission_v112'] = dict(
    dependency_verification=controls['carrand_texture_admission_dependencies_v1'],
    source_plan=controls['carrand_texture_source_plans_v1'], source_plan_verification=controls['carrand_texture_source_plans_verified_v1'],
    complete_sources=controls['carrand_texture_numeric_sources_verified_v1'], additional_source_components=59,
    additional_source_owned_cells=28670, additional_source_buffer_cells=438912, source_checks=source['source_checks'],
    no_source_component_held_pass_contacts=True, no_original_owned_region_overlap=True,
    failed_context_support_attempt=ref(E+'carrand_texture_preparation_support_v1.json'), failed_context_support=ref(support_path),
    context_reuse_inventory=controls['carrand_texture_context_reuse_v1'], saddle_context_regions=reuse['saddle_context_regions'],
    completely_covered_contexts=reuse['wholly_covered_contexts'], contexts_needing_coverage=reuse['remaining_contexts_needing_coverage'],
    raw_context_numeric_assembly_complete=False, post_saddle_context_applied=False, additional_regions_driver_prepared=False,
    additional_regions_eroded=False, whole_fits_complete=False,
    native_returns=controls['carrand_incremental_native_returns_v3'], native_verification=controls['carrand_incremental_native_returns_v3_verified'],
    completed_original_small_regions=native['combined_regions'], verified_native_owned_cells=native['combined_native_owned_cells'],
    original_small_regions_remaining=0, large_growth_snapshot=dict(region121=114, region143=57, northern=31, region12=2),
    metadata_shell_fault=ref(E+'carrand_texture_metadata_shell_fault_v1.json'), recovery_diagnostic=controls['carrand_texture_admission_metadata_v1'],
    preservation=ref(catalogue_path), boundary_ack=ref(ack_path))
new['next_work'][0] = ('After final delivery/commit release HOLD_texture_admission_v1 on controller21780; continue Region121 from step115, then the remaining larger schedules. '
    'All63 original small regions now have verified native returns. For the59 additional texture donors, assemble complete current source context with numeric overlap checks, '
    'reusing22 existing complete providers where certified and resolving coverage for37. Apply the exact saved Region121 saddle fields to the five overlapping contexts without importing Region121 ownership; '
    'the no-saddle context attempt remains failed. Re-prove current domains, nearest donors, complete stamps, original noise and global transient-branch semantics for ordinary non-upland ownership. '
    'Then run original preparation, working-grid proof, full inherited erosion schedules, native returns and applicable post-fit context. Do not mutate the live pinned controller plan or substitute source-only heights for unfinished raw growth.')
new['next_work'][-1] = ('Cataloguev60 preserves all previously retained assets and original inputs, the59 admitted source components, failed context attempt, '
    'all63 original native returns and Region121 steps94–114. The read-only PowerShell fault is retained; bounded recovery passed, underlying cause unknown. '
    'Later live outputs need the next catalogue. Local integrity verification is not an independent backup.')
for key in old:
    if key not in ('supersedes','status','next_work'):
        assert old[key]==new[key], key
save(P+'carrand_system_contract_v112.json', new)
status = ('**Current Saral integration:** [Contract v112](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v112.json>) '
    'records all 63 original smaller regions with complete erosion and independently verified native returns (687,724 owned cells). '
    'All 59 additional texture donor source datasets are verified: 28,670 owned cells and 438,912 buffer cells. '
    'Their wider context, driver preparation and erosion remain. Five contexts need existing saddle effects; 22 have complete existing current-terrain source providers and 37 need further coverage checks. '
    'Whole fitting, terrain integration and hydrology remain. The delivery snapshot holds controller 21780 before Region 121 step 115; the matching release record governs continuation.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path = ROOT/'ChatGPT/world_model'/name; text = path.read_text(encoding='utf-8')
    text, n = re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*', lambda m: status, text); assert n==1
    if name=='HANDOFF_CARRAND_PILOT.md':
        runtime = ('**Runtime follow-up:** Contract v112 / SI-292. Controller 21780, FILETIME 134363945879720415. '
            'ACK_texture_admission_v1 binds Region 121 step 115 with no active worker; release only after final delivery/commit. '
            'The read-only PowerShell metadata process fault is retained; bounded recovery passed, cause unknown. '
            'New donor regions remain separate from the pinned erosion queue. No numerical step was interrupted or repeated.')
        text, n = re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*', lambda m: runtime, text); assert n==1
    text = text.replace('[integrity catalogue v59]', '[integrity catalogue v60]').replace('/carrand_data_preservation_v59.json>) govern continuation', '/carrand_data_preservation_v60.json>) govern continuation')
    path.write_text(text, encoding='utf-8', newline='')
note = f'''

## SI-292: all original small native returns; complete additional source admission; wider saddle context

The preceding status turn was a verified wait: controller21780 was observed live, with all63 original smaller erosion regions finished and Region121 advancing. This turn changes authoritative state through exact admission and numeric source preservation for59 additional texture donors, completes all original small native returns, and identifies the specific wider-context work still required. The full terrain/hydrology goal remains active.

The dependency check independently replays all14,575 candidate cells and the complete490-component native topology using integer-disk dilation rather than the earlier EDT construction. Complete held-pass contact closure adds no region or saddle and overlaps no previously prepared ownership. Exact current physical-source checks retain all28,670 cells across59 separate components, without exclusions for fixed water, islands or native inner banks. The source buffer is the original24-pixel rule beyond the dilated component:438,912 cells. This supersedes the earlier20-pixel provisional361,768-cell estimate without changing owned cells. Sixty tiles were exported in eight serial jobs using unchanged source exporterv4 and the current terrainv17/reader14. Independent numeric assembly passes2,953 source/control/identity checks, preserving7,586,108 compressed array bytes. These are admitted source datasets, not completed preparation or erosion.

The original preparation-support inspection is retained with passed=false. Fifty-four contexts meet its no-saddle requirement; five larger96-pixel contexts (180,181,182,184,185) overlap the existing padded footprints of passes17 and/or18. This does not contradict the initial component closure: the owned components are clear, but their much wider computational neighbourhoods are not. All other support checks pass. All59 owned components have upland type0, so the old preparation adapter's actual-local-upland guard must be evaluated explicitly with complete context; never force that guard true or silently skip the global transient branch. Source ownership remains unchanged.

The bounded context-reuse inventory proves that all five affected rectangles lie wholly inside the saved, independently verified Region121 saddle applicationv3. Its exact saddle definitions and arithmetic are unchanged from driver47 to current48, and its pass17/18 shaped rectangles match the recorded effect bounds. Numeric copying/application is not yet performed; preserve each new component's own mask instead of importing Region121 ownership. Twenty-two complete context rectangles have already retained providers bound to identical current terrain. Thirty-seven need further coverage/reconciliation. Three older-source providers (4,12,143) were conservatively excluded by terrain-identity mismatch; this is not a claim that their values are wrong, only that compatibility was not inferred. Metadata coverage is not numeric context closure. The failed no-saddle attempt stays failed; no terrain gate was relabelled green.

Native return batchv3 consumes the remaining22 complete300-step journals, saves all native filter/tile/owned-assembly arrays and passes352 independent regional checks. It adds14,869 owned and fit cells. Recursive verification includes every prior batch and proves globally disjoint region ownership. The complete original63-region result is687,724 owned cells. New shore/water/island/inner-bank constraint counts are all zero, explicitly recorded; earlier positive fixed-control evidence remains the physical-control proof. The four larger regions and the59 additional donor components remain unfinished; no whole native assembly or whole fitting is claimed.

Execution findings: initial sandbox attempts to start the installed Python executable were denied before process launch; the existing authorized escalated runtime path succeeded. Later, a read-only PowerShell metadata containment loop exited with0xC0000005 (-1073741819). The command contained no workspace writes or numerical launch. The exact controller remained live and held before Region121 step115; no other Python process was present. The crash record is carrand_texture_metadata_shell_fault_v1. The established bounded Python metadata diagnostic passed after the fault; the containment inventory then ran as a separate bounded Python worker and passed. The underlying native fault remains unknown and is not described as repaired. No automatic retry, install, host change or data deletion occurred.

Cataloguev60 retains{catalogue['summary']['asset_count']} assets/{catalogue['summary']['bytes']} bytes with previous asset and original input identities unchanged. The bounded metadata and retention checks cover the saved additional sources, all original native returns, failed support evidence and large-region checkpoints through121 step114. Preservation remains local integrity verification, not an independent backup. Original geography, separate lake levels, shore grades, river design, open channel and Falls/island rulings are unchanged.

Next: final metadata delivery and local commit, then release only HOLD_texture_admission_v1. Continue the unchanged original large-region queue from121 step115. Assemble the additional source contexts using certified existing data where available, carry saved saddle effects where required, prove nonlocal operands/global branch semantics, and complete original preparation/erosion/native return before whole fits, carving, terrain joins, hydrology and final author plates. Do not insert extra regions into the immutable live controller plan.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('a', encoding='utf-8', newline='') as f:
    f.write(note)
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('a', encoding='utf-8', newline='') as f:
    f.write('\n\n## 13 October: additional texture source admission and completed original small returns\n\nContract v112 / SI-292. All63 original smaller regions have verified native returns. All59 extra donor source components are admitted and retained; wider context/preparation/erosion are pending. The failed no-saddle context check and read-only PowerShell native fault remain explicit records. Bounded recovery passed. Controller21780 stays held before Region121 step115 until final delivery/commit, then RELEASE_texture_admission_v1 resumes its unchanged larger-region queue. Policyv4 remains1800seconds,4 affinity slots,12,000,000,000-byte memory,serial numerical jobs,oneattempt,stoponfault.\n')
estimate = read(E+'carrand_completion_estimate_20261013_v4.json')
estimate['schema'] = 'carrand-completion-estimate-v5'; estimate['observed_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
estimate['supersedes'] = ref(E+'carrand_completion_estimate_20261013_v4.json')
estimate['small_regions'] = dict(grids_prepared=63, complete_erosion=63, queued_or_running=0, independently_verified_native_returns=63,
    controller_pid=21780, controller_filetime=134363945879720415, controller_initially_held=True,
    status='Original small queue complete; delivery hold before Region121 step115, release record governs live state.')
estimate['larger_progress'][0]['done'] = 114
estimate['native_returns'] = dict(independently_verified_regions=63, completed_regions_awaiting_return=0)
estimate['additional_texture_regions'] = dict(source_components=59, source_owned_cells=28670, source_verified=True,
    driver_prepared=False, erosion_complete=False, wider_context_saddle_regions=[180,181,182,184,185], current_source_coverage_providers=22)
estimate['preservation_catalogue'] = catalogue_path
estimate['runtime_note'] = 'Cooperative hold before Region121 step115. Read-only PowerShell metadata fault retained; bounded recovery passed. Underlying cause unknown.'
estimate['current_evidence'] = [ack_path, P+'carrand_system_contract_v112.json', controls['carrand_texture_numeric_sources_verified_v1']['path'], controls['carrand_incremental_native_returns_v3_verified']['path']]
save(E+'carrand_completion_estimate_20261013_v5.json', estimate)
print(dict(contract=112, audit='SI-292', original_small_verified=63, new_source_components=59,
    preserved_assets=catalogue['summary']['asset_count'], next_region=121, next_step=115))
