"""Internal hill geometry inspection with declared display contrast and VE."""
import json
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def main(a):
    from PIL import Image,ImageDraw,ImageFont
    assert declared.record()['declaration']['no_world_region']
    root=Path('F:/LP-terrain/ChatGPT/world_model/evidence/hs96/build_r2/out')
    with np.load(root/'hill-structure-513.npz') as d:
        z=d['height_m'];regional=d['regional_m'];axis=d['axis_m']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    gy,gx=np.gradient(z,50.)
    light=np.clip((.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy),0,1)
    delta=z-regional
    amount=np.clip(delta/160.,0,1)
    low=np.array([224.,227.,205.]);high=np.array([150.,123.,78.])
    rgb=low[None,None,:]*(1-amount[:,:,None])+high[None,None,:]*amount[:,:,None]
    rgb*=np.clip(1.+3.*(light-.70),.25,1.4)[:,:,None]
    levels=np.floor(delta/10.)
    contour=np.zeros(z.shape,bool)
    contour[1:,:]|=levels[1:,:]!=levels[:-1,:]
    contour[:,1:]|=levels[:,1:]!=levels[:,:-1]
    rgb[contour]*=.72
    rgb=np.uint8(np.clip(rgb,0,255))
    canvas=Image.new('RGB',(1700,1140),'white');draw=ImageDraw.Draw(canvas)
    draw.text((15,10),'INTERNAL GEOMETRY CHECK | hill structure r2 | no LP binding or F3 qualification',font=font,fill='black')
    draw.text((15,47),'Plan: 50 m cells; 10 m relative-height contours; lighting contrast x3; no elevation exaggeration',font=small,fill='black')
    canvas.paste(Image.fromarray(rgb).resize((800,800),Image.Resampling.NEAREST),(15,78))
    # Rendering decimation only. Scientific elevation and plan remain 50 m.
    sample=np.arange(0,513,4);zz=z[np.ix_(sample,sample)]
    xx,yy=np.meshgrid(axis[sample],axis[sample]);hh=zz-np.median(z)
    u=(xx-yy)*.7071;v=(xx+yy)*.33-8.*hh
    sx=850.+(u-u.min())/(u.max()-u.min())*820.
    sy=95.+(v-v.min())/(v.max()-v.min())*650.
    draw.text((860,47),'Oblique: vertical exaggeration x8, explicitly for low relief',font=small,fill='black')
    faces=[]
    for iy in range(len(sample)-1):
        for ix in range(len(sample)-1):
            ids=((iy,ix),(iy+1,ix),(iy+1,ix+1),(iy,ix+1))
            pts=[(float(sx[t]),float(sy[t])) for t in ids]
            color=tuple(int(c) for c in rgb[sample[iy],sample[ix]])
            faces.append((iy+ix,pts,color))
    for _,pts,color in sorted(faces,reverse=True,key=lambda f:f[0]):draw.polygon(pts,fill=color)
    draw.text((15,905),'Native centre EW profile: actual elevations in metres; horizontal distance in km',font=small,fill='black')
    lo,hi=float(z[256].min()),float(z[256].max())
    px=20.+np.arange(513)/512*790.
    py=1100.-(z[256]-lo)/(hi-lo)*150.
    draw.line(list(zip(px.tolist(),py.tolist())),fill=(45,55,30),width=2)
    draw.text((20,930),f'{hi:.1f} m',font=small,fill='black')
    draw.text((20,1107),f'{lo:.1f} m      -12.8 km                                    +12.8 km',font=small,fill='black')
    canvas.save(a.out/'HILL-GEOMETRY.png')
    (a.out/'ASSESSMENT.json').write_text(json.dumps(dict(status='INTERNAL_GEOMETRY_INSPECTION',
        render_only=True,plan_lighting_contrast=3.,oblique_vertical_exaggeration=8.,
        scientific_grid_m=50.,oblique_display_decimation=4,author_review_requested=False,
        final_fine_operator_present=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
