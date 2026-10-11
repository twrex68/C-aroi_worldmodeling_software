"""Reviewable basin character along the Carrand arm; unchanged native banks."""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import build_carrand_families_v1 as families

PROFILE=PKG/'profiles/carrand_intermediate_basins_v2.json'


def binding(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed '+k)
    study=load_json(paths['study']);selected=load_json(paths['selection']);data=families.payload(study)
    if not selected['approved'] or selected['scenario_index']!=1:raise ValueError('Elevation selection')
    with np.load(paths['source_view'],allow_pickle=False) as a:water=a['water_feature_id']
    with np.load(paths['outlet_patch'],allow_pickle=False) as a:wet=a['wet_after']
    with np.load(paths['whole_mask'],allow_pickle=False) as a:whole=a['water_feature_id']
    flow=load_json(paths['flow']);falls=load_json(paths['falls']);saral=load_json(paths['saral'])
    edge=next(r for r in study['reaches'] if r['source']=='carrand')
    points=np.array(edge['course_native_yx']);zones=data['pool_zone'];origin=data['native_origin_yx']
    sampled=zones[points[:,0]-origin[0],points[:,1]-origin[1]]
    s=np.array(edge['chainage_km']);old=np.array(edge['scenario_profiles_m'][1])
    # Flat proposed pool interiors with finite transitions. Ends retain the
    # selected middle guide levels; longitudinal drop moves to river reaches.
    factor=np.ones(len(s));flat_codes=(11,12,13,15)
    segments=[]
    for core in study['cores'][1:]:
        code=core['code'];ix=np.flatnonzero(sampled==code)
        if not len(ix) or not np.all(np.diff(ix)==1):raise ValueError('Non-contiguous basin guide support')
        a,b=int(ix[0]),int(ix[-1]);length=s[b]-s[a]
        if code in flat_codes:factor[a:b+1]=0.
        else:factor[a:b+1]=.35
        # A 10 km cosine transition on each connecting flank avoids an abrupt
        # change in longitudinal slope. It never changes banks or adds a sill.
        for anchor in (s[a],s[b]):
            distance=np.abs(s-anchor);near=distance<10.
            eased=(.5-.5*np.cos(np.pi*np.minimum(distance/10,1)))
            target=0. if code in flat_codes else .35
            factor[near]=np.minimum(factor[near],target+(1-target)*eased[near])
        segments.append(dict(code=code,label=core['display_label'],proposed_character='lake basin' if code in flat_codes else 'wide flowing reach',
                             guide_start_km=float(s[a]),guide_end_km=float(s[b]),guide_length_km=float(length),
                             first_index=a,last_index=b,locator_native_yx=core['centroid_native_yx'],
                             broad_study_area_km2=core['zone_area_km2'],physical_boundary_approved=False))
    cumulative=np.r_[0,np.cumsum(np.diff(s)*(factor[:-1]+factor[1:])/2)]
    scale=(old[0]-old[-1])/cumulative[-1];profile=old[0]-scale*cumulative
    for row in segments:
        a,b=row['first_index'],row['last_index'];row['design_surface_range_m']=[float(profile[b]),float(profile[a])]
        row['display_elevation_m']=int(5*round(float((profile[a]+profile[b])/2)/5))
    checks=[dict(check='selected_lake_levels_retained',passed=abs(profile[0]-selected['lakes']['carrand']['design_surface_m'])<1e-9),
            dict(check='downstream_middle_guide_level_retained',passed=abs(profile[-1]-old[-1])<1e-9),
            dict(check='no_upstream_rise',passed=bool(np.all(np.diff(profile)<=1e-9))),
            dict(check='four_near_level_basins',passed=all(r['design_surface_range_m'][1]-r['design_surface_range_m'][0]<1e-9 for r in segments if r['proposed_character']=='lake basin')),
            dict(check='flowing_C4_has_descent',passed=next(r for r in segments if r['code']==14)['design_surface_range_m'][1]>next(r for r in segments if r['code']==14)['design_surface_range_m'][0]),
            dict(check='all_proposal_zones_inside_open_water',passed=bool(np.all(wet[zones>=11])))]
    checks=[dict(c,passed=bool(c['passed'])) for c in checks]
    plate=report.with_name('CARRAND_INTERMEDIATE_BASINS_v2.png')
    record=dict(schema='carrand-intermediate-basin-design-v1',inputs=cfg['inputs'],proposal=segments,
                guide_course_native_yx=edge['course_native_yx'],guide_chainage_km=s.tolist(),previous_middle_guide_m=old.tolist(),proposed_guide_m=profile.tolist(),
                connecting_gradient_m_per_km=float(scale),transition_length_km=10,
                decision='Use C1, C2, C3 and C5 as distinct lake basins, with C4 retained as a wider flowing reach?',
                rationale='C4 is the smallest and weakest width-defined expansion: its 25 km clearance core disappears at 30 km. Retaining a flowing reach gives varied character without inventing a new divider.',
                decision_status='awaiting_author_review',scope='Basin-versus-flowing-reach character and vertical design direction on the Carrand arm. Tints are existing study zones; exact physical pool banks, beds, channel sections and currents remain to be fitted.',
                approved_lake_levels_changed=False,approved_banks_changed=False,approved_falls_geography_changed=False,artificial_barrier_restored=False,terrain_adopted=False,
                middle_northern_join_guide_m=float(old[-1]),checks=checks)
    render(water,wet,zones,whole,flow,falls,saral,record,plate)
    record['plate']=binding(plate);dest=report.with_name('CARRAND_INTERMEDIATE_BASINS_v2.json');write_new_json(dest,record)
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Input changed during run')
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,control=binding(dest),plate=binding(plate)))


