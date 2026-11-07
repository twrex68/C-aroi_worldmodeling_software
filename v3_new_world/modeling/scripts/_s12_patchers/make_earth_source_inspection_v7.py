"""Extend the saved source inspector with explicit spatial eligibility review.
REUSE CHECK: v6 already reads retained view receipts and warps scientific imagery;
render-v2 already fixes illumination and shade transfer. Keep those paths intact.
This adds a parameterized diagnostic mode, not a shaping or admission pipeline.
"""
from pathlib import Path
import hashlib,ast
p=Path(__file__).resolve().parents[1];src=p/'_scratch/earth_source_inspection_20261031_v6.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='7f057fd81d637057e363db0e2d7910fcd408a4639c86839e59ad4731c1512193'
text=src.read_text(encoding='utf-8')
addition=r'''
def inspect_eligibility():
    # ALL terrain subclasses need 6-12 varied high-fidelity GIS/image examples.
    # Boxes select morphological support only; no source or terrain is admitted
    # by a count, a checked flag, or this diagnostic's numerical completion.
    import os
    from rasterio.transform import from_bounds, Affine
    from rasterio.warp import reproject, Resampling
    from scipy.ndimage import binary_erosion
    ap=argparse.ArgumentParser()
    ap.add_argument('--eligibility',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();cp=Path(a.eligibility);cfg=json.loads(cp.read_text(encoding='utf-8-sig'))
    dest=Path(a.out);dest.mkdir();digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert len(cfg['references'])==6 and len({r['id'] for r in cfg['references']})==6
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    arrays={};records=[];images=[];checked=set()
    for i,row in enumerate(cfg['references']):
        folder=Path(row['views']);rp=folder/'READBACK.json';receipt=json.loads(rp.read_text());payload=folder/'views.npz'
        if payload not in checked:assert digest(payload)==receipt['payload_sha256'];checked.add(payload)
        view=next(v for v in receipt['views'] if v['key']==row['key']);geo=view['geometry']
        assert geo['support_km']==[18.,18.] and geo['spacing_km']==[.075,.075]
        with np.load(payload,allow_pickle=False) as d:z=d[row['key']]
        assert z.shape==(240,240) and np.isfinite(z).all()
        t=Affine(*geo['target_transform'][:6]);yy,xx=np.mgrid[:240,:240];x=(t.c+(xx+.5)*t.a)/1000;y=(t.f+(yy+.5)*t.e)/1000
        mask=np.zeros(z.shape,bool)
        for x0,y0,x1,y1 in row['include_boxes_km']:mask|=(x>=x0)&(x<x1)&(y>=y0)&(y<y1)
        for x0,y0,x1,y1 in row.get('exclude_boxes_km',[]):mask&=~((x>=x0)&(x<x1)&(y>=y0)&(y<y1))
        assert mask.sum()>=6400 and not np.any(mask[[0,-1]]) and not np.any(mask[:,[0,-1]])
        ip=Path(row['imagery']);im=json.loads((ip/'manifest.json').read_text());ir=next(v for v in im['assets'] if v['id']==row['imagery_id'])
        archive=ip/row['imagery_archive'];assert digest(archive)==im['archive_sha256']
        assert np.allclose(ir.get('centre_wgs84',geo['centre_latlon']),geo['centre_latlon'])
        with zipfile.ZipFile(archive) as bundle:raw=bundle.read(ir['member'])
        assert hashlib.sha256(raw).hexdigest()==ir['sha256']
        with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
        projected=np.zeros((4,240,240),np.uint8)
        for b in range(4):reproject(rgba[:,:,b],projected[b],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=t,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
        assert np.all(projected[3][mask]==255),'Selected source imagery has missing coverage'
        gy,gx=np.gradient(z.astype(float),75.);slope=np.degrees(np.arctan(np.hypot(gx,gy)))
        arrays[row['id']+'_height_m']=z;arrays[row['id']+'_eligible']=mask;arrays[row['id']+'_imagery_rgb']=projected[:3].transpose(1,2,0)
        if i%2==0:
            page=Image.new('RGB',(1840,1450),'white');draw=ImageDraw.Draw(page)
            draw.text((20,10),'Spatial source eligibility review | 18 x 18 km | north up | source evidence, NOT terrain acceptance',font=font,fill='black')
            draw.text((20,42),'75 m DTM; light 315/45 degrees; vertical x2; fixed colours/shade [0,1]; magenta = selected area',font=small,fill='black')
            draw.text((20,70),'Review question: does each marked area show rolling, dendritically dissected plains?',font=small,fill='black')
        top=105+(i%2)*650;lat,lon=geo['centre_latlon']
        draw.text((20,top),f'{row["id"]} | {lat:.4f}, {lon:.4f} | {row["include_boxes_km"]} km E/N of centre',font=small,fill='black')
        rendered=RD.render(z,.075,exag=2.,shade_transfer=(0.,1.));boundary=mask&~binary_erosion(mask,np.ones((3,3),bool))
        marked=rendered.copy();marked[~mask]=(marked[~mask]*.35+255*.65).astype(np.uint8);marked[boundary]=[230,0,150]
        photo=projected[:3].transpose(1,2,0).copy();photo[boundary]=[230,0,150]
        for col,img in enumerate((rendered,marked,photo)):page.paste(Image.fromarray(img).resize((576,576),Image.Resampling.NEAREST),(20+610*col,top+30))
        draw.line((20,top+620,180,top+620),fill='black',width=4);draw.text((190,top+608),'5 km | '+row['imagery_note'],font=small,fill='black')
        records.append(dict(spec=row,geometry=geo,imagery=ir,view_receipt_sha256=digest(rp),payload_sha256=digest(payload),selected_cells=int(mask.sum()),selected_area_km2=float(mask.sum()*.075**2),height_percentiles_m=np.percentile(z[mask],[0,5,50,95,100]).tolist(),slope_percentiles_deg=np.percentile(slope[mask],[5,50,95]).tolist(),status='SPATIAL_ELIGIBILITY_REVIEW_PENDING',limitations=row['limitations']))
        if i%2==1:
            path=dest/f'eligibility_{i//2+1}.png';page.save(path);images.append(dict(path=str(path),sha256=digest(path)))
    payload=dest/'source_masks.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
    result=dict(status='SOURCE_SELECTION_EVIDENCE_NOT_SHAPING_ADMISSION',references=records,images=images,config_sha256=digest(cp),payload_sha256=digest(payload),script_sha256=digest(__file__),renderer_sha256=digest(RD.__file__),qualified_bank=False)
    with (dest/'INSPECTION.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--eligibility' in sys.argv:
    inspect_eligibility()
    raise SystemExit(0)

'''
needle="if '--source-context' in sys.argv:"
assert text.count(needle)==1
new=text.replace(needle,addition+needle)
old_functions={n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
new_functions={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
assert all(new_functions[k]==v for k,v in old_functions.items())
target=p/'_scratch/earth_source_inspection_20261031_v7.py'
with target.open('x',encoding='utf-8',newline='\n') as f:f.write(new)
print(target,hashlib.sha256(target.read_bytes()).hexdigest())
