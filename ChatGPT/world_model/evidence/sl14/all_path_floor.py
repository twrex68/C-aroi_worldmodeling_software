"""Test which lower bounds are necessary over every allowed drainage path."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from world_model.drainage_contracts import _interval_flood
    from world_model.district_descriptors_v5 import generated_metric_summary
    import l3_plains_stage_v147 as producer
    from cearoi_metric_v1 import RADIUS_KM
    S=D/'diagnose_r1/out';source=read(S/'REPORT.json')
    assert sha(S/'ARRAYS.npz')==source['arrays_sha256']
    with np.load(S/'ARRAYS.npz',allow_pickle=False) as f:data={k:f[k] for k in f.files}
    C=D.parent/'cg14/probe_r3/out';B=D.parent/'bf14/baseline_r1/out';cfg=read(B/'CONFIG.json')
    with np.load(C/'FIELDS.npz',allow_pickle=False) as f:old={k:f[k] for k in f.files}
    base=old['baseline_m'];ports=old['outlets'];fixed=old['authored_fixed']|old['context_fixed'];mask=old['measurement_mask']
    h,w=shape=base.shape;n=base.size;frame=cfg['frame'];y,x=np.indices(shape)
    _,geom=producer.district_latlon_geometry(frame,shape);vectors=tuple(np.asarray(geom[k],float).ravel() for k in ('gyy','gxy','gyx','gxx'))
    results={};arrays={}
    for prefix,origin in [('init',base),('cut',old['initial_m'])]:
        rows={}
        for box in ('physical','error'):
            lo=data[prefix+'_'+box+'_lower'];hi=data[prefix+'_'+box+'_upper']
            levels,r,order,drops=_interval_flood(origin.ravel(),lo.ravel(),hi.ravel(),ports.ravel(),vectors,h,w,cfg['construction']['minimum_grade'])
            assert len(order)==n and np.isfinite(levels).all() and np.all(levels>=lo.ravel()) and np.all(levels<=hi.ravel())
            ids=np.flatnonzero(r>=0);parent=r[ids]
            assert np.array_equal(levels[fixed.ravel()],origin[fixed]) and np.array_equal(r<0,ports.ravel())
            assert np.all(levels[ids].astype(float)-levels[parent]>=drops[ids])
            reached=ports.ravel().copy()
            for node in np.argsort(levels):
                if r[node]>=0:reached[node]=reached[r[node]]
            assert reached.all()
            # Independent Bellman certificate over ALL directed neighbor edges.
            # No feasible path can undercut levels: levels[c] <= each admissible
            # rounded extension from levels[p]. The saved witness attains it.
            best=np.full(shape,np.inf,np.float32);best[ports]=lo[ports]
            checked=0
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if dy==dx==0:continue
                    child=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)))
                    parent_slice=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
                    gy,gxy,gyx,gx=[v.reshape(shape)[child] for v in vectors]
                    length=np.sqrt((dy*gy+dx*gyx)**2+(dy*gxy+dx*gx)**2)*1000.
                    fall=origin[child].astype(float)-origin[parent_slice];drop=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
                    parent_level=levels.reshape(shape)[parent_slice]
                    proposal=(parent_level.astype(float)+drop).astype(np.float32)
                    bad=(proposal.astype(float)-parent_level<drop)|(proposal<=parent_level)
                    proposal[bad]=np.nextafter(proposal[bad],np.float32(np.inf))
                    assert np.all(proposal.astype(float)-parent_level>=drop)
                    proposal=np.maximum(proposal,lo[child]);valid=(proposal<=hi[child])&~ports[child]
                    assert np.all(levels.reshape(shape)[child][valid]<=proposal[valid])
                    best[child]=np.where(valid,np.minimum(best[child],proposal),best[child]);checked+=int(valid.sum())
            assert np.array_equal(best.ravel(),levels)
            target=data[prefix+'_target'];clipped=np.clip(target,levels.reshape(shape),hi)
            chosen_lo=data[prefix+'_selected_lower'];assert np.all(chosen_lo>=levels.reshape(shape))
            low_core=mask&(target<levels.reshape(shape));extra=mask&(target>=levels.reshape(shape))&(target<chosen_lo)
            rows[box]=dict(complete_cells=n,independent_admissible_neighbor_checks=checked,
                request_below_all_path_floor_core=int(low_core.sum()),request_below_global_lowest_outlet_core=int(np.sum(mask&(target<float(origin[ports].min())))),
                additionally_lower_clipped_by_selected_tree_core=int(extra.sum()),
                selected_floor_excess_over_all_path_quantiles_m=np.quantile((chosen_lo-levels.reshape(shape))[mask],[0,.5,.9,.99,1]).tolist(),
                pointwise_floor_clipped_measurements=generated_metric_summary(clipped,mask,frame),
                floor_measurements=generated_metric_summary(levels.reshape(shape),mask,frame),
                is_new_terrain_candidate=False)
            arrays.update({prefix+'_'+box+'_'+k:v for k,v in dict(floor=levels.reshape(shape),receiver=r.reshape(shape),drop=drops.reshape(shape),diagnostic_clip=clipped).items()})
        results[prefix]=rows
    # Verify the observed dissection formula independently from saved nearest
    # indices. Spherical distances are checked at every cell; nearest-source
    # optimality relies on the established, separately tested nearest kernel.
    lat=np.deg2rad(frame['lat_n']-(y+.5)*frame['dlat_deg']);lon=np.deg2rad(frame['lon_w']+(x+.5)*frame['dlon_deg'])
    cut_checks=[]
    for k in (1,2):
        get=lambda key:data[f'pass{k}_'+key]
        iy,ix=get('nearest_y'),get('nearest_x');assert np.all(get('channel')[iy,ix])
        hav=np.sin((lat-lat[iy,ix])/2)**2+np.cos(lat)*np.cos(lat[iy,ix])*np.sin((lon-lon[iy,ix])/2)**2
        distance=2*float(RADIUS_KM)*1000*np.arcsin(np.sqrt(np.clip(hav,0,1)))
        np.testing.assert_allclose(distance,get('distance'),rtol=1e-10,atol=1e-7)
        threshold=1. if k==1 else .1;fraction=.4 if k==1 else .15
        depth=cfg['targets']['relief_1km_mw_m']*fraction*data['taper'];relative=get('network_area')/threshold
        nominal=depth*np.minimum(relative**.35,1.)
        assert np.array_equal(depth,get('depth')) and np.array_equal(nominal,get('nominal'))
        spacing=float(min(np.min(np.hypot(geom['gyy'],geom['gxy'])),np.min(np.hypot(geom['gyx'],geom['gxx']))))*1000.
        widths=np.maximum(spacing,np.maximum(spacing,depth/np.tan(np.deg2rad(cfg['targets']['slope_p50_deg'])))*np.clip(relative,1,64)**.25)
        assert np.array_equal(widths,get('width'))
        t=np.clip(get('distance')/np.maximum(widths[iy,ix],1e-6),0,1)
        cut=np.where(get('distance')<=widths[iy,ix],nominal[iy,ix]*(1-t)**1.6,0.);cut[fixed]=0.
        assert np.array_equal(cut,get('raw_cut'))
        cut_checks.append(dict(pass_id=k,all_cells=n,all_nominal_depth_width_cut_values_match=True,
            maximum_distance_difference_m=float(np.max(abs(distance-get('distance')))),nearest_optimality_retested=False))
    np.savez_compressed(a.out/'FLOORS.npz',**arrays)
    for rel,digest in source['code'].items():assert sha(a.root/rel)==digest,rel
    save(a.out/'REPORT.json',dict(passed=True,source_report_sha256=sha(S/'REPORT.json'),source_arrays_sha256=sha(S/'ARRAYS.npz'),
        floors_sha256=sha(a.out/'FLOORS.npz'),all_path_lower_bounds=results,dissection_formula_checks=cut_checks,
        scientific_acceptance=False,production_code_changed=False,terrain_attempt=False,
        limits=['The necessary floor and pointwise clipped fields are diagnostics, not newly admitted terrain.',
                'Necessary lower bounds prove incompatibility of some requested heights, not impossibility of morphology ranges with a different request.']))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
