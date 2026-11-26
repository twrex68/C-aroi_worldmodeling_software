"""Measure the cost of the candidate shoulder fit and block the actual mixed-grid connection."""
import numpy as np
from scipy import ndimage
from handoff import D,output,read,save


def run(out):
    folder=D/'build_r2/out'
    results={}
    for extent,rec in read(folder/'JOINS.json')['fixtures'].items():
        name=rec['file']
        with np.load(folder/name) as fitted,np.load(D/'build_r1/out'/name) as orig:
            face=fitted['face_bed_m']
            boundary=np.flatnonzero(fitted['face_open']&(face==-20))
            assert len(boundary)==2 and np.diff(boundary)[0]*250==60000
            changes={}
            for half in ('shelf','basin'):
                z=fitted[half+'_bed_m']
                old=orig[half+'_bed_m']
                delta=z.astype(float)-old
                hit=np.isfinite(delta)&(delta>0)
                index=np.unravel_index(np.nanargmax(delta),z.shape)
                changes[half]=dict(count=int(hit.sum()),median_m=float(np.median(delta[hit])),
                    max_m=float(delta[index]),at_rc=list(map(int,index)),
                    old_new_m=[float(old[index]),float(z[index])])
            # Each subface can pass flow only if both components reach it. The
            # sill is the common node between saved shelf and basin traces.
            state={}
            for barrier in (False,True):
                masks={}
                for half,side in [('shelf',-1),('basin',0)]:
                    wet=fitted[half+'_wet']
                    bed=fitted[half+'_bed_m'].copy()
                    original_water=np.isfinite(bed)
                    if barrier:
                        bed[:,side]=np.where(wet[:,side],-19,np.nan)
                    assert np.array_equal(np.isfinite(bed),original_water)
                    labels,_=ndimage.label(bed<=-20)
                    start=tuple(fitted[half+'_route_rc'][0])
                    masks[half]=(labels==labels[start])&(labels>0)
                sf=masks['shelf'][::4,-1]
                bf=masks['basin'][:,0]
                state['shoaled' if barrier else 'open']=int(np.sum(sf&bf))
            assert state['open']>0 and state['shoaled']==0
            results[extent]=dict(threshold_to_threshold_km=float(np.diff(boundary)[0]*.25),
                exact_crossing_offsets_km=((boundary+.5)*.25-int(extent)/2).tolist(),
                change_from_archived_bed=changes,reachable_common_nodes=state)
    save(out/'CUTOFF.json',results)


if __name__=='__main__':
    run(output())
