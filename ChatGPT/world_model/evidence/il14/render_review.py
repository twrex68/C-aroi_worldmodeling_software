"""One full-frame R117 review from retained v145 bounded-L2 terrain.

REUSE CHECK: read ft14/render_review.py and the il14 RUNBOOK before adapting
the exact prior four-overview, four-detail and registered-locator R117 layout.
The approved il14 comparison needs its own output identities and v145 L2 labels;
the retained ft14 renderer and image remain unchanged. Its shared house tint,
light, geometry and chunked native hillshading are reused unchanged. No
numerical terrain is resampled/saved.
The integrating session claims the one layout before launching this worker.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont
    import cearoi_render_v2 as RD
    import cearoi_metric_v1 as M
    import cearoi_s12_sheet_geom_v3 as G
    D=Path(__file__).resolve().parent
    read=lambda path:json.loads(path.read_text(encoding='utf-8-sig'))
    def sha(path):
        with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
    candidate=D/'candidate_r1/out';verification=D/'verify_r1/out/VERIFY.json'
    state=read(candidate/'REPORT.json');entry=read(candidate/'journal/commit-000001.json')
    blob=candidate/'journal'/entry['blob']['path'];blob_sha=sha(blob);report_sha=sha(candidate/'REPORT.json')
    assert blob_sha==entry['blob']['sha256'] and entry['state']==state
    assert state['scientific_acceptance'] is False and state['novelty_qualified'] is False
    assert verification.is_file(),'A completed or retained failed verification report is required'
    verified=read(verification)
    previous_report=D.parent/'ft14/candidate_r1/out/REPORT.json'
    previous_state=read(previous_report);previous_report_sha=sha(previous_report)
    initial_comparison=verified.get('initial_comparison',{})
    if initial_comparison.get('previous_report_sha256') is not None:
        assert initial_comparison['previous_report_sha256']==previous_report_sha
    expected_blob=verified.get('candidate_blob_sha256',verified.get('checkpoint_blob_sha256'))
    if expected_blob is not None:assert expected_blob==blob_sha
    if verified.get('candidate_report_sha256') is not None:
        assert verified['candidate_report_sha256']==report_sha
    numerical_verified=(verified.get('passed') is True and expected_blob==blob_sha
        and verified.get('candidate_report_sha256')==report_sha)
    drainage_pass=numerical_verified and verified.get('candidate_drainage_pass') is True
    selected=('baseline_m','initial_m','requested_carved_m','height_m','authored_fixed','context_fixed','outlets')
    with np.load(blob,allow_pickle=False) as archive:fields={key:archive[key] for key in selected}
    profile=state['profile'];frame=profile['metric_frame'];h,w=fields['height_m'].shape
    assert (h,w)==(4179,2839) and all(arr.shape==(h,w) for arr in fields.values())
    assert all(np.isfinite(fields[key]).all() for key in selected[:4])
    request=read(a.root/profile['authority']['request']['path'])
    interface=read(a.root/request['profile']['path']);anchor=interface['anchor_yx']
    drainage_path=verification.parent/'DRAINAGE.npz';drainage=None
    if drainage_path.exists() and verified.get('drainage_sha256'):
        assert sha(drainage_path)==verified['drainage_sha256']
        with np.load(drainage_path,allow_pickle=False) as archive:
            drainage={key:archive[key] for key in ('major_channels','pits')}
        assert all(arr.shape==(h,w) and arr.dtype==np.dtype(bool) for arr in drainage.values())
    art=a.root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png'
    Image.MAX_IMAGE_PIXELS=100000000
    with Image.open(art) as image:
        assert image.size==(8192,7572)
        locator=image.convert('RGB').resize((810,749),Image.Resampling.LANCZOS)
    page=Image.new('RGB',(4800,3900),'white');draw=ImageDraw.Draw(page)
    font=lambda size:ImageFont.truetype('arial.ttf',size)
    title=font(49);heading=font(34);body=font(30);small=font(25)
    text_boxes=[]
    def text(x,y,value,face=body,color=(25,30,35),width=None):
        box=draw.textbbox((x,y),value,font=face)
        assert box[0]>=0 and box[1]>=0 and box[2]<page.width and box[3]<page.height,(value,box)
        if width is not None:assert box[2]<=x+width,(value,box,width)
        draw.text((x,y),value,font=face,fill=color);text_boxes.append(dict(text=value,box=list(box)))
    def wrap(x,y,value,width=810,face=body):
        line=''
        for word in value.split():
            trial=(line+' '+word).strip()
            if draw.textlength(trial,font=face)>width and line:
                text(x,y,line,face,width=width);y+=face.size+9;line=word
            else:line=trial
        if line:text(x,y,line,face,width=width);y+=face.size+9
        return y
    text(40,25,'Lishan and Palantine: v145 bounded L2 inland test at 50 m',title)
    status=('DRAINAGE VERIFIED / MORPHOLOGY UNREVIEWED' if drainage_pass else
        'HELD: DIAGNOSTIC REVIEW / NUMERICAL ACCEPTANCE NOT ESTABLISHED')
    text(40,95,status,heading,(20,85,70) if drainage_pass else (160,35,30))
    text(40,145,'Fixed controls and seed retained. Common house tint/light; 2x shading; north up. Inland only, no full sea connection.',body)
    cols=(40,1000,1960,2920);top=245;pw=850
    dy=frame['dlat_deg']*M.KM_PER_DEG*1000
    meanlat=frame['lat_n']-h*frame['dlat_deg']/2
    dx=frame['dlon_deg']*M.KM_PER_DEG*1000*math.cos(math.radians(meanlat))
    ph=int(round(pw*h*dy/(w*dx)));assert ph<1300
    def physical_rgb(field,y0=0):
        # Same equation as the prior full-frame renderer, with halo rows so
        # native gradients stay identical across display-memory chunks.
        rows,columns=field.shape;pic=np.empty((rows,columns,3),np.uint8)
        az=math.radians(315.);alt=math.radians(45.)
        for start in range(0,rows,192):
            stop=min(rows,start+192);lo=max(0,start-1);hi=min(rows,stop+1)
            values=field[lo:hi].astype(float);gy,gx=np.gradient(values)
            lat=frame['lat_n']-(np.arange(y0+lo,y0+hi)+.5)*frame['dlat_deg']
            ex=frame['dlon_deg']*M.KM_PER_DEG*1000*np.cos(np.radians(lat))
            gy*=2/dy;gx*=2/ex[:,None]
            shade=np.clip((math.sin(alt)+math.cos(alt)*(gx*math.cos(az)-gy*math.sin(az)))
                /np.sqrt(1+gx*gx+gy*gy),0,1)
            rgb=np.clip(RD.hypso_tint(values)*(.35+.65*shade[...,None]),0,255).astype(np.uint8)
            pic[start:stop]=rgb[start-lo:stop-lo]
        return pic
    def panel(pic,x,label):
        text(x,top-52,label,heading,width=pw)
        page.paste(Image.fromarray(pic).resize((pw,ph),Image.Resampling.LANCZOS),(x,top))
        draw.rectangle((x,top,x+pw,top+ph),outline=(60,60,60),width=2)
        text(x,top+ph+8,f"{frame['lon_w']:.3f} to {frame['lon_w']+w*frame['dlon_deg']:.3f} E",small)
        text(x,top+ph+43,f"{frame['lat_n']-h*frame['dlat_deg']:.3f} to {frame['lat_n']:.3f} N",small)
        bar=int(round(20000/(w*dx)*pw))
        draw.rectangle((x+18,top+ph-78,x+bar+55,top+ph-12),fill='white')
        draw.line((x+30,top+ph-30,x+30+bar,top+ph-30),fill='black',width=5)
        text(x+30,top+ph-70,'20 km',small)
    panel(physical_rgb(fields['baseline_m']),cols[0],'1. Retained control baseline')
    panel(physical_rgb(fields['requested_carved_m']),cols[1],'2. Requested carved terrain')
    panel(physical_rgb(fields['height_m']),cols[2],'3. v145 L2 final terrain')
    cap=float(profile['connectivity']['max_cut_m'])
    cutcolors=np.array([[255,255,240],[250,195,100],[180,65,45],[65,10,80]],float)
    cut_pic=np.empty((h,w,3),np.uint8);maximum_cut=0.;raised_cells=0;peak=(0,0);maximum_change=-1.
    for start in range(0,h,192):
        stop=min(h,start+192)
        cut=fields['initial_m'][start:stop].astype(float)-fields['height_m'][start:stop]
        maximum_cut=max(maximum_cut,float(cut.max()))
        for channel in range(3):cut_pic[start:stop,:,channel]=np.interp(cut,[0,.15*cap,.5*cap,cap],cutcolors[:,channel]).astype(np.uint8)
        raised=cut<0;raised_cells+=int(raised.sum());cut_pic[start:stop][raised]=[0,200,220]
        change=np.abs(fields['height_m'][start:stop].astype(float)-fields['baseline_m'][start:stop])
        index=np.unravel_index(np.argmax(change),change.shape);value=float(change[index])
        if value>maximum_change:maximum_change=value;peak=(start+index[0],index[1])
    panel(cut_pic,cols[3],'4. Total cut from initialization');del cut_pic
    for i,fraction in enumerate((0,.15,.5,1)):
        x=cols[3]+i*210;col=tuple(np.rint([np.interp(fraction,[0,.15,.5,1],cutcolors[:,k]) for k in range(3)]).astype(int))
        draw.rectangle((x,top+ph+88,x+30,top+ph+115),fill=col)
        text(x+39,top+ph+84,f'{fraction*cap:.2f} m',small)
    text(cols[3],top+ph+131,f'Observed maximum: {maximum_cut:.3f} m',small)
    text(cols[3],top+ph+170,f'Cyan: negative cut (raise), {raised_cells:,} cells.',small)
    for x in cols[:3]:
        ax=x+(anchor[1]+.5)/w*pw;ay=top+(anchor[0]+.5)/h*ph
        draw.ellipse((ax-7,ay-7,ax+7,ay+7),outline=(220,0,170),width=4)
    boxes=[];detailtop=2010
    for i,(cy,cx) in enumerate((peak,(int(.65*h),int(.65*w)))):
        y0=int(np.clip(cy-256,0,h-512));x0=int(np.clip(cx-256,0,w-512));boxes.append([y0,y0+512,x0,x0+512])
        local_dx=frame['dlon_deg']*M.KM_PER_DEG*1000*math.cos(math.radians(frame['lat_n']-(y0+256)*frame['dlat_deg']))
        for index,key in enumerate(('initial_m','height_m')):
            x=cols[2*i+index];letter='A' if i==0 else 'B'
            label=f"{letter}. {'Realized initial' if index==0 else 'Final'}: {'max change' if i==0 else 'fixed interior'}"
            text(x,detailtop-52,label,heading,width=pw)
            im=physical_rgb(fields[key][y0:y0+512,x0:x0+512],y0)
            page.paste(Image.fromarray(im).resize((pw,pw),Image.Resampling.NEAREST),(x,detailtop))
            draw.rectangle((x,detailtop,x+pw,detailtop+pw),outline='black',width=2)
            text(x,detailtop+862,f'512 x 512 retained cells; {512*local_dx/1000:.2f} km east-west.',small)
            text(x,detailtop+900,f"Centre {frame['lat_n']-(y0+256)*frame['dlat_deg']:.3f} N, {frame['lon_w']+(x0+256)*frame['dlon_deg']:.3f} E",small)
            length=5000/(512*local_dx)*pw
            draw.rectangle((x+20,detailtop+756,x+65+length,detailtop+827),fill='white')
            draw.line((x+35,detailtop+806,x+35+length,detailtop+806),fill='black',width=4)
            text(x+35,detailtop+766,'5 km',small)
        x=cols[2];rect=(x+x0/w*pw,top+y0/h*ph,x+(x0+512)/w*pw,top+(y0+512)/h*ph)
        draw.rectangle(rect,outline=(220,0,170) if i==0 else (0,90,170),width=3)
        text(rect[0]+4,rect[1]+4,'A' if i==0 else 'B',heading)
    lx=3900;ly=245
    text(lx,top-52,'Lishan / Palantine locator',heading,width=810);page.paste(locator,(lx,ly))
    geom=G.sheet_geom('lp')
    lat=np.array([frame['lat_n'],frame['lat_n'],frame['lat_n']-h*frame['dlat_deg'],frame['lat_n']-h*frame['dlat_deg']])
    lon=np.array([frame['lon_w'],frame['lon_w']+w*frame['dlon_deg'],frame['lon_w']+w*frame['dlon_deg'],frame['lon_w']])
    ny,nx=geom.inverse(lat,lon);points=list(zip(lx+(nx+.5)/8192*810,ly+(ny+.5)/7572*749))
    draw.line(points+[points[0]],fill=(220,0,170),width=4)
    x,y=points[0];draw.line((x,y,lx+35,ly+715),fill=(220,0,170),width=3)
    text(lx+40,ly+700,'Magenta: inland test frame',small)
    text(lx,1040,'Raw drainage',heading)
    dw=580;dh=int(round(dw*h*dy/(w*dx)));dleft=lx+100;dtop=1090
    drain=np.full((dh,dw,3),246,np.uint8)
    if drainage is not None:
        for mask,color in ((drainage['major_channels'],(30,90,180)),(drainage['pits'],(210,35,25)),(fields['outlets'],(0,170,185))):
            yy,xx=np.nonzero(mask);drain[np.minimum(dh-1,yy*dh//h),np.minimum(dw-1,xx*dw//w)]=color
    page.paste(Image.fromarray(drain),(dleft,dtop));draw.rectangle((dleft,dtop,dleft+dw,dtop+dh),outline='black',width=2)
    y=dtop+dh+15
    y=wrap(lx,y,('Blue: >=1 km2 contributing area; red: raw sinks; cyan: witnessed exits.' if drainage is not None else
        'Drainage overlay unavailable in the retained verification report; no success inferred.'),face=small)
    y+=18
    def count(key):
        value=verified.get(key);return f'{value:,}' if isinstance(value,int) else 'not certified'
    def number(key):
        value=verified.get(key);return f'{value:.3f}' if isinstance(value,(int,float)) else 'not certified'
    for value in (f"11,864,181 cells; fixed verified: {count('fixed_cells')}.",
        f"Raw sinks: {count('raw_interior_pits')}; unconnected: {count('unconnected_cells')}.",
        f"Maximum final raise: {number('maximum_raise_m')} m.",
        'Magenta circle: exact anchor, enlarged symbol.',
        'Accepted manufactured component does not accept this real landscape.'):
        y=wrap(lx,y,value,face=small);y+=9
    y+=10;text(lx,y,'Final: v145 L2 / prior ft14 / range',heading,width=810);y+=52
    for label,key in (('Median slope (deg)','slope_p50_deg'),('90th slope (deg)','slope_p90_deg'),('1 km relief (m)','relief_1km_mw_m'),('Roughness exponent','structure_hurst')):
        row=state['reference_comparisons'][key];lo,hi=row['bounds'];value=row['value']
        previous_row=previous_state['reference_comparisons'][key]
        assert previous_row['bounds']==row['bounds'],'The comparison ranges must remain unchanged'
        shown=f'{value:.3f}' if value is not None else 'unavailable'
        prior_value=previous_row['value'];prior_shown=f'{prior_value:.3f}' if prior_value is not None else 'unavailable'
        y=wrap(lx,y,f'{label}: {shown} / {prior_shown} / {lo:.3f}-{hi:.3f}',face=small);y+=8
    y+=10;text(lx,y,'Initial: v145 L2 / prior ft14',heading,width=810);y+=52
    def initial_number(which,key):
        value=initial_comparison.get(which,{}).get(key)
        return f'{value:.6f}' if isinstance(value,(int,float)) and math.isfinite(value) else 'not certified'
    for label,key in (('Mean shift / bias (m)','mean_displacement_m'),
        ('Demeaned variance (m2)','demeaned_variance_m2'),
        ('Displacement RMS (m)','rms_displacement_m'),
        ('Median slope (deg)','median_slope_deg')):
        y=wrap(lx,y,f"{label}: {initial_number('current',key)} / {initial_number('previous',key)}",face=small);y+=8
    y=wrap(lx,y,'Displacement uses the measurement mask; slope uses complete stencils. All displacement is relative to the retained baseline.',face=small)
    y=wrap(lx,y,'RMS includes mean bias; it does not measure fine-detail retention.',face=small)
    for value in ('Shared tint and 315 deg / 45 deg light, 2x shading. No per-panel contrast stretch.',
        'Overviews reduced for display; detail insets preserve individual retained cells.',
        'Scientific acceptance and novelty remain unqualified. Full sea continuation and climate refinement are later work.'):
        y=wrap(lx,y+18,value,face=small)
    assert y<3815,('sidebar overflow',y)
    footer=3150
    for value in (f"Saved-output verification: {'PASS' if numerical_verified else 'HELD / INCOMPLETE'}. Raw drainage: {'PASS' if drainage_pass else 'NOT CERTIFIED'}. Morphology: UNREVIEWED.",
        'v145 bounded L2 initialization and realized cut are distinct retained stages. No final conditioning raises are permitted.',
        'Requested carving is shown before the constrained path selection. Scalar range overlap alone cannot accept terrain organization.',
        'This is the inland LP-E024 frame. Palan Sea lies outside it; Libera, Kunis and shelf generation remain separate.',
        'Review: are branching valleys, hill forms, detail and joins plausible without stepped terraces or repeated grid-aligned channels?',
        'No Earth height patches enter generation. Full land-and-sea production still requires qualified banks and the remaining plate stages.'):
        footer=wrap(40,footer,value,width=3700,face=body);footer+=20
    assert footer<3815
    target=a.out/'REVIEW.png';assert not target.exists();page.save(target)
    assert target.stat().st_size<30000000
    output=dict(layouts=1,width=page.width,height=page.height,image_sha256=sha(target),candidate_report_sha256=report_sha,
        candidate_blob_sha256=blob_sha,verification_sha256=sha(verification),renderer_sha256=sha(Path(__file__)),
        previous_report_sha256=previous_report_sha,displayed_initial_comparison=initial_comparison,
        house_renderer_sha256=sha(Path(RD.__file__)),locator_art_sha256=sha(art),detail_boxes_yxyx=boxes,text_boxes=text_boxes,
        retained_spacing_m_max=50,shading_exaggeration=2.,shade_transfer=[0.,1.],north_up=True,
        numerical_verification_passed=numerical_verified,candidate_drainage_pass=drainage_pass,
        displayed_negative_cut_cells=raised_cells,
        drainage_overlay_present=drainage is not None,scientific_acceptance=False,novelty_qualified=False,
        display_only_overview_reduction=True,render_peak_planning_bytes=1500000000)
    (a.out/'RENDER.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
