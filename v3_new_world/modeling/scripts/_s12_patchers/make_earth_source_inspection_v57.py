"""REUSE CHECK: inspector56 recomposed25 scientific-source panels, registered
imagery, source26 locator and renderer2 shared lighting. Add an explicit
observed-guidance proposal view: no shaded synthetic bed across unfitted
contacts, no new terrain renderer, no hidden unknown-source interpolation.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v56.py').read_text(encoding='utf-8')
new=r'''
def inspect_connected_proposal():
    import os
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling
    ap=argparse.ArgumentParser()
    for key in ('connected-proposal','check','references','eligibility','control','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.connected_proposal);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    r=read(src/'READBACK.json');inputs=read(src/'INPUTS.json');comp=read(src/'COMPOSITION.json');check=read(a.check)
    assert check['status']=='CONNECTED_PROPOSAL_READBACK_PASS_NOT_TERRAIN' and check['source_readback_sha256']==sha(src/'READBACK.json')
    assert sha(src/'observed_guidance.npz')==r['field_sha256'] and sha(src/'branch_graph.npz')==r['graph_sha256']
    with np.load(src/'observed_guidance.npz') as f:field={k:f[k] for k in f.files}
    with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
    catalog=read(Path(a.references)/'READBACK.json');eligibility=read(Path(a.eligibility)/'INSPECTION.json');ev=src.parent
    with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
    banks={};photos={};h,w=field['valid'].shape;origin=field['origin_yx'];units={u['unit_id']:u for u in comp['units']}
    for u in comp['units']:
        ident=u['reference_id'];entry=next(e for e in inputs['references'] if e['id']==ident)
        assert sha(entry['grid'])==entry['grid_sha256'] and sha(entry['binding'])==entry['binding_sha256']
        with np.load(entry['grid']) as f:z=f['height_m']
        with np.load(entry['binding']) as f:eligible=f['eligible']
        known=eligible&~water.get(ident+'_mapped_water',np.zeros(z.shape,bool));safe=ndimage.binary_erosion(known,np.ones((3,3),bool));banks[ident]=(z,safe)
        ref=next(x for x in catalog['references'] if x['id']==ident);ir=ref['imagery']
        if 'prior_metadata' in ir:archive=ev/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
        else:
            spec=next(x['spec'] for x in eligibility['references'] if x['spec']['id']==ident);archive=Path(spec['imagery'])/spec['imagery_archive']
        with zipfile.ZipFile(archive) as b:raw=b.read(ir['member'])
        assert hashlib.sha256(raw).hexdigest()==ir['sha256']
        with Image.open(io.BytesIO(raw)) as pic:rgba=np.array(pic.convert('RGBA'))
        photo=np.zeros((4,*z.shape),np.uint8);geo=ref['geometry']
        for band in range(4):reproject(rgba[:,:,band],photo[band],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=Affine(*geo['target_transform'][:6]),dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
        assert (photo[3][eligible]==255).all();photos[ident]=photo[:3].transpose(1,2,0)
    def reference_view(u,box):
        y0,y1,x0,x1=box;yy,xx=np.indices((y1-y0+2,x1-x0+2));points=np.stack((yy+y0-1+origin[0],xx+x0-1+origin[1]),-1)
        native=(points-np.array(u['shift_yx']))@np.array(u['rotation']);sy,sx=native[:,:,0],native[:,:,1];z,safe=banks[u['reference_id']]
        inside=(sy>=0)&(sx>=0)&(sy<z.shape[0])&(sx<z.shape[1]);height=np.full(sy.shape,300.,float);height[inside]=z[sy[inside],sx[inside]].astype(float)+u['datum_shift_m']
        available=np.zeros(sy.shape,bool);available[inside]=safe[sy[inside],sx[inside]]
        rgb=RD.render(height,.025,exag=2.,shade_transfer=(0.,1.))[1:-1,1:-1];ok=available[1:-1,1:-1];rgb[~ok]=[225,225,225]
        photo=np.full(sy.shape+(3,),225,np.uint8);photo[inside]=photos[u['reference_id']][sy[inside],sx[inside]]
        return rgb,photo[1:-1,1:-1],ok
    # Shade each source from its own known GIS gradients. Rendering a mixed
    # datum seed as a continuous heightmap would invent cliffs at the joins.
    # This is explicitly a guidance field, never a completed terrain preview.
    guidance=np.full((h,w,3),242,np.uint8)
    for u in comp['units']:
        rgb,_,ok=reference_view(u,(0,h,0,w));take=field['owner']==u['unit_id'];assert ok[take].all();guidance[take]=rgb[take]
    page=Image.new('RGB',(2400,2970),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    for i,line in enumerate(['Connected GIS arrangement in Cearoi | proposal for height fitting, NOT finished terrain',
        'Six observed landscapes; five whole-tributary replacements. Connected source valleys and ridges keep their measured shape.',
        'Each patch is shaded from its own GIS slopes. Magenta = unfitted joins; this view does not hide them as finished terrain.']):d.text((20,12+i*34),line,font=font if i==0 else small,fill='black')
    contact=np.zeros((h,w),bool);own=field['owner'];contact[:,:-1]|=(own[:,:-1]!=own[:,1:])&field['valid'][:,:-1]&field['valid'][:,1:];contact[:-1]|=(own[:-1]!=own[1:])&field['valid'][:-1]&field['valid'][1:]
    display=guidance.copy();display[contact]=[220,30,150];scale=min(1420/w,850/h);size=(round(w*scale),round(h*scale));page.paste(Image.fromarray(display).resize(size,Image.Resampling.NEAREST),(20,135))
    palette=['#0066cc','#bb6600','#009d83','#8b35bd','#c32d52','#386f22']
    for u,color in zip(comp['units'],palette):
        y,x=np.array(u['receiving_yx_global'])-origin;px,py=20+(x+.5)*scale,135+(y+.5)*scale;d.ellipse((px-8,py-8,px+8,py+8),fill='white',outline=color,width=3);d.text((px+10,py-17),str(u['unit_id']),font=small,fill=color)
    d.line((20,1015,20+round(200*scale),1015),fill='black',width=4);d.text((30+round(200*scale),1002),f'5 km | complete proposed context {int(field["valid"].sum())*.000625:.2f} km2',font=small,fill='black')
    d.text((1500,140),'Actual production location',font=font,fill='black');sr=read(Path(a.control)/'READBACK.json');assert sr['payload_sha256']==inputs['control_sha256'] and sha(Path(a.control)/'read_support.npz')==sr['payload_sha256']
    with np.load(Path(a.control)/'read_support.npz') as f:locator=f['native_basin_locator']
    H,W=locator.shape;loc=np.full((H//8+1,W//8+1,3),238,np.uint8);sample=locator[::8,::8];loc=loc[:sample.shape[0],:sample.shape[1]];loc[sample]=[166,193,218];lh,lw=loc.shape;ls=min(680/lw,500/lh);lsize=(round(lw*ls),round(lh*ls));page.paste(Image.fromarray(loc).resize(lsize,Image.Resampling.NEAREST),(1500,190))
    a0,b0,c0,d0=r['target_bbox_yxyx'];d.rectangle((1500+c0/8*ls,190+a0/8*ls,1500+d0/8*ls,190+b0/8*ls),outline='#d7191c',width=3);ay,ax=inputs['anchor_yx'];px,py=1500+ax/8*ls,190+ay/8*ls;d.ellipse((px-5,py-5,px+5,py+5),fill='yellow',outline='black')
    lat,lon=sr['anchor_latlon'];d.text((1500,715),f'Anchor {lat:.4f} N, {lon:.4f} E',font=small,fill='black')
    notes=['Blue: catchment locator, not a fixed boundary.','Red: this proposal inside the approved frame.','Yellow: preserved physical receiving point.','All six references supply known observations.','No Earth gaps reconstructed; no erosion run.','Root and five attachments differ from prior proposal.','Different connections are not final novelty proof.','Joins, banks and physical drainage remain unqualified.']
    for i,line in enumerate(notes):d.text((1500,755+i*30),line,font=small,fill='black')
    windows=[]
    for i,u in enumerate(comp['units']):
        ident=u['reference_id'];selected=graph['coordinates_yx'][graph['unit_ids']==u['unit_id']]-origin;cy,cx=np.rint(np.median(selected,axis=0)).astype(int);y0=int(np.clip(cy-102,0,h-204));x0=int(np.clip(cx-102,0,w-204));box=(y0,y0+204,x0,x0+204);sl=np.s_[y0:y0+204,x0:x0+204]
        original,photo,known=reference_view(u,box);actual=guidance[sl].copy();sel=field['owner'][sl]==u['unit_id'];edge=sel&~ndimage.binary_erosion(sel);original[edge]=[0,210,235];actual[edge]=[0,210,235]
        left=20+(i%2)*1190;top=1090+(i//2)*560;d.text((left,top),f'{i+1}. {ident.replace("_"," ")} | each panel 5.10 x 5.10 km',font=font,fill='black')
        for col,(title,rgb) in enumerate(zip(('Earth source before substitution','Proposed source arrangement','Registered scientific imagery'),(original,actual,photo))):
            d.text((left+col*385,top+40),title,font=small,fill='black');page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST if col<2 else Image.Resampling.LANCZOS),(left+col*385,top+78))
        d.text((left,top+455),'Cyan: this source retained here. Grey: unavailable or outside proposed context.',font=small,fill='black');d.text((left,top+488),'Shared 25 m source scale; light 315/45, vertical x2, fixed shade [0,1].',font=small,fill='black');windows.append(dict(id=ident,field_box_yxyx=list(box),known_source_cells=int(known.sum()),retained_source_cells=int(sel.sum())))
    d.text((20,2830),'Question: does this connected arrangement retain the valleys, ridges and variety you want to build on?',font=font,fill='black')
    d.text((20,2875),'Review of source organization only. Actual 25 m sampling, natural joins, receiving banks, drainage and final no-copy checks still must pass.',font=small,fill='black')
    d.text((20,2910),'Accepted pilot, carving and outlet remain unchanged. This proposal does not authorize full regional rollout or final terrain.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    report=dict(status='CONNECTED_PROPOSAL_VIEW_PENDING_INSPECTION',plate=str(plate),plate_sha256=sha(plate),input_sha256=sha(src/'READBACK.json'),check_sha256=sha(a.check),field_sha256=r['field_sha256'],graph_sha256=r['graph_sha256'],known_context_cells_rendered=int(field['valid'].sum()),proposal_nodes_in_view=len(graph['coordinates_yx']),visible_reference_count=6,windows=windows,layouts=1,terrain_attempts=0,renderer_sha256=sha(RD.__file__),inspector_sha256=sha(__file__))
    with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--connected-proposal' in sys.argv:
    inspect_connected_proposal();raise SystemExit(0)

'''
anchor='def inspect_production_observations():';assert old.count(anchor)==1;text=old.replace(anchor,new+anchor,1)
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items())
dest=p/'_scratch/earth_source_inspection_20261031_v57.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
