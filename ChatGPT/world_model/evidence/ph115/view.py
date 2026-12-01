"""Inspect actual native process surfaces with physical lighting and scale."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from PIL import Image,ImageDraw
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def raster(data,field):
    x,y=data['x'],data['y'];xx=np.arange(0,x.max()+.1,50.);yy=np.arange(0,y.max()+.1,50.)
    gx,gy=np.meshgrid(xx,yy)
    return LinearNDInterpolator(np.column_stack((x,y)),data[field])(gx,gy)

def shade(z):
    gy,gx=np.gradient(z,50.,50.)
    light=(.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy)
    intensity=np.clip(.5+.64*(light-.5),0,1)
    rgb=np.repeat((intensity*255).astype('uint8')[...,None],3,axis=2)
    rgb[~np.isfinite(z)]=255
    return Image.fromarray(rgb[::-1])

def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ph115/evolution_r1/out')
    families=['canyon_mesa','sharp_alpine','hill_plain'];images=[]
    for family in families:
        with np.load(base/family/'TERRAIN.npz') as data:
            before=raster(data,'initial');after=raster(data,'elevation')
            images.append((before,after))
            np.savez_compressed(a.out/(family+'-raster.npz'),initial=before,elevation=after,spacing=50.)
    w=660;h=images[0][0].shape[0]*4+80;canvas=Image.new('RGB',(w*3,h*2+80),'white');d=ImageDraw.Draw(canvas)
    for col,(family,pair) in enumerate(zip(families,images)):
        for row,z in enumerate(pair):
            panel=shade(z);panel=panel.resize((panel.width*4,panel.height*4),Image.Resampling.NEAREST)
            x=col*w+20;y=row*h+50;canvas.paste(panel,(x,y))
            d.text((x,y-30),family+' | '+('initial geologic block' if row==0 else '20,000 yr process surface'),fill='black')
            d.text((x,y+panel.height+10),'50 m native nodes; physical hillshade; no vertical exaggeration',fill='black')
            d.line((x+15,y+panel.height-20,x+95,y+panel.height-20),fill=(230,30,30),width=4)
            d.text((x+15,y+panel.height-40),'1 km',fill=(220,20,20))
    d.text((20,h*2+20),'Internal inspection, no terrain acceptance. Hexagonal 50 m process mesh; 50 m display sampling. Local synthetic frame.',fill='black')
    canvas.save(a.out/'PROCESS-SURFACES.png')
    print('Native actual process terrain inspection image rendered.')

if __name__=='__main__':dispatch(main)
