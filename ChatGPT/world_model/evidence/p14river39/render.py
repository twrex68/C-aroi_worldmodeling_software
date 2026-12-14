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
    label(32,68,'Does the river narrow and open out in response to the terrain?    North up    /    NW light',21)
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
    use=(np.maximum(abs(x-320),abs(y-320))<=225)&~np.isfinite(data['water'])&~np.isfinite(old['water'])
    pairs=[]
    for a,b in ((0,100),(400,900)):
        mask=use&(d>=a)&(d<b)
        def rise(rec):
            return float(np.median(rec['ground'][mask]-s[mask]))
        pairs.append(dict(measure=f'median_rise_{a}_{b}_m',parent=rise(old),candidate=rise(data)))
    colors=['#a95827','#006868']
    for i,(rec,name) in enumerate(zip([old,data],['Prior_NW','Rebuilt_NW'])):
        left=32+675*i
        label(left,142,['C-038    /    Existing grade','C-039    /    Variable river sections'][i],22,True,colors[i])
        z=np.full((641,641),np.nan)
        z[p]=rec['ground'][area]
        maps.append(z)
        water=np.full_like(z,np.nan)
        water[p]=rec['water'][area]
        wet=np.isfinite(water)
        top=np.where(wet,water,z)
        surface=np.array(paint(top))
        fraction=np.clip((water[wet]-z[wet])/5.,0,1)[:,None]
        surface[wet]=np.rint([126,164,158]+fraction*np.array([-65,-57,-38])).astype('uint8')
        Image.fromarray(surface).save(out/(name+'_Water.png'))
        missing=~np.isfinite(z)
        idx=distance_transform_edt(missing,return_indices=True,return_distances=False)
        rgb=np.array(paint(z[tuple(idx)]))
        rgb[missing]=[212,216,215]
        panel=Image.fromarray(rgb)
        panel.save(out/(name+'.png'))
        canvas.paste(panel,(left,183))
        pen.line((left+20,793,left+120,793),fill='#173738',width=4)
        label(left+26,763,'5 km',17,True)
        detail=panel.crop((160,240,480,400))
        canvas.paste(detail.resize((640,320),Image.Resampling.NEAREST),(left,913))
        for col in [300,340]:
            pos=left+2*(col-160)
            pen.line((pos,1233,pos,1243),fill='#173738',width=3)
    label(32,842,'Central 16 × 8 km    /    2× enlargement under the same normal lighting',20,True)
    label(32,875,'The ticks below each panel mark the two sections. All panels show bare ground without a water overlay.')
    label(32,1250,'Sections at the two ticks    /    North to south, 4 km across    •    Ground elevation in metres',20,True)
    label(1040,1250,'C-038',20,True,colors[0])
    label(1160,1250,'C-039',20,True,colors[1])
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
    rgb=np.array(paint(raw[tuple(idx)]))
    rgb[missing]=[212,216,215]
    Image.fromarray(rgb).save(out/'Proposed_NW.png')
    canvas.resize((828,942),Image.Resampling.LANCZOS).save(out/'PREVIEW.png')
    save('CLAIMS.json',dict(candidate='C-039',changed='Vary width and cross-sectional depth with bends and valley confinement.',
         expect_visible=[dict(where='Full window',what='Changing channel widths and varying banks through the bends.')],
         expect_measured=pairs,protected_kept=['Water levels and descending axis bed','P14 district and shoreline crossings'],
         not_claimed='Visual acceptance, physical calibration or production coverage.',plate_sha256=digest(out/'COMPARISON.png')))
