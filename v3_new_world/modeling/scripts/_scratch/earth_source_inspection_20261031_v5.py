"""Read-only matched scientific-source inspection, not shaping or acceptance.

REUSE CHECK: anchors v4 supplies checked raw GeoTIFF registration, hashes,
antialiasing and metric coordinates. Render v2 extends the installed renderer
with a shared shade transfer. Existing source contacts demonstrate the scratch
inspection pattern; this script is never imported by a producer. It does not
invent a new GIS reader, drainage kernel, bank or terrain recipe.
All terrain subclasses need 6-12 separately qualified geographic examples;
these discovery images expose mismatches and are not qualification receipts.
"""
import argparse,hashlib,io,json,sys,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import c1_dem_anchors_v7 as A
import cearoi_render_v1 as OLD
import cearoi_render_v2 as RD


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

if '--retained-views' in sys.argv:
    inspect_retained_views()
    raise SystemExit(0)

ap=argparse.ArgumentParser()
for k in ('sources','imagery','work','out'):ap.add_argument('--'+k,required=True)
a=ap.parse_args();work=Path(a.work);out=Path(a.out);work.mkdir();out.mkdir()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
try:
    task=json.loads(Path(a.sources).read_text(encoding='utf-8'))
    ip=Path(a.imagery);imeta=json.loads((ip/'manifest.json').read_text(encoding='utf-8'))
    archive=ip/'scientific_imagery_raw.zip'
    assert imeta['download_complete'] and sha(archive)==imeta['archive_sha256']
    assets={r['id']:r for r in imeta['assets']};cache={};records=[];pages=[]
    # Same optional-null rendering and shared transfer on known fields.
    yy,xx=np.mgrid[:20,:30];test=xx*15.+yy**2
    assert np.array_equal(OLD.render(test,.25),RD.render(test,.25))
    flat=RD.hillshade01(np.zeros((20,30)),.25,shade_transfer=(0.,1.))
    assert np.allclose(flat,np.sqrt(.5))
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    sources=task['references']
    assert 1<=len(sources)<=12
    assert all(r.get('imagery_id',r['id']) in assets for r in sources)
    with zipfile.ZipFile(archive) as bundle:
        for i,row in enumerate(sources):
            ir=assets[row.get('imagery_id',row['id'])];raw=bundle.read(ir['member'])
            assert hashlib.sha256(raw).hexdigest()==ir['sha256']
            assert row.get('imagery_linked_dem_sha256',row['member_sha256'])==ir['linked_dem_member_sha256']
            assert row['centre_wgs84']==ir['centre_wgs84']
            image=Image.open(io.BytesIO(raw)).convert('RGB')
            zf,gf=A.source_grid(row,20.,.03125,cache,collar_km=0.)
            zc,gc=A.source_grid(row,20.,.25,cache,collar_km=0.)
            assert zf.shape==(640,640) and zc.shape==(80,80)
            if i%4==0:
                page=Image.new('RGB',(2020,125+4*720),'white');d=ImageDraw.Draw(page)
                d.text((20,8),'Earth source discovery: same 20 x 20 km windows; north up; NOT a qualified terrain bank',font=font,fill='black')
                d.text((20,40),'DEM: fixed elevation colours, light 315/45 degrees, vertical x2, shared shade [0,1]; no local contrast normalization',font=small,fill='black')
                for j,label in enumerate(('Named DEM / 31.25 m sampling','Same DEM / 250 m sampling','NASA Landsat WELD / 30 m source')):
                    d.text((20+j*665,78),label,font=font,fill='black')
                pages.append(page)
            y=125+(i%4)*720;lat,lon=row['centre_wgs84']
            d.text((20,y),f'{row.get("display_label",row["id"])} | centre {lat:.4f}, {lon:.4f} | elevation range {zf.min():.1f} to {zf.max():.1f} m | imagery {ir["time"]}',font=small,fill='black')
            for j,z in enumerate((zf,zc)):
                step=(.03125,.25)[j]
                tile=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(tile.resize((640,640),Image.Resampling.NEAREST),(20+j*665,y+32))
            page.paste(image.resize((640,640),Image.Resampling.LANCZOS),(1350,y+32))
            d.line((20,y+689,180,y+689),fill='black',width=4);d.text((190,y+677),'5 km',font=small,fill='black')
            records.append({'id':row['id'],'source':row,'imagery':ir,'geometry_fine':gf,'geometry_250m':gc,'range_m':[float(zf.min()),float(zf.max())]})
            print(row['id'],flush=True)
    outputs=[]
    for i,page in enumerate(pages):
        count=min(4,len(sources)-4*i)
        page=page.crop((0,0,page.width,125+720*count))
        target=out/f'source_inspection_{i+1}.png';page.save(target)
        outputs.append({'path':str(target),'sha256':sha(target)})
    result={'status':'DISCOVERY_INSPECTION_ONLY','qualified_bank':False,'distinct_geographic_examples':len(set(tuple(r['centre_wgs84']) for r in sources)),'null_render_equal':True,'fixed_flat_verified':True,
            'sources':records,'images':outputs,'script_sha256':sha(__file__),'imagery_manifest_sha256':sha(ip/'manifest.json')}
    (out/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
except BaseException:
    import traceback
    with (work/'launch.log').open('a',encoding='utf-8') as f:traceback.print_exc(file=f)
    raise
