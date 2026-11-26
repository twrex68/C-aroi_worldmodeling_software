"""Read saved paths back against the original map roles and native cells at 32 substeps per edge."""
from pathlib import Path
import numpy as np
from base_screen import D, ROOT, SLUGS, geom, planet, read, save, output, tiles
from crossings import interfaces


def run(out):
    record = read(D/'map_r5/out/NATIVE_EDGES.json')
    manifest = read(ROOT/'v3_new_world/modeling/intermediates/rf1/world_master_20261001_b1_v1/stitch_input_manifest.json')
    results = {}
    for sea, roles, start, end, origin, cut, approach in interfaces():
        xy = np.array(record['results'][sea]['route_world_xy'])
        yx = (xy-origin)[:, ::-1].T
        assert tuple(yx[:,0]) == start and tuple(yx[:,-1]) == end
        assert np.all(np.abs(np.diff(xy,axis=0)).sum(axis=1)==1)
        phases = roles[tuple(yx)]
        assert phases[0]==1 and phases[-1]==3 and set(np.diff(phases).tolist())=={0,1}
        assert cut[tuple(yx)].any()
        samples = xy[:-1,None,:] + np.diff(xy,axis=0)[:,None,:] * (np.arange(32)/32)[None,:,None]
        x,y = np.vstack((samples.reshape(-1,2),xy[-1])).T
        lon = (x+.5)*360/8192
        lat = planet.WORLD_LAT_MAX*(1-2*(y+.5)/3848)
        coverage = np.zeros(len(x),np.uint8)
        for i,slug in enumerate(SLUGS):
            row = next(r for r in manifest['sources'] if r['slug']==slug)
            for key in ('partition','transform'):
                assert tiles.sha256(Path(row[key]['path']))==row[key]['sha256']
            cy,cx = geom.sheet_geom(slug).inverse(lat,lon)
            iy,ix = np.floor(cy+.5).astype(int), np.floor(cx+.5).astype(int)
            with np.load(row['partition']['path']) as data:
                cls=data['cls']
                hit=(iy>=0)&(ix>=0)&(iy<cls.shape[0])&(ix<cls.shape[1])
                assert np.all(cls[iy[hit],ix[hit]]==0)
                coverage[hit] |= 1<<i
        assert coverage.all() and (coverage[:-1]&coverage[1:]).all()
        results[sea]=dict(steps=len(xy)-1, native_samples=len(x), cut_cells=int(cut[tuple(yx)].sum()),
            approach_cells=int(approach[tuple(yx)].sum()), overlap_samples=int((coverage==3).sum()),
            start_xy=xy[0].tolist(), end_xy=xy[-1].tolist())
    save(out/'READBACK.json',dict(verified=True,results=results))


if __name__=='__main__':
    run(output())
