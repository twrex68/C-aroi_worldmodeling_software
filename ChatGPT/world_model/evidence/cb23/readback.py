"""Check saved geometry, native classifications, drainage and nested resolution faces."""
import numpy as np
from contact import HERE, Coast, inputs, output, save, tiles
from mouth import read


def drainage(z, wet):
    h,w=z.shape
    pad=np.pad(z,1,constant_values=np.inf)
    yy,xx=np.indices(z.shape)
    best=np.zeros(z.shape)
    dest=yy*w+xx
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx):
                continue
            slope=(z-pad[1+dy:h+1+dy,1+dx:w+1+dx])/np.hypot(dy,dx)
            better=(slope>best)&~wet
            best[better]=slope[better]
            dest[better]=((yy+dy)*w+xx+dx)[better]
    return dest


def run(out):
    build=HERE/'build_r1/out'
    manifest=read(build/'TILES.json')
    info,src,ports=inputs()
    parent=np.load(src['parent'],mmap_mode='r')
    with np.load(src['partition']) as p:
        cls=p['cls']
    with np.load(src['blocks']) as p:
        blocks=p['instance']
    small={}
    summary=[]
    for row in manifest['tiles']:
        extent,band=row['extent_km'],row['band_km']
        rec=row['tile']
        f,m=tiles.read_tile(build/rec['file'])
        assert tiles.verify_committed(build,rec,sorted(f))==(True,'ok')
        h=f['height_m']
        n=len(h)
        grid=np.indices(h.shape).transpose(1,2,0)
        matrix=np.array(m['native_to_north_east_m'])
        center=np.array(m['center_native_yx'])
        xy=(grid+.5-n/2)*50
        raw=xy@np.linalg.inv(matrix)+center
        iy,ix=np.floor(raw+.5).astype(int).transpose(2,0,1)
        np.testing.assert_array_equal(f['native_class'],cls[iy,ix])
        np.testing.assert_array_equal(f['owner'],blocks[iy//96,ix//96])
        wet=cls[iy,ix]==0
        assert np.array_equal(wet,np.isfinite(f['stage_m'])) and np.all(f['stage_m'][wet]==0)
        assert np.all(h[wet]==0)
        counts=sum(wet[a::5,b::5].astype(int) for a in range(5) for b in range(5))
        assert np.array_equal(counts,f['wet_count_250'])
        assert np.array_equal(counts>0,np.isfinite(f['stage_250_m']))
        assert np.all(f['stage_250_m'][counts>0]==0) and np.isnan(f['bed_250_m']).all()
        if not band:
            base=h.copy()
        delta=h!=base
        assert not np.any(delta & ~((cls[iy,ix]==12)&np.isin(f['owner'],(1,41))))
        assert np.array_equal(h[~f['editable'] & ~wet],parent[iy[~f['editable'] & ~wet],ix[~f['editable'] & ~wet]])
        if extent==8:
            small[band]=f
        else:
            for k,v in f.items():
                old=small[band][k]
                off=(len(v)-len(old))//2
                np.testing.assert_array_equal(v[off:off+len(old),off:off+len(old)],old)
        receiver=drainage(h,wet)
        sid=np.arange(n*n).reshape(n,n)
        pits=(receiver==sid)&~wet
        pits[[0,-1],:]=False
        pits[:,[0,-1]]=False
        if not band:
            old_pits=pits.copy()
        witnesses=[]
        for p in ports:
            start=np.rint(((np.array(p['start_yx'])-center)@matrix)/50+n/2-.5).astype(int)
            r,c=start
            trace=[[int(r),int(c)]]
            while not wet[r,c] and receiver[r,c]!=r*n+c:
                nr,nc=divmod(int(receiver[r,c]),n)
                assert h[nr,nc]<h[r,c]
                r,c=nr,nc
                trace.append([r,c])
            term=[int(iy[r,c]),int(ix[r,c])]
            route_owner=f['owner'][tuple(np.array(trace).T)]
            witnesses.append(dict(start_yx=p['start_yx'],expected_native=p['terminal_yx'],native_terminal=term,
                reached_expected=bool(term==p['terminal_yx'] and wet[r,c] and route_owner[0]==41 and route_owner[-1]==1),
                steps=len(trace)-1,start_m=float(h[tuple(start)]),end_m=float(h[r,c]),
                receiving_250_wet_subcells=int(counts[r//5,c//5]),path_rc=trace))
        summary.append(dict(extent_km=extent,band_km=band,changed=int(delta.sum()),dry_min_m=float(h[~wet].min()),
            max_delta_m=float(abs(h-base).max()),new_interior_dry_pits=int((pits&~old_pits).sum()),
            all_interior_dry_pits=int(pits.sum()),wet_cells=int(wet.sum()),mixed_250_cells=int(((counts>0)&(counts<25)).sum()),
            witnesses=witnesses))
    # The grid samples approximate source posts. Separately evaluate the constructor
    # at the exact fractional chart coordinates of those posts and check against C2.
    model=Coast()
    lo=np.ceil(raw.min(axis=(0,1))).astype(int)
    hi=np.floor(raw.max(axis=(0,1))).astype(int)
    gy,gx=np.mgrid[lo[0]:hi[0]+1,lo[1]:hi[1]+1]
    coord=np.stack([gy,gx],axis=-1)
    chart=(coord-center)@matrix
    inside=(abs(chart)<=8000).all(axis=-1)
    errors={}
    for band in (0,2,8):
        fields,_=model.sample(chart,band)
        ref=np.where(cls[gy,gx]==0,0,parent[gy,gx])
        err=abs(fields['height_m'][inside]-ref[inside])
        assert np.max(err)<1e-8
        errors[band]=dict(posts=int(inside.sum()),max_height_error_m=float(err.max()))
    save(out/'READBACK.json',dict(results=summary,original_posts=errors,nested_exact=True,
                                  marine_bed='unknown on all shelf cells'))


if __name__=='__main__':
    run(output())
