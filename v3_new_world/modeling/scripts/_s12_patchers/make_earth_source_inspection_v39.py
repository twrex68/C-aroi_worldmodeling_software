"""Extend inspector38's matched actual-pilot windows for saved physical steps.
No terrain resampling/shaping, local contrast normalization or acceptance claim.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v38.py').read_text(encoding='utf-8')
fn='''def inspect_physical_step():
    import os
    from scipy import ndimage
    ap=argparse.ArgumentParser();ap.add_argument('--physical-step',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    src=Path(a.physical_step);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');ev=src.parent;root=ev.parents[3]
    candidate=root/'v3_new_world/modeling/intermediates/rf1/hp25_20261103_r2/step_001.npz'
    assert sha(candidate)==r['surface_sha256']
    with np.load(candidate) as d:z=d['height_m'];analysis=d['analysis']
    with np.load(src/'routing.npz') as d:pits=d['analysis_pits']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2500,3010),'white');draw=ImageDraw.Draw(page)
    lines=['25 m physical first step | retained detail; DRAINAGE FAILED — no continuation',
      'Earth GIS seed / accepted prepared terrain / saved physical step. Six actual-pilot windows, identical rendering.',
      'Each crop 5.875 km; light 315/45, vertical x2, shade [0,1]. Means aligned; relief never rescaled.',
      'Grey = other source owners. Blue = approved pilot. Magenta dots = newly closed pits (markers enlarged for visibility).']
    for i,line in enumerate(lines):draw.text((20,12+31*i),line,font=font if i==0 else small,fill='black')
    with np.load(src/'comparison_samples.npz') as samples:
      for i,q in enumerate(r['comparisons']):
        ref=q['id'];top=160+i*450;mask=samples[ref+'_owner'];inside=mask&samples[ref+'_analysis'];draw.text((20,top),ref,font=font,fill='black')
        for col,key in enumerate(('source','before','after')):
          arr=samples[ref+'_'+key];rgb=RD.render(arr-arr[inside].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=[180,180,180]
          outline=samples[ref+'_analysis']&~ndimage.binary_erosion(samples[ref+'_analysis']);rgb[outline&mask]=[20,100,255]
          page.paste(Image.fromarray(rgb).resize((330,330),Image.Resampling.NEAREST),(20+355*col,top+62))
          draw.text((20+355*col,top+32),('Earth GIS','Accepted preparation','After physical step')[col],font=small,fill='black')
        band=next(b for b in q['bands'] if b['band_km']==[.3,.6]);draw.line((20,top+412,76,top+412),fill='black',width=3);draw.text((90,top+402),f'1 km | 300-600 m variation retained: {100*band["after_to_before"]:.2f}% of preparation (not a realism score)',font=small,fill='black')
    ys,xs=np.nonzero(analysis);y0,y1,x0,x1=int(ys.min()-60),int(ys.max()+61),int(xs.min()-60),int(xs.max()+61);sl=np.s_[y0:y1,x0:x1]
    rgb=RD.render(z[sl],.025,exag=2.,shade_transfer=(0.,1.));border=analysis[sl]&~ndimage.binary_erosion(analysis[sl]);rgb[ndimage.binary_dilation(border,iterations=2)]=[20,100,255];rgb[ndimage.binary_dilation(pits[sl],iterations=2)]=[220,20,155]
    scale=min(1320/rgb.shape[1],950/rgb.shape[0]);im=Image.fromarray(rgb).resize((round(rgb.shape[1]*scale),round(rgb.shape[0]*scale)),Image.Resampling.NEAREST);page.paste(im,(1140,215));draw.text((1140,165),'Whole 200.01 km2 pilot | all 302 internal pits marked',font=font,fill='black')
    draw.line((1140,1190,1140+int(5000/25*scale),1190),fill='black',width=4);draw.text((1140,1205),'5 km | north up | approx 40.0 N, 83.7 E',font=small,fill='black')
    # Strongest actual in-pilot fill requirement: matched before/after local crop.
    with np.load(src/'routing.npz') as d:lift=d['conditioning_lift_m']
    p=int(np.argmax(np.where(analysis,lift,-1)));py,px=divmod(p,z.shape[1]);sl=np.s_[py-30:py+31,px-30:px+31]
    with np.load(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz') as d:before=d['height_m']
    draw.text((1140,1300),f'Largest internal blockage: {lift[py,px]:.3f} m | 1.525 km crops',font=font,fill='black')
    for j,arr in enumerate((before[sl],z[sl])):
      rgb=RD.render(arr,.025,exag=2.,shade_transfer=(0.,1.));pic=Image.fromarray(rgb).resize((550,550),Image.Resampling.NEAREST);page.paste(pic,(1140+650*j,1370));draw.text((1140+650*j,1338),('Accepted preparation','Saved physical step')[j],font=small,fill='black');cx=1140+650*j+275;cy=1645;draw.ellipse((cx-6,cy-6,cx+6,cy+6),outline='#dd149b',width=3)
    notes=['Hydrology: 302 actual pits inside the pilot; 627 cells need >1 mm routing fill.',
      'Largest routing-only lift: 0.314 m. No fill has been applied to the saved terrain.',
      'All strict actual-bed routes are blocked before the retained receiving endpoint.',
      'The conditioned graph routes correctly, but that does NOT make the displayed bed drain.',
      'Changes inside pilot: -0.801 to +0.944 m. Protected ring and outlet are exact.',
      'All heights finite; no land-floor violation. Whole-frame volume loss: 0.00826 m km2.',
      'Next: qualify drainage closure on this saved checkpoint; do not restart the seed.',
      'This is a failed hydrology qualification, not a request to accept blocked drainage.',
      'Detail question: does the third column retain the source branching and variety?']
    for i,line in enumerate(notes):draw.text((1140,2030+64*i),line,font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    report=dict(status='PHYSICAL_DETAIL_REVIEW_HYDROLOGY_RED',surface_sha256=r['surface_sha256'],layout_count=1,plates=[dict(path=str(plate),sha256=sha(plate))],pit_markers=int(pits.sum()),comparisons=r['comparisons'],terrain_accepted=False)
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--physical-step' in sys.argv:
    inspect_physical_step();raise SystemExit(0)

'''
pos=old.index('def inspect_fine_grade(');new=old[:pos]+fn+old[pos:];target=p/'_scratch/earth_source_inspection_20261031_v39.py';assert not target.exists();target.write_text(new,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items());print(target)
