"""Extend retained-view inspection for geographic source pairs; keep v4 paths."""
from pathlib import Path
import ast, hashlib

root = Path(__file__).resolve().parents[1]
raw = (root / '_scratch/earth_source_inspection_20261031_v4.py').read_bytes()
assert hashlib.sha256(raw).hexdigest() == 'e31be50e5eaea56c619aadd1b4c9e1dafd6f45d8f406b9308f2d0f49dacc5a9c'
s = raw.decode('utf-8').replace('\r\n', '\n')
extension = r'''

def inspect_source_pairs():
    ap=argparse.ArgumentParser()
    for key in ('source-pairs','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();source=Path(args.source_pairs);dest=Path(args.out);dest.mkdir()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=json.loads((source/'READBACK.json').read_text())
    assert digest(source/'views.npz')==receipt['payload_sha256']
    rows=receipt['sources'];assert 1<=len(rows)<=4
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    page=Image.new('RGB',(1840,155+len(rows)*650),'white');draw=ImageDraw.Draw(page)
    draw.text((20,10),'Fine GIS source inspection | each view 18 x 18 km | north up | not terrain acceptance',font=font,fill='black')
    draw.text((20,43),'Light 315/45 deg; vertical x2; shared shade [0,1]; fixed elevation colours',font=small,fill='black')
    for col,label in enumerate(('USGS bare earth / 31.25 m','USGS bare earth / 75 m','Copernicus surface / 31.25 m')):
        draw.text((20+col*610,77),label,font=font,fill='black')
    with np.load(source/'views.npz',allow_pickle=False) as arrays:
        for i,row in enumerate(rows):
            y=115+i*650;lat,lon=row['dtm']['centre_wgs84'];ident=row['id']
            draw.text((20,y),f'{ident} | {lat:.4f}, {lon:.4f} | {row["native_catalogue"]["title"]}',font=small,fill='black')
            for col,(kind,step) in enumerate((('dtm',.03125),('dtm',.075),('dsm',.03125))):
                key=ident+'_'+kind+'_'+str(step);z=arrays[key]
                view=next(v for v in receipt['views'] if v['key']==key)
                assert view['geometry']['support_km']==[18.,18.]
                assert view['geometry']['spacing_km']==[step,step]
                tile=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(tile.resize((576,576),Image.Resampling.NEAREST),(20+col*610,y+30))
            draw.line((20,y+622,180,y+622),fill='black',width=4)
            draw.text((190,y+610),'5 km | DTM NAVD88 / DSM EGM2008; no datum conversion',font=small,fill='black')
    path=dest/'source_pairs.png';page.save(path)
    result=dict(status='SOURCE_INSPECTION_NOT_BANK_ADMISSION',source_receipt_sha256=digest(source/'READBACK.json'),image_sha256=digest(path),geographies=[r['id'] for r in rows],renderer_sha256=digest(RD.__file__),script_sha256=digest(__file__))
    (dest/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if '--source-pairs' in sys.argv:
    inspect_source_pairs()
    raise SystemExit(0)

'''
needle = "if '--retained-views' in sys.argv:"
assert s.count(needle) == 1
s = s.replace(needle, extension + needle, 1)
ast.parse(s)
out = root / '_scratch/earth_source_inspection_20261031_v5.py'
assert not out.exists()
out.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(out.read_bytes()).hexdigest())
