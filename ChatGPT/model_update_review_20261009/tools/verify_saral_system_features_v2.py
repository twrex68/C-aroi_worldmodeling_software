"""Check lake/island preservation through the actual full-network consumer."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_saral_terrain_reader_v11 as reader
import carrand_saral_terrain_reader_v8 as bank_prior
import saral_mapped_relief_v1 as relief
import carrand_saral_terrain_reader_v7 as wet_prior
import saral_bank_join_reader_v1 as joined
import saral_branch_banks_v1 as branch
import carrand_saral_terrain_reader_v6 as previous
import carrand_saral_terrain_reader_v5 as inherited
import carrand_saral_terrain_reader_v3 as older
import carrand_saral_terrain_reader_v1 as original
import saral_wet_network_v2 as network
import saral_confluence_reader_v2 as confluence
import saral_width_revision_reader_v1 as widths
import saral_bank_preview_v2 as bank
import saral_continuous_terrain_v2 as continuous
import carrand_water_terrain_reader_v1 as water
import carrand_falls_terrain_reader_v1 as falls
import carrand_lake_reconstruction_v1 as reconstruction
import inventory_carrand_v4 as inv
import saral_valley_grade_reader_v1 as grading
import build_saral_valley_context_v1 as grade_geom
PROFILE=PKG/'profiles/saral_system_feature_verify_v2.json'

def worker(report):
    p=load_json(PROFILE);r=p['control'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];t=reader.SaralSystemTerrain(ROOT/r['path']);checks={};counts={}
    for rec,keys,depth in t.base.lakes:
        good=True;w=rec['shape'][1]
        for start in range(0,len(keys),8192):
            k=keys[start:start+8192];d=depth[start:start+8192];y=k//w+rec['origin_native_yx'][0];x=k%w+rec['origin_native_yx'][1];z=t.sample_native(y,x)
            good &= bool(np.all(z['kind']==1) and np.all(z['feature_id']==rec['code']) and np.all(z['water_m']==rec['surface_m']) and np.array_equal(z['solid_m'],rec['surface_m']-d) and np.isnan(z['minimum_land_m']).all() and not z['network_updated'].any())
        checks[rec['lake']+'_all_native_cells_exact']=good;counts[rec['lake']]=len(keys)
    for tile in t.base.falls.record['tiles']:
        ident=tile['id'];mask=t.base.falls.data[ident+'_kind']==2;yy,xx=np.where(mask);origin=tile['grid_origin_en_km'];step=tile['grid_step_km'];good=True
        for start in range(0,len(yy),8192):
            iy=yy[start:start+8192];ix=xx[start:start+8192];e=origin[0]+(ix+.5)*step;n=origin[1]+(iy+.5)*step;y,x=t.base.falls._native(e,n);z=t.sample_native(y,x)
            good &= bool(np.all(z['kind']==2) and np.array_equal(z['solid_m'],t.base.falls.data[ident+'_solid_m'][iy,ix]) and not z['network_updated'].any())
        checks[ident+'_all_fine_land_exact']=good;counts[ident]=len(yy)
    for i,m in enumerate(t.network.models[1:],1):
        y,x=m.data['native_yx'].T;z=t.sample_native(y,x);raw=t.network.sample_native(y,x);base=t.base.sample_native(y,x);use=base['kind']==0
        checks[t.network.ids[i]+'_all_centres_integrated']=bool(np.all(z['kind']==1) and np.all(z['depth_m']>0) and np.allclose(z['solid_m'][use],raw['bed_m'][use],atol=1e-8,rtol=0) and np.isnan(z['minimum_land_m']).all())
        checks[t.network.ids[i]+'_stable_noncolliding_ids']=bool(np.all((z['feature_id'][use]==6)|(z['feature_id'][use]>=1001)))
    for side in [-.85,0,.85]:
        m=t.saral;ids=np.arange(len(m.data['chainage_km']));pts=m.offset_points(ids,side*m.data['width_km']/2);y,x=m.native(pts);a=previous.SaralSystemTerrain.sample_native(t,y,x);z=t.sample_native(y,x);alone=~z['network_updated'];wet=alone&(a['kind']>0)
        checks['main_only_and_lake_aprons_exact_'+str(side)]=bool(all(np.array_equal(a[k][wet],z[k][wet],equal_nan=True) for k in a))
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),preserved_cell_counts=counts,scope='Actual combined v11 approved-valley-grade consumer: every native named-lake cell and fine break-island land cell, all tributary centre vertices, and main-only/lake-apron wet comparison samples. Wet/lake/island preservation through approved dry-bank integration. Continuous mean assembly, final terrain, estuary and hydraulics remain pending.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [grading,grade_geom,reader,bank_prior,relief,wet_prior,joined,branch,previous,inherited,older,original,network,confluence,widths,bank,continuous,water,falls,reconstruction,inv]]))
