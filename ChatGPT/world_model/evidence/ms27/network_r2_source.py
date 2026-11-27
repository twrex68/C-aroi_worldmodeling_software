"""Assemble marked land reaches through inland water bodies on their own registered sheets."""
import argparse
from collections import defaultdict, deque
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from PIL import Image
from scipy import ndimage
from world_model.obligations import declared
from world_model.lp_district_window import INPUTS

HERE = Path(__file__).resolve().parent
MS = HERE.parent/'ms27'
ART = 'ChatGPT/world_model/obligations/records/lp_mega_rivers_20261127/author_map.png'
sys.path.insert(0,str(HERE))
from register_map import previous


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def output(path, doc):
    path.write_bytes((json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode())


def native_body(point, blue_xy, scale, bias, margin, water, labels, sea, classes, lake_ids, target_kind):
    """Locate a signed water pixel near the indicated shore, leaving the authored trace endpoint fixed."""
    wet_xy = scale*np.array(blue_xy) + bias
    x,y = np.rint(wet_xy).astype(int)
    radius = int(np.ceil(margin+np.max(scale)))
    y0,x0=max(0,y-radius),max(0,x-radius)
    sl=np.s_[y0:y+radius+1,x0:x+radius+1]
    match=water[sl] & ((labels[sl]==sea) if target_kind=='sea' else (labels[sl]!=sea))
    yy,xx=np.nonzero(match)
    if not len(yy):
        return dict(kind=target_kind,confirmed=False)
    yy,xx=yy+y0,xx+x0
    i=np.argmin((xx-wet_xy[0])**2+(yy-wet_xy[1])**2)
    y,x=int(yy[i]),int(xx[i])
    if np.hypot(x-wet_xy[0],y-wet_xy[1])>radius:
        return dict(kind=target_kind,confirmed=False)
    result=dict(kind=target_kind,confirmed=True,native_water_yx=[y,x],
                reference_water_label=int(labels[y,x]),distance_to_trace_native_px=float(np.linalg.norm(np.asarray(point)-[y,x])))
    if classes is not None:
        subset=(classes[sl]<=1) if target_kind=='sea' else ((classes[sl]==2)&(lake_ids[sl]>0))
        vy,vx=np.nonzero(subset & (labels[sl]==labels[y,x]))
        if len(vy):
            vy,vx=vy+y0,vx+x0
            j=np.argmin((vx-wet_xy[0])**2+(vy-wet_xy[1])**2)
            if np.hypot(vx[j]-wet_xy[0],vy[j]-wet_xy[1])<=radius:
                result.update(partition_water_yx=[int(vy[j]),int(vx[j])],partition_class=int(classes[vy[j],vx[j]]),
                              partition_lake_id=int(lake_ids[vy[j],vx[j]]))
    return result


def assemble(sheet, reg, trace, cids, args, data):
    w,h = reg['native_size_wh']
    matrix = np.array(reg['screenshot_center_to_native_center_xy'])
    scale,bias=matrix[:,:2].diagonal(),matrix[:,2]
    def locate(xy):
        return np.round((np.asarray(xy)*scale+bias)[...,::-1],7).tolist()
    ref=data/reg['reference']
    assert digest(ref)==reg['reference_sha256']
    with Image.open(ref) as art:
        water = previous.water(art)
    labels,_ = ndimage.label(water)
    sea=int(np.argmax(np.bincount(labels.ravel())[1:])+1)
    classes=lake_ids=None
    if sheet=='lp':
        rel,expected=INPUTS['partition']
        assert digest(data/rel)==expected
        with np.load(data/rel,allow_pickle=False) as archive:
            classes,lake_ids=archive['cls'],archive['lake_id']
    components={c['id']:dict(c) for c in trace['components'] if c['id'] in cids}
    screen_sea=max((n['context'] for n in trace['nodes']),key=lambda r:r['blue_component_pixels'])['blue_component']
    body_nodes=defaultdict(list)
    nodes,edges={},{}
    for n in trace['nodes']:
        if n['component_id'] not in cids:
            continue
        p=locate(n['xy'])
        row=dict(id=n['id'],component_id=n['component_id'],native_yx=p,screen_xy=n['xy'],degree=n['degree'])
        role='junction' if n['degree']>1 else 'upland_head'
        ctx=n['context']
        contacts=[]
        if n['degree']<=1:
            # The strokes stop just short of blue at ordinary shores. The isolated mark touches two lakes.
            for b in ctx['blue_bodies_within_8px']:
                if b['distance_px']>3.75:
                    continue
                kind='sea' if b['blue_component']==screen_sea else 'lake'
                contact=native_body(p,b['nearest_xy'],scale,bias,reg['locator_margin_native_px'],
                                    water,labels,sea,classes,lake_ids,kind)
                contact['water_body']=('sea' if kind=='sea' else 'lake')+'-'+str(b['blue_component'])
                contact['screen_water_distance_px']=b['distance_px']
                contact['screen_water_xy']=b['nearest_xy']
                contacts.append(contact)
            if contacts:
                role='lake_link' if len(contacts)>1 else ('coast' if contacts[0]['kind']=='sea' else 'lake_shore')
            elif ctx['relief_ink_distance_px']>8:
                role='unresolved_endpoint'
        row.update(role=role,water_contacts=contacts,water_contact=contacts[0] if len(contacts)==1 else None)
        nodes[n['id']]=row
        for c in contacts:
            if c['kind']=='lake':
                body_nodes[c['water_body']].append(n['id'])
    for edge in trace['edges']:
        if edge['component_id'] in cids:
            line=locate(edge['xy'])
            assert nodes[edge['from_node']]['native_yx']==line[0] and nodes[edge['to_node']]['native_yx']==line[-1]
            edges[edge['id']]=dict(id=edge['id'],component_id=edge['component_id'],from_node=edge['from_node'],
                                   to_node=edge['to_node'],native_yx=line)
    parent={cid:cid for cid in cids}
    def group(cid):
        while parent[cid]!=cid:
            cid=parent[cid]
        return cid
    for ports in body_nodes.values():
        c0=nodes[ports[0]]['component_id']
        for port in ports[1:]:
            a,b=group(c0),group(nodes[port]['component_id'])
            parent[max(a,b)]=min(a,b)
    systems=defaultdict(list)
    for cid in sorted(cids):
        sid=group(cid).replace('ink','system')
        systems[sid].append(cid)
        components[cid]['system_id']=sid
    for row in [*nodes.values(),*edges.values()]:
        row['system_id']=components[row['component_id']]['system_id']
    outlets=defaultdict(list)
    for cid in sorted(cids):
        cn=[n for n in nodes.values() if n['component_id']==cid]
        ce=[e for e in edges.values() if e['component_id']==cid]
        shore=[n for n in cn if n['role']=='coast']
        lakes=[n for n in cn if n['role']=='lake_shore']
        receivers=shore or lakes
        if len(receivers)!=1 or not ce:
            continue
        sink=receivers[0]['id']
        links=defaultdict(list)
        for edge in ce:
            a,b=edge['from_node'],edge['to_node']
            links[a].append((b,edge))
            links[b].append((a,edge))
        queue,dist=deque([sink]),{sink:0}
        while queue:
            n=queue.popleft()
            for other,_ in links[n]:
                if other not in dist:
                    dist[other]=dist[n]+1
                    queue.append(other)
        for edge in ce:
            a,b=edge['from_node'],edge['to_node']
            if dist[a]!=dist[b]:
                up,down=(a,b) if dist[a]>dist[b] else (b,a)
                edge['flow']=dict(upstream_node=up,downstream_node=down,basis='Drawn inland-to-coast or mountain-to-lake reach and common junctions')
        if shore:
            for head in lakes:
                port=head['water_contact']
                at=head['id']
                path=[]
                while at!=sink:
                    choices=[(b,e) for b,e in links[at] if dist[b]<dist[at]]
                    if len(choices)!=1:
                        raise ValueError('Non-unique source to outlet path in drawn reach')
                    at,edge=choices[0]
                    path.append(edge['id'])
                receiver=receivers[0]['water_contact']
                outlets[port['water_body']].append(dict(lake_node=head['id'],sea_node=sink,edge_ids=path,
                    lake_port_native_yx=port.get('partition_water_yx',port.get('native_water_yx')),
                    sea_port_native_yx=receiver.get('partition_water_yx',receiver.get('native_water_yx'))))
    for edge in edges.values():
        edge.setdefault('flow',None)
    doc=dict(schema='lp-authored-mega-rivers-v1' if sheet=='lp' else 'au-authored-mega-rivers-v1',authority='D-112',
        sheet=sheet,native_shape=[h,w],nodes=list(nodes.values()),edges=list(edges.values()),
        components=list(components.values()),systems=dict(systems),
        lake_contacts={b:dict(shore_nodes=ports,outlets=outlets.get(b,[])) for b,ports in body_nodes.items()},
        divergent_lakes=[dict(water_body=b,outlets=paths,system_id=nodes[paths[0]['lake_node']]['system_id'])
                         for b,paths in outlets.items() if len(paths)>1],
        route_policy=dict(all_drawn_branches_required=True,terrain_generated_tributaries=True,local_meanders_required=True,
            lake_can_have_divergent_rivers=True,divergent_lake_common_stage=True,each_outlet_descends_to_its_marked_coast=True,
            between_outlet_valleys=['hills','raised plains','plateaus'],sea_stage_m=0),
        source_sha256=trace['source_sha256'],map_registration=reg,source=ART)
    return doc


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    for name,box in [('lp',[0,0,7572,8192]),('arisca_ulthwain',[0,0,4722,8192])]:
        declared.require_inside(name,box,root=data)
    reg_path=MS/'register_r3/out/REGISTRATION.json'
    trace_path=HERE/'trace_r3/out/TRACE.json'
    reg,trace=read(reg_path),read(trace_path)
    assert reg['registration_supported'] and reg['trace_sha256']==digest(trace_path)
    assert reg['source_sha256']==trace['source_sha256']==digest(args.root/ART)
    assert {r['component_id'] for r in reg['components']}=={r['id'] for r in trace['components']}
    args.out.mkdir(exist_ok=True,parents=True)
    for name,filename in [('lp','MEGA_RIVERS.json'),('arisca_ulthwain','ARISCA_ULTHWAIN.json')]:
        subset={r['component_id'] for r in reg['components'] if r['sheet']==name}
        doc=assemble(name,reg['sheets'][name],trace,subset,args,data)
        doc.update(trace_sha256=digest(trace_path),registration_sha256=digest(reg_path))
        output(args.out/filename,doc)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
