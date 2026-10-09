"""Read-only S5 v10/registration handoff checks; NumPy/Pillow only.
No production array changes. All results written with exclusive creation.
"""
from pathlib import Path
import json, sys, hashlib, datetime, gc
import numpy as np

PROJECT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(Path(__file__).parent))
import c1_registration_review_v1 as geom
RF=PROJECT/'v3_new_world/modeling/intermediates/rf1'
OUT=PROJECT/'ChatGPT/physical_model/outputs/s5_audit_20260919_01'
SLUGS=['lp','karas_guran','alturasia','arisca_ulthwain','ela_tarem','kethara','kal_ushar','kal_torith','sironia','maris','polnaria']
def readj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def info(p):
    s=p.stat();return {'path':str(p.relative_to(PROJECT)),'bytes':s.st_size,'mtime_ns':s.st_mtime_ns}
def save(name,data):
    data={'producer':str(Path(__file__).relative_to(PROJECT)),
          'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),**data}
    with (OUT/(name+'.json')).open('x',encoding='utf-8') as f:json.dump(data,f,indent=2)
def dilate8(a):
    p=np.pad(a,((1,1),(0,0)),constant_values=False);out=np.zeros_like(a)
    for dy in range(3):
        for dx in (-1,0,1):out|=np.roll(p[dy:dy+a.shape[0]],dx,axis=1)
    return out

snap=OUT/'source_snapshot_20260919'
snap.mkdir(exist_ok=False)
manifest={}
for name in ['l3_heights_r7_v1.py','l3_ranges_from_circles_v1.py','l3_render_heights_r7_v1.py',
             'l3_fluvial_rf1.py','l3_erode_rf1.py','c1_polnaria_to_world_v1.py','c1_world_only_land_v1.py']:
    p=PROJECT/'v3_new_world/modeling/scripts'/name;b=p.read_bytes()
    with (snap/name).open('xb') as f:f.write(b)
    manifest[name]={'sha256':hashlib.sha256(b).hexdigest(),**info(p)}
save('source_snapshot',{'scripts':manifest})

union=np.zeros((481,1024),bool);lake_union=union.copy();rows=[]
for slug in SLUGS:
    p9=RF/'heights_r7_20260918_v9'/f'{slug}_elev_r7.npy'
    p10=RF/'heights_r7_20260918_v10'/f'{slug}_elev_r7.npy'
    before=[info(p) for p in [p9,p10]];h9=np.load(p9,mmap_mode='r');h10=np.load(p10,mmap_mode='r')
    changed=0;largest=0.;nf=0
    for y in range(0,h10.shape[0],256):
        a=h9[y:y+256];b=h10[y:y+256];changed+=int(np.count_nonzero(a!=b))
        largest=max(largest,float(np.max(np.abs(a-b))));nf+=int((~np.isfinite(b)).sum())
    with np.load(RF/'ranges_20260918_v3'/f'{slug}_ranges.npz') as z:
        rm=z['range_mnt'];rid=z['range_id'];meta=json.loads(str(z['_meta']))
    missed=rm&(rid==0);vals=h10[missed]
    row={'slug':slug,'inputs':before,'inputs_unchanged':before==[info(p) for p in [p9,p10]],
         'v9_v10_changed_px':changed,'max_abs_change_m':largest,'v10_nonfinite_px':nf,
         'v10_dtype':str(h10.dtype),'v10_missed_range_px':int(missed.sum()),
         'v10_missed_range_max_m':float(vals.max()) if vals.size else None,
         'v10_missed_range_below1500_px':int((vals<1500).sum())}
    del rm,rid,missed,vals,h9,h10
    if slug!='polnaria':
        tp=RF/'c1/refit_drymatched_20260918'/slug/'candidate_transform.json'
        t=readj(tp);tr=geom.Transform(**{k:tuple(v) if isinstance(v,list) else v for k,v in t.items()})
        mp=PROJECT/'ChatGPT/physical_model/outputs'/meta['generation']/slug/'resolved_fields.npz'
        with np.load(mp) as z:land=z['land']
        with np.load(RF/'heights_r7_20260918_v10'/f'{slug}_elev_r7_aux.npz') as z:lakes=z['lakes']
        ld=tr.apply(land);lk=tr.apply(lakes);union|=ld;lake_union|=lk
        row['world_grid_freshwater_px']=int(lk.sum())
        row['world_grid_lake_ocean_d8_contacts']=int((lk&dilate8(~ld)).sum())
        del land,lakes,ld,lk
    rows.append(row);print(slug,row.get('world_grid_lake_ocean_d8_contacts'),flush=True);gc.collect()

with np.load(RF/'polnaria_20260918_v4/world_filled/polnaria_on_world.npz') as z:union|=z['poln_land']|z['world_wins']
island=RF/'c1/refit_drymatched_20260918/authored_islands/islands_world_elev.npy'
union|=np.load(island)>0
with np.load(PROJECT/'ChatGPT/physical_model/outputs/world_source_check_20260918_01/fresh_world_color_mask.npz') as z:fresh=z['review_land']
cached=np.load(RF/'c1/_world_land_red8.npy')
omitted=fresh&~cached&~union
np.savez_compressed(OUT/'candidate_grid_audit.npz',candidate_union=union,freshwater=lake_union,
                    fresh_not_cached_or_candidate=omitted,
                    _meta=np.array('AUDIT ONLY; diagnostic nearest-neighbor projected v10 lake masks; no production stitch'))
save('v10_handoff',{'sheets':rows,'fresh_land_not_in_cached_or_candidate_cells':int(omitted.sum()),
                   'island_world_max_m':float(np.load(island).max()),
                   'world_only_rerun_unexpected_directories':[p.name for p in (RF/'c1/refit_drymatched_20260918').iterdir()
                        if p.is_dir() and not (p/'candidate_transform.json').exists()]})
print('SAVED v10_handoff',flush=True)
