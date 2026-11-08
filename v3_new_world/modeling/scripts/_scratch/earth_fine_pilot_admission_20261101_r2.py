"""Prepare real reference evidence and frozen inputs for the existing chain.
REUSE CHECK: completion10 typed lifecycle, F53/F54 retained source/solver,
inspector15 fixed-context comparisons, tracker4 content-addressed provenance.
This prepares no terrain heights; visual flags remain false until inspection.
"""
import ast,hashlib,json,os,runpy,sys
from pathlib import Path
import numpy as np
import cearoi_provenance_v1 as PV
import s13_complete_v10 as C
root=Path(os.environ['CEAROI_PROJECT']);scripts=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'fine_pilot_admission_20261101_r2';prior=ev/'fine_pilot_admission_20261101'
sha=PV.sha256
def save(name,value):
 p=out/name
 if name=='usage.json':
  p=prior/name;assert json.loads(p.read_text())==value;return p
 with p.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
 return p
asset=lambda p:dict(path=str(Path(p).resolve()),sha256=sha(Path(p)))
digest=lambda a:hashlib.sha256(json.dumps(a,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def member(p,key):
 with np.load(p) as d:a=d[key]
 header=json.dumps(dict(shape=list(a.shape),dtype=a.dtype.str),sort_keys=True).encode()
 return dict(**asset(p),member=key,array_sha256=hashlib.sha256(header+b'\0'+np.ascontiguousarray(a).tobytes()).hexdigest())
source=ev/'fine_source_support_20261031/fine_source_support.npz';guard=ev/'fine_transfer_check_20261031/transfer_guard.npz';current=ev/'target_branch_height_order_20261101_r2';sample=ev/'earth_sampling_20261101/sampled_sources.npz'
qualification=ev/'fine_source_support_20261031/QUALIFICATION.json';support=json.loads(qualification.read_text());native=Path(support['source_path'])
with np.load(native) as n:assert np.all(n['source_cls'][n['basin']]==12) and np.all(n['district'][n['basin']]==6)
with np.load(guard) as g:affected=g['allowed']
labels=np.zeros(affected.shape,np.uint8);labels[affected]=12
maskpath=prior/'family_masks.npz'
with np.load(maskpath) as saved:assert np.array_equal(saved['labels'],labels) and np.array_equal(saved['affected'],affected)
family='plains/rolling_dendritic';generation='lp_rolling_gis_75m_20261101_candidate1';profile=out/'profile.json';output=root/'v3_new_world/modeling/intermediates/rf1'/generation
command=['l3_plains_stage_v54.py','--fine-review',str(profile),'--out',str(output)]
qualification_paths=[source,guard,qualification,native,Path(support['source_record_path']),sample,current/'placement/placement.npz',current/'placement/PLACEMENT.json',current/'assembly/source_context.npz',current/'witness/witness.npz',ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json',ev/'source_eligibility_20261031/INSPECTION.json',ev/'source_eligibility_20261031/source_masks.npz',ev/'source_adaptation_20261031/READBACK.json']
inputs={str(p):sha(p) for p in qualification_paths}
inventory=dict(schema='earth-family-inventory-v1',generation_id=generation,stage='stageF',labels=member(maskpath,'labels'),family_codes={family:12},affected_counts={family:int(affected.sum())},terrain=asset(source),native_class_district_proof=dict(native=asset(native),complete_basin_cells=1978,class_id=12,district_id=6,author_subclass='Rolling, dendritically dissected plains (recommended)'))
inv=prior/'inventory.json';assert json.loads(inv.read_text())==inventory
inspection=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text());references=[]
for rec in inspection['references']:
 ident=rec['spec']['id'];geo=rec['geometry'];imagery=rec['imagery'];us=ident in ('nebraska_loess','kansas_west','georgia_plain');uy=ident=='uruguay_lomadas'
 url=('https://www.usgs.gov/the-national-map-data-delivery/gis-data-download' if us else 'https://catalogodatos.gub.uy/dataset/ide-ortoimagen-mdt-de-cobertura-nacional/resource/e33f0906-3b82-4a98-ad83-c9862eb5e86e' if uy else 'https://api-coverages.idee.es/collections/EL.ElevationGridCoverage_25830_5_PB')
 references.append(dict(id=ident,example_key=ident+':author-selected-20261031',source_url=url,bounds_wgs84=geo['sampled_centre_bounds'],vertical_datum=geo['native_vertical_datum'],native_resolution_m=max(geo['source_members'][0]['native_sample_steps_m']),effective_resolution_m=75.,
  family_match='Author-selected rolling, dendritically dissected plain; source lithology/climate not transferred.',limitations=rec['spec']['limitations']+geo['limitations']+['Absolute delivery accuracy is not certified; only relative morphology is seeded. Scientific imagery may precede the elevation acquisition.','Bounds enclose full source context; actual allowed subwindow, member and source nodes are separately hash-bound.'],geographic_region='North America' if us else 'South America' if uy else 'Europe',high_fidelity_reviewed=True,
  dem=member(sample,ident+'_original_mean'),scientific_image=dict(**asset(ev/'source_eligibility_20261031/source_masks.npz'),member=ident+'_imagery_rgb',raw_image=imagery),source_metadata=asset(ev/'source_eligibility_20261031/INSPECTION.json'),approved_boxes_km=rec['spec']['include_boxes_km'],excluded_boxes_km=rec['spec']['exclude_boxes_km']))
entries=[]
for ref in references:
 for kind,status in [('accepted-source-method','retained'),('rejected-regular-blocks','rejected'),('candidate1','planned')]:
  entries.append(dict(usage_id=ref['id']+':'+kind,generation_id=generation if kind=='candidate1' else kind,stage='stageF',family=family,reference_id=ref['id'],example_key=ref['example_key'],bounds_wgs84=ref['bounds_wgs84'],transform_id='complete-branch-grafts-F53' if kind=='candidate1' else kind,status=status))
usage=save('usage.json',dict(schema='earth-reference-usage-v1',entries=entries,scope='Conservative enclosing source footprints; actual source-node/rotation/target bindings in frozen placement manifest.',placement=asset(current/'placement/PLACEMENT.json')))
process=dict(geological_context='Authored class-12 district-6 rolling plains; no verified local substrate permits invented cuestas or benches.',structure_and_lithology='Unspecified local substrate; Earth structure is morphological inspiration, not assigned geology.',climate_and_water='Saved seasonal Dsa/Dfa source controls: precipitation 711–751 and runoff 258–339 mm per 360 days; not a newly calibrated erosion simulation.',process_sequence='Retain regional bed; adapt complete GIS-derived branching units; match full shared source contacts; constrained gradient integration; independently check actual drainage and fine morphology.',sediment_sources_and_sinks='No new sediment flux or depositional history computed by this static morphology pilot.',boundary_conditions='All held terrain, accepted carving/outlet and complete terminal transfer remain immutable; no prescribed lakes in editable cells.',time_and_length_scales='Static adaptation, not geological time integration. Actual retained <=75 m grid; multiscale Earth-detail diagnostics.',resolution_limits='Native sources approximately 2.5–10 m, accepted 75 m area means; comparisons apply the same footprint operator to source and target; native accuracy and imagery epoch limitations recorded per example.',primary_sources=['https://www.howardzzh.com/research/terrain/doc/terrain_TVCG2007_lowres.pdf','https://esurf.copernicus.org/articles/7/549/2019/','modeling/derivations/earth_feature_adaptation_v1.md'])
row=dict(generation_id=generation,families=[family],coverage_reviewed=True,affected_mask=member(maskpath,'affected'),family_inventory=asset(inv),process_model=process,reference_usage_ledger=asset(usage),seed_adaptation={family:dict(reference_ids=[r['id'] for r in references],exact_copy=False,transform='Complete multi-source branch grafts, integer rotations/translations, shared-contact gradient fit; final measured no-copy/repetition remains pending.',geography_binding='F53 actual fixed height order and complete held terminal transfer, source support preserved.',reuse_limits='No arbitrary reuse quota; record complete per-feature counts and measure output repetition before acceptance.',selection_rationale='Six source selections and repaired connected source-method field explicitly accepted by author.')})
contract=dict(schema='earth-reference-lifecycle-v1',families={family:references},stages={'stageF':row})
producer=scripts/'l3_plains_stage_v54.py';chain=scripts/'c1_s12_medium_chain_v49.py';inspector=scripts/'_scratch/earth_source_inspection_20261031_v16.py'
code_paths=set([producer,chain,inspector,scripts/'c1_tracked_run_v4.py',Path(__file__).resolve()])
for p in list(code_paths):code_paths.update(PV.local_imports(p))
code={str(p):sha(p) for p in sorted(code_paths)}
cfg=dict(scope='approved-75m-rolling-plains-review',approved=True,authority='Author approvals 31 October–1 November; accepted connected branch field; unchanged bounded pilot',attempt=1,output=str(output),contract=str(out/'contract.json'),source=str(source),guard=str(guard),assembly=str(current/'assembly/source_context.npz'),witness=str(current/'witness/witness.npz'),qualification=str(qualification),inputs=inputs,code=code,solver_seconds=850,inspector=str(inspector),evidence_root=str(ev),before_review=str(out/'before'),after_review=str(output/'comparison'),candidate_limit=1,retry_limit=1,final_terrain_accepted=False)
save('profile.json',cfg)
old_argv=sys.argv;sys.argv=[str(inspector),'--fine-pilot-review',str(profile),'--phase','before','--out',cfg['before_review']]
try:runpy.run_path(str(inspector),run_name='__main__')
except SystemExit as e:
 if e.code not in (None,0):raise
finally:sys.argv=old_argv
before=json.loads((out/'before/READBACK.json').read_text());comparison={}
for r in before['comparisons']:
 comparison[r['id']]=dict(matched_physical_scale=True,matched_effective_resolution=True,metrics=dict(earth=r['earth']['band_rms_m'],target=r['target']['band_rms_m']),topology=dict(earth=r['earth']['raw_d8_junctions_in_core'],target=r['target']['raw_d8_junctions_in_core'],scope=r['earth']['topology_scope']),visual_reviewed=False,comparison_image=asset(out/'before/comparison.png'))
overlaps=C._earth_usage(row,{family:references},[family],'stageF',lambda a:Path(a['path']))
proof=dict(stage='stageF',phase='before',command_sha256=digest(command),reference_set_sha256=digest({family:references}),terrain=[asset(source)],input_hashes=inputs,comparisons={family:comparison},reuse_assessment=dict(**overlaps,rationale='Accepted source-method bank is intentionally reused for this one actual pilot; complete branch recomposition must pass final output no-copy and cross-region repetition checks. Rejected earlier neighbourhood placement is not adopted.'))
pre=save('before_proof.json',proof);row['before']=asset(pre);row['after']=dict(path=str(out/'after_proof.json'));save('contract.json',contract)
# Verify refusal until a real image inspection, without claiming a false pass.
try:C.earth_reference_evidence(out/'contract.json','stageF','before',command,input_hashes=inputs,project=root)
except ValueError as e:assert 'visual inspection' in str(e),str(e)
else:raise AssertionError('Uninspected image admitted')
missing=[]
for p in [producer,*PV.local_imports(producer)]:
 h=sha(p);dest=PV.CODE_STORE/h[:2]/(h+p.suffix)
 if not dest.exists():missing.append(str(dest))
dirs=sorted({str(Path(p).parent) for p in missing if not Path(p).parent.exists()})
save('PREPARATION.json',dict(status='ACTUAL_PRECOMPARISON_AWAITS_INSPECTION',producer_sha256=sha(producer),chain_sha256=sha(chain),inspector_sha256=sha(inspector),before_plate_sha256=before['plate_sha256'],tracker_missing_code_paths=missing,tracker_missing_directories=dirs,tracker_additional_path_events=len(missing)+len(dirs),candidate_launched=False,layouts=1))
print(json.dumps(dict(status='ACTUAL_PRECOMPARISON_AWAITS_INSPECTION',tracker_code_paths=len(missing),tracker_directories=len(dirs))),flush=True)
