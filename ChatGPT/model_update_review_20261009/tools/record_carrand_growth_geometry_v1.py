"""Record independent preparation geometry and full-sheet density equivalence."""
import copy,json,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='growth_geometry_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==479
sr=ref(E+'carrand_growth_geometry_summary_v1.json');s=read(sr['path']);assert s['passed'] and s['regions']==52 and s['global_current_stamp_density_equivalence_verified']
metadata,_=passed('carrand_growth_geometry_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v28');cat=read(preserved['result']['control']['path'])
assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==9680
flat=E+'carrand_data_preservation_v84.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v135.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='Independent nearest-donor geometry, required whole-island-group maxima and global stamp-density equivalence verified for52 preparation contexts. Original572 noise inputs retained. Actual native preparation and adapter/source-table equivalence remain pending. Region121 completed478/600, held before479 pending delivery. Fitting, joins and hydrology unfinished.'
new['verified_growth_geometry_v136']=dict(summary=sr,controls=s['controls'],metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_growth_geometry_delivery_v1.json',nearest_donor_geometry_verified=True,whole_island_group_maxima_verified=True,global_stamp_density_equivalence_verified=True,preparation_inputs_complete=False,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='Release preserved boundary before Region121 step479. Bind closed spatial/global/noise operands into a new multi-provider source adapter retaining initial and candidate ownership separately. Verify original region-kind field-table/fallback mapping and any province-blend dependencies before original native preparation; native v5 currently supplies table={} and imports only selected setup functions. This is an inspection item, not a measured numerical defect. Run original preparation and independent core-value checks, then working grids/resource admission and context erosion. Continue existing terminal schedules, whole fitting, joins, plates and hydrology.'
new['next_work'][-1]='Catalogue84 retains all9680 prior assets plus independent geometry/stamp proof and Region121 states473–478. No source terrain or fitting ownership changed.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v136.json',new)
status='**Current Saral integration:** [Contract v136](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v136.json>) binds independent donor geometry, complete required island-group maxima and whole-sheet stamp-density equivalence. All572 noise inputs remain verified. Region121 completed478/600; chain v3 is held before479 pending committed delivery. Actual native preparation, remaining erosion, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v83]','[integrity catalogue v84]').replace('/carrand_data_preservation_v83.json>) govern continuation','/carrand_data_preservation_v84.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract136/SI-318. Controller21708 / FILETIME134366516296682302 is held before Region121 step479. Independent geometry/group maxima and full stamp-density equivalence pass. Catalogue84 passes. Final delivery/local commit precedes release. Native adapter, source-table mapping and actual preparation remain; no author question.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-318: independent donor geometry, complete group maxima and global density proof

Previous turn progressed: Contract135 commit63bb8ad821e673246c84260ed5a60f5015947173 and release1570bfdd58e95fadfda0124b33cb802311555292. The live controller completed478 before acknowledging the cooperative hold at479; no job interrupted.

Independent geometry checks across52 contexts passed{s['independent_regional_checks']} regional assertions. KD-tree nearest-distance queries checked all{s['plateau_clock_queries']} required plateau-clock donors; original EDT tie choices replayed exactly, donor membership matched, and every omitted candidate was strictly farther. Required water donor queries were{s['water_queries']}: no such cells occur in the certified core-plus-background support of this52-region batch. This does not claim a new whole-system water proof. Packed transient and plateau masks also match.

Current saved type/group arrays matched the independently verified full native maps in every context. For{s['island_group_context_checks']} relevant island-group/context combinations, all full native members are present, with preserved membership hashes. Independent maxima agree bit-for-bit with original np.maximum.at float32 group maxima. This proves the maxima needed by original preparation, not the later whole-terrain fitting statistics.

Saved density fields match a new full original-partition Gaussian calculation and full-sheet normalization. The separate current-class proof reviewed and hash-bound the source route: raw classes come from the partition; prefix mappings and actual constants/aliases do not change cls; blend, datum and bank priority preserve it; the exporter changes only physical islands to class12. Physical reader subclasses only write kind1, so island support cannot exceed actual Falls kind2 support. All{s['all_original_stamp_cells_tested']} original class5/6 native cells (862,505 lones and486,943 hills) were tested against actual Falls support; island overlap{s['island_stamp_overlap_cells']}. Thus the entire current stamp mask, Gaussian field and global normalization equal the original partition. The retained overlap array is empty. Other class values need not be unchanged.

Both numerical jobs passed in{s['total_numeric_seconds']:.3f} seconds with peak{s['peak_memory_bytes']} bytes; no failures or retries. No terrain arrays changed. Catalogue84 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes, including all9,680 previous assets and Region121 states473–478. Delivery/local commit precede release479.

Next integrate the verified inputs into original native preparation with actual multi-provider saddle fields and candidate_growth_own, retaining initial masks. Review native-v5's table={{}} fallback against the original field-table mapping and province-blend setup dependencies before numerical admission. The original driver supports a fallback, so this observation alone is not a numerical defect. Actual native values, working grids, added erosion, remaining terminal schedules, whole fitting, joins, author plates and hydrology remain unfinished. Goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## 17 October UTC: preparation geometry and density verified\n\nContract136/SI-318: independent donor geometry, required island-group maxima and full stamp-density equivalence pass. Native adapter/source-table mapping and actual preparation remain. Catalogue84 retains all9680 prior assets. Held before479 pending delivery/commit/release. Policyv4 unchanged.\n')
print(json.dumps(dict(contract=136,assets=cat['summary']['asset_count'],next_step=479)))
