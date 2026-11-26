"""Independently walk the saved guarded land to its native sampled destinations."""
import numpy as np
from contact import HERE,inputs,output,save,tiles
from mouth import read


def run(out):
    witnesses=read(HERE/'check_r3/out/CATCHMENTS.json')['cases']
    src=HERE/'build_r2/out'
    old=HERE/'build_r1/out'
    base_records=read(old/'TILES.json')['tiles']
    _,sources,ports=inputs()
    with np.load(sources['partition']) as z:
        cls=z['cls']
    records=[]
    for entry in read(src/'GUARD.json')['records']:
        rec=entry['tile']
        f,m=tiles.read_tile(src/rec['file'])
        assert tiles.verify_committed(src,rec,sorted(f))==(True,'ok')
        n=len(f['height_m'])
        center=np.array(m['center_native_yx'])
        matrix=np.array(m['native_to_north_east_m'])
        inv=np.linalg.inv(matrix)
        h=f['height_m']
        size=entry['extent_km']
        prior=next(i['tile'] for i in base_records if i['extent_km']==size and i['band_km']==0)
        baseline,_=tiles.read_tile(old/prior['file'])
        for key in ('native_class','owner','stage_m','stage_250_m','bed_250_m','wet_count_250'):
            np.testing.assert_array_equal(f[key],baseline[key])
        np.testing.assert_array_equal(h[~f['editable']],baseline['height_m'][~f['editable']])
        case=next(c for c in witnesses if c['extent_km']==size and c['band_km']==2)
        counted=matched=assigned=assigned_matched=0
        for r in case['rows']:
            p=np.floor((np.array(r['start'])-center)@matrix/50+n/2).astype(int)
            while np.isnan(f['stage_m'][tuple(p)]):
                options=[]
                for a in (-1,0,1):
                    for b in (-1,0,1):
                        q=p+[a,b]
                        if (a or b) and np.all((q>=0)&(q<n)):
                            options.append(((h[tuple(p)]-h[tuple(q)])/np.hypot(a,b),q))
                slope,q=max(options,key=lambda opt:opt[0])
                if slope<=0:
                    break
                p=q
            end=tuple(np.floor(((p+.5-n/2)*50)@inv+center+.5).astype(int))
            native=r['native']
            edge=np.any(abs((np.array(native)-center)@matrix)>=n*25) or (np.any((p==0)|(p==n-1)) and cls[end]>2)
            if edge:
                continue
            counted+=1
            same=list(end)==native
            matched+=same
            if r['expected_port']:
                assigned+=1
                assigned_matched+=same
        assert assigned==assigned_matched==entry['assigned']
        assert entry['new_interior_dry_pits']==entry['original_ocean_to_dry']==0
        changed=abs(h-baseline['height_m'])>1e-8
        slope=0.
        for dy,dx in ((1,0),(0,1),(1,1),(1,-1)):
            ay,by=(slice(0,-1),slice(1,None)) if dy else (slice(None),slice(None))
            if dx==1:
                ax,bx=slice(0,-1),slice(1,None)
            elif dx==-1:
                ax,bx=slice(1,None),slice(0,-1)
            else:
                ax=bx=slice(None)
            both=changed[ay,ax]|changed[by,bx]
            slope=max(slope,float(abs(h[ay,ax]-h[by,bx])[both].max()/(50*np.hypot(dy,dx))))
        records.append(dict(extent_km=size,assigned_match=assigned_matched,assigned=assigned,
            all_comparable_match=matched,all_comparable=counted,
            max_changed_edge_degrees=float(np.degrees(np.arctan(slope))),
            max_absolute_adjustment_m=float(np.max(abs(h-baseline['height_m'])))))
    save(out/'FINAL.json',dict(results=records,passed=True))


if __name__=='__main__':
    run(output())