def render(water,wet,zones,whole,flow,falls,saral,r,path):
    im=Image.new('RGB',(2070,1640),'#f7f5ef');d=ImageDraw.Draw(im)
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    ink='#183642';muted='#52636b';blue=(42,101,162);orange=(194,123,54)
    d.text((35,25),'CARRAND | lake basins along the northern arm',font=bold(34),fill=ink)
    d.text((35,79),'PROPOSAL FOR REVIEW   Four lake basins, linked by descending canyon reaches; C4 remains flowing.',font=font(24),fill=muted)
    rgb=np.full((*water.shape,3),(231,226,210),np.uint8);rgb[wet]=(186,215,221)
    for code,col in {1:(77,147,185),2:(60,157,140),3:(136,116,175)}.items():rgb[water==code]=col
    rgb[np.isin(zones,(11,12,13,15))]=blue;rgb[zones==14]=orange
    im.paste(Image.fromarray(rgb),(35,140));d=ImageDraw.Draw(im)
    xy=lambda p:(35+p[1]-3400,140+p[0]-1180)
    for label,pos in [('WURAN',(175,515)),('OSUL',(580,255)),('CARRAND',(145,1030))]:d.text(pos,label,font=bold(26),fill=ink)
    for row in r['proposal']:
        x,y=xy(row['locator_native_yx']);label=row['label']+'  '+('~'+str(row['display_elevation_m'])+' m' if row['proposed_character']=='lake basin' else 'flowing')
        d.line([(x-8,y),(x-100,y)],fill=ink,width=2);d.rounded_rectangle((x-268,y-21,x-101,y+21),radius=7,fill='#f7f5ef')
        d.text((x-255,y-14),label,font=bold(22),fill=ink)
    def arrow(a,b):
        x,y=xy(a);u,v=xy(b);length=math.hypot(u-x,v-y);vx=(u-x)/length;vy=(v-y)/length;bx=u-14*vx;by=v-14*vy
        d.line([(x,y),(bx,by)],fill='white',width=5);d.polygon([(u,v),(bx-7*vy,by+7*vx),(bx+7*vy,by-7*vx)],fill='white')
    for a,b in (([1731,4060],[1726,4160]),([1620,4210],[1660,4230]),([1680,4275],[1669,4321]),([1850,4365],[1795,4360]),([1726,4360],[1680,4350]),([1638,4380],[1592,4450]),([1566,4510],[1569,4580])):arrow(a,b)
    for name,label in [('wuran_osul_confluence','A'),('carrand_main_confluence','B')]:
        x,y=xy(flow['confluence_areas'][name]['approximate_native_locator_yx']);d.ellipse((x-18,y-18,x+18,y+18),fill='#f7f5ef',outline='#a65d49',width=2);d.text((x-8,y-12),label,font=bold(21),fill=ink)
    p=xy(falls['falls']['course_native_yx'][0]);d.line([p,(1250,420),(1285,420)],fill='#9f4750',width=3);d.text((1030,375),'Approved Falls',font=bold(21),fill='#9f4750')
    d.text((1040,290),'Open northward outlet',font=font(18),fill=ink)
    # Context inset includes all four named lakes and the accepted Saral course.
    xx,yy=1350,155
    base=np.full((*whole.shape,3),(231,226,210),np.uint8);base[whole>0]=(174,208,218)
    for code,col in {1:(77,147,185),2:(60,157,140),3:(136,116,175),4:(155,132,89)}.items():base[whole==code]=col
    inset=Image.fromarray(base).resize((638,532),Image.Resampling.NEAREST);im.paste(inset,(xx,yy));d=ImageDraw.Draw(im)
    main=next(f for f in saral['features'] if f['id']=='saral.main');key=next(k for k in main if k.startswith('course'))
    pathxy=[(xx+(p[1]-2100)*638/2760,yy+(p[0]-1120)*532/2304) for p in main[key]];d.line(pathxy,fill='#ad603b',width=3)
    for label,p in [('Saral',(2380,2500)),('Carrand',(2610,4160)),('Wuran',(1660,3710)),('Osul',(1290,3920))]:d.text((xx+(p[1]-2100)*638/2760,yy+(p[0]-1120)*532/2304),label,font=bold(18),fill=ink)
    d.rectangle((xx+(3400-2100)*638/2760,yy+(1180-1120)*532/2304,xx+(4680-2100)*638/2760,yy+(2160-1120)*532/2304),outline='#9f4750',width=2)
    d.text((1350,704),'Red frame: northern detail at left',font=font(18),fill=muted)
    lines=[('The proposed character',True),('C1, C2, C3, C5: distinct lake basins.',False),('C4: a broader, slower flowing reach.',False),('Descent is concentrated between basins.',False),('',False),('A: Wuran and Osul combine.',False),('B: their flow meets northbound Carrand.',False),('The broad northern connection stays open.',False),('',False),('Tints locate basin reaches, not new banks.',False),('No dam, divider or restored outlet barrier.',False),('These basins are separate from the five Falls.',False)]
    ty=760
    for line,isbold in lines:d.text((1350,ty),line,font=bold(23) if isbold else font(21),fill=ink);ty+=31
    d.line((35,1160,2030,1160),fill='#c7cfcd',width=2)
    d.text((35,1182),'Along the Carrand arm: selected endpoints retained; the descent shifts into connecting reaches',font=bold(24),fill=ink)
    d.text((35,1220),'Elevation above mean sea level (m)',font=font(18),fill=muted)
    x0,y0,x1,y1=100,1252,1980,1490;s=np.array(r['guide_chainage_km']);z=np.array(r['proposed_guide_m']);old=np.array(r['previous_middle_guide_m'])
    plot=lambda a,b:(x0+a/s[-1]*(x1-x0),y1-(b-480)/180*(y1-y0))
    for level in (500,550,600,650):
        py=plot(0,level)[1];d.line((x0,py,x1,py),fill='#d8dfdb');d.text((42,py-10),str(level),font=font(18),fill=muted)
    for row in r['proposal']:
        a=plot(row['guide_start_km'],480)[0];b=plot(row['guide_end_km'],480)[0];color='#e5edf5' if row['proposed_character']=='lake basin' else '#f3e7d8'
        d.rectangle((a,y0,b,y1),fill=color)
    d.line([plot(a,b) for a,b in zip(s,old)],fill='#a7aca9',width=3)
    d.line([plot(a,b) for a,b in zip(s,z)],fill=blue,width=5)
    for row in r['proposal']:
        a=(row['guide_start_km']+row['guide_end_km'])/2;v=sum(row['design_surface_range_m'])/2;x,y=plot(a,v)
        d.text((x-15,y-29),row['label'],font=bold(19),fill=ink)
    for km in range(0,int(s[-1])+1,200):x,y=plot(km,480);d.text((x-12,y+12),str(km),font=font(18),fill=muted)
    d.text((790,1520),'Guide distance north from Carrand (km)',font=font(19),fill=muted)
    d.text((40,1560),'Blue: proposed profile. Grey: previous middle guide. Heights rounded to 5 m for review; exact currents are not specified.',font=font(20),fill=ink)
    d.text((40,1593),'Decision: accept four lake basins and a flowing C4? Detailed banks, beds and final terrain will receive their own review.',font=bold(22),fill=ink)
    im.save(path)


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
