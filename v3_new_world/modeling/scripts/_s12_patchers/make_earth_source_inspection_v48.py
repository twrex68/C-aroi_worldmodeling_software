"""Extend existing branch-comparison inspection to saved25m recomposition.
REUSE CHECK: inspector47 branch/whole-context views, RD2 fixed-light renderer,
source_extent_proposal registered imagery. No terrain or new image generator.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v47.py').read_text(encoding='utf-8')
fn=r'''def inspect_recomposed25():
    import os
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling
    ap=argparse.ArgumentParser()
    for key in ('recomposed25','composition','references','eligibility','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();check=Path(a.recomposed25);src=Path(a.composition);references=Path(a.references);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(check/'READBACK.json');comp=read(src/'COMPOSITION.json');catalog=read(references/'READBACK.json');eligibility=read(Path(a.eligibility)/'INSPECTION.json');assert sha(check/'projection.npz')==r['projection_sha256'];assert sha(src/'source_field.npz')==r['source_field_sha256']
    with np.load(check/'projection.npz') as f:z=f['height_m'];valid=f['valid']
    with np.load(src/'source_field.npz') as f:field={k:f[k] for k in f.files}
    page=Image.new('RGB',(2400,2910),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    d.text((20,10),'Whole-tributary source recomposition | six approved fine GIS references | NOT Cëaroi terrain',font=font,fill='black')
    d.text((20,48),'25 m retained surface; light 315/45, x2, fixed shade [0,1]. Colour datum aligned; no relief amplification.',font=small,fill='black')
    near=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True);rgb=RD.render(z[tuple(near)]-float(z[valid].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~valid]=[242,242,242]
    scale=min(1500/z.shape[1],900/z.shape[0]);dsize=(round(z.shape[1]*scale),round(z.shape[0]*scale));page.paste(Image.fromarray(rgb).resize(dsize,Image.Resampling.NEAREST),(20,100))
    palette=['#c2185b','#0066cc','#aa6600','#00a090','#8822bb','#bb3333'];origin=field['origin_yx']
    for u,col in zip(comp['units'],palette):
        y,x=np.array(u['receiving_yx_global'])-origin;px,py=20+(x+.5)*scale,100+(y+.5)*scale;d.ellipse((px-7,py-7,px+7,py+7),outline=col,width=3);d.text((px+9,py-15),str(u['unit_id']),font=small,fill=col)
    d.text((1580,105),f'Whole field: {z.shape[1]*.025:.3f} x {z.shape[0]*.025:.3f} km',font=font,fill='black')
    for i,u in enumerate(comp['units']):d.text((1580,155+i*35),str(u['unit_id'])+'. '+u['reference_id'].replace('_',' '),font=small,fill=palette[i])
    notes=[f'{r["valid_cells"]:,} valid cells; five source tributary substitutions.','No physical erosion or constrained drainage fit.',f'{r["interior_raw_pit_cells"]:,} raw interior pits remain.',f'{r["prescribed_nondescending_edges"]:,} / {r["prescribed_edges"]:,} intended links do not descend.','Different graph structure is not final novelty proof.','Five references have supported broad-band comparisons.','Guadalete has only fine-band isolated support;','its larger displayed neighborhood mixes donor terrain.','Numbers mark new receiving connections.','Numerical outer edge is not an authored coastline.']
    for i,t in enumerate(notes):d.text((1580,410+i*34),t,font=small,fill='black')
    d.line((1580,805,1580+round(200*scale),805),fill='black',width=5);d.text((1580,825),'5 km at overview scale',font=small,fill='black')
    rows=[]
    for i,u in enumerate(comp['units']):
        ident=u['reference_id'];ref=next(x for x in catalog['references'] if x['id']==ident);grid=Path(ref['saved_grid']);assert sha(grid)==ref['saved_grid_sha256']
        with np.load(grid) as f:earth=f['height_m']
        binding=next(x for x in read(src/'INPUTS.json')['references'] if x['id']==ident)
        with np.load(binding['binding']) as f:eligible=f['eligible']
        own=field['owner']==u['unit_id'];sy=field['source_y'][own];sx=field['source_x'][own];smask=np.zeros(earth.shape,bool);smask[sy,sx]=True;distance=ndimage.distance_transform_edt(smask);centres=ndimage.binary_erosion(eligible,iterations=103)
        assert centres.any();score=np.where(centres,distance,-1.)
        if score.max()>0:cy,cx=np.unravel_index(np.argmax(score),score.shape)
        else:
            ys,xs=np.nonzero(centres);k=int(np.argmin((ys-sy.mean())**2+(xs-sx.mean())**2));cy,cx=int(ys[k]),int(xs[k])
        cy,cx=int(cy),int(cx)
        y0,y1,x0,x1=cy-102,cy+102,cx-102,cx+102;source=earth[y0:y1,x0:x1];ys,xs=np.indices(source.shape);syy=ys+y0;sxx=xs+x0;coords=np.stack((syy,sxx),-1)@np.array(u['rotation']).T+u['shift_yx']-origin;ty,tx=coords[...,0],coords[...,1];inside=(ty>=0)&(tx>=0)&(ty<z.shape[0])&(tx<z.shape[1]);inside[inside]=valid[ty[inside],tx[inside]];actual=np.full(source.shape,np.nan);actual[inside]=z[ty[inside],tx[inside]];selected=np.zeros(source.shape,bool);selected[inside]=field['owner'][ty[inside],tx[inside]]==u['unit_id'];edge=selected&~ndimage.binary_erosion(selected)
        left=20+(i%2)*1190;top=1030+(i//2)*560;d.text((left,top),f'{i+1}. {ident.replace("_"," ")} | each panel 5.10 x 5.10 km',font=font,fill='black')
        for col,title in enumerate(('Original Earth terrain','Recomposed actual neighborhood','Scientific image context')):d.text((left+col*385,top+40),title,font=small,fill='black')
        for col,arr in enumerate((source,actual)):
            ok=np.isfinite(arr);near=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True);display=arr[tuple(near)];rgb=RD.render(display-float(arr[ok].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~ok]=[240,240,240];rgb[edge]=[0,210,235];page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(left+col*385,top+75))
        ir=ref['imagery']
        if 'prior_metadata' in ir:archive=references.parent/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
        else:
            spec=next(x['spec'] for x in eligibility['references'] if x['spec']['id']==ident);archive=Path(spec['imagery'])/spec['imagery_archive']
        with zipfile.ZipFile(archive) as b:raw=b.read(ir['member'])
        assert hashlib.sha256(raw).hexdigest()==ir['sha256']
        with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
        photo=np.zeros((4,204,204),np.uint8);geo=ref['geometry'];transform=Affine(*geo['target_transform'][:6])*Affine.translation(x0,y0)
        for band in range(4):reproject(rgba[:,:,band],photo[band],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=transform,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
        assert (photo[3]==255).all();page.paste(Image.fromarray(photo[:3].transpose(1,2,0)).resize((360,360),Image.Resampling.LANCZOS),(left+770,top+75))
        metric=next(x for x in r['references'] if x['id']==ident);ratios=[('unknown' if b['ratio'] is None else f'{b["ratio"]:.4f}') for b in metric['bands']]
        d.text((left,top+450),'Cyan = this donor’s retained footprint; outside it is actual mixed terrain.',font=small,fill='black');d.text((left,top+482),'Supported variation ratios, 150–300 / 300–600 / 600–1200 m: '+ ' / '.join(ratios),font=small,fill='black')
        rows.append(dict(id=ident,comparison_source_bbox_yxyx=[y0,y1,x0,x1],source_shape=list(source.shape),actual_unavailable_cells=int(np.sum(~np.isfinite(actual))),isolated_owned_cells=int(selected.sum()),source_geometry=geo))
    d.text((20,2760),'Comparison support is reported, not replaced by an invented realism score. Drainage, joins and final novelty remain unqualified.',font=small,fill='black')
    d.text((20,2800),'The accepted Cëaroi pilot, authored features, carving and outlet were not changed by this source-method test.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    with (out/'READBACK.json').open('x') as f:json.dump(dict(status='SOURCE_RECOMPOSITION_DIAGNOSTIC_PENDING_INSPECTION',plate=str(plate),plate_sha256=sha(plate),input_sha256=sha(check/'READBACK.json'),comparison_windows=rows,layouts=1,terrain_attempts=0,renderer_sha256=sha(RD.__file__),inspector_sha256=sha(__file__)),f,indent=2);f.flush();os.fsync(f.fileno())

if '--recomposed25' in sys.argv:
    inspect_recomposed25();raise SystemExit(0)

'''
marker='def inspect_production_placement():';assert old.count(marker)==1;new=old.replace(marker,fn+marker);ast.parse(new);target=p/'_scratch/earth_source_inspection_20261031_v48.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
