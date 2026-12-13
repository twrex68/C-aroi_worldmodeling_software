"""Reopen both hill DEM bands and the restart independently at every native ownership position."""
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    a=load_json(HERE/'export_r1/out/EXPORTED.json')
    emitted=a['release'];man=store/emitted['manifest']
    assert emitted['sha256']==file_identity(man)['sha256']
    manifest=load_json(man)
    for key,ident in manifest['files'].items():
        assert file_identity(store/key)==ident
    before=load_json(EV/'hm33/readback_r4/out/READBACK.json')
    ownership=load_json(EV/'hm33/catalog_r1/out/CHECK.json')
    prior=load_json(store/before['manifest'])
    assert ownership['release']==before['manifest']
    pat=next(k for k in manifest['files'] if k.endswith('terrain-and-drainage.npz'))
    old_pat=next(k for k in prior['files'] if k.endswith('terrain-and-drainage.npz'))
    with np.load(store/pat,allow_pickle=False) as s,np.load(store/old_pat,allow_pickle=False) as base:
        coords=s['coords'];z=s['height_m'];ol=base['height_m'];sy,sx=s['subdivision']
        sea=s['marine'];ruled=s['ruled'];lo=coords.min(axis=0);hi=coords.max(axis=0)+1
        for k in ('coords','subdivision','marine','ruled','dlat_deg','dlon_deg','latitude_at_y0','longitude_at_x0'):
            np.testing.assert_array_equal(s[k],base[k])
        assert np.isfinite(z).all() and np.max(abs(z[ruled]-ol[ruled]))<=10.001
        delta=z[ruled]-ol[ruled]
        relief=[]
        slope=[]
        ns=np.deg2rad(float(s['dlat_deg']))*10512070.
        ew=10512070.*np.deg2rad(float(s['dlon_deg']))*np.cos(np.deg2rad(float(s['latitude_at_y0'])-coords[:,0]*sy*float(s['dlat_deg'])))
        for i in np.flatnonzero(ruled):
            gy,gx=np.gradient(z[i],ns,ew[i])
            slope.extend(np.degrees(np.arctan(np.hypot(gy[2:-2:5,2:-2:5],gx[2:-2:5,2:-2:5]))).ravel())
            for y in (0,sy-21):
                for x in (0,sx-21):
                    relief.append(float(np.ptp(z[i,y:y+21,x:x+21])))
        np.testing.assert_array_equal(z[~ruled],ol[~ruled])
    declared.require_inside('lp',[*map(int,lo),*map(int,hi)],root=root)
    changed=0;land=0;water=0
    with rasterio.open(store/a['terrain']) as ds,rasterio.open(store/before['terrain']) as old:
        assert ds.shape==old.shape and ds.crs==old.crs and ds.transform==old.transform and ds.descriptions==old.descriptions
        for start in range(lo[0],hi[0],3):
            end=min(start+3,hi[0])
            sl=Window(0,(start-lo[0])*sy,ds.width,(end-start)*sy)
            now=ds.read(window=sl);previous=old.read(window=sl)
            np.testing.assert_array_equal(np.isfinite(now),np.isfinite(previous))
            np.testing.assert_array_equal(now[1],previous[1])
            present=np.zeros(now.shape[1:],bool)
            for i in np.flatnonzero((coords[:,0]>=start)&(coords[:,0]<end)):
                y,x=(coords[i]-[start,lo[1]])*[sy,sx]
                expect=now[int(sea[i]),y:y+sy,x:x+sx]
                np.testing.assert_equal(expect,z[i])
                present[y:y+sy,x:x+sx]=True
            assert np.array_equal(present,np.isfinite(now).any(axis=0))
            dry=np.isfinite(now[0]);land+=int(dry.sum());water+=int(np.isfinite(now[1]).sum())
            changed+=int(np.sum(now[0,dry]!=previous[0,dry]))
    assert (land,water)==(before['dry_verified'],before['marine_stage_verified']) and changed==np.count_nonzero(delta)
    # Keep volume, block and terminal references tied to the exact checked underlying footprint.
    record=dict(before,status='PASS',terrain=a['terrain'],manifest=emitted['manifest'],manifest_sha256=emitted['sha256'],
                replaced=before['manifest'],dry_verified=land,marine_stage_verified=water,
                changed_dry_stations=changed,changed_marine_or_neighbour_samples=0,
                saved_changes_p50_p90_p99_max_m=np.percentile(abs(delta),[50,90,99,100]).tolist(),
                all_native_terminal_destinations_exact=a['cells_ending_at_same_marine_native'])
    # The V3 distribution is a comparison and cannot be presented as a measurement of V4.
    record['previous_hill_morphology']=record['signed_hill_morphology']
    percent=[10,50,90,99]
    record['signed_hill_morphology']=dict(quantiles=percent,slope_samples=len(slope),slope_degrees=np.percentile(slope,percent).tolist(),
               one_km_windows=len(relief),one_km_relief_m=np.percentile(relief,percent).tolist())
    write(args.out/'READBACK.json',record)
    checked=dict(ownership,release=emitted['manifest'],independent_readback=file_identity(args.out/'READBACK.json'),
                 exact_geographic_footprint_of=before['manifest'])
    write(args.out/'CHECK.json',checked)


if __name__=='__main__':
    dispatch(main)
