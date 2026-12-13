"""Matched-resolution visual inspection of the author's Boulder reference."""
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject,transform
from rasterio.enums import Resampling
from PIL import Image,ImageDraw,ImageFont
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def shade(z,pitch,datum):
    # Same physical light and contrast as F3. No height exaggeration.
    gy,gx=np.gradient(z,pitch);gy=-gy
    light=(.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy)
    brightness=np.clip(1.+.64*(light-.70),.58,1.27)
    stops=[0,100,250,500,800,1200,1800]
    palette=np.array([[191,189,157],[176,179,145],[158,165,135],[155,157,136],
        [177,173,151],[214,206,183],[240,236,221]])
    rgb=np.stack([np.interp(z-datum,stops,palette[:,k]) for k in range(3)],axis=-1)*brightness[:,:,None]
    return np.uint8(np.clip(rgb,0,255))


def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ar108/source_r1/out')
    metadata=json.loads((source/'BOULDER-REFERENCES.json').read_bytes())
    canvas=Image.new('RGB',(1900,1810),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    draw.text((22,12),'BOULDER COUNTY | author-designated mountain-front and canyon detail reference',font=font,fill='black')
    draw.text((22,49),'USGS bare-earth terrain. Same physical lighting as F3. No vertical exaggeration or LP height transfer.',font=small,fill='black')
    names={'boulder':'Boulder Canyon through the front to Boulder plains',
        'eldorado':'Walker Ranch / Eldorado Canyon / South Boulder foreland',
        'st_vrain':'St. Vrain canyons, Hall Ranch and Lyons foreland'}
    centers={'boulder':(-105.329,40.012),'eldorado':(-105.296,39.932),'st_vrain':(-105.320,40.221)}
    renders=[]
    for index,record in enumerate(metadata['records']):
        name=record['name'];y=95+index*555
        draw.text((22,y),names[name],font=font,fill='black')
        with rasterio.open(record['comparison']['path']) as ds:
            z=ds.read(1);bounds=ds.bounds;datum=float(np.percentile(z,2));projection=ds.crs
            rgb=Image.fromarray(shade(z,50.,datum));scale=min(900/z.shape[1],440/z.shape[0]);size=(round(z.shape[1]*scale),round(z.shape[0]*scale))
            plan=rgb.resize(size,Image.Resampling.NEAREST);canvas.paste(plan,(22,y+38))
            xcentre,ycentre=transform('EPSG:4326',projection,[centers[name][0]],[centers[name][1]])
            cx=round(xcentre[0]/50.)*50.;cy=round(ycentre[0]/50.)*50.
            box=(cx-2000.,cy-2000.,cx+2000.,cy+2000.)
            px=lambda x:22+(x-bounds.left)/50.*scale
            py=lambda north:y+38+(bounds.top-north)/50.*scale
            draw.rectangle((px(box[0]),py(box[3]),px(box[2]),py(box[1])),outline='black',width=2)
            # The reference frame is rectangular. It is not a terrain seam.
            bar=1000./50.*scale;by=y+38+size[1]-25
            draw.line((42,by,42+bar,by),fill='black',width=4)
            draw.text((42,by-28),'1 km',font=small,fill='black')
            draw.text((22,y+487),'50 m area-averaged overview | north up | box = same 4 km detail below',font=small,fill='black')
            grids=[]
            for pitch in (50.,10.):
                n=int(4000/pitch);grid=np.full((n,n),-9999.,np.float32);tx=from_origin(box[0],box[3],pitch,pitch)
                for crop in record['native_crops']:
                    with rasterio.open(crop['path']) as native:
                        tmp=np.full(grid.shape,-9999.,np.float32)
                        reproject(native.read(1),tmp,src_transform=native.transform,src_crs=native.crs,
                            src_nodata=native.nodata,dst_transform=tx,dst_crs=projection,dst_nodata=-9999.,
                            resampling=Resampling.average,num_threads=1)
                        take=(grid==-9999.)&(tmp!=-9999.);grid[take]=tmp[take]
                assert np.all(grid!=-9999.)
                grids.append(grid)
            for column,(pitch,grid) in enumerate(zip((50.,10.),grids)):
                x=960+column*460
                draw.text((x,y+4),f'Same 4 km window | {int(pitch)} m',font=small,fill='black')
                detail=Image.fromarray(shade(grid,pitch,datum)).resize((440,440),Image.Resampling.NEAREST)
                canvas.paste(detail,(x,y+38))
                draw.line((x+18,y+452,x+128,y+452),fill='black',width=4)
                draw.text((x+18,y+420),'1 km',font=small,fill='black')
            draw.text((960,y+487),'10 m is a projected view of the 1/3 arc-second source; it is not 1 m lidar.',font=small,fill='black')
        renders.append(dict(name=name,detail_bounds_utm13=box,lighting=[.42,.57,.70],contrast=.64,
            comparison_pitches_m=[50,10],source_comparison=record['comparison']))
    draw.text((22,1760),'REFERENCE INSPECTION ONLY | GPX tracks locate terrain; they are not elevation, rivers or canyon boundaries.',font=small,fill='black')
    target=a.out/'BOULDER-TERRAIN-REFERENCE.png';canvas.save(target)
    (a.out/'VIEW.json').write_text(json.dumps(dict(render=dict(path=str(target),**file_identity(target)),
        source=file_identity(source/'BOULDER-REFERENCES.json'),records=renders,terrain_accepted=False,
        author_designated_benchmark=True,new_terrain_candidate=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
