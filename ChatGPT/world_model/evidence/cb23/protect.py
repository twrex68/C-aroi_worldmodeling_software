"""Hold the original descent corridor of a source that loses its assigned ocean cell."""
import numpy as np
from scipy.ndimage import binary_dilation
from contact import HERE,output,save,tiles
from world_model.evidence.cb23.readback import drainage
from world_model.evidence.cb23.qualify import terminals
from mouth import read


def run(out):
    src=HERE/'build_r1/out'
    rows=read(src/'TILES.json')['tiles']
    cases=read(HERE/'check_r3/out/CATCHMENTS.json')['cases']
    chosen=[c for c in cases if c['extent_km']==16 and c['band_km'] in (0,2)]
    basecase,nextcase=chosen
    oldtargets={tuple(r['start']):r for r in basecase['rows']}
    lost=[r for r in nextcase['rows'] if r['expected_port'] and not r['edge'] and not r['matches']
          and oldtargets[tuple(r['start'])]['matches'] and not oldtargets[tuple(r['start'])]['edge']]
    assert lost
    records=[]
    def get(size,band):
        rec=next(r['tile'] for r in rows if r['extent_km']==size and r['band_km']==band)
        return tiles.read_tile(src/rec['file'])
    for size in (16,8):
        base,m=get(size,0)
        narrow,_=get(size,2)
        z=base['height_m']
        wet=np.isfinite(base['stage_m'])
        n=len(z)
        matrix=np.array(m['native_to_north_east_m'])
        center=np.array(m['center_native_yx'])
        if size==16:
            rec=drainage(z,wet)
            keeper=np.zeros(z.shape,bool)
            for row in lost:
                idx=np.floor((np.array(row['start'])-center)@matrix/50+n/2).astype(int)
                i,j=idx
                while not wet[i,j]:
                    keeper[i,j]=True
                    nxt=divmod(int(rec[i,j]),n)
                    assert z[nxt]<z[i,j]
                    i,j=nxt
                keeper[i,j]=True
            # A D8 successor depends on the center and all eight neighbors.
            guard=binary_dilation(keeper,structure=np.ones((3,3),bool))
            largeguard=guard.copy()
        else:
            off=(len(largeguard)-n)//2
            guard=largeguard[off:off+n,off:off+n]
        h=np.where(guard,z,narrow['height_m'])
        fields=dict(narrow,height_m=h,protected_corridor=guard)
        meta=dict(m,receiver_guard='Restore null C2 interpolation on previously correct D8 corridors lost under grading, including their eight-neighbor comparisons.')
        saved=tiles.write_tile(out,f'lp_coast_guard_{size}',fields,meta,sorted(fields))
        result,_=tiles.read_tile(out/saved['file'])
        assert tiles.verify_committed(out,saved,sorted(result))==(True,'ok')
        dest=terminals(result['height_m'],wet)
        original=terminals(z,wet)
        np.testing.assert_array_equal(result['height_m'][guard],z[guard])
        nr=read(HERE/'check_r3/out/CATCHMENTS.json')['cases']
        case=next(c for c in nr if c['extent_km']==size and c['band_km']==2)
        checked=[]
        for row in case['rows']:
            if not row['expected_port'] or row['edge']:
                continue
            idx=tuple(np.floor((np.array(row['start'])-center)@matrix/50+n/2).astype(int))
            end=np.array(divmod(int(dest[idx]),n))
            native=np.floor((((end+.5-n/2)*50)@np.linalg.inv(matrix)+center)+.5).astype(int)
            checked.append(native.tolist()==row['native'] and wet[tuple(end)])
        recv=drainage(h,wet)
        nullrecv=drainage(z,wet)
        sid=np.arange(n*n).reshape(n,n)
        new_pits=(recv==sid)&(nullrecv!=sid)&~wet
        oceanlost=wet.ravel()[original]&~wet.ravel()[dest]
        last=[]
        pinfo=read(src/'TILES.json')['ports']
        for p in pinfo:
            i,j=np.rint(((np.array(p['start_yx'])-center)@matrix)/50+n/2-.5).astype(int)
            steps=0
            while not wet[i,j]:
                prev=h[i,j]
                i,j=divmod(int(recv[i,j]),n)
                assert h[i,j]<prev
                steps+=1
            last.append(dict(steps=steps,last_dry_m=float(prev),stage_m=float(h[i,j])))
        if size==16:
            big=result
        else:
            for k,v in result.items():
                off=(len(big[k])-len(v))//2
                np.testing.assert_array_equal(big[k][off:off+len(v),off:off+len(v)],v)
        records.append(dict(extent_km=size,tile=saved,assigned=len(checked),matched=int(sum(checked)),
            corridor_cells=int(guard.sum()),reverted_over_1e_8=int((abs(h-narrow['height_m'])>1e-8).sum()),
            grade_retained_over_1e_8=int((abs(h-z)>1e-8).sum()),new_interior_dry_pits=int(new_pits[1:-1,1:-1].sum()),
            original_ocean_to_dry=int(oceanlost.sum()),witnesses=last))
    save(out/'GUARD.json',dict(lost_sources=lost,records=records))


if __name__=='__main__':
    run(output())
