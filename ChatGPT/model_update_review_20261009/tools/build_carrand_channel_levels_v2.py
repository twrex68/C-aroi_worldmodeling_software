"""Continuous design water levels on actual connected water; not hydraulics.

Flat basins, full named-lake mouths and the complete Falls-head opening are
Dirichlet design controls. Intermediate guide levels extend harmonically into
their local connected bays rather than copying a distant centreline sample.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import diags
from scipy.sparse.linalg import cg
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import inventory_carrand_v4 as inv
import build_carrand_families_v1 as families
import carrand_channel_graph_v1 as water_graph

PROFILE=PKG/'profiles/carrand_channel_levels_v2.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed '+k)
    partition=load_json(paths['partition']);part=families.payload(partition);features=part['feature_code'];domain=features>0;origin=part['native_origin_yx'];oy,ox=origin
    study=load_json(paths['study']);design=load_json(paths['design']);selection=load_json(paths['selection']);context=load_json(paths['context'])
    if not load_json(paths['approval'])['approved']:raise ValueError('Basin design lacks approval')
    with np.load(paths['source_view'],allow_pickle=False) as a:water=a['water_feature_id']
    with np.load(paths['outlet_patch'],allow_pickle=False) as a:wet=a['wet_after']
    world,frame=inv.geometry(load_json(paths['geometry']));metric,index,yy,xx=water_graph.graph(domain,origin,frame.transform,world.planet.radius_m)
    controls=np.full(domain.shape,np.nan);control_kind=np.zeros(domain.shape,np.uint8)
    def pin(mask,values,kind):
        val=np.broadcast_to(values,mask.shape);overlap=mask&np.isfinite(controls)
        if np.max(np.abs(controls[overlap]-val[overlap]),initial=0)>1e-6:raise ValueError('Conflicting design water controls '+str(kind))
        controls[mask]=val[mask];control_kind[mask]=kind
    for row in partition['features']:
        if row['kind']=='lake basin':pin(features==row['code'],row['design_surface_m'],1)
    openings=[];mouth_masks={};guide_adjustments=[]
    for code,name in [(1,'carrand'),(2,'wuran'),(3,'osul')]:
        body=water==code
        if code==1:
            for pocket in study['lake_side_pockets']:
                for y,x in pocket['native_cells_yx']:body[y-oy,x-ox]=True
        mouth=ndi.binary_dilation(body,np.ones((3,3),bool))&domain
        mouth_masks[name]=mouth
        level=selection['lakes'][name]['design_surface_m'];pin(mouth,level,3)
        openings.append(dict(name=name,cells=int(mouth.sum()),surface_m=level))
    outside,n=ndi.label(wet&~domain,np.ones((3,3),bool))
    sea_component=next(r['component'] for r in context['water_openings'] if set(r['water_codes'])=={'0'})
    head=ndi.binary_dilation(outside==sea_component,np.ones((3,3),bool))&domain
    pin(head,400.,4);openings.append(dict(name='falls_head',cells=int(head.sum()),surface_m=400.,scope='Nominal design head; full downstream Falls profile and local estuarine tailwater remain separate.'))
    for edge in study['reaches']:
        p=np.array(edge['course_native_yx']);v0=np.array(design['proposed_guide_m'] if edge['source']=='carrand' else edge['scenario_profiles_m'][1]);v=v0.copy()
        y=p[:,0]-oy;x=p[:,1]-ox
        distance=np.zeros(len(p))
        for i in range(1,len(p)):distance[i]=distance[i-1]+metric[index[y[i-1],x[i-1]],index[y[i],x[i]]]
        if not np.all(np.diff(distance)>0):raise ValueError('Guide is not a strictly connected water path')
        if edge['source'] in mouth_masks:
            last=int(np.flatnonzero(mouth_masks[edge['source']][y,x])[-1])
            anchor=int(np.flatnonzero(features[y,x]==11)[0]) if edge['source']=='carrand' else len(p)-1
            if last>=anchor:raise ValueError('Lake opening consumes the first connecting reach')
            q=distance[:anchor+1];mapped=np.clip((q-distance[last])/(distance[anchor]-distance[last]),0,1)*distance[anchor]
            v[:anchor+1]=np.interp(mapped,distance,v0)
            guide_adjustments.append(dict(source=edge['source'],reason='Start the descent beyond the full lake mouth; retain downstream basin or junction target.',last_mouth_sample=last,anchor_sample=anchor,changed_samples=int(np.count_nonzero(v!=v0)),max_change_m=float(np.max(abs(v-v0)))))
        if np.any(head[y,x]):
            first=int(np.flatnonzero(head[y,x])[0])
            if first==0:raise ValueError('Falls opening consumes a whole guide')
            mapped=np.minimum(distance/distance[first],1)*distance[-1]
            v=np.interp(mapped,distance,v0)
            guide_adjustments.append(dict(source=edge['source'],reason='Complete the approach descent at the full Falls-head opening.',first_head_sample=first,changed_samples=int(np.count_nonzero(v!=v0)),max_change_m=float(np.max(abs(v-v0)))))
        overlap=np.isfinite(controls[y,x])
        if np.max(np.abs(controls[y[overlap],x[overlap]]-v[overlap]),initial=0)>1e-6:raise ValueError('Adjusted guide conflicts with fixed basin or opening')
        controls[y[~overlap],x[~overlap]]=v[~overlap];control_kind[y[~overlap],x[~overlap]]=2
        if np.max(np.diff(v),initial=0)>1e-8:raise ValueError('Guide ascends downstream')
    fixed=np.isfinite(controls[domain]);levels=controls[domain].copy();unknown=~fixed
    weights=metric.copy();weights.data=1/weights.data**2
    total=np.asarray(weights.sum(axis=1)).ravel();lap=diags(total)-weights
    matrix=lap[unknown][:,unknown].tocsr();rhs=-(lap[unknown][:,fixed]@levels[fixed])
    history=[]
    result,info=cg(matrix,rhs,x0=np.full(int(unknown.sum()),levels[fixed].mean()),rtol=1e-10,atol=1e-7,maxiter=2000,
                   M=diags(1/matrix.diagonal()),callback=lambda x:history.append(1))
    if info:raise ValueError('Bounded design interpolation did not converge: '+str(info))
    levels[unknown]=result;residual=np.max(np.abs(matrix@result-rhs));rel=float(np.linalg.norm(matrix@result-rhs)/max(np.linalg.norm(rhs),1e-30))
    surface=np.full(domain.shape,np.nan);surface[domain]=levels
    # A real dry bank's minimum uses its adjacent local water, never a virtual
    # boundary between two wet features. NaNs are excluded before max filtering.
    top=ndi.maximum_filter(np.where(domain,surface,-np.inf),size=3,mode='constant',cval=-np.inf)
    shore=ndi.binary_dilation(domain,np.ones((3,3),bool))&~wet;floor=np.full(domain.shape,-np.inf,np.float32);floor[shore]=(top[shore]+2).astype(np.float32)
    checks=[]
    def check(name,value):checks.append(dict(check=name,passed=bool(value)))
    check('converged_interpolation',info==0 and residual<1e-4 and rel<1e-8)
    check('all_fixed_design_levels_exact',np.array_equal(levels[fixed],controls[domain][fixed]))
    check('maximum_principle',levels.min()>=levels[fixed].min()-1e-5 and levels.max()<=levels[fixed].max()+1e-5)
    check('all_domain_water_finite',np.isfinite(levels).all())
    check('no_water_cell_is_a_dry_bank_constraint',not np.any(np.isfinite(floor)&wet))
    for row in partition['features']:
        if row['kind']=='lake basin':check(row['id']+'_flat',np.all(surface[features==row['code']]==row['design_surface_m']))
    receivers=[]
    for mouth in study['receiving_roots']:
        y,x=mouth['support_cell_yx'];level=float(surface[y-oy,x-ox]);depth=mouth['depth_below_receiving_m']
        receivers.append(dict(id=mouth['id'],mouth_native_yx=mouth['mouth_native_yx'],support_cell_yx=mouth['support_cell_yx'],
                              candidate_feature_code=int(features[y-oy,x-ox]),design_local_surface_m=level,depth_below_receiving_m=depth,design_mouth_bed_m=level-depth,
                              status='Local design datum, interpolated over connected water; not hydraulically validated or an adopted glacial mouth. Relative authored depth unchanged.'))
        check(mouth['id']+'_local_finite_datum',np.isfinite(level))
    payload=report.with_name('CARRAND_CHANNEL_DESIGN_LEVELS_v2.npz')
    with payload.open('xb') as f:np.savez_compressed(f,water_surface_m=surface,control_surface_m=controls,control_kind=control_kind,dry_bank_minimum_m=floor,native_origin_yx=origin)
    dest=report.with_name('CARRAND_CHANNEL_DESIGN_LEVELS_v2.json')
    write_new_json(dest,dict(schema='carrand-channel-design-levels-v2',inputs=cfg['inputs'],checks=checks,openings=openings,guide_adjustments=guide_adjustments,receivers=receivers,
        interpolation=dict(kind='Dirichlet weighted graph harmonic design interpolation',conductance='inverse squared spherical edge length',iterations=len(history),fixed_cells=int(fixed.sum()),unknown_cells=int(unknown.sum()),max_equation_residual=residual,relative_equation_residual=rel),
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        scope='Continuous candidate design water surface from accepted profile direction, bank-reaching basin candidates and full openings. No inferred currents, discharge, physical hydraulic solve or terrain adoption.',
        physical_partition_approved=False,physical_water_surface_approved=False,terrain_adopted=False))
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(families.__file__),Path(water_graph.__file__))))
