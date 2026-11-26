"""Locate the mapped Kunis entry along the already tested terminal leg."""
import math

import numpy as np
from PIL import Image
import cearoi_metric_v1 as planet
import cearoi_sheet_geom_v2 as sheets

from join import D, ROOT, SH, inventoried, output, read, save


def inspect(out):
    record=inventoried(SH,'check_r3/out/ROUTES.json')['results']['Kunis']['witness']
    geo=sheets.sheet_geom('lp')
    donor,receiver=np.asarray(record['native_path_yx'][-2:])
    corner=(donor+receiver)*.5
    lat0,lon0=geo.latlon(*corner)
    lat1,lon1=geo.latlon(*receiver)
    run_m=1000*math.hypot((lat1-lat0)*planet.KM_PER_DEG,
                            planet.wrap_dlon(lon1-lon0)*planet.ew_km_per_deg(lat0))
    rows=read(D.parent/'fm14/marine_r1/out/MARINE_CONTROLS.json')['inputs']
    path=next(item['path'] for item in rows if 'kunis_boundary_registration.json' in item['path'])
    spec=read(ROOT/path)
    reg=spec['registration']
    w,h=reg['world_size_px']
    with Image.open(ROOT/spec['candidate_fill']['mask_path']) as image:
        mask=np.asarray(image.convert('L'))!=0
    def world(lat,lon):
        return np.array([lon*w/360,(planet.WORLD_LAT_MAX-lat)*h/(2*planet.WORLD_LAT_MAX)])
    start,end=world(lat0,lon0),world(lat1,lon1)
    segments={0.,1.}
    for a,b in zip(start,end):
        for edge in range(math.floor(min(a,b))+1,math.ceil(max(a,b))):
            segments.add((edge-a)/(b-a))
    segments=sorted(segments)
    result=[]
    for l,r in zip(segments,segments[1:]):
        x,y=np.floor(start+(end-start)*((l+r)/2)).astype(int)
        wet=bool(mask[y-reg['translation_world_y'],x-reg['translation_world_x']])
        t=(l+r)/2
        assert np.array_equal(np.floor(corner+(receiver-corner)*t+.5),receiver)
        result.append(dict(from_m=l*run_m,to_m=r*run_m,world_xy=[int(x),int(y)],registered_kunis=wet))
    assert result[-1]['registered_kunis'] and result[-1]['world_xy']==record['terminal_world_xy']
    measured=read(D/'verify_r1/out/VERIFY.json')['results']
    for s in (50,100):
        seg=next(v for v in result if v['from_m']<s<v['to_m'])
        for n in (120,240):
            check=next(v for v in measured[f'{n}_corprey']['shore_registration'] if v['station_m']==s)
            assert check['world_xy']==seg['world_xy'] and check['inside_registration']==seg['registered_kunis']
    first=next(v['from_m'] for v in result if v['registered_kunis'])
    save(out/'REGISTRATION.json',dict(origin_fractional_native_yx=corner.tolist(),origin_latlon=[lat0,lon0],
        receiver_centre_along_m=run_m,first_registered_water_boundary_along_m=first,
        gap_beyond_supported_profile_m=first-116,segments= result,
        convention='Local tangent distances from the diagonal C2 cell corner. The pixel edge has no measured shoreline accuracy.'))


if __name__=='__main__':
    inspect(output())
