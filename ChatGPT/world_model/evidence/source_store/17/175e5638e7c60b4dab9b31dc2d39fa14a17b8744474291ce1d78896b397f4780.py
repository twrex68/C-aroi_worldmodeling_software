"""Apply the author's barrier correction to a separate native topology patch.

Rebuilds the review map from source arrays; does not edit the author's image,
overwrite F80, assign a bed or solve salinity/hydraulics.
"""
from collections import deque
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image,ImageDraw,ImageFont
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_outlet_correction_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    paths={k:ROOT/cfg[k] for k in ('author_image','base_plate','base_control','source_view','mask','geometry_profile')}
    identities={k:{'path':str(p),**file_identity(p)} for k,p in paths.items()}
    for k in paths:
        if k+'_sha256' in cfg and identities[k]['sha256']!=cfg[k+'_sha256']: raise ValueError('Input hash '+k)
    # The corrected screenshot is the exact exported base plus the author's ink.
    with Image.open(paths['author_image']) as im: marked=np.asarray(im.convert('RGB'))
    with Image.open(paths['base_plate']) as im: base=np.asarray(im.convert('RGB'))
    if marked.shape!=base.shape: raise ValueError('Correction image size changed; registration required')
    x0,y0,x1,y1=cfg['black_annotation_search_px']
    diff=np.max(np.abs(marked.astype(np.int16)-base.astype(np.int16)),axis=2)
    outside=np.ones(diff.shape,bool); outside[y0:y1,x0:x1]=False
    unchanged=float(np.mean(diff[outside]==0))
    if unchanged!=1.: raise ValueError('Pixels outside annotation search region changed')
    black=(np.max(marked[y0:y1,x0:x1],axis=2)<cfg['black_max_rgb'])&(diff[y0:y1,x0:x1]>cfg['minimum_pixel_change'])
    yy,xx=np.nonzero(black)
    if len(yy)<100: raise ValueError('Insufficient author ink')
    ink_bbox=[int(xx.min()+x0),int(yy.min()+y0),int(xx.max()+x0),int(yy.max()+y0)]
    panel=cfg['base_detail_panel']; pu,pv=panel['pixel_origin_xy']; ny,nx=panel['native_origin_yx']; scale=panel['pixels_per_native_cell']
    bx0=nx+(ink_bbox[0]-pu)/scale; by0=ny+(ink_bbox[1]-pv)/scale
    bx1=nx+(ink_bbox[2]-pu)/scale; by1=ny+(ink_bbox[3]-pv)/scale
    del marked,base,diff,outside,black
    with np.load(paths['source_view'],allow_pickle=False) as a:
        land=a['land_final']; water=a['water_feature_id']; z=a['baseline_z']; cls=a['cls']
    if not np.isin(land,(0,1)).all(): raise ValueError('Land mask is not binary')
    land=land.astype(bool)
    oy,ox=cfg['source_view_origin_yx']; wet_before=(~land)|(water>0)
    remove=np.zeros(land.shape,bool); row_spans=[]
    # A marked strip row is bounded by actual freshwater on its west and actual
    # downstream water on its east. Only dry cells between those bankside waters
    # are removed; unmarked/natural banks and all existing wet cells are preserved.
    for y in range(math.ceil(by0),math.floor(by1)+1):
        ry=y-oy; a=math.ceil(bx0)-ox; b=math.floor(bx1)-ox+1
        fresh=np.flatnonzero(water[ry,a:b]==5)+a
        if not len(fresh): continue
        left=int(fresh[-1]); right_candidates=np.flatnonzero(~land[ry,left+1:b])+left+1
        if not len(right_candidates): continue
        right=int(right_candidates[0]); span=slice(left+1,right)
        if right<=left+1 or not np.all(land[ry,span]&(water[ry,span]==0)): continue
        remove[ry,span]=True
        row_spans.append(dict(y=y,west_water_x=left+ox,east_water_x=right+ox,removed_columns=list(range(left+1+ox,right+ox))))
    if not remove.any() or set(np.unique(cls[remove]))!={12}: raise ValueError('Barrier extraction: '+str({'cells':int(remove.sum()),'classes':np.unique(cls[remove]).tolist(),'annotation_native':[by0,by1,bx0,bx1],'spans':row_spans[:2]}))
    wet_after=wet_before|remove
    control=load_json(paths['base_control']); start=np.rint(control['approach_native_yx'][0]).astype(int)-[oy,ox]
    foot=np.rint(control['falls_course_native_yx'][-1]).astype(int)-[oy,ox]
    head=np.rint(control['falls_course_native_yx'][0]).astype(int)-[oy,ox]
    structure=ndi.generate_binary_structure(2,1)
    before_labels,_=ndi.label(wet_before,structure); before_connected=bool(before_labels[tuple(start)]==before_labels[tuple(foot)])
    del before_labels
    labels,_=ndi.label(wet_after,structure); channel_label=int(labels[tuple(start)])
    after_connected=channel_label>0 and int(labels[tuple(foot)])==channel_label and int(labels[tuple(head)])==channel_label
    if before_connected or not after_connected: raise ValueError('Before/after barrier topology not established')
    # A water-only monotone-north guide, explicitly not a current or salinity solve.
    goal_y=cfg['north_route_exit_native_row']-oy
    ya,yb,xa,xb=cfg['north_route_bbox_y0_y1_x0_x1']; min_x=int(foot[1])
    parent={tuple(foot):None}; queue=deque([tuple(foot)]); goal=None
    while queue:
        p=queue.popleft()
        if p[0]==goal_y: goal=p; break
        for dy,dx in ((-1,0),(0,1),(0,-1)):
            q=(p[0]+dy,p[1]+dx)
            if not (ya-oy<=q[0]<yb-oy and max(xa-ox,min_x)<=q[1]<xb-ox): continue
            if q not in parent and wet_after[q] and not land[q]: parent[q]=p; queue.append(q)
    if goal is None: raise ValueError('No water-only northward route in measured source support')
    route=[]; p=goal
    while p is not None: route.append([p[0]+oy,p[1]+ox]); p=parent[p]
    route=np.array(route[::-1],int)
    del parent,queue,labels
    ry,rx=np.nonzero(remove)
    # Exact area of the removed native cells, with the established affine formula.
    world,frame=inv.geometry(load_json(paths['geometry_profile'])); t=frame.transform
    factor=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*np.sinc(t[4]/360)*np.sinc(t[5]/360)
    phi=t[3]+t[4]*(rx+ox)+t[5]*(ry+oy)
    area=math.fsum((factor*np.cos(np.radians(phi))).tolist())/1e6
    patch=report.with_name('CARRAND_OUTLET_TOPOLOGY_PATCH_v1.npz')
    with patch.open('xb') as f:
        np.savez_compressed(f,remove_artificial_barrier=remove,wet_after=wet_after,
            _meta=np.array('Native origin [1180,3400]. Author-directed removal of marked retaining strip only. Wet connectivity is not a shared lake surface. No elevation, bed or salinity field.'))
    export=report.with_name('CARRAND_OUTLET_CORRECTED_v1.json')
    corrected=dict(schema='carrand-outlet-corrected-v1',_meta=cfg['patch_scope'],author_instruction=cfg['instruction'],
        author_image_identity=identities['author_image'],review_status='Author outlet concept accepted with explicit barrier removal and northward-estuary correction; this is the confirmation copy',
        registration=dict(base_plate_identity=identities['base_plate'],unchanged_pixel_share_outside_mark=unchanged,annotation_pixels=int(len(yy)),
            annotation_pixel_bbox_xyxy=ink_bbox,annotation_native_bbox_y0_y1_x0_x1=[by0,by1,bx0,bx1],panel=panel),
        patch=dict(path=str(patch.relative_to(ROOT)),identity=file_identity(patch),native_origin_yx=[oy,ox],shape=list(remove.shape),
            removed_cells=int(remove.sum()),removed_area_km2=area,removed_bbox_y0_y1_x0_x1=[int(ry.min()+oy),int(ry.max()+oy+1),int(rx.min()+ox),int(rx.max()+ox+1)],row_spans=row_spans),
        topology=dict(before_freshwater_downstream_connected=before_connected,after_connected=after_connected,connection_kind='open flowing channel; no retaining barrier',
            terminal_sequence=['northern canyon/lake system','freshwater approach','five falls in accepted site','brackish reach','sea to the north'],
            freshwater_source_native_yx=(start+[oy,ox]).tolist(),falls_head_native_yx=(head+[oy,ox]).tolist(),falls_foot_native_yx=(foot+[oy,ox]).tolist(),
            northward_water_only_guide_native_yx=route.tolist(),guide_semantics='One witnessed northward connection through existing downstream water; not a fixed current, river width or salt front'),
        falls=dict(source_control_identity=identities['base_control'],course_native_yx=control['falls_course_native_yx'],steps=control['steps'],registered_bbox=control['registered_bbox'],
            layout_status='Five-step arrangement and red-box location accepted; exact numeric drops/stations remain design values',physical_width_m=None),
        salinity=dict(sequence=['freshwater','brackish','marine'],direction='north downstream of falls',concentrations=None,mixing_extent=None,tides=None,display_fade='Qualitative diagram only; no salinity raster or numeric mixing law'),
        stage_integration=dict(original_terrain_modified=False,original_partition_modified=False,pilot_wet_topology_patch_written=True,
            physical_terrain_ready=False,required='Apply patch through repaired terrain/mask producers, with falls/grades and receiving-water routing; never restore the old retaining strip.'))
    write_new_json(export,corrected)
    # Regenerate a cartographic confirmation from model arrays and the saved patch.
    im=Image.new('RGB',(1800,1270),'white'); d=ImageDraw.Draw(im)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',31); f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22); sm=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    d.text((65,22),'Carrand outlet | open channel, falls, northward estuary',font=title,fill=(25,45,62))
    d.text((65,68),'AUTHOR CORRECTION APPLIED: the retaining barrier is removed across its full marked channel span.',font=f,fill=(24,119,103))
    colors={1:(53,128,189),2:(30,158,132),3:(122,103,184),4:(54,165,193),5:(79,172,194),6:(212,165,123)}
    with np.load(paths['mask'],allow_pickle=False) as a: whole=a['water_feature_id']
    rgb=np.full((*whole.shape,3),(232,225,208),np.uint8)
    for k,c in colors.items(): rgb[whole==k]=c
    im.paste(Image.fromarray(rgb).resize((745,622)),(65,150)); del whole,rgb
    def overview(p): return (65+(p[1]-2100)*745/2760,150+(p[0]-1120)*622/2304)
    approval=load_json(PKG/'profiles/saral_connection_approval_v1.json'); saral=load_json(ROOT/approval['control']['path'])
    line=next(a['course_native_yx'] for a in saral['features'] if a['id']=='saral.main'); d.line([overview(p) for p in line],fill=(24,88,116),width=3)
    for name,p in [('Carrand',[2636,3896]),('Wuran',[1596,3724]),('Osul',[1404,4060]),('Saral',[2428,2372])]:
        u,v=overview(p); d.text((u+5,v-25),name,font=f,fill=(15,29,40))
    d.rectangle((*overview([ya,xa]),*overview([yb,xb])),outline=(174,29,34),width=3)
    d.text((65,114),'Four individual lakes within one connected system',font=f,fill=(25,45,62))
    cut=(slice(ya-oy,yb-oy),slice(xa-ox,xb-ox)); ll=land[cut]; zz=z[cut]; wet=wet_after[cut]; original=water[cut]
    rgb=np.empty((*wet.shape,3),np.uint8); rgb[:]=(155,201,226)
    shade=np.clip(232-zz/16,100,232).astype(int)
    for k,off in enumerate((0,-4,-18)): rgb[:,:,k][~wet]=(shade+off).clip(0,255)[~wet]
    # Qualitative colour only: freshwater to the falls, then brackish fading north.
    gy,gx=np.indices(wet.shape); gy=gy+ya; gx=gx+xa
    fresh=wet&((original>0)|((gx<4621)&(gy>=1540)))
    rgb[fresh]=(78,173,195)
    down=wet&~fresh
    blend=np.clip((gy-1450)/(1569-1450),0,1)
    marine=np.array([155,201,226]); brackish=np.array([72,170,151])
    for k in range(3): rgb[:,:,k][down]=(marine[k]*(1-blend)+brackish[k]*blend).astype(np.uint8)[down]
    im.paste(Image.fromarray(rgb).resize((720,800)),(985,140))
    def zoom(p): return (985+(p[1]-xa)*4,140+(p[0]-ya)*4)
    box=control['registered_bbox']; d.rectangle((*zoom([box['y0'],box['x0']]),*zoom([box['y1'],box['x1']])),outline=(178,28,34),width=3)
    d.line([zoom(p) for p in control['falls_course_native_yx']],fill='white',width=6)
    d.line([zoom(p) for p in control['falls_course_native_yx']],fill=(29,87,119),width=2)
    for i,step in enumerate(control['steps']):
        u,v=zoom(step['native_yx']); d.ellipse((u-4,v-4,u+4,v+4),fill=(170,23,29))
        if i<2: d.text((u-2,v+14),str(i+1),font=f,fill=(124,10,17))
    u,v=zoom(control['steps'][3]['native_yx']); d.text((u-12,v-35),'3–5',font=f,fill=(124,10,17))
    def arrow(a,b,color=(19,88,112)):
        u,v=zoom(a); x,y=zoom(b); d.line((u,v,x,y),fill='white',width=7); d.line((u,v,x,y),fill=color,width=3)
        angle=math.atan2(y-v,x-u); tip=[(x,y),(x-14*math.cos(angle-.5),y-14*math.sin(angle-.5)),(x-14*math.cos(angle+.5),y-14*math.sin(angle+.5))]
        d.polygon(tip,fill=color)
    arrow([1567,4535],[1567,4580])
    for fraction in (.25,.58,.9):
        j=int((len(route)-1)*fraction); arrow(route[max(0,j-10)],route[min(len(route)-1,j+10)])
    d.text((1020,686),'Open channel',font=f,fill=(14,65,83))
    d.text((1546,602),'Brackish',font=sm,fill=(15,69,65))
    d.text((1550,210),'To the sea',font=sm,fill=(23,69,104))
    d.text((985,104),'Barrier removed; downstream flow turns north',font=f,fill=(25,45,62))
    # Clear side notes explain the exact scope without disguising remaining physics.
    notes=[('Removed',f'{int(remove.sum())} native land cells from the artificial strip.'),
           ('Continuous water','The whole marked opening connects freshwater to the falls.'),
           ('Falls retained','Two isolated falls, followed by the clustered final three.'),
           ('Downstream','Brackish water transitions into the sea northward.')]
    y=822
    for heading,body in notes:
        d.text((65,y),heading,font=f,fill=(25,45,62)); d.text((65,y+30),body,font=sm,fill=(50,62,73)); y+=78
    d.text((985,976),'Red box: accepted falls area. Arrows: flow direction.',font=sm,fill=(35,53,64))
    d.text((985,1006),'Colour fade is qualitative, not a salinity prediction.',font=sm,fill=(35,53,64))
    d.text((985,1053),'Native wet/dry correction saved as a separate patch.',font=sm,fill=(35,53,64))
    d.text((985,1083),'Existing terrain heights remain historical source context.',font=sm,fill=(35,53,64))
    d.text((65,1190),'Continuous water does not imply a common lake level. Beds, grades, physical widths, discharge and salinity remain to be solved.',font=sm,fill=(35,53,64))
    d.text((65,1226),'Confirmation of the author’s correction — no replacement sill, dam or causeway is introduced.',font=f,fill=(24,119,103))
    plate=report.with_name('CARRAND_OUTLET_CORRECTED_v1.png'); im.save(plate)
    for k,p in paths.items():
        if file_identity(p)['sha256']!=identities[k]['sha256']: raise ValueError('Source changed '+k)
    write_new_json(report,dict(passed=True,solve_ready=False,identities=identities,registration=corrected['registration'],
        removed_cells=int(remove.sum()),removed_area_km2=area,removed_rows=len(row_spans),before_connected=before_connected,after_connected=after_connected,
        north_route_vertices=len(route),north_route_start_yx=route[0].tolist(),north_route_end_yx=route[-1].tolist(),
        artifacts={p.name:file_identity(p) for p in (patch,export,plate)},
        scope='Author-directed topology patch and confirmation map. No hydraulic or salinity solve, no inherited terrain overwrite.'))


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
