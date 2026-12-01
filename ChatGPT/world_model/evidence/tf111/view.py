"""Inspect actual saved terrain in two lights, never a target or image texture."""
import json,os
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def shade(z,pitch=50.,opposite=False):
    gy,gx=np.gradient(z,pitch)
    sign=-1. if opposite else 1.
    light=(sign*.42*gx+sign*.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy)
    bright=np.clip(1.+.64*(light-.70),.58,1.27)
    levels=[0,100,250,500,800,1200,1800,2800,4000]
    colors=np.array([[191,189,157],[176,179,145],[158,165,135],[155,157,136],
        [177,173,151],[214,206,183],[232,227,209],[243,239,226],[249,247,240]])
    rgb=np.stack([np.interp(z-110.,levels,colors[:,i]) for i in range(3)],axis=-1)*bright[:,:,None]
    return np.uint8(np.clip(rgb,0,255))[::-1]


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path(os.environ.get('CEAROI_TF_INPUT','F:/LP-terrain/ChatGPT/world_model/evidence/tf111/build_r1/out'))
    metadata=json.loads((base/'TERRAIN.json').read_bytes())
    largest=max(row['core_half_m'] for row in metadata['records'])
    metadata['records']=[row for row in metadata['records'] if row['core_half_m']==largest]
    canvas=Image.new('RGB',(1760,110+890*len(metadata['records'])),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    draw.text((20,12),'ACTUAL CONSTRUCTED TERRAIN | native 50 m | complete elevation surfaces',font=font,fill='black')
    draw.text((20,48),'Synthetic local geography, not LP site binding. Physical F3 light and opposing light. No height exaggeration.',font=small,fill='black')
    for index,record in enumerate(metadata['records']):
        with np.load(record['file']['path']) as data:
            z=data['height_m'];axis=data['axis_m'];crop=np.abs(axis)<=record['core_half_m']
            core=z[np.ix_(crop,crop)]
        top=90+index*890
        for col in (0,1):
            x=20+col*870
            title=record['family'].replace('_',' ')+' | '+('F3 light' if col==0 else 'opposing light')
            draw.text((x,top),title,font=font,fill='black')
            pic=Image.fromarray(shade(core,opposite=bool(col))).resize((820,820),Image.Resampling.NEAREST)
            canvas.paste(pic,(x,top+35))
            length=820*2000./(record['core_half_m']*2.)
            draw.line((x+20,top+830,x+20+length,top+830),fill='black',width=4)
            draw.text((x+20,top+800),'2 km',font=small,fill='black')
    canvas.save(a.out/'TERRAIN-INSPECTION.png')
    (a.out/'VIEW.json').write_text(json.dumps(dict(source=str(base),actual_saved_elevation=True,
        F3_qualified=False,author_review_requested=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
