"""Add a scope-only catchment comparison to the existing inspection line.
REUSE CHECK: inspector35's support/map rendering, verified fine-catchment
audit and saved masks. No terrain acceptance image, new GIS reader or shaping.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=p/'_scratch/earth_source_inspection_20261031_v35.py';s=old.read_text(encoding='utf-8')
new='''

def inspect_fine_catchment_scope():
    import os
    from scipy import ndimage
    ap=argparse.ArgumentParser();ap.add_argument('--fine-catchment-scope',required=True);ap.add_argument('--seed',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();src=Path(a.fine_catchment_scope);seed=Path(a.seed);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');assert sha(src/'support.npz')==r['payload_sha256'];ctx=read(seed/'CONTEXT.json')
    with np.load(src/'support.npz') as d:old=d['old_analysis'];up=d['old_upstream'];masks=[old,d['candidate_1'],d['candidate_2']]
    with np.load(seed/'source_context.npz') as d:owner=d['context_owner']
    h,w=old.shape;page=Image.new('RGB',(2400,1690),'white');draw=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',33)
    lines=['Pilot catchment decision | scope only, NOT terrain or morphology acceptance',
      'The old coarse-derived test footprint is retained. Its revised terrain receives outside flow through 115 cells.',
      'Two actual fine catchments fit inside the EXISTING 25 m frame. No mask or new terrain is adopted by this audit.']
    for i,line in enumerate(lines):draw.text((25,15+i*43),line,font=title if i==0 else small,fill='black')
    labels=['Original test footprint','Comparable-size fine catchment','Proposed smaller fine catchment'];areas=[r['old_area_km2']]+[row['area_km2'] for row in r['options'][:2]]
    colours=[(35,105,215),(230,145,35),(30,150,100)];scale=min(700/w,790/h);records=[]
    edge=np.zeros(old.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;incoming=edge&up
    for i,mask in enumerate(masks):
      x=25+790*i;draw.text((x,165),labels[i],font=font,fill='black');draw.text((x,202),f'{areas[i]:.2f} km2 | all maps use the same frame',font=small,fill='black')
      rgb=np.full((h,w,3),248,np.uint8);outline=old&~ndimage.binary_erosion(old);rgb[ndimage.binary_dilation(outline,iterations=3)]=[35,105,215];rgb[mask]=colours[i]
      rgb[ndimage.binary_dilation(incoming,iterations=7)]=[190,20,80]
      pic=Image.fromarray(rgb).resize((round(w*scale),round(h*scale)),Image.Resampling.NEAREST);page.paste(pic,(x,250));draw.rectangle((x,250,x+pic.width,250+pic.height),outline='black',width=2)
      if i:
       cy,cx=r['options'][i-1]['cut_yx'];px=x+cx*scale;py=250+cy*scale;draw.ellipse((px-7,py-7,px+7,py+7),fill='black',outline='white',width=2)
      draw.line((x,1075,x+round(10000/25*scale),1075),fill='black',width=4);draw.text((x+round(10000/25*scale)+15,1060),'10 km (nominal)',font=small,fill='black')
      draw.text((x,1120),'Blue outline: original test | black dot: tributary cut',font=small,fill='black')
    draw.text((25,1170),'Magenta edge: where the revised old test depends on external inflow. The alternative catchments have no such dependency.',font=small,fill='black')
    selected=masks[2];rows=[]
    for ref in [p['reference_id'] for p in ctx['placements'][:6]]:
      units=[p['unit_id'] for p in ctx['placements'] if p['reference_id']==ref];count=int(np.sum(selected&np.isin(owner,units)));rows.append(dict(id=ref,cells=count));assert count>0
    draw.text((25,1230),'Proposed 200.01 km2 catchment: all six accepted GIS references are represented',font=font,fill='black')
    for i,row in enumerate(rows):draw.text((25+(i%3)*790,1280+(i//3)*40),f'{row["id"]}: {row["cells"]:,} cells',font=small,fill='black')
    notes=['Recommendation: approve this actual complete fine catchment for the bounded physical test; keep the original footprint as diagnostic evidence.',
      'Its 321,088 cells include 177,117 from the old mask. All positive flow branches reach the retained outlet; external dependency is zero.',
      '25 m spacing, frame, reference banks, carving/outlet, compute, memory, CPU, disk, layout and terrain-attempt limits stay unchanged.',
      'Receiving-profile and bank-shape qualification remains required: this scope change does NOT approve the present terrain or bypass red gates.',
      'Alternative: retain the old test area and prepare a separate expanded-upstream-context or explicit-inflow plan; no larger run is approved.']
    for i,line in enumerate(notes):draw.text((25,1390+43*i),line,font=small,fill='black')
    plate=out/'scope_comparison.png';page.save(plate)
    result=dict(status='FINE_CATCHMENT_SCOPE_DECISION_ONLY',layout_count=1,source_surface_sha256=r['surface_sha256'],support_sha256=r['payload_sha256'],recommended_option=2,reference_coverage=rows,plates=[dict(path=str(plate),sha256=sha(plate))],terrain_accepted=False)
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--fine-catchment-scope' in sys.argv:
    inspect_fine_catchment_scope();raise SystemExit(0)

'''
marker='def inspect_valley_sections():';assert marker in s;s=s.replace(marker,new+marker,1)
target=p/'_scratch/earth_source_inspection_20261031_v36.py';assert not target.exists();target.write_text(s,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(old.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
assert all(b[k]==v for k,v in a.items());print(target)
