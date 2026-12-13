"""Render diagnostic arrays only, retaining the confirmed F3 crop exactly."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import rasterio
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    catalog=json.loads((a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    store=Path('F:/LP-terrain')
    path=store/catalog['approval']['path']
    reference=store/catalog['reference_view']['path']
    assert file_identity(path)==catalog['approval']['identity']
    assert file_identity(reference)==catalog['reference_view']['identity']
    from world_model.evidence.fv32 import map as original
    renderer=original.previous_renderer()
    with rasterio.open(path) as ds:
        assert ds.shape==(440,520) and ds.transform.a==50 and ds.transform.e==-50
        values=ds.read()
    contoured=renderer.palette.paint(values,np.zeros((440,520),bool),np.zeros((440,520),bool))
    exact,_=original.physical_relief(values,renderer,contoured)
    reference_image=Image.open(reference).convert('RGB')
    assert np.array_equal(np.asarray(exact),np.asarray(reference_image)), 'Confirmed F3 display mismatch; stop'
    f3detail=reference_image.crop(original.DETAIL)
    assert f3detail.size==(130,65)
    with np.load(a.out/'SURFACES.npz',allow_pickle=False) as package:
        surfaces={name:package[name] for name in package.files}
    panels=[('Confirmed F3 v5 | original wall pixels',f3detail)]
    labels={'baseline':'Baseline | reproduced existing construction',
            'uniform_arrival':'Construction control | uniform arrival weights',
            'full_1000':'Full process | one 1000-year update',
            'full_2x500':'Full process | two 500-year updates',
            'no_bank_1000':'Process control | bank retreat omitted'}
    # Same 6.5 x 3.25 km canyon window, centered at x=15km,y=11.4km.
    box=(235,380,365,445)
    for name in ('baseline','uniform_arrival','full_1000','full_2x500','no_bank_1000'):
        z=surfaces[name][::-1]
        before=z.copy()
        values=np.stack([z,np.full(z.shape,-9999.)])
        contoured=renderer.palette.paint(values,np.zeros(z.shape,bool),np.zeros(z.shape,bool))
        painted,_=original.physical_relief(values,renderer,contoured)
        np.testing.assert_array_equal(z,before)
        piece=painted.crop(box)
        assert piece.size==(130,65)
        panels.append((labels[name],piece))
    canvas=Image.new('RGB',(1680,1240),'white');draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'Bounded canyon construction test | all variants diagnostic',font=font,fill='black')
    draw.text((20,49),'Native 50m geometry. Same original F3 palette and light; no vertical exaggeration or terrain smoothing.',font=small,fill='black')
    for index,(label,image) in enumerate(panels):
        px=20+(index%3)*555;py=94+(index//3)*325
        draw.text((px,py),label,font=small,fill='black')
        canvas.paste(image.resize((520,260),Image.Resampling.NEAREST),(px,py+34))
        draw.line((px+15,py+273,px+175,py+273),fill='black',width=3)
        draw.text((px+15,py+245),'2km',font=small,fill='black')
    sections=json.loads((a.out/'SECTIONS.json').read_bytes())['sections']
    colors={'baseline':'#111111','uniform_arrival':'#A95A00','full_1000':'#A32424','full_2x500':'#176DAD','no_bank_1000':'#6F4195'}
    draw.text((20,765),'Fixed north-south sections | black baseline, ochre uniform weights, red 1000, blue 2x500, purple no-bank',font=small,fill='black')
    for index,section in enumerate(sections):
        px=20+index*555;py=828;w=510;h=240
        draw.text((px,py-33),'Course station x = %.1f km'%(section['station_x_m']/1000),font=small,fill='black')
        profiles=section['profiles'];low=min(min(v) for v in profiles.values());high=max(max(v) for v in profiles.values())
        draw.rectangle((px,py,px+w,py+h),outline='#777777')
        for name,profile in profiles.items():
            points=[(px+j*w/(len(profile)-1),py+h-(v-low)/max(1.,high-low)*h) for j,v in enumerate(profile)]
            draw.line(points,fill=colors[name],width=2)
        draw.text((px,py+h+8),'%.0f to %.0f m | 6.5 km horizontal span'%(low,high),font=small,fill='black')
    draw.text((20,1130),'All map details span 6.5 x 3.25km; source pixels enlarged 4x by nearest pixel only.',font=small,fill='black')
    draw.text((20,1163),'Sections use labelled independent vertical ranges for readability; inspect CSV for elevations and slopes.',font=small,fill='black')
    draw.text((20,1196),'One specimen and four updates cannot establish convergence, F3 quality, a useless component or LP readiness.',font=small,fill='black')
    canvas.save(a.out/'COMPARISON.png')
    (a.out/'DISPLAY.json').write_text(json.dumps(dict(f3_pixel_exact=True,
        f3_identity=catalog['approval']['identity'],original_f3_detail=list(original.DETAIL),
        canyon_box=box,native_spacing_m=50,detail_extent_m=[6500,3250],display_zoom=4,
        geometry_resampled=False,component_accepted=False),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
