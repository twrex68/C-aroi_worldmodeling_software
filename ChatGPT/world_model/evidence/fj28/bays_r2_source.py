"""Resolve the six fixed side-bay receivers on their original connected water graph using the current inland design."""
import argparse
from collections import Counter
import importlib.util
import os
from pathlib import Path
import tempfile
import traceback

import numpy as np
from scipy.sparse import diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import cg
from scipy.spatial import cKDTree

from build import HERE, MODEL, POLICY, save, ship
from binding import read_verified
from world_model.lp_named_lake_controls import LAKE_IDS
from world_model.lp_north_waterway import load_north, lake_approach
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY);store=Path(policy['destination'])
    base='restart/fjords/s13/network-production-v2.json'
    source=load_json(store/base)
    assert source['active_registry_sha256']==declared.record()['registry_sha256']
    oldref={'path':'ChatGPT/world_model/evidence/carrand_channel_levels_v2.work/CARRAND_CHANNEL_DESIGN_LEVELS_v2.json',
            'sha256':'9f58ae22e8d926d59e2c19dec6a91ddf267f311d01152bb4e2ef50a03f81271a'}
    old=load_json(read_verified(data,oldref))
    geographic=load_json(read_verified(data,old['inputs']['partition']))
    with np.load(read_verified(data,geographic['payload'])) as p:
        feature=p['feature_code'];origin=p['native_origin_yx'].astype(int)
    with np.load(read_verified(data,old['payload'])) as p:
        original_stage=p['control_surface_m'];kinds=p['control_kind']
    graph_ref={'path':'ChatGPT/model_update_review_20261009/tools/carrand_channel_graph_v1.py',
        'sha256':'23db4da022713bce0177cca9ec3923d89da09a767e3850733ee649b67ff18e45'}
    path=read_verified(data,graph_ref)
    spec=importlib.util.spec_from_file_location('carrand_native_water_graph',path)
    graph_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(graph_module)
    courses=load_north(data);model=courses[0].common_stage
    domain=feature>0
    distances,idx,yy,xx=graph_module.graph(domain,origin,courses[0].affine,courses[0].radius_m)
    points=np.column_stack((yy,xx))+origin
    stage=np.full(len(points),np.nan);role=np.zeros(len(points),np.uint8)
    # Signed named lake and complete Falls-head openings use their current associated boundary values.
    source_openings={entry['name']:entry['surface_m'] for entry in old['openings']}
    port_stages=dict(courses[0].stages)
    port_stages['falls_head']=next(c.stages_m[-1] for c in courses if c.name[-1]=='falls_head')
    for name,current in port_stages.items():
        kind=4 if name=='falls_head' else 3
        keep=(kinds[yy,xx]==kind)&np.isclose(original_stage[yy,xx],source_openings[name],atol=1e-9,rtol=0)
        assert keep.any()
        stage[keep]=current;role[keep]=kind
    # Use the portable full-fairway stage at native cell centers physically inside the retained
    # 8 km wide fairway strips. Distance to the finite guide segments is evaluated independently.
    runs=[*courses,*[lake_approach(c) for c in courses if c.name[0] in c.lakes]]
    plot_xy,_=model.plane.project(points[:,0],points[:,1])
    nearest=np.full(len(points),np.inf)
    candidates_tree=cKDTree(plot_xy)
    for run in runs:
        sampled,_=model.plane.project(*run.native_yx.T)
        for a,b in zip(sampled[:-1],sampled[1:]):
            vec=b-a
            if not np.dot(vec,vec):
                continue
            near=candidates_tree.query_ball_point((a+b)/2, np.linalg.norm(vec)/2+5000)
            if not len(near):
                continue
            take=np.asarray(near,dtype=int)
            t=((plot_xy[take]-a)@vec/np.dot(vec,vec)).clip(0,1)
            closest=a+t[:,None]*vec
            qlat,qlon=model.plane.native(closest[:,0],closest[:,1])
            # Both sets are native y,x. The published geometry defines its arc on the sphere.
            affine=courses[0].affine
            y,x=points[take].T
            ay=affine[3]+affine[4]*x+affine[5]*y
            by=affine[3]+affine[4]*qlon+affine[5]*qlat
            ax=affine[0]+affine[1]*x+affine[2]*y
            bx=affine[0]+affine[1]*qlon+affine[2]*qlat
            ay,by,ax,bx=map(np.deg2rad,(ay,by,ax,bx))
            q=np.sin((ay-by)/2)**2+np.cos(ay)*np.cos(by)*np.sin((ax-bx)/2)**2
            metres=2*courses[0].radius_m*np.arcsin(np.sqrt(np.clip(q,0,1)))
            nearest[take]=np.minimum(nearest[take],metres)
    inside=(nearest<=3950)&courses[0].source_wet[tuple((points-courses[0].origin).T)]
    fixed_guider={}
    for c in courses:
        for pt,z in zip(c.native_yx,c.stages_m):
            key=tuple(pt)
            assert key not in fixed_guider or abs(fixed_guider[key]-z)<1.e-8
            fixed_guider[key]=z
    guide=np.array(list(fixed_guider));grid_idx=idx[tuple((guide-origin).T)]
    assert np.all(grid_idx>=0)
    gval=np.array(list(fixed_guider.values()))
    # The historical boundary spans entire native cells. Inside a retained physical fairway
    # the present geographic stage takes precedence over that older, broader candidate footprint.
    evaluated=model.evaluate(*points[inside].T)
    old_pins=stage[inside].copy()
    pin=np.isfinite(old_pins)
    overlap=float(np.max(np.abs(old_pins[pin]-evaluated[pin]),initial=0))
    stage[inside]=evaluated
    role[inside]=5
    guide_prior=stage[grid_idx]
    finite=np.isfinite(guide_prior)
    guide_overlap=float(np.max(np.abs(guide_prior[finite]-gval[finite]),initial=0))
    # The active fairway field is shared by longitudinal and transverse samples, including its
    # shore blend. Keep its checked centerline stages exact at the individually sourced native guides.
    current_guide=model.evaluate(*guide.T)
    fairway_guide_residual=float(np.max(np.abs(current_guide-gval)))
    assert fairway_guide_residual<1.e-6,('current fairway and active signed guide disagree',fairway_guide_residual)
    stage[grid_idx]=gval;role[grid_idx]=2
    pools=[]
    for row in geographic['features']:
        if row['kind']!='lake basin':
            continue
        mask=feature[yy,xx]==row['code']
        distinct=np.unique(gval[feature[tuple((guide-origin).T)]==row['code']])
        assert len(distinct)>0
        pool_span=float(np.ptp(distinct))
        already=mask&np.isfinite(stage)
        combined_span=float(np.ptp(stage[already]))
        # The archived transversal basin polygon is a candidate. Pin the part of its cross section
        # where it agrees with the current longitudinal pool, without overwriting any fixed fairway.
        applied=pool_span<=1.e-7
        if applied:
            free=mask&~np.isfinite(stage)
            stage[free]=distinct[0];role[free]=1
        pools.append(dict(id=row['id'],longitudinal_stage_range_m=[float(distinct.min()),float(distinct.max())],
            full_candidate_pool_pinned_where_free=bool(applied),spread_in_already_fixed_cells_m=combined_span))
    fixed=np.isfinite(stage);free=~fixed
    _,components=connected_components(distances,directed=False)
    assert set(components[fixed])==set(components)
    graph=distances.copy();graph.data=1/graph.data**2
    lap=diags(np.ravel(graph.sum(axis=1)))-graph
    A=lap[free][:,free].tocsr()
    rhs=-(lap[free][:,fixed]@stage[fixed])
    result,code=cg(A,rhs,x0=np.repeat(stage[fixed].mean(),free.sum()),rtol=1.e-11,atol=1.e-8,maxiter=4000,M=diags(1/A.diagonal()))
    assert code==0
    original_pins=stage[fixed].copy();stage[free]=result
    residual=float(np.max(abs(A@result-rhs)))
    assert residual<1.e-5 and stage.min()>=original_pins.min()-1.e-6 and stage.max()<=original_pins.max()+1.e-6
    assert np.array_equal(stage[fixed],original_pins) and np.array_equal(stage[grid_idx],gval)
    prior_roots=load_json(store/source['lake_directed_root_details'])
    pending={r['id']:r for r in prior_roots if r['datum_m'] is None}
    assert len(pending)==6
    with np.load(store/source['receiving_datum']) as p:
        fields={k:p[k] for k in p.files}
    changed=np.zeros(len(fields['root_index']),bool)
    bays=[]
    for rec in old['receivers']:
        item=pending[rec['id']]
        np.testing.assert_allclose(item['native_yx'],rec['mouth_native_yx'],atol=1.e-7,rtol=0)
        y,x=np.asarray(rec['support_cell_yx'])-origin
        ic=idx[y,x]
        assert ic>=0 and feature[y,x]==rec['candidate_feature_code'] and not fixed[ic]
        val=float(stage[ic]);family=fields['root_index']==item['index']
        assert np.isnan(fields['receiving_stage_m'][family]).all() and fields['lake_directed_family'][family].all()
        fields['receiving_stage_m'][family]=val
        fields['construction_mouth_or_junction_floor_m'][family]=val-fields['source_depth_below_receiving_m'][family]
        changed|=family
        item.update(datum_m=val,stage_owner='native_connected_side_bay',support_cell_yx=rec['support_cell_yx'],
            reach='R4' if item['id']=='LP_trunk_775' else 'R2',
            resolved_absolute_floor_m=val-float(fields['source_depth_below_receiving_m'][item['index']]))
        bays.append(dict(id=item['id'],reach=item['reach'],native_support_yx=rec['support_cell_yx'],current_datum_m=val,
            current_control_floor_m=item['resolved_absolute_floor_m'],family_features=int(family.sum())))
    assert changed.sum()==867 and np.all(np.isfinite(fields['receiving_stage_m'][fields['lake_directed_family']]))
    current='restart/fjords/s13/network-production-v3.json'
    datum='drainage/fjords/s13/current-receiving-datum-v3.npz'
    bays_ref='drainage/fjords/s13/side-bay-local-stages.npz'
    roots_ref='drainage/fjords/s13/lake-directed-roots-v3.json'
    desc=dict(source)
    desc.update(schema='lp-fjord-network-active-v3',previous_production_index=base,receiving_datum=datum,
        lake_directed_root_details=roots_ref,side_bay_restart=bays_ref,side_bays=bays,side_bay_pools=pools,
        finite_stage_in_lake_marked_families=int(fields['lake_directed_family'].sum()),
        lake_roots_by_stage={'osul':28,'connected_side_bay':6},
        missing_receiver_stages=int(np.isnan(fields['receiving_stage_m']).sum()),
        roots_by_stage={**source['roots_by_stage'],'needs_reach_or_stage':0,'connected_side_bay':6},
        side_bay_method='Original wetted R2/R4 bay support cells and blocked dry corners on the connected inland native graph. Inverse-squared spherical edge interpolation from current route stages, measured fairway interiors, fixed lake mouths and the head of the falls. No source absolute stage enters this solve.',
        source_bay_domain=oldref,source_graph=graph_ref,domain_cells=len(stage),fixed_cells=int(fixed.sum()),
        current_stage_guide_rows=len(grid_idx),graph_residual_max=residual,guide_opening_overlap_m=guide_overlap,
        historical_opening_vs_current_fairway_max_m=overlap,published_fairway_vs_current_guide_max_m=fairway_guide_residual,
        scope_bay_surface='Native control surface only. Current geographic fairways and exact signed named water take precedence over the older candidate native openings where their representations overlap.')
    with tempfile.TemporaryDirectory(dir=args.work) as t:
        f=Path(t);s=f/'bay.npz';w=f/'datum.npz';r=f/'roots.json';m=f/'v3.json'
        np.savez_compressed(s,native_origin_yx=origin,domain_yx=np.column_stack((yy,xx)).astype(np.uint16),
            current_surface_m=stage,fixed_kind=role,feature_code=feature[yy,xx])
        np.savez_compressed(w,**fields);save(r,prior_roots)
        desc['active_files']={key:file_identity(path) for key,path in ((datum,w),(roots_ref,r),(bays_ref,s))}
        desc['active_files'][desc['directed_parent_stations']]=file_identity(store/desc['directed_parent_stations'])
        save(m,desc)
        receipt=ship('lp-fjord-network-production-v3',{current:m,datum:w,roots_ref:r,bays_ref:s},
            dict(lake_marked_family_members=int(fields['lake_directed_family'].sum()),current_index=current),policy,args.work)
    assert load_json(store/current)==desc
    with np.load(store/bays_ref) as p,np.load(store/datum) as q,np.load(store/source['receiving_datum']) as prior:
        assert np.array_equal(p['current_surface_m'][grid_idx],gval)
        for key in fields:
            np.testing.assert_equal(q[key][~changed],prior[key][~changed])
        np.testing.assert_equal(q['construction_mouth_or_junction_floor_m'],q['receiving_stage_m']-q['source_depth_below_receiving_m'])
        for b in bays:
            point=idx[tuple(np.asarray(b['native_support_yx'])-origin)]
            assert p['current_surface_m'][point]==b['current_datum_m']
    save(args.out/'BAYS.json',dict(**desc,status='PASS',release=receipt['release'],sha256=receipt['release_sha256']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
