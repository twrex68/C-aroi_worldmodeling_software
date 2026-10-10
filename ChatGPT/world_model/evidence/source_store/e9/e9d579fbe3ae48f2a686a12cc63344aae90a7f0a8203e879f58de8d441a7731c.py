"""Illustrative internal expansions and elevation families, on unchanged banks.

The accepted confluence marks constrain broad areas only. This adapter makes a
separate, unapproved guide tree for measuring profile alternatives. It neither
carves terrain nor turns a distance-to-bank core into a proven hydraulic lake.
"""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image,ImageDraw,ImageFont
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_pool_profile_study_v1.json'


def worker(report):
    cfg=load_json(PROFILE); inputs=cfg['inputs']
    for k,v in inputs.items():
        if file_identity(ROOT/v['path'])['sha256']!=v['sha256']: raise ValueError('Input '+k)
    read=lambda k:load_json(ROOT/inputs[k]['path'])
    approval=read('flow_approval'); flow=read('flow'); old=read('previous_inventory')
    if not approval['approved']: raise ValueError('Broad-flow approval absent')
    for a in (approval,read('falls_approval'),read('saral_approval')):
        for k in ('plate','control'):
            if file_identity(ROOT/a[k]['path'])['sha256']!=a[k]['sha256']: raise ValueError('Approved asset '+k)
    if file_identity(ROOT/old['payload']['path'])['sha256']!=old['payload']['sha256']: raise ValueError('Historical domain identity')
    with np.load(ROOT/inputs['source_view']['path'],allow_pickle=False) as a: water=a['water_feature_id']
    with np.load(ROOT/inputs['outlet_patch']['path'],allow_pickle=False) as a: wet=a['wet_after']
    # Reuse domain and lake-side exceptions only, never superseded ownership or spines.
    with np.load(ROOT/old['payload']['path'],allow_pickle=False) as a: domain=a['domain'].copy()
    pockets=old['lake_side_pockets']
    oy,ox=cfg['origin_yx']; h,w=water.shape
    for p in pockets:
        for y,x in p['native_cells_yx']: domain[y-oy,x-ox]=False
    yy,xx=np.nonzero(domain); ny,nx=yy+oy,xx+ox; count=len(yy)
    index=np.full(domain.shape,-1,np.int32); index[domain]=np.arange(count,dtype=np.int32)
    world,frame=inv.geometry(read('geometry')); t=frame.transform
    lat=np.radians(t[3]+t[4]*nx+t[5]*ny); lon=np.radians(t[0]+t[1]*nx+t[2]*ny)
    dy=inv.length_km([[1700,4250],[1701,4250]],world,frame)
    dx=inv.length_km([[1700,4250],[1700,4251]],world,frame)
    # Full wet geography avoids inventing narrow necks at bookkeeping lake cuts.
    clear=ndi.distance_transform_edt(wet,sampling=(dy,dx)); clearance=clear[domain]
    rows=[];cols=[];weights=[]
    for sy,sx in ((0,1),(1,-1),(1,0),(1,1)):
        qy,qx=yy+sy,xx+sx; ok=(qy>=0)&(qy<h)&(qx>=0)&(qx<w)
        src=np.flatnonzero(ok);qy,qx=qy[ok],qx[ok]; ok=domain[qy,qx]
        if sy and sx: ok &= domain[yy[src],qx]&domain[qy,xx[src]]
        src=src[ok];dst=index[qy[ok],qx[ok]]
        a=np.sin((lat[dst]-lat[src])/2)**2+np.cos(lat[src])*np.cos(lat[dst])*np.sin((lon[dst]-lon[src])/2)**2
        ds=2*world.planet.radius_m*np.arcsin(np.sqrt(np.clip(a,0,1)))/1000
        rows.extend((src,dst));cols.extend((dst,src));weights.extend((ds,ds))
    rr=np.concatenate(rows);cc=np.concatenate(cols);dd=np.concatenate(weights)
    del rows,cols,weights
    penalty=1+(np.median(clearance)/np.maximum((clearance[rr]+clearance[cc])/2,min(dx,dy)))**2
    graph=coo_matrix((dd*penalty,(rr,cc)),shape=(count,count)).tocsr()
    metric=coo_matrix((dd,(rr,cc)),shape=(count,count)).tocsr()
    del rr,cc,dd,penalty
    falls=load_json(ROOT/read('falls_approval')['control']['path'])
    head=np.rint(falls['falls']['course_native_yx'][0]).astype(int); sink=int(index[head[0]-oy,head[1]-ox])
    if sink<0: raise ValueError('Falls outside domain')
    areas={};anchors={}
    for name,src in flow['confluence_areas'].items():
        cy,cx=src['approximate_native_locator_yx']; distance=np.hypot((ny-cy)*dy,(nx-cx)*dx)
        area=distance<=cfg['design_search_radius_km']; candidates=np.flatnonzero(area)
        areas[name]=area; anchors[name]=int(candidates[np.argmax(clearance[candidates])])
    A='wuran_osul_confluence'; B='carrand_main_confluence'
    # Add paths into an existing tree only through the designated broad study area.
    parent={}; tree={sink}
    def attach(start,target_mask):
        targets=np.array(sorted(v for v in tree if target_mask[v]),np.int32)
        if not len(targets): raise ValueError('No allowed attachment')
        allowed=np.ones(count,bool)
        for v in tree:
            if not target_mask[v]: allowed[v]=False
        ids=np.flatnonzero(allowed); reverse=np.full(count,-1,np.int32);reverse[ids]=np.arange(len(ids))
        sub=graph[ids][:,ids]
        _,prev,_=dijkstra(sub,directed=True,indices=reverse[targets],min_only=True,return_predecessors=True)
        cur=start; chain=[cur]
        while cur not in tree:
            p=int(prev[reverse[cur]])
            if p<0: raise ValueError('No constrained water path')
            nxt=int(ids[p]);parent[cur]=nxt;chain.append(nxt);cur=nxt
            if len(chain)>count: raise ValueError('Path cycle')
        tree.update(chain)
    allow_sink=np.zeros(count,bool);allow_sink[sink]=True
    attach(anchors[B],allow_sink);attach(anchors[A],areas[B])
    ports={}
    for lake in ('wuran','osul','carrand'):
        entry=old['ports']['cearoi.lake.'+lake];y,x=entry['native_yx'];v=int(index[y-oy,x-ox])
        if v<0: raise ValueError('Port outside water')
        ports[lake]=v;attach(v,areas[B if lake=='carrand' else A])
    routes={}; used={sink};upstream={}
    for lake,start in ports.items():
        path=[start]
        while path[-1]!=sink:
            path.append(parent[path[-1]])
            if len(path)>count: raise ValueError('Cycle')
        routes[lake]=path;used.update(path)
        for a,b in zip(path,path[1:]):upstream.setdefault(b,set()).add(a)
    junctions=[v for v in used if len(upstream.get(v,()))>1]
    common_wo=set(routes['wuran'])&set(routes['osul'])
    ja=next(v for v in routes['wuran'] if v in common_wo)
    jb=next(v for v in routes['carrand'] if v in common_wo)
    if set(junctions)!={ja,jb} or ja==jb or not areas[A][ja] or not areas[B][jb]: raise ValueError('Broad confluence topology')
    names={sink:'falls_head',ja:A,jb:B,**{v:k for k,v in ports.items()}}
    edges=[]
    for start in sorted(set(names)-{sink},key=lambda v:names[v]):
        chain=[start]
        while True:
            nxt=parent[chain[-1]];chain.append(nxt)
            if nxt in names: break
        coords=[[int(ny[v]),int(nx[v])] for v in chain]
        ds=np.array([inv.length_km([a,b],world,frame) for a,b in zip(coords,coords[1:])])
        edges.append({'source':names[start],'destination':names[nxt],'course_native_yx':coords,
            'chainage_km':[0.,*np.cumsum(ds).tolist()],'length_km':float(ds.sum()),'_chain':chain,'_ds':ds})
    # Identify broad cores; these are morphology hypotheses, not impoundment boundaries.
    labels,n=ndi.label(domain&(clear>=cfg['morphology_radius_km']),structure=ndi.generate_binary_structure(2,1))
    parts=[]
    for i,sl in enumerate(ndi.find_objects(labels),1):
        if sl is None: continue
        py,px=np.nonzero(labels[sl]==i)
        if len(py)<cfg['minimum_core_cells']:continue
        py+=sl[0].start;px+=sl[1].start
        parts.append((i,py,px))
    big=max(parts,key=lambda p:len(p[1])); others=sorted((p for p in parts if p[0]!=big[0]),key=lambda p:-float(p[1].mean()))
    ordered=[big,*others];seed_code=np.zeros(count,np.uint8);cores=[]
    area_factor=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*float(np.sinc(t[4]/360)*np.sinc(t[5]/360))/1e6
    cell_area=area_factor*np.cos(lat)
    for code,(_,py,px) in enumerate(ordered,10):
        vv=index[py,px];seed_code[vv]=code
        core={'code':code,'id':'northern_continuum' if code==10 else 'carrand_expansion_'+str(code-10),
            'display_label':'N' if code==10 else 'C'+str(code-10),'core_cells':len(py),
            'centroid_native_yx':[float(py.mean()+oy),float(px.mean()+ox)],
            'core_area_km2':float(cell_area[vv].sum()),'maximum_bank_clearance_km':float(clear[py,px].max()),
            'physical_lake_proven':False,'water_surface_m':None,'bed_m':None}
        core['threshold_survival']={str(r):int((clear[py,px]>=r).sum()) for r in cfg['sensitivity_radii_km']}
        cores.append(core)
    seeds=np.flatnonzero(seed_code)
    dist,_,near=dijkstra(metric,indices=seeds,directed=True,min_only=True,return_predecessors=True)
    pool_nodes=np.zeros(count,np.uint8);valid=dist<=cfg['morphology_radius_km'];pool_nodes[valid]=seed_code[near[valid]]
    zones=np.zeros(domain.shape,np.uint8);zones[domain]=pool_nodes
    for c in cores:
        match=pool_nodes==c['code'];c['zone_cells']=int(match.sum());c['zone_area_km2']=float(cell_area[match].sum())
    # Piecewise gentle-through-expansion profile hypothesis. All grades stay positive.
    gf=np.where(pool_nodes>=11,cfg['pool_gradient_factor'],1.)
    weighted_to_falls={sink:0.};length_to_falls={sink:0.}
    for path in routes.values():
        for v,nxt in reversed(list(zip(path,path[1:]))):
            length=inv.length_km([[int(ny[v]),int(nx[v])],[int(ny[nxt]),int(nx[nxt])]],world,frame)
            weighted_to_falls[v]=weighted_to_falls[nxt]+length*(gf[v]+gf[nxt])/2
            length_to_falls[v]=length_to_falls[nxt]+length
    base=(cfg['minimum_named_lake_m']-cfg['nominal_falls_head_m'])/min(weighted_to_falls[v] for v in ports.values())
    saral=load_json(ROOT/read('saral_approval')['control']['path']); main=next(f for f in saral['features'] if f['id']=='saral.main')
    coord_key=next(k for k in main if k.startswith('course')); saral_length=inv.length_km(main[coord_key],world,frame)
    relief={r['name'].lower():r for r in read('relief')['lakes']};scenarios=[]
    for multiplier in cfg['gradient_multipliers']:
        slope=base*multiplier;levels={name:cfg['nominal_falls_head_m']+slope*weighted_to_falls[v] for v,name in names.items()}
        levels['saral']=levels['carrand']+slope*saral_length
        lakes={}
        for name in ('carrand','wuran','osul','saral'):
            plain=relief[name]['plain_class12_ring'];required=levels[name]+cfg['plain_mean_above_lake_m']
            lakes[name]={'surface_m':levels[name],'required_surrounding_plain_mean_m':required,
                'plain_mean_raise_from_F80_m':required-plain['mean_m'],
                'uniform_translation_shore_deficit_m':max(0.,plain['mean_m']-cfg['plain_mean_above_lake_m']-relief[name]['shore']['minimum_m'])}
        scenarios.append({'multiplier':multiplier,'connecting_reach_gradient_m_per_km':slope,
            'expansion_gradient_factor':cfg['pool_gradient_factor'],'node_surface_m':levels,'lakes':lakes,
            'selected':False,'meaning':'Illustrative design family, not a probability interval or hydraulic result'})
    for e in edges:
        chain=e.pop('_chain');ds=e.pop('_ds');e['grade_weight']=[float(gf[v]) for v in chain]
        e['weighted_length_km']=float(np.sum(ds*(gf[chain[:-1]]+gf[chain[1:]])/2))
        e['scenario_profiles_m']=[[cfg['nominal_falls_head_m']+s['connecting_reach_gradient_m_per_km']*weighted_to_falls[v] for v in chain] for s in scenarios]
    bindings=read('receiving_bindings');mouths=[]
    for fid,b in sorted(bindings['primary_bindings'].items()):
        if b['receiving_code']!=5:continue
        y,x=b['native_support_cell_yx'];v=int(index[y-oy,x-ox])
        if v<0:raise ValueError('Receiver outside open corridor')
        mouths.append({'id':fid,'mouth_native_yx':b['mouth_native_yx'],'support_cell_yx':b['native_support_cell_yx'],
            'depth_below_receiving_m':b['depth_below_receiving_m'],'local_feature_id':'cearoi.carrand.receiving_bay.'+fid,
            'morphology_zone_code':int(pool_nodes[v]),'receiving_surface_m':None,'resolved_mouth_abs_m':None,
            'rule':'Own local receiving datum required; no transfer of a distant guide height into this side bay'})
    family=sum(f['root'] in {r['id'] for r in mouths} for f in bindings['features'])
    out=report.with_name('CARRAND_POOL_PROFILE_STUDY_v1.json');payload=out.with_suffix('.npz')
    with payload.open('xb') as f:np.savez_compressed(f,pool_zone=zones,domain=domain,bank_clearance_km=clear.astype(np.float32),native_origin_yx=np.array([oy,ox],np.int32))
    record={'schema':'carrand-pool-profile-study-v1','inputs':inputs,'scope':cfg['scope'],
        'approval_scope':'Only the prior broad-flow and geography assets are accepted. This new study is unselected.',
        'design_hypotheses':{k:cfg[k] for k in ('design_search_radius_km','search_scope','morphology_radius_km','minimum_core_cells','sensitivity_radii_km','pool_gradient_factor','gradient_multipliers','nominal_falls_head_m','minimum_named_lake_m','plain_mean_above_lake_m')},
        'morphology_method':'25 km bank-clearance cores in full wet geography; four-neighbour components of >=30 native cells. Expand through water by <=25 km using an eight-neighbour spherical metric with no dry-corner crossings. Boundaries are analysis zones, not new banks, dams or equal-level pools.',
        'clearance_sampling_km':[dy,dx],'domain_cells':count,'lake_side_pockets':pockets,'cores':cores,
        'guide_method':'Prefer wide existing water. Attach Wuran and Osul inside the western study neighborhood, then Carrand inside the eastern one. These neighborhoods and routes are design hypotheses, not author boundaries or fixed currents.',
        'nodes':{name:{'native_yx':[int(ny[v]),int(nx[v])],'approved_exact_point':False,'distance_to_falls_km':length_to_falls[v]} for v,name in names.items()},
        'reaches':edges,'scenarios':scenarios,'saral_course_km':saral_length,
        'profile_method':'At falls head use nominal 400 m. A single positive base gradient puts the lowest independently computed lake at 500 m; compare 1x, 1.5x, 2x. Gradient in the five Carrand expansion zones is 0.2x connecting-reach gradient. Saral uses the connecting gradient over its approved course. No lake-to-lake staircase is imposed.',
        'receiving_roots':mouths,'family_features_preserved':family,
        'plain_support_rule':'Each candidate lake needs its own surrounding plain mean at lake+35 m and plain floor >=500 m. Mean shifts are requirements, not built terrain. Low shores require regional grading; uniform lift cannot cure their relative deficits.',
        'falls_detail':'Nominal 400 m is a profile anchor only. Local estuary datum and exact five drops remain unresolved; approved falls geography is unchanged.',
        'payload':{'path':payload.relative_to(ROOT).as_posix(),**file_identity(payload)},
        'selected_scenario':None,'exact_current_geometry_approved':False,'physical_terrain_modified':False,'water_footprint_modified':False,'solve_ready':False}
    write_new_json(out,record)
    plate=report.with_name('CARRAND_POOL_PROFILE_STUDY_v1.png');render(water,wet,zones,record,plate)
    for k,v in inputs.items():
        if file_identity(ROOT/v['path'])['sha256']!=v['sha256']:raise ValueError('Source changed '+k)
    write_new_json(report,{'passed':True,'solve_ready':False,'domain_cells':count,'cores':len(cores),'reaches':len(edges),
        'lake_levels_m':[{k:round(v['surface_m'],2) for k,v in s['lakes'].items()} for s in scenarios],
        'artifacts':{p.name:file_identity(p) for p in (payload,out,plate)}})


