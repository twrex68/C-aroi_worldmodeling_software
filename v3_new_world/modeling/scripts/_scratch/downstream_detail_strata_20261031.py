"""Saved-data class attribution; extends existing detail preflight, no terrain writes."""
import json,sys,time,os,hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import cearoi_s12_sheet_geom_v1 as SG
import l3_plains_stage_v14 as F
t=time.perf_counter();root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1'
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'));out=Path(sys.argv[2]);assert not out.exists()
row=next(r for r in cfg['stages'] if r['stage']=='stageF');cmd=row['command'];field=Path(cmd[cmd.index('--field')+1])/'lp_uplift_field.npz'
box=(3300,5300,3440,5440);y0,x0,y1,x1=box;ss=np.s_[y0:y1,x0:x1]
with np.load(field) as f:
 shape=f['source_cls'].shape
 a={k:f[k][ss] for k in ('source_cls','protect','z_start','source_reference_m','source_plain_active','source_plain_datum_m','source_minimum_land_height_m')}
district=F.blocks_to_px(F.DL.load_districts('lp',purpose='terrain')['district'].astype(np.uint8),*shape)[ss]
geom=SG.sheet_geom('lp',*shape);dy,dx=geom.step_at((y0+y1)/2,(x0+x1)/2)
hist=lambda q:{str(int(k)):int(v) for k,v in zip(*np.unique(q,return_counts=True))}
surfaces={k:v for k,v in a.items() if k in ('z_start','source_reference_m','source_plain_datum_m','source_minimum_land_height_m')}
for r in cfg['stages']:
 if r['stage'] in ('fit_floor','seam','stageE','stageF','final_integrity'):surfaces[r['stage']]=np.asarray(np.load(r['height_output'],mmap_mode='r')[ss])
surfaces['F80']=np.asarray(np.load(rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy',mmap_mode='r')[ss])
records=[]
for c,p in ((12,False),(12,True),(10,False),(10,True)):
 mask=(a['source_cls']==c)&(a['protect']==p);inner=nd.distance_transform_edt(mask,sampling=(dy,dx))>10
 inner[:8]=False;inner[-8:]=False;inner[:,:8]=False;inner[:,-8:]=False
 rec=dict(cls=c,source_protected=p,cells=int(mask.sum()),interior_cells=int(inner.sum()),districts=hist(district[mask]),surfaces={})
 for name,z in surfaces.items():
  if not mask.any():continue
  q=z.astype(float);g6=nd.gaussian_filter(q,(6/dy,6/dx));g15=nd.gaussian_filter(q,(15/dy,15/dx))
  relief=nd.maximum_filter(q,size=(round(30/dy),round(30/dx)))-nd.minimum_filter(q,size=(round(30/dy),round(30/dx)))
  rec['surfaces'][name]=dict(pct_m=np.percentile(q[mask],[0,10,50,90,100]).tolist(),band6_15_rms_m=float(np.sqrt(np.mean((g6[inner]-g15[inner])**2))) if inner.any() else None,relief30_p50_m=float(np.median(relief[inner])) if inner.any() else None)
 records.append(rec)
out.mkdir();result=dict(seconds=time.perf_counter()-t,bbox=box,step_km=[dy,dx],strata=records,source_plain_active_cells=int(a['source_plain_active'].sum()),analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),limitation='Source protection strata, not effective producer release; diagnostic Gaussian sigma bands differ from F5 wavelength instrument. Whole support inside crop required for inner metrics.')
with (out/'READBACK.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result))
