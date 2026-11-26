"""Independently check map walks, native screen and saved two-resolution beds."""
import numpy as np
from scipy import ndimage
from crossings import interfaces
from source_map import D,output,read,save
from world_model.marine_connectivity import ordered_water_path


def run(out):
    source = read(D/'map_r3/out/WITNESSES.json')
    mapped = read(D/'map_r4/out/BASE.json')
    with np.load(D/'map_r4/out/BASE.npz') as data:
        coverage = data['cover']
        bad = data['nonocean']
        origin_xy = data['origin_xy']
    verified = {}
    for sea,roles,start,anchor,origin,cut,approach in interfaces():
        route = source['results'][sea]
        p = np.array(route['path_yx'])
        assert tuple(p[0])==start and tuple(p[-1])==anchor
        assert (np.abs(np.diff(p,axis=0)).sum(axis=1)==1).all()
        values = roles[tuple(p.T)]
        assert values[0]==1 and values[-1]==3 and set(np.diff(values).tolist())=={0,1}
        assert int(cut[tuple(p.T)].sum())==route['original_cut_pixels']>0
        # Blocking the painted cut must separate the island from the named throat.
        assert ordered_water_path(np.where(cut,0,roles),start,anchor) is None
        base = mapped['results'][sea]
        y0,x0 = (origin_xy-np.array(origin))[::-1]
        gated = np.where((coverage!=0)&(bad==0),roles[y0:y0+bad.shape[0],x0:x0+bad.shape[1]],0)
        # Propagate in each role independently. A single flood of all water
        # would permit the wrong order or a shortcut around the painted gate.
        seed = np.zeros_like(gated,bool)
        seed[tuple(np.array(start)-[y0,x0])] = True
        for k in (1,2,3):
            allowed = gated==k
            seed = ndimage.binary_propagation(seed & allowed,mask=allowed)
            if k<3:
                seed=ndimage.binary_dilation(seed)
        reachable = bool(seed[tuple(np.array(anchor)-[y0,x0])])
        assert reachable==(base['base_screened_steps'] is not None)
        if reachable:
            pts=np.array(base['base_screened_path_world_xy'])
            rows,cols=(pts-origin_xy).T[::-1]
            assert np.array_equal(pts[[0,-1]],p[[0,-1],::-1]+origin)
            assert (np.abs(np.diff(pts,axis=0)).sum(axis=1)==1).all()
            stages=gated[rows,cols]
            assert (stages>0).all() and set(np.diff(stages).tolist())=={0,1}
        verified[sea]=dict(map_steps=len(p)-1,native_screened=reachable,
                           native_screened_steps=base['base_screened_steps'],blocked_cut_refused=True)
    gates=read(D/'fixture_r1/out/FIXTURES.json')
    for name,sets in gates['fixtures'].items():
        for case,rec in sets.items():
            with np.load(D/'fixture_r1/out'/f'{name}_{case}.npz') as a:
                bed=a['bed_m']
                labels=a['regions']
                eligible=(bed<=-gates['contract']['passable_depth_threshold_m'])
                comps,_=ndimage.label(eligible)
                r=bed.shape[0]//2
                assert (comps[r,0]!=0 and comps[r,0]==comps[r,-1])==(case=='open')
                assert (bed<0).all() and np.all(labels[:,0]==1) and np.all(labels[:,-1]==3)
                col=bed.shape[1]//2-1
                assert float(-bed[:,col][eligible[:,col]].sum()*int(name))==rec['effective_area_m2']
                assert float(eligible[:,col].sum()*int(name)/1000)==rec['passable_width_km']
    save(out/'VERIFY.json',dict(verified=True,arms=verified,grids_m=[250,1000],
        shoaled_controls_refused=True,source_map_witness=True,real_throat_bed_verified=False))
if __name__=='__main__':
    run(output())
