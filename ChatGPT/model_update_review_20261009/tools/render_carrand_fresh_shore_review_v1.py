"""Decision plate: fresh plain ownership and the resulting Osul approach grade."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_fresh_shore_review_v1.json'


def font(n,bold=False):return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf',n)


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    verified=load_json(paths['verification'])
    if not verified['passed']:raise ValueError('Fresh plain verification failed')
    cal=load_json(paths['calibration']);controls=load_json(paths['control']);own=load_json(paths['ownership']);a=families.payload(cal);b=families.payload(own)
    with np.load(paths['mask'],allow_pickle=False) as f:wet=f['water_feature_id']
    with np.load(paths['crop'],allow_pickle=False) as f:land=f['land_final']
    with np.load(paths['outlet_patch'],allow_pickle=False) as f:removed=f['remove_artificial_barrier']
    h,w=wet.shape;rgb=np.full((h,w,3),(232,228,216),np.uint8);rgb[land!=1]=(212,230,232)
    rgb[b['generated_feature_except_pass_cols']]=(183,159,126)
    ids=a['native_plain_index'];good=a['genuine_plain_control'];rgb[ids[good]//w,ids[good]%w]=(84,151,103)
    water=np.isin(wet,(1,2,3,4,5));rgb[water]=(79,144,177)
    sub=rgb[60:1040,1300:2580];sub[removed]=(79,144,177)
    image=Image.new('RGB',(2048,1450),(247,248,245));d=ImageDraw.Draw(image);ink=(29,48,57);muted=(83,97,104);orange=(188,86,42);grey=(126,139,145)
    def label(x,y,text,size=24,bold=False,color=ink):d.text((x,y),text,font=font(size,bold),fill=color)
    label(38,28,'Carrand system | shore-grade review',40,True)
    label(38,87,'Osul keeps its fjord uplands. Fitting the remaining plain ground to lake +35 m makes its existing approach steeper.',25)
    label(38,126,'Review the inland shore grades here. These are land controls; eroded terrain, channel beds and waterfalls are still to be built.',21,color=muted)
    map_origin=(38,220);mw=786;mh=656;mini=Image.fromarray(rgb).resize((mw,mh),Image.Resampling.NEAREST);md=ImageDraw.Draw(mini)
    saral=load_json(paths['saral'])
    for f in saral['features']:
        pts=[((x-2100)*mw/w,(y-1120)*mh/h) for y,x in f['course_native_yx']]
        if len(pts)>1:md.line(pts,fill=(63,127,159),width=2 if f['depth']==0 else 1)
    image.paste(mini,map_origin);label(38,183,'Connected system · individual lake levels',25,True)
    for rec in cal['lakes']:
        yy,xx=np.nonzero(wet==rec['code']);cx,cy=int(np.median(xx)*mw/w)+38,int(np.median(yy)*mh/h)+220
        name=rec['lake'].rsplit('.',1)[-1].title();text=f"{name}  {rec['lake_surface_m']:.0f} m";fw=d.textbbox((0,0),text,font=font(18,True))[2]
        d.rounded_rectangle((cx-fw//2-7,cy-13,cx+fw//2+7,cy+14),radius=4,fill=(248,250,247));label(cx-fw//2,cy-10,text,18,True)
    label(40,895,'Blue: lakes / connecting waters',19,color=muted);label(40,924,'Green: plain controls used for the +35 m mean',19,color=(50,115,72));label(40,953,'Ochre: retained generated uplands and mountain features',19,color=(138,110,78))
    osul=cal['lakes'][2];original=controls['lakes'][2];sel=a['native_plain_lake_code']==3;coords=np.concatenate((np.column_stack(np.nonzero(wet==3)),np.column_stack((ids[sel]//w,ids[sel]%w))))
    y0,x0=np.maximum(coords.min(axis=0)-24,0);y1,x1=np.minimum(coords.max(axis=0)+25,[h,w]);crop=Image.fromarray(rgb[y0:y1,x0:x1]);crop.thumbnail((560,620),Image.Resampling.NEAREST);zx,zy=862,222;image.paste(crop,(zx,zy))
    label(860,183,'Osul · plain ground and retained fjord terrain',25,True)
    tx=1460;label(tx,235,'The change to review',29,True)
    label(tx,292,'Lake surface stays at 550 m',24);label(tx,332,'Remaining plain mean stays at 585 m',24)
    label(tx,395,f"{osul['plain_control_cells']:,} plain control cells remain",25,True)
    label(tx,435,f"{osul['feature_or_wet_control_cells']:,} controls lie on features or water",22,color=muted)
    label(tx,496,f"{osul['rise_scale']:.2f} x the original inland rise",29,True,color=orange)
    label(tx,542,'The existing approach widths are retained.',23)
    typical=original['example_sectors'][1];oldgrade=typical['grade_m_per_km'];newgrade=oldgrade*osul['rise_scale']
    label(tx,593,f"Typical plain approach: {oldgrade:.1f} → {newgrade:.1f} m/km",25,True)
    label(tx,635,f"That example runs inland for {typical['width_km']:.0f} km.",23)
    label(tx,710,'Decision',25,True)
    label(tx,753,'Keep this steeper Osul approach,',24)
    label(tx,787,'or revise the apron to keep it gentler?',24)
    label(tx,843,'No new terrain approval is assumed.',21,color=muted)
    label(38,1000,'Plain approaches · same three terrain-conditioned shoreline sectors for each lake',26,True)
    label(38,1038,'Orange: fresh fit. Grey dashed: original middle profile at the typical sector. Thin orange lines show local variation.',21,color=muted)
    summaries=[]
    for i,(rec,old) in enumerate(zip(cal['lakes'],controls['lakes'])):
        x=38+i*500;y=1088;pw=444;ph=205;name=rec['lake'].rsplit('.',1)[-1].title();label(x,y,name,24,True);scale=rec['rise_scale'];chart=(x+43,y+45,pw-55,ph-40);cx,cy,cw,ch=chart
        def point(km,rise):return (cx+km/65*cw,cy+ch-rise/170*ch)
        for v in [0,50,100,150]:
            yp=point(0,v)[1];d.line((cx,yp,cx+cw,yp),fill=(215,221,220));label(cx-35,yp-9,str(v),15,color=muted)
        for km in [0,20,40,60]:label(point(km,0)[0]-6,cy+ch+4,str(km),15,color=muted)
        for j,sector in enumerate(old['example_sectors']):
            t=np.linspace(0,1,121);rise=sector['margin_m']+old['shape_amplitude_m']*(t+sector['curvature']*t*(t-1));fresh=sector['margin_m']+(rise-sector['margin_m'])*scale
            pts=[point(float(km),float(z)) for km,z in zip(t*sector['width_km'],fresh)];d.line(pts,fill=orange if j==1 else (219,162,131),width=3 if j==1 else 1)
            if j==1:
                oldpts=[point(float(km),float(z)) for km,z in zip(t*sector['width_km'],rise)]
                for lo in range(0,120,10):d.line(oldpts[lo:lo+6],fill=grey,width=2)
        label(x+43,1320,'Distance inland (km); height above lake (m)',16,color=muted)
        label(x+43,1352,f"Typical grade {old['example_sectors'][1]['grade_m_per_km']:.1f} → {old['example_sectors'][1]['grade_m_per_km']*scale:.1f} m/km",20,True)
        summaries.append(dict(lake=rec['lake'],rise_scale=scale,typical_width_km=old['example_sectors'][1]['width_km'],original_typical_grade_m_per_km=old['example_sectors'][1]['grade_m_per_km'],fresh_typical_grade_m_per_km=old['example_sectors'][1]['grade_m_per_km']*scale))
    label(38,1410,'Each lake remains separate. These are shore-to-inland land profiles, not water-surface slopes or precise currents.',20,color=muted)
    plate=report.with_name('CARRAND_FRESH_SHORE_REVIEW_v1.png');image.save(plate)
    checks=[dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']) for k,p in paths.items()]
    out=report.with_name('CARRAND_FRESH_SHORE_REVIEW_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],checks=checks,plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),profiles=summaries,
        decision='Does the steeper Osul plain approach still fit the intended middle shore-grade family, or should the apron be revised to retain gentler approaches?',decision_status='awaiting_author_visual_review',terrain_adopted=False,
        scope='Review of fresh plain-support recalibration with preserved authored uplands; no change to lake levels, Saral planform, falls geography or flow guidance.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,review=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
