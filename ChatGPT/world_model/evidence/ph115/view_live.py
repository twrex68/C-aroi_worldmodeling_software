"""Internal native-scale comparison from immutable intermediate process states."""
import json
from pathlib import Path
import numpy as np
import rasterio
from scipy.interpolate import LinearNDInterpolator
from PIL import Image,ImageDraw,ImageFont
from world_model.evidence.ar108.view import shade
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity

def main(a):
    assert declared.record()['declaration']['no_world_region']
    root=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ph115')
    with np.load(root/'profile_r2/out/canyon_mesa/TERRAIN.npz') as template:
        x=template['x'];y=template['y']
    xx,yy=np.meshgrid(np.arange(0,x.max()+.1,50.),np.arange(0,y.max()+.1,50.))
    width,height=xx.shape[1],xx.shape[0]
    canvas=Image.new('RGB',(1980,1250),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    records=[]
    for col,name in enumerate(('canyon_mesa','sharp_alpine','hill_plain')):
        candidates=sorted((root/'physical_r2/out'/name).glob('RESTART-*.npz'))
        checkpoint=candidates[-2] if len(candidates)>1 else candidates[-1]
        identity=file_identity(checkpoint)
        with np.load(checkpoint,allow_pickle=False) as s:
            z=s['bedrock']+s['soil'];metadata=json.loads(str(s['metadata']))
        assert file_identity(checkpoint)==identity and len(z)==len(x)
        grid=LinearNDInterpolator(np.column_stack((x,y)),z)(xx,yy)[::-1]
        datum=float(np.nanpercentile(grid,2));rgb=shade(grid,50.,datum);rgb[~np.isfinite(grid)]=255
        plan=Image.fromarray(rgb).resize((width*4,height*4),Image.Resampling.NEAREST)
        ox=20+col*660;oy=70;canvas.paste(plan,(ox,oy))
        draw.text((ox,15),name.replace('_',' ')+' | actual 50 m process terrain',font=font,fill='black')
        draw.text((ox,43),f"Local synthetic frame | {metadata['time_years']:,.0f} model yr",font=small,fill='black')
        draw.text((ox,oy+height*4+12),'Physical F3 light; no height exaggeration',font=small,fill='black')
        draw.line((ox+15,oy+height*4-25,ox+95,oy+height*4-25),fill='black',width=4)
        draw.text((ox+15,oy+height*4-51),'1 km',font=small,fill='black')
        records.append(dict(family=name,checkpoint=str(checkpoint),identity=identity,model_years=metadata['time_years']))
    # Existing reference pictures and approved comparison DEMs only. No Earth
    # heights are transferred into the manufactured terrain.
    references=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ar108/source_r1/out')
    for col,(name,label) in enumerate((('eldorado','Boulder: Eldorado / Walker mountain canyons'),('st_vrain','Boulder: St. Vrain mountain front'),('boulder','Boulder: foothills to receiving plain'))):
        with rasterio.open(references/name/'TERRAIN-50M.tif') as ds:
            z=ds.read(1);left=max(0,min(z.shape[1]-width,40));top=max(0,(z.shape[0]-height)//2)
            crop=z[top:top+height,left:left+width]
            panel=Image.fromarray(shade(crop,50.,float(np.percentile(crop,2)))).resize((width*4,height*4),Image.Resampling.NEAREST)
            ox=20+col*660;oy=670;canvas.paste(panel,(ox,oy))
            draw.text((ox,615),label,font=font,fill='black')
            draw.text((ox,643),'Same 50 m sampling and physical light | north up',font=small,fill='black')
            draw.line((ox+15,oy+height*4-25,ox+95,oy+height*4-25),fill='black',width=4)
            draw.text((ox+15,oy+height*4-51),'1 km',font=small,fill='black')
    draw.text((20,1180),'INTERNAL INSPECTION. Actual process surfaces, not accepted terrain. Existing Boulder reference-use limitations remain.',font=small,fill='black')
    draw.text((20,1208),'This is a formation-model check, not the required finished three-family F3 review.',font=small,fill='black')
    canvas.save(a.out/'LIVE-COMPARISON.png')
    (a.out/'LIVE-VIEW.json').write_text(json.dumps(dict(records=records,source_elevation_transfer=False,
        spacing_m=50.,terrain_accepted=False),indent=2)+'\n')
    print('Read-only intermediate comparison saved at matched native scale.')

if __name__=='__main__':dispatch(main)
