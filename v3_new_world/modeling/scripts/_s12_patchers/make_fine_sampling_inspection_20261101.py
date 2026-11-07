"""Extend the existing source inspector for retained native 25-m sampling.
REUSE CHECK: inspector v19 sampling/imagery layout; renderer v2 fixed transfer;
native GIS sampling receipt. Existing inspector functions remain AST-identical.
This adds a review entry point, not a renderer, source bank or terrain system.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];parent=p/'_scratch/earth_source_inspection_20261031_v19.py';raw=parent.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b661b836602d101af51fcb9b3cb27aca719032a2071cb1fe8e38482745eb5a04'
s=raw.decode('utf-8').replace('\r\n','\n');addition=r'''
def inspect_fine_sampling_review():
    import os
    ap=argparse.ArgumentParser()
    for key in ('fine-sampling-review','eligibility','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();source=Path(a.fine_sampling_review);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=read(source/'READBACK.json');assert sha(source/'sampled_sources.npz')==receipt['payload_sha256']
    ins=read(a.eligibility);context=Path(a.eligibility).parent/'source_masks.npz';assert sha(context)==ins['payload_sha256']
    assert sha(a.eligibility)==receipt['eligibility_sha256'] and len(receipt['references'])==6
    page=Image.new('RGB',(2200,3890),'white');draw=ImageDraw.Draw(page)
    title=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',27);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    lines=['25 m source sampling | six accepted GIS selections | NEW SAMPLING FIELD REVIEW',
      'Same complete 6 x 6 km footprints in the three terrain columns; north up. Light 315/45, vertical exaggeration 2x, fixed shade [0,1].',
      'Colour: relative elevation, shared mean shift per row; no relief gain or contrast normalization. Imagery is an 18-km locator.',
      'Question: does the middle column retain the source detail and landform variety needed before placement?']
    for j,line in enumerate(lines):draw.text((20,10+32*j),line,font=title if j==0 else small,fill='black')
    for x,label in zip((20,550,1080,1610),('Native GIS sampled at 12.5 m','Retained native-GIS 25 m','Same footprint averaged to 75 m','Scientific imagery / source locator')):draw.text((x,150),label,font=font if x!=1610 else small,fill='black')
    legend=RD.hypso_tint(np.tile(np.linspace(150,450,260),(18,1))).astype('uint8')
    with np.load(source/'sampled_sources.npz') as d,np.load(context) as images:
      for i,ref in enumerate(receipt['references']):
        ident=ref['id'];top=200+i*610;lat,lon=ref['centre_latlon'];shift=300.-float(d[ident+'_12p5m'].mean())
        draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | imagery-context centre {lat:.4f}, {lon:.4f}',font=font,fill='black')
        for col,(suffix,step,shape) in enumerate((('12p5m',.0125,480),('25m',.025,240),('75m',.075,80))):
          z=d[ident+'_'+suffix];assert z.shape==(shape,shape) and np.isfinite(z).all()
          rgb=RD.render(z+shift,step,exag=2.,shade_transfer=(0.,1.))
          page.paste(Image.fromarray(rgb).resize((480,480),Image.Resampling.NEAREST),(20+530*col,top+36))
          draw.line((20+530*col,top+538,100+530*col,top+538),fill='black',width=3)
          draw.text((112+530*col,top+526),'1 km | 6 km across',font=small,fill='black')
        pic=Image.fromarray(images[ident+'_imagery_rgb']).resize((360,360),Image.Resampling.LANCZOS);pd=ImageDraw.Draw(pic)
        e0,n0,e1,n1=ref['box_m'];pd.rectangle(((e0+9000)/50,(9000-n1)/50,(e1+9000)/50,(9000-n0)/50),outline='#ff00cc',width=3)
        page.paste(pic,(1610,top+36));draw.text((1985,top+45),'N',font=title,fill='black')
        notes=['Magenta: the same 6-km selection.','Locator spans 18 km; terrain panels 6 km.','Source sampling only; no adaptation.','Placement, joins and drainage still pending.','Minor source human works remain.']
        for j,line in enumerate(notes):draw.text((1610,top+410+j*25),line,font=small,fill='black')
        page.paste(Image.fromarray(legend),(1610,top+550));draw.text((1610,top+573),'-150 m       row mean       +150 m',font=small,fill='black')
    draw.text((20,3855),'No terrain acceptance is implied. The original references, accepted carving/outlet and source history remain preserved.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    result=dict(status='NATIVE_FINE_SAMPLING_PENDING_VISUAL_REVIEW',plate_sha256=sha(plate),source_receipt_sha256=sha(source/'READBACK.json'),source_payload_sha256=receipt['payload_sha256'],inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,terrain_attempts=0,comparison_footprint_km=[6,6],source_steps_m=[12.5,25,75],question=lines[3],limitations=['Source sampling, not target adaptation/placement or morphology acceptance.','Scientific imagery is a locator, not claimed pixel-exact temporal correspondence.','12.5m baseline is sampled native GIS, not certified native vertical accuracy.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(result),flush=True)


if '--fine-sampling-review' in sys.argv:
    inspect_fine_sampling_review()
    raise SystemExit(0)


'''
at=s.index("if '--neighbourhood-review' in sys.argv:");new=s[:at]+addition+s[at:]
funcs=lambda text:{n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
before=funcs(s);after=funcs(new);assert all(after[k]==v for k,v in before.items())
dest=p/'_scratch/earth_source_inspection_20261031_v20.py'
if dest.exists():assert dest.read_text(encoding='utf-8')==new
else:dest.write_text(new,encoding='utf-8')
