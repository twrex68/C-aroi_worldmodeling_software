"""Extend existing inspector49 with registered source-surface quality review.
REUSE CHECK: same RD renderer, saved fine GIS, scientific imagery and mask
registration. No new terrain renderer, source selection or terrain generation.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'_scratch/earth_source_inspection_20261031_v49.py').read_text(encoding='utf-8')
addition=r'''
def inspect_source_water():
    from scipy import ndimage
    from pyproj import Transformer
    ap=argparse.ArgumentParser()
    for key in ('source-water','references','composition','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();water=Path(a.source_water);refs=Path(a.references);src=Path(a.composition);imdir=Path(a.imagery);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    wr=read(water/'READBACK.json');ir=read(imdir/'READBACK.json');comp=read(src/'COMPOSITION.json')
    assert digest(water/'water_overlap.npz')==wr['payload_sha256']
    assert digest(ir['image'])==ir['image_sha256']
    with np.load(water/'water_overlap.npz') as f:masks={k:f[k] for k in f.files}
    with np.load(src/'source_field.npz') as f:field={k:f[k] for k in f.files}
    page=Image.new('RGB',(2400,1780),'white');d=ImageDraw.Draw(page)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21)
    d.text((25,15),'Source-quality correction | water elevations are not valley-bed elevations',font=title,fill='black')
    d.text((25,65),'Proposal only: keep approved footprints and native GIS; exclude mapped water from dry-land seeds and gradient stencils.',font=font,fill='black')
    d.text((25,102),'Cyan: approved footprint edge   Blue: mapped water   Magenta: water cells consumed by the current source assembly',font=small,fill='black')
    rows=[]
    for i,r in enumerate(wr['references']):
        ident=r['id'];x=25+i*790;y=195
        with np.load(refs/(ident+'.npz')) as f:z=f['height_m']
        eligible=masks[ident+'_approved'];watermask=masks[ident+'_mapped_water'];assert z.shape==eligible.shape==watermask.shape
        unit=next(u for u in comp['units'] if u['reference_id']==ident);mine=field['owner']==unit['unit_id'];used=np.zeros(z.shape,bool);used[field['source_y'][mine],field['source_x'][mine]]=True;contaminated=used&watermask
        rgb=RD.render(z-float(z[eligible].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~eligible]=(rgb[~eligible]*.30+170).astype(np.uint8)
        rgb[watermask&eligible]=[0,95,230];rgb[eligible&~ndimage.binary_erosion(eligible)]=[0,235,235]
        rgb[ndimage.binary_dilation(contaminated,iterations=2)&eligible]=[225,0,135]
        page.paste(Image.fromarray(rgb).resize((750,750),Image.Resampling.NEAREST),(x,y))
        d.text((x,150),ident.replace('_',' ').title()+' | 38 km overview',font=font,fill='black')
        area=r['mapped_water_cells_in_approval']*.000625
        d.text((x,958),f'Mapped water within approval: {area:.2f} km²',font=small,fill='black')
        d.text((x,990),f"Affected: {r['owned_gradient_cells_on_water']:,} gradient cells / {r['retained_branch_cells_on_water']:,} branch cells",font=small,fill='black')
        dry=eligible&~watermask;labels,n=ndimage.label(dry,structure=np.ones((3,3),bool));areas=np.bincount(labels.ravel());areas[0]=0
        rows.append(dict(id=ident,proposed_eligible_cells=int(dry.sum()),mapped_water_excluded_cells=int((eligible&watermask).sum()),dryland_pixel_components=int(n),largest_dryland_component_cells=int(areas.max()),connected_landform_capacity_qualified=False))
    # Exact registered NAIP crop. Course overlaid in its EPSG:3857 coordinates.
    img=Image.open(ir['image']).convert('RGB').resize((680,680),Image.Resampling.LANCZOS);page.paste(img,(25,1060));box=ir['image_export_metadata']['extent'];tr=Transformer.from_crs('EPSG:4326','EPSG:3857',always_xy=True);points=[]
    for lon,lat in ir['source_course_lonlat']:
        x,y=tr.transform(lon,lat);points.append((25+680*(x-box['xmin'])/(box['xmax']-box['xmin']),1060+680*(box['ymax']-y)/(box['ymax']-box['ymin'])))
    d.line(points,fill='#ff00cc',width=4)
    lines=[
      'Why the source check matters',
      'Nebraska: the marked course crosses a reservoir; an embankment is visible.',
      'Official NAIP image: 23 July 2022; native catalogue resolution 0.6 m.',
      'The DEM course varies by only 5.5 cm across about 680 m.',
      'Fitting that water level as a dry valley produced an almost-flat reach.',
      '',
      'What this proposed field changes',
      'Blue areas cannot supply dry-land elevations or derivative stencils.',
      'Re-select complete connected landforms; do not stamp disconnected remnants.',
      'Retain water features as separate evidence. Do not invent submerged beds.',
      'No Cëaroi lake, authored feature, accepted carving or outlet is changed.',
      '',
      'Limits still to check',
      '3DHP includes legacy mapping; shoreline accuracy and dates vary.',
      'Magenta markers enlarged for visibility; exact 25 m flags are retained.',
      'Dams, roads and unmapped water still need local imagery checks.',
      'Uruguay, Córdoba and Guadalete are not certified by this US inventory.',
      'Dry-land pixel connectivity is not proof of complete valleys or banks.',
      'Source reselection and terrain shaping have not been performed.'
    ]
    for k,line in enumerate(lines):d.text((750,1060+k*35),line,font=font if k in (0,6,12) else small,fill='black')
    dest=out/'comparison.png';page.save(dest)
    result=dict(status='SOURCE_QUALITY_FIELD_REVIEW_PENDING',plate=str(dest),plate_sha256=digest(dest),water_masks_sha256=wr['payload_sha256'],imagery_sha256=ir['image_sha256'],references=rows,mask_adopted=False,source_heights_unchanged=True,new_terrain_attempts=0,physical_steps=0,layouts=1)
    (out/'READBACK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if '--source-water' in sys.argv:
    inspect_source_water();raise SystemExit

'''
new=old.replace('def inspect_recomposed25():',addition+'def inspect_recomposed25():',1)
ast.parse(new);dest=p/'_scratch/earth_source_inspection_20261031_v50.py';assert not dest.exists();dest.write_text(new,encoding='utf-8');print(dest)
