"""Build and internally inspect explicit hill/hollow analytical geometry."""
import json
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch
from world_model.evidence.hs96.hill_structure import surface


def main(a):
    from PIL import Image,ImageDraw,ImageFont
    assert declared.record()['declaration']['no_world_region']
    rows=[];canvas=Image.new('RGB',(1330,840),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    draw.text((15,10),'INTERNAL HILL-TO-PLAIN STRUCTURE | native 50 m | no world binding or F3 claim',fill='black',font=font)
    for j,n in enumerate((257,513)):
        axis=(np.arange(n)-(n-1)/2)*50.
        x,y=np.meshgrid(axis,axis)
        data=surface(x,y)
        z=data['height'];gy,gx=np.gradient(z,50.)
        shade=np.uint8(255*np.clip((.42*gx+.57*gy+.70)/np.sqrt(1+gx*gx+gy*gy),0,1))
        image=Image.fromarray(shade).convert('RGB').resize((640,640),Image.Resampling.NEAREST)
        left=15+j*660;top=85
        canvas.paste(image,(left,top))
        draw.text((left,52),f'{(n-1)*.05:.1f} km square | initial structural hypothesis',fill='black',font=small)
        draw.text((left,740),'Explicit connected hollows, unequal heads, graded receiving plain.\nFine hillslope process held pending suitable local comparisons.',font=small,fill='black',spacing=7)
        path=a.out/f'hill-structure-{n}.npz'
        np.savez_compressed(path,height_m=z,initial_m=data['initial'],regional_m=data['regional'],axis_m=axis)
        rows.append(dict(size=n,spacing_m=50.,file=dict(path=str(path),**file_identity(path)),
            height_range_m=[float(z.min()),float(z.max())],fine_operator_applied=False,
            production_allowed=False,F3_qualified=False))
        # Shifted-chart determinism, on physical rather than array-relative
        # coordinates. No numerical chart edge supplies a height condition.
        if n==257:
            cut=surface(x[35:136,17:148],y[35:136,17:148])['height']
            if not np.array_equal(z[35:136,17:148],cut):raise AssertionError('Chart shift changed geometry')
        for curve in data['curves']:
            if not np.all(np.diff(curve['bed'])>0):raise AssertionError('Analytical river grade reversed')
            if curve['parent'] is not None:
                parent=data['curves'][curve['parent']]
                s=curve['junction'];expected=parent['down']+(parent['up']-parent['down'])*(.58*s+.42*s*s)
                if curve['down']!=expected:raise AssertionError('Confluence bed mismatch')
    canvas.save(a.out/'HILL-STRUCTURE.png')
    (a.out/'STRUCTURE.json').write_text(json.dumps(dict(status='ANALYTICAL_EXPLICIT_HILL_STRUCTURE',
        rows=rows,shifted_chart_exact=True,all_defined_channel_stages_continuous_and_monotone=True,
        fine_reference_use_claimed=False,author_review_requested=False,new_world_cells=0),indent=2)+'\n',encoding='utf-8')
    print('Explicit hill structure built at two sizes, with exact shifted-chart overlap and defined channel-grade checks.')


if __name__=='__main__':dispatch(main)
