"""Bare relief at native pitch with matched enhancement and true sections."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt


def render(old,data,out,save,digest):
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'loop/canyon_references'))
    from measure import paint
    canvas=Image.new('RGB',(1380,1570),'#f6f4ed')
    pen=ImageDraw.Draw(canvas)
    def label(x,y,msg,size=19,bold=False,color='#173738'):
        face='segoeuib' if bold else 'segoeui'
        pen.text((x,y),msg,font=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size),fill=color)
    label(32,18,'P14    /    The banks of the eastern plain',32,True)
    label(975,28,'E002    →    E023      •      13 Dec 2026',20)
    label(32,68,'Can you follow the banks and distinguish the inside of each bend without water colour?    North up    /    NW light',21)
    label(32,103,'32 km square   •   LP centre (3204, 6239.5)   •   50 m samples   •   Grey is outside the model   •   Original heights and shading')
    y,x=np.unravel_index(data['ids'],data['shape'])
    y=y+data['lo'][0]+320
    x=x+data['lo'][1]+320
    area=(x>=0)&(x<=640)&(y>=0)&(y<=640)
    p=y[area],x[area]
    axis=data['axis']+data['lo']+320
    maps=[]
    st=data['station']
    s=data['stage'][st]
    d=np.hypot(y-axis[st,0],x-axis[st,1])*50-data['radius'][st]
    use=(np.maximum(abs(x-320),abs(y-320))<=225)&~np.isfinite(data['water'])
    pairs=[]
    for a,b in ((0,100),(400,900)):
        mask=use&(d>=a)&(d<b)
        def rise(rec):
            return float(np.median(rec['ground'][mask]-s[mask]))
        pairs.append(dict(measure=f'median_rise_{a}_{b}_m',parent=rise(old),candidate=rise(data)))
    colors=['#a95827','#006868']
    for i,(rec,name) in enumerate(zip([old,data],['Prior_NW','Rebuilt_NW'])):
        left=32+675*i
        label(left,142,['C-032    /    Existing grade','C-034    /    Alluvial relief'][i],22,True,colors[i])
        z=np.full((641,641),np.nan)
        z[p]=rec['ground'][area]
        maps.append(z)
        missing=~np.isfinite(z)
        idx=distance_transform_edt(missing,return_indices=True,return_distances=False)
        rgb=np.array(paint(z[tuple(idx)]))
        rgb[missing]=[212,216,215]
        panel=Image.fromarray(rgb)
        panel.save(out/(name+'.png'))
        canvas.paste(panel,(left,183))
        pen.line((left+20,793,left+120,793),fill='#173738',width=4)
        label(left+26,763,'5 km',17,True)
        pen.rectangle((left+160,423,left+480,583),outline='#fcf5df',width=1)
        rel=np.zeros_like(z)
        rel[p]=z[p]-s[area]
        dy,dx=np.gradient(z[tuple(idx)],50,50)
        gain=1+np.clip(12*(.42*dx+.57*dy),-.43,.43)
        palette=np.array([[60,48,44],[122,87,59],[172,138,86],[199,180,128],[223,216,178],[248,246,221]])
        rgb=np.stack([np.interp(rel,[-3,0,1.5,3,5,8],c)*gain for c in palette.T],axis=-1)
        rgb[missing]=[212,216,215]
        detail=Image.fromarray(np.clip(rgb,0,255).astype('uint8')[240:400,160:480])
        canvas.paste(detail.resize((640,320),Image.Resampling.NEAREST),(left,913))
        for col in [300,340]:
            pos=left+2*(col-160)
            pen.line((pos,1233,pos,1243),fill='#173738',width=3)
    label(32,842,'Central 16 × 8 km    /    2× enlargement    •    Local slope shading amplified 12×    •    Both panels use the same scale',20,True)
    label(32,876,'Height above local water level in metres')
    for j,v in enumerate([-3,0,1.5,3,5,8]):
        u=424+116*j
        pen.rectangle((u,880,u+40,898),fill=tuple(palette[j].tolist()))
        label(u+48,873,str(v))
    label(32,1250,'Sections at the two ticks    /    North to south, 4 km across    •    Ground elevation in metres',20,True)
    label(1040,1250,'C-032',20,True,colors[0])
    label(1160,1250,'C-034',20,True,colors[1])
    for j,c in enumerate([300,340]):
        cy=int(axis[np.argmin(abs(axis[:,1]-c)*10000+abs(axis[:,0]-320)),0])
        lines=np.array([z[cy-40:cy+41,c] for z in maps])
        left=32+675*j
        label(left,1290,['1 km west','1 km east'][j],18,True)
        lo,hi=np.floor(np.nanmin(lines)),np.ceil(np.nanmax(lines))
        def py(v):return 1500-160*(v-lo)/(hi-lo)
        for v in (lo,(lo+hi)/2,hi):
            pen.line((left+70,py(v),left+639,py(v)),fill='#b8c6ba')
            label(left,py(v)-12,f'{v:g}',17)
        for line,color in zip(lines,colors):
            pen.line([(left+70+569*k/80,py(v)) for k,v in enumerate(line)],fill=color,width=3)
        for u,msg in [(70,'2 km N'),(330,'Axis'),(580,'2 km S')]:label(left+u,1515,msg,17)
    canvas.save(out/'COMPARISON.png')
    proposal=Path(__file__).resolve().parent/'build_r2/out/UNCONSTRAINED.npz'
    import json
    assert digest(proposal)==json.loads((proposal.parent/'BUILD.json').read_text())['proposal']
    with np.load(proposal) as f:
        raw=np.full((641,641),np.nan)
        raw[p]=f['ground'][area]
    panel=Image.new('RGB',(1380,1240),'#f6f4ed')
    pen=ImageDraw.Draw(panel)
    label(32,18,'P14    /    What survives drainage enforcement?',32,True)
    label(32,74,'Central 16 × 8 km    •    50 m samples enlarged 2×    •    North up    •    Bare ground    •    LP (3204, 6239.5)',21)
    label(32,115,'Normal lighting     /     NW',22,True)
    label(707,115,'Local height tint     /     slope shading amplified 12×',22,True)
    for row,z in enumerate([maps[0],raw,maps[1]]):
        top=185+row*352
        label(32,top-31,['01    C-032 baseline','02    Continuous proposal before drainage','03    C-034 fitted to the original receivers'][row],19,True)
        rgb=np.array(paint(z[tuple(idx)]))
        rgb[missing]=[212,216,215]
        if row==1:
            Image.fromarray(rgb).save(out/'Proposed_NW.png')
        rel=np.zeros_like(z)
        rel[p]=z[p]-s[area]
        dy,dx=np.gradient(z[tuple(idx)],50,50)
        gain=1+np.clip(12*(.42*dx+.57*dy),-.43,.43)
        local=np.stack([np.interp(rel,[-3,0,1.5,3,5,8],c)*gain for c in palette.T],axis=-1)
        for left,img in [(32,rgb),(707,local)]:
            detail=Image.fromarray(np.clip(img,0,255).astype('uint8')[240:400,160:480])
            panel.paste(detail.resize((640,320),Image.Resampling.NEAREST),(left,top))
    panel.save(out/'STAGES.png')
    panel.resize((828,744),Image.Resampling.LANCZOS).save(out/'STAGES_SMALL.png')
    canvas.resize((828,942),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    save('CLAIMS.json',dict(candidate='C-034',changed='Build connected bank and terrace surfaces before fitting the fixed drainage graph.',
         expect_visible=[dict(where='Central bank detail',what='Variable widths and bank steepness around a fixed channel.')],
         expect_measured=pairs,protected_kept=['Water levels and submerged bed','P14 district and shoreline crossings'],
         not_claimed='Visual acceptance, physical calibration or production coverage.',plate_sha256=digest(out/'COMPARISON.png')))
