"""Explicit physical-section proposal on the accepted Saral main course.

No river capacity, discharge, rock strength or final land-fit inference is made.
Tributary planforms remain bound, with their physical beds still separate.
"""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_sections_design_v1.json'

def section(width, depth, left_rise, right_rise, terrace, left_angle, right_angle):
    # Metres vertically, km horizontally. Flat central bed and graded submerged
    # flanks meet the nominal water edge; asymmetric dry terraces and walls.
    half=width/2; dry_h=18.
    lrun=(left_rise-dry_h)/np.tan(np.radians(left_angle))/1000
    rrun=(right_rise-dry_h)/np.tan(np.radians(right_angle))/1000
    x=[-half-terrace-lrun,-half-terrace,-half,-half*.38,half*.38,half,half+terrace*.8,half+terrace*.8+rrun]
    z=[left_rise,dry_h,0.,-depth,-depth,0.,dry_h,right_rise]
    return dict(offset_km=x,height_above_water_m=z,water_width_km=width,thalweg_depth_m=depth,
                rim_to_rim_width_km=x[-1]-x[0],left_wall_angle_deg=left_angle,right_wall_angle_deg=right_angle)

def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    source=load_json(ROOT/p['inputs']['route']['path']);support=load_json(ROOT/p['inputs']['support']['path'])
    main=np.array(source['features'][0]['course_native_yx']);world,frame=inv.geometry(load_json(ROOT/p['inputs']['geometry']['path']))
    t=frame.transform;rad=world.planet.radius_m/1000
    lat=np.radians(t[3]+t[4]*main[:,1]+t[5]*main[:,0]);lon=np.radians(t[0]+t[1]*main[:,1]+t[2]*main[:,0])
    xyz=rad*np.c_[np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]
    seg=2*rad*np.arcsin(np.clip(np.linalg.norm(np.diff(xyz,axis=0),axis=1)/(2*rad),0,1));s=np.r_[0,np.cumsum(seg)]
    runs={r['code']:r for r in support['lake_runs']};start=runs[4]['last'];end=runs[1]['first']
    u=np.clip((s-s[start])/(s[end]-s[start]),0,1)
    high,low=[r['water_m'] for r in support['endpoint_beds']]
    # Smooth positive fall density: concave broad profile with modest reach variation.
    density=(1.35-.7*u)*(1+.18*np.sin(6*np.pi*u)+.08*np.sin(18*np.pi*u))
    ds=np.diff(s);rate=.5*(density[:-1]+density[1:]);inc=rate*ds
    inc[:start]=0;inc[end:]=0;acc=np.r_[0,np.cumsum(inc)]
    water=high-(high-low)*acc/acc[-1];water[:start+1]=high;water[end:]=low
    d0,d1=[r['depth_m'] for r in support['endpoint_beds']]
    depth=d0+(d1-d0)*u+12*np.sin(np.pi*u)**2
    # Exact native endpoint lake support; no approved lake cell is changed.
    bed=water-depth
    width=np.interp(u,[0,.12,.38,.57,.8,1],[1.6,1.9,2.6,3.15,2.0,2.6])
    width*=1+.075*np.sin(14*np.pi*u)+.035*np.sin(38*np.pi*u+.8)
    left=100+105*np.sin(np.pi*u)**2+25*np.sin(10*np.pi*u)
    right=95+90*np.sin(np.pi*u)**2+35*np.sin(8*np.pi*u+.6)
    terrace=.5+1.35*np.sin(2*np.pi*u+.3)**2
    angle_left=25+8*np.sin(6*np.pi*u);angle_right=24+9*np.sin(6*np.pi*u+1)
    # Three representative measured sections from this exact candidate.
    sections=[]
    for ident,frac in [('A',.15),('B',.50),('C',.83)]:
        i=int(np.argmin(abs(u-frac)));row=section(width[i],depth[i],left[i],right[i],terrace[i],angle_left[i],angle_right[i])
        row.update(id=ident,vertex=i,native_yx=main[i].tolist(),chainage_km=float(s[i]),water_m=float(water[i]),bed_m=float(bed[i]));sections.append(row)
    pairs=cKDTree(xyz).query_pairs(float(width.max()+2),output_type='ndarray')
    far=np.abs(s[pairs[:,1]]-s[pairs[:,0]])>2*float(width.max())+3
    pairs=pairs[far]
    gap=np.linalg.norm(xyz[pairs[:,1]]-xyz[pairs[:,0]],axis=1)-.5*(width[pairs[:,0]]+width[pairs[:,1]])
    conflicts=int(np.count_nonzero(gap<0))
    checks={'accepted_route_bit_exact':True,'end_lake_levels_exact':bool(water[0]==high and water[-1]==low),
        'end_beds_exact':bool(bed[0]==support['endpoint_beds'][0]['bed_m'] and bed[-1]==support['endpoint_beds'][1]['bed_m']),
        'water_descends':bool(np.all(np.diff(water)<=0)),'bed_descends':bool(np.all(np.diff(bed)<=0)),
        'all_depths_positive':bool(np.all(depth>0)),'no_nonlocal_wet_overlap_at_sample_support':conflicts==0,
        'all_widths_positive':bool(np.all(width>0)),'separate_bed_and_water':True}
    payload=report.parent/'SARAL_SECTIONS_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_yx=main,chainage_km=s,water_m=water,bed_m=bed,depth_m=depth,width_km=width,left_rim_above_water_m=left,right_rim_above_water_m=right,terrace_km=terrace,left_angle_deg=angle_left,right_angle_deg=angle_right)
    control=report.parent/'SARAL_SECTIONS_v1.json'
    data=dict(schema='saral-sections-candidate-v1',inputs=p['inputs'],payload={'path':payload.relative_to(ROOT).as_posix(),**file_identity(payload)},
        sections=sections,length_km=float(s[-1]),flowing_length_km=float(s[end]-s[start]),descent_m=high-low,
        water_width_min_max_km=[float(width.min()),float(width.max())],depth_min_max_m=[float(depth.min()),float(depth.max())],
        main_water_grade_min_mean_max_m_per_km=[float(np.min(-np.diff(water)[start:end]/ds[start:end])),float((high-low)/(s[end]-s[start])),float(np.max(-np.diff(water)[start:end]/ds[start:end]))],
        rim_height_min_max_m=[float(min(left.min(),right.min())),float(max(left.max(),right.max()))],
        geometric_wet_overlap_count=conflicts,checks=checks,shoreline_buffer_status='Widths at dense original stations; full swept shoreline/land-fit topology not yet certified.',
        approved=False,hydraulics_computed=False,terrain_adopted=False,
        unchanged='All 78 accepted courses, named-lake cells/beds/surfaces, northern/Falls geography and islands.',
        unresolved=['Tributary physical beds and flow status','full swept bank geometry','regional land/rim blending and protected-feature contacts','erosion/cut/fill against finished source terrain','discharge and capacity','bed sensitivity'],
        question='Accept this Saral main-canyon section concept (roughly 1.5-3.3 km water width, 10-109 m thalweg depth, variable terraces and 60-230 m rims), or adjust its width, depth or canyon character?',
        scope='New main-canyon width, illustrative water/bed profile and bank character. The approved irregular course and the two accepted lake beds remain fixed. Rims are proposed above-water relief, not completed regional land.')
    write_new_json(control,data)
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,control={'path':control.relative_to(ROOT).as_posix(),**file_identity(control)},scope=data['scope']))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(inv.__file__)]))
