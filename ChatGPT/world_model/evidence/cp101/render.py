"""Internal coupled-geometry comparison, with physical normals and true profiles."""
import json
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def colors(z):
    gy,gx=np.gradient(z,50.)
    light=(.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy)
    brightness=np.clip(1.+.64*(light-.70),.58,1.27)
    stops=[0,80,200,330,500,675,900,1400]
    palette=np.array([[190,188,154],[169,170,138],[146,153,125],[143,143,124],
                      [160,154,138],[187,179,160],[218,211,191],[238,235,223]])
    rgb=np.stack([np.interp(z,stops,palette[:,k]) for k in range(3)],axis=2)*brightness[:,:,None]
    return np.uint8(np.clip(rgb,0,255))


def main(a):
    from PIL import Image,ImageDraw,ImageFont
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/cp101')
    canvas=Image.new('RGB',(1700,2150),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    draw.text((20,10),'INTERNAL COUPLED GEOMETRY | native 50 m | analytical guides | F3 qualification pending',font=font,fill='black')
    record=[]
    for row,family in enumerate(('canyon_mesa','sharp_alpine','hill_plain')):
        old=base/'build_r3/out'/f'{family}-4000.npz'
        new=base/'ordered_r2/out'/f'{family}-4000.npz'
        with np.load(old) as d:baseline=d['height_m']
        with np.load(new) as d:z=d['height_m'];axis=d['axis_m'];floor=d['floor'];roles=d['role']
        crop=(axis>=-4000.)&(axis<=4000.)
        for col,values in enumerate((baseline,z)):
            x,y=20+col*830,70+row*690
            draw.text((x,y),family.replace('_',' ')+' / '+('joint heights' if col==0 else 'joint heights and surface roles'),font=font,fill='black')
            plan=Image.fromarray(colors(values)[np.ix_(crop,crop)]).resize((640,640),Image.Resampling.NEAREST)
            canvas.paste(plan,(x,y+32))
            draw.text((x+650,y+65),'8 km core\n50 m cells\n\nSame F3 light\nNo height VE\n\nFull physical\ndomain12km\n\nNot a world\nsite binding',font=small,fill='black',spacing=7)
        record.append(dict(family=family,new=str(new),physical_light=[.42,.57,.70],lighting_contrast=.64,
                           scientific_spacing_m=50.,plan_vertical_exaggeration=1.))
    canvas.save(a.out/'COUPLED-GEOMETRY.png')
    (a.out/'RENDER.json').write_text(json.dumps(dict(status='INTERNAL_NATIVE_GEOMETRY_COMPARISON',records=record,
        author_review_requested=False,morphology_acceptance=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
