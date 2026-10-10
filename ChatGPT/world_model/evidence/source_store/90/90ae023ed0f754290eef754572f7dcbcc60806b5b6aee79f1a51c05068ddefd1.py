"""Bind broad author flow guidance without turning arrows into exact currents."""
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_flow_guidance_v3.json'


def worker(report):
    cfg=load_json(PROFILE)
    keys=('author_image','base_plate','source_view','outlet_patch','falls_approval','previous_inventory','receiving_bindings')
    for k in keys:
        if file_identity(ROOT/cfg[k]['path'])['sha256']!=cfg[k]['sha256']: raise ValueError('Input identity '+k)
    with Image.open(ROOT/cfg['author_image']['path']) as im: marked=np.array(im.convert('RGB'))
    with Image.open(ROOT/cfg['base_plate']['path']) as im: base=np.array(im.convert('RGB'))
    if marked.shape!=base.shape: raise ValueError('Source plate registration changed')
    panel=cfg['panel']; px,py=panel['pixel_origin_xy']; w,h=panel['size_xy']; oy,ox=panel['native_origin_yx']
    diff=np.any(marked!=base,axis=2); outside=diff.copy(); outside[py:py+h,px:px+w]=False
    if outside.any(): raise ValueError('Unexpected changes outside source map')
    locators={}
    for name,(a,b,c,d) in cfg['symbol_search_regions_px'].items():
        rgb=marked[b:d,a:c]; selected=(rgb[:,:,0]>cfg['symbol_colour']['red_min'])&(rgb[:,:,1]<cfg['symbol_colour']['green_max'])&(rgb[:,:,2]<cfg['symbol_colour']['blue_max'])&diff[b:d,a:c]
        yy,xx=np.nonzero(selected)
        if len(yy)<50: raise ValueError('Confluence symbol not identified '+name)
        u=float(xx.mean()+a); v=float(yy.mean()+b)
        locators[name]={'symbol_centroid_pixel_xy':[u,v],
            'approximate_native_locator_yx':[round(oy+v-py),round(ox+u-px)],
            'changed_red_pixels':len(yy),'detected_rgb_median':np.median(rgb[selected],axis=0).tolist(),'role':'Locator for a broad confluence area, not a fixed hydraulic node',
            'exact_physical_point':None,'physical_boundary':None,'uncertainty_extent':None,
            'extent_note':'Author states broad guidance. No quantified positional uncertainty or area radius was supplied.'}
    changed=int(diff.sum()); del marked,base,diff,outside
    with np.load(ROOT/cfg['source_view']['path'],allow_pickle=False) as a: water=a['water_feature_id']
    with np.load(ROOT/cfg['outlet_patch']['path'],allow_pickle=False) as a: wet=a['wet_after']
    for item in locators.values():
        y,x=item['approximate_native_locator_yx']
        if not wet[y-oy,x-ox]: raise ValueError('Confluence mark not over existing water')
    western=locators['wuran_osul_confluence']['approximate_native_locator_yx']
    eastern=locators['carrand_main_confluence']['approximate_native_locator_yx']
    if not western[1]<eastern[1]: raise ValueError('Confluence order')
    previous=load_json(ROOT/cfg['previous_inventory']['path'])
    bindings=load_json(ROOT/cfg['receiving_bindings']['path'])
    # Retain precise mouths and family identity, while retiring stations on the
    # now superseded computed spines. A broad annotation cannot determine new stations.
    mouths=[]
    for fid,item in sorted(bindings['primary_bindings'].items()):
        if item['receiving_code']!=5: continue
        mouths.append({'id':fid,'mouth_native_yx':item['mouth_native_yx'],'support_cell_yx':item['native_support_cell_yx'],
            'receiving_system':'cearoi.connector.northern_canyon_lakes','local_reach_id':None,
            'station_km':None,'receiving_surface_m':None,'status':'Rebind to resolved local geometry within the author-guided flow network; mouth unchanged'})
    root_ids={m['id'] for m in mouths}; family=sum(f['root'] in root_ids for f in bindings['features'])
    if len(mouths)!=6 or family!=867: raise ValueError('Receiving family accounting')
    flow={'schema':'carrand-author-broad-flow-v1','author_message':cfg['author_message'],
        'author_precision_clarification':cfg['author_precision_clarification'],'author_image':cfg['author_image'],
        'base_plate':cfg['base_plate'],'image_registration':{'unchanged_outside_map':True,'changed_map_pixels':changed,'panel':panel},
        'authority':cfg['authority'],'confluence_areas':locators,'flow_edges':cfg['flow_edges'],
        'exact_current_geometry_approved':False,'exact_junction_coordinates_approved':False,
        'interpretation':'Wuran and Osul first combine in the western marked area; their combined water meets northbound Carrand farther east, then turns northeast toward the falls.',
        'retained':{'lake_masks':'unchanged','individual_lake_levels':'separate, unresolved','falls_geography_approval':cfg['falls_approval'],
            'outlet_patch':cfg['outlet_patch'],'estuary':'approved northward brackish-to-sea passage','saral_carrand':'approved v3 course unchanged',
            'carrand_side_pocket':previous['lake_side_pockets']},
        'superseded':{'inventory':cfg['previous_inventory'],'items':['computed exact junction positions','guide courses and station/length figures as current geometry','nearest-spine ownership as final physical reach partition','six local receiving-reach/station assignments'],
            'reason':'They were bookkeeping proposals. The author has supplied better broad confluence placement, not precise replacement currents.'},
        'current_physical_reach_partition':None,'current_guide_lengths_km':None,'receiving_roots':mouths,'family_features_preserved':family,
        'grade_constraints':{'wuran_at_or_above':'wuran_osul_confluence','osul_at_or_above':'wuran_osul_confluence',
            'wuran_osul_confluence_at_or_above':'carrand_main_confluence','carrand_at_or_above':'carrand_main_confluence',
            'carrand_main_confluence_at_or_above':'falls_head','scope':'Downstream ordering only; does not fix lake levels, positive gradients, pool drops, currents or discharge'},
        'physical_terrain_modified':False,'water_masks_modified':False,'solve_ready':False}
    out=report.with_name('CARRAND_BROAD_FLOW_v1.json'); write_new_json(out,flow)
    plate=report.with_name('CARRAND_BROAD_FLOW_v1.png'); render(water,wet,flow,plate)
    for k in keys:
        if file_identity(ROOT/cfg[k]['path'])['sha256']!=cfg[k]['sha256']: raise ValueError('Input changed '+k)
    write_new_json(report,{'passed':True,'solve_ready':False,'changed_map_pixels':changed,'confluence_locators':locators,
        'artifacts':{p.name:file_identity(p) for p in (out,plate)},'scope':'Broad author guidance and source preservation, not a physical current or elevation solve.'})


