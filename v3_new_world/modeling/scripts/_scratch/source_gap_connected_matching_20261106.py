"""Prefit connected-donor admission on approved observed guidance.
REUSE CHECK: r2 rigid contact registration, S27 raw_drainage_transfer and
accepted observed sections. No new fit, terrain field or hidden-target access.
The rigid support screen is method-specific, not a new geography obligation.
"""
from pathlib import Path
import os,json,hashlib,collections,sys,subprocess,argparse
ap=argparse.ArgumentParser();ap.add_argument('--case');args=ap.parse_args()
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_connected_matching_20261106';work=ev/'_w_sgcm_20261106'
if args.case is None:
 out.mkdir();work.mkdir();case_ids=[c['id'] for c in json.loads((ev/'source_gap_screen_20261106/READBACK.json').read_text(encoding='utf-8-sig'))['references']];records=[]
 for ident in case_ids:
  with (work/(ident+'.log')).open('x') as log:subprocess.run([sys.executable,'-B','-m','_scratch.source_gap_connected_matching_20261106','--case',ident],check=True,stdout=log,stderr=log)
  records.extend(json.loads((out/(ident+'_READBACK.json')).read_text())['references'])
 with (out/'READBACK.json').open('x') as f:json.dump(dict(status='CONNECTED_SOURCE_PREFIT_ADMISSION',references=records,physical_steps=0,terrain_attempts=0,method_candidates=0,layouts=0),f,indent=2);f.flush();os.fsync(f.fileno())
 sys.exit(0)
