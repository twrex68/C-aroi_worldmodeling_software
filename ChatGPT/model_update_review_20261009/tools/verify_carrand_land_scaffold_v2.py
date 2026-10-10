"""Independent saved-payload checks for varied inland shore grades.

Does not import the producer. Checks source authority, native membership,
spherical distance, actual between/within-lake grade variation and mean support.
"""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import survey_carrand_relief_v1 as survey
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json

PROFILE=PKG/'profiles/carrand_land_scaffold_v3.json'


def worker(report):
    cfg=load_json(PROFILE); inputs=cfg['inputs']; p=lambda k:ROOT/inputs[k]['path']
    folder=PKG/'evidence/carrand_land_scaffold_v3.work'
    r=load_json(folder/'CARRAND_MIDDLE_LAND_SCAFFOLD_v3.json')
    receipt=load_json(PKG/'evidence/carrand_land_scaffold_v3.json'); checks={}
    checks['bounded_build_completed']=receipt['passed'] and receipt['accounting']['active_processes']==0
    checks['all_inputs_and_saved_artifacts_pinned']=r['inputs']==inputs and all(file_identity(p(k))['sha256']==v['sha256'] for k,v in inputs.items()) and all(file_identity(folder/k)==v for k,v in receipt['result']['artifacts'].items())
    direction=load_json(p('grade_direction')); selection=load_json(p('selection')); study=load_json(p('study'))
    checks['exact_author_grade_clarification']=direction['direction_approved'] and direction['family']=='middle' and direction['author_replies'][1]=='to be clear I meant the grade from the lake shore inwards, the average grade will be gentle on some then others. Additionally not ALL areas of the shore of a lake will have the same grade it will vary with terrain.' and direction['author_replies'][2]=='then proceed'
    checks['selected_water_elevations_preserved']=selection['approved'] and all(v['design_surface_m']==study['scenarios'][1]['lakes'][name]['surface_m'] for name,v in selection['lakes'].items())
    checks['new_numbers_not_misattributed_to_author']=not direction['numerical_per_lake_assignments_author_selected'] and not r['numerical_assignments_author_selected']
    saral=load_json(p('saral_approval'))
    checks['approved_saral_geometry_preserved']=saral['approved'] and all(file_identity(ROOT/saral[k]['path'])['sha256']==saral[k]['sha256'] for k in ('plate','control'))
    with np.load(folder/'CARRAND_MIDDLE_LAND_SCAFFOLD_v3.npz',allow_pickle=False) as a: data={k:a[k] for k in a.files}
    idx=data['native_plain_index']; val=data['native_plain_datum_m']; codes=data['native_plain_lake_code']; dist=data['native_inland_distance_km']; nearest=data['native_nearest_shore_index']
    si=data['native_shore_index']; sc=data['native_shore_lake_code']; widths=data['shore_inland_width_km']; curves=data['shore_curvature']; margins=data['shore_margin_m']; scores=data['shore_terrain_score']
    with np.load(p('mask'),allow_pickle=False) as a: mask=a['water_feature_id']
    with np.load(p('crop'),allow_pickle=False) as a: land=a['land_final']; cls=a['cls']
    y0,y1,x0,x1=cfg['bbox_y0_y1_x0_x1']; h,w=mask.shape
    checks['native_registration']=np.array_equal(data['native_shape'],[h,w]) and np.array_equal(data['native_origin_yx'],[y0,x0])
    raised=np.zeros(mask.shape,bool); a=np.load(p('raise_mask'),allow_pickle=False); raised[1150-y0:3424-y0,:]=a[:,x0-2088:x1-2088];del a
    removed=np.zeros(mask.shape,bool)
    with np.load(p('outlet_patch'),allow_pickle=False) as a: removed[1180-y0:2160-y0,3400-x0:4680-x0]=a['remove_artificial_barrier']
    dry=(land==1)&~np.isin(cls,(0,1,2,3))&(mask==0)&~removed; plain=dry&(cls==12)&raised
    checks['finite_unique_plain_only_native_controls']=len(idx)==r['plain_control_cells']==len(np.unique(idx)) and all(len(v)==len(idx) for v in (val,codes,dist,nearest)) and np.isfinite(val).all() and np.isfinite(dist).all() and np.all(plain.ravel()[idx]) and np.all(val>=500)
    checks['no_water_or_removed_barrier_control']=np.all(mask.ravel()[idx]==0) and not np.any(removed.ravel()[idx])
    old=load_json(PKG/'profiles/carrand_system_contract_v11.json')['plain_support_scaffold']['payload']
    checks['prior_payload_preserved']=file_identity(ROOT/old['path'])['sha256']==old['sha256']
    with np.load(ROOT/old['path'],allow_pickle=False) as a:
        checks['exact_same_shore_membership_and_minima']=np.array_equal(si,a['native_shore_index']) and np.array_equal(data['native_shore_minimum_m'],a['native_shore_minimum_m'])
    q=cfg['coarse_step_native_cells']
    checks['coarse_support_not_expanded']=np.array_equal(data['coarse_valid'],raised[::q,::q]) and np.isfinite(data['coarse_plain_datum_m']).all() and np.all(data['coarse_plain_datum_m'][data['coarse_valid']]>=500)
    world,frame=inv.geometry(load_json(p('geometry'))); t=frame.transform; radius=world.planet.radius_m/1000
    def latlon(index):
        y=index//w+y0; x=index%w+x0
        return np.deg2rad(t[3]+t[4]*x+t[5]*y),np.deg2rad(t[0]+t[1]*x+t[2]*y)
    def sphere(index):
        lat,lon=latlon(index)
        return np.array([np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]).T
    z=survey.read_crop(p('terrain'),cfg['bbox_y0_y1_x0_x1']); tq=cfg['terrain_sample_native_cells']; sigma=cfg['terrain_smoothing_coarse_cells']
    land_weight=dry[::tq,::tq].astype(float); raw=z[::tq,::tq].astype(float)
    weight=ndi.gaussian_filter(land_weight,sigma,mode='nearest'); weight=np.maximum(weight,1e-9)
    first=ndi.gaussian_filter(raw*land_weight,sigma,mode='nearest')/weight
    second=ndi.gaussian_filter(raw**2*land_weight,sigma,mode='nearest')/weight
    context=np.log1p(np.sqrt(np.clip(second-first**2,0,None)))
    del raw,land_weight,weight,first,second
    all_plain=np.flatnonzero(plain).astype(np.uint32)
    membership=True; distance_ok=True; means=True; shore_ok=True; formula=True; terrain_ok=True; variation=True; monotonic=True; metrics=True; complete=True
    total_area=0; grade_means={}
    for code,name in enumerate(('carrand','wuran','osul','saral'),1):
        rec=next(v for v in r['lakes'] if v['code']==code); sm=sc==code; cm=codes==code; own=si[sm]; actual=idx[cm]; saved=val[cm].astype(float)
        expected=ndi.binary_dilation(mask==code,np.ones((3,3),bool))&dry
        membership &= np.array_equal(own,np.flatnonzero(expected))
        sidx=np.searchsorted(own,nearest[cm]); membership &= np.array_equal(own[sidx],nearest[cm])
        lat,lon=latlon(actual); slat,slon=latlon(nearest[cm])
        hav=np.sin((lat-slat)/2)**2+np.cos(lat)*np.cos(slat)*np.sin((lon-slon)/2)**2
        exact=2*radius*np.arcsin(np.sqrt(np.clip(hav,0,1)))
        distance_ok &= np.max(np.abs(exact-dist[cm]))<1e-5
        local=ndi.map_coordinates(context,np.array([(own//w)/tq,(own%w)/tq]),order=1,mode='nearest')
        quant=np.percentile(local,(10,50,90)); score=np.tanh((local-quant[1])/max(quant[2]-quant[0],.05))
        band=cfg['lakes'][name]['base_inland_width_km']*np.exp(-cfg['terrain_width_strength']*score)
        curvature=cfg['terrain_curvature_strength']*score; margin=2+.5*(1+score)
        terrain_ok &= np.allclose(scores[sm],score,atol=1e-7) and np.allclose(widths[sm],band,atol=1e-5) and np.allclose(curves[sm],curvature,atol=1e-7) and np.allclose(margins[sm],margin,atol=2e-7)
        # Check all candidate membership, including omitted plains, in bounded chunks.
        tree=cKDTree(sphere(own)); expected_parts=[]; nearest_parts=[]
        for start in range(0,len(all_plain),32768):
            chunk=all_plain[start:start+32768]; chord,an=tree.query(sphere(chunk),workers=1)
            km=2*radius*np.arcsin(np.clip(chord/2,0,1)); keep=km<=band[an]
            expected_parts.append(chunk[keep]); nearest_parts.append(own[an[keep]])
        membership &= np.array_equal(actual,np.concatenate(expected_parts)) and np.array_equal(nearest[cm],np.concatenate(nearest_parts));del tree,expected_parts,nearest_parts
        L=selection['lakes'][name]['design_surface_m']; goal=L+35
        means &= rec['lake_surface_m']==L and abs(saved.mean()-goal)<.01 and abs(saved.mean()-rec['fitted_plain_datum_mean_m'])<1e-9
        shore_ok &= np.all(saved[exact<1e-8]>=L+2-1e-4) and np.all(data['native_shore_minimum_m'][sm]>=L+2-1e-4)
        u=exact/band[sidx]; basis=u+curvature[sidx]*u*(u-1); amp=(35-margin[sidx].mean())/basis.mean()
        reconstructed=L+margin[sidx]+amp*basis
        formula &= np.max(np.abs(saved-reconstructed))<.0002 and abs(amp-rec['shape_amplitude_m'])<1e-7
        slopes=amp/band; grade_means[name]=float(slopes.mean())
        variation &= np.percentile(slopes,90)/np.percentile(slopes,10)>1.4 and np.unique(scores[sm]).size>100 and np.corrcoef(score,slopes)[0,1]>.98
        monotonic &= np.all((amp/band)*(1-np.abs(curvature))>0) and np.all((u>=0)&(u<=1+1e-8))
        area=world.planet.radius_m**2*np.deg2rad(1.)**2*abs(t[1]*t[5]-t[2]*t[4])*np.sinc(t[4]/360)*np.sinc(t[5]/360)/1e6*np.cos(lat)
        total_area+=float(area.sum())
        metrics &= abs(slopes.mean()-rec['inland_grade_mean_m_per_km'])<1e-7 and abs(area.sum()-rec['plain_control_area_km2'])<1e-5 and int((saved<z.ravel()[actual]).sum())==rec['plain_target_below_F80_cells']
        complete &= rec['crop_edge_plain_controls']==0 and not np.any((actual//w==0)|(actual//w==h-1)|(actual%w==0)|(actual%w==w-1))
        for example in rec['example_sectors']:
            j=np.searchsorted(own,example['native_index'])
            metrics &= own[j]==example['native_index'] and abs(band[j]-example['width_km'])<1e-7 and abs(slopes[j]-example['grade_m_per_km'])<1e-7
    checks.update(exact_individual_membership=bool(membership),spherical_distance_independently_checked=bool(distance_ok),
        separate_variable_apron_means_lake_plus_35=bool(means),immediate_shore_clearance=bool(shore_ok),
        saved_targets_fit_declared_physical_profiles=bool(formula),local_variation_derived_from_land_terrain=bool(terrain_ok),
        each_lake_has_substantial_local_grade_variation=bool(variation),positive_inland_rise_for_all_terrain_contexts=bool(monotonic),
        reported_grades_areas_rebases_and_examples_correct=bool(metrics),no_crop_edge_truncation=bool(complete))
    ordered=[grade_means[k] for k in ('carrand','wuran','saral','osul')]
    checks['different_average_grades_between_lakes']=all(b/a>1.15 for a,b in zip(ordered,ordered[1:])) and ordered[-1]/ordered[0]>2
    checks['support_change_disclosed']='historical diagnostic' in r['mean_support'] and all('historical_12_cell_diagnostic' in v for v in r['lakes'])
    checks['no_final_terrain_or_hydraulic_claim']=not any(r[k] for k in ('prior_terrain_arrays_modified','approved_water_footprint_modified','nonplain_terrain_replaced','source_stage_integration_complete','physical_shore_relief_complete','solve_ready')) and 'not a seamless final terrain field' in r['regional_lattice_role']
    checks['sources_unchanged_after_verification']=all(file_identity(p(k))['sha256']==v['sha256'] for k,v in inputs.items())
    failed=[k for k,v in checks.items() if not v]
    write_new_json(report,dict(passed=not failed,checks={k:bool(v) for k,v in checks.items()},failed=failed,
        plain_control_area_km2=total_area,inland_grade_means_m_per_km=grade_means,
        scope='Source controls and author-direction consistency only; actual terrain slope, sector joins, relief and hydrology require repaired producer integration.'))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(survey.__file__),Path(inv.__file__))))
