"""Review mapped open-water fronts against the explicit historical 20-mile width."""
from pathlib import Path
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import inventory_carrand_v4 as inv
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_front_review_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    r=load_json(paths['fronts']);pack=families.payload(r);falls=load_json(paths['falls']);box=falls['falls']['registered_bbox'];oy,ox=falls['patch']['native_origin_yx']
    with np.load(paths['patch'],allow_pickle=False) as a:wet=a['wet_after']
    with np.load(paths['whole_mask'],allow_pickle=False) as a:whole=a['water_feature_id']
    saral=load_json(paths['saral']);world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    bold=lambda n:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
    im=Image.new('RGB',(2190,1630),'#f7f5ef');d=ImageDraw.Draw(im);ink='#183642';muted='#566a70';colors=['#bd7636','#b74f50','#7471a3','#4a988c','#326e9e']
    d.text((35,25),'CARRAND FALLS | resolving the physical width',font=bold(36),fill=ink)
    d.text((35,80),'DECISION PLATE   Five curved fronts across the mapped open channel, compared with the earlier 20-mile width.',font=font(25),fill=muted)
    y0,y1,x0,x1=1528,1602,4540,4640;lat=math.radians(t[3]+t[5]*(y0+y1)/2);dy=world.planet.radius_m*abs(math.radians(t[5]))/1000;dx=world.planet.radius_m*abs(math.radians(t[1]))*math.cos(lat)/1000
    mh=1120;mw=round((x1-x0)*dx/((y1-y0)*dy)*mh);mx,my=75,170
    rgb=np.full((y1-y0,x1-x0,3),(225,220,204),np.uint8);rgb[wet[y0-oy:y1-oy,x0-ox:x1-ox]]=(123,183,201)
    im.paste(Image.fromarray(rgb).resize((mw,mh),Image.Resampling.NEAREST),(mx,my));d=ImageDraw.Draw(im)
    xy=lambda p:(mx+(p[1]-x0)/(x1-x0)*mw,my+(p[0]-y0)/(y1-y0)*mh)
    a=xy([box['y0'],box['x0']]);b=xy([box['y1'],box['x1']]);d.rectangle((*a,*b),outline='#a45355',width=3)
    for row,col in zip(r['fronts'],colors):
        seg=pack[row['id']+'_segments_native_yx']
        for p,q in seg:d.line([xy(p),xy(q)],fill=col,width=5)
    course=falls['falls']['course_native_yx'];d.line([xy(p) for p in course],fill='#eef4ed',width=2)
    for row,col in zip(r['fronts'][:2],colors[:2]):
        x,y=xy(row['native_yx']);d.ellipse((x-13,y-13,x+13,y+13),fill=col,outline='white',width=2);d.text((x-7,y-12),row['id'][-1],font=bold(21),fill='white')
    # One clear triad callout avoids labelling three 1.25 km gaps as three
    # overlapping large symbols at this full-channel scale.
    triad=np.array([v['native_yx'] for v in r['fronts'][2:]]).mean(axis=0);x,y=xy(triad)
    d.line([(x+5,y),(mx+mw+30,y+70),(mx+mw+75,y+70)],fill=ink,width=2);d.text((mx+mw-180,y+85),'3 / 4 / 5',font=bold(25),fill=ink)
    for a,b in [([1568,4550],[1568,4576]),([1560,4622],[1536,4622])]:
        ax,ay=xy(a);bx,by=xy(b);theta=math.atan2(by-ay,bx-ax);d.line([(ax,ay),(bx,by)],fill='white',width=5);d.polygon([(bx,by),(bx-15*math.cos(theta-.45),by-15*math.sin(theta-.45)),(bx-15*math.cos(theta+.45),by-15*math.sin(theta+.45))],fill='white')
    d.text((mx+20,my+590),'Open approach',font=bold(23),fill=ink);d.text((mx+mw-230,my+35),'North to estuary / sea',font=bold(22),fill=ink)
    d.text((mx+mw-90,my+105),'N',font=bold(24),fill=ink);d.line((mx+mw-80,my+180,mx+mw-80,my+140),fill=ink,width=3)
    d.text((a[0] if False else mx+20,my+mh-150),'Historical actual-width reference:',font=font(20),fill=ink)
    line_len=32.18688/((y1-y0)*dy)*mh;rx=mx+60;ry=my+mh-180
    d.line((rx,ry-line_len,rx,ry),fill=ink,width=4);d.line((rx-7,ry-line_len,rx+7,ry-line_len),fill=ink,width=3);d.line((rx-7,ry,rx+7,ry),fill=ink,width=3)
    d.text((rx+15,ry-line_len/2-28),'20 miles',font=bold(22),fill=ink);d.text((rx+15,ry-line_len/2+1),'32.2 km',font=font(21),fill=ink)
    d.text((mx+20,my+mh-105),'Red frame: approved Falls area.',font=font(21),fill=ink);d.text((mx+20,my+mh-73),'Coloured lines: proposed falling-water fronts.',font=font(21),fill=ink);d.text((mx+20,my+mh-41),'The former retaining strip stays open.',font=font(21),fill=ink)
    # Whole-system context includes the separately selected middle northern beds.
    bx,by,bw,bh=1120,170,700,480;base=np.full((*whole.shape,3),(231,226,210),np.uint8);base[whole>0]=(147,193,203)
    im.paste(Image.fromarray(base).resize((bw,bh),Image.Resampling.NEAREST),(bx,by));del base,whole;d=ImageDraw.Draw(im)
    loc=lambda p:(bx+(p[1]-2100)*bw/2760,by+(p[0]-1120)*bh/2304)
    main=next(f for f in saral['features'] if f['id']=='saral.main');key=next(k for k in main if k.startswith('course'));d.line([loc(p) for p in main[key]],fill='#a36643',width=3)
    for label,p in [('Saral',(2380,2470)),('Carrand',(2640,4110)),('Wuran',(1610,3640)),('Osul',(1280,3930))]:d.text(loc(p),label,font=bold(21),fill=ink)
    x,y=loc(falls['falls']['course_native_yx'][2]);d.ellipse((x-13,y-13,x+13,y+13),outline='#a45355',width=3);d.text((x-95,y-40),'Falls site',font=bold(21),fill='#a45355')
    d.text((1120,674),'Whole-system locator; local detail at left.',font=font(21),fill=muted)
    ty=745;d.text((1120,ty),'Mapped channel: proposed wet-front lengths',font=bold(27),fill=ink)
    for j,(row,col) in enumerate(zip(r['fronts'],colors)):
        py=ty+51+j*38;d.line((1120,py+15,1160,py+15),fill=col,width=5);d.text((1175,py),'Fall '+row['id'][-1],font=bold(23),fill=ink)
        km=row['total_wet_front_length_km'];d.text((1340,py),f'~{round(km/5)*5} km',font=font(23),fill=ink);d.text((1510,py),f'(~{round(km/1.609344)} miles)',font=font(23),fill=muted)
    for j,line in enumerate(['The mapped banks give roughly 50–70 km fronts.',
                             'The earlier R15 ruling specifies about 32 km (20 miles)',
                             'and explicitly says the map exaggerates this width.',
                             'Keeping 32 km would require a local bank refinement.',
                             'Using these wider fronts would update that older width.']):d.text((1120,1030+j*31),line,font=font(22),fill=ink if j in (0,4) else muted)
    d.text((35,1340),'The curved fronts stay inside the approved area and cross every mapped water route; the last three turn with the channel.',font=font(23),fill=ink)
    d.text((35,1380),'These lines are waterfall faces in continuous water, not land barriers. Width is awaiting your decision; no terrain has been narrowed.',font=font(22),fill=muted)
    d.line((35,1430,2145,1430),fill='#c7ceca',width=2)
    d.text((35,1454),'Which width should govern the physical build?',font=bold(29),fill=ink)
    d.text((35,1501),'A   Keep the mapped open banks and use these wider, channel-spanning fronts.',font=font(25),fill=ink)
    d.text((35,1541),'B   Keep the earlier ~20-mile actual width and refine the local banks around the Falls.',font=font(25),fill=ink)
    d.text((35,1590),'The selected middle northern beds, five-drop arrangement, ~400 m descent and northward estuary remain in force.',font=font(21),fill=muted)
    plate=report.with_name('CARRAND_FALLS_WIDTH_REVIEW_v1.png');im.save(plate)
    record=dict(schema='carrand-falls-width-review-v1',inputs=cfg['inputs'],plate=dict(path=plate.relative_to(ROOT).as_posix(),**file_identity(plate)),
                question='For Carrand Falls, should the physical build retain the mapped open banks and the wider curved fronts shown (about 50–70 km), or retain R15\u2019s earlier actual width of about 20 miles/32 km and refine the local banks? The former retaining barrier stays removed in either case.',
                options=['Use mapped wider fronts','Keep 20-mile width; refine banks'],decision_status='awaiting_author_clarification',
                reason='Explicit historical actual-width ruling conflicts with the width implied by the later accepted mapped footprint. R15-1 requires clarification for such map-scale exaggeration; no silent supersession or bank edit.',
                scope='Physical Falls width and corresponding local bank/front treatment only. Middle northern beds, five accepted centres, drop arrangement, site and northward estuary remain in force.',terrain_adopted=False)
    dest=report.with_name('CARRAND_FALLS_WIDTH_REVIEW_v1.json');write_new_json(dest,record);write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),plate=record['plate']))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(families.__file__))))
