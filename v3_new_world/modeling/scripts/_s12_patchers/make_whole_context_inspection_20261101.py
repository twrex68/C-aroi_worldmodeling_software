"""REUSE CHECK: inspector20/renderer2 six-reference matched sampling layout.
Add a source-method comparison using saved F70 fields, never a second renderer.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];parent=p/'_scratch/earth_source_inspection_20261031_v20.py'
assert hashlib.sha256(parent.read_bytes()).hexdigest()=='6750cf3224918f8ce2c448eee076310c0b6dc01a51781e91705d33c759b1c740'
s=parent.read_text(encoding='utf-8')
addition=r'''
def inspect_whole_context_review():
    import os
    ap=argparse.ArgumentParser()
    for key in ('whole-context-review','sampling','eligibility','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.whole_context_review);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');inp=read(src/'INPUT.json');samples=read(Path(a.sampling)/'READBACK.json')
    assert sha(src/'comparison_samples.npz')==r['comparison_sha256'] and sha(src/'fitted.npz')==r['payload_sha256']
    assert r['source_sha256']==samples['payload_sha256'] and r['terminal_changes']==0
    page=Image.new('RGB',(2200,4550),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18);title=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',27)
    lines=['Whole connected neighbourhoods | 25 m source-method test | NOT the Cëaroi pilot',
      'Same 6 x 6 km footprint per row. Fixed light 315/45, vertical 2x, shade [0,1]. Cyan: protected 3.6-km context core.',
      'Common source-mean colour shift; output rigidly returned to source orientation. Outer parts can show neighbouring sources.',
      'Question: does the drainage-fitted column preserve the connected valleys, ridges and variety needed for target placement?']
    for j,line in enumerate(lines):draw.text((20,10+j*32),line,font=title if j==0 else small,fill='black')
    for x,label in zip((20,550,1080,1610),('Accepted 25 m source','Joined scalar projection','After drainage fitting','Scientific imagery / locator')):draw.text((x,150),label,font=font,fill='black')
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    imagery=Path(a.eligibility).parent/'source_masks.npz';ins=read(a.eligibility);assert sha(imagery)==ins['payload_sha256']
    with np.load(src/'comparison_samples.npz') as d,np.load(src/'fitted.npz') as full,np.load(imagery) as im:
      for i,(ref,unit) in enumerate(zip(samples['references'],inp['units'])):
        ident=ref['id'];z=d[ident+'_source'];fitted=d[ident+'_fitted'];yy,xx=np.indices(z.shape)
        coords=np.stack((yy,xx),-1)@rotations[unit['quarter_turn']].T+unit['shift_yx'];projection=full['proposal'][coords[...,0],coords[...,1]]
        shift=300.-float(z.mean());top=200+i*610;lat,lon=ref['centre_latlon']
        draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | imagery-context centre {lat:.4f}, {lon:.4f}',font=font,fill='black')
        for col,arr in enumerate((z,projection,fitted)):
          finite=np.isfinite(arr);rgb=RD.render(np.where(finite,arr+shift,300.),.025,exag=2.,shade_transfer=(0.,1.));rgb[~finite]=[180,180,180]
          pic=Image.fromarray(rgb).resize((480,480),Image.Resampling.NEAREST);pd=ImageDraw.Draw(pic);pd.rectangle((96,96,383,383),outline='#00d5df',width=2)
          page.paste(pic,(20+530*col,top+36));draw.line((20+530*col,top+538,100+530*col,top+538),fill='black',width=3);draw.text((112+530*col,top+526),'1 km | 6 km across',font=small,fill='black')
        pic=Image.fromarray(im[ident+'_imagery_rgb']).resize((360,360),Image.Resampling.LANCZOS);pd=ImageDraw.Draw(pic);e0,n0,e1,n1=ref['box_m']
        pd.rectangle(((e0+9000)/50,(9000-n1)/50,(e1+9000)/50,(9000-n0)/50),outline='#ff00cc',width=3);page.paste(pic,(1610,top+36))
        notes=['Magenta: source selection, 6 km across.','Cyan: all core samples retained in placement.','Context is not a complete source catchment.','Target boundaries and no-copy checks pending.']
        for j,line in enumerate(notes):draw.text((1610,top+410+25*j),line,font=small,fill='black')
        legend=RD.hypso_tint(np.tile(np.linspace(150,450,260),(18,1))).astype('uint8');page.paste(Image.fromarray(legend),(1610,top+550));draw.text((1610,top+573),'-150 m       source mean       +150 m',font=small,fill='black')
      z=full['fitted'];v=full['valid'];rgb=RD.render(np.where(v,z,100.),.025,exag=2.,shade_transfer=(0.,1.));rgb[~v]=[180,180,180]
      page.paste(Image.fromarray(rgb).resize((780,540),Image.Resampling.NEAREST),(20,3930))
      notes=['Complete joined source-method landscape: 15.6 x 10.8 km.',
        'Six rigidly placed inputs, joined by the existing scalar/constraint solver.',
        'No source compression, expansion, noise or relief gain.',
        'All 124,416 protected core cells retain their source ownership.',
        'Raw D8 checks: zero terminal changes in this open-boundary test.',
        'A single receiving point is fixed; real Cëaroi fixed interfaces are not tested here.',
        'The rectangular arrangement is a method fixture, not target geography.',
        'Rigid constituents still resemble sources; final no-copy/repetition tests remain.',
        'Numerical diagnostics do not establish visual or final terrain acceptance.']
      for j,line in enumerate(notes):draw.text((840,3940+35*j),line,font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    with (out/'READBACK.json').open('x') as f:json.dump(dict(status='WHOLE_CONTEXT_METHOD_PENDING_VISUAL_REVIEW',plate_sha256=sha(plate),source_receipt_sha256=sha(src/'READBACK.json'),inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,terrain_attempts=0),f,indent=2);f.flush();os.fsync(f.fileno())

if '--whole-context-review' in sys.argv:
    inspect_whole_context_review()
    raise SystemExit(0)

'''
at=s.index("if '--fine-sampling-review' in sys.argv:");new=s[:at]+addition+s[at:]
funcs=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(new);assert all(after[k]==v for k,v in before.items())
(p/'_scratch/earth_source_inspection_20261031_v21.py').write_text(new,encoding='utf-8',newline='\n')
