"""Extend existing saved-view inspection with matched scientific orthophotos."""
from pathlib import Path
import ast, hashlib
root=Path(__file__).resolve().parents[1]
raw=(root/'_scratch/earth_source_inspection_20261031_v5.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d0ff2d8a15bbf105afb4fc9945d9eb535a209f93f041b784c01afe43ae2a4102'
s=raw.decode('utf-8').replace('\r\n','\n')
extension=r'''

def inspect_source_context():
    # REUSE: saved-view v5, render v2, and the already qualified Rasterio warp.
    # Orthophotos inform source suitability; they are not elevation seeds.
    import rasterio
    from rasterio.transform import from_bounds, Affine
    from rasterio.warp import reproject, Resampling
    ap=argparse.ArgumentParser()
    for key in ('source-context','imagery','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();source=Path(args.source_context);photos=Path(args.imagery);dest=Path(args.out);dest.mkdir()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=json.loads((source/'READBACK.json').read_text());imeta=json.loads((photos/'manifest.json').read_text())
    assert digest(source/'views.npz')==receipt['payload_sha256']
    assert imeta['download_complete'] and digest(photos/'raw_gis_assets.zip')==imeta['archive_sha256']
    rows=receipt['groups'];assert 1<=len(rows)<=4
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    page=Image.new('RGB',(1840,150+len(rows)*630),'white');draw=ImageDraw.Draw(page)
    draw.text((20,10),'Fine GIS source inspection | matched 17.25 x 17.25 km | north up | NOT terrain acceptance',font=font,fill='black')
    draw.text((20,43),'5 m DTM source; light 315/45 deg; vertical x2; fixed colours and shade [0,1]; orthophoto unrecoloured',font=small,fill='black')
    for col,label in enumerate(('Bare earth / 31.25 m view','Bare earth / 75 m view','IGN / PNOA scientific orthophoto')):
        draw.text((20+col*610,77),label,font=font,fill='black')
    checks=[]
    with np.load(source/'views.npz',allow_pickle=False) as arrays,zipfile.ZipFile(photos/'raw_gis_assets.zip') as bundle:
        for i,row in enumerate(rows):
            ident=row['id'];ir=next(v for v in imeta['assets'] if v['id']==ident)
            raw=bundle.read(ir['member']);assert hashlib.sha256(raw).hexdigest()==ir['sha256']
            with Image.open(io.BytesIO(raw)) as im:
                assert im.format=='PNG' and im.size==(2048,2048);rgba=np.asarray(im.convert('RGBA'))
            geo=next(v for v in receipt['views'] if v['key']==ident+'_0.03125')['geometry']
            target=Affine(*geo['target_transform'][:6])*Affine.translation(12,12)
            projected=np.zeros((4,552,552),np.uint8)
            for band in range(4):
                reproject(rgba[:,:,band],projected[band],src_transform=from_bounds(*ir['bbox_wgs84'],2048,2048),src_crs='EPSG:4326',dst_transform=target,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
            assert np.all(projected[3]==255),'orthophoto coverage incomplete'
            assert np.std(projected[:3])>5,'blank scientific imagery'
            y=115+i*630;lat,lon=row['source']['centre_wgs84']
            draw.text((20,y),f'{ident} | {lat:.4f}, {lon:.4f} | PNOA first-cycle terrain / imagery {ir["layer"]}',font=small,fill='black')
            for col,step,cut in ((0,.03125,12),(1,.075,5)):
                z=arrays[ident+'_'+str(step)][cut:-cut,cut:-cut]
                assert np.allclose(np.array(z.shape)*step,17.25)
                tile=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(tile.resize((552,552),Image.Resampling.NEAREST),(20+col*610,y+30))
            page.paste(Image.fromarray(projected[:3].transpose(1,2,0)),(1240,y+30))
            draw.line((20,y+600,180,y+600),fill='black',width=4)
            draw.text((190,y+588),'5 km | Orthophoto reprojected to exact DEM display grid; native/source metadata retained',font=small,fill='black')
            checks.append(dict(id=ident,imagery=ir,full_opaque_coverage=True,display_transform=list(target),display_extent_km=17.25,terrain_source_sha256=row['source']['sha256']))
    path=dest/'source_context.png';page.save(path)
    result=dict(status='SOURCE_INSPECTION_NOT_BANK_ADMISSION',checks=checks,source_receipt_sha256=digest(source/'READBACK.json'),imagery_manifest_sha256=digest(photos/'manifest.json'),image_sha256=digest(path),script_sha256=digest(__file__),renderer_sha256=digest(RD.__file__))
    (dest/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if '--source-context' in sys.argv:
    inspect_source_context()
    raise SystemExit(0)

'''
needle="if '--source-pairs' in sys.argv:"
assert s.count(needle)==1;s=s.replace(needle,extension+needle,1);ast.parse(s)
out=root/'_scratch/earth_source_inspection_20261031_v6.py';assert not out.exists();out.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(out.read_bytes()).hexdigest())
