"""Extend inspector55 with registered production-observation comparisons.
REUSE CHECK: inspector54/48 source/imagery registration and renderer2. Same
terrain shading, no new renderer, source acquisition or Earth reconstruction.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v55.py').read_text(encoding='utf-8')
addition='''
def inspect_production_observations():
    import os
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling,transform
    ap=argparse.ArgumentParser()
    for key in ('production-observations','catalog','eligibility','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.production_observations);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    report=read(src/'READBACK.json');catalog=read(a.catalog);eligibility=read(a.eligibility);pages=[];checks=[]
    for sheet in range(2):
        page=Image.new('RGB',(2340,2370),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30)
        d.text((20,15),'Production guidance from approved larger GIS banks | no Earth-gap reconstruction',font=title,fill='black')
        d.text((20,60),'Original terrain -> retained observed cell means -> registered scientific image. Same physical footprint in each row.',font=small,fill='black')
        d.text((20,93),'Cyan: connected contributing core with complete sample/gradient support. Grey: unavailable ground or shading stencil.',font=small,fill='black')
        d.text((20,126),'These selections do not replace the full approved banks. They are source guidance, not placed or final Cëaroi terrain.',font=small,fill='black')
        for j,r in enumerate(report['references'][sheet*3:sheet*3+3]):
            ref=next(x for x in catalog['references'] if x['id']==r['id']);assert sha(r['payload'])==r['payload_sha256'] and sha(r['source']['grid'])==r['source']['grid_sha256']
            with np.load(r['payload']) as f:z=f['source_height_m'];obs=f['observed'];core=f['connected_core'];sample=f['sampled_height_m'];known=f['sampled_observed']
            y0,y1,x0,x1=r['source_window_yxyx'];h,w=z.shape;assert np.array_equal(known,np.isfinite(sample)) and known[core[1:-1,1:-1]].all()
            with np.load(r['source']['grid']) as f:assert np.array_equal(z,f['height_m'][y0:y1,x0:x1])
            expected=ndimage.convolve1d(ndimage.convolve1d(z.astype(float),np.array([1.,6.,1.])/8,axis=0),np.array([1.,6.,1.])/8,axis=1)[1:-1,1:-1]
            assert np.allclose(sample[known],expected[known],rtol=0,atol=1e-9)
            top=190+j*690;scale=min(690/w,455/h);dw,dh=round(w*scale),round(h*scale);coreedge=core&~ndimage.binary_erosion(core)
            geo=ref['geometry'];tr=Affine(*geo['target_transform'][:6])*Affine.translation(x0,y0);cx,cy=tr*(w/2,h/2);lon,lat=transform(geo['target_crs_wkt'],'EPSG:4326',[cx],[cy])
            d.text((20,top),f"{r['id'].replace('_',' ').title()} | {w*.025:.2f} x {h*.025:.2f} km | {lat[0]:.4f}, {lon[0]:.4f}",font=font,fill='black')
            for col,label in enumerate(('Original 25 m GIS terrain','Observed 25 m sampling','Registered scientific image')):d.text((20+col*775,top+39),label,font=small,fill='black')
            for col in range(2):
                arr=z.astype(float).copy();valid=ndimage.binary_erosion(obs,np.ones((3,3),bool))
                if col:
                    arr[:]=np.nan;arr[1:-1,1:-1]=sample;valid[:]=False;valid[1:-1,1:-1]=known;valid=ndimage.binary_erosion(valid,np.ones((3,3),bool))
                ok=np.isfinite(arr);nearest=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True);display=arr[tuple(nearest)]
                rgb=RD.render(display-float(z[core].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~valid]=[185,185,185];rgb[coreedge]=[0,215,230]
                page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.NEAREST),(20+col*775,top+75))
            ir=ref['imagery']
            if 'prior_metadata' in ir:archive=Path(a.catalog).parent.parent/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
            else:
                spec=next(x['spec'] for x in eligibility['references'] if x['spec']['id']==r['id']);archive=Path(spec['imagery'])/spec['imagery_archive']
            with zipfile.ZipFile(archive) as f:raw=f.read(ir['member'])
            assert hashlib.sha256(raw).hexdigest()==ir['sha256']
            with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
            photo=np.zeros((4,h,w),np.uint8)
            for band in range(4):reproject(rgba[:,:,band],photo[band],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=tr,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
            assert (photo[3]==255).all();rgb=photo[:3].transpose(1,2,0).copy();rgb[coreedge]=[0,215,230];page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.LANCZOS),(1570,top+75))
            for col in range(3):
                left=20+col*775;d.line((left,top+75+dh+12,left+1000/25*scale,top+75+dh+12),fill='black',width=3);d.text((left+1000/25*scale+10,top+75+dh),'1 km',font=small,fill='black')
            notes=[f"Connected core {r['selected_core']['branch_area_km2']:.2f} km2; surrounding context {r['selected_core']['context_area_km2']:.2f} km2. No missing cells inside its retained core.",f"{r['sampled_unknown_cells']:,} context cells withheld; no water-bed reconstruction. {r['pool_count']} screened alternatives in this bank; counts are not a realism score.",'Whole-context landforms and human modifications remain visible. Banks are not restricted to these six windows; target novelty/drainage remain unqualified.']
            for k,line in enumerate(notes):d.text((20,top+565+k*29),line,font=small,fill='black')
            checks.append(dict(id=r['id'],payload_sha256=r['payload_sha256'],source_window_yxyx=r['source_window_yxyx'],independent_array_and_integral_check=True,imagery_sha256=ir['sha256'],imagery_archive=str(archive),latlon=[lat[0],lon[0]]))
        d.text((20,2280),'Review: do these retained observed landscapes preserve the valleys, ridges and variety for actual Cëaroi placement?',font=font,fill='black')
        d.text((20,2322),'Terrain:315/45 light, x2, common shade transfer. Imagery epochs and native resolution vary; original receipts remain authoritative.',font=small,fill='black')
        dest=out/f'comparison_{sheet+1}.png';page.save(dest);pages.append(dict(path=str(dest),sha256=sha(dest)))
    with (out/'READBACK.json').open('x') as f:json.dump(dict(status='PRODUCTION_SOURCE_OBSERVATIONS_REVIEW_PENDING',pages=pages,references=checks,source_readback_sha256=sha(src/'READBACK.json'),layouts=2,terrain_attempts=0,physical_steps=0),f,indent=2);f.flush();os.fsync(f.fileno())

if '--production-observations' in sys.argv:
    inspect_production_observations();raise SystemExit(0)

'''
at=old.index('def inspect_gap_connections():');new=old[:at]+addition+old[at:];ast.parse(new);dest=p/'_scratch/earth_source_inspection_20261031_v56.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
