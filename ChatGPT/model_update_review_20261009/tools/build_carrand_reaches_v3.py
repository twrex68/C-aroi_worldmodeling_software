"""Native bookkeeping reaches inside the approved Carrand water geography.

This is a bounded geometry adapter (v3 separates lake-side bookkeeping pockets), not a hydraulic or terrain producer.
No water footprint, physical level, lake bed or source control is changed.
"""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image, ImageDraw, ImageFont
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json

PROFILE = PKG/'profiles/carrand_reaches_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    paths = {k: ROOT/v['path'] for k,v in cfg['inputs'].items()}
    identities = {k: {'path': str(p.relative_to(ROOT)), **file_identity(p)} for k,p in paths.items()}
    for k,v in cfg['inputs'].items():
        if identities[k]['sha256'] != v['sha256']: raise ValueError('Input identity '+k)
    approval = load_json(paths['approval'])
    if not approval['approved']: raise ValueError('Falls geography not approved')
    for k in ('plate','control','topology_patch'):
        if file_identity(ROOT/approval[k]['path'])['sha256'] != approval[k]['sha256']:
            raise ValueError('Approved asset changed '+k)
    with np.load(paths['source_view'], allow_pickle=False) as a:
        water, land, cls, z = (a[k] for k in ('water_feature_id','land_final','cls','baseline_z'))
    with np.load(paths['patch'], allow_pickle=False) as a:
        wet, remove = a['wet_after'], a['remove_artificial_barrier']
    if wet.dtype != bool or not np.isin(land,(0,1)).all(): raise ValueError('Mask types')
    oy, ox = cfg['origin_yx']; h,w = water.shape
    gy = np.arange(h)[:,None]+oy; gx = np.arange(w)[None,:]+ox
    ya,yb,xa,xb = cfg['approach_analysis_bbox_y0_y1_x0_x1']
    approach = wet & (gy>=ya) & (gy<yb) & (gx>=xa) & (gx<xb)
    domain = (water==5) | approach | remove
    if np.any(domain & np.isin(water,(1,2,3,4))): raise ValueError('Named lake overlap')
    yy,xx = np.nonzero(domain); count = len(yy)
    if count > cfg['max_domain_cells']: raise ValueError('Declared domain cap')
    indices = np.full((h,w),-1,np.int32); indices[yy,xx] = np.arange(count,dtype=np.int32)
    world,frame = inv.geometry(load_json(paths['geometry_profile'])); t=frame.transform
    ny,nx = yy+oy,xx+ox
    lat = np.radians(t[3]+t[4]*nx+t[5]*ny); lon = np.radians(t[0]+t[1]*nx+t[2]*ny)
    dy = inv.length_km([[1600,4200],[1601,4200]],world,frame)
    dx = inv.length_km([[1600,4200],[1600,4201]],world,frame)
    clearance = ndi.distance_transform_edt(domain, sampling=(dy,dx))[domain]
    scale = float(np.median(clearance))
    # Eight-neighbour geometry; prohibit diagonal passage across a dry corner.
    rows=[]; cols=[]; distances=[]
    for sy,sx in ((0,1),(1,-1),(1,0),(1,1)):
        qy,qx = yy+sy,xx+sx
        valid=(qy>=0)&(qy<h)&(qx>=0)&(qx<w)
        src=np.flatnonzero(valid); qy,qx=qy[valid],qx[valid]
        valid=domain[qy,qx]
        if sy and sx: valid &= domain[yy[src],qx]&domain[qy,xx[src]]
        src=src[valid]; dst=indices[qy[valid],qx[valid]]
        a=np.sin((lat[dst]-lat[src])/2)**2+np.cos(lat[src])*np.cos(lat[dst])*np.sin((lon[dst]-lon[src])/2)**2
        ds=2*world.planet.radius_m*np.arcsin(np.sqrt(np.clip(a,0,1)))/1000
        rows.extend((src,dst)); cols.extend((dst,src)); distances.extend((ds,ds))
    rr=np.concatenate(rows); cc=np.concatenate(cols); ds=np.concatenate(distances)
    del rows,cols,distances
    penalty=1+(scale/np.maximum((clearance[rr]+clearance[cc])/2,min(dx,dy)))**2
    route_graph=coo_matrix((ds*penalty,(rr,cc)),shape=(count,count)).tocsr()
    metric_graph=coo_matrix((ds,(rr,cc)),shape=(count,count)).tocsr()
    del rr,cc,ds,penalty
    falls=load_json(paths['falls_control']); head=np.rint(falls['falls']['course_native_yx'][0]).astype(int)
    sink=int(indices[head[0]-oy,head[1]-ox])
    if sink<0: raise ValueError('Falls head outside water domain')
    cost,prev=dijkstra(route_graph,directed=True,indices=sink,return_predecessors=True)
    connected=np.isfinite(cost)
    disconnected=np.flatnonzero(~connected)
    # Keep edge fragments explicitly unresolved; never bridge a dry corner.
    disconnected_cells=[[int(ny[v]),int(nx[v])] for v in disconnected]
    fragments=np.zeros(domain.shape,bool); fragments[yy[disconnected],xx[disconnected]]=True
    fragment_labels,nfragment=ndi.label(fragments,structure=ndi.generate_binary_structure(2,1))
    pockets=[]
    for label in range(1,nfragment+1):
        fragment=fragment_labels==label
        contacts=ndi.binary_dilation(fragment,structure=ndi.generate_binary_structure(2,1))
        lake_codes=sorted(int(c) for c in np.unique(water[contacts]) if 1<=c<=4)
        if len(lake_codes)!=1 or not np.all(water[fragment]==5): raise ValueError('Unresolved non-lake water fragment')
        py,px=np.nonzero(fragment)
        pockets.append({'ownership_code':200+lake_codes[0],'lake_code':lake_codes[0],
            'native_cells_yx':[[int(y+oy),int(x+ox)] for y,x in zip(py,px)],
            'meaning':'Bookkeeping cut pixels in a dead-end lake-side bay; connected through the named lake, not directly to the northern corridor',
            'surface_binding':'same level as this individual lake; original mask code 5 retained'})
    ports={}; routes={}
    masks_cfg=load_json(paths['mask_profile'])
    for code,port in enumerate(masks_cfg['proposed_mouth_cuts'],1):
        sel=(water[yy,xx]==5)
        a,b=port['span']
        if port['axis']=='row': sel &= (ny==port['at'])&(nx>=a)&(nx<=b)
        else: sel &= (nx==port['at'])&(ny>=a)&(ny<=b)
        # Port is on the already approved bookkeeping section and touches its lake.
        contact=ndi.binary_dilation(water==code,structure=ndi.generate_binary_structure(2,1))
        candidates=np.flatnonzero(sel & contact[yy,xx])
        if not len(candidates): raise ValueError('No actual lake contact '+port['lake'])
        all_contact_count=len(candidates)
        candidates=candidates[connected[candidates]]
        if not len(candidates): raise ValueError('No approved lake mouth reaches falls')
        start=int(candidates[np.argmax(clearance[candidates])])
        path=[start]
        while path[-1]!=sink:
            nxt=int(prev[path[-1]])
            if nxt<0 or cost[nxt]>=cost[path[-1]]: raise ValueError('Non-descending routing cost')
            path.append(nxt)
            if len(path)>count: raise ValueError('Route cycle')
        ports[port['lake']]={'native_yx':[int(ny[start]),int(nx[start])],'code':code,'vertex':start,'full_section_contact_cells':all_contact_count,'through_channel_contact_cells':len(candidates)}
        routes[port['lake']]=path
    union=set(v for p in routes.values() for v in p)
    upstream={v:set() for v in union}
    for path in routes.values():
        for a,b in zip(path,path[1:]): upstream[b].add(a)
    junctions=sorted((v for v in union if len(upstream[v])>1),key=lambda v:(cost[v],v))
    names={sink:'falls_head',**{v:f'junction_{i+1}' for i,v in enumerate(junctions)}}
    for name,p in ports.items():
        if p['vertex'] in names: raise ValueError('Port on junction')
        names[p['vertex']]=name.rsplit('.',1)[-1]+'_port'
    endpoints=set(names); edges=[]
    for start in sorted(endpoints-{sink},key=lambda v:names[v]):
        chain=[start]
        while True:
            nxt=int(prev[chain[-1]]); chain.append(nxt)
            if nxt in endpoints: break
        coords=[[int(ny[v]),int(nx[v])] for v in chain]
        lengths=[inv.length_km([a,b],world,frame) for a,b in zip(coords,coords[1:])]
        edges.append({'code':len(edges)+1,'id':'cearoi.reach.northern.'+names[start]+'_to_'+names[nxt],
            'source':names[start],'destination':names[nxt],'course_native_yx':coords,
            'chainage_km':[0.,*np.cumsum(lengths).tolist()],'length_km':math.fsum(lengths),
            'kind':'canyon/lake corridor reach; internal pool subdivisions unresolved',
            'surface_profile_m':None,'bed_profile_m':None,'_chain':chain})
    if len(edges)!=len(names)-1: raise ValueError('Not a tree')
    spine_owner=np.zeros(count,np.uint8); spine_station=np.zeros(count,np.float64)
    for e in edges:
        for v,s in zip(e['_chain'][:-1],e['chainage_km'][:-1]):
            if spine_owner[v]: raise ValueError('Shared interior spine')
            spine_owner[v]=e['code']; spine_station[v]=s
    last=next(e for e in edges if e['destination']=='falls_head')
    spine_owner[sink]=last['code']; spine_station[sink]=last['length_km']
    if np.any(spine_owner[list(union)]==0): raise ValueError('Spine missing ownership')
    seeds=np.flatnonzero(spine_owner)
    off_distance,_,nearest=dijkstra(metric_graph,directed=True,indices=seeds,min_only=True,return_predecessors=True)
    if np.any(nearest[connected]<0): raise ValueError('Unassigned connected corridor')
    owner_nodes=np.full(count,255,np.uint8); owner_nodes[connected]=spine_owner[nearest[connected]]
    ownership=np.zeros((h,w),np.uint8); ownership[domain]=owner_nodes
    for pocket in pockets:
        for y,x in pocket['native_cells_yx']: ownership[y-oy,x-ox]=pocket['ownership_code']
    if np.any(ownership[domain]==255): raise ValueError('Unowned water after lake-side classification')
    factor=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*float(np.sinc(t[4]/360)*np.sinc(t[5]/360))
    areas=factor*np.cos(lat)/1e6
    dry=(land==1)&(water==0)&~remove&(cls==12)
    for e in edges:
        selected=ownership==e['code']; match=ownership[domain]==e['code']
        e['owned_cells']=int(match.sum()); e['area_km2']=float(np.sum(areas[match],dtype=np.float64))
        e['area_divided_by_guide_length_km']=e['area_km2']/e['length_km']
        e['width_note']='Area/guide-length summary of existing water footprint, not a measured cross-section or selected hydraulic width.'
        ring=ndi.binary_dilation(selected,structure=np.ones((3,3),bool),iterations=12)&dry
        vals=z[ring]
        e['historical_plain_ring']={'cells':int(len(vals)),'mean_m':float(np.mean(vals,dtype=np.float64)) if len(vals) else None,
            'p10_p50_p90_m':np.percentile(vals,[10,50,90]).tolist() if len(vals) else [],
            'meaning':'Unraised F80 context only; not bed or selected water elevation'}
        del e['_chain']
    bindings=load_json(paths['receiving_bindings']); primary=[]
    for fid,b in sorted(bindings['primary_bindings'].items()):
        if b['receiving_code']!=5: continue
        iy,ix=b['native_support_cell_yx']; v=int(indices[iy-oy,ix-ox])
        if v<0 or not connected[v]: raise ValueError('Corridor mouth outside connected domain')
        seed=int(nearest[v]); code=int(spine_owner[seed]); edge=edges[code-1]
        primary.append({'id':fid,'mouth_native_yx':b['mouth_native_yx'],'support_cell_yx':b['native_support_cell_yx'],
            'reach_id':edge['id'],'reach_code':code,'reference_station_km':float(spine_station[seed]),
            'water_path_distance_to_guide_km':float(off_distance[v]),'receiving_surface_m':None,
            'station_scope':'Nearest guide through water, no mouth movement; local side-pool profile still required'})
    if len(primary)!=6: raise ValueError('Corridor receiving root count')
    family={p['id']:p['reach_id'] for p in primary}
    descendant_counts={r:sum(f['root'] in family and family[f['root']]==r for f in bindings['features']) for r in set(family.values())}
    contract=load_json(paths['system_contract'])
    vertical={'lake_floor_m':500,'named_lake_levels_m':{l['id']:None for l in contract['lakes']},
        'channel_condition':'Upstream surface >= downstream surface; gradients and pool/riffle/falls allocation unresolved',
        'saral_condition':'Saral surface > Carrand surface for the approved downstream route; no arbitrary numerical gap imposed',
        'falls_head_nominal_m':400,'falls_head_authority':'R138/R139 approximate 400 m descent to sea level',
        'outlet_minimum_available_descent_m':100,
        'outlet_minimum_scope':'Lake floor 500 minus nominal falls head 400; total upstream corridor descent, not a prescribed linear grade',
        'no_common_lake_level':True,'ready_for_hydraulic_solve':False}
    payload=report.with_name('CARRAND_NORTHERN_REACHES_v1.npz')
    with payload.open('xb') as f: np.savez_compressed(f,reach_id=ownership,domain=domain,native_origin_yx=np.array([oy,ox],np.int32))
    out=report.with_name('CARRAND_NORTHERN_REACHES_v1.json')
    record={'schema':'carrand-native-reach-inventory-v1','geography_approval':cfg['inputs']['approval'],
        'scope':cfg['scope'],'identities':identities,'origin_yx':[oy,ox],
        'routing_method':{'neighbours':8,'no_dry_corner_crossing':True,'cost':'spherical edge km * (1 + (median domain clearance / mean edge clearance)^2)',
            'median_clearance_km':scale,'clearance_scope':'Local anisotropic raster approximation used only to guide a bookkeeping spine',
            'ownership':'Nearest spine by shortest in-water metric distance; junction cells belong to downstream reach'},
        'domain_cells':count,'lake_side_pockets':pockets,'lake_side_pocket_area_km2':float(np.sum(areas[~connected],dtype=np.float64)),
        'unresolved_fragment_cells':[],
        'original_connector_cells':int((water==5).sum()),'approach_cells_added':int((domain&(water!=5)).sum()),
        'ports':{k:{a:b for a,b in v.items() if a!='vertex'} for k,v in ports.items()},
        'nodes':{name:{'native_yx':[int(ny[v]),int(nx[v])],'surface_m':None} for v,name in names.items()},
        'reaches':edges,'receiving_roots':primary,'receiving_family_counts':descendant_counts,'vertical_constraints':vertical,
        'payload':{'path':str(payload.relative_to(ROOT)),**file_identity(payload)},
        'physical_terrain_modified':False,'water_footprint_modified':False,'internal_pools_resolved':False}
    write_new_json(out,record)
    plate=report.with_name('CARRAND_NORTHERN_REACHES_v1.png')
    render(water,wet,ownership,record,plate)
    for k,p in paths.items():
        if file_identity(p)['sha256']!=identities[k]['sha256']: raise ValueError('Source changed '+k)
    write_new_json(report,{'passed':True,'solve_ready':False,'domain_cells':count,'reaches':len(edges),'junctions':len(junctions),'lake_side_pocket_cells':len(disconnected),'unresolved_fragment_cells':0,
        'corridor_roots':len(primary),'corridor_family_features':sum(descendant_counts.values()),
        'lake_paths_km':{k:inv.length_km([[int(ny[v]),int(nx[v])] for v in path],world,frame) for k,path in routes.items()},
        'artifacts':{p.name:file_identity(p) for p in (payload,out,plate)},'scope':cfg['scope']})


