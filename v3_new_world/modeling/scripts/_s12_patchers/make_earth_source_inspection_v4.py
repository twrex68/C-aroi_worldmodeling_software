"""Extend the existing source inspection to saved projected comparator arrays."""
from pathlib import Path
import hashlib,ast
root=Path(__file__).resolve().parents[1]
raw=(root/'_scratch/earth_source_inspection_20261031_v3.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='daeaa7403d5182def964cdaf68e22d0d1d8e0694aeafae15f8535129815ed519'
s=raw.decode('utf-8').replace('\r\n','\n').replace('import c1_dem_anchors_v4 as A','import c1_dem_anchors_v7 as A')
extension=r'''

def inspect_retained_views():
    ap=argparse.ArgumentParser()
    for key in ('retained-views','prior-views','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();source=Path(args.retained_views);prior=Path(args.prior_views);dest=Path(args.out);dest.mkdir()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=json.loads((source/'READBACK.json').read_text());old=json.loads((prior/'READBACK.json').read_text())
    assert digest(source/'views.npz')==receipt['payload_sha256'] and digest(prior/'views.npz')==old['payload_sha256']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    page=Image.new('RGB',(1840,1390),'white');draw=ImageDraw.Draw(page)
    draw.text((20,10),'Earth source qualification: Uruguay | 33.2500 S, 56.5000 W | 18 x 18 km | north up',font=font,fill='black')
    draw.text((20,45),'Same physical views; light 315/45 deg; vertical x2; shared shade [0,1]; fixed elevation colours',font=small,fill='black')
    draw.text((20,75),'Fine DTM reference inspection; source bank admission and Cearoi terrain remain pending',font=small,fill='black')
    changes=[]
    with np.load(source/'views.npz',allow_pickle=False) as arrays,np.load(prior/'views.npz',allow_pickle=False) as earlier:
        for row,label in enumerate(('national_dtm','copernicus_dsm')):
            y=115+row*615
            draw.text((20,y),('National 2.5 m bare-earth DTM' if row==0 else 'Copernicus ~30 m surface model'),font=font,fill='black')
            for col,step in enumerate((.03125,.075,.25)):
                key=label+'_'+str(step);z=arrays[key];view=next(v for v in receipt['views'] if v['key']==key)
                assert view['geometry']['support_km']==[18.,18.] and view['geometry']['spacing_km']==[step,step]
                image=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(image.resize((576,576),Image.Resampling.NEAREST),(20+col*610,y+32))
                draw.text((25+col*610,y+38),f'{step*1000:g} m',font=font,fill='black',stroke_width=1,stroke_fill='white')
                delta=z.astype(float)-earlier[key];changes.append(dict(key=key,max_abs_m=float(np.max(np.abs(delta))),p95_abs_m=float(np.percentile(np.abs(delta),95))))
    draw.line((20,1360,180,1360),fill='black',width=4);draw.text((190,1349),'5 km | No vertical datum conversion; no vegetation removal applied to DSM',font=small,fill='black')
    path=dest/'source_detail_comparison.png';page.save(path)
    result=dict(source_receipt_sha256=digest(source/'READBACK.json'),prior_receipt_sha256=digest(prior/'READBACK.json'),image_sha256=digest(path),changes=changes,qualified_bank=False,renderer_sha256=digest(RD.__file__),script_sha256=digest(__file__))
    (dest/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if '--retained-views' in sys.argv:
    inspect_retained_views()
    raise SystemExit(0)

'''
needle='ap=argparse.ArgumentParser()\nfor k in'
assert s.count(needle)==1;s=s.replace(needle,extension+needle,1)
ast.parse(s);out=root/'_scratch/earth_source_inspection_20261031_v4.py';assert not out.exists();out.write_bytes(s.encode())
print(hashlib.sha256(out.read_bytes()).hexdigest())
