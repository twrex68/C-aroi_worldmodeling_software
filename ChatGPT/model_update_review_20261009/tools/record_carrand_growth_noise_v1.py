"""Record completed original-noise inputs and exact continuing boundary."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='growth_noise_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==473
sr=ref(E+'carrand_growth_noise_summary_v1.json');s=read(sr['path']);assert s['passed'] and s['noise_array_pairs']==572
metadata,_=passed('carrand_growth_noise_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v27');cat=read(preserved['result']['control']['path'])
assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==9098
flat=E+'carrand_data_preservation_v83.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v134.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='All572 original full-context noise operands saved and verified for52 regions. Original full-sheet hashes and float32 moments match. Local spatial gates remain closed; global geometry/group statistics and actual native preparation remain pending. Region121 completed472/600 and held before473 pending delivery. Whole fitting, joins and hydrology unfinished.'
new['verified_growth_noise_v135']=dict(summary=sr,controls=s['controls'],metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_growth_noise_delivery_v1.json',noise_operands_complete=True,preparation_inputs_complete=False,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='Release preserved boundary before Region121 step473. Original noise operands are complete across52 contexts. Independently prove global class/density, complete whole-group statistics and geometry. Adapt original native preparation to verified multi-provider saddle contexts using candidate_growth_own while preserving initial masks; compare all native outputs, then working-grid/resource admission and context erosion. Continue existing terminal schedules, whole fitting, joins, author plates and hydrology.'
new['next_work'][-1]='Catalogue83 retains all9098 prior assets, all572 new raw/normalized noise pairs and Region121 states468–472. No geography or fitting ownership changed.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v135.json',new)
status='**Current Saral integration:** [Contract v135](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v135.json>) binds all572 original noise operands across52 preparation contexts. Local spatial gates pass; global geometry/group statistics and native values remain unverified. Region121 completed472/600; chain v3 is held before473 pending committed delivery. Native preparation, remaining erosion, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v82]','[integrity catalogue v83]').replace('/carrand_data_preservation_v82.json>) govern continuation','/carrand_data_preservation_v83.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract135/SI-317. Controller21708 / FILETIME134366516296682302 is held before Region121 step473. All572 original noise operands verified. Catalogue83 passes. Final delivery/local commit precedes release. Global geometry/group statistics and native preparation remain pending; no author question.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-317: complete original noise operands for52 growth contexts

Prior turn made progress: Contract134 commit ba52f25218de8e1753766ee7b43694d0a2aeb444 and release8ce70873a64e95b3230ce697d1026d3359271fd7. Live controller21708 completed472; cooperative hold acknowledged before473. No numerical job interrupted.

Recursive metadata inventory scanned1,662 controls in saved noise work folders, finding1,364 valid provider controls with no invalid JSON. Only110 of572 full region/operand rectangles had a single covering provider. The earlier116 missing count covered the inventory's required subset, not all11 operands for every region. This is a coverage finding, not a claim of lost data. Partial mosaics were not counted; old providers remain preserved.

Generated all11 original noise recipes over the original7572x8192 full native sheet, retaining raw float32 and original normalized arrays for each of52 registered contexts. Exact original seeds, scales, octaves, sheet geometry, full-field SHA and float32 global means/standard deviations were checked against prior references. Family-K components remain unclipped before their original weighted sum. The worker differs from the original remaining-regions worker only in schedule registration,52 count and output name; substitutions and source hashes are recorded in the chain START.

Independent saved-array checks cover all572 pairs, {s['noise_numeric_checks']} checks and{s['noise_payload_bytes']} payload bytes across{s['context_cells']} context cells. Every crop registration, raw dtype/shape/hash, normalization hash/value, recipe and global moments passed. All12 bounded jobs passed in{s['total_numeric_seconds']:.3f} seconds, peak{s['peak_memory_bytes']} bytes. No numerical failures or retries. No change to geography, ownership, previous arrays or erosion equations.

Catalogue83 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes including all9,098 prior assets and Region121 states468–472. All source arrays, failed historical records, profiles and checkpoints retained. Delivery and local commit precede release473.

Noise completeness does not prove global class/stamp-density equivalence, whole-group statistics or independent geometry. Those proofs and actual original native preparation remain before working-grid admission and context erosion. Existing terminal schedules, whole fitting, land-water joins, author plates and hydrology remain unfinished; goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## 17 October UTC: growth noise operands complete\n\nContract135/SI-317: all572 original noise pairs retained and verified; global geometry/group statistics and native preparation pending. Catalogue83 retains all9098 prior assets. Controller held before473 pending delivery/commit/release. Policyv4 unchanged.\n')
print(json.dumps(dict(contract=135,assets=cat['summary']['asset_count'],next_step=473)))
