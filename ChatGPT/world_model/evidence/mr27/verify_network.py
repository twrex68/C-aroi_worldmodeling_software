"""Verify signed mega-river ink, native receivers, divergent outlets and LP protected geography."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np
from PIL import Image
from scipy import ndimage

from world_model.lp_basin_routes import resolve_basin_routes
from world_model.lp_district_window import INPUTS, RIFT_BOX
from world_model.lp_mega_rivers import REFERENCE
from world_model.obligations import declared
from current_inputs import verify_inputs


def read(path):
    return json.loads(path.read_bytes())


def identity(path):
    return sha256(path.read_bytes()).hexdigest()


def index(items):
    result = {i['id']:i for i in items}
    assert len(result)==len(items)
    return result


def raster_cells(points):
    """Intersect each line segment with native half-cell faces, assigning centre-cell ties upward."""
    cells={tuple(np.floor(np.asarray(p)+.5).astype(int)) for p in points}
    for a,b in zip(points[:-1],points[1:]):
        a,b=np.array(a),np.array(b)
        cuts=[0.,1.]
        for start,stop in zip(a,b):
            if start!=stop:
                lo,hi=sorted((start,stop))
                cuts.extend((face-start)/(stop-start) for face in np.arange(np.ceil(lo-.5),hi-.5)+.5 if lo<face<hi)
        cuts=sorted(set(cuts))
        for left,right in zip(cuts,cuts[1:]):
            cells.add(tuple(np.floor(a+(b-a)*(.5*(left+right))+.5).astype(int)))
    return cells


def reach(adj,start):
    seen,stack={start},[start]
    while stack:
        for v in adj[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def verify_ink(source,trace):
    with Image.open(source) as art:
        rgb=np.asarray(art.convert('RGB')).astype(np.int16)
    h,w=rgb.shape[:2]
    covered,lines=np.zeros((h,w),bool),np.zeros((h,w),bool)
    for c in trace['components']:
        total=0
        for y,*runs in c['ink_rows_y_xstart_xstop']:
            assert len(runs)%2==0
            for x0,x1 in zip(runs[::2],runs[1::2]):
                assert 0<=x0<x1<=w and not covered[y,x0:x1].any()
                covered[y,x0:x1]=True
                total+=x1-x0
        assert total==c['ink_pixels']
    for row in trace['edges']+trace['nodes']:
        xy=np.atleast_2d(row['xy'])
        lines[xy[:,1],xy[:,0]]=True
    r,g,b=rgb.transpose(2,0,1)
    cores=(r>=165)&(g>=176)&(r-b>=64)&(g-b>=70)&(r-g>=-38)
    assert covered[cores].all() and covered[lines].all()
    assert int(covered.sum())==trace['audit']['ink_pixels']
    residual=ndimage.distance_transform_edt(~lines)[covered]
    assert residual.max()<=trace['audit']['ink_to_graph_distance_max_px']+1e-10
    return dict(unique_ink_pixels=int(covered.sum()),strong_pixels=int(cores.sum()),trace_max_distance_px=float(residual.max()))


def native_waters(native,geo):
    path=native/geo['reference']
    assert identity(path)==geo['reference_sha256']
    w,h=geo['native_size_wh']
    wet=np.empty((h,w),bool)
    with Image.open(path) as im:
        assert im.size==(w,h)
        for y in range(0,h,200):
            patch=np.asarray(im.crop((0,y,w,min(h,y+200))).convert('RGB'),dtype=np.int16)
            r,g,b=patch.transpose(2,0,1)
            wet[y:y+200]=(b>r+72)&(b>g+25)
    labels,_=ndimage.label(wet)
    sea=set(map(int,np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])))-{0}
    return labels,sea


def proof(native,network,trace,registration):
    geo=network['map_registration']
    transform=np.asarray(geo['screenshot_center_to_native_center_xy'])
    assert geo==registration['sheets'][network['sheet']] and geo['registration_supported']
    labels,seas=native_waters(native,geo)
    h,w=labels.shape
    def project(screen):
        xy=np.atleast_2d(screen)
        return (np.c_[xy,np.ones(len(xy))]@transform.T)[:,::-1]
    def water_code(yx):
        y,x=map(int,yx)
        assert 0<=y<h and 0<=x<w
        return int(labels[y,x])
    cids={c['component_id'] for c in registration['components'] if c['sheet']==network['sheet']}
    source_edges,index_nodes=index([e for e in trace['edges'] if e['component_id'] in cids]),index(
                               [n for n in trace['nodes'] if n['component_id'] in cids])
    edges,nodes=index(network['edges']),index(network['nodes'])
    assert edges.keys()==source_edges.keys() and nodes.keys()==index_nodes.keys()
    expected_components={c['id']:c for c in trace['components'] if c['id'] in cids}
    assert cids==set(index(network['components']))
    for c in network['components']:
        assert c['ink_rows_y_xstart_xstop']==expected_components[c['id']]['ink_rows_y_xstart_xstop']
    adj,downstream=defaultdict(set),defaultdict(set)
    native_lakes=defaultdict(set)
    endpoints=[]
    for name,n in nodes.items():
        np.testing.assert_allclose(project(index_nodes[name]['xy'])[0],n['native_yx'],atol=1e-7,rtol=0)
        assert n['degree']==index_nodes[name]['degree'] and np.all(np.asarray(n['native_yx'])>=0) and np.all(np.asarray(n['native_yx'])<[h,w])
        bodies=[]
        for contact in n['water_contacts']:
            assert contact['confirmed']
            code=water_code(contact['native_water_yx'])
            assert code>0 and code==contact['reference_water_label']
            assert (code in seas)==(contact['kind']=='sea')
            witness=np.asarray(contact['native_water_yx'])
            shore=project(contact['screen_water_xy'])[0]
            assert np.linalg.norm(witness-shore)<=geo['locator_margin_native_px']+max(np.abs(transform[:,:2]).ravel())+1
            if contact['kind']=='lake':
                native_lakes[contact['water_body']].add(code)
                adj[name].add(('lake',code))
                adj[('lake',code)].add(name)
                # A port and its body share water. The tiny interlake mark is
                # tested for potential connectivity; it has no prescribed grade.
                downstream[name].add(('lake',code))
                downstream[('lake',code)].add(name)
            bodies.append(dict(kind=contact['kind'],native_code=code,
                native_water_yx=contact['native_water_yx'],partition_lake_id=contact.get('partition_lake_id')))
        if n['degree']<=1:
            endpoints.append(dict(node=name,role=n['role'],native_yx=n['native_yx'],waters=bodies))
    assert all(len(codes)==1 for codes in native_lakes.values())
    assert len({next(iter(c)) for c in native_lakes.values()})==len(native_lakes)
    degrees=Counter()
    point_sets={}
    for name,e in edges.items():
        s=source_edges[name]
        a,b=e['from_node'],e['to_node']
        assert (a,b)==(s['from_node'],s['to_node'])
        yx=project(s['xy'])
        np.testing.assert_allclose(yx,e['native_yx'],atol=1e-7,rtol=0)
        assert np.all(yx>=0) and np.all(yx<[h,w]) and e['native_yx'][0]==nodes[a]['native_yx'] and e['native_yx'][-1]==nodes[b]['native_yx']
        adj[a].add(b)
        adj[b].add(a)
        degrees.update((a,b))
        if network['sheet']=='lp':
            point_sets[name]=raster_cells(e['native_yx'])
        if e['flow']:
            assert set((e['flow']['upstream_node'],e['flow']['downstream_node']))=={a,b}
            downstream[e['flow']['upstream_node']].add(e['flow']['downstream_node'])
    assert all(degrees[k]==n['degree'] for k,n in nodes.items())
    marine={k for k,n in nodes.items() if n['role']=='coast'}
    outlet_counts={}
    for sid,components in network['systems'].items():
        members={k for k,n in nodes.items() if n['system_id']==sid}
        joined=reach(adj,next(iter(members)))
        assert members=={k for k in joined if isinstance(k,str)}
        assert {nodes[n]['component_id'] for n in members}==set(components)
        assert members & marine
        outlet_counts[sid]=len(members & marine)
        assert all(reach(downstream,n)&marine for n in members)
    outlets=[]
    for lake in network['divergent_lakes']:
        ports,receivers=[],[]
        for out in lake['outlets']:
            start,end=out['lake_node'],out['sea_node']
            cursor=start
            for eid in out['edge_ids']:
                step=edges[eid]['flow']
                assert step['upstream_node']==cursor
                cursor=step['downstream_node']
            assert cursor==end and nodes[start]['role']=='lake_shore' and nodes[end]['role']=='coast'
            source,mouth=out['lake_port_native_yx'],out['sea_port_native_yx']
            assert water_code(source) in native_lakes[lake['water_body']] and water_code(mouth) in seas
            ports.append(tuple(source))
            receivers.append(tuple(mouth))
        assert len(receivers)==len(set(receivers))==len(set(ports))>=2
        separation=np.linalg.norm(np.subtract(*receivers)) if len(receivers)==2 else None
        outlets.append(dict(water_body=lake['water_body'],lake_ports_yx=ports,coast_ports_yx=receivers,coastal_separation_native_px=separation))
    assert len(outlets)==1
    if network['sheet']=='arisca_ulthwain':
        mark=nodes['ink-22-n01']
        assert mark['degree']==0 and mark['role']=='lake_link' and len({water_code(c['native_water_yx']) for c in mark['water_contacts']})==2
    return dict(systems=len(network['systems']),ink_components=len(cids),edges=len(edges),endpoints=endpoints,
                authored_junctions=sum(n['degree']>2 for n in nodes.values()),all_systems_reach_a_coast=True,
                distinct_coastal_tips_by_system=outlet_counts,directed_marked_branches_reach_coast_with_lake_handoffs=True,
                native_lake_ids={k:next(iter(v)) for k,v in native_lakes.items()},divergent_lakes=outlets),point_sets


def protection(root,data,doc,cells):
    registry=read(root/'ChatGPT/world_model/obligations/REGISTRY.json')['obligations']
    by_id={r['obligation_id']:r for r in registry}
    routes=resolve_basin_routes(registry)
    labels_rel=by_id['OBL-R127-1-P2']['locator']['path']
    assert identity(data/labels_rel)=='c7373599e3f239d24d91e91962e320c3ccca7bed3df8a7036bb7018d79b81681'
    with np.load(data/labels_rel) as src:
        basins=src['labels']
    by_label={r['native_label']:name for name,r in routes.items()}
    path,digest=INPUTS['partition']
    assert identity(data/path)==digest
    with np.load(data/path) as archive:
        classes,water_ids=archive['cls'],archive['lake_id']
    path,digest=INPUTS['rift_floor']
    assert identity(data/path)==digest
    y0,x0,y1,x1=RIFT_BOX
    crop=np.unpackbits(np.load(data/path),count=(y1-y0)*(x1-x0)).reshape(y1-y0,x1-x0)
    signed_distance=ndimage.distance_transform_edt(crop)
    names=read(root/'ChatGPT/world_model/obligations/CROSSWALK.json')['names']
    lake_cells={}
    for name in ['CARRAND','WURAN','OSUL','SARAL']:
        loc=names[name]['locator']
        assert identity(data/loc['path'])==loc['sha256']
        with np.load(data/loc['path']) as archive:
            keys=(archive['cell_y'].astype('int64')+loc['origin_yx'][0])*8192+archive['cell_x']+loc['origin_yx'][1]
            lake_cells[name]=np.sort(keys)
    footprint_hits,closed_hits,named_hits,rift_hits={},[],{},[]
    for edge,pts in cells.items():
        sample=np.array(sorted(pts))
        y,x=sample.T
        counts={by_label[int(k)]:int(n) for k,n in zip(*np.unique(basins[y,x],return_counts=True)) if k in by_label}
        if counts:
            footprint_hits[edge]=counts
        for basin in counts:
            route=routes[basin]
            if route['status']=='endorheic':
                closed_hits.append(dict(edge=edge,basin=basin,cells=counts[basin],source_obligation=route['source_obligation']))
        keys=y.astype('int64')*8192+x
        for body,water in lake_cells.items():
            hits=np.intersect1d(keys,water,assume_unique=True)
            if len(hits):
                named_hits.setdefault(body,{})[edge]=len(hits)
        roi=(y>=y0)&(y<y1)&(x>=x0)&(x<x1)
        d=signed_distance[y[roi]-y0,x[roi]-x0]
        legacy=int(np.count_nonzero(classes[y,x]==10))
        if legacy or (d>0).any():
            rift_hits.append(dict(edge=edge,r78_floor_cells=int((d>0).sum()),r80_class_cells=legacy,
                maximum_inside_floor_native_px=float(d.max(initial=0)),
                registered_lookup_margin_native_px=doc['map_registration']['locator_margin_native_px']))
    for node in doc['nodes']:
        for contact in node['water_contacts']:
            if 'partition_water_yx' in contact:
                p=tuple(contact['partition_water_yx'])
                assert classes[p]==contact['partition_class'] and water_ids[p]==contact['partition_lake_id']
    return dict(protected_basins_member_cells=footprint_hits,closed_basin_crossings=closed_hits,p2_guide_cells=sum(
            r['cells'] for r in closed_hits if r['basin']=='P2'),detailed_rift_and_r80_class=rift_hits,
            named_cargo_lake_guide_cells={body:named_hits.get(body,{}) for body in lake_cells},
            scope='Intersections use the nominal registered guide and exact protected footprints. A basin label locates an October depression footprint, not an authored new outlet. The R78 detailed floor and R80 legacy class are measured separately; rim crossings require a protected hydraulic handoff before carving.')


def run(args):
    native=Path(os.environ['CEAROI_ROOT'])
    for sheet,box in [('lp',[0,0,7572,8192]),('arisca_ulthwain',[0,0,4722,8192])]:
        declared.require_inside(sheet,box,root=native)
    verify_inputs()
    ev=args.root/'ChatGPT/world_model/evidence'
    graph=args.root/REFERENCE['path']
    assert identity(graph)==REFERENCE['sha256']
    lp=read(graph)
    au=read(graph.with_name('ARISCA_ULTHWAIN.json'))
    trace_path=ev/'mg27/trace_r3/out/TRACE.json'
    reg_path=ev/'ms27/register_r3/out/REGISTRATION.json'
    trace,registration=read(trace_path),read(reg_path)
    assert identity(trace_path)==lp['trace_sha256']==au['trace_sha256']==registration['trace_sha256']
    assert identity(reg_path)==lp['registration_sha256']==au['registration_sha256'] and registration['registration_supported']
    source=args.root/trace['source_path']
    assert identity(source)==lp['source_sha256']==au['source_sha256']==trace['source_sha256']
    source_result=verify_ink(source,trace)
    records={}
    for doc in [lp,au]:
        report,cells=proof(native,doc,trace,registration)
        if doc['sheet']=='lp':
            report['protected_geography']=protection(args.root,native,doc,cells)
        records[doc['sheet']]=report
    assert sum(r['ink_components'] for r in records.values())==len(trace['components'])
    assert sum(r['edges'] for r in records.values())==len(trace['edges'])
    result=dict(source_sha256=identity(source),ink=source_result,sheets=records)
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'NETWORK_READBACK.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    args=parser.parse_args()
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
