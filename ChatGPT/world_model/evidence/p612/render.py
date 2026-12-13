"""Single comparison plate, with original reference lighting and 50 m pixel pitch."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt
import sys

def render(data,D,out,checked,report,save,digest):
    sys.path.insert(0,str(D.parent.parent/'loop/canyon_references'))
    from measure import paint
    y,x=np.unravel_index(data['ids'],data['shape'])
    y+=data['lo'][0]+320
    x+=data['lo'][1]+320
    mask=(x>=0)&(x<=640)&(y>=0)&(y<=640)
    p=y[mask],x[mask]
    canvas=Image.new('RGB',(2020,1670),'#f6f4ed')
    draw=ImageDraw.Draw(canvas)
    def text(x,y,msg,sz=21,color='#193938',bold=False):
        draw.text((x,y),msg,font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',sz),fill=color)
    text(30,17,'P14    /    The eastern outlet',34,bold=True)
    text(1510,22,'C-016     •     District join     /     12 Dec 2026',22)
    text(30,70,'E002 flows east into E023 at the centre line and continues to the northeast shore.    32 km square    ·    North up    ·    50 m per pixel',22)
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
    text(30,828,'Blue marks water. All 641 × 641 samples are present. All maps share the same lighting and height scale. The district boundary runs down the centre.',21)
    text(30,894,'04    Bed profiles across the river',23,bold=True)
    text(30,950,'Initial grade',19,'#926635',True)
    text(220,950,'After feedback',19,'#216b86',True)
    text(30,993,'North to south   /   elevation in metres',18)
    axis=data['axis']+data['lo']+320
    maps=[]
    for i,key in enumerate(['initial','ground']):
        z=np.full((641,641),np.nan)
        z[p]=data[key][mask]
        maps.append(z)
        rgb=np.array(paint(z[tuple(idx)]))
        rgb[missing]=[222,226,222]
        rgb[missing&((np.indices(missing.shape).sum(0)%12)<2)]=[192,200,197]
        left=cols[i+1]
        text(left,894,['05    Initial bed without water overlay','06    Final bed without water overlay'][i],22,bold=True)
        canvas.paste(Image.fromarray(rgb),(left,943))
        for h in range(944,1580,14):
            draw.line((left+320,h,left+320,h+6),fill='#704323',width=1)
    for j,c in enumerate([300,340]):
        cy=int(axis[np.argmin(abs(axis[:,1]-c)*10000+abs(axis[:,0]-320)),0])
        rr=np.arange(max(0,cy-40),min(641,cy+41))
        top=1090+265*j
        text(30,top-50,['A    1 km west','B    1 km east'][j],21,bold=True)
        for left in cols[1:]:
            text(left+c-7,943+rr[0]-31,'AB'[j],19,'#833f20',True)
            for ry in [rr[0],rr[-1]]:
                draw.line((left+c-5,943+ry,left+c+5,943+ry),fill='#833f20',width=3)
        lines=np.array([z[rr,c] for z in maps])
        lo=np.floor(np.nanmin(lines))
        hi=np.ceil(np.nanmax(lines))
        for v in [lo,(lo+hi)/2,hi]:
            yp=top+152*(hi-v)/(hi-lo)
            draw.line((102,yp,624,yp),fill='#c2ccc5')
            text(32,yp-13,f'{v:g}',18)
        for line,color in zip(lines,['#926635','#216b86']):
            for k in range(len(rr)-1):
                if np.isfinite(line[k:k+2]).all():
                    draw.line([(102+522*h/(len(rr)-1),top+152*(hi-line[h])/(hi-lo)) for h in [k,k+1]],fill=color,width=3)
        text(99,top+162,'2 km N',17)
        text(328,top+162,'Axis',17)
        text(561,top+162,'2 km S',17)
    text(30,1612,'P14   /   Engineering comparison only. Brown dashes mark the district boundary. Paired ticks mark the ends of each section.',21)
    canvas.save(out/'COMPARISON.png')
    canvas.resize((1010,835),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    save('CLAIMS.json',dict(candidate='C-016',
        changed='Use downstream water and bed constraints and upstream contributions to grade the P14 valley across the district join.',
        expect_visible=[dict(where='Centre of the P14 panels',what='A connected water ribbon crosses the district boundary and broadens after feedback.')],
        expect_measured=[dict(measure='wet_samples',parent=report['initial']['wet'],candidate=report['final']['wet']),
            dict(measure='maximum_axis_depth_m',parent=report['initial']['axis_depth_max'],candidate=report['final']['axis_depth_max'])],
        protected_kept=['P14 source, district handoff and marine receiver','Excluded native land remains masked','Existing canyon surfaces unchanged'],
        not_claimed='Calibrated hydrology, production terrain, or canyon improvement.',
        plate_sha256=digest(out/'COMPARISON.png')))



