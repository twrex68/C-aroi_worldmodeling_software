"""Check actual combined-reader values against each accepted source field."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from carrand_water_terrain_reader_v1 import WaterTerrain
import carrand_falls_terrain_reader_v1 as falls_module
import carrand_water_terrain_reader_v1 as reader_module
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/carrand_water_terrain_verify_v1.json'

def worker(report):
    p=load_json(PROFILE);row=p['control'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    t=WaterTerrain(ROOT/row['path']);checks={};counts={}
    for rec,keys,depth in t.lakes:
        name=rec['lake'];w=rec['shape'][1]; count=0
        good=[True]*5
        for start in range(0,len(keys),25000):
            kk=keys[start:start+25000];dd=depth[start:start+25000]
            y=kk//w+rec['origin_native_yx'][0];x=kk%w+rec['origin_native_yx'][1]
            r=t.sample_native(y,x)
            good[0]&=bool(np.all((r['kind']==1)&(r['feature_id']==rec['code'])))
            good[1]&=bool(np.all(r['water_m']==rec['surface_m']))
            good[2]&=bool(np.array_equal(r['depth_m'],dd))
            good[3]&=bool(np.array_equal(r['solid_m'],rec['surface_m']-dd))
            good[4]&=bool(np.all(r['island_id']==0));count+=len(kk)
        for label,ok in zip(['identity','separate_water_level','depth_bit_exact','bed_bit_exact','no_island_overlap'],good):checks[name+'_'+label]=ok
        counts[name]=count
    for tile in t.falls.record['tiles']:
        ident=tile['id'];mask=t.falls.data[ident+'_kind']==2
        yy,xx=np.where(mask);origin=tile['grid_origin_en_km'];step=tile['grid_step_km']
        good=True
        for start in range(0,len(yy),25000):
            y=yy[start:start+25000];x=xx[start:start+25000]
            e=origin[0]+(x+.5)*step;n=origin[1]+(y+.5)*step
            r=t.sample_en(e,n)
            good &= bool(np.all(r['kind']==2) and np.all(r['feature_id']==100+int(ident[2:])) and np.array_equal(r['solid_m'],t.falls.data[ident+'_solid_m'][y,x]) and np.isnan(r['water_m']).all())
        checks[ident+'_fine_terrain_exact']=good
    # Compare supported northern/Falls native samples independently of lakes.
    lev=t.falls.levels; yy,xx=np.where(np.isfinite(lev['water_surface_m']))
    good=True;count=0
    for start in range(0,len(yy),25000):
        y=yy[start:start+25000]+lev['native_origin_yx'][0];x=xx[start:start+25000]+lev['native_origin_yx'][1]
        e,n=t.native_to_en(y,x);old=t.falls.sample(e,n);new=t.sample_native(y,x)
        use=new['feature_id']==5
        good &= bool(np.array_equal(new['solid_m'][use],old['solid_m'][use]) and np.array_equal(new['water_m'][use],old['water_m'][use]))
        count+=int(use.sum())
    checks['remaining_northern_falls_exact']=good and count>0
    r=t.sample_native([-1000.,10000.],[-1000.,10000.])
    checks['unsupported_not_extrapolated']=bool(np.all(r['kind']==0) and np.isnan(r['solid_m']).all() and np.isnan(r['water_m']).all())
    checks['scalar_query_supported']=t.sample_native(-1000.,-1000.)['kind'].shape==()
    checks['four_unique_water_levels']=len({r[0]['surface_m'] for r in t.lakes})==4
    checks['no_full_terrain_or_hydrology_claim']=not t.record['full_terrain_adopted'] and not t.record['hydrology_computed']
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),lake_cells=counts,remaining_water_samples=count,scope='Actual combined-reader fidelity; not full production terrain, routing or hydraulic validation.'))

if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(reader_module.__file__),Path(falls_module.__file__),Path(inv.__file__)]))