def render(water,wet,flow,path):
    rgb=np.full((*water.shape,3),(233,227,212),np.uint8); rgb[wet]=(195,219,230)
    colours={1:(57,131,188),2:(36,155,127),3:(126,102,183),5:(91,164,175)}
    for k,c in colours.items(): rgb[water==k]=c
    im=Image.new('RGB',(1770,1250),'white'); im.paste(Image.fromarray(rgb),(35,135)); d=ImageDraw.Draw(im)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',29); f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); sm=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    d.text((35,24),'Carrand system | author-directed broad flow and confluence areas',font=title,fill=(25,45,60))
    d.text((35,71),'Arrows show overall routing. Confluence symbols indicate broad areas; neither fixes a precise current or junction.',font=f,fill=(70,85,95))
    def arrow(a,b,colour):
        x,y=a; u,v=b; length=math.hypot(u-x,v-y); ux,uy=(u-x)/length,(v-y)/length
        bx,by=u-19*ux,v-19*uy
        d.line([a,(bx,by)],fill='white',width=12); d.line([a,(bx,by)],fill=colour,width=7)
        triangle=[(u,v),(bx-10*uy,by+10*ux),(bx+10*uy,by-10*ux)]
        d.polygon(triangle,fill=colour,outline='white',width=2)
    for label,position in (('Wuran',(235,505)),('Osul',(570,275)),('Carrand',(95,1055))): d.text(position,label,font=title,fill=(20,45,60))
    for a,b in (((690,685),(795,682)),((800,679),(850,654))): arrow(a,b,(22,104,85))
    arrow((844,578),(867,616),(94,60,159))
    for a,b in (((996,1025),(1008,954)),((1000,908),(997,846)),((1000,804),(990,726)),((992,700),(985,651))): arrow(a,b,(30,85,140))
    arrow((908,636),(952,625),(145,57,69))
    for a,b in (((1017,603),(1095,555)),((1120,540),(1208,524))): arrow(a,b,(136,86,18))
    for name,letter in (('wuran_osul_confluence','A'),('carrand_main_confluence','B')):
        x,y=flow['confluence_areas'][name]['symbol_centroid_pixel_xy']
        # A display ring is only a locator symbol, never a physical-area boundary.
        for start in range(0,360,40): d.arc((x-23,y-20,x+23,y+20),start,start+23,fill=(175,35,50),width=3)
        d.text((x-9,y-13),letter,font=f,fill=(120,15,35))
    y=153
    lines=[('Flow order',True),('',False),('Wuran → A',False),('Osul → A',False),('',False),('A: Wuran + Osul combine',True),('in the western marked area.',False),('',False),('Their combined flow → B',False),('Carrand flows north → B',False),('',False),('B: all three flows combine',True),('then turn northeast toward',False),('the approved Carrand Falls.',False),('',False),('Beyond the falls:',True),('brackish water flows north',False),('toward the sea.',False),('',False),('Broad geographic guidance',True),('No exact junction coordinates.',False),('No current-speed or width claim.',False),('Lake levels remain individual.',False)]
    for line,bold in lines:
        d.text((1340,y),line,font=f if bold else sm,fill=(30,50,65)); y+=33
    d.text((35,1140),'A and B locate broad confluence areas only. Arrow widths, shafts, tips and display rings are schematic symbols.',font=sm,fill=(45,55,65))
    d.text((35,1176),'The original lake masks and approved falls geography are retained. Previous computed junctions and reach lengths are superseded.',font=sm,fill=(45,55,65))
    im.save(path)


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