def render(water,wet,owner,record,path):
    palette=[(88,148,180),(230,157,62),(136,96,177),(36,153,126),(198,100,102),(84,133,81),(122,126,197)]
    rgb=np.full((*water.shape,3),(232,226,211),np.uint8); rgb[wet]=(203,224,235)
    for code in (1,2,3): rgb[water==code]=[(57,131,188),(36,155,127),(126,102,183)][code-1]
    rgb[owner==201]=(57,131,188)
    rgb[owner==202]=(36,155,127)
    rgb[owner==203]=(126,102,183)
    for e in record['reaches']: rgb[owner==e['code']]=palette[(e['code']-1)%len(palette)]
    im=Image.new('RGB',(1770,1250),'white'); panel=Image.fromarray(rgb).resize((1280,980)); im.paste(panel,(35,135)); d=ImageDraw.Draw(im)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',29); f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); sm=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    d.text((35,25),'Carrand system | separate northern reaches within the approved geography',font=title,fill=(25,45,60))
    d.text((35,72),'Bookkeeping paths and ownership only. Lake levels, internal pools, beds and hydraulic grades remain unresolved.',font=f,fill=(80,90,95))
    oy,ox=record['origin_yx']
    def xy(p): return (35+p[1]-ox,135+p[0]-oy)
    for e in record['reaches']:
        line=[xy(p) for p in e['course_native_yx']]; d.line(line,fill='white',width=4); d.line(line,fill=(35,60,80),width=1)
        p=line[len(line)//2]; d.text((p[0]+5,p[1]-20),'R'+str(e['code']),font=f,fill=(20,30,40))
    for name,n in record['nodes'].items():
        x,y=xy(n['native_yx']); d.ellipse((x-4,y-4,x+4,y+4),fill=(155,25,45))
        label=name.replace('_',' '); d.text((x+9,y+4),label,font=sm,fill=(30,40,55))
    d.text((1340,140),'Measured guide lengths',font=f,fill=(25,45,60)); y=186
    for e in record['reaches']:
        d.rectangle((1340,y+3,1358,y+21),fill=palette[(e['code']-1)%len(palette)])
        d.text((1370,y),f"R{e['code']}   {e['length_km']:.1f} km",font=f,fill=(25,45,60))
        d.text((1340,y+29),e['source'].replace('_',' ')+' →',font=sm,fill=(55,65,75))
        d.text((1340,y+52),e['destination'].replace('_',' '),font=sm,fill=(55,65,75)); y+=98
    for line in ('6 northern receiving mouths bound','to local reaches; 867 family features.','','No common water surface imposed.','Colours divide the existing water.','They add no physical barriers.','','Falls: approved geography retained.','The removed strip stays open.','Brackish flow continues north.','','6 Carrand-side port pixels retain','their local Carrand level binding.'):
        d.text((1340,y),line,font=sm,fill=(35,55,65)); y+=26
    d.text((35,1145),'Paths follow native wet cells. Raster guide lengths are not survey-grade river distances or selected canyon centreline geometry.',font=sm,fill=(45,55,65))
    d.text((35,1180),'Broad corridor sections may contain individual pools and narrower reaches; those physical subdivisions remain to be resolved.',font=sm,fill=(45,55,65))
    im.save(path)


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
