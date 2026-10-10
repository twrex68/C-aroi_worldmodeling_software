"""Reviewable five-fall outlet connection; no terrain or hydraulic solve."""
from pathlib import Path
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from PIL import Image,ImageDraw,ImageFont
import carrand_bounded_job_v1 as bounded
import inventory_carrand_v4 as inv
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_outlet_design_v1.json'


def worker(report):
    cfg=load_json(PROFILE); paths={k:ROOT/cfg[k] for k in ('survey','source_view','mask','saral_approval','geometry_profile')}
    ids={k:{'path':str(p),**file_identity(p)} for k,p in paths.items()}
    survey=load_json(paths['survey'])
    if not survey['passed'] or file_identity(paths['source_view'])!=survey['artifacts'][paths['source_view'].name]: raise ValueError('Survey identity')
    if ids['mask']['sha256']!=cfg['mask_sha256']: raise ValueError('Mask identity')
    approval=load_json(paths['saral_approval']); saral_path=ROOT/approval['control']['path']
    if not approval['approved'] or file_identity(saral_path)['sha256']!=approval['control']['sha256']: raise ValueError('Saral approval')
    with np.load(paths['mask'],allow_pickle=False) as a: mask=a['water_feature_id']
    with np.load(paths['source_view'],allow_pickle=False) as a: land=a['land_final']; water=a['water_feature_id']; z=a['baseline_z']
    world,frame=inv.geometry(load_json(paths['geometry_profile']))
    anchors=np.array(cfg['falls_anchors_native_yx'],float); xs=np.arange(anchors[0,1],anchors[-1,1],cfg['curve_sample_native_columns'])
    xs=np.r_[xs,anchors[-1,1]]; course=np.c_[PchipInterpolator(anchors[:,1],anchors[:,0])(xs),xs]
    approach=np.array(cfg['approach_native_yx'],float)
    lengths=np.array([inv.length_km([a,b],world,frame) for a,b in zip(course[:-1],course[1:])]); s=np.r_[0,np.cumsum(lengths)]
    L=float(s[-1]); gap=cfg['cluster_gap_km']; isolated=(L-2*gap)/3
    if not 8<=isolated<=15: raise ValueError('Station stretches outside proposed band')
    stations=np.array([isolated,2*isolated,3*isolated,3*isolated+gap,L])
    step_points=np.c_[np.interp(stations,s,course[:,0]),np.interp(stations,s,course[:,1])]
    box=survey['falls']['registered_bbox']
    in_box=(course[:,0]>=box['y0'])&(course[:,0]<=box['y1'])&(course[:,1]>=box['x0'])&(course[:,1]<=box['x1'])
    if not in_box.all(): raise ValueError('Falls escaped registered box')
    def source_at(p):
        y,x=np.rint(p).astype(int)-[1180,3400]
        return dict(native_yx=np.asarray(p).tolist(),land=bool(land[y,x]),water_feature_code=int(water[y,x]),baseline_z_m=float(z[y,x]))
    first=source_at(approach[0]); last=source_at(course[-1])
    if first['water_feature_code']!=5 or last['land']: raise ValueError('Outlet terminal identities')
    all_course=np.vstack((approach[:-1],course)); sea_length=0.; dry_length=0.; freshwater_length=0.
    # Densify the approach too, so the diagnostic is not inferred from three sparse anchors.
    ax=np.linspace(approach[0,1],approach[-1,1],151); ay=np.interp(ax,approach[:,1],approach[:,0])
    dense=np.vstack((np.c_[ay,ax][:-1],course)); represented_cells=set()
    for a,b in zip(dense[:-1],dense[1:]):
        mid=(a+b)/2; support=source_at(mid); length=inv.length_km([a,b],world,frame)
        if not support['land']: sea_length+=length
        elif support['water_feature_code']==5: freshwater_length+=length
        else: dry_length+=length
        represented_cells.add(tuple(np.rint(mid).astype(int)))
    steps=[]; level=cfg['nominal_falls_head_m']
    for i,(station,p,drop) in enumerate(zip(stations,step_points,cfg['nominal_drop_m']),1):
        steps.append(dict(id=f'fall.{i}',chainage_km=float(station),native_yx=p.tolist(),nominal_top_m=level,nominal_drop_m=drop,nominal_tail_m=level-drop)); level-=drop
    if level!=0: raise ValueError('Nominal head-to-sea closure')
    control=report.with_name('CARRAND_OUTLET_PROPOSAL_v1.json')
    write_new_json(control,dict(schema='carrand-outlet-proposal-v1',status=cfg['status'],author_visual_approval=False,
        _meta='Proposed vector connection and nominal five-fall platforms; physical flow, grade, banks and width unresolved.',
        source='cearoi.connector.northern_canyon_lakes',destination='sea',approach_native_yx=approach.tolist(),
        falls_course_native_yx=course.tolist(),falls_length_km=L,approach_length_km=inv.length_km(approach,world,frame),
        steps=steps,isolated_stretch_km=isolated,cluster_gap_km=gap,registered_bbox=box,
        nominal_drop_source='R139 proposed split; accepted arrangement only. Absolute drops and flowing-reach slopes remain a design proposal.',
        geometry_note='PCHIP curve is single-valued in x, inside accepted site, no self crossing. North–south placeholder is superseded only if this concept is accepted.',
        terminals={'freshwater':first,'sea':last},physical_width_m=None,width_status=cfg['width_status'],
        source_support_lengths_km={'former_sea':sea_length,'dry_land':dry_length,'existing_freshwater':freshwater_length},
        required_changes=['Construct freshwater approach and banks across former-sea footprint', 'Remove retaining-strip artifact as part of whole outlet reconstruction',
                          'Keep freshwater above the head and connect foot to sea', 'Resolve cross sections, physical width and terrain transition',
                          'Derive flowing grades and discharges; nominal horizontal platforms are schematic'],
        hydraulic_validated=False,terrain_modified=False,mask_modified=False))
    im=Image.new('RGB',(1800,1300),'white'); d=ImageDraw.Draw(im)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',31); f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); sm=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    d.text((70,22),'Carrand outlet | five falls at the accepted site',font=title,fill=(24,43,62))
    d.text((70,68),'PROPOSAL: carry the freshwater outlet east through the former bay; retain two isolated falls + a clustered triad.',font=f,fill=(161,75,20))
    colors={1:(52,127,190),2:(29,158,132),3:(120,104,184),4:(51,165,193),5:(234,169,58),6:(216,109,52)}
    rgb=np.full((*mask.shape,3),(231,224,205),np.uint8)
    for k,c in colors.items(): rgb[mask==k]=c
    im.paste(Image.fromarray(rgb).resize((800,668)),(70,150)); del rgb
    def overview(p): return (70+(p[1]-2100)*800/2760,150+(p[0]-1120)*668/2304)
    saral=load_json(saral_path); line=next(p['course_native_yx'] for p in saral['features'] if p['id']=='saral.main')
    d.line([overview(p) for p in line],fill=(31,91,122),width=3)
    for name,p in [('Carrand',[2636,3896]),('Wuran',[1596,3724]),('Osul',[1404,4060]),('Saral',[2428,2372])]:
        u,v=overview(p); d.text((u+5,v-24),name,font=f,fill='black')
    d.rectangle((*overview([1480,4500]),*overview([1640,4660])),outline=(181,27,31),width=3)
    d.text((70,115),'Connected system — each lake keeps its own level and storage',font=f,fill=(24,43,62))
    cut=(slice(300,460),slice(1100,1260)); ll=land[cut]; ww=water[cut]; zz=z[cut]
    rgb=np.empty((*ll.shape,3),np.uint8); rgb[:]=(164,204,228)
    shade=np.clip(232-zz/16,100,232).astype(int)
    for k,off in enumerate((0,-4,-18)): rgb[:,:,k][ll>0]=(shade+off).clip(0,255)[ll>0]
    rgb[ww==5]=colors[5]; im.paste(Image.fromarray(rgb).resize((640,640)),(1040,150))
    def zoom(p): return (1040+(p[1]-4500)*4,150+(p[0]-1480)*4)
    d.rectangle((*zoom([box['y0'],box['x0']]),*zoom([box['y1'],box['x1']])),outline=(186,34,38),width=3)
    d.line([zoom(p['native_yx']) for p in survey['falls']['old_course_points']],fill=(150,80,153),width=2)
    d.line([zoom(p) for p in approach],fill=(225,148,20),width=7)
    d.line([zoom(p) for p in course],fill='white',width=7); d.line([zoom(p) for p in course],fill=(25,99,135),width=3)
    for i,p in enumerate(step_points):
        u,v=zoom(p); d.ellipse((u-4,v-4,u+4,v+4),fill=(175,20,20))
        if i<2: d.text((u-4,v+14),str(i+1),font=f,fill=(140,10,10))
    u,v=zoom(step_points[3]); d.text((u-12,v-32),'3–5',font=f,fill=(140,10,10))
    d.text((1040,115),'Falls-site detail — existing terrain shown beneath proposal',font=f,fill=(24,43,62))
    d.text((1040,812),'Red box: accepted site. Purple: old invalid line.',font=sm,fill=(40,48,58))
    d.text((1040,838),'Gold/blue line: new approach and falls; widths symbolic.',font=sm,fill=(40,48,58))
    d.text((70,853),'Levels remain separate and unresolved. Floor-only shoreline estimates',font=f,fill=(24,43,62))
    d.text((70,883),'put Saral below Carrand; a coherent land-and-water profile is required.',font=f,fill=(24,43,62))
    d.text((70,929),f'Falls reach {L:.1f} km  |  isolated stretches {isolated:.1f} km each  |  cluster gaps {gap:.2f} km',font=f,fill=(24,43,62))
    d.text((70,961),f'{sea_length:.1f} km of this centreline is currently labelled sea: freshwater approach and banks must be rebuilt.',font=f,fill=(161,75,20))
    # Nominal stepped profile: explicit schematic platforms, not a steady-flow solution.
    px,py,pw,ph=95,1035,1490,170
    def profile(sv,zv): return (px+sv/L*pw,py+(400-zv)/400*ph)
    pts=[profile(0,400)]; level=400
    for st,drop in zip(stations,cfg['nominal_drop_m']): pts.extend([profile(st,level),profile(st,level-drop)]); level-=drop
    d.line(pts,fill=(30,99,139),width=4)
    for level in (400,250,130,0): d.text((38,profile(0,level)[1]-10),str(level),font=sm,fill=(40,48,58))
    for i,st in enumerate(stations):
        u,v=profile(st,0); d.line((u,py+ph,u,py+ph+8),fill='black',width=1)
        if i<2: d.text((u-22,py+ph+13),f'{st:.1f}',font=sm,fill='black')
    d.text((px+pw-50,py+ph+13),f'{L:.1f} km',font=sm,fill='black')
    d.text((700,1060),'Nominal drops: 150 / 120 / 60 / 40 / 30 m',font=f,fill=(24,43,62))
    d.text((700,1092),'Platform levels are schematic; flowing grades await the water solve.',font=sm,fill=(40,48,58))
    d.text((70,1260),'No source mask or terrain changed. Exact outlet footprint, canyon banks, width and lake levels still require design and physical checks.',font=sm,fill=(40,48,58))
    plate=report.with_name('CARRAND_OUTLET_PROPOSAL_v1.png'); im.save(plate)
    for k,p in paths.items():
        if file_identity(p)['sha256']!=ids[k]['sha256']: raise ValueError('Input changed')
    write_new_json(report,dict(passed=True,solve_ready=False,author_visual_approval=False,identities=ids,
        checks={'freshwater_start':True,'sea_finish':True,'all_falls_in_box':True,'x_monotone_no_self_crossing':True,
                'five_nominal_drops_sum_400':True,'isolated_stretches_in_proposed_band':True,'mask_and_terrain_unchanged':True},
        falls_length_km=L,isolated_stretch_km=isolated,cluster_gap_km=gap,former_sea_centreline_km=sea_length,
        artifacts={p.name:file_identity(p) for p in (control,plate)},limitations=cfg['scope']))


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
