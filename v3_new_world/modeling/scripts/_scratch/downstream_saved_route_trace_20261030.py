"""Bounded saved-array diagnosis; no terrain publication.
REUSE CHECK: final native survey supplies ten exact regression coordinates;
reuse E4 receivers and the existing edge-fill diagnostic, across saved stages.
This throwaway analysis is not imported or a production pipeline component.
"""
import sys,json,hashlib,time,os
from pathlib import Path
import numpy as np
import cearoi_erosion_v4 as E4
import cearoi_s12_sheet_geom_v1 as SG
import l3_mountain_lem_v62 as D
start=time.perf_counter();root=Path(__file__).resolve().parents[4]
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'));out=Path(sys.argv[2]);assert not out.exists()
receipt=root/'Review/overlays and ai output/LP_downstream_final_20261030/hydrology/READBACK.json'
survey=json.loads(receipt.read_text(encoding='utf8'));examples=survey['prescribed_regression_examples']
points=[tuple(r['source_yx']) for r in examples];rows=cfg['stages'];cmd=rows[0]['command']
with np.load(Path(cmd[cmd.index('--field')+1])/'lp_uplift_field.npz') as f:
 cls=f['source_cls'];wet=f['source_selected_water']|np.isin(cls,(0,1,2))|(f['source_lake_id']>0)
 phys=f['source_water_surface_m'];body=f['source_water_body_code'];fid=f['source_water_feature_id']
H,W=cls.shape;geo=SG.sheet_geom(cfg['slug'],H,W)
y0,x0,y1,x1=2150,2630,2250,2810;sw=np.s_[y0:y1,x0:x1];h,w=y1-y0,x1-x0
gm=geo.geom_grid(np.arange(y0,y1),np.arange(x0,x1));metric=[np.ascontiguousarray(gm[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
seeds=wet[sw].copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
stage_paths=[('accepted',rows[0]['before'])]+[(r['stage'],r['height_output']) for r in rows if r['stage']!='routingQA']
results=[];subject=np.s_[3714:3786,3691:3785];mask=cls[subject]==5
accepted=np.load(rows[0]['before'],mmap_mode='r');ctx=np.s_[3714-128:3786+128,3691-128:3785+128]
for name,path in stage_paths:
 z=np.load(path,mmap_mode='r');q=np.asarray(z[sw],float)
 recv,_=E4.steepest_receivers(q.ravel(),seeds,*metric,h,w,False);traces=[]
 for sy,sx in points:
  cur=(sy-y0)*w+sx-x0;trail=[]
  for _ in range(h*w):
   yy,xx=divmod(int(cur),w);trail.append([yy+y0,xx+x0,float(q[yy,xx])]);nxt=int(recv[cur])
   if nxt<0:break
   cur=nxt
  else:raise AssertionError('receiver cycle')
  gy,gx=yy+y0,xx+x0
  traces.append(dict(source_yx=[sy,sx],terminal_yx=[gy,gx],terminal_water=bool(wet[gy,gx]),context_edge=yy in (0,h-1) or xx in (0,w-1),path=trail))
 local=np.asarray(z[ctx],float);dep=D._fill_from_edge(local,np.ones(local.shape,bool))-local
 delta=z[subject][mask]-accepted[subject][mask]
 results.append(dict(stage=name,path=path,traces=traces,subject_changed=int(np.count_nonzero(delta)),max_raise_m=float(delta.max()),max_lower_m=float(delta.min()),
  neighboring_low_m=float(z[3734,3768]),neighboring_closure_m=float(dep[3734-(3714-128),3768-(3691-128)]),accepted_outlet_closure_m=float(dep[3754-(3714-128),3724-(3691-128)])))
for observed,expected in zip(results[-1]['traces'],examples):assert observed['terminal_yx']==expected['final_terminal_yx'] and not observed['context_edge']
qa=rows[-1]['command'];qadir=Path(qa[qa.index('--out')+1]);cond=np.load(qadir/'lp_conditioning.npy',mmap_mode='r')
terminals=[]
for y,x in sorted({tuple(r['final_terminal_yx']) for r in examples}):
 terminals.append(dict(yx=[y,x],conditioning_m=float(cond[y,x]),class_code=int(cls[y,x]),selected_water=bool(wet[y,x])))
water_points=[]
for y,x in sorted({tuple(r['incoming_terminal_yx']) for r in examples}):
 water_points.append(dict(yx=[y,x],body_code=int(body[y,x]),feature_id=int(fid[y,x]),physical_surface_m=float(phys[y,x]),working_m=float(accepted[y,x])))
out.mkdir();result=dict(seconds=time.perf_counter()-start,analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),survey_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest(),
 context_bbox=[y0,x0,y1,x1],stages=results,final_terminal_conditioning=terminals,original_water_terminals=water_points,
 limitation='Complete traced paths in this context are checked against full-sheet terminals. Conditioning is saved QA spill depth, not a new hydraulic model. No terrain changed.')
with (out/'DIAGNOSIS.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps({k:v for k,v in result.items() if k!='stages'}))
