"""Localise new raw minima at missing-data joins; no repair or terrain claim."""
from pathlib import Path
import json,os
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_contacts_20261106';work=ev/'_w_sgco_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import l3_source_support_v27 as S
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));cases=read(ev/'source_gap_screen_20261106/READBACK.json')['references'];check=read(ev/'source_gap_final_diagnosis_20261106/READBACK.json');rows=[]
def ends(r):
 p=np.arange(r.size);sel=r.ravel()>=0;p[sel]=r.ravel()[sel]
 for _ in range(r.size.bit_length()+1):p=p[p]
 return p
for c in cases:
 row=next(r for r in check['references'] if r['id']==c['id'])
 with np.load(c['truth']) as f:z=f['height_m'];gap=f['hidden'];valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
 with np.load(c['observations']) as f:obs=f['observed']
 with np.load(row['payload']) as f:a=f['height_m']
 metric={k:np.full(z.shape,val,np.float32) for k,val in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};r0=S.raw_drainage_transfer(z,valid,metric);r1=S.raw_drainage_transfer(a,valid,metric);p0=(r0['receivers']<0)&valid&~r0['edge'];p1=(r1['receivers']<0)&valid&~r1['edge'];new=p1&~p0;rr=r0['receivers'].ravel();incoming=np.flatnonzero(obs.ravel()&valid.ravel()&(rr>=0)&gap.ravel()[np.maximum(rr,0)]);e0=ends(rr)[incoming];e1=ends(r1['receivers'])[incoming];known_exit_before=r0['edge'].ravel()[e0];stopped=new.ravel()[e1];ids=np.unique(e1[stopped]);points=[]
 for k in ids:
  y,x=np.unravel_index(k,z.shape);assert y>0 and x>0 and y<z.shape[0]-1 and x<z.shape[1]-1;nb=a[y-1:y+2,x-1:x+2].copy();nb[1,1]=np.inf;rise=float(nb.min()-a[y,x]);points.append(dict(y=int(y),x=int(x),inside_test_gap=bool(gap[y,x]),held_observation=bool(obs[y,x]),immediate_neighbour_escape_rise_m=rise,warning='One-step rise, not whole-depression spill depth.'))
 rows.append(dict(id=c['id'],new_pit_locations_reached_by_observed_contacts=len(ids),contacts_previously_reaching_crop_edge_now_ending_at_new_pits=int(np.sum(known_exit_before&stopped)),new_pits_inside_gap=int((new&gap).sum()),new_pits_on_held_known_context=int((new&obs).sum()),new_pit_points=points))
with (out/'READBACK.json').open('x') as f:json.dump(dict(status='READ_ONLY_BOUNDARY_ATTRIBUTION',references=rows,physical_steps=0,layouts=0),f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(rows,indent=2))
