"""Separate water and submerged-bed design across approved Carrand fall fronts.

The harmonic coordinate is only a layout coordinate. This producer defines an
illustrative geometric bed, not a discharge, free-surface or sediment solution.
Existing northern design cells are immutable Dirichlet data in the overlap.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import diags
from scipy.sparse.linalg import cg
from scipy.sparse.csgraph import dijkstra
import inventory_carrand_v4 as inv
import carrand_channel_graph_v1 as graphlib
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_beds_v1.json'

def checked_payload(record,keys):
    p=ROOT/record['payload']['path']
    if file_identity(p)['sha256']!=record['payload']['sha256']:raise ValueError('Payload identity')
    with np.load(p,allow_pickle=False) as a:return {k:a[k] for k in keys}

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    approval=load_json(paths['approval']);front=load_json(paths['fronts'])
    if not approval['physical_width_approved'] or approval['front_control']!=cfg['inputs']['fronts']:raise ValueError('Missing exact front approval')
    keys=['wet','potential','incoming_port','outgoing_port','fine_origin_native_yx','fine_step_native_yx']+[r['id']+'_segments_native_yx' for r in front['fronts']]
    pack=checked_payload(front,keys);wet=pack['wet'];u=pack['potential'];cy,cx=pack['fine_origin_native_yx'];dy,dx=pack['fine_step_native_yx'];shape=wet.shape
    source=checked_payload(load_json(paths['levels']),['water_surface_m','native_origin_yx']);origin=source['native_origin_yx']
    ny=np.floor(cy+np.arange(shape[0])*dy+.5).astype(int)-origin[0];nx=np.floor(cx+np.arange(shape[1])*dx+.5).astype(int)-origin[1]
    old_water=source['water_surface_m'][ny[:,None],nx[None,:]].copy();del source
    source=checked_payload(load_json(paths['beds']),['middle_depth_m']);old_depth=source['middle_depth_m'][ny[:,None],nx[None,:]].copy();del source
    known=wet&np.isfinite(old_water)
    if not np.array_equal(known,wet&np.isfinite(old_depth)):raise ValueError('Northern water/bed domain differs')
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    fine_t=(t[0]+t[1]*cx+t[2]*cy,t[1]*dx,t[2]*dy,t[3]+t[4]*cx+t[5]*cy,t[4]*dx,t[5]*dy)
    metric,index,yy,xx=graphlib.graph(wet,[0,0],fine_t,world.planet.radius_m)
    # Only genuine dry shore seeds clearance. Open crop edges are not banks.
    dry=~wet;bank=wet&ndi.binary_dilation(dry,np.ones((3,3),bool))
    clearance=dijkstra(metric,directed=False,indices=index[bank],min_only=True)
    if not np.isfinite(clearance).all():raise ValueError('Unreachable water')
    bank_factor=1-np.exp(-clearance/cfg['bank_depth_scale_km'])
    bank_factor_grid=np.full(shape,np.nan);bank_factor_grid[wet]=bank_factor
    levels=np.array([r['layout_scalar'] for r in front['fronts']]);stations=np.array([r['chainage_km'] for r in front['fronts']])
    # Continue the last course speed to the open estuary edge solely to obtain
    # a plotting/design coordinate. It is not distance along a real current.
    end=stations[-1]+(1-levels[-1])*(stations[-1]-stations[-2])/(levels[-1]-levels[-2])
    control_u=np.r_[0,levels,1];control_s=np.r_[0,stations,end]
    start=float(u[known].max()+cfg['approach_buffer_scalar'])
    if start>=levels[0]*.5:raise ValueError('Overlap consumes the Falls approach')
    start_s=float(np.interp(start,control_u,control_s))
    background_total=cfg['nominal_descent_m']*cfg['flowing_grade_fraction']
    actual_drops=np.array([r['nominal_drop_m'] for r in front['fronts']])*(1-cfg['flowing_grade_fraction'])
    def evaluate(q):
        s=np.interp(q,control_u,control_s)
        background=background_total*np.clip((s-start_s)/(end-start_s),0,1)
        water=cfg['nominal_descent_m']-background
        for level,drop in zip(levels,actual_drops):water-=drop*(q>=level)
        # Smooth approach to each shallow lip, then recovery through a plunge
        # pool. Each footprint is shorter than its adjacent station spacing.
        depth=np.full(q.shape,cfg['reach_axis_depth_m'],float)
        for i,(level,station,drop) in enumerate(zip(levels,stations,actual_drops)):
            x=s-station;approach=cfg['lip_approach_km'][i]
            f=np.clip(1+x/approach,0,1);f=f*f*(3-2*f)
            depth-=(cfg['reach_axis_depth_m']-cfg['lip_axis_depth_m'])*f*(x<0)
            recovery=np.clip(x/cfg['lip_recovery_km'][i],0,1);recovery=recovery*recovery*(3-2*recovery)
            depth-=(cfg['reach_axis_depth_m']-cfg['lip_axis_depth_m'])*(1-recovery)*(x>=0)
            width=cfg['pool_length_km'][i];phase=np.clip(x/width,0,1)
            depth+=cfg['pool_extra_fraction_of_drop']*drop*np.sin(np.pi*phase)**2*((x>0)&(x<width))
        return s,water,depth
    s,wbase,axis=evaluate(u[wet]);water=np.full(shape,np.nan);water[wet]=wbase
    depth=np.full(shape,np.nan);depth[wet]=cfg['bank_minimum_depth_m']+(axis-cfg['bank_minimum_depth_m'])*bank_factor
    # Preserve selected northern water AND depth exactly across every overlap
    # cell, then solve only the small approach join, ending before the first lip.
    join_end=levels[0]*cfg['join_end_fraction_of_first_front']
    if start>=join_end:raise ValueError('No join transition support')
    fixed=known|(wet&(u>=join_end));weights=metric.copy();weights.data=1/weights.data**2
    lap=diags(np.asarray(weights.sum(axis=1)).ravel())-weights;fixed_v=fixed[wet];unknown=~fixed_v
    matrix=lap[unknown][:,unknown].tocsr();coupling=lap[unknown][:,fixed_v];pre=diags(1/matrix.diagonal());join_stats=[]
    for name,field,old in [('water',water,old_water),('depth',depth,old_depth)]:
        field[known]=old[known];values=field[wet];rhs=-(coupling@values[fixed_v]);iterations=[]
        answer,info=cg(matrix,rhs,x0=values[unknown],rtol=1e-11,atol=1e-9,maxiter=1800,M=pre,callback=lambda _:iterations.append(1))
        if info:raise ValueError('Approach '+name+' join did not converge')
        values[unknown]=answer;field[wet]=values;join_stats.append(dict(field=name,iterations=len(iterations),maximum_residual=float(np.max(abs(matrix@answer-rhs)))))
    bed=water-depth
    # Background water and bed retain separate values. Shore constraints only
    # address existing dry cells; fronts never become land-divider masks.
    top=ndi.maximum_filter(np.where(wet,water,-np.inf),size=3,mode='constant',cval=-np.inf)
    dry_floor=np.full(shape,-np.inf);shore=dry&ndi.binary_dilation(wet,np.ones((3,3),bool));dry_floor[shore]=top[shore]+2
    rows=[]
    for i,(r,drop) in enumerate(zip(front['fronts'],actual_drops)):
        level=r['layout_scalar'];station=r['chainage_km'];top=float(evaluate(np.array([np.nextafter(level,-np.inf)]))[1][0]);tail=top-float(drop)
        rows.append(dict(id=r['id'],native_yx=r['native_yx'],chainage_km=station,layout_scalar=level,approved_front_length_km=r['total_wet_front_length_km'],crest_water_m=top,landing_water_m=tail,fall_drop_m=float(drop),nominal_previous_drop_m=r['nominal_drop_m'],lip_axis_depth_m=cfg['lip_axis_depth_m'],pool_length_km=cfg['pool_length_km'][i],pool_extra_axis_depth_m=cfg['pool_extra_fraction_of_drop']*float(drop)))
    # Analytic profile contains two values at every vertical front, independent
    # of raster-cell resolution; downstream is the equal-coordinate side.
    q=np.unique(np.r_[np.linspace(0,1,8001),levels,np.nextafter(levels,-np.inf)])
    chain,pwater,paxis=evaluate(q)
    arrays=dict(pack,water_surface_m=water,bed_elevation_m=bed,depth_m=depth,known_northern_overlap=known,dry_bank_minimum_m=dry_floor,bank_clearance_km=np.where(wet,np.nan,0.))
    arrays['bank_clearance_km'][wet]=clearance
    arrays.update(profile_scalar=q,profile_design_chainage_km=chain,profile_water_surface_m=pwater,profile_axis_depth_m=paxis,profile_axis_bed_m=pwater-paxis)
    checks=dict(approved_front_geometry_retained=all(np.array_equal(arrays[k],pack[k],equal_nan=True) for k in keys),overlap_water_bit_exact=np.array_equal(water[known],old_water[known]),overlap_depth_bit_exact=np.array_equal(depth[known],old_depth[known]),all_wet_cells_open=np.all(depth[wet]>0),separate_bed_below_surface=np.all(bed[wet]<water[wet]),no_dry_bed_fabricated=np.isnan(bed[dry]).all(),all_fields_finite=np.isfinite(water[wet]).all() and np.isfinite(bed[wet]).all(),nominal_descent_budget_exact=abs(actual_drops.sum()+background_total-cfg['nominal_descent_m'])<1e-10,axis_water_nonascending=np.all(np.diff(pwater)<=1e-10),mean_sea_outlet_zero=np.max(abs(water[pack['outgoing_port']]))<1e-10,shore_constraints_exclude_water=not np.isfinite(dry_floor[wet]).any(),plunge_pools_disjoint=all(stations[i]+cfg['pool_length_km'][i]<stations[i+1]-cfg['lip_approach_km'][i+1] for i in range(4)),approach_joins_converged=all(r['maximum_residual']<1e-6 for r in join_stats))
    payload=report.with_name('CARRAND_FALLS_BED_DESIGN_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,**arrays)
    dest=report.with_name('CARRAND_FALLS_BED_DESIGN_v1.json')
    write_new_json(dest,dict(schema='carrand-falls-bed-design-v1',inputs=cfg['inputs'],design_parameters={k:v for k,v in cfg.items() if k!='inputs'},fronts=rows,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),checks={k:bool(v) for k,v in checks.items()},overlap_fine_cells=int(known.sum()),join=join_stats,nominal_falls_descent_m=float(actual_drops.sum()),flowing_reaches_descent_m=background_total,layout_coordinate_end_km=end,layout_coordinate_scope='Course-calibrated scalar stationing, not current-path distance away from the approved guide.',depth_range_m=[float(depth[wet].min()),float(depth[wet].max())],bed_range_m=[float(bed[wet].min()),float(bed[wet].max())],widths_and_fronts_approved=True,physical_bed_design_approved=False,terrain_adopted=False,hydraulics_solved=False,scope='Illustrative Falls bed and mean-sea design surface only. Exact approved geometry and selected northern overlap retained. Heights assign 98 percent of the nominal 400 m descent to five steep faces and 2 percent to flowing reaches. Pool dimensions and lip depths are proposed design assumptions. Raster and analytic sections are separate; no discharge, tidal tailwater, salinity, 100 m valley-wall resolution or finished-land adoption claimed.'))
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),depth_range_m=[float(depth[wet].min()),float(depth[wet].max())],fronts=rows))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(graphlib.__file__))))
