"""Replay the existing R116-4 proposed mouth footprint on two crops of each R13 body."""
import numpy as np
from scipy import ndimage
import l3_fjord_mouth_v1 as mouths
from handoff import D,E,ROOT,geom,metric,inventoried,output,read,save,tiles


def run(out):
    plan=read(D/'build_r4/out/FJORD.json')
    src=inventoried(E/'mp22','map_r6/out/CONTACT.json')['sources']
    for key in ('partition','parent'):
        assert tiles.sha256(ROOT/src[key]['path'])==src[key]['sha256']
    with np.load(ROOT/src['partition']['path']) as f:
        cls,land,lakes=f['cls'],f['land_final'].astype(bool),f['lake_id']
    z=np.load(ROOT/src['parent']['path'],mmap_mode='r')
    for n in (48,96):
        with np.load(D/'build_r4/out'/f'fjord_{n}.npz') as f:
            y,x=f['origin_yx']
            assert np.array_equal(f['native_class'],cls[y:y+n,x:x+n])
            assert np.array_equal(f['c2_height_m'],z[y:y+n,x:x+n])
            rows,cols=(np.array(plan['section_yx'])-[y,x]).T
            assert f['district_41'][rows,cols].all()
            kinds=f['native_class'][rows,cols]
            assert (kinds[1:-1]==1).all() and (kinds[[0,-1]]>2).all()
    labels,_=ndimage.label((cls==0)&~land)
    counts=np.bincount(labels.ravel())
    ocean=labels==(1+int(np.argmax(counts[1:])))
    del labels,counts
    bodies,n=ndimage.label((cls==1)&~land,structure=mouths.S8)
    results=[]
    frame=geom.sheet_geom('lp',*z.shape)
    for k,box in enumerate(ndimage.find_objects(bodies),1):
        by,bx=box
        if (by.stop-by.start)*(bx.stop-bx.start)<20:
            continue
        body=bodies==k
        if (ndimage.binary_dilation(body)&ocean).any():
            continue
        sy,sx=frame.step_at((by.start+by.stop)/2,(bx.start+bx.stop)/2)
        bounds=(max(0,by.start-60),min(cls.shape[0],by.stop+60),
                max(0,bx.start-60),min(cls.shape[1],bx.stop+60))
        candidates=mouths.find_crossings(body,ocean,cls,land,z,sy,sx,bounds)
        assert candidates
        candidate=candidates[0]
        start,end=np.array(candidate['fjord_cell']),np.array(candidate['ocean_cell'])
        sy,sx=frame.step_at(*start)
        measured=float(metric.gc_km(*frame.latlon(*start),*frame.latlon(*end)))
        check=[]
        for size in (48,96):
            origin=(start+end)//2-size//2
            y,x=origin
            sl=np.s_[y:y+size,x:x+size]
            c=dict(fjord_cell=start-origin,ocean_cell=end-origin)
            chan,_=mouths.build_channel(c,4.,land[sl],sy,sx,size,size)
            original=cls[sl]
            wet=(original<=1)&~land[sl]
            protected=np.isin(original,[2,3,*mouths.LOCKED])|(lakes[sl]>0)
            guard=ndimage.binary_dilation(np.isin(original,[2,3])|(lakes[sl]>0),mouths.S8,iterations=mouths.LAKE_GUARD)
            before,_=ndimage.label(wet)
            after,_=ndimage.label(wet|chan)
            a,b=tuple(start-origin),tuple(end-origin)
            ok=bool(after[a]==after[b]!=0 and before[a]!=before[b])
            safe=not (chan&(protected|guard)).any()
            assert ocean[tuple(end)] and body[tuple(start)]
            check.append(dict(size=size,cells=int(chan.sum()),connected=ok,guards_clear=safe,
                changed_yx=(np.column_stack(np.where(chan))+origin).tolist()))
            np.savez_compressed(out/f'mouth_{k}_{size}.npz',native_class=original,
                origin_yx=origin,candidate_channel=chan,protected=protected|guard)
            with np.load(out/f'mouth_{k}_{size}.npz') as saved:
                opening=saved['candidate_channel']
                assert not (opening&saved['protected']).any()
                groups,_=ndimage.label((saved['native_class']<=1)|opening)
                assert groups[a]==groups[b]!=0
        assert check[0]['changed_yx']==check[1]['changed_yx']
        results.append(dict(body_cells=int(body.sum()),contains_section=bool(body[tuple(plan['center_yx'])]),
            crossing=candidate,endpoint_distance_km=measured,trial_width_km=4.,checks=check))
    assert len(results)==2 and sum(r['contains_section'] for r in results)==1
    save(out/'MOUTHS.json',dict(results=results,section_crops_verified=True,
        scope='Read-only candidate masks on two crops. Width remains proposed. No incision, bed or stage written.'))


if __name__=='__main__':
    run(output())
