"""Extend inspector41 with saved receiving-coverage diagnosis, no terrain edits.
REUSE CHECK: renderer2/common shading, geometry3, integrity12 saved mask,
accepted section bank and saved reach; no replacement GIS reader or renderer.
"""
from pathlib import Path
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v41.py').read_text(encoding='utf-8')
fn=r'''def inspect_receiving_coverage():
    import os
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('receiving-coverage','surface','diagnosis','source-sections','geometry-record','slug','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.receiving_coverage);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    report=read(src/'READBACK.json');assert digest(a.surface)==report['surface_sha256'] and digest(src/'coverage.npz')==report['coverage_sha256']
    with np.load(a.surface) as d:z=d['height_m'];pilot=d['analysis']
    with np.load(src/'coverage.npz') as d:receiving=d['dependencies']&~pilot;edge=d['unqualified_boundary']
    with np.load(Path(a.diagnosis)/'profiles.npz') as d:trace=d['accepted_reach']
    geom=G.sheet_geom(a.slug,frame=read(a.geometry_record)['frame'])
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    page=Image.new('RGB',(2600,2130),'white');draw=ImageDraw.Draw(page)
    draw.text((25,15),'Receiving-context qualification | accepted terrain unchanged | no candidate launched',font=font,fill='black')
    draw.text((25,56),'Decision: plan complete receiving context in the next holistic extent, or prepare a separate extension of this pilot?',font=small,fill='black')
    draw.text((25,90),'Green: accepted pilot (fixed). Cyan: required receiving branches. Orange: nonterminal frame-edge contacts. Magenta: inherited flat reach.',font=small,fill='black')
    panels=[('Whole saved frame',(0,z.shape[0],0,z.shape[1]),(25,175),1150),('Southern receiving edge / missing outside banks',(2550,2876,2090,2636),(1230,175),1320)]
    panel_rows=[]
    for title,box,pos,width in panels:
        y0,y1,x0,x1=box;sl=np.s_[y0:y1,x0:x1];cy=(y0+y1-1)/2;cx=(x0+x1-1)/2;sy,sx=geom.step_at(cy,cx);lat,lon=map(float,geom.latlon(cy,cx))
        rgb=RD.render(z[sl],(sy+sx)/2,exag=2.,shade_transfer=(0.,1.)).astype(float)
        rgb[pilot[sl]]=.65*rgb[pilot[sl]]+.35*np.array([30,190,60])
        rgb[receiving[sl]]=[0,160,220]
        reach=np.zeros(z.shape,bool);reach[trace[:,0].astype(int),trace[:,1].astype(int)]=True
        rgb[ndimage.binary_dilation(reach[sl],iterations=2)]=[210,20,190]
        rgb[ndimage.binary_dilation(edge[sl],iterations=3)]=[245,115,10]
        height=round(width*rgb.shape[0]*sy/(rgb.shape[1]*sx));page.paste(Image.fromarray(np.uint8(rgb)).resize((width,height),Image.Resampling.NEAREST),pos)
        x,y=pos;draw.text((x,y-48),title,font=font,fill='black');draw.text((x,y-20),f'{lat:.3f} N, {lon:.3f} E | north up | 25 m retained',font=small,fill='black')
        km=10 if x==25 else 2;bar=int(km/(rgb.shape[1]*sx)*width);draw.line((x,y+height+15,x+bar,y+height+15),fill='black',width=4);draw.text((x+bar+12,y+height+3),f'{km} km',font=small,fill='black')
        if x!=25:draw.text((x,y+height+45),'Beyond this edge: no saved 25 m banks. The corner outlet is retained.',font=small,fill='black')
        panel_rows.append(dict(bbox_yxyx=box,latlon=[lat,lon],step_km=[sy,sx]))
    def chart(x,y,w,h,series,title,unit):
        all_y=np.concatenate([q[1] for q in series]);lo=float(all_y.min());hi=float(all_y.max());pad=max((hi-lo)*.08,1e-6);lo-=pad;hi+=pad
        xmax=max(float(q[0].max()) for q in series);xmin=min(float(q[0].min()) for q in series)
        draw.text((x,y-35),title,font=small,fill='black');draw.rectangle((x,y,x+w,y+h),outline='black',width=1)
        for xx,yy,col in series:
            points=list(zip((x+(xx-xmin)/(xmax-xmin)*w).tolist(),(y+h-(yy-lo)/(hi-lo)*h).tolist()));draw.line(points,fill=col,width=3)
        for value in (lo,hi):draw.text((x+5,max(y+3,y+h-(value-lo)/(hi-lo)*h-24)),f'{value:.3f} {unit}',font=small,fill='black')
        draw.text((x,y+h+5),f'{xmin:.1f} to {xmax:.1f} km',font=small,fill='black')
    dist=trace[:,2]/1000
    chart(1280,1080,1200,210,[(dist,1000*(trace[:,3]-trace[0,3]),(90,90,90)),(dist,1000*(trace[:,5]-trace[0,5]),(190,30,170))],'Same 6.27 km course: prepared grey / repaired magenta | elevation relative to start','mm')
    lines=['All 321,088 accepted pilot cells remain unchanged and drain to the retained outlet.',
       f'{report["actual_saved_context"]["receiving_only_cells"]:,} receiving cells need profile evidence; 233 nonterminal boundary contacts.',
       'A valid route cannot certify the absent outside bank or an inherited artificial flat.',
       'The new production admission rejects incomplete receiving support before terrain changes.',
       'No automatic widening, new erosion, substrate assumption or source replacement.']
    for i,line in enumerate(lines):draw.text((25,1490+34*i),line,font=small,fill='black')
    draw.text((25,1690),'Accepted Earth bank guidance (all six; unchanged) | 2 km sections, mean-centred heights; not a universal width or slope',font=font,fill='black')
    refs=['nebraska_loess','kansas_west','georgia_plain','uruguay_lomadas','campina_cordoba','campina_guadalete']
    with np.load(a.source_sections) as d:
        for i,ref in enumerate(refs):
            values=d[ref+'_height_m'];offset=d[ref+'_offset_m']/1000
            if values.ndim==1:values=values[None,:]
            series=[(offset,q-q.mean(),col) for q,col in zip(values,((35,90,160),(175,90,30),(35,140,85)))]
            chart(25+i*430,1770,390,210,series,ref,'m')
    draw.text((25,2050),'Maps: common illumination 315/45, vertical x2, fixed shade [0,1]. Line axes explicitly labelled; no terrain rescaling.',font=small,fill='black')
    target=out/'comparison.png';page.save(target)
    info=dict(status='SAVED_CONTEXT_DIAGNOSTIC_NOT_NEW_TERRAIN',surface_sha256=report['surface_sha256'],plate_sha256=digest(target),panels=panel_rows,layout_count=1,terrain_attempts=0,physical_steps=0,coverage_receipt_sha256=digest(src/'READBACK.json'),source_sections_sha256=digest(a.source_sections),limitations=['Fixed extracted source width is guidance only; not proof of complete real-bank extent.','No new source extraction, field, or morphology acceptance.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(info,f,indent=2);f.flush();os.fsync(f.fileno())

if '--receiving-coverage' in sys.argv:
    inspect_receiving_coverage()
    raise SystemExit(0)

'''
pos=old.index('def inspect_profile_repair():');new=old[:pos]+fn+old[pos:];target=p/'_scratch/earth_source_inspection_20261031_v42.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
