"""Compare fine drainage against metric native C2 terminals at the common source posts."""
from functools import lru_cache
import numpy as np
from contact import HERE,inputs,geom,metric,output,save,tiles
from world_model.evidence.cb23.qualify import terminals
from mouth import read


def run(out):
    _,src,ports=inputs()
    parent=np.load(src['parent'],mmap_mode='r')
    frame=geom.sheet_geom('lp',*parent.shape)
    with np.load(src['partition']) as pack:
        cls,lake=pack['cls'],pack['lake_id']
    offsets=np.array([(a,b) for a in (-1,0,1) for b in (-1,0,1) if a or b])
    @lru_cache(None)
    def successor(y,x):
        if cls[y,x]<=2 or lake[y,x]>0:
            return None
        pos=offsets+[y,x]
        pos=pos[np.all((pos>=0)&(pos<parent.shape),axis=1)]
        yy,xx=pos.T
        slope=(float(parent[y,x])-parent[yy,xx].astype(float))/metric.gc_km(*frame.latlon(y,x),*frame.latlon(yy,xx))
        j=np.argmax(slope)
        return tuple(map(int,pos[j])) if slope[j]>0 else None
    srcdir=HERE/'build_r1/out'
    witnesses={tuple(p['terminal_yx']) for p in ports}
    results=[]
    for row in read(srcdir/'TILES.json')['tiles']:
        f,m=tiles.read_tile(srcdir/row['tile']['file'])
        h=f['height_m']
        n=len(h)
        center=np.array(m['center_native_yx'])
        matrix=np.array(m['native_to_north_east_m'])
        inv=np.linalg.inv(matrix)
        rad=n*25
        corners=np.array([[a,b] for a in (-rad,rad) for b in (-rad,rad)])@inv+center
        lo,hi=np.ceil(corners.min(axis=0)).astype(int),np.floor(corners.max(axis=0)).astype(int)
        gy,gx=np.mgrid[lo[0]:hi[0]+1,lo[1]:hi[1]+1]
        post=np.column_stack((gy.ravel(),gx.ravel()))
        # Exclude edge-censored walks on either grid from scored terminal counts.
        def inside(point):
            return np.all(abs((np.array(point)-center)@matrix)<rad)
        post=post[(cls[tuple(post.T)]>2)&(lake[tuple(post.T)]==0)]
        t=terminals(h,np.isfinite(f['stage_m']))
        rows=[]
        for y,x in post:
            start=(int(y),int(x))
            if not inside(start):
                continue
            p=start
            while inside(p) and (q:=successor(*p)) is not None:
                p=q
            index=np.floor((np.array(start)-center)@matrix/50+n/2).astype(int)
            end=np.array(divmod(int(t[tuple(index)]),n))
            target=tuple(np.floor((((end+.5-n/2)*50)@inv+center)+.5).astype(int).tolist())
            censored=not inside(p) or (np.any((end==0)|(end==n-1)) and cls[target]>2)
            rows.append(dict(start=start, native=p, fine=target, edge=bool(censored),
                             matches=bool(target==p), expected_port=p in witnesses))
        counted=[r for r in rows if not r['edge']]
        assigned=[r for r in counted if r['expected_port']]
        assert len(assigned)>=2
        results.append(dict(extent_km=m['extent_km'],band_km=m['landward_band_km'],land_starts=len(rows),
            edge_censored=len(rows)-len(counted),comparable=len(counted),match=sum(r['matches'] for r in counted),
            assigned=len(assigned),assigned_match=sum(r['matches'] for r in assigned),rows=rows))
    save(out/'CATCHMENTS.json',dict(method='C2 positive steepest grade, D8, with individually traced native posts and cell-center fine witnesses',cases=results))


if __name__=='__main__':
    run(output())