def render(water,wet,zones,r,path):
    im=Image.new('RGB',(1850,1660),'white');d=ImageDraw.Draw(im)
    bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    ink=(27,48,63);muted=(78,89,98);teal=(65,146,157)
    d.text((35,25),'Carrand | internal water expanses and elevation alternatives',font=bold(31),fill=ink)
    d.text((35,75),'DESIGN STUDY  •  Existing banks and accepted broad flow retained  •  New levels are illustrative and unselected',font=font(21),fill=muted)
    rgb=np.full((*water.shape,3),(234,229,214),np.uint8);rgb[wet]=(199,220,231)
    for code,col in {1:(57,131,188),2:(36,155,127),3:(126,102,183),5:(123,181,189)}.items():rgb[water==code]=col
    rgb[zones==10]=(92,164,175);rgb[zones>=11]=(48,118,153)
    im.paste(Image.fromarray(rgb),(35,135));d=ImageDraw.Draw(im)
    xy=lambda yx:(35+yx[1]-3400,135+yx[0]-1180)
    for label,pos in (('Wuran',(240,510)),('Osul',(570,280)),('Carrand',(90,1055))):d.text(pos,label,font=bold(28),fill=ink)
    flow=load_json(ROOT/r['inputs']['flow']['path'])
    for name,label in (('wuran_osul_confluence','A'),('carrand_main_confluence','B')):
        p=xy(flow['confluence_areas'][name]['approximate_native_locator_yx']);x,y=p
        for st in range(0,360,45):d.arc((x-22,y-19,x+22,y+19),st,st+27,fill=(164,40,57),width=3)
        d.text((x-8,y-13),label,font=bold(21),fill=(135,25,45))
    for c in r['cores'][1:]:
        x,y=xy(c['centroid_native_yx']);d.line([(x-8,y),(x-87,y)],fill=ink,width=2)
        d.rounded_rectangle((x-134,y-16,x-91,y+15),radius=5,fill='white')
        d.text((x-129,y-14),c['display_label'],font=bold(21),fill=ink)
    def arrow(a,b):
        x,y=xy(a);u,v=xy(b);l=math.hypot(u-x,v-y);vx,vy=(u-x)/l,(v-y)/l
        bx,by=u-15*vx,v-15*vy;d.line([(x,y),(bx,by)],fill='white',width=5)
        d.polygon([(u,v),(bx-7*vy,by+7*vx),(bx+7*vy,by-7*vx)],fill='white')
    for a,b in (([1731,4060],[1726,4160]),([1620,4210],[1660,4230]),([1680,4275],[1669,4321]),([1850,4365],[1795,4360]),([1726,4360],[1680,4350]),([1638,4380],[1592,4450]),([1566,4510],[1569,4580])):arrow(a,b)
    for i,m in enumerate(r['receiving_roots'],1):
        x,y=xy(m['mouth_native_yx']);d.rectangle((x-4,y-4,x+4,y+4),fill='white',outline=ink,width=1)
    d.text((1340,145),'A continuous northern water body',font=bold(22),fill=ink)
    lines=['Wuran + Osul combine near A;','their flow meets Carrand near B,','then turns toward the approved falls.','','No new divider between A and B.','The broad northern water can retain','a downstream water-surface gradient.','','C1–C5: Carrand-side expansions','These widenings come from the banks.','Their boundaries are study zones;','they do not prove flat hydraulic lakes.','','Gentler flow profiles within C1–C5','are explored below. Intervening reaches','take a larger share of the descent.','','White squares: six exact valley mouths.','Each still needs its own local datum.','No distant centreline level is copied.','','The removed barrier remains open.','Beyond the falls, brackish flow turns','northward toward the sea.']
    y=189
    for line in lines:d.text((1340,y),line,font=font(19),fill=ink);y+=29
    d.text((1340,980),'Morphology sensitivity',font=bold(21),fill=ink)
    for j,line in enumerate(('C1–C5 emerge at a 25 km core radius.','At 20 km some expansions merge;','at 30 km most small cores disappear.','This is design support, not bathymetry.')):d.text((1340,1014+j*25),line,font=font(17),fill=muted)
    d.line((35,1143,1815,1143),fill=(207,216,219),width=2)
    d.text((35,1165),'Three elevation families to compare',font=bold(24),fill=ink)
    d.text((35,1203),'Metres above mean sea level; rounded for review.',font=font(18),fill=muted)
    cols=[35,220,350,480]; y=1244
    for x,label in zip(cols,['Lake','Lower','Middle','Higher']):d.text((x,y),label,font=bold(20),fill=ink)
    for row,name in enumerate(('carrand','wuran','osul','saral')):
        y=1285+row*40;d.text((35,y),name.title(),font=font(21),fill=ink)
        for x,s in zip(cols[1:],r['scenarios']):d.text((x,y),str(int(5*round(s['lakes'][name]['surface_m']/5))),font=bold(21),fill=ink)
    for j,line in enumerate(('Each lake is calculated separately. Saral stays above Carrand.','The 500 m floor sets the lower family; the other families raise the gradient.','Every level also needs its own surrounding plain mean about 35 m higher.','These are design comparisons, not uncertainty bounds or selected elevations.')):d.text((35,1463+j*27),line,font=font(17),fill=muted)
    # Plot the middle family on remaining connecting-course distance to the falls.
    x0,y0,x1,y1=720,1248,1780,1495; middle=r['scenarios'][1]
    xmax=max(n['distance_to_falls_km'] for n in r['nodes'].values())
    ymax=math.ceil(max(middle['node_surface_m'][k] for k in ('carrand','wuran','osul'))/100)*100
    plot=lambda km,z:(x1-km/xmax*(x1-x0),y1-(z-400)/(ymax-400)*(y1-y0))
    for z in range(400,ymax+1,100):
        _,py=plot(0,z);d.line((x0,py,x1,py),fill=(222,229,232));d.text((x0-43,py-9),str(z),font=font(15),fill=muted)
    colours={'carrand':(43,118,179),'wuran':(24,148,114),'osul':(126,102,183)}
    for e in r['reaches']:
        dist=r['nodes'][e['source']]['distance_to_falls_km'];pts=[plot(dist-s,z) for s,z in zip(e['chainage_km'],e['scenario_profiles_m'][1])]
        d.line(pts,fill=colours.get(e['source'],teal),width=4)
    for name,shift in (('carrand',(0,-26)),('wuran',(-48,-24)),('osul',(-27,-26))):
        px,py=plot(r['nodes'][name]['distance_to_falls_km'],middle['node_surface_m'][name]);d.text((px+shift[0],py+shift[1]),name.title(),font=bold(18),fill=colours[name])
    d.text((900,1170),'Middle family: conceptual longitudinal profiles',font=bold(22),fill=ink)
    d.text((905,1205),'Gentler through expansions; steeper between them.',font=font(18),fill=muted)
    for frac in (0,.25,.5,.75,1):
        km=xmax*frac;px,_=plot(km,400);d.text((px-18,y1+8),str(int(50*round(km/50))),font=font(15),fill=muted)
    d.text((980,1530),'Approximate connecting-course kilometres remaining to falls',font=font(16),fill=muted)
    d.text((1570,1463),'Falls head ~400 m',font=bold(17),fill=ink)
    d.text((35,1604),'Approved geography remains unchanged. Banks, beds, local tailwater and receiving levels must be fitted before any physical run.',font=font(19),fill=ink)
    im.save(path)


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
