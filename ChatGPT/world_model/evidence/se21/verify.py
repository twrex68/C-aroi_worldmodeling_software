"""Project the original art into each unchanged fixture and test identifiability."""
import importlib.util

import numpy as np
from PIL import Image
import cearoi_metric_v1 as planet
import cearoi_world_stitch_lib_v1 as tile
from survey import ART,D,ROOT,output,read,save
from join import inventoried

# Load the existing independent route tracer by path to avoid the local verify module name.
spec=importlib.util.spec_from_file_location('prior_route_verifier',D.parent/'nj21/verify.py')
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)


def main(out):
    s=read(D/'survey_r2/out/SOURCES.json')
    assert tile.sha256(ART)==s['source_sha256']
    geo,cls,lake,z,path,_,route=prior.route_controls()
    donor,receiver=path[-2:]
    corner=(donor+receiver)*.5
    lat0,lon0=geo.latlon(*corner)
    lat,lon=geo.latlon(*path[-2:].T)
    direction=np.array([-(lat[1]-lat[0])*planet.KM_PER_DEG,
                        planet.wrap_dlon(lon[1]-lon[0])*planet.ew_km_per_deg(lat0)])
    leg_m=np.linalg.norm(direction)*1000
    south,east=direction/np.linalg.norm(direction)
    def source_indices(along,across):
        a=lat0-(south*along-east*across)/(planet.KM_PER_DEG*1000)
        b=lon0+(east*along+south*across)/(planet.ew_km_per_deg(lat0)*1000)
        yy,xx=geo.inverse(a,b)
        return np.floor(yy+.5).astype(int),np.floor(xx+.5).astype(int)
    ks=D.parent/'ks21'
    scales={}
    maps={}
    for rec in inventoried(ks,'control_r1/out/CONTROL_TILES.json')['records']:
        target=ks/'control_r1/out'/rec['file']
        f,m=tile.read_tile(target)
        assert tile.verify_committed(target.parent.parent,rec,sorted(f))==(True,'ok')
        n=f['native_class'].shape[0]
        r,c=m['port_rc']
        yy,xx=np.indices((n,n))
        iy,ix=source_indices((yy+.5-r)*m['pitch_m'],(xx-c)*m['pitch_m'])
        assert np.array_equal(f['source_y'],iy) and np.array_equal(f['source_x'],ix)
        left,top=int(ix.min()),int(iy.min())
        with Image.open(ART) as im:
            chip=np.array(im.crop((left,top,int(ix.max()+1),int(iy.max()+1))).convert('RGB'),dtype=int)
        raw=chip[iy-top,ix-left]
        artwet=raw[:,:,2]-raw[:,:,0]>15
        wet=(cls[iy,ix]==0)&(lake[iy,ix]==0)
        assert np.array_equal(wet,f['native_class']==0)
        assert np.all(f['marine_stage_m'][wet].view('uint64')==0) and np.array_equal(np.isfinite(f['marine_stage_m']),wet)
        assert np.array_equal(f['parent_height_m'],z[iy,ix]) and np.array_equal(path,f['route_yx'])
        assert np.array_equal(f['route_height_m'],z[tuple(path.T)])
        assert np.all(f['kunis_with_control'][np.isfinite(f['support_m'])])
        assert not artwet[r-1,c] and artwet[r,c]
        # Move an illustrative crossing by one pitch either way along the trace.
        # Both hypotheses keep every original trace sample; the adjacent fixture centres differ.
        trace=s['traces'][ART.name]
        hypotheses=[]
        for station in (-50,50):
            assert all((v['along_m']>station)==v['wet'] for v in trace)
            hypotheses.append(dict(crossing_m=station,nearest_two_centres_wet=[
                bool(q>station) for q in (-m['pitch_m']/2,m['pitch_m']/2)]))
        np.savez_compressed(out/f'ART_{n}.npz',original_art_wet=artwet,source_y=iy,source_x=ix)
        with np.load(out/f'ART_{n}.npz') as back:
            assert np.array_equal(back['original_art_wet'],artwet)
        maps[n]=artwet
        scales[str(n)]=dict(art_wet=int(artwet.sum()),c2_wet=int(wet.sum()),
             art_vs_c2_disagreement=int((artwet!=wet).sum()),different_source_pixels=len(set(zip(iy.flat,ix.flat))),
             terminal_dry_wet=[bool(artwet[r-1,c]),bool(artwet[r,c])],sample_preserving_alternatives=hypotheses,
             stage_exact=True,route_exact=True)
    assert np.array_equal(maps[120],maps[240][60:180,60:180])
    save(out/'VERIFY.json',dict(fixtures=scales,route=route,same_overlap=True,support_bracket_m=[-leg_m/2,leg_m/2],
         bracket_in_50m_intervals=leg_m/50,verified=True,shore_located_at_50m=False))


if __name__=='__main__':
    main(output())
