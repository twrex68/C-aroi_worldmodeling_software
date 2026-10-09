"""Validate audit deliverables and write machine-readable handoff records. No producer execution."""
from pathlib import Path
import ast,csv,datetime,hashlib,json,re
from PIL import Image
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];EV=OUT/'evidence'
def rd(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(n,v):(EV/n).write_text(json.dumps(v,indent=2,ensure_ascii=False),encoding='utf-8')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
contract={
 'schema_version':'audit-proposal-1','status':'PROPOSED_NOT_AN_EXECUTABLE_VALIDATOR',
 'authority':'Latest explicit author instructions/rulings supersede this proposal',
 'evidence_baseline':'F80/F81; exact paths in baseline_candidates.json',
 'measured_medium':['20261003_m1_ela_tarem','20261003_m2_ela_tarem'],
 'late_status':'F124 withdrew erodibility bands and launched m3; reconcile its current state before compute',
 'required_identities':['final_dem_sha256','bed_surface_id','water_surface_id','routing_potential_id','vector_subgrid_id','code_hashes','input_hashes','geometry_id','mask_ids','reference_ids','ruling_ids','continent_ids'],
 'acceptance_parts':['hard_author_constraints','morphology_reference_diagnostics','author_artistic_acceptance'],
 'promotion_requires':['complete_atomic_manifest','final_surface_checks_pass','full_basin_inventory','exceptions_explicit','independent_check','required_author_acceptance'],
 'states':['RUNNING','INCOMPLETE','COMPUTED_FAILED_QA','REVIEW_PENDING','ACCEPTED'],
 'rules':[
  dict(id='sea_cliff',authority='R107/R108',value_m=1100,scope='qualifying final sea cliffs',test='after last terrain-changing stage'),
  dict(id='mountain_basin',authority='R117-9',threshold_km2=1000,comparison='greater_than',scope='complete closed mountain basin inventory',test='physical outlet or explicitly authorized exception'),
  dict(id='large_endorheic_quota',authority='R117-9',maximum=1,scope='per continent',test='explicit identity plus water balance, not old L8 overlap'),
  dict(id='fjord_selection',authority='R117-1/R120',fraction=0.40,scope='eligible shore-reaching systems by count',test='freeze denominator, rounding and larger-system preference from authoritative selection contract'),
  dict(id='fjord_floor',authority='R117-1',mouth_m=-100,upstream_rise_m=5,distance_km_range=[8,15],shore_transition_m=100,scope='selected actual valley systems',test='variable widths, fork continuity, actual termination, resolved or explicit subgrid geometry'),
  dict(id='super_rivers',authority='R97',minimum_by_sheet={'ela_tarem':1,'karas_guran':2,'lp':1},test='successful connected systems after terrain-derived rerouting'),
  dict(id='fixed_author_geography',authority='R124/R125 plus existing feature rulings',test='preserve extent/profile choices and exact masks; exceptions by ID')],
 'proposed_tolerances':{k:None for k in ['cumulative_cut_budget_m','cumulative_fill_budget_m','repair_volume_budget_km3','height_distribution_tolerance','halo_core_delta_tolerance_m','orientation_excess_tolerance','reference_morphology_ranges','runtime_memory_budget']},
 'unset_tolerance_policy':'Calibrate on matched references/pilot, declare PROPOSED, freeze before tests; never fill with invented universal standards.',
 'non_goals':['ArcGIS translation audit','global research-grade tectonic or ice-flow reimplementation','new all-sheet rollout without prerequisites']}
dump('acceptance_contract_proposed.json',contract)
rows=[
 ('A1','High','Erosion/fitting conflict','Measured; source-confirmed','W2/W3','Bound erosion allowance and constrained grade','Final hypsometry and lower repair burden'),
 ('A2','High','Biased erodibility variation','F124 bands withdrawn','W0/W1','Reconcile completed tests; inspect m3','Do not repeat E1; final heights and visual form'),
 ('A3','High','Restricted valley scaffold','Stage images; F124 corroboration','W2/W3','Editable varied valley/ridge graph','Comb reduction with authored profile preserved'),
 ('A4','High','Routing cannot supply art direction','Source; hypothesis for ablation','W2/W4','Separate graph/planform/cross-section/routing','Network and morphology transfer'),
 ('A5','Critical','Local outlet flag misses final basins','Recorded final failures; source-confirmed','W1','Complete final inventory and outlet proof','Final exact-hash basin pass'),
 ('A6','High','Large corrective cuts','Independent counts; recorded volumes','W3/W4','Cumulative budgets and designed outlets','Bounded incision/fill and actual drainage'),
 ('A7','High','Sanctioning and water semantics','Source-confirmed concerns','W1/W4','Basin/continent IDs and lake balance','No broad overlap exemption; conserved routing'),
 ('A8','High','Incomplete/scaled reference validation','Cache and renderer source','W1/W2','Stratified atlas and equal-scale plates','Coverage and honest comparisons'),
 ('A9','High','Artistic and geometric reference roles mixed','Selected image inspection','W2','Annotated reference cards and editable controls','Author choice grounded in correct source role'),
 ('A10','Critical','Weak completion/cache/promotion checks','Chain v2 and v3 source','W0/W1','Atomic compatible completion and final acceptance','Partial/red output cannot promote'),
 ('A11','High','Later edits invalidate early gates','F123; chain v3 still ends with integrity','W1/W5','Dependency-aware final checks','All hard gates on final hash'),
 ('A12','Medium/High','Display and subcell geometry confused','Historical evidence; resolution analysis','W1/W4','Native diagnostics and local/vector detail','No coarse-raster proof of unresolved features')]
with (EV/'finding_register.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f);w.writerow(['id','priority','finding','evidence_status','work_packages','action','acceptance_evidence']);w.writerows(rows)
docs=list(OUT.glob('*.md'))+list((OUT/'prompts').glob('*.md'))+list((OUT/'figures').glob('*.md'))
external={};broken=[];words={}
for p in docs:
 t=p.read_text(encoding='utf-8');words[p.relative_to(OUT).as_posix()]=len(t.split())
 for label,target in re.findall(r'!?\[([^\]]*)\]\(([^\)]+)\)',t):
  target=target.strip('<>')
  if target.startswith('https://'):
   external.setdefault(target,dict(title=label,url=target,cited_in=[]))['cited_in'].append(p.relative_to(OUT).as_posix())
  elif not target.startswith('#'):
   path=p.parent/target.split('#')[0]
   # These two files are generated by this validation pass.
   if not path.exists() and path.name not in ['package_validation.json','external_sources.json']:
    broken.append(dict(document=p.name,target=target))
for x in external.values():x['cited_in']=sorted(set(x['cited_in']));x['review_date']='2026-10-03';x['source_type']='Primary agency, provider documentation or author/research publication'
dump('external_sources.json',list(external.values()))
bad_json=[]
for p in EV.glob('*.json'):
 try:rd(p)
 except Exception as e:bad_json.append(dict(path=p.name,error=str(e)))
bad_python=[]
for p in (OUT/'code').glob('*.py'):
 try:ast.parse(p.read_text(encoding='utf-8'))
 except Exception as e:bad_python.append(dict(path=p.name,error=str(e)))
snapshot_errors=[]
for r in rd(EV/'source_snapshot_index.json'):
 p=OUT/'sources'/r['path']
 if sha(p)!=r['sha256']:snapshot_errors.append(str(p))
for r in rd(EV/'late_status_snapshot.json')['files']:
 if sha(OUT/r['snapshot'])!=r['sha256']:snapshot_errors.append(r['snapshot'])
input_changed=[]
for r in rd(EV/'measured_input_hashes.json'):
 if sha(ROOT/r['path'])!=r['sha256']:input_changed.append(r['path'])
imgs=[]
for p in (OUT/'figures').glob('*.png'):
 with Image.open(p) as im:
  imgs.append(dict(path=p.name,size=im.size));im.verify()
stats=rd(EV/'et_exact_class_statistics.json'); delta=rd(EV/'et_exact_stage_deltas.json'); integ=rd(EV/'et_integrity_comparison.json')
ratio=stats['m2_D_fit']['4']['mean_m']/stats['baseline_D']['4']['mean_m'];finalratio=stats['m2_final']['4']['mean_m']/stats['baseline_final']['4']['mean_m']
assert abs(100*(1-ratio)-13.39)<.01
assert abs(100*(1-finalratio)-10.80)<.01
assert integ['20261003_m2']['independent_cut_gt150_cells']==13996
assert all(d['nonland_changed']==0 for d in delta)
assert len(rd(EV/'etopo_array_inventory.json'))==16
assert len(rd(EV/'baseline_candidates.json'))==12
assert len(rd(EV/'candidate_and_pilot_reports.json'))==112
report=dict(time=datetime.datetime.now().astimezone().isoformat(),documents=len(docs),word_counts=words,external_sources=len(external),
 broken_local_links=broken,invalid_json=bad_json,invalid_python=bad_python,snapshot_hash_errors=snapshot_errors,measured_input_changed=input_changed,images=imgs,
 numeric_checks='PASS',independent_full_basin_solver='NOT RUN',visual_review='Four analytical plates, locator, original overview and three author reference images inspected',
 m3_final_exists_now=(ROOT/'v3_new_world/modeling/intermediates/rf1/drainage_integrity_20261003_m3_ela_tarem/ela_tarem_elev_integrity.npy').exists(),
 passed=not any([broken,bad_json,bad_python,snapshot_errors,input_changed]))
dump('package_validation.json',report)
manifest=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file() and p.name!='DELIVERY_MANIFEST.json':manifest.append(dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
(OUT/'DELIVERY_MANIFEST.json').write_text(json.dumps(dict(time=report['time'],files=manifest),indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,indent=2))
