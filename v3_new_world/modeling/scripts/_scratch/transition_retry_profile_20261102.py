"""REUSE CHECK: all_rows_profile lifecycle binding, completion10 actual array
inventory/use ledger, tracker4/owner3; approved F74 placement and full-forest
proof. Freeze existing 25m candidate scope; no new shaping or terrain attempt.
Every terrain subclass starts/finishes with 6-12 qualified fine GIS/image
comparisons. Before evidence is accepted placement; final gates remain open.
"""
import os,json,hashlib,copy,contextlib,subprocess,sys
from pathlib import Path
import numpy as np
import s13_complete_v10 as C
import cearoi_provenance_v1 as PV
import l3_source_support_v21 as S
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts'
out=ev/'transition_retry_profile_20261102';work=ev/'_w_transition_retry_profile_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=PV.sha256
asset=lambda p:dict(path=str(p),sha256=sha(p));digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,value):
 p=out/name
 with p.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
 return p
def arrasset(p,key,a):
 header=json.dumps(dict(shape=list(a.shape),dtype=a.dtype.str),sort_keys=True).encode();return dict(**asset(p),member=key,array_sha256=hashlib.sha256(header+b'\0'+np.ascontiguousarray(a).tobytes()).hexdigest())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  subprocess.run([sys.executable,'-B',str(scripts/'_s12_patchers/make_transition_retry_20261102.py')],stdout=log,stderr=log,check=True)
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['transition_fitted_author_reply']=='Address remaining detail loss first' and ledger['candidate_attempts_used']==2
  forest=read(ev/'transition_multiport_check_20261102/READBACK.json');assert forest['status']=='COMBINED_FOREST_FEASIBLE_NOT_TERRAIN'
  src=ev/'transition_support_20261102';ctx=ev/'transition_context_20261102';proj=ev/'transition_readback_20261102';guard=ev/'transition_support_20261102';proposal=ev/'source_extent_proposal_20261101_r2';review=ev/'transition_review_20261102'
  q=read(src/'READBACK.json');q=dict(q,**q['geometry']);save('QUALIFICATION.json',q);placement=read(ctx/'READBACK.json');pr=read(proj/'READBACK.json');sr=read(proposal/'READBACK.json');vr=read(review/'READBACK.json')
  for p,h in [(src/'support.npz',q['payload_sha256']),(src/'native_support.npz',q['native_payload_sha256']),(ctx/'source_context.npz',placement['payload_sha256']),(Path(pr['payload_path']),pr['payload_sha256']),(proposal/'source_context.npz',sr['payload_sha256']),(ev/'transition_multiport_check_20261102/witness.npz',forest['payload_sha256'])]:assert sha(p)==h
  assert vr['plates'][0]==ledger['transition_review_plate'];assert sha(vr['plates'][0]['path'])==vr['plates'][0]['sha256']
  generation='lp_rolling_gis_25m_20261102_transition2';target=root/'v3_new_world/modeling/intermediates/rf1'/generation;assert not target.exists()
  with np.load(src/'support.npz') as d:editable=d['editable'];protected=d['source_protected'];water=d['water']
  with np.load(guard/'guard.npz') as d:free=d['allowed']
  with np.load(src/'native_support.npz') as d:
   basin=d['basin'];assert int(basin.sum())==125 and np.all(d['source_cls'][basin]==12) and np.all(d['district'][basin]==6)
  assert np.all(editable[free]) and not np.any(free&(protected|water)) and free.size<=10000000
  labels=np.where(editable,12,0).astype('int16');mp=out/'family_masks.npz'
  with mp.open('xb') as f:np.savez_compressed(f,labels=labels,affected=free);f.flush();os.fsync(f.fileno())
  contract=read(ev/'fine25_profile_20261101/contract.json');row=contract['stages']['stageF'];family='plains/rolling_dendritic';refs=contract['families'][family]
  with np.load(proposal/'source_context.npz') as d:
   for ref in refs:
    ident=ref['id'];rr=next(r for r in sr['references'] if r['id']==ident);ref['effective_resolution_m']=25.;ref['dem']=arrasset(proposal/'source_context.npz',ident+'_height_m',d[ident+'_height_m']);ref['source_metadata']=asset(proposal/'READBACK.json');ref['approved_boxes_km']=[rr['proposed_box_km']];ref['original_accepted_boxes_km']=[rr['accepted_box_km']]
    ref['limitations'].append('25m native-derived context; only approved boxes and saved F74 source-window ownership consumed. Final Earth-copy/repetition check remains open.')
  row.update(generation_id=generation,affected_mask=arrasset(mp,'affected',free))
  inv=dict(schema='earth-family-inventory-v1',generation_id=generation,stage='stageF',labels=arrasset(mp,'labels',labels),family_codes={family:12},affected_counts={family:int(free.sum())},terrain=asset(src/'support.npz'),native_class_district_proof=dict(native=asset(src/'native_support.npz'),complete_basin_cells=125,class_id=12,district_id=6,author_subclass='Rolling, dendritically dissected plains (recommended)',qualification=asset(out/'QUALIFICATION.json')))
  row['family_inventory']=asset(save('inventory.json',inv));row['process_model'].update(process_sequence='Retain regional bed; preserve whole GIS landscape cores and distinct spatial source neighborhoods; source-gradient fit; component basin-spill connectivity; combined fixed-interface constrained fit; full raw-transfer and morphology readback.',time_and_length_scales='Static morphology adaptation, not erosion time integration; actual retained 25m land and physical multiscale comparisons.',resolution_limits='Native DTM approximately 2.5-10m; retained 25m sample means; physical EW spacing 24.8345-25m; original accuracy/imagery limitations remain.',boundary_conditions='All fixed terrain, accepted carving/outlet and BOTH existing fine terminal obligations immutable; ten editable components; no prescribed lake cells edited.')
  row['seed_adaptation'][family].update(transform='Distinct acquired geographic source neighborhoods, rigid orientation, target-gradient integration and constrained drainage adaptation; final no-copy test remains pending.',geography_binding='Complete approved 125-native-cell pilot-plus-neighbor union, existing held context and both fine exits; saved full-forest feasibility.',selection_rationale='Six original selections plus five broader footprints and actual placed-field detail expressly accepted; Guadalete scarp excluded.')
  usage=read(row['reference_usage_ledger']['path'])
  for entry in usage['entries']:
   if entry['status']=='planned':entry['status']='retained'
  for ref in refs:usage['entries'].append(dict(usage_id=ref['id']+':25m-transition2',generation_id=generation,stage='stageF',family=family,reference_id=ref['id'],example_key=ref['example_key'],bounds_wgs84=ref['bounds_wgs84'],transform_id='F74-distinct-physical-context-plus-constrained-fit',status='planned'))
  row['reference_usage_ledger']=asset(save('usage.json',usage))
  inputs={src/'support.npz',src/'native_support.npz',out/'QUALIFICATION.json',guard/'guard.npz',guard/'READBACK.json',ctx/'source_context.npz',ctx/'READBACK.json',Path(pr['payload_path']),proj/'READBACK.json',proj/'comparison_samples.npz',proposal/'source_context.npz',proposal/'READBACK.json',review/'READBACK.json',Path(vr['plates'][0]['path']),ev/'transition_multiport_check_20261102/witness.npz',ev/'transition_multiport_check_20261102/READBACK.json',ev/'transition_multiport_check_20261102/COMPETITION.json',mp}
  accepted_base=Path(ledger['candidate_generation'])/'terrain_25m.npz';inputs.add(accepted_base)
  for ref in refs:inputs.add(Path(ref['scientific_image']['path']))
  producer=scripts/'l3_plains_stage_v78.py';chain=scripts/'c1_s12_medium_chain_v56.py';inspector=scripts/'_scratch/earth_source_inspection_20261031_v27.py';code={producer,chain,inspector,scripts/'c1_tracked_run_v4.py',Path(__file__).resolve()}
  for p in list(code):code.update(PV.local_imports(p))
  cfg=dict(scope='approved-25m-rolling-plains-transition',approved=True,fine_spacing_m=25.,authority='Approved bounded transition plan and accepted transition placement; diagnosed plural-port correction and second of two authorized transition attempts; cumulative terrain attempt three of three; existing limits.',attempt=3,output=str(target),contract=str(out/'contract.json'),source=str(src/'support.npz'),guard=str(guard/'guard.npz'),assembly=str(ctx/'source_context.npz'),context_record=str(ctx/'READBACK.json'),witness=str(ev/'transition_multiport_check_20261102/witness.npz'),qualification=str(out/'QUALIFICATION.json'),inputs={str(p):sha(p) for p in sorted(inputs)},code={str(p):sha(p) for p in sorted(code)},solver_seconds=300.,all_constraints_initially=True,inspector=str(inspector),after_review=str(target/'comparison'),evidence_root=str(ev))
  cfg.update(accepted_base=str(accepted_base),placement_readback=str(proj/'READBACK.json'),regional_source_dir=str(ev/'fine_nested_source_20261101'));profile=save('profile.json',cfg);command=[producer.name,'--fine-review',str(profile),'--out',str(target)];comparisons={}
  with np.load(proj/'comparison_samples.npz') as d:
   for r in pr['comparisons']:
    ident=r['id'];mask=d[ident+'_owner'];cm=d[ident+'_core'];topo={};shape=mask.shape;metric={k:np.full(shape,value,np.float32) for k,value in dict(gyy=.025,gxy=0,gyx=0,gxx=.025).items()}
    for key in ('source','terrain'):
     raw=S.raw_drainage_transfer(d[ident+'_'+key],mask,metric);rv=raw['receivers'].ravel();counts=np.bincount(rv[rv>=0],minlength=mask.size).reshape(shape);topo[key]=dict(raw_core_junctions=int(np.sum(cm&(counts>=2))),raw_core_sinks=int(np.sum(cm&(raw['receivers']<0))),scope='Censored owned crop; not full receiving-water proof.')
    comparisons[ident]=dict(matched_physical_scale=True,matched_effective_resolution=True,metrics=dict(supported_bands=r['bands']),topology=topo,visual_reviewed=True,comparison_image=vr['plates'][0],author_acceptance=ledger['transition_placement_author_reply'])
  reuse=C._earth_usage(row,contract['families'],row['families'],'stageF',lambda a:Path(a['path']));reuse['rationale']='Same approved references across retained diagnostics; actual F74 source support reuse measured, not waived. Final output novelty remains open.'
  proof=dict(stage='stageF',phase='before',command_sha256=digest(command),reference_set_sha256=digest(contract['families']),terrain=[asset(Path(pr['payload_path']))],input_hashes=cfg['inputs'],comparisons={family:comparisons},reuse_assessment=reuse)
  row['before']=asset(save('before_proof.json',proof));row['after']=dict(path=str(out/'after_proof.json'));save('contract.json',contract)
  C.earth_reference_evidence(out/'contract.json','stageF','before',command,input_hashes=cfg['inputs'],project=root)
  for p in (producer,chain):
   result=subprocess.run([sys.executable,'-B',str(p)],capture_output=True,text=True);assert result.returncode!=0 and 'HOLD' in result.stdout+result.stderr
  save('READBACK.json',dict(status='FROZEN_25M_PROFILE_READY_NOT_LAUNCHED',profile_sha256=sha(profile),before_lifecycle_pass=True,default_hold=True,producer_sha256=sha(producer),chain_sha256=sha(chain),terrain_attempts=0,remaining_checks='Independent actual raw transfer, floors, fixed geography, morphology, joins and no-copy after solve.'))
  print('25m profile and real before-evidence gate verified; no candidate launched',flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise

