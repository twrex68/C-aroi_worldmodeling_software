"""Independently confirm the joint reconstruction recovered each original 61 held grid cells."""
import os
from pathlib import Path
import json,traceback
from zipfile import ZipFile
import numpy as np
from cearoi_metric_v1 import gc_km
from world_model.lp_fjord_terrain import inverse,BLOCK,GROUP
from world_model.lp_fjord_atlas import tile_arrays,read_array
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from ink import SLOTS,E,HERE,SOURCE,save

def run(out):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store=Path('F:/LP-terrain')
    source=load_json(HERE/'ink_r2/out/WITNESS.json')
    rel='terrain/fjords/s13/exposed-thalwegs-50m-v6.npz'
    digest=load_json(store/'releases/lp-fjord-exposed-thalwegs-v6.json')['files'][rel]
    assert file_identity(store/rel)==digest
    with np.load(store/rel) as z:
        fields=('grid_rc','height_m','feature','dry_receiver_index','terminal_index','terminal_water_grid_rc','terminal_water_stage_m','source_root')
        g,h,f,d,tidx,wet,surf,root=[z[k] for k in fields]
    pairs={tuple(q):j for j,q in enumerate(g)}
    corr=load_json(store/'restart/fjords/s13/f4-f5-canonical-wet-v1.json')
    changed={tuple(v['region']):v['replacement_tile'] for v in corr['regions']}
    assert len(g)==len(pairs)
    verified={};rows=[];since={}
    for i in SLOTS:
        inside=[r for r in source['per_cell'] if r['slot']==i]
        positions=np.array([pairs[tuple(r['grid_rc'])] for r in inside])
        assert (f[positions]==i).all(),('wrong terrain owner',i,np.unique(f[positions],return_counts=True))
        traces=[];per_edge=[];other=set();terms=set()
        for j in positions:
            path=[];p=int(j)
            while p>=0:
                if p in path:raise ValueError('loop')
                path.append(p);p=int(d[p])
            path=np.asarray(path);terminal=tidx[j]
            assert (tidx[path]==terminal).all() and (root[path]==root[j]).all()
            xy=np.vstack([g[path],wet[terminal]]);zz=np.r_[h[path],surf[terminal]].astype(float)
            assert np.max(abs(np.diff(xy,axis=0)))<=1 and (np.diff(zz)<0).all()
            lat,lon=inverse(*((xy+.5).T));km=gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:])
            grade=-np.diff(zz)/km;traces.append(len(path));per_edge.append(float(grade[0]));other.update(f[path].tolist())
            key=tuple(wet[terminal]);terms.add(key)
            if key not in verified:
                by,bx=wet[terminal]//BLOCK;ry,rx=np.array([by,bx])//GROUP
                tag=f'r{ry:+04d}c{rx:+04d}'.replace('+','p').replace('-','m')
                region=changed.get((ry,rx),f"terrain/fjords/s13/atlas-{corr['original_atlas']}/{tag}.npz")
                with ZipFile(store/region) as arc:
                    ro,bed,own=tile_arrays(arc,by%GROUP,bx%GROUP);y,x=wet[terminal]%BLOCK
                    assert ro[y,x]==1
                    iz=np.searchsorted(read_array(arc,'stage_slots'),own[y,x]);ss=read_array(arc,'stage_m')[iz]
                    assert ss==surf[terminal] and bed[y,x]<ss
                    verified[key]=(str(tag),int(own[y,x]),float(ss),float(bed[y,x]))
        assert min(per_edge)>=5/15-1e-5 and max(per_edge)<=5/8+1e-5
        rows.append(dict(id=inside[0]['slot'],feature=next(x['id'] for x in source['three_drawn_arms'] if x['feature_index']==i),
            original_target_samples=len(inside),installed_at_exact_same_global_rc=len(positions),attributed_own_feature=int((f[positions]==i).sum()),
            downhill_chain_steps=[int(min(traces)),int(max(traces))],first_dry_step_grade_m_per_km=[min(per_edge),max(per_edge)],
            wet_terminals=len(terms),source_nominal_vs_current_cell_height_delta_m=[float(np.min(h[positions]-[r['signed_candidate_bed_m'] for r in inside])),
                float(np.max(h[positions]-[r['signed_candidate_bed_m'] for r in inside]))]))
    save(out/'CHECK.json',dict(status='PASS',finished_product=rel,product_identity=digest,old_three_arm_samples=sum(r['original_target_samples'] for r in rows),
        individually_checked_every_center=True,all_paths_strictly_downhill_to_confirmed_canonical_water=True,
        terminals=[dict(grid_rc=list(map(int,k)),region=v[0],canonical_wet_slot=v[1],stage_m=v[2],bed_m=v[3]) for k,v in verified.items()],features=rows))
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
