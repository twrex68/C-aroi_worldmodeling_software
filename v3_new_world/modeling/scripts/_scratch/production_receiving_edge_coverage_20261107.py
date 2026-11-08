"""Check exact measured edge pairs in retained samples, without terrain.
Reuse F120 sampled cell means and removed-tributary masks; do not restore
removed source branches or interpolate unknown observations.
"""
from pathlib import Path
import json,os
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';src=ev/'production_receiving_sampling_20261107';proposal=ev/'production_receiving_arrangement_20261107';out=ev/'production_receiving_edge_coverage_20261107';work=ev/'_w_prec_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
comp=read(proposal/'COMPOSITION.json');inputs=read(proposal/'INPUTS.json')
with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
xy=d['target_xy_m'];local=xy[...,::-1]*np.array([-1.,1.])/25.;known=[];values=[];rows=[]
for u in comp['units']:
 uid=u['unit_id'];e=next(e for e in inputs['references'] if e['id']==u['reference_id'])
 with np.load(src/('source_%02d.npz'%uid)) as f:a=f['sampled_m'][1:-1,1:-1]
 with np.load(e['grid']) as f:shape=f['height_m'].shape
 native=(local-np.array(u['shift_yx']))@np.array(u['rotation']);sy,sx=np.rint(native).astype(int).transpose(2,0,1);removed=np.zeros(shape,bool)
 for event in comp['branch_replacement_history']:
  if event['parent_unit']==uid:removed.ravel()[event['removed_source_indices']]=True
 inside=(sy>=0)&(sx>=0)&(sy<shape[0])&(sx<shape[1]);k=np.zeros(inside.shape,bool);k[inside]=~removed[sy[inside],sx[inside]];k&=np.isfinite(a);known.append(k);values.append(a)
 rows.append(dict(id=u['reference_id'],known_unremoved_centres=int(k.sum())))
anycentre=np.any(known,axis=0);east=np.any([k[:,:-1]&k[:,1:] for k in known],axis=0);south=np.any([k[:-1]&k[1:] for k in known],axis=0);wanted=d['required'];ex=wanted[:,:-1]&wanted[:,1:];ey=wanted[:-1]&wanted[1:]
report=dict(status='EXACT_SAVED_PAIR_COVERAGE_DIAGNOSIS',references=rows,unsupported_centres=int((wanted&~anycentre).sum()),unsupported_east_edges=int((ex&~east).sum()),unsupported_south_edges=int((ey&~south).sum()),previously_missing_cells=int((wanted&~d['valid']).sum()),terrain_attempts=0,layouts=0)
with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
with (out/'retained_pairs.npz').open('xb') as f:np.savez_compressed(f,known=np.array(known),sampled_m=np.array(values));f.flush();os.fsync(f.fileno())
print(json.dumps(report),flush=True)
