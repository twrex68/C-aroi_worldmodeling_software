"""Prove approved bank replacement through the actual composed reader."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_saral_terrain_reader_v6 as reader
import carrand_saral_terrain_reader_v5 as inherited
import saral_width_revision_reader_v1 as width_reader
import carrand_saral_terrain_reader_v3 as previous
import carrand_saral_terrain_reader_v1 as original
import saral_bank_preview_v2 as bank
import saral_continuous_terrain_v2 as continuous
import carrand_water_terrain_reader_v1 as water
import carrand_falls_terrain_reader_v1 as falls
import carrand_lake_reconstruction_v1 as reconstruction
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_bank_composition_verify_v4.json'


def worker(report):
    cfg=load_json(PROFILE);row=cfg['control'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    t=reader.SaralSystemTerrain(ROOT/row['path']);checks={};counts={};main=t.saral;bm=t.bank_model;s=main.data['chainage_km']
    for rec,keys,depth in t.base.lakes:
        good=True;w=rec['shape'][1]
        for start in range(0,len(keys),25000):
            k=keys[start:start+25000];dep=depth[start:start+25000];y=k//w+rec['origin_native_yx'][0];x=k%w+rec['origin_native_yx'][1]
            r=t.sample_native(y,x)
            good &= bool(np.all(r['kind']==1) and np.all(r['feature_id']==rec['code']) and np.all(r['water_m']==rec['surface_m']) and np.array_equal(r['solid_m'],rec['surface_m']-dep) and np.isnan(r['minimum_land_m']).all() and np.isnan(r['bank_target_m']).all() and not r['bank_override'].any())
        checks[rec['lake']+'_all_native_cells_exact']=good;counts[rec['lake']]=len(keys)
    wet_count=0
    for frac in [-.85,0,.85]:
        pts=main.offset_points(np.arange(len(s)),frac*main.data['width_km']/2);y,x=main.native(pts)
        a=previous.SaralSystemTerrain.sample_native(t,y,x);b=t.sample_native(y,x);wet=a['kind']>0
        checks['composed_wet_fields_exact_'+str(frac)]=bool(all(np.array_equal(a[k][wet],b[k][wet],equal_nan=True) for k in a) and not b['bank_override'][wet].any() and np.isnan(b['bank_target_m'][wet]).all())
        wet_count+=int(wet.sum())
    # Compare actual opening targets with the bank reader at inner and outer
    # plain positions; retained old rims may not impose a second minimum.
    measurements=[];total_replaced=0;worst_old_excess=0.;dry_count=0
    for op in bm.bank_record['openings']:
        ii=np.array([np.argmin(abs(s-v)) for v in np.linspace(op['core_km'][0]+2,op['core_km'][1]-2,13)])
        side=op['side'];sign=1 if side=='left' else -1
        run=bm.banks[side+'_distance_from_shore_km'][ii,-1]
        off=sign*(main.data['width_km'][ii,None]/2+run[:,None]*np.array([.01,.05,.15,.3,.6,.9,1.,1.05]))
        ids=np.broadcast_to(ii[:,None],off.shape).ravel();pts=main.offset_points(ids,off.ravel());y,x=main.native(pts)
        xyz_raw=bm.sample_xyz(pts);raw=bm.sample_native(y,x);a=previous.SaralSystemTerrain.sample_native(t,y,x);b=t.sample_native(y,x)
        use=(b['kind']==0)&raw['bank_changed'];valid=use&np.isfinite(raw['minimum_land_m']);dry_count+=int(valid.sum())
        checks[op['id']+'_actual_targets_replace_old_bank']=bool(valid.any() and np.array_equal(b['minimum_land_m'][use],raw['minimum_land_m'][use],equal_nan=True) and np.array_equal(b['bank_target_m'][use],raw['minimum_land_m'][use],equal_nan=True) and b['bank_override'][use].all())
        excess=a['minimum_land_m']-b['minimum_land_m'];replaced=valid&np.isfinite(excess)&(excess>1e-6)
        total_replaced+=int(replaced.sum());worst_old_excess=max(worst_old_excess,float(np.max(excess[replaced],initial=0)))
        both=np.isfinite(raw['minimum_land_m'])&np.isfinite(xyz_raw['minimum_land_m']);roundtrip_error=float(np.max(abs(raw['minimum_land_m'][both]-xyz_raw['minimum_land_m'][both]),initial=0));roundtrip_mask_changes=int(np.count_nonzero(np.isfinite(raw['minimum_land_m'])!=np.isfinite(xyz_raw['minimum_land_m'])))
        checks[op['id']+'_roundtrip_finite_height_error_below_micrometre']=roundtrip_error<1e-6
        checks[op['id']+'_roundtrip_outer_boundary_classification_exact']=roundtrip_mask_changes==0
        measurements.append(dict(xyz_native_roundtrip_maximum_finite_error_m=roundtrip_error,xyz_native_roundtrip_finite_mask_differences=roundtrip_mask_changes,id=op['id'],sample_count=len(ids),finite_bank_targets=int(valid.sum()),legacy_higher_minima_removed=int(replaced.sum()),maximum_legacy_excess_m=float(np.max(excess[replaced],initial=0))))
    checks['legacy_higher_rim_constraints_removed']=total_replaced>0
    # Test every long outer endpoint against the conservative selection box.
    bounded=True
    for side,sign in [('left',1),('right',-1)]:
        off=sign*(main.data['width_km']/2+bm.banks[side+'_distance_from_shore_km'][:,-1]);y,x=main.native(main.offset_points(np.arange(len(s)),off))
        bounded &= bool(np.all((y>=t.bank_lo[0])&(y<=t.bank_hi[0])&(x>=t.bank_lo[1])&(x<=t.bank_hi[1])))
    checks['all_saved_outer_bank_endpoints_inside_query_bounds']=bounded
    for tile in t.base.falls.record['tiles']:
        ident=tile['id'];mask=t.base.falls.data[ident+'_kind']==2;yy,xx=np.where(mask);origin=tile['grid_origin_en_km'];step=tile['grid_step_km'];good=True
        for start in range(0,len(yy),25000):
            iy=yy[start:start+25000];ix=xx[start:start+25000];e=origin[0]+(ix+.5)*step;n=origin[1]+(iy+.5)*step;y,x=t.base.falls._native(e,n);r=t.sample_native(y,x)
            good &= bool(np.all(r['kind']==2) and np.array_equal(r['solid_m'],t.base.falls.data[ident+'_solid_m'][iy,ix]) and not r['bank_override'].any() and np.isnan(r['bank_target_m']).all())
        checks[ident+'_fine_island_land_exact']=good
    checks['no_full_terrain_or_hydraulic_adoption']=not t.record['full_terrain_adopted'] and not t.record['hydrology_computed']
    write_new_json(report,dict(passed=bool(all(checks.values())),checks=checks,check_count=len(checks),lake_cell_counts=counts,main_wet_comparison_queries=wet_count,opening_samples=measurements,finite_opening_targets=dry_count,legacy_higher_minima_removed=total_replaced,maximum_legacy_excess_m=worst_old_excess,scope='Composed bank-target replacement; all approved native lake samples, fine island land and sampled river wet fields exact. Source target arrays are not finished land. Protected contacts, held means, competing-bank continuity, tributary confluences and production remain unresolved.'))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,inherited,width_reader,previous,original,bank,continuous,water,falls,reconstruction,inv]]))
