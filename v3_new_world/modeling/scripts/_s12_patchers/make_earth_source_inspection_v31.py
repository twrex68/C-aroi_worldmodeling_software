"""Extend the existing comparison inspector with a holistic seed view.
REUSE CHECK: inspector30/RD2 same physical hillshade and six-source panels;
no new renderer, no terrain mutation. Explicit numerical-boundary annotation.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]/'_scratch'
s=(p/'earth_source_inspection_20261031_v30.py').read_text(encoding='utf-8')
addition=r'''
def inspect_holistic_seed():
    import os
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser();ap.add_argument('--holistic-seed',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();src=Path(a.holistic_seed);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
      h=hashlib.sha256()
      with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
      return h.hexdigest()
    r=read(src/'READBACK.json');ctx=read(src/'CONTEXT.json')
    for name,key in [('seed.npz','seed_sha256'),('support.npz','support_sha256'),('source_context.npz','context_sha256'),('comparison_samples.npz','comparison_sha256')]:
      assert sha(src/name)==r[key]
    with np.load(src/'seed.npz') as d:z=d['seed_m'];analysis=d['analysis'];mutable=d['mutable']
    with np.load(src/'source_context.npz') as d:owner=d['context_owner'];core=d['core_owner']
    g=G.sheet_geom('lp',frame=r['frame']);h,w=z.shape
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2400,3000),'white');draw=ImageDraw.Draw(page)
    for i,line in enumerate([
      'Connected-landscape GIS seed at 25 m | BEFORE carving; no drainage or final-terrain acceptance',
      'Left: six sampled Earth inputs beside their placed terrain. Cyan squares are comparison windows, NOT held cores.',
      'Same 5.875-km extent per row, fixed light 315/45, vertical x2, shade [0,1]; row means aligned without relief scaling.',
      'Right: whole context. Blue = 376.75-km2 analysis outline; red = numerical boundary. All interior terrain may evolve.'
    ]):draw.text((20,10+i*32),line,font=font if i==0 else small,fill='black')
    with np.load(src/'comparison_samples.npz') as d:
      for i,p0 in enumerate(ctx['placements'][:6]):
        ident=p0['reference_id'];top=165+i*450;cy,cx=p0['centre_yx'];lat,lon=g.latlon(cy,cx)
        draw.text((20,top),f'{ident} | {float(lat):.3f} N, {float(lon):.3f} E',font=font,fill='black')
        own=d[ident+'_owner'];cm=d[ident+'_core'];outline=cm&~ndimage.binary_erosion(cm)
        for col,key in enumerate(('source','terrain')):
          arr=d[ident+'_'+key];rgb=RD.render(arr-arr[cm].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.))
          rgb[~own]=[180,180,180];rgb[outline]=[0,210,220]
          page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(20+420*col,top+38))
        draw.line((20,top+412,81,top+412),fill='black',width=3)
        row=next(x for x in r['comparisons'] if x['id']==ident);band=next(x for x in row['bands'] if x['band_km']==[.3,.6])
        text=f'1 km | 300-600 m variation: {band["terrain_std_ratio"]:.3f} x input' if 'terrain_std_ratio' in band else '1 km | band unsupported'
        draw.text((90,top+402),text,font=small,fill='black')
    rgb=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.))
    outline=analysis&~ndimage.binary_erosion(analysis);rgb[ndimage.binary_dilation(outline,iterations=2)]=[20,100,255]
    rgb[~mutable]=[230,30,40]
    pic=Image.fromarray(rgb);ratio=min(1400/w,1500/h);pic=pic.resize((round(w*ratio),round(h*ratio)),Image.Resampling.NEAREST)
    page.paste(pic,(940,190));la,lo=g.latlon(0,0);lb,lr=g.latlon(h-1,w-1)
    draw.text((940,150),f'{float(la):.3f} to {float(lb):.3f} N | {float(lo):.3f} to {float(lr):.3f} E',font=small,fill='black')
    draw.line((940,1740,940+round(5000/25*ratio),1740),fill='black',width=4)
    draw.text((940,1760),'5 km | 7,581,136 retained cells; numerical outer ring is 50 m wide.',font=small,fill='black')
    # Inspect a contact inside the analysis instead of hiding joins behind cores.
    contact=np.zeros(z.shape,bool);contact[:,:-1]|=(owner[:,:-1]!=owner[:,1:]);contact[:-1]|=(owner[:-1]!=owner[1:])
    eligible=contact&analysis;eligible[:121]=False;eligible[-121:]=False;eligible[:,:121]=False;eligible[:,-121:]=False
    slope=np.hypot(*np.gradient(z));slope[~eligible]=-1
    cy,cx=np.unravel_index(np.argmax(slope),z.shape);sl=np.s_[cy-120:cy+120,cx-120:cx+120]
    local=RD.render(z[sl],.025,exag=2.,shade_transfer=(0.,1.))
    draw.text((940,1830),'Strongest sampled source-contact slope inside analysis | 6 km crop',font=font,fill='black')
    page.paste(Image.fromarray(local).resize((680,680),Image.Resampling.NEAREST),(940,1875))
    draw.line((940,2580,1053,2580),fill='black',width=4);draw.text((1070,2568),'1 km; same rendering',font=small,fill='black')
    # Local latitude/longitude locator, with no terrain data relabeled as canon.
    draw.rectangle((1710,1890,2320,2260),outline='black',width=2)
    for lat in np.linspace(float(lb),float(la),5):
      py=2240-int((lat-float(lb))/(float(la)-float(lb))*320)
      draw.line((1760,py,2300,py),fill='#dddddd');draw.text((1715,py-12),f'{lat:.1f}',font=small,fill='black')
    for lon in np.linspace(float(lo),float(lr),5):
      px=1760+int((lon-float(lo))/(float(lr)-float(lo))*540)
      draw.line((px,1910,px,2240),fill='#dddddd');draw.text((px-25,2265),f'{lon:.1f}',font=small,fill='black')
    ay,ax=np.nonzero(outline);step=max(1,len(ay)//1500)
    for yy,xx in zip(ay[::step],ax[::step]):
      px=1760+int(xx/max(1,w-1)*540);py=1910+int(yy/max(1,h-1)*330);draw.ellipse((px-1,py-1,px+1,py+1),fill=(20,100,255))
    draw.text((1710,2330),'Locator: LP analysis inside context',font=small,fill='black')
    notices=['No authored-feature controls intersect this frame.',
      'Old generated demo cores are not height locks.',
      'Native upstream context checked; fine process',
      'routing and final novelty are still unproven.',
      'Six approved GIS footprints reused; repeated',
      'source patterns must be checked after carving.']
    for i,line in enumerate(notices):draw.text((1710,2370+31*i),line,font=small,fill='black')
    draw.text((940,2740),'Question: does this initial landscape retain the connected landforms',font=font,fill='black')
    draw.text((940,2780),'and variety needed to proceed to the bounded carving step?',font=font,fill='black')
    draw.text((940,2850),'A matching band statistic alone does not establish realism.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    result=dict(status='HOLISTIC_SEED_VISUAL_REVIEW_NOT_TERRAIN_ACCEPTANCE',layout_count=1,terrain_attempts=0,
      plates=[dict(path=str(plate),sha256=sha(plate))],seed_sha256=r['seed_sha256'],contact_crop_centre_yx=[int(cy),int(cx)],
      visible_reference_count=6,full_context_rendered_cells=h*w,analysis_pixels=int(analysis.sum()))
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--holistic-seed' in sys.argv:
    inspect_holistic_seed();raise SystemExit(0)

'''
anchor='def inspect_support_constraints():'
assert s.count(anchor)==1;t=s.replace(anchor,addition+anchor)
ast.parse(t)
before={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
(p/'earth_source_inspection_20261031_v31.py').write_text(t,encoding='utf-8',newline='\n')
print('Existing inspector extended for holistic seed; inherited functions exact')
