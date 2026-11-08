"""Read-only local receiving alternatives on retained diagnostic, not terrain.
REUSE CHECK: F88 source_guided_drainage_witness excavation-volume edge cost,
S23 retained actual graph and F88 accepted section support. No new engine.
Local search support is the reviewed 2km section span, not a channel width.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_capture_paths_20261102';work=ev/'_w_hcp_local_20261102';out.mkdir();work.mkdir()
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import l3_plains_stage_v88 as F
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['lateral_guidance_review']['status']=='AUTHOR_ACCEPTED'
  src=ev/'holistic_capture_screen_20261102';r=read(src/'READBACK.json');assert sha(src/'support.npz')==r['payload_sha256']
  with np.load(src/'support.npz') as d:good=d['good'];recv=d['receivers'].ravel();exits=d['exits']
  with np.load(ev/'holistic_local_breach_diagnostic_20261102/diagnostic_surface.npz') as d:z=d['height_m']
  with np.load(ev/'holistic_alignment_20261102/alignment.npz') as d:old=d['aligned_m']
  with np.load(ev/'holistic_seed_20261102/seed.npz') as d:analysis=d['analysis']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;anchor=np.ravel_multi_index(ar['anchor_yx'],z.shape)
  sections=ev/'valley_section_review_20261102_r2/sections.npz';assert sha(sections)==ledger['lateral_guidance_review']['sections_sha256']
  with np.load(sections) as d:span=max(float(np.ptp(d[k])) for k in d.files if k.endswith('_offset_m'))
  radius=int(np.ceil(span/25.));rows=[];arrays={};roots=list(np.flatnonzero(analysis.ravel()&good.ravel()))
  for j,(p,entry) in enumerate(zip(exits,r['exits'])):
   y,x=divmod(int(p),w);y0,y1=max(1,y-radius),min(h-1,y+radius+1);x0,x1=max(1,x-radius),min(w-1,x+radius+1)
   sub=z[y0:y1,x0:x1];gh,gw=sub.shape;yy,xx=np.indices(sub.shape);target=good[y0:y1,x0:x1]&(sub<z[y,x]-1e-6*np.hypot(yy+y0-y,xx+x0-x)*25)
   if not target.any():rows.append(dict(exit_index=j,status='NO_LOWER_CORRECT_RECEIVER_IN_LOCAL_SUPPORT'));continue
   ids=np.arange(sub.size).reshape(sub.shape);rr=[];cc=[];vv=[];depth=np.maximum(sub-z[y,x],0.)
   for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
    a=ids[:gh-dy,max(0,-dx):min(gw,gw-dx)].ravel();b=a+dy*gw+dx
    cost=(.5*(depth.ravel()[a]+depth.ravel()[b])+1e-9)*25*25*np.hypot(dy,dx)
    rr.extend((a,b));cc.extend((b,a));vv.extend((cost,cost))
   graph=coo_matrix((np.concatenate(vv),(np.concatenate(rr),np.concatenate(cc))),shape=(sub.size,sub.size)).tocsr()
   start=(y-y0)*gw+x-x0;dist,parent=dijkstra(graph,directed=False,indices=start,return_predecessors=True)
   candidates=np.flatnonzero(target);end=int(candidates[np.argmin(dist[candidates])]);path=[end]
   while path[-1]!=start:
    path.append(int(parent[path[-1]]));assert path[-1]>=0 and len(path)<=sub.size
   path=np.asarray(path[::-1]);py,px=np.divmod(path,gw);global_ids=(py+y0)*w+px+x0
   length=np.r_[0.,np.cumsum(np.hypot(np.diff(py),np.diff(px))*25.)];cap=np.minimum.accumulate(z.ravel()[global_ids]+1e-6*length)-1e-6*length
   arrays['path_'+str(j)]=np.column_stack((py+y0,px+x0,length,z.ravel()[global_ids],cap));roots.append(int(global_ids[-1]))
   rows.append(dict(exit_index=j,analysis_cells=entry['analysis_cells'],status='NUMERICAL_PATH_ONLY',length_m=float(length[-1]),max_cut_m=float(np.max(z.ravel()[global_ids]-cap)),end_yx=[int(py[-1]+y0),int(px[-1]+x0)],cost_m3=float(dist[end])))
  selected=F._earth_receiver_path_union(recv,np.asarray(roots,np.int64),anchor)
  change=(z-old).ravel()[selected];on_edge=np.zeros(z.shape,bool);on_edge[[0,-1]]=True;on_edge[:,[0,-1]]=True;on_edge.ravel()[anchor]=False
  arrays['diagnostic_downstream_union']=selected.reshape(z.shape)
  with (out/'paths.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  report=dict(status='LOCAL_CONNECTION_COST_DIAGNOSTIC_NOT_TERRAIN',source_capture_sha256=r['payload_sha256'],source_sections_sha256=sha(sections),payload_sha256=sha(out/'paths.npz'),search_radius_m=span,paths=rows,
   downstream_cells=int(selected.sum()),downstream_nonreceiver_edge_cells=int(np.sum(selected&on_edge.ravel())),downstream_change_m_percentiles=np.percentile(change,[0,1,50,99,100]).tolist(),layouts=0,terrain_attempts=0,
   limitations=['Minimum excavation paths are geometry diagnostics, not natural valley designs.','Search support is not a prescribed width or a proof no longer connection exists.','Underlying diagnostic remains unaccepted; downstream edits and local cross-sections need joint qualification.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
