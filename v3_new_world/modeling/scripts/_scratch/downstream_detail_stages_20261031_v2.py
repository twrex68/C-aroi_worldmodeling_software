"""Read F's observational samples with the existing ETOPO/F5 instruments."""
import json,sys,os,time,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import c1_dem_anchors_v1 as DA
import cearoi_s12_sheet_geom_v1 as SG
t=time.perf_counter();root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1'
generation=Path(sys.argv[1]);out=Path(sys.argv[2]);assert not out.exists()
rep=json.loads((generation/'lp_heights_v17.json').read_text(encoding='utf8'));samples=np.load(generation/'detail_samples.npz');geo=SG.sheet_geom('lp',7572,8192);records=[]
stages=['incoming','recipe_base','variety','prerelief','dissection_coarse','dissection_mid','dissection_fine','before_conservation','after_conservation','before_held_restore','after_held_restore','final']
for spec in rep['detail_samples']['spec']:
 name=spec['name'];box=spec['bbox'];y0,x0,y1,x1=box;dy,dx=geo.step_at((y0+y1)/2,(x0+x1)/2);ny,nx=round((y1-y0)*dy/2),round((x1-x0)*dx/2)
 get=lambda label:samples[name+'__'+label]
 native_free=(get('class')==12)&~get('held')&~get('water')
 zoom=lambda a,order:nd.zoom(a,(ny/a.shape[0],nx/a.shape[1]),order=order)
 free=zoom(native_free.astype('uint8'),0).astype(bool);land=zoom((~get('water')).astype('uint8'),0).astype(bool)
 mask=(nd.distance_transform_edt(free)*2>10);mask[:8]=False;mask[-8:]=False;mask[:,:8]=False;mask[:,-8:]=False
 seed=~land;seed[[0,-1]]=True;seed[:,[0,-1]]=True
 sigma=[.5*np.sqrt(max((2/v)**2-1,0)) for v in (dy,dx)]
 rec=dict(sample=name,bbox=box,grid_km=2,eligible_plain_cells=int(native_free.sum()),mask_cells=int(mask.sum()),stages=[],recipes={},references=[])
 for k in ('depth','width','prerelief','floor_frac'):
  q=get('recipe_'+k)[native_free];rec['recipes'][k]=np.percentile(q,[0,50,100]).tolist()
 for label in stages:
  native=get(label);q=zoom(nd.gaussian_filter(native.astype(float),sigma),1);m=DA.metrics(q,2.,mask,land,seed)
  rec['stages'].append(dict(stage=label,metrics=m,eligible_percentiles_m=np.percentile(native[native_free],[0,10,50,90,100]).tolist(),changed_from_incoming=int(np.count_nonzero(native[native_free]!=get('incoming')[native_free]))))
 rec['channel_shares']={scale:float(np.mean(get('channels_'+scale)[native_free])) for scale in ('coarse','mid','fine')}
 for ref in ('allegheny_plateau','appalachian_vr','basin_and_range'):
  p=rf/'etopo2022_windows_20260924_v1'/f'{ref}.npz'
  with np.load(p) as f:q=DA.resample(f['z'],float(np.mean(f['lat'])),2.)
  if q.shape[0]<ny or q.shape[1]<nx:continue
  cy,cx=np.array(q.shape)//2;q=q[cy-ny//2:cy+(ny+1)//2,cx-nx//2:cx+(nx+1)//2];rl=q>0;rs=~rl;rs[[0,-1]]=True;rs[:,[0,-1]]=True
  rec['references'].append(dict(name=ref,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),metrics=DA.metrics(q,2.,mask&rl,rl,rs)))
 records.append(rec)
out.mkdir();result=dict(seconds=time.perf_counter()-t,records=records,source_samples_sha256=hashlib.sha256((generation/'detail_samples.npz').read_bytes()).hexdigest(),analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),limitation='Eligible class-12 sample interiors; same 2 km support mask on Earth. No crop terrain simulation; original F ran with full sheet context. RMS alone does not qualify morphology.')
if '--baseline' in sys.argv:
 import l3_plains_stage_v14 as F
 import l3_seam_grade_v15 as S
 baseline=Path(sys.argv[sys.argv.index('--baseline')+1]);z0=np.load(baseline/'lp_elev_v17.npy',mmap_mode='r');z1=np.load(generation/'lp_elev_v17.npy',mmap_mode='r')
 with np.load(rf/rep['inputs']['field']/'lp_uplift_field.npz') as f:cls=f['source_cls'];protect=f['protect']
 district=F.blocks_to_px(F.DL.load_districts('lp',purpose='terrain')['district'].astype(np.uint8),*cls.shape)
 target=(cls==12)&(district==6);changed=z0!=z1;delta=np.asarray(z1-z0)
 counts=lambda m:{str(int(k)):int(v) for k,v in zip(*np.unique(cls[m],return_counts=True))}
 change=dict(total_cells=int(changed.sum()),in_parameter_class_district=int((changed&target).sum()),outside_parameter_class_district=int((changed&~target).sum()),changed_by_class=counts(changed),outside_by_class=counts(changed&~target),source_protected_changed=int((changed&protect).sum()),delta_percentiles_m=np.percentile(delta[changed],[0,1,50,99,100]).tolist() if changed.any() else [])
 change['outside_delta_percentiles_m']=np.percentile(delta[changed&~target],[0,1,50,99,100]).tolist() if (changed&~target).any() else []
 change['crop_basin_screens']=[]
 for spec in rep['detail_samples']['spec']:
  y0,x0,y1,x1=spec['bbox'];ss=np.s_[y0:y1,x0:x1];before=np.asarray(z0[ss],float);after=np.asarray(z1[ss],float);water=samples[spec['name']+'__water'];seeds=water.copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
  labels,new,filled,dep=S._new_basins(before,after,seeds);rows=[]
  for label in new:
   m=labels==label
   if m.sum()<S.FILL_MIN_CELLS:continue
   rows.append(dict(cells=int(m.sum()),max_depth_m=float((filled-after)[m].max()),touches_edge=bool(m[[0,-1]].any() or m[:,[0,-1]].any())))
  change['crop_basin_screens'].append(dict(sample=spec['name'],new_basins=rows,limitation='Crop boundary screen; not full-catchment hydraulic certification'))
 result['pilot_vs_baseline']=change
 result['baseline_height_sha256']=hashlib.sha256((baseline/'lp_elev_v17.npy').read_bytes()).hexdigest()
with (out/'READBACK.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result))
