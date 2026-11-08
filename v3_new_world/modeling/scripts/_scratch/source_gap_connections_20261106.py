"""Observed-only connection inventory before the approved third gap-method test.
REUSE CHECK: S27 raw_drainage_transfer, F108 extract_earth_valley_sections and
source_gap_cases longest-course traversal. Reuses the kernels; this small
scratch extraction neither fits terrain nor implements a second terrain model.
"""
from pathlib import Path
import os,json,hashlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_connections_20261106';work=ev/'_w_sgconn_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_source_support_v27 as S
import l3_plains_stage_v108 as F
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['production_receiving_plan']['variety_repair']['gap_reconstruction_qualification']['connected_valley_test']['approved'];cases=read(ev/'source_gap_screen_20261106/READBACK.json')['references'];rows=[]
for c in cases:
 assert sha(c['observations'])==c['observations_sha256']
 with np.load(c['observations']) as f:z=f['height_m'];observed=f['observed']
 assert np.isnan(z[~observed]).all();h,w=z.shape;unknown=~observed;safe=ndimage.binary_erosion(observed,np.ones((3,3),bool));rim=observed&ndimage.binary_dilation(unknown,np.ones((3,3),bool));metric={k:np.full(z.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};raw=S.raw_drainage_transfer(z,observed,metric);rr=raw['receivers'].ravel();r=rr.copy();r[~safe.ravel()]=-1
 mass=observed.ravel().astype('i8');length=np.zeros(z.size);up=np.full(z.size,-1,dtype='i8');order=np.flatnonzero(observed.ravel());order=order[np.argsort(-z.ravel()[order])]
 for p in order:
  q=r[p]
  if q<0:continue
  mass[q]+=mass[p];v=length[p]+25*np.hypot(p//w-q//w,p%w-q%w)
  if v>length[q]:length[q]=v;up[q]=p
 incoming=np.flatnonzero(rim.ravel()&(mass>1));incoming=incoming[np.lexsort((incoming,-mass[incoming]))];paths=[];sections=[]
 for p in incoming:
  ids=[int(p)];q=int(up[p])
  while q>=0:ids.append(q);q=int(up[q])
  ids=ids[::-1];yx=np.column_stack(np.unravel_index(ids,z.shape));dist=np.r_[0.,np.cumsum(25*np.hypot(np.diff(yx[:,0]),np.diff(yx[:,1])))];row=dict(kind='observed_path_toward_unknown',port_yx=[int(p//w),int(p%w)],path_yx=yx.tolist(),observed_contributing_cells=int(mass[p]),length_m=float(dist[-1]),last_link_has_complete_observed_stencil=True,connection_across_gap='UNKNOWN')
  if len(ids)>=3 and len(sections)<3:
   # Widest complete measured section supported by this observed path/window.
   # The bounded source window limits width; it is not a universal bank size.
   maxhalf=int(min(h,w)//2)
   for half in range(maxhalf,1,-1):
    try:data,receipt=F.extract_earth_valley_sections(z,observed,yx,dist,25.,half_width_m=half*25.,tangent_span_m=min(250.,dist[-1]),count=1)
    except ValueError:continue
    section=dict(port_yx=row['port_yx'],**{k:v.tolist() for k,v in data.items()},receipt=receipt,bank_completeness='Measured slice only; outer crest and whole valley-bank extent not certified.');sections.append(section);row['section_index']=len(sections)-1;break
  paths.append(row)
 # Candidate receiving courses are visible downhill segments. Their first
 # fringe decision is censored; do not promote them to proven gap outlets.
 exiting=np.flatnonzero(rim.ravel()&(rr>=0)&safe.ravel()[np.maximum(rr,0)]);exits=[]
 for p in exiting:
  ids=[int(p)];q=int(rr[p])
  while q>=0:
   ids.append(q)
   if not safe.ravel()[q]:break
   q=int(r[q])
  yx=np.column_stack(np.unravel_index(ids,z.shape));dist=float(np.sum(25*np.hypot(np.diff(yx[:,0]),np.diff(yx[:,1]))));exits.append(dict(kind='possible_observed_receiving_course',port_yx=[int(p//w),int(p%w)],path_yx=yx.tolist(),length_m=dist,drop_m=float(z.ravel()[p]-z.ravel()[ids[-1]]),final_yx=yx[-1].tolist(),first_step_has_unknown_competitors=True,connection_across_gap='UNKNOWN'))
 exits.sort(key=lambda e:(-e['length_m'],e['port_yx']));labels,n=ndimage.label(unknown,np.ones((3,3),bool));edge_labels=set(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]].tolist())-{0};payload=out/(c['id']+'_observed_connections.npz')
 with payload.open('xb') as f:np.savez_compressed(f,height_m=z,observed=observed,complete_stencil=safe,known_receivers=r.reshape(z.shape),unknown_components=labels);f.flush();os.fsync(f.fileno())
 report=dict(id=c['id'],observations_sha256=c['observations_sha256'],payload=str(payload),payload_sha256=sha(payload),incoming_paths=paths,possible_receiving_paths=exits,sections=sections,unknown_components=n,unknown_components_touching_frame=sorted(edge_labels),hidden_height_or_course_read=False,selected_connections=[],status='OBSERVED_CONNECTION_GUIDANCE_REQUIRES_REVIEW; CROSS_GAP_TOPOLOGY_UNKNOWN');rows.append(report)
with (out/'READBACK.json').open('x') as f:json.dump(dict(status='OBSERVED_ONLY_PORTS_AND_SECTIONS; NO_RECONSTRUCTION',references=rows,layouts=0,physical_steps=0,terrain_attempts=0,limitations=['All contacts retained, no area threshold declares a river.','Paths stop before any incomplete sending stencil; no artificial shoreline routing.','Largest visible branches are candidates, not uniquely determined crossings or final outlets.']),f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps([dict(id=r['id'],incoming=len(r['incoming_paths']),possible_exits=len(r['possible_receiving_paths']),sections=len(r['sections']),unknown_at_frame=r['unknown_components_touching_frame']) for r in rows],indent=2))
