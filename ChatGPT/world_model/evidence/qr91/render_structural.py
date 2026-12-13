"""Internal analytical geometry inspection, not an author review plate.

Use a non-stdlib module name: inspect.py shadows Python's inspect import.
"""
import json
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def relief(z):
    gy,gx=np.gradient(z,50.)
    return np.clip((.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy),0,1)


def main(a):
    from PIL import Image,ImageDraw,ImageFont
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/qr91')
    families=['canyon_mesa','sharp_alpine','hill_plain']
    canvas=Image.new('RGB',(1810,1875),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    draw.text((20,12),'INTERNAL STRUCTURAL EXPERIMENTS | Native 50 m | No LP location or F3 claim',fill='black',font=font)
    for row,family in enumerate(families):
        with np.load(base/'specimens_r2/out'/f'{family}-513.npz') as data:
            z=data['height'];initial=data['initial'];pre=data['pre_overprint']
        for col,values in enumerate((initial,pre,z)):
            x,y=20+col*600,65+row*600
            title=family.replace('_',' ')+' / '+['initial structure','fluvial + transport','family overprint'][col]
            draw.text((x,y),title,fill='black',font=font)
            gray=np.uint8(np.clip((relief(values)-.1)/.85,0,1)*255)
            panel=Image.fromarray(gray).convert('RGB').resize((570,570),Image.Resampling.NEAREST)
            canvas.paste(panel,(x,y+26))
            draw.rectangle((x+15,y+570,x+126,y+576),fill='black')
            draw.text((x+15,y+550),'5 km / analytical extent 25.6 km',fill='black',font=small)
        np.savez_compressed(a.out/f'{family}-profiles.npz',x_m=np.arange(513)*50.,
            centre_east_west_m=z[256],centre_north_south_m=z[:,256])
    canvas.save(a.out/'STRUCTURAL-INSPECTION.png')
    print('Internal structural inspection rendered.')


if __name__=='__main__':dispatch(main)
