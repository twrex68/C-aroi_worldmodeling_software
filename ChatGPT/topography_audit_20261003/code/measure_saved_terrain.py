"""Independent NumPy measurements of saved terrain. No simulation, producer imports or source writes."""
from pathlib import Path
import hashlib, json, math, time
import numpy as np
OUT=Path(__file__).resolve().parents[1]; ROOT=OUT.parents[1]
RF=ROOT/'v3_new_world/modeling/intermediates/rf1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(n,x):(OUT/'evidence'/n).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8')
def arr(g,suffix,slug='ela_tarem'):return np.load(RF/g/f'{slug}_{suffix}.npy',mmap_mode='r')
t0=time.perf_counter()
args=read(OUT/'evidence/recorded_stage_arguments.json')['sheets']
metadata={}; candidates=read(OUT/'evidence/baseline_candidates.json')
for c in candidates:
 s,tag=c['slug'],c['tag']; integ=read(RF/f'drainage_integrity_{tag}_{s}'/'integrity.json')
 row={k:integ.get(k) for k in ('locked_bitexact','floors_respected','cut_cap_respected','sanctioned','after','cut','fill')}
 for k in ('cut','fill'):row[k]={kk:vv for kk,vv in row[k].items() if kk!='top_sites'}
 row['reported_unresolved_gt1000_top40']=[r for r in integ['after']['worst'] if r['kind']=='UNRESOLVED' and r['area_km2']>1000]
 row['warning']='Report extraction, not independent whole-sheet flood recomputation; worst list is truncated.'
 if s in args:
  d=read(RF/args[s]['driver']['from_stage']/'report.json'); row['stageD']={k:d.get(k) for k in ('producer','all_green','gates','range_mean_m','seconds','step_km')}
  fgen=args[s]['plains']['from_stage']; f=read(RF/fgen/f'{s}_heights_v17.json')
  row['stageF']={k:f.get(k) for k in ('producer','gates','all_green','params')}
  row['stageF_stage_keys']=list(f.get('stage',{}))
  row['stageF_super_rivers']={k:v for k,v in f.get('stage',{}).items() if 'super' in k}
 metadata[s]=row
dump('all_sheet_report_summary.json',metadata)

part=np.load(RF/args['ela_tarem']['partition']/'ela_tarem_partition.npz')
cls=part['cls']; land=part['land_final'].astype(bool)
stages={
 'baseline_final':arr('drainage_integrity_20261001_c2_ela_tarem','elev_integrity'),
 'baseline_D':arr(args['ela_tarem']['driver']['from_stage'],'lem'),
 'm2_D_raw':arr('mountain_lem_20261003_m2_ela_tarem','lem_raw'),
 'm2_D_fit':arr('mountain_lem_20261003_m2_ela_tarem','lem'),
 'm2_seam':arr('seam_grade_20261003_m2_ela_tarem','lem'),
 'm2_E':arr('glacial_20261003_m2_ela_tarem','glacial'),
 'm2_F':arr('heights_v17_20261003_m2_ela_tarem','elev_v17'),
 'm2_collapse':arr('sea_cliff_collapse_20261003_m2_ela_tarem','elev_collapsed'),
 'm2_IA':arr('interiors_a_20261003_m2_ela_tarem','elev_interiors'),
 'm2_IB':arr('interiors_b_20261003_m2_ela_tarem','elev_interiors'),
 'm2_IB2':arr('interiors_b2_20261003_m2_ela_tarem','elev_interiors'),
 'm2_final':arr('drainage_integrity_20261003_m2_ela_tarem','elev_integrity')}
classstats={}
for name,z in stages.items():
 sums=np.zeros(256); counts=np.zeros(256,dtype=np.int64); mn=np.full(256,np.inf); mx=np.full(256,-np.inf)
 for y in range(0,z.shape[0],128):
  c=cls[y:y+128].ravel(); v=np.asarray(z[y:y+128]).ravel()
  sums+=np.bincount(c,weights=v,minlength=256); counts+=np.bincount(c,minlength=256)
  for k in np.unique(c):
   a=v[c==k]; mn[k]=min(mn[k],float(a.min())); mx[k]=max(mx[k],float(a.max()))
 classstats[name]={str(k):dict(cells=int(counts[k]),mean_m=float(sums[k]/counts[k]),min_m=float(mn[k]),max_m=float(mx[k])) for k in np.flatnonzero(counts)}
