"""REUSE CHECK: inspector22 saved-field/repetition readback, renderer2,
source-fidelity panels. One matched overview layout; inherited entry points
unchanged. Diagnostic only until actual joins/drainage/novelty are qualified.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'_scratch/earth_source_inspection_20261031_v22.py').read_text(encoding='utf-8')
tree=ast.parse(s);n=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='inspect_target_context');lines=s.splitlines(keepends=True);old=''.join(lines[n.lineno-1:n.end_lineno])
prefix=old[:old.index('    font=')].replace('def inspect_target_context','def inspect_distinct_context')
pairs=old[old.index('    pairs=[]'):old.index("    page=Image.new('RGB',(2200,4050)")]
render=r'''
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    page=Image.new('RGB',(2320,2860),'white');draw=ImageDraw.Draw(page)
    for j,line in enumerate(['Broader-source placement qualification | actual 25-m scalar, BEFORE drainage fit',
      'Six rows: sampled Earth input (left), actual target surface (right). Cyan = complete protected core; grey = other ownership.',
      'Fixed light 315/45, vertical x2, shade [0,1]. Row means aligned; no relief scaling. Target north up.',
      'Right: complete editable domain + 1-km fixed context; lower panels show the most correlated reused-donor pairs.']):
      draw.text((20,10+30*j),line,font=font if j==0 else small,fill='black')
    with np.load(src/'comparison_samples.npz') as d:
      for i,p in enumerate(plan['placements'][:6]):
        ident=p['reference_id'];top=150+i*440;cy,cx=p['centre_yx'];lat,lon=g.latlon(cy,cx);own=d[ident+'_owner'];cm=d[ident+'_core']
        draw.text((20,top),f'{ident} | {float(lat):.3f}, {float(lon):.3f}',font=font,fill='black')
        for col,key in enumerate(('source','terrain')):
          arr=d[ident+'_'+key];rgb=RD.render(arr-arr[cm].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~own]=[180,180,180]
          rgb[cm&~__import__('scipy').ndimage.binary_erosion(cm)]=[0,210,220]
          page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(20+410*col,top+32))
        draw.line((20,top+410,81,top+410),fill='black',width=3);draw.text((90,top+398),'1 km; each panel about 5.875 km across',font=small,fill='black')
    yy,xx=np.nonzero(free);y0,y1=max(0,yy.min()-40),min(h,yy.max()+41);x0,x1=max(0,xx.min()-40),min(w,xx.max()+41)
    rgb=RD.render(z[y0:y1,x0:x1],.025,exag=2.,shade_transfer=(0.,1.));pic=Image.fromarray(rgb);ratio=min(1300/pic.width,1510/pic.height);pic=pic.resize((round(pic.width*ratio),round(pic.height*ratio)),Image.Resampling.NEAREST);page.paste(pic,(920,170))
    la,lo=g.latlon(y0,x0);lb,lr=g.latlon(y1-1,x1-1)
    draw.text((920,125),f'Full target context: {la:.3f} to {lb:.3f} N, {lo:.3f} to {lr:.3f} E',font=small,fill='black')
    draw.line((920,1710,920+round(5000/25*ratio),1710),fill='black',width=4);draw.text((920,1730),'5 km; regional E-W cells 24.83-25 m. Outer terrain is held coarse context.',font=small,fill='black')
    shown=sorted(selected,key=lambda x:x['correlation'],reverse=True)[:2]
    for row,pair in enumerate(shown):
      top=1800+row*450;draw.text((920,top),f'{pair["reference_id"]}: units {pair["first"]}/{pair["second"]}, correlation {pair["correlation"]:.3f}',font=font,fill='black')
      for col,(uid,turns) in enumerate(((pair['first'],0),(pair['second'],pair['rotation']))):
        p=plan['placements'][uid-1];a0,a1,b0,b1=p['bbox_yxyx'];arr=np.rot90(increment[a0:a1,b0:b1],turns);mask=np.rot90(owner[a0:a1,b0:b1]==uid,turns)
        rgb=RD.render(arr-arr[mask].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=[180,180,180]
        page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(920+410*col,top+36))
    draw.text((920,2730),'Correlation is a diagnostic, not an acceptance threshold.',font=small,fill='black')
    draw.text((920,2760),'No final drainage, join or no-copy acceptance is claimed.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    result=dict(status='DISTINCT_CONTEXT_VISUAL_DIAGNOSIS_NOT_ADMISSION',pairs=pairs,selected=selected,shown=shown,plates=[dict(path=str(plate),sha256=sha(plate))],projection_sha256=r['payload_sha256'],context_sha256=plan['payload_sha256'],layout_count=1,terrain_attempts=0,limitations=['Inspect the whole target, not core metrics alone.','Boundary contexts remain partial; full-support source core comparisons unchanged.','No terrain/copy/joins/drainage acceptance.'])
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--distinct-context-review' in sys.argv:
    sys.argv[sys.argv.index('--distinct-context-review')]='--target-context-review'
    inspect_distinct_context()
    raise SystemExit(0)

'''
at=s.index("if '--target-context-review' in sys.argv:");t=s[:at]+prefix+pairs+render+s[at:]
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert all(b[k]==v for k,v in a.items())
(p/'_scratch/earth_source_inspection_20261031_v23.py').write_text(t,encoding='utf-8',newline='\n')
