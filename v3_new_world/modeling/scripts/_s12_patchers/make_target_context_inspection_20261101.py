"""REUSE CHECK: inspector21 core/whole-field plates and existing rotation-
aligned repetition audit; renderer2 unchanged. Read saved actual target fields.
No new acceptance threshold or terrain operation is introduced by this audit.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'_scratch/earth_source_inspection_20261031_v21.py').read_text(encoding='utf-8')
addition=r'''
def inspect_target_context():
    import os,itertools
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('target-context-review','context','source','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.target_context_review);ctx=Path(a.context);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');plan=read(ctx/'READBACK.json');q=read(Path(a.source)/'QUALIFICATION.json')
    assert sha(src/'projection.npz')==r['payload_sha256'] and sha(ctx/'source_context.npz')==r['context_sha256']==plan['payload_sha256']
    assert sha(src/'comparison_samples.npz')==r['comparison_sha256']
    with np.load(src/'projection.npz') as d:z=d['proposal']
    with np.load(Path(a.source)/'fine_source_support.npz') as d:base=d['baseline_m']
    with np.load(ctx/'source_context.npz') as d:owner=d['context_owner'];core=d['core_owner']
    increment=z-base;free=owner>0;g=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    page=Image.new('RGB',(2200,3880),'white');draw=ImageDraw.Draw(page)
    lines=['Actual target scalar qualification | DIAGNOSTIC, before drainage constraints; not approved terrain',
      'Matched target footprints; source inputs rotated into target orientation. Light 315/45, vertical 2x, fixed shade [0,1].',
      'Each panel shifted to mean 300 m for relief comparison; no amplitude scaling. Grey is another donor or held context.',
      'Columns: sampled source relief | integrated increment | actual target terrain. Cyan identifies the complete protected core.']
    for j,line in enumerate(lines):draw.text((20,10+32*j),line,font=font if j==0 else small,fill='black')
    with np.load(src/'comparison_samples.npz') as d:
      for i,p in enumerate(plan['placements'][:6]):
        ident=p['reference_id'];top=180+i*610;cy,cx=p['centre_yx'];lat,lon=g.latlon(cy,cx);own=d[ident+'_owner'];cm=d[ident+'_core']
        draw.text((20,top),f'{ident} | target {float(lat):.4f}, {float(lon):.4f} | unit {p["unit_id"]}',font=font,fill='black')
        for col,key in enumerate(('source','increment','terrain')):
          arr=d[ident+'_'+key];rgb=RD.render(arr-arr[cm].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~own]=[180,180,180]
          outline=cm&~__import__('scipy').ndimage.binary_erosion(cm);rgb[outline]=[0,210,220]
          pic=Image.fromarray(rgb).resize((480,480),Image.Resampling.NEAREST);page.paste(pic,(20+530*col,top+36))
          draw.line((20+530*col,top+540,102+530*col,top+540),fill='black',width=3);draw.text((115+530*col,top+528),'1 km; about 5.875 km across',font=small,fill='black')
        notes=['Actual geographic placement, not the fixture.','No folded/warped source map; physical samples.','Whole primary core retains source ownership.','Boundary contexts are explicitly partial.','Drainage, joins and repetition remain gates.']
        for j,line in enumerate(notes):draw.text((1620,top+55+32*j),line,font=small,fill='black')
        for j,b in enumerate(r['comparisons'][i]['bands']):
          text=(f'{b["band_km"]} km: unsupported' if not b['supported_cells'] else f'{b["band_km"]} km std ratio {b["increment_std_ratio"]:.4f}')
          draw.text((1620,top+255+32*j),text,font=small,fill='black')
        legend=RD.hypso_tint(np.tile(np.linspace(150,450,260),(18,1))).astype('uint8');page.paste(Image.fromarray(legend),(1620,top+430));draw.text((1620,top+460),'-150 m      panel mean      +150 m',font=small,fill='black')
    first=out/'core_comparison.png';page.save(first)
    pairs=[]
    for left,right in itertools.combinations(plan['placements'],2):
      if left['reference_id']!=right['reference_id']:continue
      def extract(p):
        y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1]
        return increment[sl],owner[sl]==p['unit_id']
      az,am=extract(left);bz,bm=extract(right);best=None
      for turns in range(4):
        b=np.rot90(bz,turns);mask=am&np.rot90(bm,turns)
        if mask.sum()<2:continue
        av=az[mask]-az[mask].mean();bv=b[mask]-b[mask].mean();den=np.sqrt(np.sum(av*av)*np.sum(bv*bv))
        if den==0:continue
        rec=dict(first=left['unit_id'],second=right['unit_id'],reference_id=left['reference_id'],rotation=turns,common_owned_cells=int(mask.sum()),correlation=float(np.sum(av*bv)/den),difference_rms_m=float(np.sqrt(np.mean((av-bv)**2))))
        if best is None or rec['correlation']>best['correlation']:best=rec
      if best:pairs.append(best)
    selected=[]
    for ident in plan['per_reference_placements']:
      choices=[p for p in pairs if p['reference_id']==ident and p['common_owned_cells']>=1000]
      if choices:selected.append(max(choices,key=lambda p:p['correlation']))
    page=Image.new('RGB',(2200,4050),'white');draw=ImageDraw.Draw(page)
    draw.text((20,15),'Actual target: whole context and repeated-donor audit | DIAGNOSTIC, not a visual acceptance request',font=font,fill='black')
    yy,xx=np.nonzero(free);y0,y1=max(0,yy.min()-40),min(h,yy.max()+41);x0,x1=max(0,xx.min()-40),min(w,xx.max()+41);sl=np.s_[y0:y1,x0:x1]
    rgb=RD.render(z[sl],.025,exag=2.,shade_transfer=(0.,1.));pic=Image.fromarray(rgb);ratio=min(1050/pic.width,1280/pic.height);pic=pic.resize((round(pic.width*ratio),round(pic.height*ratio)),Image.Resampling.NEAREST);page.paste(pic,(20,65))
    draw.text((1120,80),'North up; complete eligible domain + 1-km context.',font=small,fill='black')
    la,lo=g.latlon(y0,x0);lb,lr=g.latlon(y1-1,x1-1)
    draw.text((1120,115),f'Bounds {la:.3f} to {lb:.3f} N; {lo:.3f} to {lr:.3f} E.',font=small,fill='black')
    draw.text((1120,150),'Fixed light 315/45, vertical x2, shared shade [0,1].',font=small,fill='black')
    draw.text((1120,185),'Input reuse is disclosed; actual repetition must be judged.',font=small,fill='black')
    draw.text((1120,220),'Pairs below are rotation aligned and mean removed, no relief gain.',font=small,fill='black')
    draw.text((1120,255),'Correlation is a diagnostic, not an invented acceptance threshold.',font=small,fill='black')
    draw.text((1120,290),'All original fixed heights and both boundary exits remain inputs.',font=small,fill='black')
    draw.line((1120,370,1120+round(5000/25*ratio),370),fill='black',width=4);draw.text((1120,390),'5 km; regional E-W spacing 24.83–25 m.',font=small,fill='black')
    for row,pair in enumerate(selected):
      top=1390+row*430;draw.text((20,top),f'{pair["reference_id"]}: units {pair["first"]}, {pair["second"]}; correlation {pair["correlation"]:.6f}; common cells {pair["common_owned_cells"]}',font=font,fill='black')
      for col,(uid,turns) in enumerate(((pair['first'],0),(pair['second'],pair['rotation']))):
        p=plan['placements'][uid-1];a0,a1,b0,b1=p['bbox_yxyx'];arr=np.rot90(increment[a0:a1,b0:b1],turns);mask=np.rot90(owner[a0:a1,b0:b1]==uid,turns)
        rgb=RD.render(arr-arr[mask].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=[180,180,180]
        page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(20+col*430,top+35))
      draw.text((900,top+80),'Same donor; real integrated output increment.',font=small,fill='black');draw.text((900,top+115),'Grey areas are owned by other donors / fixed context.',font=small,fill='black')
    second=out/'context_repetition.png';page.save(second)
    result=dict(status='TARGET_CONTEXT_VISUAL_AUDIT_NOT_ADMISSION',pairs=pairs,selected=selected,plates=[dict(path=str(p),sha256=sha(p)) for p in (first,second)],projection_sha256=r['payload_sha256'],context_sha256=plan['payload_sha256'],layout_count=2,terrain_attempts=0,limitations=['No terrain approval; inspect both full context and donor-aligned pairs.','1000 common cells is only a display-selection minimum, not a no-copy threshold.','Source-cropped partial boundary contexts are not complete landscape cores.'])
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--target-context-review' in sys.argv:
    inspect_target_context()
    raise SystemExit(0)

'''
at=s.index("if '--whole-context-review' in sys.argv:");t=s[:at]+addition+s[at:]
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(s),funcs(t);assert all(b[k]==v for k,v in a.items())
(p/'_scratch/earth_source_inspection_20261031_v22.py').write_text(t,encoding='utf-8',newline='\n')
