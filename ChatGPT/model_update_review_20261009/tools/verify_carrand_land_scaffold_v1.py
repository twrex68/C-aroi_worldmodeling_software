"""Independent native membership, height-support and scope checks on saved controls."""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
import survey_carrand_relief_v1 as survey
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_land_scaffold_v2.json'


def worker(report):
    cfg=load_json(PROFILE);inputs=cfg['inputs'];p=lambda k:ROOT/inputs[k]['path']
    directory=PKG/'evidence/carrand_land_scaffold_v2.work'
    r=load_json(directory/'CARRAND_MIDDLE_LAND_SCAFFOLD_v2.json')
    receipt=load_json(PKG/'evidence/carrand_land_scaffold_v2.json');checks={}
    checks['bounded_result']=receipt['passed'] and receipt['accounting']['active_processes']==0
    checks['pinned_input_identities']=r['inputs']==inputs and all(file_identity(p(k))['sha256']==v['sha256'] for k,v in inputs.items())
    checks['saved_artifact_identities']=all(file_identity(directory/name)==v for name,v in receipt['result']['artifacts'].items())
    selection=load_json(p('selection'));study=load_json(p('study'));middle=study['scenarios'][1]
    checks['author_middle_selection_exact']=selection['author_reply']=='lets take the middle family on elevation' and selection['approved'] and selection['scenario_index']==1 and middle['multiplier']==1.5 and all(selection['lakes'][name]['design_surface_m']==v['surface_m'] for name,v in middle['lakes'].items())
    checks['reviewed_study_preserved']=all(file_identity(ROOT/selection[k]['path'])['sha256']==selection[k]['sha256'] for k in ('plate','control'))
    saral=load_json(p('saral_approval'))
    checks['approved_saral_context']=saral['approved'] and all(file_identity(ROOT/saral[k]['path'])['sha256']==saral[k]['sha256'] for k in ('plate','control'))
    with np.load(directory/'CARRAND_MIDDLE_LAND_SCAFFOLD_v2.npz',allow_pickle=False) as a:
        coarse=a['coarse_plain_datum_m'];valid=a['coarse_valid'];idx=a['native_plain_ring_index'];values=a['native_plain_ring_datum_m'];codes=a['native_plain_ring_lake_code'];depth=a['native_plain_ring_shell'];sidx=a['native_shore_index'];smin=a['native_shore_minimum_m'];origin=a['native_origin_yx'];shape=a['native_shape']
    checks['v2_height_payload_identical_to_v1']=file_identity(directory/'CARRAND_MIDDLE_LAND_SCAFFOLD_v2.npz')==file_identity(PKG/'evidence/carrand_land_scaffold_v1.work/CARRAND_MIDDLE_LAND_SCAFFOLD_v1.npz')
    with np.load(p('mask'),allow_pickle=False) as a:mask=a['water_feature_id']
    with np.load(p('crop'),allow_pickle=False) as a:cls=a['cls'];land=a['land_final']
    z=survey.read_crop(p('terrain'),cfg['bbox_y0_y1_x0_x1'])
    y0,y1,x0,x1=cfg['bbox_y0_y1_x0_x1'];h,w=mask.shape
    raised=np.zeros(mask.shape,bool);a=np.load(p('raise_mask'),allow_pickle=False);raised[1150-y0:3424-y0,:]=a[:,x0-2088:x1-2088];del a
    removed=np.zeros(mask.shape,bool)
    with np.load(p('outlet_patch'),allow_pickle=False) as a:removed[1180-y0:2160-y0,3400-x0:4680-x0]=a['remove_artificial_barrier']
    dry=(land==1)&~np.isin(cls,(0,1,2,3))&(mask==0)&~removed;plain=dry&(cls==12)&raised
    checks['native_registration']=np.array_equal(origin,[y0,x0]) and np.array_equal(shape,[h,w])
    checks['finite_exclusive_native_controls']=len(idx)==len(values)==len(codes)==len(depth)==245799 and len(np.unique(idx))==len(idx) and np.isfinite(values).all() and idx.max()<h*w and len(np.unique(sidx))==len(sidx)==23525
    checks['plain_controls_only_in_authorized_dry_scope']=np.all(plain.ravel()[idx]) and not np.any(removed.ravel()[idx]) and np.all(mask.ravel()[idx]==0)
    checks['shore_controls_exclude_all_water_and_barrier']=np.all(dry.ravel()[sidx]&raised.ravel()[sidx]) and np.all(mask.ravel()[sidx]==0) and not np.any(removed.ravel()[sidx])
    q=cfg['coarse_step_native_cells']
    checks['coarse_support_and_floor']=np.array_equal(valid,raised[::q,::q]) and coarse.shape==valid.shape and np.isfinite(coarse).all() and np.all(coarse[valid]>=500) and np.all(values>=500)
    membership=True;clearance=True;means=True;formula=True;reported=True;shore_count=0;nonplain_count=0;total_area=0.
    world,frame=inv.geometry(load_json(p('geometry')));t=frame.transform
    for code,name in enumerate(('carrand','wuran','osul','saral'),1):
        rec=next(v for v in r['lakes'] if v['code']==code);L=selection['lakes'][name]['design_surface_m'];goal=L+35
        # Repeated dilation independently reconstructs the ring; saved shell labels
        # are checked against chessboard distances in just the local ring crop.
        body=mask==code;ring=ndi.binary_dilation(body,np.ones((3,3),bool),iterations=12)&plain
        expected_idx=np.flatnonzero(ring);sel=codes==code;actual_idx=idx[sel];val=values[sel].astype(float);dd=depth[sel]
        membership &= np.array_equal(actual_idx,expected_idx)
        cur=body.copy();shell_match=True
        for n in range(1,13):
            nxt=ndi.binary_dilation(cur,np.ones((3,3),bool));new=(nxt&~cur).ravel()[actual_idx]
            shell_match &= np.array_equal(new,dd==n);cur=nxt
        membership &= shell_match
        shore=ndi.binary_dilation(body,np.ones((3,3),bool))&dry;ei=np.flatnonzero(shore)
        shore_count+=len(ei);nonplain_count+=int((shore&(cls!=12)).sum())
        saved_s=sidx[np.isin(sidx,ei)];membership &= np.array_equal(np.sort(saved_s),ei)
        clearance &= np.all(val[dd==1]>=L+2-1e-4) and np.all(smin[np.isin(sidx,ei)]>=L+2-1e-4)
        means &= abs(val.mean()-goal)<.01 and rec['lake_surface_m']==L and abs(rec['fitted_plain_datum_mean_m']-val.mean())<1e-9
        raw=z.ravel()[actual_idx].astype(float);p10,p50,p90=np.percentile(raw,[10,50,90]);scale=max(p90-p10,1.)
        texture=np.tanh((raw-p50)/scale);margin=2+.5*(1+texture);basis=(dd.astype(float)-1)/11*(1+.25*texture)
        amplitude=(35-margin.mean())/basis.mean();reconstructed=(L+margin+amplitude*basis).astype(np.float32)
        formula &= np.array_equal(reconstructed,values[sel]) and len(np.unique(values[sel]))>1000 and np.all(np.diff([v['datum_mean_m'] for v in rec['layers']])>0)
        ry=actual_idx//w+y0;rx=actual_idx%w+x0;lat=np.radians(t[3]+t[4]*rx+t[5]*ry)
        factor=world.planet.radius_m**2*np.deg2rad(1.)**2*abs(t[1]*t[5]-t[2]*t[4])*np.sinc(t[4]/360)*np.sinc(t[5]/360)/1e6
        area=float(np.sum(factor*np.cos(lat),dtype=float));total_area+=area
        reported &= abs(area-rec['plain_control_area_km2'])<1e-5 and int((val<raw).sum())==rec['plain_target_below_F80_cells'] and abs(float(np.maximum(raw-val,0).max())-rec['largest_plain_rebase_down_m'])<1e-8
    checks['exact_rings_shells_and_shore_membership']=bool(membership) and shore_count==23525 and nonplain_count==92
    checks['each_selected_lake_plus_35_plain_mean']=bool(means)
    checks['minimum_2m_immediate_shore_control']=bool(clearance)
    checks['independent_formula_and_nonflat_control_variation']=bool(formula)
    checks['area_and_rebase_changes_reported']=bool(reported)
    checks['no_terrain_or_hydraulic_completion_claim']=not r['prior_terrain_arrays_modified'] and not r['approved_water_footprint_modified'] and not r['nonplain_terrain_replaced'] and not r['source_stage_integration_complete'] and not r['physical_shore_relief_complete'] and not r['solve_ready']
    checks['application_and_transition_limits_explicit']='cls==12' in r['native_application_predicate'] and 'water_feature_id==0' in r['native_application_predicate'] and 'not a seamless final terrain field' in r['regional_lattice_role']
    # Read-only post-check matters because this artifact is a replacement datum
    # proposal, never authority to edit the historical F80 terrain in place.
    checks['source_arrays_unchanged_after_check']=all(file_identity(p(k))['sha256']==inputs[k]['sha256'] for k in ('terrain','mask','crop','raise_mask','outlet_patch'))
    failed=[k for k,v in checks.items() if not v]
    write_new_json(report,{'passed':not failed,'checks':{k:bool(v) for k,v in checks.items()},'failed':failed,'plain_control_area_km2':total_area,
        'scope':'Native source-stage control consistency and preservation only. This does not prove an integrated terrain surface, shoreline drainage, feature relief, seamless joins, final receiving levels or hydrology.'})


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(survey.__file__),Path(inv.__file__))))
