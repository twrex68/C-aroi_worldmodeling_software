"""Verify composition and diagnose the two real lake-mouth footprints."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_saral_terrain_reader_v3 as composed
import carrand_saral_terrain_reader_v1 as prior_composed
import carrand_water_terrain_reader_v1 as water_module
import carrand_falls_terrain_reader_v1 as falls_module
import saral_continuous_terrain_v2 as continuous
import saral_continuous_terrain_v1 as old_continuous
import inventory_carrand_v4 as inv
import carrand_lake_reconstruction_v1 as reconstruction

PROFILE=PKG/'profiles/saral_composition_verify_v3.json'

def worker(report):
    p=load_json(PROFILE);row=p['control'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    t=composed.SaralSystemTerrain(ROOT/row['path']);checks={};counts={}
    for rec,keys,depth in t.base.lakes:
        ok=True;w=rec['shape'][1]
        for start in range(0,len(keys),25000):
            k=keys[start:start+25000];dep=depth[start:start+25000];y=k//w+rec['origin_native_yx'][0];x=k%w+rec['origin_native_yx'][1]
            r=t.sample_native(y,x)
            ok &= bool(np.all(r['kind']==1) and np.all(r['feature_id']==rec['code']) and np.all(r['water_m']==rec['surface_m']) and np.array_equal(r['solid_m'],rec['surface_m']-dep) and np.isnan(r['minimum_land_m']).all())
        checks[rec['lake']+'_all_approved_cells_preserved']=ok;counts[rec['lake']]=len(keys)
    main=t.saral;line=main.data['native_yx'];r=t.sample_native(*line.T)
    checks['main_centreline_all_wet']=bool(np.all(r['kind']==1));known=np.isin(r['feature_id'],[1,4]);new=r['feature_id']==6
    checks['main_only_expected_receivers']=bool(np.all(known|new))
    outside=new&(main.data['chainage_km']>6)&(main.data['chainage_km']<main.data['chainage_km'][-1]-6)
    checks['centre_profile_preserved_outside_local_joins']=bool(np.allclose(r['water_m'][outside],main.data['water_m'][outside],atol=1e-7,rtol=0) and np.allclose(r['solid_m'][outside],main.data['bed_m'][outside],atol=1e-7,rtol=0))
    centre_refinement=dict(water_m=float(np.max(abs(r['water_m'][new]-main.data['water_m'][new]))),bed_m=float(np.max(abs(r['solid_m'][new]-main.data['bed_m'][new]))))
    checks['composed_centre_water_descends']=bool(np.all(np.diff(r['water_m'])<=1e-7))
    checks['composed_centre_bed_descends']=bool(np.all(np.diff(r['solid_m'])<=1e-7))
    # Inspect every station's two bank interiors, where no accepted lake overrides.
    i=np.arange(len(line));bank_good=True;raised_count=0;largest_raise=0.
    for sign in [-1,1]:
        off=sign*(main.data['width_km']/2+.2);pts=main.offset_points(i,off);y,x=main.native(pts);out=t.sample_native(y,x);raw=main.sample_xyz(pts)
        bank=(raw['kind']==2)&(out['kind']==0)
        bank_good &= bool(np.all(out['minimum_land_m'][bank]>=raw['centre_water_m'][bank]-1e-7))
        delta=out['minimum_land_m'][bank]-out['regional_support_m'][bank];raised_count+=int(np.count_nonzero(delta>0));largest_raise=max(largest_raise,float(delta.max(initial=0)))
    checks['dry_banks_have_water_clearance']=bank_good
    mouths=[];arrays={}
    axis=np.arange(-6,6.0001,.05)
    for name,idx,code in [('saral',0,4),('carrand',len(line)-1,1)]:
        origin=main.xyz(*line[idx]);segment=min(idx,len(main.a)-1);east=main.tangent[segment];north=main.normal[segment]
        along,cross=np.meshgrid(axis,axis);rho=np.hypot(along,cross);direction=np.divide(along[...,None]*east+cross[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0)
        pts=np.cos(rho/main.radius)[...,None]*origin+np.sin(rho/main.radius)[...,None]*direction
        y,x=main.native(pts);yy=y.ravel();xx=x.ravel();rr={}
        chunks=[]
        for start in range(0,yy.size,12000):chunks.append(t.sample_native(yy[start:start+12000],xx[start:start+12000]))
        for key in ['kind','feature_id','water_m','solid_m','minimum_land_m']:rr[key]=np.concatenate([ch[key] for ch in chunks]).reshape(y.shape)
        labels,num=ndimage.label(rr['kind']==1,np.ones((3,3),bool));river=rr['feature_id']==6;lake=rr['feature_id']==code
        shared=set(np.unique(labels[river]))&set(np.unique(labels[lake]));shared.discard(0)
        checks[name+'_actual_mouth_connected']=bool(shared)
        max_water_jump=0.;max_bed_jump=0.;contacts=0
        for dy,dx in [(1,0),(0,1)]:
            a=(slice(0,y.shape[0]-dy),slice(0,y.shape[1]-dx));b=(slice(dy,y.shape[0]),slice(dx,y.shape[1]))
            touch=(river[a]&lake[b])|(lake[a]&river[b]);contacts+=int(touch.sum())
            max_water_jump=max(max_water_jump,float(np.max(np.abs(rr['water_m'][a][touch]-rr['water_m'][b][touch]),initial=0)))
            max_bed_jump=max(max_bed_jump,float(np.max(np.abs(rr['solid_m'][a][touch]-rr['solid_m'][b][touch]),initial=0)))
        checks[name+'_positive_submerged_depth']=bool(np.all(rr['water_m'][rr['kind']==1]>rr['solid_m'][rr['kind']==1]))
        mouths.append(dict(lake=name,spacing_m=50,shape=list(y.shape),connected_shared_components=len(shared),contacts_4_neighbor=contacts,maximum_sampled_water_jump_m=max_water_jump,maximum_sampled_bed_jump_m=max_bed_jump))
        for key in rr:arrays[name+'_'+key]=rr[key]
    # Record the v1 boundary failure, rather than assuming every failure was an edge.
    old=old_continuous.SaralMainTerrain(ROOT/t.record['inputs']['saral_approval']['path']);inds=np.arange(0,len(line)-1,5);bad=0;max_edge_error=0.
    for sign in [-1,1]:
        points=main.offset_points(inds,sign*main.data['width_km'][inds]/2);before=old.sample_xyz(points);after=main.sample_xyz(points)
        fail=(before['kind']==1)&(before['water_m']<=before['bed_m']);bad+=int(fail.sum())
        if fail.any():max_edge_error=max(max_edge_error,float(np.max(np.abs(before['distance_km'][fail]-before['width_km'][fail]/2))))
        checks['v1_edge_failure_fixed_'+str(sign)]=bool(np.all(after['kind'][fail]==2))
    face_results=[]
    for mouth in t.aprons['mouths']:
        inner=[];outer=[]
        for cy,cx,_ in mouth['cells_y_x_bed_m']:
            for side in [-1,1]:
                for u in np.linspace(-.45,.45,11):
                    inner += [[cy+u,cx+side*(.5-1e-6)],[cy+side*(.5-1e-6),cx+u]]
                    outer += [[cy+u,cx+side*(.5+1e-6)],[cy+side*(.5+1e-6),cx+u]]
        inner=np.array(inner);outer=np.array(outer)
        a=t.sample_native(*inner.T);b=t.sample_native(*outer.T)
        hit=(a['feature_id']==mouth['code'])&(b['feature_id']==6)
        water_error=float(np.max(abs(a['water_m'][hit]-b['water_m'][hit]),initial=0));bed_error=float(np.max(abs(a['solid_m'][hit]-b['solid_m'][hit]),initial=0))
        checks[mouth['lake']+'_one_sided_face_water_continuity']=bool(hit.any() and water_error<1e-5)
        checks[mouth['lake']+'_one_sided_face_bed_continuity']=bool(hit.any() and bed_error<1e-5)
        face_results.append(dict(lake=mouth['lake'],face_samples=int(hit.sum()),offset_native_cells=1e-6,water_error_m=water_error,bed_error_m=bed_error))
    output=report.parent/'SARAL_MOUTH_COMPOSITION_v3.npz'
    with output.open('xb') as f:np.savez_compressed(f,axis_km=axis,**arrays)
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),lake_cell_counts=counts,mouths=mouths,centre_refinement=centre_refinement,face_continuity=face_results,bank_controls_above_coarse_support=raised_count,maximum_sampled_bank_raise_m=largest_raise,
        exact_edge_issue={'v1_zero_depth_wet_points':bad,'maximum_distance_error_km':max_edge_error,'fixed_in_v2':True},
        mouth_diagnostic={'path':output.relative_to(ROOT).as_posix(),**file_identity(output)},
        scope='Approved lake priority, continuous main-centre fidelity, source bank minima and sampled open mouth topology. Reported water/bed boundary jumps are unresolved integration diagnostics, not silently accepted continuity.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [composed,prior_composed,water_module,falls_module,continuous,old_continuous,inv,reconstruction]]))
