"""Existing inspector line: native geographic/control inventory, no terrain.
Reuse registered flat author art, geometry3 and saved receiving inventory.
All terrain subclasses still require separate 6-12 GIS reference comparisons;
this diagnostic neither creates a seed field nor qualifies new morphology.
"""
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v42.py').read_text(encoding='utf-8')
fn=r'''def inspect_production_geography():
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('production-geography','flat-art','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.production_geography);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    report=read(src/'READBACK.json');assert digest(src/'native_inventory.npz')==report['inventory_sha256']
    with np.load(src/'native_inventory.npz') as d:data={k:d[k] for k in d.files}
    oy,ox=map(int,data['origin_yx']);h,w=data['height_m'].shape;geom=G.sheet_geom('lp')
    Image.MAX_IMAGE_PIXELS=100_000_000
    with Image.open(a.flat_art) as f:
        assert f.size==(8192,7572);art=np.asarray(f.convert('RGB').crop((ox,oy,ox+w,oy+h))).copy()
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    page=Image.new('RGB',(2400,1910),'white');draw=ImageDraw.Draw(page)
    draw.text((25,15),'Production receiving geography | unchanged author art and saved terrain | scope diagnostic',font=font,fill='black')
    draw.text((25,58),'Blue: raw ocean catchment   Green: shared receiving unit   Cyan: pilot source support   Orange: recorded rift rim',font=small,fill='black')
    draw.text((25,91),'Magenta: current 25 m frame   Black line: coarse receiving route (not a prescribed fine river)',font=small,fill='black')
    child=next(r for r in report['scopes'] if r['id']=='first_shared_receiving_catchment')['bbox_yxyx']
    boxes=[('Whole receiving system (coarse discovery)',[oy,oy+h,ox,ox+w],(25,170),880,1420),
           ('Candidate shared receiving catchment',[child[0]-4,child[1]+4,child[2]-4,child[3]+4],(965,170),1385,780),
           ('Riftlands rim: protected feature, outside candidate',[3316,3368,5393,5470],(965,1120),900,580)]
    panels=[]
    for title,box,pos,mw,mh in boxes:
        y0,y1,x0,x1=box;y0=max(y0,oy);y1=min(y1,oy+h);x0=max(x0,ox);x1=min(x1,ox+w);sl=np.s_[y0-oy:y1-oy,x0-ox:x1-ox];rgb=art[sl].astype(float)
        for key,col,alpha in [('raw_ocean_catchment',[60,110,210],.17),('first_shared_receiving_catchment',[20,180,60],.32)]:
            m=data[key][sl];rgb[m]=(1-alpha)*rgb[m]+alpha*np.array(col)
        rim=data['protect'][sl]&(data['source_cls'][sl]!=0);rgb[rim]=[255,130,0]
        for key,col in [('first_shared_receiving_catchment',[10,125,25]),('pilot_native_support',[0,215,230])]:
            m=data[key][sl];border=m&~ndimage.binary_erosion(m);rgb[border]=col
        pyx=data['receiving_path_yx'];route=np.zeros((h,w),bool);route[pyx[:,0]-oy,pyx[:,1]-ox]=True;rgb[route[sl]]=[20,20,20]
        sy,sx=geom.step_at((y0+y1-1)/2,(x0+x1-1)/2);ratio=(y1-y0)*sy/((x1-x0)*sx);width=min(mw,int(mh/ratio));height=round(width*ratio);x,y=pos
        page.paste(Image.fromarray(np.uint8(rgb)).resize((width,height),Image.Resampling.NEAREST),(x,y));draw.rectangle((x,y,x+width,y+height),outline='black',width=2)
        def xy(yy,xx):return (x+(xx-x0+.5)/(x1-x0)*width,y+(yy-y0+.5)/(y1-y0)*height)
        corners=data['fine_frame_native_corners_yx'];pts=[xy(*c) for c in corners]
        patch=page.crop((x,y,x+width,y+height));pd=ImageDraw.Draw(patch);local=[(px-x,py-y) for px,py in pts];pd.line(local+[local[0]],fill=(210,20,190),width=3);page.paste(patch,(x,y))
        jy,jx=report['edge_contacts']['first_shared_native_yx']
        if y0<=jy<y1 and x0<=jx<x1:
            px,py=xy(jy,jx);draw.ellipse((px-6,py-6,px+6,py+6),fill='red');draw.text((px+10,py-10),'Shared cut',font=small,fill='black')
        draw.text((x,y-40),title,font=font,fill='black');km=200 if x==25 else 25;bar=int(km/((x1-x0)*sx)*width);draw.line((x,y+height+18,x+bar,y+height+18),fill='black',width=4);draw.text((x+bar+10,y+height+4),f'{km} km | north up',font=small,fill='black');panels.append(dict(box=[y0,y1,x0,x1],step_km=[sy,sx]))
    draw.text((965,1010),'6,100.40 km2; native closure complete. Fine banks and receiving interfaces remain unqualified.',font=small,fill='black')
    draw.text((965,1043),'The 25 m rectangular frame would contain 39.66 million cells, above the current 10M cap.',font=small,fill='black')
    draw.text((25,1750),'Rift attribution: 1,168 protected cells match the legacy rim bit (R9/R16); ocean endpoint adds one.',font=small,fill='black')
    draw.text((25,1785),'No edits proposed to the rift, pilot, carving or outlet. The smaller candidate excludes the recorded protected rim.',font=small,fill='black')
    draw.text((25,1820),'Source pixels are about 2 km; this is a geographic/control map, not a 25 m morphology comparison or terrain approval.',font=small,fill='black')
    draw.text((25,1855),'Candidate boundaries follow the saved coarse graph and still require fine landform, authored-feature and bank qualification.',font=small,fill='black')
    target=out/'comparison.png';page.save(target)
    (out/'READBACK.json').write_text(json.dumps(dict(status='UNCHANGED_AUTHOR_ART_GEOGRAPHIC_DIAGNOSTIC',plate_sha256=digest(target),inventory_sha256=report['inventory_sha256'],flat_art_sha256=digest(a.flat_art),panels=panels,layouts=1,terrain_attempts=0),indent=2),encoding='utf-8')

if '--production-geography' in sys.argv:
    inspect_production_geography()
    raise SystemExit(0)

'''
pos=old.index('def inspect_receiving_coverage():');new=old[:pos]+fn+old[pos:];target=p/'_scratch/earth_source_inspection_20261031_v43.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
