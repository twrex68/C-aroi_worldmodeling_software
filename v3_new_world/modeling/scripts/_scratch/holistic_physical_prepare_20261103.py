"""Bind the existing fine-review chain to the accepted holistic first step.
REUSE CHECK: F92, chain56, tracker4 and completion10; F93/chain57 only add an
opt-in retained E7 call. Prior six-reference metadata and scientific imagery
remain frozen. No extraction, new source, final morphology claim or terrain run.
"""
import os,json,hashlib,subprocess,sys,contextlib,ast
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';here=root/'v3_new_world/modeling/scripts'
out=ev/'holistic_physical_profile_20261103';work=ev/'_w_hpprep_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
import s13_complete_v10 as C
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,obj):
 p=out/name
 with p.open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
 return dict(path=str(p),sha256=sha(p))
def asset(p):return dict(path=str(p),sha256=sha(p))
def arrasset(p,k,a):
 header=json.dumps(dict(shape=list(a.shape),dtype=a.dtype.str),sort_keys=True).encode()
 return dict(**asset(p),member=k,array_sha256=hashlib.sha256(header+b'\0'+np.ascontiguousarray(a).tobytes()).hexdigest())
with (work/'prepare.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  for script in ('make_plains_stage_v93.py','make_medium_chain_v57.py'):
   subprocess.run([sys.executable,'-B',str(here/'_s12_patchers'/script)],check=True,stdout=log,stderr=log)
  generation='lp_rolling_gis_25m_20261103_physical1';target=root/'v3_new_world/modeling/intermediates/rf1'/generation
  assert not target.exists()
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['fine_connected_profile_review']['status']=='AUTHOR_ACCEPTED_DETAIL'
  surface=ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz';support=ev/'holistic_fine_catchment_audit_20261102/support.npz';context=ev/'holistic_process_interval_20261103/READBACK.json';ar=read(ev/'holistic_alignment_20261102/READBACK.json')
  assert read(context)['qualification_pass'];assert sha(surface)==ledger['fine_connected_profile_review']['surface_sha256']
  with np.load(surface) as d:z=d['height_m']
  affected=np.ones(z.shape,bool);affected[[0,-1]]=False;affected[:,[0,-1]]=False;labels=np.ones(z.shape,np.uint8)
  mask=out/'family_masks.npz'
  with mask.open('xb') as f:np.savez_compressed(f,affected=affected,labels=labels)
  family='plains/rolling_dendritic';contract=read(ev/'transition_profile_20261102/contract.json');row=contract['stages']['stageF'];row['generation_id']=generation
  row['affected_mask']=arrasset(mask,'affected',affected)
  row['family_inventory']=save('inventory.json',dict(schema='earth-family-inventory-v1',generation_id=generation,stage='stageF',labels=arrasset(mask,'labels',labels),family_codes={family:1},affected_counts={family:int(affected.sum())},terrain=asset(surface),scope='Full existing rolling-plains process frame; analysis only is approved 200.01km2. Context is not regional terrain acceptance.'))
  usage=read(ev/'transition_profile_20261102/usage.json')
  for e in usage['entries']:
   if e['status']=='planned':e['status']='retained'
  manifest=ev/'holistic_seed_20261102/CONTEXT.json';placements=read(manifest)['placements'];refs={r['id']:r for r in contract['families'][family]}
  for p in placements:
   r=refs[p['reference_id']]
   usage['entries'].append(dict(usage_id=generation+':'+str(p['unit_id']),generation_id=generation,stage='stageF',family=family,reference_id=r['id'],example_key=r['example_key'],bounds_wgs84=r['bounds_wgs84'],transform_id='retained-unit-'+str(p['unit_id']),status='planned'))
  usage['placement']=asset(manifest);usage['scope']='Conservative source bounding boxes for every retained whole-frame neighborhood; source-node identities and actual overlap remain in CONTEXT and source_context, final novelty open.'
  row['reference_usage_ledger']=save('usage.json',usage)
  process=row['process_model'];process.update(process_sequence='Accepted source neighborhood seed and drainage/profile preparation; one E7 Dinf incision, split sediment transport and nonlinear diffusion step; independent actual-bed and six-source comparisons before continuation.',sediment_sources_and_sinks='E7 computes eroded volume, capped deposition, exports and trapped volumes on the same Dinf partition. No imposed external upstream flux within proven process support.',boundary_conditions='Retained anchor as numerical receiving seed; one outer frame ring held. No analysis cell touches it. One-step interval and 65-hop support proof exclude outside influence on analysis; outside terrain stays unqualified.',time_and_length_scales='One inherited 20,000-year numerical step, K=5e-7 times illiriac .75, D=.002m2/yr, 25m retained. Feasibility test; not a calibrated geological age.')
  row['seed_adaptation'][family].update(transform='Retained holistic six-source connected neighborhoods, regional datum alignment and source-gradient receiving repair; physical evolution on the connected frame.',geography_binding='Author-approved 200.010522km2 candidate_2; full existing 7,581,136-cell frame; accepted anchor/carving unchanged. No authored control intersection in saved census.')
  profile=out/'profile.json';command=['l3_plains_stage_v93.py','--fine-review',str(profile),'--out',str(target)]
  paths=[surface,support,context,ev/'holistic_alignment_20261102/READBACK.json',manifest,ev/'holistic_seed_20261102/source_context.npz',ev/'holistic_fine_morphology_view_20261103_r7/visual/READBACK.json',ev/'holistic_fine_morphology_view_20261103_r7/visual/comparison.png',ev/'holistic_fine_grade_readback_20261103_r7/READBACK.json',mask]
  paths+=[Path(r[k]['path']) for r in refs.values() for k in ('dem','scientific_image')]
  inputs={str(p):sha(p) for p in dict.fromkeys(paths)}
  comp=read(ev/'holistic_fine_morphology_view_20261103_r7/visual/READBACK.json');plate=asset(ev/'holistic_fine_morphology_view_20261103_r7/visual/comparison.png')
  measured={r['id']:dict(matched_physical_scale=True,matched_effective_resolution=True,metrics=dict(bands=r['bands']),topology=dict(visual_scope='Actual source-owned pilot window; connected valleys/ridges explicitly accepted by author',analysis_d8_and_dinf_to_anchor=321088,source_course_and_bank_guidance='Previously approved six courses and eighteen cross-sections; source crops are censored.'),visual_reviewed=True,comparison_image=plate) for r in comp['comparisons']}
  usagecheck=C._earth_usage(row,contract['families'],[family],'stageF',lambda a:Path(a['path']))
  proof=dict(stage='stageF',phase='before',command_sha256=digest(command),reference_set_sha256=digest(contract['families']),terrain=[asset(surface)],input_hashes=inputs,comparisons={family:measured},reuse_assessment=dict(**usagecheck,rationale='All 163 retained neighborhoods and prior accepted/rejected uses retained. Conservative overlaps are exposed; no repeated source extraction and no final novelty assertion.'))
  row['before']=save('before_proof.json',proof);row['after']=dict(path=str(out/'after_proof.json'));save('contract.json',contract)
  cfg=dict(scope='approved-25m-holistic-physical-first-step',approved=True,authority='Author holistic pilot, 200km2 scope and corrected r7 detail approval',output=str(target),fine_spacing_m=25,slug='lp',surface=str(surface),support=str(support),analysis_member='candidate_2',process_context=str(context),frame=ar['frame'],anchor_yx=ar['anchor_yx'],cell_cap=10000000,steps=1,attempt=4,params=dict(K=5e-7,D=.002,dt=20000.,n_steps=1),inputs=inputs,contract=str(out/'contract.json'),code={str(here/n):sha(here/n) for n in ('l3_plains_stage_v93.py','c1_s12_medium_chain_v57.py','c1_tracked_run_v4.py','cearoi_erosion_v7.py','cearoi_erosion_v6.py','cearoi_erosion_v4.py','s13_complete_v10.py')})
  save('profile.json',cfg)
  bound=C.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=inputs,project=root)
  # Null dispatch proof: unchanged code after removal of the opt-in branch.
  f0=ast.parse((here/'l3_plains_stage_v92.py').read_text(encoding='utf-8'));f1=ast.parse((here/'l3_plains_stage_v93.py').read_text(encoding='utf-8'))
  a=next(n for n in f0.body if isinstance(n,ast.FunctionDef) and n.name=='fine_review_main');b=next(n for n in f1.body if isinstance(n,ast.FunctionDef) and n.name=='fine_review_main')
  b.body=[n for n in b.body if not (isinstance(n,ast.If) and 'approved-25m-holistic-physical-first-step' in ast.unparse(n.test))];assert ast.dump(a)==ast.dump(b)
  save('READBACK.json',dict(status='PREPARED_FIRST_STEP_NO_EROSION',precomparison_assets=len(bound),old_dispatch_ast_exact=True,profile_sha256=sha(profile),layouts=0,terrain_attempts=0))
  print('Prepared first physical step; full pre-comparison gate passes',flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
