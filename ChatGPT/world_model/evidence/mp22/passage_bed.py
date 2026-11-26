"""Locate the first point on each island trace that can reach the archived navigable sill."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from base_screen import SLUGS, geom, planet
from crossings import interfaces
from native_edges import spans
from source_map import D, ROOT, read, save, output, tiles, ordered_water_path


def run(out):
    prior=read(D/'check_r4/out/BED.json')
    path=Path(prior['archive'])
    assert tiles.sha256(path)==prior['sha256']
    with np.load(path) as z:
        wet,bed=z['wet'],z['z_bed']
    with np.load(D/'map_r4/out/BASE.npz') as z:
        x0,y0=z['origin_xy']
        native=(z['cover']>0)&(z['nonocean']==0)
    xy0=np.maximum([1050,1850],[x0,y0])
    xy1=np.minimum([1750,2500], [x0+native.shape[1],y0+native.shape[0]])
    def sub(origin):
        (x,y),(endx,endy)=xy0-origin,xy1-origin
        return np.s_[y:endy,x:endx]
    sl=sub([1050,1850])
    depth=-bed[sl]
    eligible=wet[sl]&(depth>=20)&native[sub([x0,y0])]
    cases=list(interfaces())
    # The registered point divides the arms in the topology test. For the
    # depth test the shared throat extends across that division to the measured sill.
    common=(cases[0][1]==3)|(cases[1][1]==3)
    routes=read(D/'map_r5/out/NATIVE_EDGES.json')['results']
    sill=tuple((np.array(prior['sill_xy'])-xy0)[::-1])
    manifest=read(ROOT/'v3_new_world/modeling/intermediates/rf1/world_master_20261001_b1_v1/stitch_input_manifest.json')
    sheets=[]
    for slug in SLUGS:
        row=next(r for r in manifest['sources'] if r['slug']==slug)
        for key in ('transform','partition'):
            assert tiles.sha256(Path(row[key]['path']))==row[key]['sha256']
        with np.load(row['partition']['path']) as z:
            sheets.append((geom.sheet_geom(slug),z['cls']))
    results={}
    for sea,roles,start,anchor,origin,cut,approach in cases:
        cropped=roles[sub(origin)].copy()
        cropped[(cropped==0)&common[sub(origin)]]=3
        gated=np.where(eligible,cropped,0)
        reachable=np.zeros(gated.shape,bool)
        reachable[sill]=True
        for role in (3,2,1):
            reachable=ndimage.binary_propagation(reachable&(gated==role),mask=gated==role)
            if role>1:
                reachable=ndimage.binary_dilation(reachable)
        xy=np.array(routes[sea]['route_world_xy'])-xy0
        ix,iy=xy.T
        valid=(ix>=0)&(iy>=0)&(ix<gated.shape[1])&(iy<gated.shape[0])
        indices=np.flatnonzero(valid)
        candidates=indices[reachable[iy[indices],ix[indices]]]
        row=dict(eligible_trace_starts=len(candidates),sill_role=int(gated[sill]))
        if len(candidates):
            k=int(candidates[0])
            chosen=ordered_water_path(gated,tuple(xy[k,::-1]),sill)
            cy,cx=np.array(chosen).T
            world=np.array(chosen)[:,::-1]+xy0
            assert cut[sub(origin)][cy,cx].any()
            lon=(world[:,0]+.5)*360/8192
            lat=planet.WORLD_LAT_MAX*(1-2*(world[:,1]+.5)/3848)
            frames=[(np.array(g.inverse(lat,lon)).T,cls) for g,cls in sheets]
            blocked=[]
            for j in range(len(world)-1):
                times={0.,1.}
                for points,cls in frames:
                    times.update(spans(points[j],points[j+1]-points[j],cls.shape))
                bounds=sorted(times)
                times.update((a+b)/2 for a,b in zip(bounds,bounds[1:]))
                t=np.array(sorted(times))[:,None]
                coverage=np.zeros(len(t),np.uint8)
                dry=np.zeros(len(t),bool)
                for i,(points,cls) in enumerate(frames):
                    yy,xx=np.floor(points[j]+t*(points[j+1]-points[j])+.5).astype(int).T
                    hit=(yy>=0)&(yy<cls.shape[0])&(xx>=0)&(xx<cls.shape[1])
                    coverage[hit]|=1<<i
                    dry[hit]|=cls[yy[hit],xx[hit]]!=0
                if dry.any() or not coverage.all() or not (coverage[:-1]&coverage[1:]).all():
                    blocked.append(j)
            row.update(trace_index=k,path_world_xy=world.tolist(),steps=len(world)-1,
                cut_pixels=int(cut[sub(origin)][cy,cx].sum()),min_depth_m=float(depth[cy,cx].min()),
                start_xy=world[0].tolist(),end_xy=world[-1].tolist(),blocked_native_edges=blocked)
        results[sea]=row
    save(out/'PASSAGE.json',dict(results=results,sill_world_xy=prior['sill_xy'],
            bed_threshold_m=20,support='Original archived cell values and native footprint checks.'))


if __name__=='__main__':
    run(output())
