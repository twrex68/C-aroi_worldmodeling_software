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
import c1_dem_anchors_v4 as A
import cearoi_render_v1 as OLD
import cearoi_render_v2 as RD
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
