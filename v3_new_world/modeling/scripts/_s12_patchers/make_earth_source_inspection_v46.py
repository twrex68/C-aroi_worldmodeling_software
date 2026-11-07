"""Existing renderer: new source lateral-context field, original GIS unchanged."""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v45.py').read_text(encoding='utf-8')
fn=r'''
def inspect_source_reach_context():
    from scipy import ndimage
    ap=argparse.ArgumentParser()
    for key in ('source-reach-context','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.source_reach_context);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');assert digest(src/'contexts.npz')==r['payload_sha256']
    ip=Path(a.imagery);imr=read(ip/'INSPECTION.json');assert digest(ip/'source_masks.npz')==imr['payload_sha256']
    page=Image.new('RGB',(2580,4210),'white');draw=ImageDraw.Draw(page)
    title=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    lines=['Six accepted GIS references | NEW lateral valley-context fields for review',
      'Blue: selected existing course. Green: complete lateral contributing terrain. Orange / red: open upstream / downstream sections.',
      'Source heights unchanged; routing-only conditioning identifies the course. Mainstem input is not a fabricated sink.',
      'North up; 25 m retained GIS; light 315/45, exaggeration 2x, fixed shade [0,1]. Colour uses a common 300 m mean per source row.']
    for i,line in enumerate(lines):draw.text((20,10+34*i),line,font=title if i==0 else small,fill='black')
    for x,label in zip((20,880,1740),('Original GIS + approved footprint','Selected lateral context / same GIS','Existing scientific imagery / 18 km locator')):
        draw.text((x,158),label,font=font if x!=1740 else small,fill='black')
    with np.load(src/'contexts.npz') as data,np.load(ip/'source_masks.npz') as images:
      for i,ref in enumerate(r['references']):
        ident=ref['id'];top=205+i*640;z=data[ident+'_height_m'];eligible=data[ident+'_eligible'];mask=data[ident+'_context'];course=data[ident+'_course']
        shift=300-float(z[eligible].mean());rgb=RD.render(z+shift,.025,exag=2.,shade_transfer=(0.,1.))
        full=rgb.copy();full[eligible&~ndimage.binary_erosion(eligible)]=[220,0,180]
        full[mask&~ndimage.binary_erosion(mask)]=[0,190,80];full[course[:,0],course[:,1]]=[0,80,245]
        draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | selected course {ref["length_m"]/1000:.2f} km | lateral land {ref["context_area_km2"]:.2f} km2',font=font,fill='black')
        page.paste(Image.fromarray(full).resize((540,540),Image.Resampling.NEAREST),(20,top+38))
        draw.text((575,top+65),'18 x 18 km',font=small,fill='black')
        draw.text((575,top+98),'Magenta: approved',font=small,fill='black');draw.text((575,top+126),'source footprint',font=small,fill='black')
        y0,y1,x0,x1=ref['context_bbox_yxyx'];y0=max(0,y0-6);y1=min(z.shape[0],y1+6);x0=max(0,x0-6);x1=min(z.shape[1],x1+6)
        crop=rgb[y0:y1,x0:x1].copy();m=mask[y0:y1,x0:x1];crop[~m]=(crop[~m].astype(float)*.45+255*.55).astype(np.uint8)
        crop[m&~ndimage.binary_erosion(m)]=[0,190,80]
        local=course-np.array([y0,x0]);crop[local[:,0],local[:,1]]=[0,80,245]
        factor=min(760/crop.shape[1],540/crop.shape[0]);cw,ch=round(crop.shape[1]*factor),round(crop.shape[0]*factor)
        panel=Image.fromarray(crop).resize((cw,ch),Image.Resampling.NEAREST);pd=ImageDraw.Draw(panel)
        for point,col in ((local[0],'orange'),(local[-1],'red')):
            px,py=(point[1]+.5)*factor,(point[0]+.5)*factor;pd.ellipse((px-5,py-5,px+5,py+5),fill=col,outline='black')
        page.paste(panel,(880,top+38));draw.text((880,top+585),f'{(x1-x0)*.025:.2f} x {(y1-y0)*.025:.2f} km | no source height edits',font=small,fill='black')
        pic=Image.fromarray(images[ident+'_imagery_rgb']).resize((540,540),Image.Resampling.LANCZOS)
        overlay=np.zeros(z.shape+(4,),np.uint8);overlay[mask&~ndimage.binary_erosion(mask)]=[0,255,100,255]
        overlay[eligible&~ndimage.binary_erosion(eligible)]=[255,0,210,255]
        pic=pic.convert('RGBA');pic.alpha_composite(Image.fromarray(overlay).resize((540,540),Image.Resampling.NEAREST));page.paste(pic.convert('RGB'),(1740,top+38))
        draw.text((1740,top+585),f'Routing-only conditioning on selected course: max {ref["selected_conditioning_max_m"]:.2f} m',font=small,fill='black')
        draw.text((20,top+585),f'Open mainstem contacts: {len(ref["incoming_flat_edges"])} in / {len(ref["outgoing_flat_edges"])} out',font=small,fill='black')
    notes=['Review the mapped valley sides and divides as local guidance, not whole watersheds or completed Cëaroi banks.',
      'The graph selects lateral context; it does not prove surveyed bank geometry. Source DSM, human works and imagery-date limitations remain.',
      'Actual target banks, authored hydrology, detail, joins and no-copy checks remain open. Existing source selections and pilot stay preserved.']
    for i,line in enumerate(notes):draw.text((20,4075+35*i),line,font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    (out/'READBACK.json').write_text(json.dumps(dict(status='SOURCE_LATERAL_CONTEXT_REVIEW_PENDING',plate_sha256=digest(plate),
        source_payload_sha256=r['payload_sha256'],imagery_payload_sha256=imr['payload_sha256'],inspector_sha256=digest(__file__),renderer_sha256=digest(RD.__file__),layouts=1,terrain_attempts=0),indent=2),encoding='utf-8')

if '--source-reach-context' in sys.argv:
    inspect_source_reach_context();raise SystemExit(0)

'''
marker='def inspect_single_grid_support():';assert old.count(marker)==1
new=old.replace(marker,fn+marker);ast.parse(new)
target=p/'_scratch/earth_source_inspection_20261031_v46.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
