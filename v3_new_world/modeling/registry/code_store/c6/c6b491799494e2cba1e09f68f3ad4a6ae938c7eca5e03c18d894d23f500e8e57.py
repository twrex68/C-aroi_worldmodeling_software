"""Read-only audit close-out: R13 delta, protected-cell erosion, and final file state."""
from pathlib import Path
import numpy as np
import json,datetime,hashlib,ast,sys
PROJECT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(Path(__file__).parent))
import c1_registration_review_v1 as geom
RF=PROJECT/'v3_new_world/modeling/intermediates/rf1'
OUT=PROJECT/'ChatGPT/physical_model/outputs/s5_audit_20260919_01'
def readj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dilate8(a):
    p=np.pad(a,((1,1),(0,0)));out=np.zeros_like(a)
    for dy in range(3):
        for dx in (-1,0,1):out|=np.roll(p[dy:dy+a.shape[0]],dx,axis=1)
    return out
results={'producer':str(Path(__file__).relative_to(PROJECT)),
         'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
# Execute the existing droplet function without numba/CV imports on a small synthetic fixture.
p=PROJECT/'v3_new_world/modeling/scripts/l3_erode_rf1.py'
tree=ast.parse(p.read_text(encoding='utf-8'));node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='droplet')
node.decorator_list=[];ns={'np':np};exec(compile(ast.Module(body=[node],type_ignores=[]),str(p),'exec'),ns)
y,x=np.indices((20,20));h=(100+2*x+5*y+12*np.sin(x/2)).astype(np.float64)
er=np.ones(h.shape,np.uint8);er[:,10:12]=0
changed=ns['droplet'](h.copy(),20,20,400,er,7,3)-h
results['droplet_protected_fixture']={'case':'20x20 sloping sinusoidal terrain; 2-column protected strip; 400 droplets, seed 7, brush 3',
    'changed_protected_cells':int(np.count_nonzero(changed[er==0])),
    'max_absolute_protected_change_m':float(np.abs(changed[er==0]).max()),
    'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}

hp=RF/'heights_r7_20260918_v11/lp_elev_r7.npy'
if hp.exists() and (hp.parent/'lp_elev_r7.json').exists():
    h=np.load(hp,mmap_mode='r')
    with np.load(RF/'lp_fjord_override.npz') as z:fj=z['fjord']
    with np.load(PROJECT/'ChatGPT/physical_model/outputs/inner_foothills_v4_20260918_01/lp/resolved_fields.npz') as z:ld=z['land']&~fj
    with np.load(hp.parent/'lp_elev_r7_aux.npz') as z:lk=z['lakes'];keys=z.files
    t=readj(RF/'c1/refit_drymatched_20260918/lp/candidate_transform.json')
    tr=geom.Transform(**{k:tuple(v) if isinstance(v,list) else v for k,v in t.items()})
    ldw=tr.apply(ld);lkw=tr.apply(lk)
    with np.load(RF/'ranges_20260918_v3/lp_ranges.npz') as z:miss=z['range_mnt']&(z['range_id']==0)
    results['r13_lp_v11']={'fjord_px':int(fj.sum()),'fjord_nonzero_elevation_px':int(np.count_nonzero(h[fj])),
      'lakes_px':int(lk.sum()),'aux_keys':keys,'range_missed_px':int(miss.sum()),
      'range_missed_max_m':float(h[miss].max()),'world_lake_ocean_d8_contacts':int((lkw&dilate8(~ldw)).sum()),
      'world_projected_fjord_px':int(tr.apply(fj).sum()),'height_mtime_ns':hp.stat().st_mtime_ns}
results['height_generations']={d.name:{'npy_count':len(list(d.glob('*_elev_r7.npy'))),
     'json_count':len(list(d.glob('*_elev_r7.json'))),'aux_count':len(list(d.glob('*_elev_r7_aux.npz'))),
     'renders':[p.name for p in d.glob('*.png')]} for d in sorted(RF.glob('heights_r7_*')) if d.is_dir()}
results['v10_height_bytes']=sum(p.stat().st_size for p in (RF/'heights_r7_20260918_v10').glob('*_elev_r7.npy'))
results['source_after']={p.name:{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'mtime_ns':p.stat().st_mtime_ns}
  for p in [PROJECT/'v3_new_world/modeling/scripts/l3_heights_r7_v1.py',PROJECT/'v3_new_world/modeling/scripts/l3_render_heights_r7_v1.py']}
with (OUT/'final_checks.json').open('x',encoding='utf-8') as f:json.dump(results,f,indent=2)
print(json.dumps(results,indent=2))
