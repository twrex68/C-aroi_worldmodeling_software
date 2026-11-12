"""First authorized layout: registered source-only screening, with saved cache.

REUSE CHECK: qualification_bank and house renderer supply the established
north-up paired layout. New masks are not admitted or produced by this step.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.warp import reproject, Resampling
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_erosion, label
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir()
manifest=read(B/'spain_review_context_finish_20261111/out/REPORT.json')
sources=[r for r in read(B/'spain_metadata_capacity_20261111/out/REPORT.json')['results'] if r.get('numeric_readback')]
refs=read(B/'qualification_screen_20261110/out/READBACK.json')['references']
approved=read(B/'qualification_confirmation_20261110/APPROVAL.json'); rows=[]
page=Image.new('RGB',(2140,2220),'white'); d=ImageDraw.Draw(page)
font=ImageFont.truetype('arial.ttf',23); title=ImageFont.truetype('arial.ttf',31)
d.text((30,20),'Spain A1 | source screening | no new admission',font=title,fill='black')
d.text((30,65),'30 x 30 km per source; north up; cyan = existing accepted mask (display projection only).',font=font,fill='black')
for index,source in enumerate(sources):
    name=source['id'].removesuffix('_30km'); p=R/source['path']; assert sha(p)==source['sha256']
    with rasterio.open(p) as ds: z=ds.read(1); t=ds.transform; crs=ds.crs
    photo=np.zeros((1200,1200,3),np.uint8); coverage=np.zeros(z.shape,bool); dark=np.zeros(z.shape,bool); bright=dark.copy()
    overview=next(r for r in manifest['results'] if r['id']==name+'_overview' and 'path' in r)
    with Image.open(R/overview['path']) as im: display=np.asarray(im.convert('RGB').resize((1200,1200),Image.Resampling.BOX)).copy()
    used=[]
    for row in [r for r in manifest['results'] if r['source']==name and r['sampling_m']==5 and 'path' in r]:
        p=R/row['path']; assert sha(p)==row['sha256']
        with Image.open(p) as im: rgb=np.asarray(im.convert('RGB'))
        col=round((row['bounds_utm'][0]-t.c)/25); line=round((t.f-row['bounds_utm'][3])/25)
        black=rgb.max(axis=2)<5; valid=~black
        # Coherent screening flags, not vegetation classification or DSM weights.
        low=rgb.max(axis=2)<55; labs,n=label(low); sizes=np.bincount(labs.ravel()); coherent=sizes>=40; coherent[0]=False
        fine_dark=coherent[labs]; fine_bright=rgb.max(axis=2)>=200
        dest=(slice(line,line+400),slice(col,col+400))
        photo[dest]=rgb.reshape(400,5,400,5,3).mean(axis=(1,3)).astype('uint8')
        coverage[dest]=valid.reshape(400,5,400,5).all(axis=(1,3))
        dark[dest]=fine_dark.reshape(400,5,400,5).any(axis=(1,3))
        bright[dest]=fine_bright.reshape(400,5,400,5).any(axis=(1,3))
        used.append(row['id'])
    ref=next(r for r in refs if r['id']==name)
    with np.load(approved['mask_path']) as f: old=f[name+'_proposed']
    anchor=np.zeros(z.shape,np.uint8)
    reproject(old.astype('uint8'),anchor,src_transform=Affine(*ref['transform'][:6]),src_crs=ref['crs_wkt'],dst_transform=t,dst_crs=crs,resampling=Resampling.nearest)
    cache=out/(name+'.npz'); np.savez_compressed(cache,photo=photo,coverage=coverage,dark=dark,bright=bright,anchor=anchor.astype(bool))
    terrain=RD.render(z,.025,exag=2,shade_transfer=(0.,1.)); edge=anchor.astype(bool)&~binary_erosion(anchor,iterations=4)
    top=125+index*970; d.text((30,top),name+' | 25 m DTM, light 315/45, x2',font=font,fill='black')
    d.text((860,top),overview['layer']+' imagery; 20 m overview',font=font,fill='black')
    for x,pic in [(30,terrain),(860,display)]:
        pic[edge]=[0,205,220]; page.paste(Image.fromarray(pic).resize((800,800),Image.Resampling.LANCZOS),(x,top+40))
        d.rectangle((x,top+40,x+800,top+840),outline='black'); d.line((x,top+865,x+133,top+865),fill='black',width=5)
        d.text((x+145,top+850),'5 km',font=font,fill='black')
    notes=[f"Centre: {ref['centre_latlon'][0]:.2f} N, {abs(ref['centre_latlon'][1]):.2f} W",'EPSG:25830, metres',f'West {t.c:.1f}',f'North {t.f:.1f}',f'Fine aerial tiles: {len(used)} / 9',f'Fine-image coverage:',f'{coverage.sum()/1600:.3f} km2',f'Existing accepted:',f"{approved['source_areas_km2'][name]:.3f} km2",'Integer-metre WCS values.','First-coverage LiDAR DTM.','Surface works, water and','woody/ambiguous areas','need exclusion review.']
    for k,note in enumerate(notes): d.text((1710,top+40+k*38),note,font=font,fill='black')
    rows.append(dict(id=name,cache=str(cache.relative_to(R)),cache_sha256=sha(cache),source=source,used_images=used,fine_image_area_km2=int(coverage.sum())/1600))
d.text((30,2100),'IGN/CNIG PNOA, CC BY 4.0 scne.es. Imagery dates 2013 / 2016; source grids preserved.',font=font,fill='black')
d.text((30,2140),'Current A1: 7,254.796875 km2; deficit 519.203125 km2 before selection losses. No proposed mask yet.',font=font,fill='black')
p=out/'screening_contact.png'; page.save(p)
(out/'REPORT.json').write_text(json.dumps(dict(results=rows,plate=str(p.relative_to(R)),plate_sha256=sha(p),layouts=1,newly_admitted_area_km2=0),indent=2)+'\n',encoding='utf-8')
