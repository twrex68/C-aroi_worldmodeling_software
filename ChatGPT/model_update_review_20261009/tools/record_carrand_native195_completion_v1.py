"""Record complete native195 evolution and all52 verified raw context returns."""
import copy,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='native195_growth_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==512
metadata,_=passed('carrand_native195_completion_metadata_v1');pr,_=passed('carrand_bounded_preservation_v35')
cat=read(pr['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==11792
candidate,_=passed('carrand_native195_return_v1');proof,_=passed('carrand_native195_return_verified_v1');verified=read(proof['result']['control']['path'])
assert verified['raw_native_return_verified'] and verified['all52_context_raw_returns_verified'] and verified['all52_context_owned_cells']==1377734
assert verified['inputs']['candidate']==candidate['result']['control']
admission=read(E+'carrand_native195_admission_checked_v1.json');assert admission['passed'] and all(admission['checks'].values())
controls={};seconds=0.;peak=0
stems=['carrand_native195_prefix025_v2']+['carrand_native195_segment_%03d_v1'%n for n in range(50,601,25)]
stems+=['carrand_native195_recovery_v2','carrand_native195_reference050_v2','carrand_native195_prefix_verified_v1','carrand_native195_return_v1','carrand_native195_return_verified_v1']
for stem in stems:
    r,_=passed(stem);controls[stem]=r['result']['control'];seconds+=r['seconds'];peak=max(peak,r['accounting']['reported_peak_job_memory_bytes'])
last=read(controls['carrand_native195_segment_600_v1']['path']);assert last['raw_growth_complete'] and last['completed_steps']==600
flat=E+'carrand_data_preservation_v91.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/pr['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old=P+'carrand_system_contract_v142.json';new=copy.deepcopy(read(old));new['supersedes']=ref(old)
new['status']='Native195 completed600 steps and independently verified native return. All52 surrounding contexts now have verified complete raw returns. Main Region121 completed511/600. Principal terminal schedules/returns, whole fitting, joins and hydrology remain incomplete.'
new['native195_completion_v143']=dict(controls=controls,admission_issue=ref(E+'carrand_native195_admission_issue_v1.json'),admission_checked=ref(E+'carrand_native195_admission_checked_v1.json'),
    metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_native195_completion_delivery_v1.json',
    all52_context_raw_returns_verified=True,context_owned_cells=1377734,native195_complete_steps=600,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After preserved delivery resume unchanged Region121 at512. Finish principal regions121/143/4/12 and their terminal native returns. Assemble complete native ownership and required context, then execute the original whole fitting with exact global statistics/order and bounded qualification. Complete receiving-water/land joins, integrated author plates and hydrology.'
new['next_work'][-1]='Catalogue91 retains all11792 prior assets, native19524-chunk evolution and independent reference/recovery proofs, native return and verifier, and main Region121 states506–511. Original failed native-admission dependency record is preserved; no source or resource-policy mutation.'
save(P+'carrand_system_contract_v143.json',new)
status='**Current Saral integration:** [Contract v143](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v143.json>) binds completed native195 and all52 verified raw context returns. Region121 completed511/600; chain v3 is held before512 pending committed delivery. Principal terminal schedules/returns, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=ROOT/'ChatGPT/world_model'/name;data=path.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v90]','[integrity catalogue v91]').replace('/carrand_data_preservation_v90.json>) govern continuation','/carrand_data_preservation_v91.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:'**Runtime follow-up:** Contract143/SI-325. Controller21708 / FILETIME134366516296682302 is held before Region121 step512. Native195 completed600/600 and independently returned without resampling/filter. All52 raw context returns pass. Catalogue91 passes. Final delivery/local commit precedes release. Principal schedules, whole fitting and hydrology remain.',data);assert n==1
        replacements={
            'Prepared terminal native195 work':'**Completed terminal native195 work:** The full600-step schedule, native restoration/ownership arrays and independent all52-context disjointness check are complete and bound by Contract143. Earlier prepared-work statements are superseded by the current runtime status.',
            'In-flight native195 follow-up after Contract142':'**Completed native195 follow-up after Contract142:** Native195 completed600 steps in24 immutable25-step checkpoints. Fresh recovery and exact full-grid50-step continuation comparison passed. The native admission issue below remains historical audit evidence; current delivery/release is governed by Contract143.'}
        for label,replacement in replacements.items():
            data,n=re.subn(r'(?m)^\*\*'+re.escape(label)+r':\*\*[^\r\n]*',lambda _,v=replacement:v,data);assert n==1
    path.write_bytes(data.encode('utf-8'))
note=f'''

## SI-325: complete native195 and all52 raw context returns

Main controller21708 completed Region121 steps506–511 and acknowledged native195_growth_v1 before512. The legacy v5 growth gate rejected native inputs as unverified resampling before any numerical launch. Its orphan dependency record remains. A separate region195-only native_grid/native_trunk admission path retains the exact approval chain, scope, resource limits, completed-receipt binding and checkpoint requirements. Eleven positive/negative stdlib checks pass. No author limit or original launcher changed.

Native195 used its original5,071,206-cell grid and exact metric fingerprints,1,047,515 owned cells, empty movable-floor support and original engine delegation. No interpolation or Gaussian return. The first25 steps completed in103.605s at1,195,159,552bytes reported peak; fresh-process actual next-call recovery passed. The resumed25+25 prefix and independent50-step run match exactly in float64 terrain, pits, crest history, native float32 delivery and every numerical ledger field except elapsed seconds. That comparison is explicitly a50-step prefix proof, not an uninterrupted600-step claim.

The entire600-step schedule then completed with24 retained25-step checkpoints and every step's numerical ledger. Each continuation verifies exact recovered state, unchanged signature, fixed cells/banks, finite values and numerical balance. Terminal return preserves engine native float32 output, original fixed restoration and ownership-only assembly separately. Independent direct reconstruction passes every saved cell and verifies no overlap with the51 prior context returns: all52 own1,377,734 distinct native cells. These remain raw pre-fit surfaces.

All{len(controls)} numerical receipts pass, combined{seconds:.3f}s, maximum reported job memory{peak}bytes. Catalogue91 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']}bytes, including all11792 prior assets and main steps506–511. Delivery/commit precede exact release512. Four principal terminal schedules/returns, complete native assembly, whole fitting, later terrain joins, author plates and hydrology remain. Goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## Native195 complete; all52 raw context returns\n\nContract143/SI-325. Native195600/600 and independent native return pass; all52 contexts own1377734 distinct native cells. Catalogue91 preserves all11792 prior assets. Main held before512 pending delivery/commit/release. Principal schedules, whole fitting and hydrology remain. Policyv4 unchanged.\n')
print(dict(contract=143,assets=cat['summary']['asset_count'],next_step=512))
