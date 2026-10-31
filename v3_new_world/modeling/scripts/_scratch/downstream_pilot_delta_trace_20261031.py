"""Read-only attribution of the detail pilot's largest collateral changes."""
import json,sys,os,time
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v1 as SG
t=time.perf_counter();root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
profiles=[json.loads((ev/n).read_text(encoding='utf8')) for n in ('downstream_detail_baseline_20261031_r2.contract.json','downstream_detail_pilot_20261031.contract.json')]
rows=[p['stages'][3] for p in profiles];gens=[Path(r['height_output']).parent for r in rows];z=[np.load(r['height_output'],mmap_mode='r') for r in rows];delta=np.asarray(z[1]-z[0]);H,W=delta.shape
cmd=rows[1]['command'];field=Path(cmd[cmd.index('--field')+1])/'lp_uplift_field.npz'
with np.load(field) as f:
 cls=f['source_cls'];protect=f['protect'];wet=f['source_selected_water'];valley=f['source_valley_active'];bank=f['source_fixed_bank'];outlets=f['outlets'];island=f['source_water_island']
changed=delta!=0;records=[];reports=[json.loads((g/'lp_heights_v17.json').read_text(encoding='utf8')) for g in gens];geo=SG.sheet_geom('lp',H,W)
for label,flat in [('largest_lower',int(np.argmin(delta))),('largest_raise',int(np.argmax(delta)))]:
 y,x=divmod(flat,W);dy,dx=geo.step_at(y,x);r=dict(label=label,yx=[y,x],class_id=int(cls[y,x]),delta_m=float(delta[y,x]),baseline_m=float(z[0][y,x]),pilot_m=float(z[1][y,x]),source_protect=bool(protect[y,x]),selected_water=bool(wet[y,x]),valley=bool(valley[y,x]),bank=bool(bank[y,x]),outlet=bool(outlets[y,x]),nearby_delta_operations=[])
 for name,rep in zip(('baseline','pilot'),reports):
  for d in rep['stage']['deltas']:
   if 'y' in d and 'x' in d:
    distance=float(np.hypot((y-d['y'])*dy,(x-d['x'])*dx))
    if distance<float(d.get('radius_km',0))+30:r['nearby_delta_operations'].append(dict(surface=name,distance_km=distance,operation=d))
 records.append(r)
result=dict(seconds=time.perf_counter()-t,extremes=records,protected_changes_by_class={str(int(c)):int(((cls==c)&protect&changed).sum()) for c in np.unique(cls[protect&changed])},hard_source_changes={k:int((m&changed).sum()) for k,m in dict(water=wet,valley=valley,bank=bank,outlets=outlets,islands=island).items()},delta_operations={n:r['stage']['deltas'] for n,r in zip(('baseline','pilot'),reports)},limitation='Saved-operation attribution only; large non-target changes block pilot adoption pending diagnosis, no terrain changed.')
out=Path(sys.argv[1]);out.mkdir()
with (out/'READBACK.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result))
