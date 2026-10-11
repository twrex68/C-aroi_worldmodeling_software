"""Candidate basin/reach ownership using travel within the existing wet channel.

No raster bank moves. Boundaries between adjacent water features are modelling
cross-sections, never dry barriers. Exact currents are not inferred from them.
"""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import inventory_carrand_v4 as inv
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json

PROFILE=PKG/'profiles/carrand_basin_partition_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed '+k)
    approval=load_json(paths['approval']);design=load_json(paths['design']);study=load_json(paths['study'])
    if not approval['approved'] or approval['review']['sha256']!=cfg['inputs']['design']['sha256']:raise ValueError('Basin approval')
    data=families.payload(study);domain=data['domain'];oy,ox=data['native_origin_yx'];h,w=domain.shape
    with np.load(paths['outlet_patch'],allow_pickle=False) as a:wet=a['wet_after'];removed=a['remove_artificial_barrier']
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    yy,xx=np.nonzero(domain);ny=yy+oy;nx=xx+ox;n=len(yy)
    index=np.full(domain.shape,-1,np.int32);index[domain]=np.arange(n,dtype=np.int32)
    lat=np.radians(t[3]+t[4]*nx+t[5]*ny);lon=np.radians(t[0]+t[1]*nx+t[2]*ny)
    rows=[];cols=[];weights=[]
    for sy,sx in ((0,1),(1,-1),(1,0),(1,1)):
        qy=yy+sy;qx=xx+sx;ok=(qy>=0)&(qy<h)&(qx>=0)&(qx<w);src=np.flatnonzero(ok);qy=qy[ok];qx=qx[ok];ok=domain[qy,qx]
        if sy and sx:ok&=domain[yy[src],qx]&domain[qy,xx[src]]
        src=src[ok];dst=index[qy[ok],qx[ok]]
        a=np.sin((lat[dst]-lat[src])/2)**2+np.cos(lat[src])*np.cos(lat[dst])*np.sin((lon[dst]-lon[src])/2)**2
        distance=2*world.planet.radius_m*np.arcsin(np.sqrt(np.clip(a,0,1)))/1000
        rows.extend((src,dst));cols.extend((dst,src));weights.extend((distance,distance))
    graph=coo_matrix((np.concatenate(weights),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr();del rows,cols,weights
    code=np.zeros(n,np.uint16);station=np.full(n,np.nan);guide_height=np.full(n,np.nan)
    definitions={11:('cearoi.lake.carrand.C1','lake basin'),12:('cearoi.lake.carrand.C2','lake basin'),13:('cearoi.lake.carrand.C3','lake basin'),15:('cearoi.lake.carrand.C5','lake basin'),
                 2001:('cearoi.reach.carrand.to_C1','connecting reach'),2002:('cearoi.reach.carrand.C1_to_C2','connecting reach'),2003:('cearoi.reach.carrand.C2_to_C3','connecting reach'),2004:('cearoi.reach.carrand.C3_via_C4_to_C5','connecting reach with broad C4'),2005:('cearoi.reach.carrand.C5_to_confluence','connecting reach'),
                 2011:('cearoi.reach.wuran.to_west_confluence','connecting reach'),2012:('cearoi.reach.osul.to_west_confluence','connecting reach'),2013:('cearoi.reach.west_to_main_confluence','connecting reach'),2014:('cearoi.reach.main_confluence_to_falls','connecting reach')}
    main=next(r for r in study['reaches'] if r['source']=='carrand');s=np.array(main['chainage_km']);main_codes=np.full(len(s),2005,np.uint16)
    basins=[r for r in design['proposal'] if r['proposed_character']=='lake basin']
    previous=-1
    for i,basin in enumerate(basins):
        a,b=basin['first_index'],basin['last_index'];main_codes[previous+1:a]=2001+i;main_codes[a:b+1]=basin['code'];previous=b
    # Write upstream edges first; shared junction cells then belong to the
    # outgoing reach. Both incoming guide values meet the same selected level.
    ordered=['carrand','wuran','osul','wuran_osul_confluence','carrand_main_confluence']
    other_codes=dict(wuran=2011,osul=2012,wuran_osul_confluence=2013,carrand_main_confluence=2014)
    for source in ordered:
        edge=next(r for r in study['reaches'] if r['source']==source);p=np.array(edge['course_native_yx']);vertices=index[p[:,0]-oy,p[:,1]-ox]
        if np.any(vertices<0):raise ValueError('Guide crosses dry or unsupported channel')
        code[vertices]=main_codes if source=='carrand' else other_codes[source]
        station[vertices]=edge['chainage_km'];guide_height[vertices]=design['proposed_guide_m'] if source=='carrand' else edge['scenario_profiles_m'][1]
    seeds=np.flatnonzero(code);dist,previous,nearest=dijkstra(graph,indices=seeds,directed=True,min_only=True,return_predecessors=True)
    if not np.isfinite(dist).all():raise ValueError('Unconnected water has no guide support')
    assigned=code[nearest];ownership=np.zeros(domain.shape,np.uint16);ownership[domain]=assigned
    seed_label=np.zeros(domain.shape,np.uint16);seed_label[domain]=code
    flat_surface=np.full(domain.shape,np.nan,np.float32);floor=np.full(domain.shape,-np.inf,np.float32);rows=[]
    area_factor=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*float(np.sinc(t[4]/360)*np.sinc(t[5]/360))/1e6
    cell_area=area_factor*np.cos(lat);checks=[]
    def check(name,ok,**detail):checks.append(dict(check=name,passed=bool(ok),**detail))
    check('domain_exactly_covered',np.all(assigned>0) and np.count_nonzero(ownership)==study['domain_cells'])
    check('no_dry_cells_assigned',np.all(wet[ownership>0]))
    check('original_domain_replayed',np.array_equal(ownership>0,domain))
    for number,(fid,kind) in definitions.items():
        take=assigned==number;mask=ownership==number;component_count=ndi.label(mask,np.ones((3,3),bool))[1]
        check(fid+'_connected',component_count==1)
        rec=dict(code=number,id=fid,kind=kind,cells=int(take.sum()),area_km2=float(cell_area[take].sum()),components=component_count,
                 maximum_support_distance_km=float(dist[take].max()),physical_partition_approved=False)
        if number in (11,12,13,15):
            b=next(r for r in basins if r['code']==number);level=b['design_surface_range_m'][0];flat_surface[mask]=level
            shore=ndi.binary_dilation(mask,np.ones((3,3),bool))&~wet
            floor[shore]=np.maximum(floor[shore],np.float32(level+2.))
            rec.update(design_surface_m=level,dry_bank_constraint_cells=int(shore.sum()),minimum_dry_bank_m=level+2.,original_study_area_km2=b['broad_study_area_km2'])
            check(fid+'_guide_surface_exact',np.max(np.abs(guide_height[take&(code>0)]-level),initial=0)<1e-8)
        rows.append(rec)
    check('dry_bank_floor_never_implies_water_divider',not np.any(np.isfinite(floor)&wet))
    check('removed_artifact_stays_wet',np.all(wet[removed]) and not np.any(np.isfinite(floor)&removed))
    receiver_rows=[]
    for mouth in study['receiving_roots']:
        y,x=mouth['support_cell_yx'];c=int(ownership[y-oy,x-ox]);level=flat_surface[y-oy,x-ox]
        receiver_rows.append(dict(id=mouth['id'],support_cell_yx=mouth['support_cell_yx'],candidate_feature_code=c,candidate_feature_id=definitions[c][0],
                                 local_surface_m=float(level) if np.isfinite(level) else None,depth_below_receiving_m=mouth['depth_below_receiving_m'],
                                 scope='Own local receiving feature only. Flowing-reach side bay levels remain unresolved; no remote guide level copied.'))
    support_distance=np.full(domain.shape,np.nan,np.float32);support_distance[domain]=dist
    payload=report.with_name('CARRAND_BASIN_PARTITION_CANDIDATE_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,feature_code=ownership,guide_feature_code=seed_label,flat_basin_surface_m=flat_surface,dry_bank_minimum_m=floor,
                                                  support_distance_km=support_distance,native_origin_yx=np.array([oy,ox],np.int32))
    dest=report.with_name('CARRAND_BASIN_PARTITION_CANDIDATE_v1.json')
    write_new_json(dest,dict(schema='carrand-basin-partition-candidate-v1',inputs=cfg['inputs'],features=rows,receivers=receiver_rows,checks=checks,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        method='Nearest guide support by spherical travel through existing water, with diagonals forbidden across dry corners. Guide intervals bind approved basin character/profile; the full wet geometry supplies bank-reaching candidate partitions.',
        limitations=['Guide projection is a candidate cross-section convention, not a proven physical boundary or current.','Only approved flat-basin design levels assigned; flowing-reach side bay datums remain unresolved.','Dry-bank minima are integration controls, not built land; actual terrain and illustrative beds remain to be completed.'],
        physical_partition_approved=False,terrain_adopted=False))
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(families.__file__))))
