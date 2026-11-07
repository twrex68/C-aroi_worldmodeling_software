"""Extend inspector53 for observed-only branch/section review; same renderer.
REUSE CHECK: inspector52 registered imagery and53 diagnostic charts. No new
GIS reader, terrain generator, source extent or gap-height reconstruction.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v53.py').read_text(encoding='utf-8')
addition='''
def inspect_gap_connections():
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling,transform
    ap=argparse.ArgumentParser()
    for key in ('gap-connections','cases','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    report=read(Path(a.gap_connections)/'READBACK.json');cases=read(Path(a.cases)/'READBACK.json');images=read(a.imagery);page=Image.new('RGB',(1830,3450),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30);checks=[]
    d.text((20,15),'Observed valley connections | no invented paths through the gaps',font=title,fill='black')
    d.text((20,58),'Blue: observed paths reaching missing ground (three strongest bold). Orange: possible receiving paths, still uncertain.',font=small,fill='black')
    d.text((20,91),'Grey: missing ground plus one-cell shade guard. Green/purple/red: three measured sections; width is available support, not a bank claim.',font=small,fill='black')
    d.text((20,122),'Review: are these visible courses and measured profiles suitable guidance for matching connected donor valleys?',font=small,fill='black')
    for i,r in enumerate(report['references']):
        c=next(c for c in cases['references'] if c['id']==r['id']);im=next(q for q in images['references'] if q['id']==r['id']);assert digest(r['payload'])==r['payload_sha256'] and digest(im['path'])==im['sha256']
        with np.load(c['observations']) as f:original=f['height_m'];known=f['observed']
        with np.load(r['payload']) as f:z=f['height_m'];obs=f['observed'];safe=f['complete_stencil'];recv=f['known_receivers']
        assert np.array_equal(original,z,equal_nan=True) and np.array_equal(known,obs) and np.array_equal(safe,ndimage.binary_erosion(obs,np.ones((3,3),bool)))
        h,w=z.shape;ids=np.flatnonzero(recv.ravel()>=0);dest=recv.ravel()[ids];assert safe.ravel()[ids].all() and obs.ravel()[dest].all() and np.all(z.ravel()[ids]>z.ravel()[dest])
        for path in r['incoming_paths']:
            pts=np.array(path['path_yx']);q=np.ravel_multi_index(pts.T,z.shape);assert np.array_equal(recv.ravel()[q[:-1]],q[1:]) and obs.ravel()[q].all()
        for section in r['sections']:
            coords=np.array(section['section_yx']);iy=np.floor(coords[:,:,0]).astype(int);ix=np.floor(coords[:,:,1]).astype(int);fy=coords[:,:,0]-iy;fx=coords[:,:,1]-ix;val=np.zeros(iy.shape)
            for dy,dx,weight in ((0,0,(1-fy)*(1-fx)),(1,0,fy*(1-fx)),(0,1,(1-fy)*fx),(1,1,fy*fx)):
                assert obs[iy+dy,ix+dx].all();val+=z[iy+dy,ix+dx]*weight
            assert np.allclose(val,section['height_m'],rtol=0,atol=1e-5)
        top=175+i*535;dw=500;dh=round(dw*h/w);geo=c['geometry'];y0,y1,x0,x1=c['source_bbox_yxyx'];tt=Affine(*geo['target_transform'][:6])*Affine.translation(x0,y0);cx,cy=tt*(w/2,h/2);lon,lat=transform(geo['target_crs_wkt'],'EPSG:4326',[cx],[cy]);d.text((20,top),r['id'].replace('_',' ').title()+f' | {lat[0]:.4f}, {lon[0]:.4f}',font=font,fill='black')
        mean=float(z[obs].mean());display=np.where(obs,z,mean);rgb=RD.render(display-mean+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~safe]=[216,216,216];page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.NEAREST),(20,top+38))
        src=np.array(Image.open(im['path']).convert('RGB'));assert src.std(axis=(0,1)).max()>2;source=im['source'];st=from_bounds(*source['bounds'],src.shape[1],src.shape[0]);registered=np.zeros((dh,dw,3),np.uint8)
        for band in range(3):reproject(src[:,:,band],registered[:,:,band],src_transform=st,src_crs=source['crs'],dst_transform=tt*Affine.scale(w/dw,h/dh),dst_crs=geo['target_crs_wkt'],resampling=Resampling.bilinear,num_threads=1)
        page.paste(Image.fromarray(registered),(550,top+38));boundary=(~obs)&ndimage.binary_dilation(obs,np.ones((3,3),bool));colors=['#006b35','#a626c7','#d42135'];drawn=0
        for left in (20,550):
            def points(path):return [(left+(x+.5)*dw/w,top+38+(y+.5)*dh/h) for y,x in path]
            for path in r['possible_receiving_paths']:d.line(points(path['path_yx']),fill='#cf8514',width=1)
            for k,path in enumerate(r['incoming_paths']):d.line(points(path['path_yx']),fill='#006dba',width=3 if k<3 else 1)
            for k,section in enumerate(r['sections']):
                d.line(points(section['section_yx'][0]),fill=colors[k],width=2)
            for yy,xx in zip(*np.nonzero(boundary)):
                px,py=points([[yy,xx]])[0];d.point((px,py),fill='#e900be')
            d.line((left,top+dh+50,left+dw*1000/(w*25),top+dh+50),fill='black',width=3);d.text((left+175,top+dh+38),'1 km',font=small,fill='black');drawn+=len(r['incoming_paths'])+len(r['possible_receiving_paths'])
        left=1090;d.text((left,top),'Measured cross-sections (centre height removed)',font=small,fill='black');sections=r['sections'];half=max(max(abs(np.array(s['offset_m']))) for s in sections);series=[np.array(s['height_m'][0])-np.array(s['height_m'][0])[len(s['offset_m'])//2] for s in sections];low=min(v.min() for v in series);high=max(v.max() for v in series);ctop=top+70;cw=690;ch=220;d.rectangle((left,ctop,left+cw,ctop+ch),outline='#888888')
        for k,(section,v) in enumerate(zip(sections,series)):
            xy=[(left+(float(x)+half)/(2*half)*cw,ctop+ch-(float(y)-low)/max(high-low,1e-9)*ch) for x,y in zip(section['offset_m'],v)];d.line(xy,fill=colors[k],width=3)
        notes=[f'Distance: {-half:.0f} to {half:.0f} m | height: {low:.1f} to {high:.1f} m',f"All {len(r['incoming_paths'])} incoming / {len(r['possible_receiving_paths'])} possible receiving paths drawn.",'Only visible sending stencils define the blue paths.','No hidden heights or hidden course used.','Sections can include adjacent hills and tributaries.','No crossing selected; no reconstructed surface.',('Unknown water reaches frame; outside context unproven.' if r['unknown_components_touching_frame'] else 'The test window does not certify a whole catchment.')]
        for k,t in enumerate(notes):d.text((left,top+310+k*28),t,font=small,fill='black')
        assert drawn==2*(len(r['incoming_paths'])+len(r['possible_receiving_paths']));checks.append(dict(id=r['id'],input_sha256=r['payload_sha256'],all_paths_drawn=True,independent_observations_paths_sections_pass=True,source_latlon=[lat[0],lon[0]],source_imagery_sha256=im['sha256']))
    d.text((20,3405),'25 m terrain, 315/45 light, x2 exaggeration. Original imagery retained; epochs differ. This is guidance review, not reconstructed terrain.',font=small,fill='black');plate=out/'comparison.png';page.save(plate);(out/'READBACK.json').write_text(json.dumps(dict(status='OBSERVED_CONNECTION_GUIDANCE_REVIEW_PENDING',plate=str(plate),plate_sha256=digest(plate),references=checks,layouts=1,physical_steps=0,terrain_attempts=0,source_receipt_sha256=digest(Path(a.gap_connections)/'READBACK.json')),indent=2),encoding='utf-8')

if '--gap-connections' in sys.argv:
    inspect_gap_connections();raise SystemExit

'''
new=old.replace('def inspect_gap_reconstruction():',addition+'def inspect_gap_reconstruction():',1);ast.parse(new);dest=p/'_scratch/earth_source_inspection_20261031_v54.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
