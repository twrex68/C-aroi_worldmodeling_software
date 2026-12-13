"""Locate the named graph edge, enclosing lake ring and actual coastal face before assigning a water grade."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model import lake_divergence as lv
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_district_window import INPUTS,grid_window,rift_window
from world_model.lp_mega_rivers import REFERENCE
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lake_plain_ring import plain_ring
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EDGE='ink-10-e01'
def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    source=HERE.parents[3]/REFERENCE['path'];assert file_identity(source)['sha256']==REFERENCE['sha256']
    graph=load_json(source);edge=next(e for e in graph['edges'] if e['id']==EDGE)
    nodes={n['id']:n for n in graph['nodes']};a=nodes[edge['flow']['upstream_node']];b=nodes[edge['flow']['downstream_node']]
    assert a['role']=='lake_shore' and b['role']=='coast'
    landpoint=a['water_contact']['partition_water_yx'];seapoint=b['water_contact']['partition_water_yx']
    gid=int(a['water_contact']['partition_lake_id']);part=root/INPUTS['partition'][0]
    assert file_identity(part)['sha256']==INPUTS['partition'][1]
    with np.load(part) as f:
        ids=f['lake_id'];yy,xx=np.where(ids==gid);del ids
    course=np.vstack((landpoint,np.asarray(edge['native_yx']),seapoint))
    assert edge['from_node']==a['id']
    lo=np.minimum([yy.min(),xx.min()],np.floor(course.min(0)-16).astype(int))-35
    hi=np.maximum([yy.max(),xx.max()],np.ceil(course.max(0)+16).astype(int))+36
    box=[*lo.tolist(),*hi.tolist()];declared.require_inside('lp',box,root=root)
    cls=grid_window(part,'cls',box);lid=grid_window(part,'lake_id',box)
    lakes,_=ndimage.label((lid==gid)&(cls==2));idx=lakes[tuple(landpoint-lo)];assert idx>0
    lake=lakes==idx
    oceans,_=ndimage.label(np.isin(cls,[0,1])&(lid==0));oi=oceans[tuple(seapoint-lo)];assert oi>0
    ocean=oceans==oi
    land=~(lake|ocean)
    native=lv.raster_route(course);points=(native-lo).T
    li=np.flatnonzero(lake[tuple(points)])[-1]
    oi=np.flatnonzero(ocean[tuple(points)])[0];assert oi>li+2
    assert not ((lake|ocean)[tuple((native[li+1:oi]-lo).T)]).any()
    routes,ports=lv.shore_routes([native[li:oi+1]],land,lo)
    route=routes[0]+lo;port=ports[0];assert lake[tuple(route[0]-lo)] and ocean[tuple(route[-1]-lo)]
    from collections import deque
    def wetpath(src,dst,mask):
        start=tuple(src-lo);target=tuple(dst-lo);queue=deque([start]);parent={start:None}
        while queue and target not in parent:
            y,x=queue.popleft()
            for u,v in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
                if 0<=u<mask.shape[0] and 0<=v<mask.shape[1] and mask[u,v] and (u,v) not in parent:
                    queue.append((u,v));parent[u,v]=(y,x)
        assert target in parent
        seq=[target]
        while seq[-1]!=start:seq.append(parent[seq[-1]])
        return np.array(seq[::-1])+lo
    lake_exit=wetpath(np.array(landpoint),route[0],lake)
    sea_approach=wetpath(route[-1],np.array(seapoint),ocean)
    port.update(lake_witness_yx=landpoint,sea_witness_yx=seapoint,
                lake_approach_wet_steps=len(lake_exit)-1,sea_approach_wet_steps=len(sea_approach)-1)
    assert np.all(np.abs(np.diff(lake_exit,axis=0)).sum(1)==1)
    assert np.all(np.abs(np.diff(sea_approach,axis=0)).sum(1)==1)
    ring=plain_ring(lake,(cls==12)&(lid==0),12)
    tr=NativeTransform.from_json(root/TRANSFORM);assert file_identity(root/TRANSFORM)['sha256']==TRANSFORM_SHA
    r,c=np.where(ring);lat,lon=tr.latlon(lo[0]+r,lo[1]+c)
    cellarea=tr.cell_area_km2(lat)
    yy,xx=np.ogrid[lo[0]:hi[0],lo[1]:hi[1]]
    bit=LPGeologyMap.load().sample(yy,xx)
    def stat(v):
        typ,n=np.unique(v,return_counts=True);return dict(zip(map(str,typ.tolist()),n.tolist()))
    feeders=[n for n in nodes.values() if (n.get('water_contact') or {}).get('water_body')==a['water_contact']['water_body']]
    feederchecks={n['id']:bool(lake[tuple(np.array(n['water_contact']['partition_water_yx'])-lo)]) for n in feeders}
    assert len(feeders)==3 and all(feederchecks.values())
    np.savez_compressed(args.out/'SOUTH.npz',bbox=box,cls=cls,lake_ids=lid,lake=lake,ocean=ocean,geology=bit,ring=ring,ring_area=cellarea,
           raw_yx=course,route=route,lake_exit=lake_exit,sea_approach=sea_approach,rift=rift_window(root/INPUTS['rift_floor'][0],box))
    report=dict(status='PASS',registered=REFERENCE,edge=EDGE,system=edge['system_id'],upstream=a['id'],downstream=b['id'],
       feeder_contacts=feederchecks,water_body=a['water_contact']['water_body'],native_lake_id=gid,lake_ports=port,
       bbox=box,unbroken_native_route=len(route),ring=stat(bit[ring]),route_geology=stat(bit[tuple((route-lo).T)]),
       route_classes=stat(cls[tuple((route-lo).T)]),lake_cells=int(lake.sum()),ring_cells=int(ring.sum()),
       ring_area_km2=float(cellarea.sum()),stage_rule='OBL-R12-2, OBL-R123-2, OBL-R127-1-P1, OBL-D112',
       registry=declared.record()['registry_sha256'])
    write(args.out/'GEOGRAPHY.json',report)

if __name__=='__main__':dispatch(main)