os.environ['NUMBA_CACHE_DIR']=str(work/('n_'+args.case))
import numpy as np
from scipy import ndimage
import l3_source_support_v27 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
ledger=read(ev/'repair25_approved_cycle_20261101.json');approval=ledger['production_receiving_plan']['variety_repair']['gap_reconstruction_qualification']['connected_valley_test']['guidance_review'];assert approval['approved'] and sha(approval['source_receipt'])==approval['source_receipt_sha256'];guides=read(approval['source_receipt'])['references'];cases=read(ev/'source_gap_screen_20261106/READBACK.json')['references'];rows=[]
for c in cases:
 if c['id']!=args.case:continue
 guide=next(g for g in guides if g['id']==c['id']);assert sha(c['observations'])==c['observations_sha256']
 with np.load(c['observations']) as f:values=f['height_m'];observed=f['observed']
 unknown=~observed;h,w=values.shape;required=ndimage.binary_dilation(unknown,np.ones((3,3),bool),iterations=2);section_coords=[];section_values=[]
 for section in guide['sections']:
  points=np.array(section['section_yx'][0]);section_coords.append(points);section_values.append(np.array(section['height_m'][0]));iy=np.floor(points[:,0]).astype(int);ix=np.floor(points[:,1]).astype(int)
  for dy,dx in ((0,0),(0,1),(1,0),(1,1)):required[iy+dy,ix+dx]=True
 ry,rx=np.nonzero(required);ports=[]
 for path in guide['incoming_paths']:
  points=np.array(path['path_yx']);direction=points[-1]-points[-2];entry=points[-1]+direction
  if 0<=entry[0]<h and 0<=entry[1]<w and unknown[tuple(entry)]:ports.append(dict(port=points[-1],direction=direction,mass=path['observed_contributing_cells']))
 # Three strongest directly supported candidates were highlighted in the
 # approved sheet; all remaining contacts remain final-check obligations.
 selected_ports=ports[:3];exits={tuple(p['port_yx']) for p in guide['possible_receiving_paths']};ranked=[];counts=collections.Counter();best=None
 for donor in cases:
  if donor['id']==c['id']:continue
  assert sha(donor['truth'])==donor['truth_sha256']
  with np.load(donor['truth']) as f:native=f['height_m'];native_valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(native.shape,bool)
  for quarter in range(4):
   z=np.rot90(native,quarter).copy();valid=np.rot90(native_valid,quarter).copy();dh,dw=z.shape;metric={k:np.full(z.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};routing=S.raw_drainage_transfer(z,valid,metric)['receivers'];orientation=collections.Counter();localbest=None
   for dy in range(-int(ry.min()),dh-int(ry.max())):
    for dx in range(-int(rx.min()),dw-int(rx.max())):
     orientation['registered_positions']+=1
     if not valid[ry+dy,rx+dx].all():orientation['unknown_donor_support']+=1;continue
     costs=[]
     for points,observed_profile in zip(section_coords,section_values):
      sy=points[:,0]+dy;sx=points[:,1]+dx;iy=np.floor(sy).astype(int);ix=np.floor(sx).astype(int);fy=sy-iy;fx=sx-ix;profile=z[iy,ix]*(1-fy)*(1-fx)+z[iy+1,ix]*fy*(1-fx)+z[iy,ix+1]*(1-fy)*fx+z[iy+1,ix+1]*fy*fx;mid=len(profile)//2;costs.append(float(np.mean(((profile-profile[mid])-(observed_profile-observed_profile[mid]))**2)))
     cost=float(np.mean(costs));connections=[];reason=None
     for port in selected_ports:
      ty,tx=port['port'];node=int((ty+dy)*dw+tx+dx);dest=int(routing.ravel()[node])
      if dest<0:reason='donor_port_is_terminal';break
      py,px=divmod(dest,dw);uy,ux=py-dy,px-dx
      if not(0<=uy<h and 0<=ux<w and unknown[uy,ux]):reason='donor_course_does_not_enter_gap';break
      if np.dot(np.array([uy-ty,ux-tx]),port['direction'])<=0:reason='opposed_entry_direction';break
      path=[]
      while 0<=uy<h and 0<=ux<w and unknown[uy,ux]:
       path.append([int(uy),int(ux)]);dest=int(routing.ravel()[dest])
       if dest<0:reason='donor_course_terminates_inside_gap';break
       py,px=divmod(dest,dw);uy,ux=py-dy,px-dx
      if reason:break
      if not(0<=uy<h and 0<=ux<w and observed[uy,ux]) or (uy,ux) not in exits:reason='no_supported_observed_receiving_course';break
      if not values[ty,tx]>values[uy,ux]:reason='incompatible_observed_receiving_height';break
      connections.append(dict(entry_yx=[int(ty),int(tx)],exit_yx=[int(uy),int(ux)],source_path_yx=path,observed_drop_m=float(values[ty,tx]-values[uy,ux])))
     if not selected_ports:reason='no_directed_observed_entry'
     if reason:orientation[reason]+=1;continue
     orientation['connected_candidates']+=1;candidate=dict(reference_id=donor['id'],quarter_turn=quarter,source_shift_yx=[dy,dx],section_shape_mse_m2=cost,connections=connections,source_sha256=donor['truth_sha256'])
     if localbest is None or cost<localbest['section_shape_mse_m2']:localbest=candidate
   counts.update(orientation);ranked.append(dict(reference_id=donor['id'],quarter_turn=quarter,counts=dict(orientation),best=localbest))
   if localbest is not None and (best is None or localbest['section_shape_mse_m2']<best['section_shape_mse_m2']):best=localbest
 status='CONNECTED_RIGID_DONOR_FOUND_FIT_NOT_LAUNCHED' if best else 'NO_CONNECTED_RIGID_DONOR_IN_REVIEWED_WINDOWS'
 if guide['unknown_components_touching_frame']:status='RECEIVING_CONTEXT_INCOMPLETE_NO_FIT'
 rows.append(dict(id=c['id'],status=status,counts=dict(counts),known_directed_entry_contacts=len(ports),representative_entry_contacts=[dict(yx=p['port'].tolist(),mass=p['mass']) for p in selected_ports],all_observed_contact_count=len(guide['incoming_paths']),best=best,ranked=ranked,unknown_components_touching_frame=guide['unknown_components_touching_frame'],target_hidden_heights_or_course_read=False,fit_started=False));print(c['id'],status,dict(counts),flush=True)
with (out/(args.case+'_READBACK.json')).open('x') as f:json.dump(dict(status='CONNECTED_SOURCE_PREFIT_ADMISSION',references=rows,physical_steps=0,terrain_attempts=0,method_candidates=0,layouts=0,limitations=['Whole-window rigid registration and exact contact correspondence are limitations of this tested method, not authored constraints.','Three representative direct entries are an initial rejection screen, not full-branch acceptance.','No result from missing-data ground is labelled observed truth.']),f,indent=2);f.flush();os.fsync(f.fileno())
