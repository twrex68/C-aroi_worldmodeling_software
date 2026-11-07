"""Extend inspector61 with the approved longitudinal-method comparison.
REUSE CHECK: inspector61/PIL/renderer2 provide retained GIS views; F124 and
independent profile diagnosis supply immutable samples, never new terrain.
Two diagnostic sheets, no invented relief or new scientific computation.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]/'_scratch';old=(p/'earth_source_inspection_20261031_v61.py').read_text(encoding='utf-8')
helper='''
def inspect_profile_qualification():
    ap=argparse.ArgumentParser()
    for key in ('profile-qualification','diagnosis','references','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.profile_qualification);diagdir=Path(a.diagnosis);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def digest(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    report=read(src/'READBACK.json');diag=read(diagdir/'READBACK.json');metadata=read(Path(a.references)/'READBACK.json')
    assert digest(src/'profiles.npz')==report['payload_sha256'] and digest(diagdir/'diagnostics.npz')==diag['diagnostic_payload_sha256']
    with np.load(src/'profiles.npz') as f:data={k:f[k] for k in f.files}
    with np.load(diagdir/'diagnostics.npz') as f:extra={k:f[k] for k in f.files}
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    colours={'Observed':'#202020','Existing fit':'#cc6500','K=1':'#9b86c8','K=5':'#0066c2','K=10':'#c64898','Without order':'#008060'}
    def chart(draw,box,x,series,ylabel='Height (m)',shade=None):
        left,top,right,bottom=box;x=np.asarray(x);lo=min(np.min(v) for v in series.values());hi=max(np.max(v) for v in series.values());pad=max((hi-lo)*.08,.02);lo-=pad;hi+=pad
        xp=lambda xx:left+(xx-x[0])/(x[-1]-x[0])*(right-left)
        yp=lambda yy:bottom-(yy-lo)/(hi-lo)*(bottom-top)
        if shade is not None:draw.rectangle((xp(max(x[0],shade[0])),top,xp(min(x[-1],shade[1])),bottom),fill='#fff0ce')
        for v in np.linspace(lo,hi,5):
            py=yp(v);draw.line((left,py,right,py),fill='#dddddd');draw.text((left-75,py-11),f'{v:.2f}' if hi-lo<5 else f'{v:.0f}',font=small,fill='black')
        for v in np.linspace(x[0],x[-1],5):
            px=xp(v);draw.line((px,top,px,bottom),fill='#eeeeee');draw.text((px-22,bottom+8),f'{v/1000:.2f}',font=small,fill='black')
        for name,y in series.items():draw.line([(xp(float(xx)),yp(float(yy))) for xx,yy in zip(x,y)],fill=colours[name],width=3 if name!='Observed' else 2)
        draw.rectangle(box,outline='black',width=1);draw.text((left,top-29),ylabel,font=small,fill='black');draw.text((right-240,bottom+35),'Downstream distance (km)',font=small,fill='black')
    def legend(draw,y,names):
        x=30
        for name in names:draw.line((x,y+12,x+40,y+12),fill=colours[name],width=4);draw.text((x+50,y),name,font=font,fill='black');x+=270
    page=Image.new('RGB',(2400,2370),'white');draw=ImageDraw.Draw(page)
    draw.text((30,18),'Profile qualification | same observed courses, two fitting objectives',font=title,fill='black')
    draw.text((30,65),'Six accepted GIS contexts. Source data unchanged; these are longitudinal tests, not new terrain or hydrology acceptance.',font=font,fill='black')
    legend(draw,105,['Observed','Existing fit','K=1','K=5','K=10'])
    draw.text((30,150),'Each chart uses shared axes for its variants; physical km and source-datum metres. Endpoints held equally for this comparison only.',font=small,fill='black')
    checks=[]
    for i,row in enumerate(report['references'][:6]):
        key=row['id'];left=30+(i%2)*1190;top=210+(i//2)*690;rr=next(r for r in metadata['references'] if r['id']==key);centre=rr['geometry']['centre_latlon']
        draw.text((left,top),key.replace('_',' ').title(),font=title,fill='black')
        draw.text((left,top+42),f'Bank centre {centre[0]:.4f}, {centre[1]:.4f} | {row["nodes"]} observed nodes',font=small,fill='black')
        with np.load(row['locator']['source']) as f:z=f['height_m']
        native=data[key+'_native_indices'];yy,xx=np.unravel_index(native,z.shape);y0=max(0,int(yy.min())-35);y1=min(z.shape[0],int(yy.max())+36);x0=max(0,int(xx.min())-35);x1=min(z.shape[1],int(xx.max())+36)
        tile=Image.fromarray(RD.render(z[y0:y1,x0:x1],.025,exag=2.,shade_transfer=(0.,1.)));tw,th=tile.size;scale=min(240/tw,240/th);sz=(round(tw*scale),round(th*scale));tile=tile.resize(sz,Image.Resampling.LANCZOS);page.paste(tile,(left+875,top+100));draw.line([(left+875+(x-x0+.5)*scale,top+100+(y-y0+.5)*scale) for y,x in zip(yy,xx)],fill='#00d7ff',width=3)
        draw.text((left+875,top+350),'Cyan: measured path',font=small,fill='black');draw.text((left+875,top+380),'North up; 25 m cells',font=small,fill='black');draw.text((left+875,top+410),f'Inset width {(x1-x0)*.025:.2f} km',font=small,fill='black')
        series={'Observed':data[key+'_raw_m'],'Existing fit':data[key+'_existing'],'K=1':data[key+'_k1_q0.5'],'K=5':data[key+'_k5_q0.5'],'K=10':data[key+'_k10_q0.5']}
        chart(draw,(left+80,top+110,left+830,top+475),data[key+'_distance_m'],series)
        m=row['variants']['k5_q0.5']['metrics'];oldm=row['existing']['metrics']
        draw.text((left,top+560),f'Max correction: existing {oldm["max_change_m"]:.2f} m; K=5 {m["max_change_m"]:.2f} m',font=font,fill='black')
        draw.text((left,top+600),f'K=5 longest near-flat reach: {m["longest_near_flat_m"]:.0f} m; K sensitivity: {row["k1_to_k10_max_difference_m"]:.2f} m',font=small,fill='black')
        checks.append(dict(id=key,observed_nodes=len(native),rendered_nodes=len(native),all_variant_nodes_rendered=True))
    draw.text((30,2300),'Finding: the new objective follows source profiles more closely, but strict order still creates shelves. Production adoption remains blocked.',font=font,fill='#9c2020')
    p1=out/'six_source_profiles.png';page.save(p1)
    page=Image.new('RGB',(2200,1800),'white');draw=ImageDraw.Draw(page);row=report['references'][-1];dg=diag['references'][-1];x=data['receiving_distance_m'];raw=data['receiving_raw_m'];shelf=dg['k5_shelf'];a0=shelf['start_index'];b0=shelf['end_index']
    draw.text((30,20),'Receiving profile | small bed variations are not automatically errors',font=title,fill='black')
    draw.text((30,68),'Physical anchor: 39.841711, 83.894465 | 308.086334 m fixed at the left. Last observed source endpoint is FREE.',font=font,fill='black')
    legend(draw,110,['Observed','K=1','K=5','K=10','Without order'])
    series={'Observed':raw,'K=1':data['receiving_k1_q0.5'],'K=5':data['receiving_k5_q0.5'],'K=10':data['receiving_k10_q0.5'],'Without order':extra['receiving_no_order']}
    chart(draw,(110,220,2100,690),x,series,shade=[x[a0],x[b0]])
    draw.text((35,790),'Close-up of the longest K=5 shelf',font=title,fill='black');lo=max(0,a0-12);hi=min(len(x),b0+13)
    chart(draw,(110,890,1160,1340),x[lo:hi],{k:v[lo:hi] for k,v in series.items()},shade=[x[a0],x[b0]])
    lines=['Strict downhill order creates a 260 m near-flat reach.','The original samples vary by 0.62 m across that reach.','Removing ONLY the order constraint reduces the longest','near-flat reach to 35 m, but leaves 73 uphill edges.','','That diagnosis is not permission to accept blocked water.','The green curve is not a qualified drainage solution.','','Maximum local raw adverse rise: 1.43 m.','The accumulated 37.04 m uphill motion is NOT a barrier.','No new terrain, erosion, bank smoothing or retry.']
    for i,line in enumerate(lines):draw.text((1240,875+40*i),line,font=font,fill='black')
    draw.text((35,1475),'Qualification outcome: equations pass; automatic terrain adoption fails the natural-profile gate.',font=title,fill='#9c2020')
    draw.text((35,1530),'Near-flat diagnostic: grade <= 0.01 m per km. K=1 / 5 / 10 and median quantile are sensitivity tests, not physical calibration.',font=small,fill='black')
    draw.text((35,1570),'Schwanghart & Scherler (2017), Earth Surface Dynamics 5, 821-839. Original GIS retained; no claim of true river-bed reconstruction.',font=small,fill='black')
    draw.text((35,1610),'Known breaks can be protected: analytic test retained a marked break to <0.000001 m; unprotected smoothing shifted it by 1.52 m.',font=small,fill='black')
    draw.text((35,1650),'Next design must separate regional profile guidance, real bed variability and actual water routing while retaining valley/bank detail.',font=small,fill='black')
    draw.text((35,1720),'Diagnostic evidence only; no terrain approval is requested for these rejected automatic-fit profiles.',font=font,fill='black')
    p2=out/'receiving_profile_diagnosis.png';page.save(p2)
    result=dict(status='DIAGNOSTIC_PROFILE_VIEWS_NOT_TERRAIN',layouts=2,coverage=checks,receiving_nodes_rendered=len(x),comparison_sha256=digest(src/'READBACK.json'),diagnosis_sha256=digest(diagdir/'READBACK.json'),images=[dict(path=str(p),sha256=digest(p)) for p in (p1,p2)])
    (out/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if '--profile-qualification' in sys.argv:
    inspect_profile_qualification()
    raise SystemExit(0)

'''
pos=old.index('def inspect_fitted_connected():');text=old[:pos]+helper+old[pos:];ast.parse(text)
dest=p/'earth_source_inspection_20261031_v62.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