dump('et_exact_class_statistics.json',classstats)

pairs=[('baseline_D','m2_D_fit'),('baseline_final','m2_final'),('m2_D_raw','m2_D_fit'),('m2_D_fit','m2_seam'),
 ('m2_seam','m2_E'),('m2_E','m2_F'),('m2_collapse','m2_IA'),('m2_IA','m2_IB'),('m2_IB','m2_IB2'),('m2_IB2','m2_final')]
deltas=[]
for na,nb in pairs:
 a,b=stages[na],stages[nb]; changed=0; change100=0; total=0; sumd=0.; absd=0.; mind=np.inf; maxd=-np.inf; wm=0.; wc=0
 for y in range(0,a.shape[0],128):
  m=land[y:y+128]; d=np.asarray(b[y:y+128],dtype=np.float64)-a[y:y+128]; v=d[m]; total+=v.size
  changed+=int(np.count_nonzero(v)); change100+=int(np.count_nonzero(abs(v)>100)); sumd+=v.sum(); absd+=abs(v).sum()
  if v.size: mind=min(mind,float(v.min())); maxd=max(maxd,float(v.max()))
  w=d[~m]
  if w.size:wm=max(wm,float(abs(w).max()));wc+=int(np.count_nonzero(w))
 deltas.append(dict(before=na,after=nb,land_cells=total,changed_land=changed,land_changed_gt100m=change100,
   signed_mean_land_m=sumd/total,mean_abs_land_m=absd/total,min_m=mind,max_m=maxd,nonland_changed=wc,nonland_max_abs_m=wm))
dump('et_exact_stage_deltas.json',deltas)

checks={}
for tag in ('20261001_c2','20261003_m1','20261003_m2'):
 g=RF/f'drainage_integrity_{tag}_ela_tarem'; report=read(g/'integrity.json'); cut=np.load(g/'ela_tarem_integrity_cut.npy',mmap_mode='r')
 over=0; maxcut=0.; worst=report['after']['worst']
 for y in range(0,cut.shape[0],128):
  c=np.asarray(cut[y:y+128]); over+=int(np.count_nonzero(c>150)); maxcut=max(maxcut,float(c.max()))
 checks[tag]=dict(independent_cut_gt150_cells=over,independent_max_cut_m=maxcut,
  report_cut_volume_km3=report['cut']['volume_km3'],report_unresolved_share=report['after']['unresolved_share_of_land'],
  reported_unresolved_gt1000_top40=[r for r in worst if r['kind']=='UNRESOLVED' and r['area_km2']>1000],
  largest_gorge_components=report.get('gorges_gt_150m',[])[:5])
dump('et_integrity_comparison.json',checks)

# Kernel-independent arithmetic proof: exp(noise) has mean above one, even with zero-mean input.
rng=np.random.default_rng(20261003); noise=rng.standard_normal(1000000); mult=np.exp(.9*np.clip(noise,-2.5,2.5))
proof=dict(seed=20261003,n=1000000,kvar=.9,unclipped_normal_expected_mean=math.exp(.9**2/2),
 measured_clipped_mean=float(mult.mean()),measured_median=float(np.median(mult)),
 explanation='This proves multiplier bias, not a predicted terrain-height change. Feedback, uplift and fitting are nonlinear.',
 normalization_locality_example={'old_multipliers':[1,2], 'old_normalized':[2/3,4/3],
  'append_unrelated_multipliers':[3,4], 'old_cells_after_global_renormalization':[.4,.8]})
dump('erodibility_arithmetic_probe.json',proof)

shas=[]
for name in ('baseline_final','baseline_D','m2_D_raw','m2_D_fit','m2_final'):
 p=Path(stages[name].filename); h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 shas.append(dict(role=name,path=p.relative_to(ROOT).as_posix(),sha256=h.hexdigest(),bytes=p.stat().st_size))
dump('measured_input_hashes.json',shas)
print(json.dumps(dict(seconds=round(time.perf_counter()-t0,1),range_class4={k:v.get('4') for k,v in classstats.items()},
 integrity=checks,arithmetic=proof),indent=2))
