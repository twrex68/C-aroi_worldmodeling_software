"""Extend inspector34's source/imagery/course review for raw lateral sections.
REUSE CHECK: inspector34 registration and layouts, RD2 shared shade transfer;
all existing inspector functions remain AST-identical. No terrain shaping.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch';s=(p/'earth_source_inspection_20261031_v34.py').read_text(encoding='utf-8')
new='''
def inspect_valley_sections():
    import os,math
    from scipy import ndimage
    ap=argparse.ArgumentParser();ap.add_argument('--valley-sections',required=True);ap.add_argument('--source-bank',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();src=Path(a.source_bank);sections=Path(a.valley_sections);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    sr=read(src/'READBACK.json');rr=read(sections/'READBACK.json')
    assert digest(src/'source_context.npz')==rr['source_sha256'] and digest(sections/'sections.npz')==rr['payload_sha256']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21)
    page=Image.new('RGB',(2400,3860),'white');draw=ImageDraw.Draw(page);colors=['#d96b00','#0072b2','#b12c91']
    for i,line in enumerate([
      'Earth valley banks and cross-sections | Guidance review; NOT new Cearoi terrain',
      'Six accepted GIS sources and valley courses. Three separated 2-km cross-sections per source.',
      'Left: shaded GIS. Middle: registered scientific imagery. Colored lines identify the same measured sections.',
      'Right: unchanged GIS heights relative to each course centre; all profiles share distance and height scales.',
      'Maps: 12 x 12 km, north up, native 25 m samples. Outside approved footprints faded; Guadalete scarp excluded.',
      'These varied banks guide adaptation; they are not templates to copy, a universal V-shape or imposed widths.'
    ]):draw.text((25,12+35*i),line,font=font if i==0 else small,fill='black')
    with np.load(sections/'sections.npz') as data,np.load(src/'source_context.npz') as bank:
      profiles=[data[r['id']+'_height_m']-data[r['id']+'_height_m'][:,[len(data[r['id']+'_offset_m'])//2]] for r in sr['references']]
      ymin=math.floor(min(float(v.min()) for v in profiles)/10)*10;ymax=math.ceil(max(float(v.max()) for v in profiles)/10)*10;ymax=max(ymax,ymin+10);records=[]
      for i,row in enumerate(sr['references']):
        key=row['id'];top=285+i*560;z=bank[key+'_height_m'];mask=bank[key+'_proposed'];yy,xx=np.nonzero(mask)
        y0=int(np.clip(round((yy.min()+yy.max()+1)/2)-240,0,z.shape[0]-480));x0=int(np.clip(round((xx.min()+xx.max()+1)/2)-240,0,z.shape[1]-480));sl=np.s_[y0:y0+480,x0:x0+480]
        points=data[key+'_section_yx'];offsets=data[key+'_offset_m'];dist=data[key+'_course_distance_m'];values=profiles[i]
        assert np.all((points[:,:,0]>=y0)&(points[:,:,0]<y0+480)&(points[:,:,1]>=x0)&(points[:,:,1]<x0+480))
        plate=sr['plates'][i//2];assert digest(plate['path'])==plate['sha256']
        with Image.open(plate['path']) as pic:photo=np.asarray(pic.crop((780,139+(i%2)*795,1500,859+(i%2)*795))).copy()
        rgb=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=(rgb[~mask]*.4+255*.6).astype('uint8')
        outline=mask&~ndimage.binary_erosion(mask,iterations=2);rgb[outline]=[0,190,220]
        lat,lon=row['geometry']['centre_latlon'];draw.text((25,top),f'{i+1}. {key.replace("_"," ")} | {lat:.4f}, {lon:.4f}',font=font,fill='black')
        for col,arr in enumerate((rgb,photo)):
          tile=Image.fromarray(arr[sl]);td=ImageDraw.Draw(tile)
          for j,section in enumerate(points):
            line=[(float(x-x0),float(y-y0)) for y,x in section];td.line(line,fill='white',width=4);td.line(line,fill=colors[j],width=2)
            x,y=line[len(line)//2];td.ellipse((x-4,y-4,x+4,y+4),fill=colors[j],outline='white')
          page.paste(tile,(25+550*col,top+38))
        draw.line((25,top+530,105,top+530),fill='black',width=3);draw.text((115,top+518),'2 km | light315/45, vertical x2, fixed shade',font=small,fill='black')
        ax,ay,aw,ah=1220,top+65,1100,385
        for tick in (-1000,-500,0,500,1000):
          px=ax+(tick+1000)/2000*aw;draw.line((px,ay,px,ay+ah),fill='#dddddd');draw.text((px-25,ay+ah+8),str(tick),font=small,fill='black')
        for tick in np.arange(ymin,ymax+1,10):
          py=ay+(ymax-tick)/(ymax-ymin)*ah;draw.line((ax,py,ax+aw,py),fill='#dddddd');draw.text((ax-65,py-12),str(int(tick)),font=small,fill='black')
        draw.line((ax,ay,ax,ay+ah,ax+aw,ay+ah),fill='black',width=2)
        for j,v in enumerate(values):draw.line(list(zip(ax+(offsets+1000)/2000*aw,ay+(ymax-v)/(ymax-ymin)*ah)),fill=colors[j],width=3)
        draw.text((ax,ay-36),'Height above course centre (m) | no vertical scaling',font=small,fill='black')
        draw.text((ax+270,ay+ah+40),'Distance across valley (m)',font=small,fill='black')
        for j,along in enumerate(dist):draw.text((ax+360*j,top+518),f'{j+1}: course km {along/1000:.2f}',font=small,fill=colors[j])
        records.append(dict(id=key,sections=3,samples_per_section=len(offsets),geometry=row['geometry']))
      for i,line in enumerate([
        'Review: do these bank shapes and their variation provide suitable guidance for adapting local connections?',
        'Raw sections can cross other tributaries, fields and vegetation. Interpret imagery and the existing DTM/DSM limitations.',
        'The 2-km width and 500-m tangent span define this extraction, not a mandated valley width or carving equation.',
        'Cyan = approved footprint. Magenta boxes in imagery = earlier source selections. No target terrain is changed.'
      ]):draw.text((25,3670+38*i),line,font=font if i==0 else small,fill='black')
      plate=out/'comparison.png';page.save(plate)
      result=dict(status='SOURCE_LATERAL_GUIDANCE_REVIEW_PENDING',layout_count=1,visible_reference_count=6,drawn_sections=18,records=records,source_sha256=rr['source_sha256'],sections_sha256=rr['payload_sha256'],plates=[dict(path=str(plate),sha256=digest(plate))])
      with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--valley-sections' in sys.argv:
    inspect_valley_sections();raise SystemExit(0)

'''
at=s.index('def inspect_valley_profiles():');t=s[:at]+new+s[at:]
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t);assert all(after[k]==v for k,v in before.items())
(p/'earth_source_inspection_20261031_v35.py').write_text(t,encoding='utf-8',newline='\n')
print('Inspector35 lateral-source review added; inherited functions unchanged')
