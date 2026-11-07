"""Extend the existing inspector for matched cell-footprint sampling.
REUSE CHECK: inspector v10 all-six fixed-display comparison and renderer v2;
existing eligibility arrays supply the full-context locators. No new renderer.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'_scratch/earth_source_inspection_20261031_v10.py').read_bytes()
addition=r'''

def inspect_sampling_review():
    import os
    ap=argparse.ArgumentParser()
    for key in ('sampling-review','eligibility','adaptation-info','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();source=Path(a.sampling_review);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=json.loads((source/'READBACK.json').read_text());assert sha(source/'sampled_sources.npz')==r['payload_sha256']
    ins=json.loads(Path(a.eligibility).read_text());context=Path(a.eligibility).parent/'source_masks.npz'
    assert sha(context)==ins['payload_sha256']
    info=json.loads(Path(a.adaptation_info).read_text())['references'];assert len(info)==len(r['references'])==6
    page=Image.new('RGB',(1860,4400),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'75 m footprint sampling | same six approved source selections | NOT Cëaroi placement or final terrain',font=font,fill='black')
    draw.text((20,45),'North up; light 315/45; vertical x2; shade [0,1]; one shared datum shift per row, no contrast normalization.',font=small,fill='black')
    draw.text((20,76),'Question: does the right-hand column retain the branching and terrain variety for placement?',font=small,fill='black')
    titles=('Earth source: matched cell-area mean','Approved adaptation: point samples','Same adaptation: 75 m cell-area mean')
    for col,title in enumerate(titles):draw.text((20+615*col,114),title,font=small,fill='black')
    with np.load(source/'sampled_sources.npz') as d,np.load(context) as ctx:
        for i,(ref,report) in enumerate(zip(info,r['references'])):
            ident=ref['id'];assert ident==report['id'];top=155+i*700;lat,lon=ref['centre_latlon']
            draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | context centre {lat:.4f}, {lon:.4f} | insets 5.25 x 5.25 km',font=font,fill='black')
            shift=300.-float(d[ident+'_original_point'].mean())
            for col,key in enumerate(('original_mean','adapted_point','adapted_mean')):
                z=d[ident+'_'+key];assert z.shape==(70,70) and np.isfinite(z).all()
                rgb=RD.render(z+shift,.075,exag=2.,shade_transfer=(0.,1.))
                page.paste(Image.fromarray(rgb).resize((560,560),Image.Resampling.NEAREST),(20+615*col,top+33))
                metric=report['metrics'][key]['0.3-1.2km']
                draw.text((20+615*col,top+600),f'Supported 0.3-1.2 km band RMS {metric:.3f} m',font=small,fill='black')
            # 18-km locator in a dedicated gutter below each image row.
            z=ctx[ident+'_height_m'];rgb=RD.render(z+shift,.075,exag=2.,shade_transfer=(0.,1.))
            thumb=Image.fromarray(rgb).resize((60,60),Image.Resampling.NEAREST);mark=ImageDraw.Draw(thumb)
            e0,n0,e1,n1=np.asarray(ref['eligible_box_km'])*1000
            box=((e0+375+9000)/300,(9000-(n1-375))/300,(e1-375+9000)/300,(9000-(n0+375))/300)
            mark.rectangle(box,outline='#ef00aa',width=1);page.paste(thumb,(20,top+630))
            draw.text((95,top+635),'18 km locator; magenta = retained footprint',font=small,fill='black')
            draw.line((650,top+651,757,top+651),fill='black',width=4)
            draw.text((770,top+638),'1 km on each inset | all three columns use the same physical and display scale',font=small,fill='black')
    plate=out/'sampling_review.png';page.save(plate)
    record=dict(status='SAMPLING_FIELD_REVIEW_PENDING',plate_sha256=sha(plate),compared_sources=6,rendered_insets=18,
        source_receipt_sha256=sha(source/'READBACK.json'),inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),
        layout_count=1,terrain_attempts=0,limitations=['Source sampling only; actual placement, naturalness, novelty and drainage remain separate.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(record),flush=True)

if '--sampling-review' in sys.argv:
    inspect_sampling_review()
    raise SystemExit(0)

'''
body=raw.decode();mark="if '--coupled-review' in sys.argv:";assert body.count(mark)==1;body=body.replace(mark,addition+mark)
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)};assert all(new[k]==v for k,v in old.items())
data=('# REUSE CHECK v11: matched cell sampling in existing inspector; see patcher.\n'+body).encode()
p=here/'_scratch/earth_source_inspection_20261031_v11.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
