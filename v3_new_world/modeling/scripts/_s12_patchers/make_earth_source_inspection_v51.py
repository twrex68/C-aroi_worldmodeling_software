"""Extend inspector50 with known-ground gap cases and registered orthoimagery.
REUSE CHECK: same RD shade transfer, rasterio registration and before-field
review. This renders measured ground; no reconstruction is performed.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v50.py').read_text(encoding='utf-8')
addition=r'''
def inspect_gap_cases():
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling
    ap=argparse.ArgumentParser()
    for key in ('gap-cases','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();cases=Path(a.gap_cases);imdir=Path(a.imagery);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    cr=read(cases/'READBACK.json');ir=read(imdir/'READBACK.json');page=Image.new('RGB',(2400,2370),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32)
    d.text((25,15),'Known-ground reconstruction tests | measured terrain and detailed aerial imagery',font=title,fill='black')
    d.text((25,62),'Magenta: ground to hide from the test. Orange: actual drainage course, retained only as independent comparison.',font=font,fill='black')
    d.text((25,102),'Same 2.675 × 3.075 km windows, actual 25 m terrain. No fitted surface; these are proposed test/guidance extractions.',font=small,fill='black')
    rows=[]
    for i,c in enumerate(cr['references']):
        r=next(r for r in ir['references'] if r['id']==c['id']);assert digest(c['truth'])==c['truth_sha256'] and digest(r['path'])==r['sha256']
        with np.load(c['truth']) as f:z=f['height_m'];hidden=f['hidden'];course=f['course_yx']
        left=25+(i%2)*1190;top=165+(i//2)*720;h,w=z.shape;display_w=550;display_h=round(display_w*h/w)
        d.text((left,top),c['id'].replace('_',' ').title(),font=font,fill='black')
        d.text((left,top+38),'Measured terrain',font=small,fill='black');d.text((left+580,top+38),'Registered official aerial imagery',font=small,fill='black')
        rgb=RD.render(z-float(z.mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));page.paste(Image.fromarray(rgb).resize((display_w,display_h),Image.Resampling.NEAREST),(left,top+75))
        # High-resolution registered image display, not a25m imagery upsample.
        source=r['source'];src=np.array(Image.open(r['path']).convert('RGB'));st=from_bounds(*source['bounds'],src.shape[1],src.shape[0]);a0,a1,b0,b1=c['source_bbox_yxyx'];geo=c['geometry'];tt=Affine(*geo['target_transform'][:6])*Affine.translation(b0,a0)*Affine.scale(w/display_w,h/display_h);registered=np.zeros((display_h,display_w,3),np.uint8)
        for band in range(3):reproject(src[:,:,band],registered[:,:,band],src_transform=st,src_crs=source['crs'],dst_transform=tt,dst_crs=geo['target_crs_wkt'],resampling=Resampling.bilinear,num_threads=1)
        page.paste(Image.fromarray(registered),(left+580,top+75));boundary=hidden&~ndimage.binary_erosion(hidden)
        for offset in (0,580):
            xy=[(left+offset+(float(x)+.5)*display_w/w,top+75+(float(y)+.5)*display_h/h) for y,x in course];d.line(xy,fill='#e58e00',width=2)
            for y,x in zip(*np.nonzero(boundary)):
                xx=left+offset+(x+.5)*display_w/w;yy=top+75+(y+.5)*display_h/h;d.rectangle((xx-1,yy-1,xx+1,yy+1),fill='#ed00bf')
        epoch=source.get('epoch')
        if not epoch:epoch=' / '.join(sorted({str(v['Year']) for v in source['local_features']}))
        notes=[f"Hidden: {c['hidden_cells']:,} cells / {c['hidden_cells']*.000625:.4f} km². Course: {c['raw_course_length_m']/1000:.2f} km.",source['provider']+' | '+epoch,'Water/roads/structures and observed valley banks require inspection.','No hidden heights or course geometry are supplied to reconstruction.']
        for k,t in enumerate(notes):d.text((left,top+display_h+93+k*30),t,font=small,fill='black')
        rows.append(dict(id=c['id'],truth_sha256=c['truth_sha256'],observations_sha256=c['observations_sha256'],imagery_sha256=r['sha256']))
    d.text((25,2320),'Terrain light 315/45, x2, shade [0,1]; image epochs differ from DEMs. One gap shape does not prove arbitrary-gap recovery.',font=small,fill='black')
    dest=out/'comparison.png';page.save(dest);(out/'READBACK.json').write_text(json.dumps(dict(status='KNOWN_GROUND_EXTRACTIONS_REQUIRE_REVIEW',plate=str(dest),plate_sha256=digest(dest),references=rows,layouts=1,physical_steps=0,terrain_attempts=0),indent=2)+'\n',encoding='utf-8')

if '--gap-cases' in sys.argv:
    inspect_gap_cases();raise SystemExit

'''
new=old.replace('def inspect_source_water():',addition+'def inspect_source_water():',1);ast.parse(new);dest=p/'_scratch/earth_source_inspection_20261031_v51.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
