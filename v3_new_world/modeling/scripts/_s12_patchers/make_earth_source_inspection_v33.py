"""Extend inspector32 with six actual GIS valley-course/profile extractions.
REUSE CHECK: existing inspector/RD2, exact source-extent r2 registered imagery,
and saved profile-scale measurements. No new source, sampling or terrain field.
Preserve inherited entries; rendered extracted profiles need author review.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch'
s=(p/'earth_source_inspection_20261031_v32.py').read_text(encoding='utf-8')
addition='''
def inspect_valley_profiles():
    import os,math
    from scipy import ndimage
    ap=argparse.ArgumentParser();ap.add_argument('--valley-profiles',required=True);ap.add_argument('--source-bank',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();src=Path(a.source_bank);profiles=Path(a.valley_profiles);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    sr=read(src/'READBACK.json');pr=read(profiles/'READBACK.json')
    assert digest(src/'source_context.npz')==sr['payload_sha256']==pr['source_sha256']
    assert digest(profiles/'profiles.npz')==pr['payload_sha256']
    assert len(sr['references'])==len(pr['references'])==6
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    page=Image.new('RGB',(2400,3860),'white');draw=ImageDraw.Draw(page)
    for i,line in enumerate([
      'Earth valley courses for receiving-profile repair | source extraction review, NOT new Cearoi terrain',
      'Six accepted GIS footprints; retained 25 m heights. Left: shaded GIS. Middle: registered scientific imagery.',
      'Magenta = traced course; green/blue dots = upstream/downstream crop cuts. Cyan = approved footprint.',
      'Right: ORIGINAL heights (black), above the downstream sample; orange = routing-only conditioning.',
      'All maps: 12 x 12 km, north up, 25 m per image pixel; outside approved footprint faded.',
      'Profiles use shared distance/height scales. These are censored courses, not complete surveyed watersheds.'
    ]):draw.text((25,12+36*i),line,font=font if i==0 else small,fill='black')
    # Locator stays in its own header gutter, never over an image or profile.
    lx,ly,lw,lh=1920,70,450,180
    draw.rectangle((lx,ly,lx+lw,ly+lh),outline='#999999',width=2)
    for lon in (-120,-60,0,60,120):
      px=lx+(lon+180)/360*lw;draw.line((px,ly,px,ly+lh),fill='#dddddd')
    for lat in (-60,0,60):
      py=ly+(90-lat)/180*lh;draw.line((lx,py,lx+lw,py),fill='#dddddd')
    with np.load(profiles/'profiles.npz') as paths,np.load(src/'source_context.npz') as data:
      offsets=[paths[r['id']+'_path'][:,3]-paths[r['id']+'_path'][-1,3] for r in sr['references']]
      ymin=math.floor(min(float(v.min()) for v in offsets)/10)*10;ymax=math.ceil(max(float(v.max()) for v in offsets)/10)*10
      ymax=max(ymax,ymin+10);records=[];coverage=0
      for i,row in enumerate(sr['references']):
        key=row['id'];top=290+i*560;geo=row['geometry'];lat,lon=geo['centre_latlon'];path=paths[key+'_path'];summary=next(r for r in pr['references'] if r['id']==key)
        px=lx+(lon+180)/360*lw;py=ly+(90-lat)/180*lh;draw.ellipse((px-4,py-4,px+4,py+4),fill='magenta');draw.text((px+5,py-11),str(i+1),font=small,fill='black')
        z=data[key+'_height_m'];mask=data[key+'_proposed'];yy,xx=np.nonzero(mask)
        y0=int(np.clip(round((yy.min()+yy.max()+1)/2)-240,0,z.shape[0]-480));x0=int(np.clip(round((xx.min()+xx.max()+1)/2)-240,0,z.shape[1]-480));sl=np.s_[y0:y0+480,x0:x0+480]
        assert mask[path[:,0].astype(int),path[:,1].astype(int)].all()
        assert np.all((path[:,0]>=y0)&(path[:,0]<y0+480)&(path[:,1]>=x0)&(path[:,1]<x0+480))
        plate=sr['plates'][i//2];assert digest(plate['path'])==plate['sha256']
        # Reuse exact registered imagery already inspected in the accepted
        # extent proposal; its painted footprint edges are retained/disclosed.
        with Image.open(plate['path']) as pic:photo=np.asarray(pic.crop((780,139+(i%2)*795,1500,859+(i%2)*795))).copy()
        rgb=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=(rgb[~mask]*.4+255*.6).astype('uint8')
        boundary=mask&~ndimage.binary_erosion(mask,iterations=2);rgb[boundary]=[0,190,220]
        draw.text((25,top),f'{i+1}. {key.replace("_"," ")} | source centre {lat:.4f}, {lon:.4f}',font=font,fill='black')
        for col,arr in enumerate((rgb,photo)):
          tile=Image.fromarray(arr[sl]);td=ImageDraw.Draw(tile);points=[(float(x-x0),float(y-y0)) for y,x in path[:,:2]]
          td.line(points,fill='white',width=3);td.line(points,fill='#df00bc',width=1)
          for point,colour in ((points[0],'#00b750'),(points[-1],'#006bff')):
            x,y=point;td.ellipse((x-5,y-5,x+5,y+5),fill=colour,outline='white',width=1)
          page.paste(tile,(25+550*col,top+38))
        draw.line((25,top+530,105,top+530),fill='black',width=3);draw.text((115,top+518),'2 km | GIS: light315/45, vertical x2, fixed shade',font=small,fill='black')
        # Explicit axes outside the raster panels; common physical scale.
        ax,ay,aw,ah=1220,top+65,1100,385
        for tick in np.arange(0,21,5):
          tx=ax+tick/20*aw;draw.line((tx,ay,tx,ay+ah),fill='#dddddd');draw.text((tx-10,ay+ah+7),str(tick),font=small,fill='black')
        for tick in np.arange(ymin,ymax+1,10):
          ty=ay+(ymax-tick)/(ymax-ymin)*ah;draw.line((ax,ty,ax+aw,ty),fill='#dddddd');draw.text((ax-65,ty-12),str(int(tick)),font=small,fill='black')
        draw.line((ax,ay,ax,ay+ah,ax+aw,ay+ah),fill='black',width=2)
        raw=path[:,3]-path[-1,3]
        for heights,colour,width in ((raw+path[:,4],'#d88500',2),(raw,'black',2)):
          points=list(zip(ax+path[:,2]/20000*aw,ay+(ymax-heights)/(ymax-ymin)*ah));draw.line(points,fill=colour,width=width)
        draw.text((ax,ay-36),'Height above downstream cut (m)',font=small,fill='black')
        draw.text((ax+320,ay+ah+38),'Distance downstream along course (km)',font=small,fill='black')
        draw.text((ax,top+518),f'{summary["length_km"]:.2f} km | {summary["drop_m"]:.1f} m fall | conditioning max {summary["routing_only_conditioning_max_m"]:.2f} m',font=small,fill='black')
        coverage+=len(path);records.append(dict(id=key,drawn_profile_samples=len(path),profile_crop_yx=[y0,x0],source_geometry=geo,imagery_source=row['imagery']['provider'] if 'provider' in row['imagery'] else row['imagery'].get('layer'),profile_summary=summary))
      draw.text((25,3670),'Question: do these marked valley courses and their measured profiles show the variety to guide the receiving repair?',font=font,fill='black')
      draw.text((25,3710),'No direct copies, source-footprint expansion, slope floor or terrain acceptance. Guadalete scarp remains excluded.',font=small,fill='black')
      draw.text((25,3745),'Imagery: existing NASA Landsat WELD / Spanish PNOA records. Cultivation, roads and small barriers require discrimination.',font=small,fill='black')
      draw.text((25,3780),'The previously rejected target profiles are not pictured as successful terrain; accepted alignment remains unchanged.',font=small,fill='black')
      plate=out/'comparison.png';page.save(plate)
      result=dict(status='VALLEY_COURSE_EXTRACTION_VISUAL_REVIEW_PENDING',layout_count=1,terrain_attempts=0,visible_reference_count=len(records),drawn_profile_samples=coverage,profile_sha256=pr['payload_sha256'],source_sha256=sr['payload_sha256'],records=records,plates=[dict(path=str(plate),sha256=digest(plate))])
      with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--valley-profiles' in sys.argv:
    inspect_valley_profiles();raise SystemExit(0)

'''
t=s.replace('def inspect_holistic_seed():',addition+'def inspect_holistic_seed():',1)
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t);assert all(after[k]==v for k,v in before.items())
(p/'earth_source_inspection_20261031_v33.py').write_text(t,encoding='utf-8',newline='\n')
print('Inspector33: six GIS valley courses and raw profiles; old entries unchanged')
