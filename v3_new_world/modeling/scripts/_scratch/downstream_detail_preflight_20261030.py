"""Throwaway saved-terrain comparison, no production import or terrain change.
REUSE CHECK: existing final plate defines samples; c1_dem_anchors_v1 provides
ETOPO sampling/metrics; existing stage contracts provide saved predecessors.
"""
import json,sys,time,hashlib,os
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import cearoi_s12_sheet_geom_v1 as SG
import c1_dem_anchors_v1 as DA
t=time.perf_counter();root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1'
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'));out=Path(sys.argv[2]);assert not out.exists();rows=cfg['stages']
frow=next(r for r in rows if r['stage']=='stageF');cmd=frow['command'];field=Path(cmd[cmd.index('--field')+1])/'lp_uplift_field.npz'
with np.load(field) as f:
 cls=f['source_cls'];wet=f['source_selected_water']|np.isin(cls,(0,1,2))|(f['source_lake_id']>0)
 masks={k:f[k] for k in ('protect','outlets','source_fixed_bank','source_valley_active','source_water_island')}
 ref=f['source_reference_m'];base=f['z_start']
lem=Path(cmd[cmd.index('--lem')+1]);glacial=Path(cmd[cmd.index('--glacial')+1]);dom=np.load(lem/'lp_lem_domain.npy',mmap_mode='r');touched=np.load(glacial/'lp_glacial_touched.npy',mmap_mode='r')
masks.update(lem_domain=dom,glacial_touched=touched)
paths=[('accepted',Path(rows[0]['before']))]+[(r['stage'],Path(r['height_output'])) for r in rows if r['stage']!='routingQA']
paths+=[('F80',rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy')]
geom=SG.sheet_geom('lp',*cls.shape);records=[]
hist=lambda a:{str(int(k)):int(v) for k,v in zip(*np.unique(a,return_counts=True))}
def metrics(q,land):
 core=nd.distance_transform_edt(land)*2>5;core[:8]=False;core[-8:]=False;core[:,:8]=False;core[:,-8:]=False
 seeds=~land;seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
 return DA.metrics(q,2.,core,land,seeds)
for label,box,refs in [('inland',(3300,5300,3440,5440),['basin_and_range']),('inland_inset',(3310,5310,3430,5430),['allegheny_plateau','appalachian_vr']),('lone_context',(3698,3671,3802,3805),['alps']),('fjord',(700,3550,840,3690),['norway_fjords'])]:
 y0,x0,y1,x1=box;ss=np.s_[y0:y1,x0:x1];dy,dx=geom.step_at((y0+y1)/2,(x0+x1)/2);ny,nx=round((y1-y0)*dy/2),round((x1-x0)*dx/2)
 land=nd.zoom((~wet[ss]).astype('uint8'),(ny/(y1-y0),nx/(x1-x0)),order=0).astype(bool);surfaces=[];previous=None
 for name,path in paths:
  z=np.load(path,mmap_mode='r');native=np.asarray(z[ss],float);sigma=[.5*np.sqrt(max((2/v)**2-1,0)) for v in (dy,dx)]
  q=nd.zoom(nd.gaussian_filter(native,sigma),(ny/native.shape[0],nx/native.shape[1]),order=1)
  surfaces.append(dict(stage=name,changed_from_previous=None if previous is None else int(np.count_nonzero(native!=previous)),metrics=metrics(q,land),min_max_m=[float(native.min()),float(native.max())]));previous=native
 earth=[]
 for name in refs:
  p=rf/'etopo2022_windows_20260924_v1'/f'{name}.npz'
  with np.load(p) as f:q=DA.resample(f['z'],float(np.mean(f['lat'])),2.);center=[float(np.mean(f['lat'])),float(np.mean(f['lon']))]
  ey,ex=np.array(q.shape)//2;assert q.shape[0]>=ny and q.shape[1]>=nx
  q=q[ey-ny//2:ey+(ny+1)//2,ex-nx//2:ex+(nx+1)//2];earth.append(dict(reference=name,center=center,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),metrics=metrics(q,q>0)))
 held=masks['protect'][ss]|masks['outlets'][ss]|masks['source_fixed_bank'][ss]|masks['source_valley_active'][ss]|masks['source_water_island'][ss]|wet[ss]|dom[ss]|touched[ss]
 records.append(dict(sample=label,bbox=box,comparison_shape=[ny,nx],step_km=2,classes=hist(cls[ss]),cells=int(cls[ss].size),dry_cells=int((~wet[ss]).sum()),masks={k:int(v[ss].sum()) for k,v in masks.items()},held_lower_bound=int(held.sum()),free_upper_bound=int((~held&~wet[ss]).sum()),source_start_min_max=[float(base[ss].min()),float(base[ss].max())],surfaces=surfaces,earth=earth))
rep=json.loads((Path(frow['height_output']).parent/'lp_heights_v17.json').read_text(encoding='utf8'))
result=dict(seconds=time.perf_counter()-t,source_sha256=hashlib.sha256(field.read_bytes()).hexdigest(),analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),samples=records,stageF_report=rep,
 limitation='Selected detail crops, not complete regions. Same physical extent and 2 km sampling; 2-6 km band resolution-limited. Earth windows are morphology comparators, not automatic relief targets. Held mask is a lower bound excluding pass-frame additions and special rift releases. No new terrain or image.')
if '--stdout' in sys.argv:
 print('RESULT_JSON '+json.dumps(result))
else:
 out.mkdir()
 with (out/'READBACK.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print('Comparison complete',result['seconds'])
