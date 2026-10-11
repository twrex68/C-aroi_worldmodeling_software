"""Exercise the real nested terrain reader against independent source fields."""
from pathlib import Path
import numpy as np
from carrand_falls_terrain_reader_v1 import FallsTerrain
import carrand_falls_terrain_reader_v1 as reader
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_terrain_verify_v1.json'


def worker(report):
    cfg=load_json(PROFILE);inp=cfg['inputs'];path=ROOT/inp['integrated']['path']
    if file_identity(path)['sha256']!=inp['integrated']['sha256']:raise ValueError('Manifest changed')
    terrain=FallsTerrain(path);d=terrain.design
    with np.load(ROOT/d['payload']['path'],allow_pickle=False) as a:original={k:a[k] for k in a.files}
    checks={};measure=[];a=terrain.data
    for number,row in enumerate(d['islands'],1):
        ident=row['id'];mask=original[ident+'_land'];lo=row['native_grid_origin_east_north_km'];step=row['grid_step_km']
        E,N=np.meshgrid(lo[0]+(np.arange(mask.shape[1])+.5)*step,lo[1]+(np.arange(mask.shape[0])+.5)*step)
        out=terrain.sample(E,N);weights=step**2*np.sinc(np.hypot(E,N)/(np.pi*terrain.radius))
        mean=np.average(out['solid_m'][mask]-row['upstream_water_datum_m'],weights=weights[mask])
        checks[ident+'_point_land_and_id_exact']=np.all(out['kind'][mask]==2) and np.all(out['island_id'][mask]==number)
        checks[ident+'_point_height_bit_exact']=np.array_equal(out['solid_m'][mask],original[ident+'_terrain_m'][mask])
        checks[ident+'_no_water_over_land']=np.isnan(out['water_m'][mask]).all() and np.isnan(out['depth_m'][mask]).all()
        checks[ident+'_mean_exact']=abs(mean-row['target_mean_above_upstream_m'])<1e-8
        wet=out['kind']==1;checks[ident+'_all_known_water_has_positive_depth']=np.all(out['depth_m'][wet]>0)
        unknown=out['kind']==0;checks[ident+'_unsupported_not_filled']=np.isnan(out['water_m'][unknown]).all() and np.isnan(out['solid_m'][unknown]).all()
        choose=a['coarse_island_code']==number;area=a['coarse_land_area_km2'][choose].sum();moment=a['coarse_land_height_m_km2'][choose].sum()
        checks[ident+'_coarse_area_recomputed']=abs(area/weights[mask].sum()-1)<1e-12
        checks[ident+'_coarse_height_mean_recomputed']=abs(moment/area-row['upstream_water_datum_m']-mean)<1e-8
        measure.append(dict(id=ident,area_km2=float(area),mean_height_m=float(mean),wet_query_count=int(wet.sum())))
    # Explicitly exercise original water at native fine-grid points, including
    # the northern overlap. Inverse mapping here is independent of the reader.
    base=terrain.base;iy,ix=np.where(base['wet']);fo,fs=base['fine_origin_native_yx'],base['fine_step_native_yx']
    yy,xx=fo[0]+iy*fs[0],fo[1]+ix*fs[1];t=terrain.t
    lat=np.radians(t[3]+t[4]*xx+t[5]*yy);lon=np.radians(t[0]+t[1]*xx+t[2]*yy);dl=lon-terrain.lon0;s,c=np.sin(terrain.lat0),np.cos(terrain.lat0)
    angle=np.arccos(np.clip(s*np.sin(lat)+c*np.cos(lat)*np.cos(dl),-1,1));k=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)
    E=terrain.radius*k*np.cos(lat)*np.sin(dl);N=terrain.radius*k*(c*np.sin(lat)-s*np.cos(lat)*np.cos(dl))
    sample=terrain.sample(E,N);wet=sample['kind']==1
    checks['all_remaining_fine_water_beds_bit_exact']=np.array_equal(sample['solid_m'][wet],base['bed_elevation_m'][iy[wet],ix[wet]])
    checks['all_remaining_fine_water_surfaces_bit_exact']=np.array_equal(sample['water_m'][wet],base['water_surface_m'][iy[wet],ix[wet]])
    checks['all_fine_cells_classified']=np.all(sample['kind']>0)
    checks['no_original_island_height_or_mask_changed']=all(np.array_equal(a[row['id']+'_kind']==2,original[row['id']+'_land']) and np.array_equal(a[row['id']+'_solid_m'][original[row['id']+'_land']],original[row['id']+'_terrain_m'][original[row['id']+'_land']]) for row in d['islands'])
    checks['exact_approval_bound']=load_json(ROOT/terrain.record['inputs']['approval']['path'])['approved'] is True
    checks['no_full_terrain_or_hydraulic_claim']=not terrain.record['full_terrain_adopted'] and not terrain.record['hydrology_computed']
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},check_count=len(checks),islands=measure,fine_water_samples=int(wet.sum()),scope='Actual reader preserves approved island masks/heights and base water/bed values. Conservative coverage preserves each island area and mean. Native topology and analytic cliff faces remain authoritative; the 100 m table is not a navigation mask.'))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(reader.__file__),Path(inv.__file__))))
