"""One R117 review layout from independently checked saved inland terrain.

Reuse Pillow, the house tint/light and exact native-art geographic registration.
Overview resampling is display only; retained arrays remain at their 50 m grid.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,os,traceback
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import cearoi_render_v2 as RD
import cearoi_metric_v1 as M
import cearoi_s12_sheet_geom_v3 as G
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'lp5012'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
try:
    candidate=D/'candidate_r1/out';verify=D/'verify_r2/out';v=read(verify/'VERIFICATION.json');state=read(candidate/'REPORT.json')
    assert v['verification_passed'] and v['candidate_report_sha256']==sha(candidate/'REPORT.json')
    entry=read(candidate/'journal/commit-000001.json');blob=candidate/'journal'/entry['blob']['path'];assert sha(blob)==v['checkpoint_blob_sha256']
    assert sha(verify/'DRAINAGE.npz')==v['drainage_sha256']
    with np.load(blob,allow_pickle=False) as f:fields={key:f[key] for key in ('baseline_m','initial_m','height_m','conditioning_delta_m','authored_fixed','context_fixed','outlets')}
    with np.load(verify/'DRAINAGE.npz',allow_pickle=False) as f:major=f['major_channels'];pits=f['pits']
    p=state['profile'];frame=p['metric_frame'];h,w=fields['height_m'].shape
    assert (h,w)==(4179,2839)
    art=R/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png'
    Image.MAX_IMAGE_PIXELS=100000000
    with Image.open(art) as image:
        assert image.size==(8192,7572);locator=image.convert('RGB').resize((810,749),Image.Resampling.LANCZOS)
    # Claim only after all saved-input checks, before rendering the new layout.
    lp=B/'repair25_approved_cycle_20261101.json';before=sha(lp);ledger=read(lp)
    cl=ledger['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']
    assert cl['comparison_layouts_used_cumulative']==126 and cl['comparison_layouts_remaining']==1 and not (D/'LAYOUT_CLAIM.json').exists()
    claim=dict(layout=127,approval=p['authority']['approval'],candidate_sha256=sha(candidate/'REPORT.json'),written_utc=datetime.now(timezone.utc).isoformat())
    cl['comparison_layouts_used_cumulative']=127;cl['comparison_layouts_remaining']=0;ledger['inland_50m_layout_claim']=claim
    assert sha(lp)==before;temp=lp.with_name(lp.name+'.layout.tmp')
    with temp.open('xb') as f:f.write((json.dumps(ledger,indent=2,ensure_ascii=False)+'\n').encode());f.flush();os.fsync(f.fileno())
    os.replace(temp,lp);(D/'LAYOUT_CLAIM.json').write_text(json.dumps(claim,indent=2)+'\n',encoding='utf-8');a.out.mkdir(exist_ok=False)
    page=Image.new('RGB',(4800,3600),'white');draw=ImageDraw.Draw(page)
    font=lambda size:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',size)
    title=font(49);heading=font(35);body=font(30);small=font(26)
    def text(x,y,value,f=body,color=(25,30,35)):
        assert x+draw.textlength(value,font=f)<page.width and y+f.size<page.height,(x,y,value)
        draw.text((x,y),value,font=f,fill=color)
    def wrap(x,y,value,width=820,f=body):
        line=''
        for word in value.split():
            if draw.textlength((line+' '+word).strip(),font=f)>width:
                text(x,y,line,f);y+=f.size+9;line=word
            else:line=(line+' '+word).strip()
        if line:text(x,y,line,f);y+=f.size+9
        return y
    text(40,25,'Lishan and Palantine: first inland A1 terrain test at 50 m',title)
    status='CONNECTED / MORPHOLOGY UNDER REVIEW' if v['candidate_drainage_pass'] else 'HELD: UNCONNECTED DRAINAGE / DIAGNOSTIC REVIEW'
    text(40,95,status,heading,(20,85,70) if v['candidate_drainage_pass'] else (160,35,30))
    text(40,145,'Same fixed anchor and context; seed 20261112. Common house tint/light; 2x shading exaggeration. North is up.',body)
    cols=[40,1000,1960,2920];top=245;pw=850
    dy=frame['dlat_deg']*M.KM_PER_DEG*1000;meanlat=frame['lat_n']-h*frame['dlat_deg']/2
    dx=frame['dlon_deg']*M.KM_PER_DEG*1000*np.cos(np.radians(meanlat));ph=int(round(pw*h*dy/(w*dx)))
    assert ph<1300
    anchor=read(R/read(R/p['authority']['request']['path'])['profile']['path'])['anchor_yx']
    def physical_rgb(field,y0=0):
        # Same house light equation, with the registered per-row physical step.
        gy,gx=np.gradient(field.astype(float));ys=np.arange(y0,y0+field.shape[0]);lat=frame['lat_n']-(ys+.5)*frame['dlat_deg']
        ex=frame['dlon_deg']*M.KM_PER_DEG*1000*np.cos(np.radians(lat))
        gy*=2/dy;gx*=2/ex[:,None];az=np.radians(315.);alt=np.radians(45.)
        shade=np.clip((np.sin(alt)+np.cos(alt)*(gx*np.cos(az)-gy*np.sin(az)))/np.sqrt(1+gx*gx+gy*gy),0,1)
        return np.clip(RD.hypso_tint(field)*(.35+.65*shade[...,None]),0,255).astype(np.uint8)
    def panel(pic,x,label):
        text(x,top-52,label,heading);page.paste(Image.fromarray(pic).resize((pw,ph),Image.Resampling.LANCZOS),(x,top))
        draw.rectangle((x,top,x+pw,top+ph),outline=(60,60,60),width=2)
        text(x,top+ph+8,f"{frame['lon_w']:.3f} to {frame['lon_w']+w*frame['dlon_deg']:.3f} E",small)
        text(x,top+ph+43,f"{frame['lat_n']-h*frame['dlat_deg']:.3f} to {frame['lat_n']:.3f} N",small)
        bar=int(round(20000/(w*dx)*pw));draw.rectangle((x+18,top+ph-78,x+bar+55,top+ph-12),fill='white')
        draw.line((x+30,top+ph-30,x+30+bar,top+ph-30),fill='black',width=5);text(x+30,top+ph-70,'20 km',small)
    panel(physical_rgb(fields['baseline_m']),cols[0],'1. Coarse control baseline')
    panel(physical_rgb(fields['height_m']),cols[1],'2. Generated final terrain')
    # Binary max aggregation preserves narrow drainage in the overview only.
    drain=np.full((ph,pw,3),246,np.uint8)
    for mask,col in ((major,(30,90,180)),(pits,(210,35,25)),(fields['outlets'],(0,170,185))):
        yy,xx=np.nonzero(mask);drain[np.minimum(ph-1,yy*ph//h),np.minimum(pw-1,xx*pw//w)]=col
    text(cols[2],top-52,'3. Raw drainage (>=1 km2)',heading);page.paste(Image.fromarray(drain),(cols[2],top));draw.rectangle((cols[2],top,cols[2]+pw,top+ph),outline='black',width=2)
    text(cols[2],top+ph+8,'Blue: channels; red: raw sinks.',small);text(cols[2],top+ph+43,'Cyan: witnessed boundary exits.',small)
    cut=-fields['conditioning_delta_m'];maximum=max(float(cut.max()),1e-12);fraction=cut/maximum
    colors=np.array([[255,255,240],[250,195,100],[180,65,45],[65,10,80]],float)
    pic=np.stack([np.interp(fraction,[0,.15,.5,1],colors[:,k]) for k in range(3)],axis=-1).astype(np.uint8)
    panel(pic,cols[3],'4. Additional connectivity cut')
    for i,amount in enumerate((0,.15,.5,1)):
        x=cols[3]+i*210;col=tuple(np.rint([np.interp(amount,[0,.15,.5,1],colors[:,k]) for k in range(3)]).astype(int))
        draw.rectangle((x,top+ph+88,x+30,top+ph+115),fill=col);text(x+39,top+ph+84,f'{amount*maximum:.2f} m',small)
    # Explicit marker is a display symbol, not an enlarged fixed feature.
    for x in cols[:2]:
        ax=x+(anchor[1]+.5)/w*pw;ay=top+(anchor[0]+.5)/h*ph
        draw.ellipse((ax-7,ay-7,ax+7,ay+7),outline=(220,0,170),width=4)
    # Maximum absolute terrain change and a fixed representative interior window.
    change=np.abs(fields['height_m'].astype(float)-fields['baseline_m']);peak=np.unravel_index(np.argmax(change),change.shape)
    centres=[peak,(int(.65*h),int(.65*w))];boxes=[];detailtop=1960
    for i,(cy,cx) in enumerate(centres):
        y0=int(np.clip(cy-256,0,h-512));x0=int(np.clip(cx-256,0,w-512));box=[y0,y0+512,x0,x0+512];boxes.append(box)
        for index,key in enumerate(('initial_m','height_m')):
            x=cols[2*i+index];label=f"{'A' if i==0 else 'B'}. {'Initial' if index==0 else 'Final'}: {'maximum change' if i==0 else 'fixed interior'}"
            text(x,detailtop-52,label,heading);im=physical_rgb(fields[key][y0:y0+512,x0:x0+512],y0)
            page.paste(Image.fromarray(im).resize((850,850),Image.Resampling.NEAREST),(x,detailtop));draw.rectangle((x,detailtop,x+850,detailtop+850),outline='black',width=2)
            text(x,detailtop+862,'512 x 512 retained cells; about 25.5 km across.',small)
            text(x,detailtop+900,f"Centre {frame['lat_n']-(y0+256)*frame['dlat_deg']:.3f} N, {frame['lon_w']+(x0+256)*frame['dlon_deg']:.3f} E",small)
            draw.rectangle((x+20,detailtop+756,x+226,detailtop+827),fill='white');draw.line((x+35,detailtop+806,x+202,detailtop+806),fill='black',width=4);text(x+35,detailtop+766,'5 km (approx.)',small)
        x=cols[1];rect=(x+x0/w*pw,top+y0/h*ph,x+(x0+512)/w*pw,top+(y0+512)/h*ph)
        draw.rectangle(rect,outline=(220,0,170) if i==0 else (0,90,170),width=3);text(rect[0]+4,rect[1]+4,'A' if i==0 else 'B',heading)
    # Registered author art gives the continental locator, not a generic basemap.
    lx=3900;ly=245;text(lx,top-52,'Location in Lishan / Palantine',heading);page.paste(locator,(lx,ly))
    ng=G.sheet_geom('lp');lat=np.array([frame['lat_n'],frame['lat_n'],frame['lat_n']-h*frame['dlat_deg'],frame['lat_n']-h*frame['dlat_deg']]);lon=np.array([frame['lon_w'],frame['lon_w']+w*frame['dlon_deg'],frame['lon_w']+w*frame['dlon_deg'],frame['lon_w']])
    ny,nx=ng.inverse(lat,lon);points=list(zip(lx+(nx+.5)/8192*810,ly+(ny+.5)/7572*749));draw.line(points+[points[0]],fill=(220,0,170),width=4)
    x,y=points[0];draw.line((x,y,lx+35,ly+715),fill=(220,0,170),width=3);text(lx+40,ly+700,'Magenta: test frame',small)
    y=1040
    for value in (f"11,864,181 cells; {v['fixed_cells']:,} fixed.",f"Anchor preserved: {v['anchor_height_m']:.6f} m.",
        f"Raw sinks: {v['raw_interior_pits']:,}.",f"Cells not reaching exits: {v['unconnected_cells']:,}.",
        f"Maximum final raise: {v['maximum_raise_m']:.3f} m.",f"Maximum repair cut: {v['maximum_cut_m']:.3f} m.",
        'All boundary crossings independently checked.', 'Magenta circle: exact anchor (enlarged symbol).'):
        y=wrap(lx,y,value);y+=9
    y+=20;text(lx,y,'Final value / Earth reference range',heading);y+=55
    for label,key in [('Median slope (deg)','slope_p50_deg'),('90th slope (deg)','slope_p90_deg'),('1 km relief (m)','relief_1km_mw_m'),('Roughness exponent','structure_hurst')]:
        row=state['reference_comparisons'][key];lo,hi=row['bounds'];y=wrap(lx,y,f"{label}: {row['value']:.3f} / {lo:.3f}-{hi:.3f}");y+=12
    y+=20
    for value in ('Height tint: the unchanged house elevation palette. Shared 315-degree light at 45-degree altitude; 2x shading exaggeration.',
        'The overview is reduced for display. Insets retain individual 50 m cells; the saved numerical terrain is not downsampled.',
        'Review branching, hills/valleys, repeated direction patterns, retained detail and joins to the fixed context.',
        'Relative Earth landform measurements inform new terrain. No Earth height patch enters generation.',
        'Full sea continuation, complete optional authored fields, novelty acceptance and climate-driven refinement remain open.'):
        y=wrap(lx,y,value,f=small);y+=22
    assert y<3500
    footer=3090
    for value in (f"Exact input custody and numerical measurements: VERIFIED. Terrain drainage: {'PASS' if v['candidate_drainage_pass'] else 'FAIL, HELD'}. Morphology and novelty: under review.",
        'Initial receiving-height adjustment is separate from final connectivity cutting. Initial and all diagnostic stages remain retained.',
        'This plate covers the inland LP-E024 component. Palan Sea connection and the wider regional build remain later work.',
        'Decision: inspect terrain organization and preservation before any refinement or further terrain attempt. Scalar ranges alone are not acceptance.'):
        footer=wrap(40,footer,value,width=3700,f=body);footer+=20
    target=a.out/'REVIEW.png';page.save(target);assert target.stat().st_size<30000000
    report=dict(layouts=1,width=4800,height=3600,image_sha256=sha(target),candidate_report_sha256=sha(candidate/'REPORT.json'),
        verification_sha256=sha(verify/'VERIFICATION.json'),house_renderer_sha256=sha(Path(RD.__file__)),renderer_sha256=sha(Path(__file__)),
        locator_art_sha256=sha(art),detail_boxes_yxyx=boxes,retained_spacing_m_max=50,shading_exaggeration=2.,candidate_drainage_pass=v['candidate_drainage_pass'],
        scientific_acceptance=False,display_only_overview_reduction=True)
    (a.out/'RENDER.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    a.out.mkdir(exist_ok=True);(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
