"""Single comparison plate, with original reference lighting and 50 m pixel pitch."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt
import sys

def render(data,D,out,checked,report,save,digest):
    sys.path.insert(0,str(D.parent.parent/'loop/canyon_references'))
    from measure import paint
    core=Image.open(checked(D.parent/'c01111/candidate_r1/out/CANDIDATE-FULL-50m.png','bb4cd485196421c16daabd43fe7eed13ac5b54db926dd8699dd8539a3dc59d1a')).convert('RGB')
    approved=Image.open(checked(D.parent/'c00810/candidate_r2/out/CANDIDATE-FULL-50m.png','221ad0b25fe2f8956a34cffe09071f084c83fb9e5f084fc85bff780d1a305153')).convert('RGB')
    assert core.size==approved.size==(641,641)
    y,x=np.unravel_index(data['ids'],data['shape'])
    y+=data['lo'][0]+320
    x+=data['lo'][1]+320
    mask=(x>=0)&(x<=640)&(y>=0)&(y<=640)
    p=y[mask],x[mask]
    canvas=Image.new('RGB',(2020,1670),'#f6f4ed')
    draw=ImageDraw.Draw(canvas)
    def text(x,y,msg,sz=21,color='#193938',bold=False):
        draw.text((x,y),msg,font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',sz),fill=color)
    text(30,17,'P12    /    The eastern outlet',34,bold=True)
    text(1510,22,'C-015     •     District join     /     12 Dec 2026',22)
    text(30,70,'E002 flows north into E023 at the centre line. The river then turns east toward the sea.    32 km square    ·    North up    ·    50 m per pixel',22)
    cols=[30,690,1350]
    for i,(key,water,title) in enumerate([('before',None,'01    Before grading'),('initial','initial_stage','02    Initial channel'),('ground','water','03    After runoff and sediment feedback')]):
        z=np.full((641,641),np.nan)
        z[p]=data[key][mask]
        missing=~np.isfinite(z)
        idx=distance_transform_edt(missing,return_indices=True,return_distances=False)
        rgb=np.array(paint(z[tuple(idx)]))
        if water:
            wet=np.zeros_like(missing)
            wet[p]=np.isfinite(data[water][mask])
            rgb[wet]=[33,107,134]
        rgb[missing]=[222,226,222]
        rgb[missing&((np.indices(missing.shape).sum(0)%12)<2)]=[192,200,197]
        panel=Image.fromarray(rgb)
        panel.save(out/(key+'.png'))
        text(cols[i],126,title,23,bold=True)
        canvas.paste(panel,(cols[i],167))
    text(30,828,'Blue marks water. Hatching marks excluded ground. The footprint spans the frame but leaves gaps. These panels use the same lighting and vertical scale.',21)
    text(30,894,'P12    /    Longitudinal section',23,bold=True)
    for k,label in enumerate(['C-011    /    Prior canyon baseline','C-008    /    Author-approved canyon reference']):
        text(cols[k+1],894,label,22,bold=True)
    canvas.paste(core,(690,943))
    canvas.paste(approved,(1350,943))
    draw.rectangle((30,943,671,1583),fill='#eaece5')
    xs=111+data['along']/data['along'][-1]*505
    for v in (0,10,20):
        yy=1260-10*v
        draw.line((111,yy,616,yy),fill='#c2ccc5')
        text(49,yy-13,str(v)+' m',17)
    for heights,color in [(data['stage'],'#216b86'),(data['stage']-data['depth'],'#994b27')]:
        draw.line(list(zip(xs,1260-10*heights)),fill=color,width=4)
    text(109,975,'Water surface',19,'#216b86',True)
    text(342,975,'Channel bed',19,'#994b27',True)
    text(101,1304,'Source',18)
    text(414,1304,'First sea contact',18)
    text(58,1361,'Distance follows the original route stations.',19)
    text(58,1404,'The chart ends at the first 0 m sea sample.',19)
    text(58,1447,'Sediment and runoff are diagnostic proxies.',19)
    text(58,1490,'The canyon images preserve the review baseline.',19)
    text(58,1522,'They depict a different landscape.',19)
    text(30,1612,'P12   /   Engineering comparison only. The full channel and the source-to-shore checks are in the saved candidate record.',21)
    canvas.save(out/'COMPARISON.png')
    canvas.resize((1010,835),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    save('CLAIMS.json',dict(candidate='C-015',
        changed='Use downstream water and bed constraints and upstream contributions to grade the P12 valley across the district join.',
        expect_visible=[dict(where='Centre of the P12 panels',what='A connected water ribbon crosses the district boundary and broadens after feedback.')],
        expect_measured=[dict(measure='wet_samples',parent=report['initial']['wet'],candidate=report['final']['wet']),
            dict(measure='maximum_axis_depth_m',parent=report['initial']['axis_depth_max'],candidate=report['final']['axis_depth_max'])],
        protected_kept=['P12 source, district handoff and marine receiver','Excluded native land remains masked','Existing canyon surfaces unchanged'],
        not_claimed='Calibrated hydrology, production terrain, an unmasked 30 km square or canyon improvement.',
        plate_sha256=digest(out/'COMPARISON.png')))
