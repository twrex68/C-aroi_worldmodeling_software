"""Check the saved local ownership and trace the underlying inlet in the original C2."""
import math

import numpy as np
from scipy.ndimage import label
import cearoi_metric_v1 as planet
import cearoi_world_stitch_lib_v1 as tiles
from control import D,NJ,inventoried,output,read,save
from verify import route_controls


def main(out):
    geo,cls,lake,z,path,registered,route = route_controls()
    inputs = inventoried(NJ,'join_r1/out/JOINS.json')['records']
    index = read(D/'control_r1/out/CONTROL_TILES.json')
    report = {}
    overlap = {}
    donor,receiver = path[-2:]
    corner = (donor+receiver)/2
    lat0,lon0 = geo.latlon(*corner)
    lat1,lon1 = geo.latlon(*receiver)
    w,h = index['world_size']
    x0,x1 = lon0*w/360,lon1*w/360
    width = planet.ew_km_per_deg(lat0)*360000/w
    along_m = 1000*math.hypot((lat1-lat0)*planet.KM_PER_DEG,(lon1-lon0)*planet.ew_km_per_deg(lat0))
    to_edge = along_m*(2049-x0)/(x1-x0)
    assert abs(to_edge-inventoried(NJ,'verify_r2/out/REGISTRATION.json')['first_registered_water_boundary_along_m'])<1e-6
    for rec in index['records']:
        old = next(t for t in inputs if t['tile_id']==rec['tile_id'])
        original = NJ/'join_r1/out'/old['file']
        assert tiles.sha256(original)==old['file_sha256']
        base,_ = tiles.read_tile(original)
        f,m = tiles.read_tile(D/'control_r1/out'/rec['file'])
        assert tiles.verify_committed(D/'control_r1/out',rec,sorted(f))==(True,'ok')
        for k,a in base.items():
            assert a.dtype==f[k].dtype and a.shape==f[k].shape and a.tobytes()==f[k].tobytes(),k
        n=f['native_class'].shape[0]
        r,c=m['port_rc']
        iy,ix=f['source_y'],f['source_x']
        assert np.array_equal(cls[iy,ix],f['native_class']) and np.array_equal(lake[iy,ix],f['lake_id'])
        assert np.array_equal(path,f['route_yx']) and np.array_equal(z[tuple(path.T)],f['route_height_m'])
        wet=(cls[iy,ix]==0)&(lake[iy,ix]==0)
        assert np.all(f['marine_stage_m'][wet].view('uint64')==0) and np.array_equal(np.isfinite(f['marine_stage_m']),wet)
        # Evaluate every fixture centre through the original map lookup.
        gridrow,gridcol=np.indices((n,n))
        ds=(gridrow-r+.5)*m['pitch_m']
        dc=(gridcol-c)*m['pitch_m']
        south=-(lat1-lat0)*planet.KM_PER_DEG*1000/along_m
        east=(lon1-lon0)*planet.ew_km_per_deg(lat0)*1000/along_m
        la=lat0-(south*ds-east*dc)/(1000*planet.KM_PER_DEG)
        lo=lon0+(east*ds+south*dc)/(1000*planet.ew_km_per_deg(lat0))
        raw=np.array([registered(a,b)[1] for a,b in zip(la.flat,lo.flat)]).reshape(n,n)
        expected=raw&wet
        enabled=f['kunis_with_control']
        assert np.array_equal(raw,f['registered_fill']) and np.array_equal(expected,f['kunis_without_control'])
        same=(iy==receiver[0])&(ix==receiver[1])
        parts,_=label(same&wet)
        port=parts[r,c]
        assert port and np.any((parts==port)&expected)
        added=enabled & ~expected
        assert np.array_equal(enabled,expected|(parts==port)) and not enabled[r-1,c]
        strip=np.isfinite(f['support_m'])
        assert np.all(added[strip]) and abs(f['support_m'][strip].sum()-116)<1e-10
        assert np.all(enabled[r:r+round(along_m/m['pitch_m']),c])
        report[str(n)]=dict(new_local_owners=int(added.sum()),wet_cells=int(wet.sum()),
            seed_cells_in_receiver=int((same&expected).sum()),stage_bit_exact=True,
            raw_station_owner=[False,False],controlled_station_owner=[True,True],
            original_fields_exact=len(base),changed_native_roles=0)
        overlap[n]=enabled
    assert np.array_equal(overlap[120],overlap[240][60:180,60:180])
    save(out/'VERIFY.json',dict(verified=True,route=route,fixtures=report,overlap_exact=True,
        world_corner_x=x0,world_receiver_x=x1,pixel_width_m=width,
        horizontal_to_edge_m=(x0-2049)*width,along_track_to_edge_m=to_edge,
        full_c2_final_step_m=along_m*2,source_rgba=index['source_pixels_rgba_or_rgb']))

if __name__=='__main__':
    main(output())
