"""Append local links for the 148 disconnected generated tributary endpoints.

Original polylines are exact prefixes. Parent attachment points stay on their
original geometry, so extending a parent cannot shift any child's anchor.
Generated depths are propagated parent first after geometry repair.
"""
from pathlib import Path
import copy
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_valley_links_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    old=load_json(paths['profiles']);pp=ROOT/old['payload']['path']
    if file_identity(pp)['sha256']!=old['payload']['sha256']:raise ValueError('Payload')
    with np.load(pp,allow_pickle=False) as f:data={k:f[k] for k in f.files}
    rows=old['features'];by={r['id']:r for r in rows};index={r['id']:i for i,r in enumerate(rows)}
    gaps={r['id'] for r in old['junction_geometry']['outside_width_overlap']}
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;R=world.planet.radius_m/1000
    def arcs(p):
        lat=np.radians(t[3]+t[4]*p[:,1]+t[5]*p[:,0]);lon=np.radians(t[0]+t[1]*p[:,1]+t[2]*p[:,0]);a=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2
        return np.r_[0,np.cumsum(2*R*np.arctan2(np.sqrt(a),np.sqrt(np.maximum(0,1-a))))]
    def oldcurve(fid):
        i=index[fid];a,b=data['geometry_offset'][i:i+2];u,v=data['station_offset'][i:i+2]
        return data['geometry_native_yx'][a:b],data['station_frac'][u:v],data['station_width_km'][u:v]
    first=rows[0];fp,_,_=oldcurve(first['id']);mean_step=first['legacy_length_km']/np.linalg.norm(np.diff(fp,axis=0),axis=1).sum()
    geometries={};repairs=[]
    for row in rows:
        fid=row['id'];p,_,_=oldcurve(fid);p=p.copy();original_count=len(p)
        if fid in gaps:
            if row['parent'] is None:raise ValueError('Cannot move a primary')
            junction=row['junction'];target=np.array(junction['parent_point_native_yx']);gap=junction['gap_km']
            if not 0<gap<=cfg['maximum_gap_km']:raise ValueError('Link requires separate layout decision')
            # Local metric is only for the smooth connector shape; final
            # station lengths and backgrades use spherical distances.
            centre=p[-1];dy=arcs(np.array([centre,centre+[1,0]]))[-1];dx=arcs(np.array([centre,centre+[0,1]]))[-1];scale=np.array([dy,dx])
            vec=(target-centre)*scale;length=np.linalg.norm(vec);direction=vec/length
            tangent=(p[-1]-p[-2])*scale;tangent/=max(np.linalg.norm(tangent),1e-12)
            if np.dot(tangent,direction)<0:tangent=direction
            sign=1 if sum(map(ord,fid))%2 else -1
            bend=sign*np.array([-direction[1],direction[0]])*min(.06*length,.3)
            c0=np.zeros(2);c1=tangent*min(.3*length,.8)+bend;c2=vec-direction*.25*length+bend;c3=vec
            u=np.linspace(0,1,max(6,int(np.ceil(length/cfg['maximum_link_segment_km']))*2+1))
            q=((1-u)**3)[:,None]*c0+(3*(1-u)**2*u)[:,None]*c1+(3*(1-u)*u*u)[:,None]*c2+(u**3)[:,None]*c3
            link=centre+q/scale;link[-1]=target;p=np.vstack([p,link[1:]])
            if np.max(np.diff(arcs(link)))>cfg['maximum_link_segment_km']*1.05:raise ValueError('Link sampling too coarse')
            repairs.append(dict(id=fid,parent=row['parent'],old_gap_km=float(gap),added_length_km=float(arcs(link)[-1]),old_endpoint_native_yx=centre.tolist(),target_native_yx=target.tolist(),original_vertex_count=original_count,added_vertices=len(p)-original_count))
        physical=arcs(p);legacy=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)*mean_step)]
        geometries[fid]=(p,physical,legacy,original_count)
    profiles={};outrows=[];geo=[];go=[0];sf=[];sw=[];sd=[];so=[0];checks={};children={r['id']:[] for r in rows}
    for r in rows:
        if r['parent']:children[r['parent']].append(r['id'])
    for row in rows:
        r=copy.deepcopy(row);fid=r['id'];p,physical,legacy,prefix=geometries[fid];oldp,frac,width=oldcurve(fid);rate=r['backgrade_m_per_km'];parent=r['parent'];level=r['receiver_level_m']
        if parent:
            j=r['junction'];pr=profiles[parent];pg,pc,pl,_=geometries[parent]
            # Original source_fraction includes any historic end clipping.
            anchor=j['source_fraction']*by[parent]['legacy_length_km'];arc=float(np.interp(anchor,pl,pc));distance=arc if by[parent]['kind']=='trunk_valley' else pc[-1]-arc
            depth=max(old['residual_depth_m'],pr['mouth_depth_m']-pr['backgrade_m_per_km']*distance)
            j.update(source_fraction=float(anchor/pl[-1]),physical_arc_from_parent_first_km=arc,physical_distance_from_parent_outlet_km=float(distance),child_endpoint_native_yx=p[-1].tolist(),gap_km=float(arcs(np.array([p[-1],j['parent_point_native_yx']]))[-1]),bed_m=level-depth)
            j['within_full_width_overlap']=j['gap_km']<=(j['parent_width_km']+j['child_width_km'])/2
            r['mouth_depth_m']=depth;r['mouth_bed_m']=level-depth
        # Maintain original width stations at the same geometric locations.
        original_arcs=frac*row['legacy_length_km'];stations=set(original_arcs.tolist());stations.update(legacy.tolist())
        for child in children[fid]:stations.add(by[child]['junction']['source_fraction']*row['legacy_length_km'])
        limit=(r['mouth_depth_m']-old['residual_depth_m'])/rate
        if 0<limit<physical[-1]:
            point=limit if r['kind']=='trunk_valley' else physical[-1]-limit
            stations.add(float(np.interp(point,physical,legacy)))
        stations=np.array(sorted(stations));arc=np.interp(stations,legacy,physical);distance=arc if r['kind']=='trunk_valley' else physical[-1]-arc
        depths=np.maximum(old['residual_depth_m'],r['mouth_depth_m']-rate*distance)
        widths=np.interp(stations,original_arcs,width)
        r.update(physical_length_km=float(physical[-1]),legacy_length_km=float(legacy[-1]),original_vertex_count=prefix,geometry_link_added=fid in gaps,prior_mouth_depth_m=row['mouth_depth_m'])
        profiles[fid]=r;outrows.append(r);geo.extend(p);go.append(len(geo));sf.extend(stations/legacy[-1]);sw.extend(widths);sd.extend(depths);so.append(len(sf))
    checks['exactly_148_links']=len(repairs)==148
    checks['all_original_geometry_prefixes_exact']=all(np.array_equal(geometries[r['id']][0][:geometries[r['id']][3]],oldcurve(r['id'])[0]) for r in rows)
    checks['all_34_primary_geometry_and_depths_exact']=all(np.array_equal(geometries[r['id']][0],oldcurve(r['id'])[0]) and profiles[r['id']]['mouth_depth_m']==r['mouth_depth_m'] and profiles[r['id']]['mouth_bed_m']==r['mouth_bed_m'] for r in rows if r['parent'] is None)
    checks['all_repaired_endpoints_exact']=all(np.array_equal(geometries[x['id']][0][-1],x['target_native_yx']) for x in repairs)
    checks['all_parent_width_overlaps']=all(r['junction']['within_full_width_overlap'] for r in outrows if r['parent'])
    payload=report.with_name('CARRAND_RECEIVING_LINKS_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,geometry_native_yx=np.array(geo),geometry_offset=np.array(go,np.int64),station_frac=np.array(sf),station_width_km=np.array(sw),station_depth_m=np.array(sd),station_offset=np.array(so,np.int64))
    result=dict(schema='carrand-receiving-links-v1',inputs=cfg['inputs'],features=outrows,feature_count=len(outrows),primary_count=34,descendant_count=3907,residual_depth_m=old['residual_depth_m'],repairs=repairs,geometry_rule='Only append local connectors to 148 generated tributaries; preserve original vertices and all primary geometry. Parent anchors remain at original points/stations.',station_rule='Normalized legacy polyline distance, with source width locations preserved; depth/backgrade uses spherical physical distance.',payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),geometric_width_gaps_remaining=sum(not r['junction']['within_full_width_overlap'] for r in outrows if r['parent']),physical_raster_junctions_proven=False,original_control_modified=False,terrain_adopted=False,scope='Local R136 branch geometry repair and recomputed generated profiles; primary mouths/depths and author topology unchanged. Corridor overlap is proven geometrically; protected-terrain and final glacial carve checks remain.')
    dest=report.with_name('CARRAND_RECEIVING_LINKS_v1.json');write_new_json(dest,result)
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),repaired_count=len(repairs),maximum_added_length_km=max(r['added_length_km'] for r in repairs),total_added_length_km=sum(r['added_length_km'] for r in repairs),geometric_width_gaps_remaining=result['geometric_width_gaps_remaining']))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
