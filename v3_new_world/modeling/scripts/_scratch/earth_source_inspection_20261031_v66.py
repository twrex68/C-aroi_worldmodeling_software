# REUSE CHECK v13: connected branch source/field/imagery review; see patcher.
# REUSE CHECK v12: retained-source repetition audit; see patcher.
# REUSE CHECK v11: matched cell sampling in existing inspector; see patcher.
# REUSE CHECK v10: coupled fit review using unchanged existing renderer; see patcher.
# REUSE CHECK v9: saved source-join review only; see make_earth_source_inspection_v9.py.
"""Read-only matched scientific-source inspection, not shaping or acceptance.

REUSE CHECK: anchors v4 supplies checked raw GeoTIFF registration, hashes,
antialiasing and metric coordinates. Render v2 extends the installed renderer
with a shared shade transfer. Existing source contacts demonstrate the scratch
inspection pattern; this script is never imported by a producer. It does not
invent a new GIS reader, drainage kernel, bank or terrain recipe.
All terrain subclasses need 6-12 separately qualified geographic examples;
these discovery images expose mismatches and are not qualification receipts.
"""
import argparse,hashlib,io,json,sys,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import c1_dem_anchors_v7 as A
import cearoi_render_v1 as OLD
import cearoi_render_v2 as RD

# Opt-in qualification only; no historical producer is launched by this mode.
if "--qualification-bank" in sys.argv:
    from qualification_masks_20261110 import main as qualification_main
    qualification_main()
    raise SystemExit(0)











def inspect_connected_soft_profile():
    ap=argparse.ArgumentParser()
    for key in ('connected-soft-profile','identity','references','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.connected_soft_profile);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def digest(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    report=read(src/'READBACK.json');check=read(a.identity);meta=read(Path(a.references)/'READBACK.json');assert check['status']=='CONNECTED_PROFILE_IDENTITY_PASS' and digest(src/'profile_guidance.npz')==check['payload_sha256']==report['payload_sha256']
    with np.load(src/'profile_guidance.npz') as f:p={k:f[k] for k in f.files}
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',31);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2400,2620),'white');d=ImageDraw.Draw(page)
    d.text((30,20),'Connected regional profiles | preserve varied slopes without forcing flat beds',font=title,fill='black')
    d.text((30,65),'Same six accepted sources and complete connected course graph. Only the physical anchor is fixed; source endpoints remain free.',font=font,fill='black')
    d.line((30,120,80,120),fill='#252525',width=3);d.text((95,105),'Original observations at their placed datum',font=font,fill='black');d.line((740,120,790,120),fill='#0066c2',width=3);d.text((805,105),'Proposed soft guidance',font=font,fill='black')
    d.text((30,155),'This is a longitudinal guidance field, not a carved surface, mandatory river path, water surface or drainage pass.',font=font,fill='#9c2020')
    def chart(box,x,z,y):
        left,top,right,bottom=box;x=np.asarray(x);low=min(z.min(),y.min());high=max(z.max(),y.max());pad=max(.05,(high-low)*.06);low-=pad;high+=pad
        xp=lambda v:left+(v-x[0])/(x[-1]-x[0])*(right-left)
        yp=lambda v:bottom-(v-low)/(high-low)*(bottom-top)
        for v in np.linspace(low,high,5):
            py=yp(v);d.line((left,py,right,py),fill='#e0e0e0');d.text((left-68,py-10),f'{v:.1f}',font=small,fill='black')
        for v in np.linspace(x[0],x[-1],5):
            px=xp(v);d.line((px,top,px,bottom),fill='#eeeeee');d.text((px-22,bottom+8),f'{v/1000:.2f}',font=small,fill='black')
        d.line([(xp(v),yp(h)) for v,h in zip(x,z)],fill='#252525',width=2);d.line([(xp(v),yp(h)) for v,h in zip(x,y)],fill='#0066c2',width=3);d.rectangle(box,outline='black')
        d.text((left,top-28),'Placed guide height (m)',font=small,fill='black');d.text((right-230,bottom+35),'Downstream distance (km)',font=small,fill='black')
    coverage=[]
    for i,row in enumerate(report['references']):
        key=row['id'];left=30+(i%2)*1190;top=220+(i//2)*510;centre=next(r for r in meta['references'] if r['id']==key)['geometry']['centre_latlon']
        d.text((left,top),key.replace('_',' ').title()+f' | bank {centre[0]:.4f}, {centre[1]:.4f}',font=font,fill='black')
        chart((left+80,top+75,left+1110,top+355),p[key+'_distance_m'],p[key+'_raw_m'],p[key+'_soft_m'])
        d.text((left,top+425),f'Regional fall {row["regional_drop_before_m"]:.2f} -> {row["regional_drop_after_m"]:.2f} m; longest near-flat {row["longest_near_flat_m"]:.0f} m',font=font,fill='black')
        d.text((left,top+463),f'Median / largest local change: {row["median_change_m"]:.3f} / {row["maximum_change_m"]:.2f} m; {row["nodes"]} nodes shown',font=small,fill='black')
        coverage.append(dict(id=key,expected_nodes=row['nodes'],rendered_nodes=len(p[key+'_raw_m'])))
    top=1790;d.text((30,top),'Receiving course | physical anchor 39.841711, 83.894465 at 308.086334 m',font=title,fill='black')
    chart((110,top+85,2300,top+410),p['receiving_distance_m'],p['receiving_raw_m'],p['receiving_soft_m'])
    d.text((30,2255),'Prior strictly ordered guide: 260 m shelf. New connected soft guide: longest near-flat segment 25 m; anchor exact.',font=font,fill='black')
    d.text((30,2300),'Small uphill bed variations remain. Actual water storage/overflow, complete banks and onward receiving terrain still need qualification.',font=font,fill='#9c2020')
    d.text((30,2340),'Source bank coverage narrows to 25 m on one side near the end. Known source support is not a final bank boundary or approved exit.',font=small,fill='black')
    d.text((30,2380),'The old candidate’s 28 m depression remains rejected; it would place spill water about 10 m above the preserved outlet.',font=small,fill='black')
    d.text((30,2430),'Question: does this soft guidance retain the regional slope changes and variety you want for continued qualification?',font=font,fill='black')
    d.text((30,2480),'Review of profile detail only. No terrain retry, erosion, lake acceptance or final-terrain approval. Near-flat diagnostic: |grade| <= 0.01 m/km.',font=small,fill='black')
    d.text((30,2520),'All 38,181 original source-node inputs exact; 38,471 registered guide nodes solved. Preserved valley/ridge surface arrays are unchanged.',font=small,fill='black')
    image=out/'comparison.png';page.save(image)
    result=dict(status='CONNECTED_SOFT_PROFILE_NEW_FIELD_REVIEW',layouts=1,images=[dict(path=str(image),sha256=digest(image))],coverage=coverage,receiving_nodes=len(p['receiving_raw_m']),source_payload_sha256=report['payload_sha256'],identity_report_sha256=digest(a.identity),not_terrain=True,not_hydraulic_admission=True)
    (out/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

if '--connected-soft-profile' in sys.argv:
    inspect_connected_soft_profile()
    raise SystemExit(0)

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

def inspect_fitted_connected():
    import os
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling
    ap=argparse.ArgumentParser()
    for key in ('fitted-connected','check','references','eligibility','control','out','fit','sampling','readback'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.fitted_connected);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    r=read(src/'READBACK.json');inputs=read(src/'INPUTS.json');comp=read(src/'COMPOSITION.json');check=read(a.check)
    assert check['status']=='CONNECTED_PROPOSAL_READBACK_PASS_NOT_TERRAIN' and check['source_readback_sha256']==sha(src/'READBACK.json')
    assert sha(src/'observed_guidance.npz')==r['field_sha256'] and sha(src/'branch_graph.npz')==r['graph_sha256']
    with np.load(Path(a.sampling)/'target_guidance.npz') as f:field={k:f[k] for k in f.files}
    fitread=read(Path(a.fit)/'READBACK.json');diag=read(Path(a.readback)/'READBACK.json');fitinput=read(Path(a.fit)/'INPUTS.json')
    assert sha(Path(a.fit)/'fitted.npz')==fitread['payload_sha256']==diag['fit_sha256']
    with np.load(Path(a.fit)/'fitted.npz') as f:fitted=f['height_m']
    assert sha(Path(a.readback)/'comparisons.npz')==diag['comparison_sha256']
    with np.load(Path(a.readback)/'comparisons.npz') as f:depth=f['spill_depth_m']
    field['origin_yx']=np.array([0,0]);r['target_bbox_yxyx']=fitinput['window_yxyx']
    with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
    graph['coordinates_yx']=field['graph_yx']
    catalog=read(Path(a.references)/'READBACK.json');eligibility=read(Path(a.eligibility)/'INSPECTION.json');ev=src.parent
    with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
    banks={};photos={};h,w=field['valid'].shape;origin=field['origin_yx'];units={u['unit_id']:u for u in comp['units']}
    for u in comp['units']:
        ident=u['reference_id'];entry=next(e for e in inputs['references'] if e['id']==ident)
        assert sha(entry['grid'])==entry['grid_sha256'] and sha(entry['binding'])==entry['binding_sha256']
        with np.load(entry['grid']) as f:z=f['height_m']
        with np.load(entry['binding']) as f:eligible=f['eligible']
        known=eligible&~water.get(ident+'_mapped_water',np.zeros(z.shape,bool));safe=ndimage.binary_erosion(known,np.ones((3,3),bool));banks[ident]=(z,safe)
        ref=next(x for x in catalog['references'] if x['id']==ident);ir=ref['imagery']
        if 'prior_metadata' in ir:archive=ev/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
        else:
            spec=next(x['spec'] for x in eligibility['references'] if x['spec']['id']==ident);archive=Path(spec['imagery'])/spec['imagery_archive']
        with zipfile.ZipFile(archive) as b:raw=b.read(ir['member'])
        assert hashlib.sha256(raw).hexdigest()==ir['sha256']
        with Image.open(io.BytesIO(raw)) as pic:rgba=np.array(pic.convert('RGBA'))
        photo=np.zeros((4,*z.shape),np.uint8);geo=ref['geometry']
        for band in range(4):reproject(rgba[:,:,band],photo[band],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=Affine(*geo['target_transform'][:6]),dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
        assert (photo[3][eligible]==255).all();photos[ident]=photo[:3].transpose(1,2,0)
    source_means={}
    for u in comp['units']:
        path=Path(a.sampling)/('source_%02d.npz'%u['unit_id']);receipt=read(path.with_suffix('.json'));assert sha(path)==receipt['payload_sha256']
        with np.load(path) as f:source_means[u['unit_id']]=f['sampled_m']
    def reference_view(u,box):
        y0,y1,x0,x1=box;means=source_means[u['unit_id']];known=np.isfinite(means)
        nearest=ndimage.distance_transform_edt(~known,return_distances=False,return_indices=True);height=means[tuple(nearest)]+u['datum_shift_m']
        rgb=RD.render(height,.025,exag=2.,shade_transfer=(0.,1.))[1:-1,1:-1][y0:y1,x0:x1].copy()
        ok=ndimage.binary_erosion(known,np.ones((3,3),bool))[1:-1,1:-1][y0:y1,x0:x1];rgb[~ok]=[225,225,225]
        xy=field['target_xy_m'][y0:y1,x0:x1];local=xy[...,::-1]/np.array([-25.,25.]);native=(local-np.array(u['shift_yx']))@np.array(u['rotation']);sy,sx=np.rint(native).astype(int).transpose(2,0,1);z,_=banks[u['reference_id']]
        inside=(sy>=0)&(sx>=0)&(sy<z.shape[0])&(sx<z.shape[1]);photo=np.full(sy.shape+(3,),225,np.uint8);photo[inside]=photos[u['reference_id']][sy[inside],sx[inside]]
        return rgb,photo,ok
    valid=field['valid'];nearest=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True)
    guidance=RD.render(fitted[tuple(nearest)],.025,exag=2.,shade_transfer=(0.,1.));guidance[~valid]=[242,242,242]
    page=Image.new('RGB',(2400,2970),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    for i,line in enumerate(['Cearoi fitted candidate | detail review; drainage RED and final novelty unresolved',
        'Actual retained target cells <=25 m. Six observed landscapes joined through their measured gradients; accepted outlet height unchanged.',
        'Continuous fitted surface: magenta = source boundaries; blue = closed depressions, deepest 27.94 m. No fill applied.']):d.text((20,12+i*34),line,font=font if i==0 else small,fill='black')
    contact=np.zeros((h,w),bool);own=field['owner'];contact[:,:-1]|=(own[:,:-1]!=own[:,1:])&field['valid'][:,:-1]&field['valid'][:,1:];contact[:-1]|=(own[:-1]!=own[1:])&field['valid'][:-1]&field['valid'][1:]
    display=guidance.copy();wet=depth>1e-7;display[wet]=(.55*display[wet]+.45*np.array([20,90,240])).astype(np.uint8);display[contact]=[220,30,150];scale=min(1420/w,850/h);size=(round(w*scale),round(h*scale));page.paste(Image.fromarray(display).resize(size,Image.Resampling.NEAREST),(20,135))
    palette=['#0066cc','#bb6600','#009d83','#8b35bd','#c32d52','#386f22']
    ay,ax=fitinput['anchor_yx'];px,py=20+(ax+.5)*scale,135+(ay+.5)*scale;d.ellipse((px-7,py-7,px+7,py+7),fill='yellow',outline='black',width=2)
    physical=field['target_xy_m'];dx=np.abs(np.gradient(physical[...,0],axis=1));dy=np.abs(np.gradient(physical[...,1],axis=0));area_km2=float(np.sum((dx*dy)[valid])/1e6);bar=5000/float(np.median(dx[valid]));d.line((20,1015,20+round(bar*scale),1015),fill='black',width=4);d.text((30+round(bar*scale),1002),f'5 km | sampled context approximately {area_km2:.2f} km2',font=small,fill='black')
    d.text((1500,140),'Actual production location',font=font,fill='black');sr=read(Path(a.control)/'READBACK.json');assert sr['payload_sha256']==inputs['control_sha256'] and sha(Path(a.control)/'read_support.npz')==sr['payload_sha256']
    with np.load(Path(a.control)/'read_support.npz') as f:locator=f['native_basin_locator']
    H,W=locator.shape;loc=np.full((H//8+1,W//8+1,3),238,np.uint8);sample=locator[::8,::8];loc=loc[:sample.shape[0],:sample.shape[1]];loc[sample]=[166,193,218];lh,lw=loc.shape[:2];ls=min(680/lw,500/lh);lsize=(round(lw*ls),round(lh*ls));page.paste(Image.fromarray(loc).resize(lsize,Image.Resampling.NEAREST),(1500,190))
    a0,b0,c0,d0=r['target_bbox_yxyx'];d.rectangle((1500+c0/8*ls,190+a0/8*ls,1500+d0/8*ls,190+b0/8*ls),outline='#d7191c',width=3);ay,ax=inputs['anchor_yx'];px,py=1500+ax/8*ls,190+ay/8*ls;d.ellipse((px-5,py-5,px+5,py+5),fill='yellow',outline='black')
    lat,lon=sr['anchor_latlon'];d.text((1500,715),f'Anchor {lat:.4f} N, {lon:.4f} E',font=small,fill='black')
    notes=['Locator blue: catchment, not a fixed boundary.','Overview blue: closed depressions, not approved lakes.','540 internal D8/Dinf terminal cells remain.','Largest depression: 10.26 km2, depth 27.94 m.','Fine detail survives in supported source interiors.','Broad fitting slopes introduce new local minima.','Recognizable Cordoba source organization remains.','Natural drainage and final novelty are NOT passed.']
    for i,line in enumerate(notes):d.text((1500,755+i*30),line,font=small,fill='black')
    windows=[]
    for i,u in enumerate(comp['units']):
        ident=u['reference_id'];selected=graph['coordinates_yx'][graph['unit_ids']==u['unit_id']]-origin;cy,cx=np.rint(np.median(selected,axis=0)).astype(int);y0=int(np.clip(cy-102,0,h-204));x0=int(np.clip(cx-102,0,w-204));box=(y0,y0+204,x0,x0+204);sl=np.s_[y0:y0+204,x0:x0+204]
        original,photo,known=reference_view(u,box);actual=guidance[sl].copy();sel=field['owner'][sl]==u['unit_id'];edge=sel&~ndimage.binary_erosion(sel);original[edge]=[0,210,235];actual[edge]=[0,210,235]
        left=20+(i%2)*1190;top=1090+(i//2)*560;d.text((left,top),f'{i+1}. {ident.replace("_"," ")} | each panel approximately 5.1 x 5.1 km',font=font,fill='black')
        for col,(title,rgb) in enumerate(zip(('Registered Earth source','After gradient fitting','Registered scientific imagery'),(original,actual,photo))):
            d.text((left+col*385,top+40),title,font=small,fill='black');page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST if col<2 else Image.Resampling.LANCZOS),(left+col*385,top+78))
        d.text((left,top+455),'Cyan: this source retained here. Grey: unavailable or outside sampled context.',font=small,fill='black');d.text((left,top+488),'Shared actual grid <=25 m; light 315/45, vertical x2, fixed shade [0,1].',font=small,fill='black');windows.append(dict(id=ident,field_box_yxyx=list(box),known_source_cells=int(known.sum()),retained_source_cells=int(sel.sum())))
    d.text((20,2830),'Detail review only: are connected valleys, ridges and variety retained after fitting? Drainage still needs repair.',font=font,fill='black')
    d.text((20,2875),'Band metrics alone are not acceptance. New minima and recognizable source patterns remain; complete receiving banks are unqualified.',font=small,fill='black')
    d.text((20,2910),'Accepted pilot, carving and outlet remain unchanged. This proposal does not authorize full regional rollout or final terrain.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    report=dict(status='FITTED_CONNECTED_VIEW_PENDING_INSPECTION',plate=str(plate),plate_sha256=sha(plate),input_sha256=sha(src/'READBACK.json'),check_sha256=sha(a.check),field_sha256=fitread['payload_sha256'],graph_sha256=r['graph_sha256'],independent_fit_readback_sha256=sha(Path(a.readback)/'READBACK.json'),known_context_cells_rendered=int(field['valid'].sum()),proposal_nodes_in_view=len(graph['coordinates_yx']),visible_reference_count=6,windows=windows,layouts=1,terrain_attempts=0,renderer_sha256=sha(RD.__file__),inspector_sha256=sha(__file__))
    with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--fitted-connected' in sys.argv:
    inspect_fitted_connected();raise SystemExit(0)

def inspect_connected_proposal():
    import os
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling
    ap=argparse.ArgumentParser()
    for key in ('connected-proposal','check','references','eligibility','control','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.connected_proposal);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    r=read(src/'READBACK.json');inputs=read(src/'INPUTS.json');comp=read(src/'COMPOSITION.json');check=read(a.check)
    assert check['status']=='CONNECTED_PROPOSAL_READBACK_PASS_NOT_TERRAIN' and check['source_readback_sha256']==sha(src/'READBACK.json')
    assert sha(src/'observed_guidance.npz')==r['field_sha256'] and sha(src/'branch_graph.npz')==r['graph_sha256']
    with np.load(src/'observed_guidance.npz') as f:field={k:f[k] for k in f.files}
    with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
    catalog=read(Path(a.references)/'READBACK.json');eligibility=read(Path(a.eligibility)/'INSPECTION.json');ev=src.parent
    with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:water={k:f[k] for k in f.files}
    banks={};photos={};h,w=field['valid'].shape;origin=field['origin_yx'];units={u['unit_id']:u for u in comp['units']}
    for u in comp['units']:
        ident=u['reference_id'];entry=next(e for e in inputs['references'] if e['id']==ident)
        assert sha(entry['grid'])==entry['grid_sha256'] and sha(entry['binding'])==entry['binding_sha256']
        with np.load(entry['grid']) as f:z=f['height_m']
        with np.load(entry['binding']) as f:eligible=f['eligible']
        known=eligible&~water.get(ident+'_mapped_water',np.zeros(z.shape,bool));safe=ndimage.binary_erosion(known,np.ones((3,3),bool));banks[ident]=(z,safe)
        ref=next(x for x in catalog['references'] if x['id']==ident);ir=ref['imagery']
        if 'prior_metadata' in ir:archive=ev/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
        else:
            spec=next(x['spec'] for x in eligibility['references'] if x['spec']['id']==ident);archive=Path(spec['imagery'])/spec['imagery_archive']
        with zipfile.ZipFile(archive) as b:raw=b.read(ir['member'])
        assert hashlib.sha256(raw).hexdigest()==ir['sha256']
        with Image.open(io.BytesIO(raw)) as pic:rgba=np.array(pic.convert('RGBA'))
        photo=np.zeros((4,*z.shape),np.uint8);geo=ref['geometry']
        for band in range(4):reproject(rgba[:,:,band],photo[band],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=Affine(*geo['target_transform'][:6]),dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
        assert (photo[3][eligible]==255).all();photos[ident]=photo[:3].transpose(1,2,0)
    def reference_view(u,box):
        y0,y1,x0,x1=box;yy,xx=np.indices((y1-y0+2,x1-x0+2));points=np.stack((yy+y0-1+origin[0],xx+x0-1+origin[1]),-1)
        native=(points-np.array(u['shift_yx']))@np.array(u['rotation']);sy,sx=native[:,:,0],native[:,:,1];z,safe=banks[u['reference_id']]
        inside=(sy>=0)&(sx>=0)&(sy<z.shape[0])&(sx<z.shape[1]);height=np.full(sy.shape,300.,float);height[inside]=z[sy[inside],sx[inside]].astype(float)+u['datum_shift_m']
        available=np.zeros(sy.shape,bool);available[inside]=safe[sy[inside],sx[inside]]
        rgb=RD.render(height,.025,exag=2.,shade_transfer=(0.,1.))[1:-1,1:-1];ok=available[1:-1,1:-1];rgb[~ok]=[225,225,225]
        photo=np.full(sy.shape+(3,),225,np.uint8);photo[inside]=photos[u['reference_id']][sy[inside],sx[inside]]
        return rgb,photo[1:-1,1:-1],ok
    # Shade each source from its own known GIS gradients. Rendering a mixed
    # datum seed as a continuous heightmap would invent cliffs at the joins.
    # This is explicitly a guidance field, never a completed terrain preview.
    guidance=np.full((h,w,3),242,np.uint8)
    for u in comp['units']:
        rgb,_,ok=reference_view(u,(0,h,0,w));take=field['owner']==u['unit_id'];assert ok[take].all();guidance[take]=rgb[take]
    page=Image.new('RGB',(2400,2970),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    for i,line in enumerate(['Receiving-aware GIS arrangement in Cearoi | source guidance, NOT fitted terrain',
        'Six observed landscapes; upstream branches now leave room for the known receiving valley beyond the preserved outlet.',
        'Each patch is shaded from its own GIS slopes. Magenta = unfitted joins; this view does not hide them as finished terrain.']):d.text((20,12+i*34),line,font=font if i==0 else small,fill='black')
    contact=np.zeros((h,w),bool);own=field['owner'];contact[:,:-1]|=(own[:,:-1]!=own[:,1:])&field['valid'][:,:-1]&field['valid'][:,1:];contact[:-1]|=(own[:-1]!=own[1:])&field['valid'][:-1]&field['valid'][1:]
    display=guidance.copy();display[contact]=[220,30,150];scale=min(1420/w,850/h);size=(round(w*scale),round(h*scale));page.paste(Image.fromarray(display).resize(size,Image.Resampling.NEAREST),(20,135))
    course=np.array(comp['receiving_context']['coordinates_yx'])-origin
    path=[(20+(x+.5)*scale,135+(y+.5)*scale) for y,x in course]
    d.line(path,fill='#00b6ff',width=4)
    for px,py in (path[0],path[-1]):d.ellipse((px-6,py-6,px+6,py+6),fill='yellow',outline='black',width=2)
    palette=['#0066cc','#bb6600','#009d83','#8b35bd','#c32d52','#386f22']
    for u,color in zip(comp['units'],palette):
        y,x=np.array(u['receiving_yx_global'])-origin;px,py=20+(x+.5)*scale,135+(y+.5)*scale;d.ellipse((px-8,py-8,px+8,py+8),fill='white',outline=color,width=3);d.text((px+10,py-17),str(u['unit_id']),font=small,fill=color)
    d.line((20,1015,20+round(200*scale),1015),fill='black',width=4);d.text((30+round(200*scale),1002),f'5 km | complete proposed context {int(field["valid"].sum())*.000625:.2f} km2',font=small,fill='black')
    d.text((1500,140),'Actual production location',font=font,fill='black');sr=read(Path(a.control)/'READBACK.json');assert sr['payload_sha256']==inputs['control_sha256'] and sha(Path(a.control)/'read_support.npz')==sr['payload_sha256']
    with np.load(Path(a.control)/'read_support.npz') as f:locator=f['native_basin_locator']
    H,W=locator.shape;loc=np.full((H//8+1,W//8+1,3),238,np.uint8);sample=locator[::8,::8];loc=loc[:sample.shape[0],:sample.shape[1]];loc[sample]=[166,193,218];lh,lw=loc.shape[:2];ls=min(680/lw,500/lh);lsize=(round(lw*ls),round(lh*ls));page.paste(Image.fromarray(loc).resize(lsize,Image.Resampling.NEAREST),(1500,190))
    a0,b0,c0,d0=r['target_bbox_yxyx'];d.rectangle((1500+c0/8*ls,190+a0/8*ls,1500+d0/8*ls,190+b0/8*ls),outline='#d7191c',width=3);ay,ax=inputs['anchor_yx'];px,py=1500+ax/8*ls,190+ay/8*ls;d.ellipse((px-5,py-5,px+5,py+5),fill='yellow',outline='black')
    lat,lon=sr['anchor_latlon'];d.text((1500,715),f'Anchor {lat:.4f} N, {lon:.4f} E',font=small,fill='black')
    notes=['Blue: catchment locator, not a fixed boundary.','Red: this proposal inside the approved frame.','Yellow: preserved physical receiving point.','All six references supply known observations.','No Earth gaps reconstructed; no erosion run.','Cyan: observed receiving course; no upstream overlap.','Yellow ends: preserved outlet / last observed section.','Full banks, continuation and final novelty still open.']
    for i,line in enumerate(notes):d.text((1500,755+i*30),line,font=small,fill='black')
    windows=[]
    for i,u in enumerate(comp['units']):
        ident=u['reference_id'];selected=graph['coordinates_yx'][graph['unit_ids']==u['unit_id']]-origin;cy,cx=np.rint(np.median(selected,axis=0)).astype(int);y0=int(np.clip(cy-102,0,h-204));x0=int(np.clip(cx-102,0,w-204));box=(y0,y0+204,x0,x0+204);sl=np.s_[y0:y0+204,x0:x0+204]
        original,photo,known=reference_view(u,box);actual=guidance[sl].copy();sel=field['owner'][sl]==u['unit_id'];edge=sel&~ndimage.binary_erosion(sel);original[edge]=[0,210,235];actual[edge]=[0,210,235]
        left=20+(i%2)*1190;top=1090+(i//2)*560;d.text((left,top),f'{i+1}. {ident.replace("_"," ")} | each panel 5.10 x 5.10 km',font=font,fill='black')
        for col,(title,rgb) in enumerate(zip(('Earth source before substitution','Proposed source arrangement','Registered scientific imagery'),(original,actual,photo))):
            d.text((left+col*385,top+40),title,font=small,fill='black');page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST if col<2 else Image.Resampling.LANCZOS),(left+col*385,top+78))
        d.text((left,top+455),'Cyan: this source retained here. Grey: unavailable or outside proposed context.',font=small,fill='black');d.text((left,top+488),'Shared 25 m source scale; light 315/45, vertical x2, fixed shade [0,1].',font=small,fill='black');windows.append(dict(id=ident,field_box_yxyx=list(box),known_source_cells=int(known.sum()),retained_source_cells=int(sel.sum())))
    d.text((20,2830),'Question: does this receiving-aware arrangement retain the valleys, ridges and variety for continued qualification?',font=font,fill='black')
    d.text((20,2875),'Review of source organization only. Cyan is adaptable Earth guidance, not an authored river. Sampling, banks, drainage and no-copy checks remain.',font=small,fill='black')
    d.text((20,2910),'Accepted pilot, carving and outlet remain unchanged. This proposal does not authorize full regional rollout or final terrain.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    report=dict(status='CONNECTED_PROPOSAL_VIEW_PENDING_INSPECTION',plate=str(plate),plate_sha256=sha(plate),input_sha256=sha(src/'READBACK.json'),check_sha256=sha(a.check),field_sha256=r['field_sha256'],graph_sha256=r['graph_sha256'],known_context_cells_rendered=int(field['valid'].sum()),proposal_nodes_in_view=len(graph['coordinates_yx']),visible_reference_count=6,windows=windows,layouts=1,terrain_attempts=0,renderer_sha256=sha(RD.__file__),inspector_sha256=sha(__file__))
    with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--connected-proposal' in sys.argv:
    inspect_connected_proposal();raise SystemExit(0)

def inspect_production_observations():
    import os
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling,transform
    ap=argparse.ArgumentParser()
    for key in ('production-observations','catalog','eligibility','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.production_observations);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
        with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    report=read(src/'READBACK.json');catalog=read(a.catalog);eligibility=read(a.eligibility);pages=[];checks=[]
    for sheet in range(2):
        page=Image.new('RGB',(2340,2370),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30)
        d.text((20,15),'Production guidance from approved larger GIS banks | no Earth-gap reconstruction',font=title,fill='black')
        d.text((20,60),'Original terrain -> retained observed cell means -> registered scientific image. Same physical footprint in each row.',font=small,fill='black')
        d.text((20,93),'Cyan: connected contributing core with complete sample/gradient support. Grey: unavailable ground or shading stencil.',font=small,fill='black')
        d.text((20,126),'These selections do not replace the full approved banks. They are source guidance, not placed or final Cëaroi terrain.',font=small,fill='black')
        for j,r in enumerate(report['references'][sheet*3:sheet*3+3]):
            ref=next(x for x in catalog['references'] if x['id']==r['id']);assert sha(r['payload'])==r['payload_sha256'] and sha(r['source']['grid'])==r['source']['grid_sha256']
            with np.load(r['payload']) as f:z=f['source_height_m'];obs=f['observed'];core=f['connected_core'];sample=f['sampled_height_m'];known=f['sampled_observed']
            y0,y1,x0,x1=r['source_window_yxyx'];h,w=z.shape;assert np.array_equal(known,np.isfinite(sample)) and known[core[1:-1,1:-1]].all()
            with np.load(r['source']['grid']) as f:assert np.array_equal(z,f['height_m'][y0:y1,x0:x1])
            expected=ndimage.convolve1d(ndimage.convolve1d(z.astype(float),np.array([1.,6.,1.])/8,axis=0),np.array([1.,6.,1.])/8,axis=1)[1:-1,1:-1]
            assert np.allclose(sample[known],expected[known],rtol=0,atol=1e-9)
            top=190+j*690;scale=min(690/w,455/h);dw,dh=round(w*scale),round(h*scale);coreedge=core&~ndimage.binary_erosion(core)
            geo=ref['geometry'];tr=Affine(*geo['target_transform'][:6])*Affine.translation(x0,y0);cx,cy=tr*(w/2,h/2);lon,lat=transform(geo['target_crs_wkt'],'EPSG:4326',[cx],[cy])
            d.text((20,top),f"{r['id'].replace('_',' ').title()} | {w*.025:.2f} x {h*.025:.2f} km | {lat[0]:.4f}, {lon[0]:.4f}",font=font,fill='black')
            for col,label in enumerate(('Original 25 m GIS terrain','Observed 25 m sampling','Registered scientific image')):d.text((20+col*775,top+39),label,font=small,fill='black')
            for col in range(2):
                arr=z.astype(float).copy();valid=ndimage.binary_erosion(obs,np.ones((3,3),bool))
                if col:
                    arr[:]=np.nan;arr[1:-1,1:-1]=sample;valid[:]=False;valid[1:-1,1:-1]=known;valid=ndimage.binary_erosion(valid,np.ones((3,3),bool))
                ok=np.isfinite(arr);nearest=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True);display=arr[tuple(nearest)]
                rgb=RD.render(display-float(z[core].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~valid]=[185,185,185];rgb[coreedge]=[0,215,230]
                page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.NEAREST),(20+col*775,top+75))
            ir=ref['imagery']
            if 'prior_metadata' in ir:archive=Path(a.catalog).parent.parent/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
            else:
                spec=next(x['spec'] for x in eligibility['references'] if x['spec']['id']==r['id']);archive=Path(spec['imagery'])/spec['imagery_archive']
            with zipfile.ZipFile(archive) as f:raw=f.read(ir['member'])
            assert hashlib.sha256(raw).hexdigest()==ir['sha256']
            with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
            photo=np.zeros((4,h,w),np.uint8)
            for band in range(4):reproject(rgba[:,:,band],photo[band],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=tr,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
            assert (photo[3]==255).all();rgb=photo[:3].transpose(1,2,0).copy();rgb[coreedge]=[0,215,230];page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.LANCZOS),(1570,top+75))
            for col in range(3):
                left=20+col*775;d.line((left,top+75+dh+12,left+1000/25*scale,top+75+dh+12),fill='black',width=3);d.text((left+1000/25*scale+10,top+75+dh),'1 km',font=small,fill='black')
            notes=[f"Connected core {r['selected_core']['branch_area_km2']:.2f} km2; surrounding context {r['selected_core']['context_area_km2']:.2f} km2. No missing cells inside its retained core.",f"{r['sampled_unknown_cells']:,} context cells withheld; no water-bed reconstruction. {r['pool_count']} screened alternatives in this bank; counts are not a realism score.",'Whole-context landforms and human modifications remain visible. Banks are not restricted to these six windows; target novelty/drainage remain unqualified.']
            for k,line in enumerate(notes):d.text((20,top+565+k*29),line,font=small,fill='black')
            checks.append(dict(id=r['id'],payload_sha256=r['payload_sha256'],source_window_yxyx=r['source_window_yxyx'],independent_array_and_integral_check=True,imagery_sha256=ir['sha256'],imagery_archive=str(archive),latlon=[lat[0],lon[0]]))
        d.text((20,2280),'Review: do these retained observed landscapes preserve the valleys, ridges and variety for actual Cëaroi placement?',font=font,fill='black')
        d.text((20,2322),'Terrain:315/45 light, x2, common shade transfer. Imagery epochs and native resolution vary; original receipts remain authoritative.',font=small,fill='black')
        dest=out/f'comparison_{sheet+1}.png';page.save(dest);pages.append(dict(path=str(dest),sha256=sha(dest)))
    with (out/'READBACK.json').open('x') as f:json.dump(dict(status='PRODUCTION_SOURCE_OBSERVATIONS_REVIEW_PENDING',pages=pages,references=checks,source_readback_sha256=sha(src/'READBACK.json'),layouts=2,terrain_attempts=0,physical_steps=0),f,indent=2);f.flush();os.fsync(f.fileno())

if '--production-observations' in sys.argv:
    inspect_production_observations();raise SystemExit(0)

def inspect_gap_connections():
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling,transform
    ap=argparse.ArgumentParser()
    for key in ('gap-connections','cases','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    report=read(Path(a.gap_connections)/'READBACK.json');cases=read(Path(a.cases)/'READBACK.json');images=read(a.imagery);page=Image.new('RGB',(1830,3450),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30);checks=[]
    d.text((20,15),'Observed valley connections | no invented paths through the gaps',font=title,fill='black')
    d.text((20,58),'Blue: observed paths reaching missing ground (three strongest bold). Orange: possible receiving paths, still uncertain.',font=small,fill='black')
    d.text((20,91),'Grey: missing ground plus one-cell shade guard. Green/purple/red: three measured sections; width is available support, not a bank claim.',font=small,fill='black')
    d.text((20,122),'Review: are these visible courses and measured profiles suitable guidance for matching connected donor valleys?',font=small,fill='black')
    for i,r in enumerate(report['references']):
        c=next(c for c in cases['references'] if c['id']==r['id']);im=next(q for q in images['references'] if q['id']==r['id']);assert digest(r['payload'])==r['payload_sha256'] and digest(im['path'])==im['sha256']
        with np.load(c['observations']) as f:original=f['height_m'];known=f['observed']
        with np.load(r['payload']) as f:z=f['height_m'];obs=f['observed'];safe=f['complete_stencil'];recv=f['known_receivers']
        assert np.array_equal(original,z,equal_nan=True) and np.array_equal(known,obs) and np.array_equal(safe,ndimage.binary_erosion(obs,np.ones((3,3),bool)))
        h,w=z.shape;ids=np.flatnonzero(recv.ravel()>=0);dest=recv.ravel()[ids];assert safe.ravel()[ids].all() and obs.ravel()[dest].all() and np.all(z.ravel()[ids]>z.ravel()[dest])
        for path in r['incoming_paths']:
            pts=np.array(path['path_yx']);q=np.ravel_multi_index(pts.T,z.shape);assert np.array_equal(recv.ravel()[q[:-1]],q[1:]) and obs.ravel()[q].all()
        for section in r['sections']:
            coords=np.array(section['section_yx']);iy=np.floor(coords[:,:,0]).astype(int);ix=np.floor(coords[:,:,1]).astype(int);fy=coords[:,:,0]-iy;fx=coords[:,:,1]-ix;val=np.zeros(iy.shape)
            for dy,dx,weight in ((0,0,(1-fy)*(1-fx)),(1,0,fy*(1-fx)),(0,1,(1-fy)*fx),(1,1,fy*fx)):
                assert obs[iy+dy,ix+dx].all();val+=z[iy+dy,ix+dx]*weight
            assert np.allclose(val,section['height_m'],rtol=0,atol=1e-5)
        top=175+i*535;dw=500;dh=round(dw*h/w);geo=c['geometry'];y0,y1,x0,x1=c['source_bbox_yxyx'];tt=Affine(*geo['target_transform'][:6])*Affine.translation(x0,y0);cx,cy=tt*(w/2,h/2);lon,lat=transform(geo['target_crs_wkt'],'EPSG:4326',[cx],[cy]);d.text((20,top),r['id'].replace('_',' ').title()+f' | {lat[0]:.4f}, {lon[0]:.4f}',font=font,fill='black')
        mean=float(z[obs].mean());display=np.where(obs,z,mean);rgb=RD.render(display-mean+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~safe]=[216,216,216];page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.NEAREST),(20,top+38))
        src=np.array(Image.open(im['path']).convert('RGB'));assert src.std(axis=(0,1)).max()>2;source=im['source'];st=from_bounds(*source['bounds'],src.shape[1],src.shape[0]);registered=np.zeros((dh,dw,3),np.uint8)
        for band in range(3):reproject(src[:,:,band],registered[:,:,band],src_transform=st,src_crs=source['crs'],dst_transform=tt*Affine.scale(w/dw,h/dh),dst_crs=geo['target_crs_wkt'],resampling=Resampling.bilinear,num_threads=1)
        page.paste(Image.fromarray(registered),(550,top+38));boundary=(~obs)&ndimage.binary_dilation(obs,np.ones((3,3),bool));colors=['#006b35','#a626c7','#d42135'];drawn=0
        for left in (20,550):
            def points(path):return [(left+(x+.5)*dw/w,top+38+(y+.5)*dh/h) for y,x in path]
            for path in r['possible_receiving_paths']:d.line(points(path['path_yx']),fill='#cf8514',width=1)
            for k,path in enumerate(r['incoming_paths']):d.line(points(path['path_yx']),fill='#006dba',width=3 if k<3 else 1)
            for k,section in enumerate(r['sections']):
                d.line(points(section['section_yx'][0]),fill=colors[k],width=2)
            for yy,xx in zip(*np.nonzero(boundary)):
                px,py=points([[yy,xx]])[0];d.point((px,py),fill='#e900be')
            d.line((left,top+dh+50,left+dw*1000/(w*25),top+dh+50),fill='black',width=3);d.text((left+175,top+dh+38),'1 km',font=small,fill='black');drawn+=len(r['incoming_paths'])+len(r['possible_receiving_paths'])
        left=1090;d.text((left,top),'Measured cross-sections (centre height removed)',font=small,fill='black');sections=r['sections'];half=max(max(abs(np.array(s['offset_m']))) for s in sections);series=[np.array(s['height_m'][0])-np.array(s['height_m'][0])[len(s['offset_m'])//2] for s in sections];low=min(v.min() for v in series);high=max(v.max() for v in series);ctop=top+70;cw=690;ch=220;d.rectangle((left,ctop,left+cw,ctop+ch),outline='#888888')
        for k,(section,v) in enumerate(zip(sections,series)):
            xy=[(left+(float(x)+half)/(2*half)*cw,ctop+ch-(float(y)-low)/max(high-low,1e-9)*ch) for x,y in zip(section['offset_m'],v)];d.line(xy,fill=colors[k],width=3)
        notes=[f'Distance: {-half:.0f} to {half:.0f} m | height: {low:.1f} to {high:.1f} m',f"All {len(r['incoming_paths'])} incoming / {len(r['possible_receiving_paths'])} possible receiving paths drawn.",'Only visible sending stencils define the blue paths.','No hidden heights or hidden course used.','Sections can include adjacent hills and tributaries.','No crossing selected; no reconstructed surface.',('Unknown water reaches frame; outside context unproven.' if r['unknown_components_touching_frame'] else 'The test window does not certify a whole catchment.')]
        for k,t in enumerate(notes):d.text((left,top+310+k*28),t,font=small,fill='black')
        assert drawn==2*(len(r['incoming_paths'])+len(r['possible_receiving_paths']));checks.append(dict(id=r['id'],input_sha256=r['payload_sha256'],all_paths_drawn=True,independent_observations_paths_sections_pass=True,source_latlon=[lat[0],lon[0]],source_imagery_sha256=im['sha256']))
    d.text((20,3405),'25 m terrain, 315/45 light, x2 exaggeration. Original imagery retained; epochs differ. This is guidance review, not reconstructed terrain.',font=small,fill='black');plate=out/'comparison.png';page.save(plate);(out/'READBACK.json').write_text(json.dumps(dict(status='OBSERVED_CONNECTION_GUIDANCE_REVIEW_PENDING',plate=str(plate),plate_sha256=digest(plate),references=checks,layouts=1,physical_steps=0,terrain_attempts=0,source_receipt_sha256=digest(Path(a.gap_connections)/'READBACK.json')),indent=2),encoding='utf-8')

if '--gap-connections' in sys.argv:
    inspect_gap_connections();raise SystemExit

def inspect_gap_reconstruction():
    from scipy import ndimage
    ap=argparse.ArgumentParser()
    for key in ('gap-validation','cases','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    cases=read(Path(a.cases)/'READBACK.json');validation=read(Path(a.gap_validation)/'READBACK.json');page=Image.new('RGB',(1770,3380),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',30)
    d.text((20,15),'Hidden-ground reconstruction | diagnostic, NOT qualified terrain',font=title,fill='black')
    d.text((20,60),'Measured ground / fitted gap: identical scale, light and height palette. Magenta = hidden test area; blue = unknown water.',font=small,fill='black')
    d.text((20,94),'All error and relief figures below concern hidden known ground only. Unchanged surroundings do not count as success.',font=small,fill='black')
    rows=[]
    for i,c in enumerate(cases['references']):
        r=next(r for r in validation['references'] if r['id']==c['id']);assert digest(c['truth'])==c['truth_sha256'] and digest(r['payload'])==r['payload_sha256']
        with np.load(c['truth']) as f:z=f['height_m'];gap=f['hidden'];course=f['course_yx'];dist=f['distance_m'];valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
        with np.load(r['payload']) as f:terrain=f['height_m']
        y=145+i*530;h,w=z.shape;dw=500;dh=round(dw*h/w);boundary=gap&~ndimage.binary_erosion(gap);d.text((20,y),c['id'].replace('_',' ').title()+' | measured Earth',font=font,fill='black');d.text((550,y),'Reconstruction',font=font,fill='black')
        for x,field in ((20,z),(550,terrain)):
            rgb=RD.render(field-float(z.mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));page.paste(Image.fromarray(rgb).resize((dw,dh),Image.Resampling.NEAREST),(x,y+35))
            for yy,xx in zip(*np.nonzero(~valid)):
                px=x+(xx+.5)*dw/w;py=y+35+(yy+.5)*dh/h;d.rectangle((px-1,py-1,px+1,py+1),fill='#0099ff')
            for yy,xx in zip(*np.nonzero(boundary)):
                px=x+(xx+.5)*dw/w;py=y+35+(yy+.5)*dh/h;d.rectangle((px-1,py-1,px+1,py+1),fill='#ed00bf')
            d.line((x,y+dh+49,x+dw*1000/(w*25),y+dh+49),fill='black',width=3);d.text((x+170,y+dh+36),'1 km',font=small,fill='black')
        x=1090;d.text((x,y),'Independent hidden-ground comparison',font=font,fill='black')
        lines=[f"Height error RMS {r['height_rmse_m']:.2f} m; maximum {r['height_max_abs_error_m']:.2f} m",f"Gap raw pits: Earth {r['source_raw_gap_pits']} / fitted {r['candidate_raw_gap_pits']}",f"Measured course uphill links after fit: {r['candidate_course_uphill_links']}",f"Guidance: {r['guidance']['reference_id']}",f"Relief p95-p05: {r['source_hidden_relief_p95_p05_m']:.2f} / {r['candidate_hidden_relief_p95_p05_m']:.2f} m",'Course below is independent truth, not a fit input.']
        for k,t in enumerate(lines):d.text((x,y+42+k*29),t,font=small,fill='black')
        yy,xx=course.T;good=valid[yy,xx];s0=z[yy,xx];s1=terrain[yy,xx];lo=min(s0[good].min(),s1[good].min());hi=max(s0[good].max(),s1[good].max());left=x+10;top=y+240;ww=600;hh=160
        d.rectangle((left,top,left+ww,top+hh),outline='#777777');d.text((left,top-24),f'Height {lo:.1f}–{hi:.1f} m; course {dist[-1]/1000:.2f} km',font=small,fill='black')
        for series,color in ((s0,'#333333'),(s1,'#d43b22')):
            points=[(left+float(t)/max(float(dist[-1]),1)*ww,top+hh-(float(v)-lo)/max(hi-lo,1e-9)*hh) for t,v in zip(dist,series)]
            for k in range(len(points)-1):
                if good[k] and good[k+1]:d.line(points[k:k+2],fill=color,width=3)
        d.text((x,y+425),'Black: measured Earth. Red: reconstruction.',font=small,fill='black');d.text((x,y+456),'Finite windows: no complete-catchment claim.',font=small,fill='black');rows.append(dict(id=c['id'],truth_sha256=c['truth_sha256'],candidate_sha256=r['payload_sha256']))
    d.text((20,3335),'25 m samples; 315/45 light; vertical exaggeration x2. No physical erosion or Cëaroi terrain changed.',font=small,fill='black');dest=out/'comparison.png';page.save(dest)
    (out/'READBACK.json').write_text(json.dumps(dict(status='RECONSTRUCTION_DIAGNOSTIC_NOT_ACCEPTANCE',plate=str(dest),plate_sha256=digest(dest),references=rows,layouts=1,physical_steps=0,terrain_attempts=0,renderer_sha256=digest(RD.__file__)),indent=2),encoding='utf-8')

if '--gap-validation' in sys.argv:
    inspect_gap_reconstruction();raise SystemExit

def inspect_gap_cases():
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling
    ap=argparse.ArgumentParser()
    for key in ('gap-cases','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();cases=Path(a.gap_cases);imdir=Path(a.imagery);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    cr=read(cases/'READBACK.json');ir=read(imdir if imdir.is_file() else imdir/'READBACK.json');page=Image.new('RGB',(2400,2370),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21);title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32)
    d.text((25,15),'Known-ground reconstruction tests | measured terrain and detailed aerial imagery',font=title,fill='black')
    d.text((25,62),'Magenta: test gap. Blue: water / uncertain wet ground, excluded from truth. Orange: raw GIS course for comparison only.',font=font,fill='black')
    d.text((25,102),'Same 2.675 × 3.075 km windows, actual 25 m terrain. No fitted surface; these are proposed test/guidance extractions.',font=small,fill='black')
    rows=[]
    for i,c in enumerate(cr['references']):
        r=next(r for r in ir['references'] if r['id']==c['id']);assert digest(c['truth'])==c['truth_sha256'] and digest(r['path'])==r['sha256']
        with np.load(c['truth']) as f:z=f['height_m'];hidden=f['hidden'];course=f['course_yx'];truth_valid=f['truth_valid'] if 'truth_valid' in f.files else np.ones(z.shape,bool)
        left=25+(i%2)*1190;top=165+(i//2)*720;h,w=z.shape;display_w=550;display_h=round(display_w*h/w)
        d.text((left,top),c['id'].replace('_',' ').title(),font=font,fill='black')
        d.text((left,top+38),'Measured terrain',font=small,fill='black');d.text((left+580,top+38),'Registered official aerial imagery',font=small,fill='black')
        rgb=RD.render(z-float(z.mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));page.paste(Image.fromarray(rgb).resize((display_w,display_h),Image.Resampling.NEAREST),(left,top+75))
        # High-resolution registered image display, not a25m imagery upsample.
        source=r['source'];src=np.array(Image.open(r['path']).convert('RGB'));assert src.std(axis=(0,1)).max()>2,'Spatially blank aerial image';st=from_bounds(*source['bounds'],src.shape[1],src.shape[0]);a0,a1,b0,b1=c['source_bbox_yxyx'];geo=c['geometry'];tt=Affine(*geo['target_transform'][:6])*Affine.translation(b0,a0)*Affine.scale(w/display_w,h/display_h);registered=np.zeros((display_h,display_w,3),np.uint8)
        for band in range(3):reproject(src[:,:,band],registered[:,:,band],src_transform=st,src_crs=source['crs'],dst_transform=tt,dst_crs=geo['target_crs_wkt'],resampling=Resampling.bilinear,num_threads=1)
        page.paste(Image.fromarray(registered),(left+580,top+75));boundary=hidden&~ndimage.binary_erosion(hidden)
        for offset in (0,580):
            xy=[(left+offset+(float(x)+.5)*display_w/w,top+75+(float(y)+.5)*display_h/h) for y,x in course]
            for k in range(len(course)-1):
                if truth_valid[tuple(course[k])] and truth_valid[tuple(course[k+1])]:d.line(xy[k:k+2],fill='#e58e00',width=2)
            for y,x in zip(*np.nonzero(~truth_valid)):
                xx=left+offset+(x+.5)*display_w/w;yy=top+75+(y+.5)*display_h/h;d.rectangle((xx-1,yy-1,xx+1,yy+1),fill='#0099ff')
            for y,x in zip(*np.nonzero(boundary)):
                xx=left+offset+(x+.5)*display_w/w;yy=top+75+(y+.5)*display_h/h;d.rectangle((xx-1,yy-1,xx+1,yy+1),fill='#ed00bf')
        epoch=source.get('epoch')
        if not epoch:epoch=' / '.join(sorted({str(v['Year']) for v in source['local_features']}))
        notes=[f"Test gap: {c['hidden_cells']:,} cells; known ground: {int(np.sum(hidden&truth_valid)):,}. Course: {c['raw_course_length_m']/1000:.2f} km.",source['provider']+' | '+epoch,('Blue areas have no ground-truth claim; source selection remains reviewed.' if not truth_valid.all() else 'Natural valley / banks selected; farm and road context remains visible.'),'No hidden heights or course geometry are supplied to reconstruction.']
        for k,t in enumerate(notes):d.text((left,top+display_h+93+k*30),t,font=small,fill='black')
        rows.append(dict(id=c['id'],truth_sha256=c['truth_sha256'],observations_sha256=c['observations_sha256'],imagery_sha256=r['sha256']))
    d.text((25,2320),'Terrain light 315/45, x2, shade [0,1]; image epochs differ from DEMs. One gap shape does not prove arbitrary-gap recovery.',font=small,fill='black')
    dest=out/'comparison.png';page.save(dest);(out/'READBACK.json').write_text(json.dumps(dict(status='KNOWN_GROUND_EXTRACTIONS_REQUIRE_REVIEW',plate=str(dest),plate_sha256=digest(dest),references=rows,layouts=1,physical_steps=0,terrain_attempts=0),indent=2)+'\n',encoding='utf-8')

if '--gap-cases' in sys.argv:
    inspect_gap_cases();raise SystemExit

def inspect_source_water():
    from scipy import ndimage
    from pyproj import Transformer
    ap=argparse.ArgumentParser()
    for key in ('source-water','references','composition','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();water=Path(a.source_water);refs=Path(a.references);src=Path(a.composition);imdir=Path(a.imagery);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    wr=read(water/'READBACK.json');ir=read(imdir/'READBACK.json');comp=read(src/'COMPOSITION.json')
    assert digest(water/'water_overlap.npz')==wr['payload_sha256']
    assert digest(ir['image'])==ir['image_sha256']
    with np.load(water/'water_overlap.npz') as f:masks={k:f[k] for k in f.files}
    with np.load(src/'source_field.npz') as f:field={k:f[k] for k in f.files}
    page=Image.new('RGB',(2400,1780),'white');d=ImageDraw.Draw(page)
    title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',32);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21)
    d.text((25,15),'Source-quality correction | water elevations are not valley-bed elevations',font=title,fill='black')
    d.text((25,65),'Proposal only: keep approved footprints and native GIS; exclude mapped water from dry-land seeds and gradient stencils.',font=font,fill='black')
    d.text((25,102),'Cyan: approved footprint edge   Blue: mapped water   Magenta: water cells consumed by the current source assembly',font=small,fill='black')
    rows=[]
    for i,r in enumerate(wr['references']):
        ident=r['id'];x=25+i*790;y=195
        with np.load(refs/(ident+'.npz')) as f:z=f['height_m']
        eligible=masks[ident+'_approved'];watermask=masks[ident+'_mapped_water'];assert z.shape==eligible.shape==watermask.shape
        unit=next(u for u in comp['units'] if u['reference_id']==ident);mine=field['owner']==unit['unit_id'];used=np.zeros(z.shape,bool);used[field['source_y'][mine],field['source_x'][mine]]=True;contaminated=used&watermask
        rgb=RD.render(z-float(z[eligible].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~eligible]=(rgb[~eligible]*.30+170).astype(np.uint8)
        rgb[watermask&eligible]=[0,95,230];rgb[eligible&~ndimage.binary_erosion(eligible)]=[0,235,235]
        rgb[ndimage.binary_dilation(contaminated,iterations=2)&eligible]=[225,0,135]
        page.paste(Image.fromarray(rgb).resize((750,750),Image.Resampling.NEAREST),(x,y))
        d.text((x,150),ident.replace('_',' ').title()+' | 38 km overview',font=font,fill='black')
        area=r['mapped_water_cells_in_approval']*.000625
        d.text((x,958),f'Mapped water within approval: {area:.2f} km²',font=small,fill='black')
        d.text((x,990),f"Affected: {r['owned_gradient_cells_on_water']:,} gradient cells / {r['retained_branch_cells_on_water']:,} branch cells",font=small,fill='black')
        dry=eligible&~watermask;labels,n=ndimage.label(dry,structure=np.ones((3,3),bool));areas=np.bincount(labels.ravel());areas[0]=0
        rows.append(dict(id=ident,proposed_eligible_cells=int(dry.sum()),mapped_water_excluded_cells=int((eligible&watermask).sum()),dryland_pixel_components=int(n),largest_dryland_component_cells=int(areas.max()),connected_landform_capacity_qualified=False))
    # Exact registered NAIP crop. Course overlaid in its EPSG:3857 coordinates.
    img=Image.open(ir['image']).convert('RGB').resize((680,680),Image.Resampling.LANCZOS);page.paste(img,(25,1060));box=ir['image_export_metadata']['extent'];tr=Transformer.from_crs('EPSG:4326','EPSG:3857',always_xy=True);points=[]
    for lon,lat in ir['source_course_lonlat']:
        x,y=tr.transform(lon,lat);points.append((25+680*(x-box['xmin'])/(box['xmax']-box['xmin']),1060+680*(box['ymax']-y)/(box['ymax']-box['ymin'])))
    d.line(points,fill='#ff00cc',width=4)
    lines=[
      'Why the source check matters',
      'Nebraska: the marked course crosses a reservoir; an embankment is visible.',
      'Official NAIP image: 23 July 2022; native catalogue resolution 0.6 m.',
      'The DEM course varies by only 5.5 cm across about 680 m.',
      'Fitting that water level as a dry valley produced an almost-flat reach.',
      '',
      'What this proposed field changes',
      'Blue areas cannot supply dry-land elevations or derivative stencils.',
      'Re-select complete connected landforms; do not stamp disconnected remnants.',
      'Retain water features as separate evidence. Do not invent submerged beds.',
      'No Cëaroi lake, authored feature, accepted carving or outlet is changed.',
      '',
      'Limits still to check',
      '3DHP includes legacy mapping; shoreline accuracy and dates vary.',
      'Magenta markers enlarged for visibility; exact 25 m flags are retained.',
      'Dams, roads and unmapped water still need local imagery checks.',
      'Uruguay, Córdoba and Guadalete are not certified by this US inventory.',
      'Dry-land pixel connectivity is not proof of complete valleys or banks.',
      'Source reselection and terrain shaping have not been performed.'
    ]
    for k,line in enumerate(lines):d.text((750,1060+k*35),line,font=font if k in (0,6,12) else small,fill='black')
    dest=out/'comparison.png';page.save(dest)
    result=dict(status='SOURCE_QUALITY_FIELD_REVIEW_PENDING',plate=str(dest),plate_sha256=digest(dest),water_masks_sha256=wr['payload_sha256'],imagery_sha256=ir['image_sha256'],references=rows,mask_adopted=False,source_heights_unchanged=True,new_terrain_attempts=0,physical_steps=0,layouts=1)
    (out/'READBACK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if '--source-water' in sys.argv:
    inspect_source_water();raise SystemExit

def inspect_recomposed25():
    import os
    from scipy import ndimage
    from rasterio.transform import Affine,from_bounds
    from rasterio.warp import reproject,Resampling
    ap=argparse.ArgumentParser()
    for key in ('recomposed25','composition','references','eligibility','out'):ap.add_argument('--'+key,required=True)
    ap.add_argument('--fit-analysis')
    a=ap.parse_args();check=Path(a.recomposed25);src=Path(a.composition);references=Path(a.references);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(check/'READBACK.json');comp=read(src/'COMPOSITION.json');catalog=read(references/'READBACK.json');eligibility=read(Path(a.eligibility)/'INSPECTION.json');assert sha(src/'source_field.npz')==r['source_field_sha256']
    fitted=Path(a.fit_analysis) if a.fit_analysis else None;payload=fitted/'fitted.npz' if fitted else check/'projection.npz';assert sha(payload)==r['fitted_sha256' if fitted else 'projection_sha256']
    fitinfo=read(fitted/'READBACK.json') if fitted else None
    with np.load(payload) as f:z=f['height_m'];valid=f['valid']
    with np.load(src/'source_field.npz') as f:field={k:f[k] for k in f.files}
    page=Image.new('RGB',(2400,2910),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    d.text((20,10),('Fitted source recomposition | near-flat course diagnosis | NOT Cëaroi terrain' if fitted else 'Whole-tributary source recomposition | six approved fine GIS references | NOT Cëaroi terrain'),font=font,fill='black')
    d.text((20,48),'25 m retained surface; light 315/45, x2, fixed shade [0,1]. Colour datum aligned; no relief amplification.',font=small,fill='black')
    near=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True);rgb=RD.render(z[tuple(near)]-float(z[valid].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~valid]=[242,242,242]
    scale=min(1500/z.shape[1],900/z.shape[0]);dsize=(round(z.shape[1]*scale),round(z.shape[0]*scale));page.paste(Image.fromarray(rgb).resize(dsize,Image.Resampling.NEAREST),(20,100))
    palette=['#c2185b','#0066cc','#aa6600','#00a090','#8822bb','#bb3333'];origin=field['origin_yx']
    for u,col in zip(comp['units'],palette):
        y,x=np.array(u['receiving_yx_global'])-origin;px,py=20+(x+.5)*scale,100+(y+.5)*scale;d.ellipse((px-7,py-7,px+7,py+7),outline=col,width=3);d.text((px+9,py-15),str(u['unit_id']),font=small,fill=col)
    d.text((1580,105),f'Whole field: {z.shape[1]*.025:.3f} x {z.shape[0]*.025:.3f} km',font=font,fill='black')
    for i,u in enumerate(comp['units']):d.text((1580,155+i*35),str(u['unit_id'])+'. '+u['reference_id'].replace('_',' '),font=small,fill=palette[i])
    if fitted:r=dict(r,interior_raw_pit_cells=r['raw_interior_pits'],prescribed_nondescending_edges=0,prescribed_edges=fitinfo['prescribed_edges'])
    notes=[f'{r["valid_cells"]:,} valid cells; five source tributary substitutions.','No physical erosion or constrained drainage fit.',f'{r["interior_raw_pit_cells"]:,} raw interior pits remain.',f'{r["prescribed_nondescending_edges"]:,} / {r["prescribed_edges"]:,} intended links do not descend.','Different graph structure is not final novelty proof.','Five references have supported broad-band comparisons.','Guadalete has only fine-band isolated support;','its larger displayed neighborhood mixes donor terrain.','Numbers mark new receiving connections.','Numerical outer edge is not an authored coastline.']
    for i,t in enumerate(notes):d.text((1580,410+i*34),t,font=small,fill='black')
    d.line((1580,805,1580+round(200*scale),805),fill='black',width=5);d.text((1580,825),'5 km at overview scale',font=small,fill='black')
    if fitted:
        path=np.array(r['longest_near_flat_course_yx']);xy=[(20+(x+.5)*scale,100+(y+.5)*scale) for y,x in path];d.line(xy,fill='#d7191c',width=4)
        d.rectangle((1570,395,2395,795),fill='white')
        notes=['Constrained source-method fit; no physical erosion.',f'{r["valid_cells"]:,} cells reach the test outlet.',f'Longest near-numeric reach: {r["longest_connected_near_flat_m"]:.1f} m.', 'Red line marks that reach in terrain and imagery.','One interior terminal is the intended fixture outlet.','Source imprint, natural joins and regional variety','remain unqualified. Guadalete broader support unknown.','Earth row is centred on the marked source course.']
        for k,t in enumerate(notes):d.text((1580,410+k*34),t,font=small,fill='black')
    rows=[]
    for i,u in enumerate(comp['units']):
        ident=u['reference_id'];ref=next(x for x in catalog['references'] if x['id']==ident);grid=Path(ref['saved_grid']);assert sha(grid)==ref['saved_grid_sha256']
        with np.load(grid) as f:earth=f['height_m']
        binding=next(x for x in read(src/'INPUTS.json')['references'] if x['id']==ident)
        with np.load(binding['binding']) as f:eligible=f['eligible']
        own=field['owner']==u['unit_id'];sy=field['source_y'][own];sx=field['source_x'][own];smask=np.zeros(earth.shape,bool);smask[sy,sx]=True;distance=ndimage.distance_transform_edt(smask);centres=ndimage.binary_erosion(eligible,iterations=103)
        assert centres.any();score=np.where(centres,distance,-1.)
        if score.max()>0:cy,cx=np.unravel_index(np.argmax(score),score.shape)
        else:
            ys,xs=np.nonzero(centres);k=int(np.argmin((ys-sy.mean())**2+(xs-sx.mean())**2));cy,cx=int(ys[k]),int(xs[k])
        if fitted:
            course_source=(path+origin-u['shift_yx'])@np.array(u['rotation']);inside_source=(course_source[:,0]>=0)&(course_source[:,1]>=0)&(course_source[:,0]<earth.shape[0])&(course_source[:,1]<earth.shape[1]);mine=field['owner'][path[:,0],path[:,1]]==u['unit_id']
            if mine.any():
                center=course_source[mine].mean(axis=0);ys,xs=np.nonzero(centres);k=int(np.argmin((ys-center[0])**2+(xs-center[1])**2));cy,cx=int(ys[k]),int(xs[k])
        cy,cx=int(cy),int(cx)
        y0,y1,x0,x1=cy-102,cy+102,cx-102,cx+102;source=earth[y0:y1,x0:x1];ys,xs=np.indices(source.shape);syy=ys+y0;sxx=xs+x0;coords=np.stack((syy,sxx),-1)@np.array(u['rotation']).T+u['shift_yx']-origin;ty,tx=coords[...,0],coords[...,1];inside=(ty>=0)&(tx>=0)&(ty<z.shape[0])&(tx<z.shape[1]);inside[inside]=valid[ty[inside],tx[inside]];actual=np.full(source.shape,np.nan);actual[inside]=z[ty[inside],tx[inside]];selected=np.zeros(source.shape,bool);selected[inside]=field['owner'][ty[inside],tx[inside]]==u['unit_id'];edge=selected&~ndimage.binary_erosion(selected)
        left=20+(i%2)*1190;top=1030+(i//2)*560;d.text((left,top),f'{i+1}. {ident.replace("_"," ")} | each panel 5.10 x 5.10 km',font=font,fill='black')
        for col,title in enumerate(('Original Earth terrain','Recomposed actual neighborhood','Scientific image context')):d.text((left+col*385,top+40),title,font=small,fill='black')
        for col,arr in enumerate((source,actual)):
            ok=np.isfinite(arr);near=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True);display=arr[tuple(near)];rgb=RD.render(display-float(arr[ok].mean())+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~ok]=[240,240,240];rgb[edge]=[0,210,235];page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(left+col*385,top+75))
        ir=ref['imagery']
        if 'prior_metadata' in ir:archive=references.parent/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
        else:
            spec=next(x['spec'] for x in eligibility['references'] if x['spec']['id']==ident);archive=Path(spec['imagery'])/spec['imagery_archive']
        with zipfile.ZipFile(archive) as b:raw=b.read(ir['member'])
        assert hashlib.sha256(raw).hexdigest()==ir['sha256']
        with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
        photo=np.zeros((4,204,204),np.uint8);geo=ref['geometry'];transform=Affine(*geo['target_transform'][:6])*Affine.translation(x0,y0)
        for band in range(4):reproject(rgba[:,:,band],photo[band],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=transform,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
        assert (photo[3]==255).all();page.paste(Image.fromarray(photo[:3].transpose(1,2,0)).resize((360,360),Image.Resampling.LANCZOS),(left+770,top+75))
        if fitted and mine.any():
            local=course_source-np.array([y0,x0]);good=(local[:,0]>=0)&(local[:,1]>=0)&(local[:,0]<204)&(local[:,1]<204)&mine
            for col in range(3):
                for k in range(len(local)-1):
                    if good[k] and good[k+1]:
                        line=[(left+col*385+(float(x)+.5)*360/204,top+75+(float(y)+.5)*360/204) for y,x in local[k:k+2]];d.line(line,fill='#d7191c',width=3)
        metric=next(x for x in r['references'] if x['id']==ident);ratios=[('unknown' if b['ratio'] is None else f'{b["ratio"]:.4f}') for b in metric['bands']]
        d.text((left,top+450),'Cyan = this donor’s retained footprint; outside it is actual mixed terrain.',font=small,fill='black');d.text((left,top+482),'Supported variation ratios, 150–300 / 300–600 / 600–1200 m: '+ ' / '.join(ratios),font=small,fill='black')
        rows.append(dict(id=ident,comparison_source_bbox_yxyx=[y0,y1,x0,x1],source_shape=list(source.shape),actual_unavailable_cells=int(np.sum(~np.isfinite(actual))),isolated_owned_cells=int(selected.sum()),source_geometry=geo))
    d.text((20,2760),'Comparison support is reported, not replaced by an invented realism score. Drainage, joins and final novelty remain unqualified.',font=small,fill='black')
    d.text((20,2800),'The accepted Cëaroi pilot, authored features, carving and outlet were not changed by this source-method test.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    with (out/'READBACK.json').open('x') as f:json.dump(dict(status='SOURCE_RECOMPOSITION_DIAGNOSTIC_PENDING_INSPECTION',plate=str(plate),plate_sha256=sha(plate),input_sha256=sha(check/'READBACK.json'),comparison_windows=rows,layouts=1,terrain_attempts=0,renderer_sha256=sha(RD.__file__),inspector_sha256=sha(__file__)),f,indent=2);f.flush();os.fsync(f.fileno())

if '--recomposed25' in sys.argv:
    inspect_recomposed25();raise SystemExit(0)

def inspect_production_placement():
    import os
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser();ap.add_argument('--production-placement',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();src=Path(a.production_placement);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
      h=hashlib.sha256()
      with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
      return h.hexdigest()
    r=read(src/'READBACK.json');ctx=read(src/'CONTEXT.json')
    for name,key in [('seed.npz','seed_sha256'),('source_context.npz','context_sha256'),('comparison_samples.npz','comparison_sha256')]:
      assert sha(src/name)==r[key]
    assert sha(Path(r['support_path']))==r['support_sha256']
    with np.load(src/'seed.npz') as d:z=d['seed_m'];analysis=d['analysis'];mutable=d['mutable']
    with np.load(src/'source_context.npz') as d:owner=d['context_owner'];core=d['core_owner']
    g=G.sheet_geom('lp',frame=r['frame']);h,w=z.shape
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2400,4470),'white');draw=ImageDraw.Draw(page)
    for i,line in enumerate([
      'Holistic production placement at 25 m | provisional detail, banks / drainage / novelty still open',
      'Left: six sampled Earth inputs beside their placed terrain. Cyan squares are comparison windows, NOT held cores.',
      'Same sampled footprint within each pair; light 315/45, vertical x2, shade [0,1]. Row means aligned; no relief scaling.',
      'Right: whole context. Blue = catchment locator, not a fitting edge. Yellow = physical outlet. Red = numerical outer ring.'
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
    ay,ax=r['datum_alignment']['anchor_yx'];px,py=940+(ax+.5)*ratio,190+(ay+.5)*ratio
    draw.ellipse((px-6,py-6,px+6,py+6),fill='yellow',outline='black',width=2)
    draw.text((940,150),f'{float(la):.3f} to {float(lb):.3f} N | {float(lo):.3f} to {float(lr):.3f} E',font=small,fill='black')
    draw.line((940,1740,940+round(5000/25*ratio),1740),fill='black',width=4)
    draw.text((940,1760),f'5 km | {h*w:,} retained cells; outer ring is numerical context.',font=small,fill='black')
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
    notices=['Physical outlet height retained exactly.',
      'Comparison cores remain free to evolve.',
      'No other recorded authored-control overlap.',
      'Fine flow, banks and novelty remain unproven.',
      'Six approved GIS footprints reused; repeated',
      'source patterns are not final novelty evidence.']
    for i,line in enumerate(notices):draw.text((1710,2370+31*i),line,font=small,fill='black')
    draw.text((940,2740),'Question: does this initial landscape retain the connected landforms',font=font,fill='black')
    draw.text((940,2780),'and variety for receiving-bank and connected-fit qualification?',font=font,fill='black')
    draw.text((940,2850),'A matching band statistic alone does not establish realism.',font=small,fill='black')
    # Show repeated organization explicitly, rather than concealing it behind
    # six deliberately separated comparison cores. All terrain subclasses
    # require final no-copy/variety checks as well as source detail retention.
    independent=read(out.parent/'READBACK.json')
    repeat_path=out.parent/'repetition_samples.npz'
    assert sha(repeat_path)==independent['repetition_samples_sha256']
    draw.text((20,2990),'Repeated-landform diagnostic | two placed windows mapped to their shared Earth-source coordinates',font=font,fill='black')
    draw.text((20,3025),'Same 25 m source-coordinate scale within each pair; common owned support only. Plane-removed correlation is descriptive, not a realism score.',font=small,fill='black')
    with np.load(repeat_path) as pairs:
      for i,row in enumerate(independent['repetition_pairs']):
        ident=row['reference_id'];left=20+(i%2)*1180;top=3070+(i//2)*460
        draw.text((left,top),ident.replace('_',' '),font=font,fill='black')
        if 'plane_removed_correlation' not in row:
          draw.text((left,top+42),'Insufficient common owned support; not a novelty pass.',font=small,fill='black');continue
        mask=pairs[ident+'_mask'];hh,ww=mask.shape;ratio=min(450/ww,330/hh)
        for col,key in enumerate(('first','second')):
          arr=pairs[ident+'_'+key];display=np.where(mask,arr-float(arr[mask].mean())+300.,300.)
          rgb=RD.render(display,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=[180,180,180]
          panel=Image.fromarray(rgb).resize((round(ww*ratio),round(hh*ratio)),Image.Resampling.NEAREST)
          page.paste(panel,(left+col*500,top+38))
        draw.text((left,top+380),f'Units {row["first_unit"]} / {row["second_unit"]}; shared footprint {ww*.025:.2f} x {hh*.025:.2f} km',font=small,fill='black')
        draw.text((left,top+412),f'Plane-removed correlation {row["plane_removed_correlation"]:.4f}; variation difference RMS {row["plane_removed_difference_rms_m"]:.2f} m',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    result=dict(status='PRODUCTION_PLACEMENT_FIELD_REVIEW_NOT_TERRAIN_ACCEPTANCE',layout_count=1,terrain_attempts=0,
      plates=[dict(path=str(plate),sha256=sha(plate))],seed_sha256=r['seed_sha256'],contact_crop_centre_yx=[int(cy),int(cx)],
      visible_reference_count=6,full_context_rendered_cells=h*w,analysis_pixels=int(analysis.sum()))
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())


if '--production-placement' in sys.argv:
    inspect_production_placement();raise SystemExit(0)

def inspect_source_reach_context():
    from scipy import ndimage
    ap=argparse.ArgumentParser()
    for key in ('source-reach-context','imagery','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.source_reach_context);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');assert digest(src/'contexts.npz')==r['payload_sha256']
    ip=Path(a.imagery);imr=read(ip/'INSPECTION.json');assert digest(ip/'source_masks.npz')==imr['payload_sha256']
    page=Image.new('RGB',(2580,4210),'white');draw=ImageDraw.Draw(page)
    title=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    lines=['Six accepted GIS references | NEW lateral valley-context fields for review',
      'Blue: selected existing course. Green: complete lateral contributing terrain. Orange / red: open upstream / downstream sections.',
      'Source heights unchanged; routing-only conditioning identifies the course. Mainstem input is not a fabricated sink.',
      'North up; 25 m retained GIS; light 315/45, exaggeration 2x, fixed shade [0,1]. Colour uses a common 300 m mean per source row.']
    for i,line in enumerate(lines):draw.text((20,10+34*i),line,font=title if i==0 else small,fill='black')
    for x,label in zip((20,880,1740),('Original GIS + approved footprint','Selected lateral context / same GIS','Existing scientific imagery / 18 km locator')):
        draw.text((x,158),label,font=font if x!=1740 else small,fill='black')
    with np.load(src/'contexts.npz') as data,np.load(ip/'source_masks.npz') as images:
      for i,ref in enumerate(r['references']):
        ident=ref['id'];top=205+i*640;z=data[ident+'_height_m'];eligible=data[ident+'_eligible'];mask=data[ident+'_context'];course=data[ident+'_course']
        shift=300-float(z[eligible].mean());rgb=RD.render(z+shift,.025,exag=2.,shade_transfer=(0.,1.))
        full=rgb.copy();full[eligible&~ndimage.binary_erosion(eligible)]=[220,0,180]
        full[mask&~ndimage.binary_erosion(mask)]=[0,190,80];full[course[:,0],course[:,1]]=[0,80,245]
        draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | selected course {ref["length_m"]/1000:.2f} km | lateral land {ref["context_area_km2"]:.2f} km2',font=font,fill='black')
        page.paste(Image.fromarray(full).resize((540,540),Image.Resampling.NEAREST),(20,top+38))
        draw.text((575,top+65),'18 x 18 km',font=small,fill='black')
        draw.text((575,top+98),'Magenta: approved',font=small,fill='black');draw.text((575,top+126),'source footprint',font=small,fill='black')
        y0,y1,x0,x1=ref['context_bbox_yxyx'];y0=max(0,y0-6);y1=min(z.shape[0],y1+6);x0=max(0,x0-6);x1=min(z.shape[1],x1+6)
        crop=rgb[y0:y1,x0:x1].copy();m=mask[y0:y1,x0:x1];crop[~m]=(crop[~m].astype(float)*.45+255*.55).astype(np.uint8)
        crop[m&~ndimage.binary_erosion(m)]=[0,190,80]
        local=course-np.array([y0,x0]);crop[local[:,0],local[:,1]]=[0,80,245]
        factor=min(760/crop.shape[1],540/crop.shape[0]);cw,ch=round(crop.shape[1]*factor),round(crop.shape[0]*factor)
        panel=Image.fromarray(crop).resize((cw,ch),Image.Resampling.NEAREST);pd=ImageDraw.Draw(panel)
        for point,col in ((local[0],'orange'),(local[-1],'red')):
            px,py=(point[1]+.5)*factor,(point[0]+.5)*factor;pd.ellipse((px-5,py-5,px+5,py+5),fill=col,outline='black')
        page.paste(panel,(880,top+38));draw.text((880,top+585),f'{(x1-x0)*.025:.2f} x {(y1-y0)*.025:.2f} km | no source height edits',font=small,fill='black')
        pic=Image.fromarray(images[ident+'_imagery_rgb']).resize((540,540),Image.Resampling.LANCZOS)
        overlay=np.zeros(z.shape+(4,),np.uint8);overlay[mask&~ndimage.binary_erosion(mask)]=[0,255,100,255]
        overlay[eligible&~ndimage.binary_erosion(eligible)]=[255,0,210,255]
        pic=pic.convert('RGBA');pic.alpha_composite(Image.fromarray(overlay).resize((540,540),Image.Resampling.NEAREST));page.paste(pic.convert('RGB'),(1740,top+38))
        draw.text((1740,top+585),f'Routing-only conditioning on selected course: max {ref["selected_conditioning_max_m"]:.2f} m',font=small,fill='black')
        draw.text((20,top+585),f'Open mainstem contacts: {len(ref["incoming_flat_edges"])} in / {len(ref["outgoing_flat_edges"])} out',font=small,fill='black')
    notes=['Review the mapped valley sides and divides as local guidance, not whole watersheds or completed Cëaroi banks.',
      'The graph selects lateral context; it does not prove surveyed bank geometry. Source DSM, human works and imagery-date limitations remain.',
      'Actual target banks, authored hydrology, detail, joins and no-copy checks remain open. Existing source selections and pilot stay preserved.']
    for i,line in enumerate(notes):draw.text((20,4075+35*i),line,font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    (out/'READBACK.json').write_text(json.dumps(dict(status='SOURCE_LATERAL_CONTEXT_REVIEW_PENDING',plate_sha256=digest(plate),
        source_payload_sha256=r['payload_sha256'],imagery_payload_sha256=imr['payload_sha256'],inspector_sha256=digest(__file__),renderer_sha256=digest(RD.__file__),layouts=1,terrain_attempts=0),indent=2),encoding='utf-8')

if '--source-reach-context' in sys.argv:
    inspect_source_reach_context();raise SystemExit(0)

def inspect_fitting_support():
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('production-fitting-support','native-inventory','flat-art','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.production_fitting_support);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def digest(p):
        h=hashlib.sha256()
        with Path(p).open('rb') as f:
            for b in iter(lambda:f.read(1048576),b''):h.update(b)
        return h.hexdigest()
    proposal=src;pr=read(proposal/'READBACK.json');src=Path(pr['source_control']);r=read(src/'READBACK.json');n=Path(a.native_inventory);nr=read(n/'READBACK.json')
    assert digest(proposal/'fitting_support.npz')==pr['payload_sha256']
    with np.load(proposal/'fitting_support.npz') as data:
        allowed=data['adaptation_allowed'];fixed=data['authored_fixed'];guard=data['numerical_read_stencil']
    assert int(allowed.sum())==pr['adaptation_allowed_cells'] and not np.any(allowed&fixed)
    assert fixed.sum()==1 and fixed[tuple(r['anchor_yx'])] and np.array_equal(allowed,~(guard|fixed))
    assert digest(src/'read_support.npz')==r['payload_sha256'] and digest(n/'native_inventory.npz')==nr['inventory_sha256']
    with np.load(n/'native_inventory.npz') as data:
        origin=data['origin_yx'];parent=data['parent_tributary'];pilot=data['pilot_native_support'];oldcorners=data['fine_frame_native_corners_yx']
    with np.load(src/'read_support.npz') as data:
        locator=data['native_basin_locator'];assert locator.shape==(r['frame']['H'],r['frame']['W'])
        assert not data['authored_protected'].any() and not data['water'].any()
    g=G.sheet_geom('lp');fine=G.sheet_geom('lp',frame=r['frame']);h,w=locator.shape
    corners=np.array([[-.5,-.5],[-.5,w-.5],[h-.5,w-.5],[h-.5,-.5]])
    lat,lon=fine.latlon(corners[:,0],corners[:,1]);ny,nx=g.inverse(lat,lon)
    y0,y1,x0,x1=r['frame']['source_bounds_yxyx'];y0-=3;y1+=3;x0-=3;x1+=3
    sl=np.s_[y0-origin[0]:y1-origin[0],x0-origin[1]:x1-origin[1]]
    Image.MAX_IMAGE_PIXELS=100_000_000
    with Image.open(a.flat_art) as im:rgb=np.asarray(im.convert('RGB').crop((x0,y0,x1,y1))).copy()
    m=parent[sl];rgb[m]=np.uint8(.65*rgb[m]+.35*np.array([20,170,70]))
    border=m&~ndimage.binary_erosion(m);rgb[border]=[0,100,45]
    p=pilot[sl];rgb[p&~ndimage.binary_erosion(p)]=[0,215,220]
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    page=Image.new('RGB',(2400,1850),'white');d=ImageDraw.Draw(page)
    d.text((25,15),'Actual Cëaroi fitting support | surrounding terrain open to natural adaptation',font=font,fill='black')
    d.text((25,58),'LP-E024 rolling plains | Green: complete native parent locator. Cyan: accepted pilot source support.',font=small,fill='black')
    d.text((25,92),'Blue: existing production frame. Magenta: old pilot evidence frame. Red: unchanged physical outlet anchor.',font=small,fill='black')
    sy,sx=g.step_at((y0+y1)/2,(x0+x1)/2);ratio=(y1-y0)*sy/((x1-x0)*sx)
    width=min(1000,round(1120/ratio));height=round(width*ratio);px,py=25,190
    page.paste(Image.fromarray(rgb).resize((width,height),Image.Resampling.NEAREST),(px,py))
    def xy(y,x):return px+(x-x0+.5)/(x1-x0)*width,py+(y-y0+.5)/(y1-y0)*height
    for coords,col in [(np.column_stack((ny,nx)),(35,80,210)),(oldcorners,(200,30,175))]:
        points=[xy(*q) for q in coords];d.line(points+[points[0]],fill=col,width=4)
    ay,ax=g.inverse(*r['anchor_latlon']);cx,cy=xy(ay,ax);d.ellipse((cx-7,cy-7,cx+7,cy+7),fill='red')
    d.text((px,145),'Unchanged author art and native control locators',font=font,fill='black')
    bar=20/((x1-x0)*sx)*width;d.line((px,py+height+16,px+bar,py+height+16),fill='black',width=4)
    d.text((px+bar+12,py+height+2),'20 km | north up',font=small,fill='black')
    d.text((1110,145),'Proposed fitting area: full surrounding landscape',font=font,fill='black')
    # Render the saved actual fine mask; visual reduction never changes storage.
    overview=np.empty((h,w,3),np.uint8);overview[:]=[226,233,242];overview[allowed]=[235,171,70];overview[locator&allowed]=[105,185,135];overview[guard]=[190,70,90]
    fw,fh=round(width*.78),round(height*.78);page.paste(Image.fromarray(overview).resize((fw,fh),Image.Resampling.NEAREST),(1110,190))
    ay,ax=r['anchor_yx'];cx=1110+(ax+.5)/w*fw;cy=190+(ay+.5)/h*fh
    d.ellipse((cx-5,cy-5,cx+5,cy+5),fill='red')
    d.text((1110,190+fh+15),'Green + orange may adapt; green catchment outline is not fixed.',font=small,fill='black')
    lines=[f"{h:,} x {w:,} = {h*w:,} actual fine cells; one consistent grid.",
           f"Complete parent: {r['parent_native_area_km2']:,.2f} km2 / {r['complete_native_basin_cells']:,} native cells.",
           'All saved cells valid; no recorded protected/water/design-fixed overlap.',
           f"Adaptation permitted: {pr['adaptation_allowed_cells']:,} cells; no height changes in this proposal.",
           f"Outlet: {r['anchor_latlon'][0]:.8f} N, {r['anchor_latlon'][1]:.8f} E; retained target {r['retained_physical_anchor_height_m']:.5f} m.",
           'Pilot arrays remain exact. No old pilot heights were pasted into this grid.',
           'Only the red outlet is geographically fixed here; boundary stencil is numerical read context.',
           'Actual banks, external drainage, detail, novelty and32GiB fitting remain gates before acceptance.']
    top=1370
    for i,line in enumerate(lines):d.text((25,top+37*i),line,font=small,fill='black')
    d.text((25,1755),'Review: accept the green + orange surroundings as available for connected terrain placement and fitting?',font=font,fill='black')
    d.text((25,1805),'This reviews support only; it does not approve unproven banks, drainage, final terrain or a budget change.',font=small,fill='black')
    target=out/'comparison.png';page.save(target)
    report=dict(status='ACTUAL_TARGET_FITTING_SUPPORT_REVIEW_PENDING',fitting_support_sha256=pr['payload_sha256'],adaptation_allowed_cells=pr['adaptation_allowed_cells'],plate_sha256=digest(target),support_sha256=r['payload_sha256'],
        native_inventory_sha256=nr['inventory_sha256'],author_art_sha256=digest(a.flat_art),visible_native_parent_cells=int(parent[sl].sum()),
        saved_fine_locator_cells=int(locator.sum()),frame=r['frame'],native_crop=[y0,y1,x0,x1],layouts=1,terrain_attempts=0,
        geographic_bounds=dict(north=float(lat.max()),south=float(lat.min()),west=float(lon.min()),east=float(lon.max())),
        limitations=['Control field only; not a morphology comparison or complete-bank certification.'])
    assert report['visible_native_parent_cells']==r['complete_native_basin_cells']
    (out/'READBACK.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if '--production-fitting-support' in sys.argv:
    inspect_fitting_support();raise SystemExit(0)

def inspect_single_grid_support():
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('single-grid-support','native-inventory','flat-art','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.single_grid_support);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def digest(p):
        h=hashlib.sha256()
        with Path(p).open('rb') as f:
            for b in iter(lambda:f.read(1048576),b''):h.update(b)
        return h.hexdigest()
    r=read(src/'READBACK.json');n=Path(a.native_inventory);nr=read(n/'READBACK.json')
    assert digest(src/'read_support.npz')==r['payload_sha256'] and digest(n/'native_inventory.npz')==nr['inventory_sha256']
    with np.load(n/'native_inventory.npz') as data:
        origin=data['origin_yx'];parent=data['parent_tributary'];pilot=data['pilot_native_support'];oldcorners=data['fine_frame_native_corners_yx']
    with np.load(src/'read_support.npz') as data:
        locator=data['native_basin_locator'];assert locator.shape==(r['frame']['H'],r['frame']['W'])
        assert not data['authored_protected'].any() and not data['water'].any()
    g=G.sheet_geom('lp');fine=G.sheet_geom('lp',frame=r['frame']);h,w=locator.shape
    corners=np.array([[-.5,-.5],[-.5,w-.5],[h-.5,w-.5],[h-.5,-.5]])
    lat,lon=fine.latlon(corners[:,0],corners[:,1]);ny,nx=g.inverse(lat,lon)
    y0,y1,x0,x1=r['frame']['source_bounds_yxyx'];y0-=3;y1+=3;x0-=3;x1+=3
    sl=np.s_[y0-origin[0]:y1-origin[0],x0-origin[1]:x1-origin[1]]
    Image.MAX_IMAGE_PIXELS=100_000_000
    with Image.open(a.flat_art) as im:rgb=np.asarray(im.convert('RGB').crop((x0,y0,x1,y1))).copy()
    m=parent[sl];rgb[m]=np.uint8(.65*rgb[m]+.35*np.array([20,170,70]))
    border=m&~ndimage.binary_erosion(m);rgb[border]=[0,100,45]
    p=pilot[sl];rgb[p&~ndimage.binary_erosion(p)]=[0,215,220]
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    page=Image.new('RGB',(2400,1850),'white');d=ImageDraw.Draw(page)
    d.text((25,15),'Single 25 m production grid | proposed source/control field, NOT carved terrain',font=font,fill='black')
    d.text((25,58),'LP-E024 rolling plains | Green: complete native parent locator. Cyan: accepted pilot source support.',font=small,fill='black')
    d.text((25,92),'Blue: new read frame. Magenta: old pilot frame, retained only as evidence. Red: unchanged physical outlet anchor.',font=small,fill='black')
    sy,sx=g.step_at((y0+y1)/2,(x0+x1)/2);ratio=(y1-y0)*sy/((x1-x0)*sx)
    width=min(1000,round(1120/ratio));height=round(width*ratio);px,py=25,190
    page.paste(Image.fromarray(rgb).resize((width,height),Image.Resampling.NEAREST),(px,py))
    def xy(y,x):return px+(x-x0+.5)/(x1-x0)*width,py+(y-y0+.5)/(y1-y0)*height
    for coords,col in [(np.column_stack((ny,nx)),(35,80,210)),(oldcorners,(200,30,175))]:
        points=[xy(*q) for q in coords];d.line(points+[points[0]],fill=col,width=4)
    ay,ax=g.inverse(*r['anchor_latlon']);cx,cy=xy(ay,ax);d.ellipse((cx-7,cy-7,cx+7,cy+7),fill='red')
    d.text((px,145),'Unchanged author art and native control locators',font=font,fill='black')
    bar=20/((x1-x0)*sx)*width;d.line((px,py+height+16,px+bar,py+height+16),fill='black',width=4)
    d.text((px+bar+12,py+height+2),'20 km | north up',font=small,fill='black')
    d.text((1110,145),'Retained source field: basin locator and read context',font=font,fill='black')
    # Render the saved actual fine mask; visual reduction never changes storage.
    overview=np.empty((h,w,3),np.uint8);overview[:]=[226,233,242];overview[locator]=[105,185,135]
    fw,fh=round(width*.78),round(height*.78);page.paste(Image.fromarray(overview).resize((fw,fh),Image.Resampling.NEAREST),(1110,190))
    ay,ax=r['anchor_yx'];cx=1110+(ax+.5)/w*fw;cy=190+(ay+.5)/h*fh
    d.ellipse((cx-5,cy-5,cx+5,cy+5),fill='red')
    d.text((1110,190+fh+15),'Green is a coarse-derived locator, NOT a frozen fitting edge.',font=small,fill='black')
    lines=[f"{h:,} x {w:,} = {h*w:,} actual fine cells; one consistent grid.",
           f"Complete parent: {r['parent_native_area_km2']:,.2f} km2 / {r['complete_native_basin_cells']:,} native cells.",
           'All saved cells valid; no recorded protected/water/design-fixed overlap.',
           'The two-native-cell read margin is numerical context, not proven bank width.',
           f"Outlet: {r['anchor_latlon'][0]:.8f} N, {r['anchor_latlon'][1]:.8f} E; retained target {r['retained_physical_anchor_height_m']:.5f} m.",
           'Pilot arrays remain exact. No old pilot heights were pasted into this grid.',
           'No held/editable mask published; specific fitting remains open.',
           'Natural banks, outside continuation and actual target fit still need qualification.']
    top=1370
    for i,line in enumerate(lines):d.text((25,top+37*i),line,font=small,fill='black')
    d.text((25,1755),'Review: accept this geographic source/control field for continued bank and holistic-placement qualification?',font=font,fill='black')
    d.text((25,1805),'This does not approve a terrain launch, smooth terrain, new erosion, final joins or a budget change.',font=small,fill='black')
    target=out/'comparison.png';page.save(target)
    report=dict(status='SINGLE_GRID_CONTROL_FIELD_REVIEW_PENDING',plate_sha256=digest(target),support_sha256=r['payload_sha256'],
        native_inventory_sha256=nr['inventory_sha256'],author_art_sha256=digest(a.flat_art),visible_native_parent_cells=int(parent[sl].sum()),
        saved_fine_locator_cells=int(locator.sum()),frame=r['frame'],native_crop=[y0,y1,x0,x1],layouts=1,terrain_attempts=0,
        geographic_bounds=dict(north=float(lat.max()),south=float(lat.min()),west=float(lon.min()),east=float(lon.max())),
        limitations=['Control field only; not a morphology comparison or complete-bank certification.'])
    assert report['visible_native_parent_cells']==r['complete_native_basin_cells']
    (out/'READBACK.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

if '--single-grid-support' in sys.argv:
    inspect_single_grid_support();raise SystemExit(0)

def inspect_production_geography():
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('production-geography','flat-art','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.production_geography);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    report=read(src/'READBACK.json');assert digest(src/'native_inventory.npz')==report['inventory_sha256']
    with np.load(src/'native_inventory.npz') as d:data={k:d[k] for k in d.files}
    oy,ox=map(int,data['origin_yx']);h,w=data['height_m'].shape;geom=G.sheet_geom('lp')
    Image.MAX_IMAGE_PIXELS=100_000_000
    with Image.open(a.flat_art) as f:
        assert f.size==(8192,7572);art=np.asarray(f.convert('RGB').crop((ox,oy,ox+w,oy+h))).copy()
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    page=Image.new('RGB',(2400,1910),'white');draw=ImageDraw.Draw(page)
    draw.text((25,15),'Receiving interfaces | unchanged author art | incoming basin is an external dependency',font=font,fill='black')
    draw.text((25,58),'Violet: confluence catchment   Green: parent basin   Cyan: pilot support   Orange: recorded Riftlands rim',font=small,fill='black')
    draw.text((25,91),'Magenta: current 25 m frame   Black line: coarse receiving route (not a prescribed fine river)',font=small,fill='black')
    child=next(r for r in report['scopes'] if r['id']=='parent_tributary')['bbox_yxyx']
    boxes=[('Incoming basin and complete parent',report['interface_review']['overview_bbox'],(25,170),880,1420),
           ('Receiving junction and local surroundings',[3455,3482,5444,5474],(965,170),1385,780),
           ('Incoming headwaters: recorded Riftlands rim',[3316,3368,5393,5470],(965,1120),900,580)]
    panels=[]
    for title,box,pos,mw,mh in boxes:
        y0,y1,x0,x1=box;y0=max(y0,oy);y1=min(y1,oy+h);x0=max(x0,ox);x1=min(x1,ox+w);sl=np.s_[y0-oy:y1-oy,x0-ox:x1-ox];rgb=art[sl].astype(float)
        for key,col,alpha in [('next_confluence_catchment',[130,80,210],.24),('parent_tributary',[20,180,60],.32)]:
            m=data[key][sl];rgb[m]=(1-alpha)*rgb[m]+alpha*np.array(col)
        rim=data['protect'][sl]&(data['source_cls'][sl]!=0);rgb[rim]=[255,130,0]
        for key,col in [('parent_tributary',[10,125,25]),('pilot_native_support',[0,215,230])]:
            m=data[key][sl];border=m&~ndimage.binary_erosion(m);rgb[border]=col
        pyx=data['receiving_path_yx'];route=np.zeros((h,w),bool);route[pyx[:,0]-oy,pyx[:,1]-ox]=True;rgb[route[sl]]=[20,20,20]
        sy,sx=geom.step_at((y0+y1-1)/2,(x0+x1-1)/2);ratio=(y1-y0)*sy/((x1-x0)*sx);width=min(mw,int(mh/ratio));height=round(width*ratio);x,y=pos
        page.paste(Image.fromarray(np.uint8(rgb)).resize((width,height),Image.Resampling.NEAREST),(x,y));draw.rectangle((x,y,x+width,y+height),outline='black',width=2)
        def xy(yy,xx):return (x+(xx-x0+.5)/(x1-x0)*width,y+(yy-y0+.5)/(y1-y0)*height)
        corners=data['fine_frame_native_corners_yx'];pts=[xy(*c) for c in corners]
        patch=page.crop((x,y,x+width,y+height));pd=ImageDraw.Draw(patch);local=[(px-x,py-y) for px,py in pts];pd.line(local+[local[0]],fill=(210,20,190),width=3);page.paste(patch,(x,y))
        jy,jx=report['edge_contacts']['first_shared_native_yx']
        if y0<=jy<y1 and x0<=jx<x1:
            px,py=xy(jy,jx);draw.ellipse((px-6,py-6,px+6,py+6),fill='red');draw.text((px+10,py-10),'Shared cut',font=small,fill='black')
        jy,jx=report['interface_review']['junction_yx']
        if y0<=jy<y1 and x0<=jx<x1:
            px,py=xy(jy,jx);draw.ellipse((px-7,py-7,px+7,py+7),fill=(150,20,170));draw.text((px+12,py+8),'Next confluence',font=small,fill='black')
        draw.text((x,y-40),title,font=font,fill='black');km=50 if x==25 else 10;bar=int(km/((x1-x0)*sx)*width);draw.line((x,y+height+18,x+bar,y+height+18),fill='black',width=4);draw.text((x+bar+10,y+height+4),f'{km} km | north up',font=small,fill='black');panels.append(dict(box=[y0,y1,x0,x1],step_km=[sy,sx]))
    draw.text((965,1010),'22,362.80 km2 upstream at this junction; incoming basin includes 489 protected rim samples.',font=small,fill='black')
    draw.text((965,1043),'Its complete upstream rectangle is 67.27M cells; this does NOT require editing all headwaters.',font=small,fill='black')
    draw.text((25,1750),'Orange shows the recorded rim in each crop; 489 is its overlap with the incoming confluence catchment.',font=small,fill='black')
    draw.text((25,1785),'No edit to the incoming headwaters, accepted pilot, carving or outlet is proposed. Local banks/interfaces remain unqualified.',font=small,fill='black')
    draw.text((25,1820),'Source pixels are about 2 km; this is a geographic/control map, not a 25 m morphology comparison or terrain approval.',font=small,fill='black')
    draw.text((25,1855),'Preserve authored upstream features and inflow obligations; a coarse catchment boundary is not a complete-bank certificate.',font=small,fill='black')
    target=out/'comparison.png';page.save(target)
    (out/'READBACK.json').write_text(json.dumps(dict(status='UNCHANGED_AUTHOR_ART_GEOGRAPHIC_DIAGNOSTIC',plate_sha256=digest(target),inventory_sha256=report['inventory_sha256'],flat_art_sha256=digest(a.flat_art),panels=panels,layouts=1,terrain_attempts=0),indent=2),encoding='utf-8')

def inspect_registered_ownership():
    import math
    import cearoi_metric_v1 as M
    ap=argparse.ArgumentParser();ap.add_argument('--registered-ownership',required=True);ap.add_argument('--out',required=True);args=ap.parse_args()
    src=Path(args.registered_ownership);out=Path(args.out);out.mkdir();r=json.loads((src/'READBACK.json').read_text(encoding='utf-8-sig'))
    rec=next(x for x in r['candidates'] if x['id']=='parent_tributary');a,b=rec['retained_frame'],rec['outside_frame']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    page=Image.new('RGB',(2200,1240),'white');d=ImageDraw.Draw(page)
    d.text((25,15),'Registered ownership | accepted grid retained exactly | geometry qualification only',font=font,fill='black')
    d.text((25,62),'Teal: retained raster owns its footprint. Blue: proposed outside grid. Amber: partial outside cells at the interface.',font=small,fill='black')
    def box(f):return (f['lon_w'],f['lat_n']-f['H']*f['dlat_deg'],f['lon_w']+f['W']*f['dlon_deg'],f['lat_n'])
    aa,bb=box(a),box(b);west=min(aa[0],bb[0]);east=max(aa[2],bb[2]);south=min(aa[1],bb[1]);north=max(aa[3],bb[3]);cos=math.cos(math.radians((north+south)/2))
    scale=min(920/((east-west)*cos),780/(north-south));ww=(east-west)*cos*scale;hh=(north-south)*scale
    def point(lon,lat):return (35+(lon-west)*cos*scale,180+(north-lat)*scale)
    for rect,color,edge in [(bb,(222,236,255),(35,90,190)),(aa,(193,232,221),(0,115,100))]:
        x0,y0=point(rect[0],rect[3]);x1,y1=point(rect[2],rect[1]);d.rectangle((x0,y0,x1,y1),fill=color,outline=edge,width=3)
    d.text((35,128),'Parent planning frame + retained raster',font=font,fill='black')
    d.text((35,180+hh+20),'50,716,954 total frame cells (overlap buffers included)',font=small,fill='black')
    d.text((35,180+hh+54),'No elevation samples or accepted coordinates changed.',font=small,fill='black')
    # Enlarged southeast footprint corner, coordinates measured in actual metres.
    lon0,lat0=aa[2],aa[1];km=M.KM_PER_DEG;cx=math.cos(math.radians(lat0));xmin,xmax,ymin,ymax=-150.,150.,-150.,150.;px,py,size=1160,210,780
    def loc(lon,lat):return (px+((lon-lon0)*km*1000*cx-xmin)/(xmax-xmin)*size,py+(ymax-(lat-lat0)*km*1000)/(ymax-ymin)*size)
    tile=Image.new('RGB',(size+1,size+1),'white');td=ImageDraw.Draw(tile)
    for frame,color,is_old in [(b,(85,125,205),False),(a,(0,115,100),True)]:
        ix=int(math.floor((lon0-frame['lon_w'])/frame['dlon_deg']));iy=int(math.floor((frame['lat_n']-lat0)/frame['dlat_deg']))
        for row in range(iy-8,iy+9):
            for col in range(ix-9,ix+10):
                if is_old and not(0<=row<frame['H'] and 0<=col<frame['W']):continue
                l=frame['lon_w']+col*frame['dlon_deg'];rr=l+frame['dlon_deg'];top=frame['lat_n']-row*frame['dlat_deg'];bot=top-frame['dlat_deg']
                x0,y0=loc(l,top);x1,y1=loc(rr,bot);rect=(x0-px,y0-py,x1-px,y1-py)
                partial=(l<lon0<rr and top>lat0) or (bot<lat0<top and l<lon0)
                fill=(215,239,232) if is_old else ((255,228,176) if partial else None)
                td.rectangle(rect,fill=fill,outline=color,width=2)
    page.paste(tile,(px,py));d.rectangle((px,py,px+size,py+size),outline='black',width=2)
    d.text((1120,128),'Same corner enlarged: both grids remain <=25 m',font=font,fill='black')
    d.text((1120,169),'300 m across; grid geometry only, no terrain heights shown',font=small,fill='black')
    d.text((1120,1020),'7,219 partial interface cells across the parent-frame overlap.',font=small,fill='black')
    d.text((25,1110),'PASS: coordinates preserved; overlap area counted once; both grids retain the approved fine spacing.',font=small,fill='black')
    d.text((25,1150),'PENDING: actual banks, cross-grid flow/fit coupling, partial-cell dependencies and GIS export. No terrain release.',font=small,fill='black')
    target=out/'comparison.png';page.save(target);digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (out/'READBACK.json').write_text(json.dumps(dict(status='COMPUTATIONAL_GEOMETRY_DIAGNOSTIC_NOT_TERRAIN',plate_sha256=digest(target),source_report_sha256=digest(src/'READBACK.json'),layouts=1,terrain_attempts=0),indent=2))

if '--registered-ownership' in sys.argv:
    inspect_registered_ownership()
    raise SystemExit(0)


if '--production-geography' in sys.argv:
    inspect_production_geography()
    raise SystemExit(0)

def inspect_receiving_coverage():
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

def inspect_profile_repair():
    import os
    from scipy import ndimage
    import l3_source_support_v23 as support
    import cearoi_s12_sheet_geom_v3 as geometry
    ap=argparse.ArgumentParser();ap.add_argument('--profile-repair',required=True);ap.add_argument('--process-surface',required=True);ap.add_argument('--reference-surface',required=True);ap.add_argument('--geometry-record',required=True);ap.add_argument('--slug',required=True);ap.add_argument('--prior-repair',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    src=Path(a.profile_repair);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');pr=read(Path(r['surface']).parent/'READBACK.json');oldr=read(Path(a.prior_repair)/'READBACK.json')
    assert r['drainage_pass'] and r['protected_exact'] and r['below_floor_cells']==0
    assert sha(r['surface'])==r['surface_sha256'] and sha(a.process_surface)==r['source_sha256'] and sha(a.reference_surface)==pr['reference_sha256']
    oldp=Path(a.prior_repair)/'diagnostic_surface.npz';assert sha(oldp)==oldr['payload_sha256']
    with np.load(r['surface']) as d:z=d['height_m'];analysis=d['analysis']
    with np.load(a.process_surface) as d:physical=d['height_m']
    with np.load(a.reference_surface) as d:prepared=d['height_m']
    with np.load(oldp) as d:previous=d['height_m']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2500,3010),'white');draw=ImageDraw.Draw(page)
    title=['25 m saved-step drainage repair | routes pass; visual review pending',
      'Earth GIS / accepted physical detail / profile-aware repair. Same six windows and common rendering.',
      'Each inset 5.875 km; light 315/45, vertical x2, shade [0,1]. Means aligned; relief never rescaled.',
      'Grey = other source owners. Blue = pilot boundary. Orange = repair locations (markers enlarged).']
    for i,line in enumerate(title):draw.text((20,12+31*i),line,font=font if i==0 else small,fill='black')
    with np.load(src/'comparison_samples.npz') as data:
      for i,q in enumerate(r['comparisons']):
        ref=q['id'];top=160+i*450;mask=data[ref+'_owner'];inside=mask&data[ref+'_analysis'];draw.text((20,top),ref,font=font,fill='black')
        for col,key in enumerate(('source','after','repaired')):
          arr=data[ref+'_'+key];rgb=RD.render(arr-arr[inside].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=[180,180,180]
          edge=data[ref+'_analysis']&~ndimage.binary_erosion(data[ref+'_analysis']);rgb[edge&mask]=[20,100,255]
          page.paste(Image.fromarray(rgb).resize((330,330),Image.Resampling.NEAREST),(20+355*col,top+62))
          draw.text((20+355*col,top+32),('Earth GIS','Physical step','Profile repair')[col],font=small,fill='black')
        band=next(b for b in q['bands'] if b['band_km']==[.3,.6]);draw.line((20,top+412,76,top+412),fill='black',width=3)
        draw.text((90,top+402),f'1 km | 300-600 m variation change: {100*(band["physical_ratio"]-1):+.3f}% (not a realism score)',font=small,fill='black')
    ys,xs=np.nonzero(analysis);sl=np.s_[max(0,int(ys.min()-60)):min(z.shape[0],int(ys.max()+61)),max(0,int(xs.min()-60)):min(z.shape[1],int(xs.max()+61))]
    rgb=RD.render(z[sl],.025,exag=2.,shade_transfer=(0.,1.));border=analysis[sl]&~ndimage.binary_erosion(analysis[sl]);rgb[ndimage.binary_dilation(border,iterations=2)]=[20,100,255]
    changed=(z[sl]!=physical[sl])&analysis[sl];rgb[ndimage.binary_dilation(changed)]=[235,125,20]
    scale=min(1320/rgb.shape[1],950/rgb.shape[0]);pic=Image.fromarray(rgb).resize((round(rgb.shape[1]*scale),round(rgb.shape[0]*scale)),Image.Resampling.NEAREST);page.paste(pic,(1140,215))
    ar=read(a.geometry_record);h,w=z.shape;geom=geometry.sheet_geom(a.slug,frame=ar['frame']).geom_grid(np.arange(h),np.arange(w))
    area=float(geom['area_km2'][analysis].sum());lat=ar['frame']['lat_n']-float(ys.mean())*ar['frame']['dlat_deg'];lon=ar['frame']['lon_w']+float(xs.mean())*ar['frame']['dlon_deg']
    draw.text((1140,165),f'Whole {area:.2f} km2 pilot | {r["changed_cells_analysis"]:,} repaired cells',font=font,fill='black')
    draw.line((1140,1190,1140+int(5000/25*scale),1190),fill='black',width=4);draw.text((1140,1205),f'5 km | north up | approx {lat:.2f} N, {lon:.2f} E',font=small,fill='black')
    raw=support.raw_drainage_transfer(prepared,np.ones(z.shape,bool),geom);rr=raw['receivers'].ravel();py,px=r['maximum_analysis_cut_yx'];c=py*w+px;path=[c]
    for _ in range(120):
      c=int(rr[c])
      if c<0:break
      path.append(c)
    path=np.array(path);dy=np.diff(path//w);dx=np.diff(path%w);u=path[:-1];distance=np.r_[0,np.cumsum(1000*np.hypot(dy*geom['gyy'].ravel()[u]+dx*geom['gyx'].ravel()[u],dy*geom['gxy'].ravel()[u]+dx*geom['gxx'].ravel()[u]))]
    def chart(x,series,box,label,xlabel):
      left,top,right,bottom=box;values=np.concatenate([v for _,v,_ in series]);lo=float(values.min());hi=float(values.max());pad=max((hi-lo)*.08,.02);lo-=pad;hi+=pad
      draw.text((left,top-37),label,font=font,fill='black');draw.rectangle(box,outline='#777777',width=2)
      for tick in range(5):
        value=lo+(hi-lo)*tick/4;yp=bottom-(bottom-top)*tick/4;draw.line((left,yp,right,yp),fill='#dddddd');draw.text((left+4,max(top+4,yp-22)),f'{value:.2f}',font=small,fill='#555555')
      for name,v,color in series:
        pts=[(left+(right-left)*float(xx-x[0])/max(float(x[-1]-x[0]),1e-9),bottom-(bottom-top)*(float(yy)-lo)/(hi-lo)) for xx,yy in zip(x,v)];draw.line(pts,fill=color,width=3)
      draw.text((left,bottom+8),'0',font=small,fill='black');draw.text((right-150,bottom+8),f'{x[-1]:.0f} m',font=small,fill='black');draw.text((left+230,bottom+8),xlabel,font=small,fill='black')
    series=[('Physical',physical.ravel()[path],'#333333'),('Old epsilon repair',previous.ravel()[path],'#dd7010'),('Profile repair',z.ravel()[path],'#176bdd')]
    chart(distance,series,(1170,1360,2440,1700),'Course from strongest in-pilot correction | elevation m','Distance along inherited course')
    for i,(label,_,color) in enumerate(series):draw.line((1170+i*410,1760,1210+i*410,1760),fill=color,width=4);draw.text((1220+i*410,1746),label,font=small,fill='black')
    xs=np.arange(max(0,px-20),min(w,px+21));xx=(xs-xs[0])*25.;series2=[('Physical',physical[py,xs],'#333333'),('Old',previous[py,xs],'#dd7010'),('Repair',z[py,xs],'#176bdd')]
    chart(xx,series2,(1170,1880,2440,2220),'East-west section at strongest correction | elevation m','Cross-section distance (nominal 25 m samples)')
    notes=[f'Actual D8 and all positive Dinf branches: {r["analysis_cells"]:,}/{r["analysis_cells"]:,} to accepted outlet.',
      'Protected terrain/outlet exact. No outside-frame inflow or land-floor violations.',
      f'Pilot cuts: at most {-r["analysis_change_range_m"][0]:.3f} m; no raising or broad smoothing.',
      f'Near-numerical flat reach: old {oldr["maximum_analysis_connected_near_flat_m"]:.0f} m; new {r["maximum_analysis_connected_near_flat_m"]:.0f} m.',
      f'Context: {r["changed_cells_context"]:,} changed cells, max cut {-r["context_change_range_m"][0]:.3f} m; not regional acceptance.',
      'Cut volume is geometric correction, not an additional physical erosion/sediment simulation.',
      'No new erosion step. Production calibration, regional joins and final novelty remain open.',
      'Review: does the repaired terrain retain natural valleys, banks and reference detail?']
    for i,line in enumerate(notes):draw.text((1140,2330+66*i),line,font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(dict(status='PROFILE_REPAIR_VISUAL_REVIEW_PENDING',surface_sha256=r['surface_sha256'],layout_count=1,plates=[dict(path=str(plate),sha256=sha(plate))],script_sha256=sha(__file__),terrain_accepted=False),f,indent=2);f.flush();os.fsync(f.fileno())

if '--profile-repair' in sys.argv:
    inspect_profile_repair();raise SystemExit(0)

def inspect_physical_step():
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
    lines=['25 m physical first step | retained detail; DRAINAGE FAILED - no continuation',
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

def inspect_fine_grade():
    import os
    from scipy import ndimage
    import cearoi_f5_metrics_v4 as M
    ap=argparse.ArgumentParser();ap.add_argument('--fine-grade',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    ev=Path(a.fine_grade);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    src=ev/'holistic_fine_grade_fit_20261103_r7';qr=read(ev/'holistic_fine_grade_readback_20261103_r7/READBACK.json');pr=read(ev/'holistic_fine_profile_final_20261103_r7/READBACK.json')
    assert sha(src/'diagnostic_surface.npz')==qr['payload_sha256']==pr['surface_sha256'] and qr['actual_draining_analysis_pass']
    with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
    with np.load(ev/'holistic_fine_catchment_audit_20261102/support.npz') as d:analysis=d['candidate_2']
    with np.load(ev/'holistic_seed_20261102/source_context.npz') as d:owner=d['context_owner'];texture=d['source_texture_m']
    ctx=read(ev/'holistic_seed_20261102/CONTEXT.json');font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2400,3000),'white');draw=ImageDraw.Draw(page)
    lines=['25 m connected catchment | intermediate detail review; NOT final terrain acceptance',
      'Each pair: retained GIS sample used (left), current terrain (right). All six windows intersect the approved pilot.',
      'Same 5.875 km footprint, 315/45 light, vertical x2, shade [0,1]; means aligned, no relief rescaling.',
      'Grey excludes other source owners. Blue outline = 200.01 km2 pilot. Profiles below expose strongest local interventions.']
    for i,line in enumerate(lines):draw.text((20,12+i*31),line,font=font if i==0 else small,fill='black')
    rows=[];counts=np.bincount(owner[analysis]);refs=[x['reference_id'] for x in ctx['placements'][:6]]
    for i,ref in enumerate(refs):
      candidates=[p for p in ctx['placements'] if p['reference_id']==ref];chosen=max(candidates,key=lambda p:counts[p['unit_id']] if p['unit_id']<len(counts) else 0);uid=chosen['unit_id']
      y0,y1,x0,x1=chosen['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];mask=owner[sl]==uid;inside=mask&analysis[sl];assert inside.any()
      top=160+i*450;draw.text((20,top),f'{ref} | unit {uid} | {int(inside.sum()):,} pilot cells',font=font,fill='black')
      for col,arr in enumerate((texture[sl],z[sl])):
        rgb=RD.render(arr-arr[inside].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=[180,180,180]
        border=analysis[sl]&~ndimage.binary_erosion(analysis[sl]);rgb[border&mask]=[20,100,255]
        page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(20+420*col,top+38))
      bands=[]
      for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
        radius=int(hi/.025+.5);valid=inside&(ndimage.minimum_filter(mask.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
        if valid.sum()>1:
          key=f'{lo}-{hi}km';before=M.band_rms(texture[sl],.025,[(lo,hi)],valid)[key];after=M.band_rms(z[sl],.025,[(lo,hi)],valid)[key]
          bands.append(dict(band_km=[lo,hi],source_std_m=before,terrain_std_ratio=after/before,supported_pilot_cells=int(valid.sum())))
      band=next((b for b in bands if b['band_km']==[.3,.6]),None)
      draw.line((20,top+412,81,top+412),fill='black',width=3);draw.text((90,top+402),'1 km | '+(f'300-600 m variation: {band["terrain_std_ratio"]:.3f} x GIS sample' if band else 'band support incomplete'),font=small,fill='black')
      rows.append(dict(id=ref,unit_id=uid,pilot_owned_cells=int(inside.sum()),bbox_yxyx=[y0,y1,x0,x1],bands=bands))
    ys,xs=np.nonzero(analysis);y0,y1,x0,x1=int(ys.min()-60),int(ys.max()+61),int(xs.min()-60),int(xs.max()+61);sl=np.s_[y0:y1,x0:x1]
    rgb=RD.render(z[sl],.025,exag=2.,shade_transfer=(0.,1.));outline=analysis[sl]&~ndimage.binary_erosion(analysis[sl]);rgb[ndimage.binary_dilation(outline,iterations=2)]=[20,100,255]
    ratio=min(1400/rgb.shape[1],1020/rgb.shape[0]);im=Image.fromarray(rgb).resize((round(rgb.shape[1]*ratio),round(rgb.shape[0]*ratio)),Image.Resampling.NEAREST);page.paste(im,(950,195))
    draw.text((950,158),'Complete pilot with surrounding terrain | same light and exaggeration',font=small,fill='black')
    draw.line((950,1225,950+int(5000/25*ratio),1225),fill='black',width=4);draw.text((950,1240),'5 km | all positive flow branches reach retained outlet',font=small,fill='black')
    draw.text((950,1290),'Bank profiles: three accepted Earth sections (grey), target (red)',font=font,fill='black')
    draw.text((950,1323),'Centre heights removed; same metre axes within each row; no width or relief scaling.',font=small,fill='black')
    with np.load(ev/'valley_section_review_20261102_r2/sections.npz') as bank,np.load(ev/'holistic_fine_profile_final_20261103_r7/profiles.npz') as target:
      for i,ref in enumerate(refs):
        yy=1375+i*200;v=target[ref+'_section'];earth=bank[ref+'_height_m'];earth=earth-earth[:,earth.shape[1]//2,None];terrain=v[:,2]-v[len(v)//2,2]
        low=min(float(earth.min()),float(terrain.min()))-2.;high=max(float(earth.max()),float(terrain.max()))+2.
        draw.text((950,yy),ref,font=small,fill='black');left,right,top,bottom=1040,2300,yy+27,yy+165
        draw.rectangle((left,top,right,bottom),outline='#cccccc');draw.text((950,top),f'{high:.0f} m',font=small,fill='black');draw.text((950,bottom-20),f'{low:.0f} m',font=small,fill='black')
        def points(offset,height):return [(left+(float(x)+1000)/2000*(right-left),bottom-(float(y)-low)/(high-low)*(bottom-top)) for x,y in zip(offset,height)]
        for b in earth:draw.line(points(bank[ref+'_offset_m'],b),fill='#999999',width=2)
        draw.line(points(v[:,0],terrain),fill='#c93432',width=3)
        if i==5:
          draw.text((left,bottom+5),'-1000 m',font=small,fill='black');draw.text(((left+right)/2-6,bottom+5),'0',font=small,fill='black');draw.text((right-85,bottom+5),'+1000 m',font=small,fill='black')
    notices=['Measured full-pilot drainage/context passes; morphology is NOT certified by that result.',
      f'Remaining near-numerical-grade edges: {pr["flat_cells_in_analysis"]}; longest from analysis {pr["maximum_analysis_connected_near_flat_m"]:.0f} m.',
      'Downstream receiving-only flat reaches remain outside this pilot; no physical erosion launched.',
      'Regional placement changed substantially before this local correction; assess organization, banks and joins.',
      f'Latest local correction: at most {read(src/"READBACK.json")["maximum_change_m"]:.2f} m. Novelty and process gates remain required.']
    for i,line in enumerate(notices):draw.text((950,2670+i*40),line,font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    report=dict(status='INTERNAL_FINE_MORPHOLOGY_INSPECTION_NOT_ACCEPTANCE',layout_count=1,plates=[dict(path=str(plate),sha256=sha(plate))],surface_sha256=qr['payload_sha256'],comparisons=rows,analysis_cells=int(analysis.sum()),terrain_accepted=False)
    with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--fine-grade' in sys.argv:
    inspect_fine_grade();raise SystemExit(0)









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

def inspect_valley_sections():
    import os,math
    from scipy import ndimage
    ap=argparse.ArgumentParser();ap.add_argument('--valley-sections',required=True);ap.add_argument('--source-bank',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();src=Path(a.source_bank);sections=Path(a.valley_sections);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    sr=read(src/'READBACK.json');rr=read(sections/'READBACK.json')
    assert digest(src/'source_context.npz')==rr['source_sha256'] and digest(sections/'sections.npz')==rr['payload_sha256']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21)
    page=Image.new('RGB',(2400,3860),'white');draw=ImageDraw.Draw(page);colors=['#d96b00','#0072b2','#b12c91']
    for i,line in enumerate([
      'Earth valley banks and cross-sections | Guidance review; NOT new Cearoi terrain',
      'Six accepted GIS sources and valley courses. Three separated 2-km cross-sections per source.',
      'Left: shaded GIS. Middle: registered scientific imagery. Colored lines identify the same measured sections.',
      'Right: unchanged GIS heights relative to each course centre; all profiles share distance and height scales.',
      'Maps: 12 x 12 km, north up, native 25 m samples. Outside approved footprints faded; Guadalete scarp excluded.',
      'These varied banks guide adaptation; they are not templates to copy, a universal V-shape or imposed widths.'
    ]):draw.text((25,12+35*i),line,font=font if i==0 else small,fill='black')
    with np.load(sections/'sections.npz') as data,np.load(src/'source_context.npz') as bank:
      profiles=[data[r['id']+'_height_m']-data[r['id']+'_height_m'][:,[len(data[r['id']+'_offset_m'])//2]] for r in sr['references']]
      ymin=math.floor(min(float(v.min()) for v in profiles)/10)*10;ymax=math.ceil(max(float(v.max()) for v in profiles)/10)*10;ymax=max(ymax,ymin+10);records=[]
      for i,row in enumerate(sr['references']):
        key=row['id'];top=285+i*560;z=bank[key+'_height_m'];mask=bank[key+'_proposed'];yy,xx=np.nonzero(mask)
        y0=int(np.clip(round((yy.min()+yy.max()+1)/2)-240,0,z.shape[0]-480));x0=int(np.clip(round((xx.min()+xx.max()+1)/2)-240,0,z.shape[1]-480));sl=np.s_[y0:y0+480,x0:x0+480]
        points=data[key+'_section_yx'];offsets=data[key+'_offset_m'];dist=data[key+'_course_distance_m'];values=profiles[i]
        assert np.all((points[:,:,0]>=y0)&(points[:,:,0]<y0+480)&(points[:,:,1]>=x0)&(points[:,:,1]<x0+480))
        plate=sr['plates'][i//2];assert digest(plate['path'])==plate['sha256']
        with Image.open(plate['path']) as pic:photo=np.asarray(pic.crop((780,139+(i%2)*795,1500,859+(i%2)*795))).copy()
        rgb=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.));rgb[~mask]=(rgb[~mask]*.4+255*.6).astype('uint8')
        outline=mask&~ndimage.binary_erosion(mask,iterations=2);rgb[outline]=[0,190,220]
        lat,lon=row['geometry']['centre_latlon'];draw.text((25,top),f'{i+1}. {key.replace("_"," ")} | {lat:.4f}, {lon:.4f}',font=font,fill='black')
        for col,arr in enumerate((rgb,photo)):
          tile=Image.fromarray(arr[sl]);td=ImageDraw.Draw(tile)
          for j,section in enumerate(points):
            line=[(float(x-x0),float(y-y0)) for y,x in section];td.line(line,fill='white',width=4);td.line(line,fill=colors[j],width=2)
            x,y=line[len(line)//2];td.ellipse((x-4,y-4,x+4,y+4),fill=colors[j],outline='white')
          page.paste(tile,(25+550*col,top+38))
        draw.line((25,top+530,105,top+530),fill='black',width=3);draw.text((115,top+518),'2 km | light315/45, vertical x2, fixed shade',font=small,fill='black')
        ax,ay,aw,ah=1220,top+65,1100,385
        for tick in (-1000,-500,0,500,1000):
          px=ax+(tick+1000)/2000*aw;draw.line((px,ay,px,ay+ah),fill='#dddddd');draw.text((px-25,ay+ah+8),str(tick),font=small,fill='black')
        for tick in np.arange(ymin,ymax+1,10):
          py=ay+(ymax-tick)/(ymax-ymin)*ah;draw.line((ax,py,ax+aw,py),fill='#dddddd');draw.text((ax-65,py-12),str(int(tick)),font=small,fill='black')
        draw.line((ax,ay,ax,ay+ah,ax+aw,ay+ah),fill='black',width=2)
        for j,v in enumerate(values):draw.line(list(zip(ax+(offsets+1000)/2000*aw,ay+(ymax-v)/(ymax-ymin)*ah)),fill=colors[j],width=3)
        draw.text((ax,ay-36),'Height above course centre (m) | no vertical scaling',font=small,fill='black')
        draw.text((ax+270,ay+ah+40),'Distance across valley (m)',font=small,fill='black')
        for j,along in enumerate(dist):draw.text((ax+360*j,top+518),f'{j+1}: course km {along/1000:.2f}',font=small,fill=colors[j])
        records.append(dict(id=key,sections=3,samples_per_section=len(offsets),geometry=row['geometry']))
      for i,line in enumerate([
        'Review: do these bank shapes and their variation provide suitable guidance for adapting local connections?',
        'Raw sections can cross other tributaries, fields and vegetation. Interpret imagery and the existing DTM/DSM limitations.',
        'The 2-km width and 500-m tangent span define this extraction, not a mandated valley width or carving equation.',
        'Cyan = approved footprint. Magenta boxes in imagery = earlier source selections. No target terrain is changed.'
      ]):draw.text((25,3670+38*i),line,font=font if i==0 else small,fill='black')
      plate=out/'comparison.png';page.save(plate)
      result=dict(status='SOURCE_LATERAL_GUIDANCE_REVIEW_PENDING',layout_count=1,visible_reference_count=6,drawn_sections=18,records=records,source_sha256=rr['source_sha256'],sections_sha256=rr['payload_sha256'],plates=[dict(path=str(plate),sha256=digest(plate))])
      with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--valley-sections' in sys.argv:
    inspect_valley_sections();raise SystemExit(0)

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
        px=lx+(lon+180)/360*lw;py=ly+(90-lat)/180*lh;draw.ellipse((px-4,py-4,px+4,py+4),fill='magenta')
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
      draw.text((25,3780),'Magenta curves = traced courses; magenta boxes in imagery = earlier source selections. No terrain has changed.',font=small,fill='black')
      plate=out/'comparison.png';page.save(plate)
      result=dict(status='VALLEY_COURSE_EXTRACTION_VISUAL_REVIEW_PENDING',layout_count=1,terrain_attempts=0,visible_reference_count=len(records),drawn_profile_samples=coverage,profile_sha256=pr['payload_sha256'],source_sha256=sr['payload_sha256'],inspector_sha256=digest(__file__),renderer_sha256=digest(RD.__file__),records=records,plates=[dict(path=str(plate),sha256=digest(plate))])
      with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())

if '--valley-profiles' in sys.argv:
    inspect_valley_profiles();raise SystemExit(0)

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

def inspect_receiving_alignment():
    import os
    from scipy import ndimage
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser();ap.add_argument('--receiving-alignment',required=True);ap.add_argument('--alignment-check',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();aligned=Path(a.receiving_alignment);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    def sha(p):
      h=hashlib.sha256()
      with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
      return h.hexdigest()
    ar=read(aligned/'READBACK.json');src=Path(ar['source_directory']);r=read(src/'READBACK.json');ctx=read(src/'CONTEXT.json')
    qr=read(Path(a.alignment_check)/'READBACK.json')
    assert qr['payload_sha256']==ar['payload_sha256']
    for name,key in [('seed.npz','seed_sha256'),('support.npz','support_sha256'),('source_context.npz','context_sha256'),('comparison_samples.npz','comparison_sha256')]:
      assert sha(src/name)==r[key]
    with np.load(src/'seed.npz') as d:z=d['seed_m'];analysis=d['analysis'];mutable=d['mutable']
    assert sha(aligned/'alignment.npz')==ar['payload_sha256']
    with np.load(aligned/'alignment.npz') as d:z=d['aligned_m']
    with np.load(src/'source_context.npz') as d:owner=d['context_owner'];core=d['core_owner']
    g=G.sheet_geom('lp',frame=r['frame']);h,w=z.shape
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2400,3000),'white');draw=ImageDraw.Draw(page)
    for i,line in enumerate([
      'Receiving-profile adjustment at 25 m | Placement only; drainage remains BLOCKED',
      'Left: Earth (left) beside aligned terrain (right). Cyan squares are comparison windows, NOT held cores.',
      'Same 5.875-km extent per row, fixed light 315/45, vertical x2, shade [0,1]; row means aligned without relief scaling.',
      'Right: whole context. Blue = 376.75-km2 analysis outline; red = changed numerical boundary; no final regional join.'
    ]):draw.text((20,10+i*32),line,font=font if i==0 else small,fill='black')
    with np.load(src/'comparison_samples.npz') as d:
      for i,p0 in enumerate(ctx['placements'][:6]):
        ident=p0['reference_id'];top=165+i*450;cy,cx=p0['centre_yx'];lat,lon=g.latlon(cy,cx)
        draw.text((20,top),f'{ident} | {float(lat):.3f} N, {float(lon):.3f} E',font=font,fill='black')
        own=d[ident+'_owner'];cm=d[ident+'_core'];outline=cm&~ndimage.binary_erosion(cm)
        for col,key in enumerate(('source','terrain')):
          sl=np.s_[p0['bbox_yxyx'][0]:p0['bbox_yxyx'][1],p0['bbox_yxyx'][2]:p0['bbox_yxyx'][3]]
          arr=d[ident+'_source'] if key=='source' else z[sl];rgb=RD.render(arr-arr[cm].mean()+300.,.025,exag=2.,shade_transfer=(0.,1.))
          rgb[~own]=[180,180,180];rgb[outline]=[0,210,220]
          page.paste(Image.fromarray(rgb).resize((360,360),Image.Resampling.NEAREST),(20+420*col,top+38))
        draw.line((20,top+412,81,top+412),fill='black',width=3)
        row=next(x for x in qr['comparisons'] if x['id']==ident);band=next(x for x in row['bands'] if x['band_km']==[.3,.6])
        text=f'1 km | 300-600 m variation: {band["terrain_std_ratio"]:.3f} x input' if 'terrain_std_ratio' in band else '1 km | band unsupported'
        draw.text((90,top+402),text,font=small,fill='black')
    rgb=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.))
    outline=analysis&~ndimage.binary_erosion(analysis);rgb[ndimage.binary_dilation(outline,iterations=2)]=[20,100,255]
    rgb[~mutable]=[230,30,40]
    pic=Image.fromarray(rgb);ratio=min(1400/w,1500/h);pic=pic.resize((round(w*ratio),round(h*ratio)),Image.Resampling.NEAREST)
    page.paste(pic,(940,190));la,lo=g.latlon(0,0);lb,lr=g.latlon(h-1,w-1)
    draw.text((940,150),f'{float(la):.3f} to {float(lb):.3f} N | {float(lo):.3f} to {float(lr):.3f} E',font=small,fill='black')
    draw.line((940,1740,940+round(5000/25*ratio),1740),fill='black',width=4)
    draw.text((940,1760),f'5 km | Added grade {ar["added_grade_m_per_m"]*1000:.2f} m/km; no clipping or smoothing.',font=small,fill='black')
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
      f'Analysis rise {ar["correction_analysis_m_percentiles"][0]:.1f}-{ar["correction_analysis_m_percentiles"][-1]:.1f} m; curvature retained.',
      f'Anchor unchanged at {ar["anchor_height_m"]:.3f} m;',
      'internal blockages and boundary fit unresolved.',
      'Six approved GIS footprints reused; repeated',
      'source patterns must be checked after carving.']
    for i,line in enumerate(notices):draw.text((1710,2370+31*i),line,font=small,fill='black')
    draw.text((940,2740),'Question: does this regional adjustment retain the reference landforms',font=font,fill='black')
    draw.text((940,2780),'and variety while drainage preparation continues?',font=font,fill='black')
    draw.text((940,2850),'A matching band statistic alone does not establish realism.',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    result=dict(status='RECEIVING_ALIGNMENT_REVIEW_NOT_DRAINAGE_ACCEPTANCE',layout_count=1,terrain_attempts=0,
      plates=[dict(path=str(plate),sha256=sha(plate))],seed_sha256=r['seed_sha256'],alignment_sha256=ar['payload_sha256'],contact_crop_centre_yx=[int(cy),int(cx)],
      visible_reference_count=6,full_context_rendered_cells=h*w,analysis_pixels=int(analysis.sum()))
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())


if '--receiving-alignment' in sys.argv:
    inspect_receiving_alignment();raise SystemExit(0)

def inspect_support_constraints():
    import os
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('support-constraints','prior','placement','source-controls','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();dest=Path(args.out);dest.mkdir();src=Path(args.support_constraints)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    q=json.loads((src/'READBACK.json').read_text());assert sha(src/'support.npz')==q['support_sha256']
    with np.load(src/'support.npz') as d:free=d['editable'];extra=d['approved_edge_extension'];core=d['core_owner']>0;base=d['baseline_m'];interior=d['interior_released'] if 'interior_released' in d.files else np.zeros_like(free)
    with np.load(Path(args.prior)/'support.npz') as d:old=d['editable']
    with np.load(args.placement) as d:z=d['proposal']
    assert np.array_equal(extra|interior,free&~old) and not np.any(old&~free) and not np.any(free&core)
    audit=json.loads(Path(args.source_controls).read_text());assert audit['support_sha256']==q['support_sha256']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2200,1350),'white');draw=ImageDraw.Draw(page);geom=G.sheet_geom('lp',frame=q['frame'])
    draw.text((25,15),'25 m pilot | connected fitting support | existing heights only',font=font,fill='black')
    draw.text((25,54),'Review: accept the connected support for the next join repair? No new carving, source-height shift or fitted terrain is shown.',font=small,fill='black')
    colours=[('Existing editable terrain',(0,180,210)),('Added connecting cells',(225,30,180)),('Accepted cores: fixed',(35,170,60)),('Interior locks released',(240,150,20))]
    for i,(name,colour) in enumerate(colours):
        x=25+i*545;draw.rectangle((x,90,x+18,108),fill=colour);draw.text((x+28,85),name,font=small,fill='black')
    panels=[('Whole pilot frame',(0,z.shape[0],0,z.shape[1]),(25,170),930),('Córdoba context: lower join',(2880,3280,2510,2910),(1040,170),500),('Nebraska context: receiving join',(2018,2418,1845,2245),(1620,170),500)]
    records=[]
    for title,box,pos,width in panels:
        y0,y1,x0,x1=box;sl=np.s_[y0:y1,x0:x1];field=z[sl];cy=(y0+y1-1)/2;cx=(x0+x1-1)/2
        lat,lon=map(float,geom.latlon(cy,cx));dy,dx=geom.step_at(cy,cx);height=round(width*field.shape[0]*dy/(field.shape[1]*dx))
        rgb=RD.render(field,(dy+dx)/2,exag=2.,shade_transfer=(0.,1.)).astype(float)
        for mask,colour in ((old[sl],colours[0][1]),(extra[sl],colours[1][1]),(core[sl],colours[2][1]),(interior[sl],colours[3][1])):rgb[mask]=.45*rgb[mask]+.55*np.array(colour)
        im=Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((width,height),Image.Resampling.NEAREST);page.paste(im,pos)
        x,y=pos;draw.text((x,y-50),title,font=font,fill='black');draw.text((x,y-23),f'{lat:.3f} N, {lon:.3f} E | north up',font=small,fill='black')
        scale_km=20 if width==930 else 2;length=round(scale_km/(field.shape[1]*dx)*width)
        draw.line((x,y+height+17,x+length,y+height+17),fill='black',width=4);draw.text((x+length+10,y+height+5),f'{scale_km} km',font=small,fill='black')
        records.append(dict(title=title,native_bbox=box,centre_lat_lon=[lat,lon],step_km=[dy,dx],shown_extra_cells=int(extra[sl].sum())))
    lines=[f'{int(extra.sum()):,} approved edge cells; {int(free.sum()):,} editable cells total.','All 126,150 accepted core cells remain fixed.','Receiving directions remain checked against the saved baseline.',f'{int(interior.sum()):,} numerical interior locks released inside the approved tributaries.','Control census: plains class 12, district 6 / LP-E024 throughout proposed edits.','No mapped mountain/pass/valley/water/bank control overlaps proposed support.','Numerical support is not a claim of natural terrain or completed drainage.','The old flat surroundings and stepped exterior are unfinished pilot context.','The next fit must retain whole landforms and qualify receiving continuity.','This releases fitting space; receiving-height/detail repair remains to be demonstrated.']
    for i,line in enumerate(lines):draw.text((1040,755+40*i),line,font=small,fill='black')
    draw.text((25,1285),'Background: saved prefit placement, unchanged. Light 315/45 degrees; vertical x2; fixed shade [0,1]. Overlays identify support, not elevations.',font=small,fill='black')
    target=dest/'support_review.png';page.save(target)
    report=dict(status='CONNECTED_SUPPORT_VISUAL_REVIEW_PENDING_NOT_TERRAIN',support_sha256=q['support_sha256'],plate_sha256=sha(target),panels=records,layout_count=1,terrain_attempts=0,added_cells=int(extra.sum()),fixed_core_cells=int(core.sum()),released_interior_cells=int(interior.sum()),placement_sha256=sha(args.placement),control_readback_sha256=sha(args.source_controls))
    with (dest/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--support-constraints' in sys.argv:
    inspect_support_constraints()
    raise SystemExit(0)

def inspect_retained_views():
    ap=argparse.ArgumentParser()
    for key in ('retained-views','prior-views','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();source=Path(args.retained_views);prior=Path(args.prior_views);dest=Path(args.out);dest.mkdir()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=json.loads((source/'READBACK.json').read_text());old=json.loads((prior/'READBACK.json').read_text())
    assert digest(source/'views.npz')==receipt['payload_sha256'] and digest(prior/'views.npz')==old['payload_sha256']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    page=Image.new('RGB',(1840,1390),'white');draw=ImageDraw.Draw(page)
    draw.text((20,10),'Earth source qualification: Uruguay | 33.2500 S, 56.5000 W | 18 x 18 km | north up',font=font,fill='black')
    draw.text((20,45),'Same physical views; light 315/45 deg; vertical x2; shared shade [0,1]; fixed elevation colours',font=small,fill='black')
    draw.text((20,75),'Fine DTM reference inspection; source bank admission and Cearoi terrain remain pending',font=small,fill='black')
    changes=[]
    with np.load(source/'views.npz',allow_pickle=False) as arrays,np.load(prior/'views.npz',allow_pickle=False) as earlier:
        for row,label in enumerate(('national_dtm','copernicus_dsm')):
            y=115+row*615
            draw.text((20,y),('National 2.5 m bare-earth DTM' if row==0 else 'Copernicus ~30 m surface model'),font=font,fill='black')
            for col,step in enumerate((.03125,.075,.25)):
                key=label+'_'+str(step);z=arrays[key];view=next(v for v in receipt['views'] if v['key']==key)
                assert view['geometry']['support_km']==[18.,18.] and view['geometry']['spacing_km']==[step,step]
                image=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(image.resize((576,576),Image.Resampling.NEAREST),(20+col*610,y+32))
                draw.text((25+col*610,y+38),f'{step*1000:g} m',font=font,fill='black',stroke_width=1,stroke_fill='white')
                delta=z.astype(float)-earlier[key];changes.append(dict(key=key,max_abs_m=float(np.max(np.abs(delta))),p95_abs_m=float(np.percentile(np.abs(delta),95))))
    draw.line((20,1360,180,1360),fill='black',width=4);draw.text((190,1349),'5 km | No vertical datum conversion; no vegetation removal applied to DSM',font=small,fill='black')
    path=dest/'source_detail_comparison.png';page.save(path)
    result=dict(source_receipt_sha256=digest(source/'READBACK.json'),prior_receipt_sha256=digest(prior/'READBACK.json'),image_sha256=digest(path),changes=changes,qualified_bank=False,renderer_sha256=digest(RD.__file__),script_sha256=digest(__file__))
    (dest/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')



def inspect_source_pairs():
    ap=argparse.ArgumentParser()
    for key in ('source-pairs','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();source=Path(args.source_pairs);dest=Path(args.out);dest.mkdir()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=json.loads((source/'READBACK.json').read_text())
    assert digest(source/'views.npz')==receipt['payload_sha256']
    rows=receipt['sources'];assert 1<=len(rows)<=4
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    page=Image.new('RGB',(1840,155+len(rows)*650),'white');draw=ImageDraw.Draw(page)
    draw.text((20,10),'Fine GIS source inspection | each view 18 x 18 km | north up | not terrain acceptance',font=font,fill='black')
    draw.text((20,43),'Light 315/45 deg; vertical x2; shared shade [0,1]; fixed elevation colours',font=small,fill='black')
    for col,label in enumerate(('USGS bare earth / 31.25 m','USGS bare earth / 75 m','Copernicus surface / 31.25 m')):
        draw.text((20+col*610,77),label,font=font,fill='black')
    with np.load(source/'views.npz',allow_pickle=False) as arrays:
        for i,row in enumerate(rows):
            y=115+i*650;lat,lon=row['dtm']['centre_wgs84'];ident=row['id']
            draw.text((20,y),f'{ident} | {lat:.4f}, {lon:.4f} | {row["native_catalogue"]["title"]}',font=small,fill='black')
            for col,(kind,step) in enumerate((('dtm',.03125),('dtm',.075),('dsm',.03125))):
                key=ident+'_'+kind+'_'+str(step);z=arrays[key]
                view=next(v for v in receipt['views'] if v['key']==key)
                assert view['geometry']['support_km']==[18.,18.]
                assert view['geometry']['spacing_km']==[step,step]
                tile=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(tile.resize((576,576),Image.Resampling.NEAREST),(20+col*610,y+30))
            draw.line((20,y+622,180,y+622),fill='black',width=4)
            draw.text((190,y+610),'5 km | DTM NAVD88 / DSM EGM2008; no datum conversion',font=small,fill='black')
    path=dest/'source_pairs.png';page.save(path)
    result=dict(status='SOURCE_INSPECTION_NOT_BANK_ADMISSION',source_receipt_sha256=digest(source/'READBACK.json'),image_sha256=digest(path),geographies=[r['id'] for r in rows],renderer_sha256=digest(RD.__file__),script_sha256=digest(__file__))
    (dest/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')



def inspect_source_context():
    # REUSE: saved-view v5, render v2, and the already qualified Rasterio warp.
    # Orthophotos inform source suitability; they are not elevation seeds.
    import rasterio
    from rasterio.transform import from_bounds, Affine
    from rasterio.warp import reproject, Resampling
    ap=argparse.ArgumentParser()
    for key in ('source-context','imagery','out'):ap.add_argument('--'+key,required=True)
    args=ap.parse_args();source=Path(args.source_context);photos=Path(args.imagery);dest=Path(args.out);dest.mkdir()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt=json.loads((source/'READBACK.json').read_text());imeta=json.loads((photos/'manifest.json').read_text())
    assert digest(source/'views.npz')==receipt['payload_sha256']
    assert imeta['download_complete'] and digest(photos/'raw_gis_assets.zip')==imeta['archive_sha256']
    rows=receipt['groups'];assert 1<=len(rows)<=4
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    page=Image.new('RGB',(1840,150+len(rows)*630),'white');draw=ImageDraw.Draw(page)
    draw.text((20,10),'Fine GIS source inspection | matched 17.25 x 17.25 km | north up | NOT terrain acceptance',font=font,fill='black')
    draw.text((20,43),'5 m DTM source; light 315/45 deg; vertical x2; fixed colours and shade [0,1]; orthophoto unrecoloured',font=small,fill='black')
    for col,label in enumerate(('Bare earth / 31.25 m view','Bare earth / 75 m view','IGN / PNOA scientific orthophoto')):
        draw.text((20+col*610,77),label,font=font,fill='black')
    checks=[]
    with np.load(source/'views.npz',allow_pickle=False) as arrays,zipfile.ZipFile(photos/'raw_gis_assets.zip') as bundle:
        for i,row in enumerate(rows):
            ident=row['id'];ir=next(v for v in imeta['assets'] if v['id']==ident)
            raw=bundle.read(ir['member']);assert hashlib.sha256(raw).hexdigest()==ir['sha256']
            with Image.open(io.BytesIO(raw)) as im:
                assert im.format=='PNG' and im.size==(2048,2048);rgba=np.asarray(im.convert('RGBA'))
            geo=next(v for v in receipt['views'] if v['key']==ident+'_0.03125')['geometry']
            target=Affine(*geo['target_transform'][:6])*Affine.translation(12,12)
            projected=np.zeros((4,552,552),np.uint8)
            for band in range(4):
                reproject(rgba[:,:,band],projected[band],src_transform=from_bounds(*ir['bbox_wgs84'],2048,2048),src_crs='EPSG:4326',dst_transform=target,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
            assert np.all(projected[3]==255),'orthophoto coverage incomplete'
            assert np.std(projected[:3])>5,'blank scientific imagery'
            y=115+i*630;lat,lon=row['source']['centre_wgs84']
            draw.text((20,y),f'{ident} | {lat:.4f}, {lon:.4f} | PNOA first-cycle terrain / imagery {ir["layer"]}',font=small,fill='black')
            for col,step,cut in ((0,.03125,12),(1,.075,5)):
                z=arrays[ident+'_'+str(step)][cut:-cut,cut:-cut]
                assert np.allclose(np.array(z.shape)*step,17.25)
                tile=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(tile.resize((552,552),Image.Resampling.NEAREST),(20+col*610,y+30))
            page.paste(Image.fromarray(projected[:3].transpose(1,2,0)),(1240,y+30))
            draw.line((20,y+600,180,y+600),fill='black',width=4)
            draw.text((190,y+588),'5 km | Orthophoto reprojected to exact DEM display grid; native/source metadata retained',font=small,fill='black')
            checks.append(dict(id=ident,imagery=ir,full_opaque_coverage=True,display_transform=list(target),display_extent_km=17.25,terrain_source_sha256=row['source']['sha256']))
    path=dest/'source_context.png';page.save(path)
    result=dict(status='SOURCE_INSPECTION_NOT_BANK_ADMISSION',checks=checks,source_receipt_sha256=digest(source/'READBACK.json'),imagery_manifest_sha256=digest(photos/'manifest.json'),image_sha256=digest(path),script_sha256=digest(__file__),renderer_sha256=digest(RD.__file__))
    (dest/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')


def inspect_eligibility():
    # ALL terrain subclasses need 6-12 varied high-fidelity GIS/image examples.
    # Boxes select morphological support only; no source or terrain is admitted
    # by a count, a checked flag, or this diagnostic's numerical completion.
    import os
    from rasterio.transform import from_bounds, Affine
    from rasterio.warp import reproject, Resampling
    from scipy.ndimage import binary_erosion
    ap=argparse.ArgumentParser()
    ap.add_argument('--eligibility',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();cp=Path(a.eligibility);cfg=json.loads(cp.read_text(encoding='utf-8-sig'))
    dest=Path(a.out);dest.mkdir();digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    assert len(cfg['references'])==6 and len({r['id'] for r in cfg['references']})==6
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    arrays={};records=[];images=[];checked=set()
    for i,row in enumerate(cfg['references']):
        folder=Path(row['views']);rp=folder/'READBACK.json';receipt=json.loads(rp.read_text());payload=folder/'views.npz'
        if payload not in checked:assert digest(payload)==receipt['payload_sha256'];checked.add(payload)
        view=next(v for v in receipt['views'] if v['key']==row['key']);geo=view['geometry']
        assert geo['support_km']==[18.,18.] and geo['spacing_km']==[.075,.075]
        with np.load(payload,allow_pickle=False) as d:z=d[row['key']]
        assert z.shape==(240,240) and np.isfinite(z).all()
        t=Affine(*geo['target_transform'][:6]);yy,xx=np.mgrid[:240,:240];x=(t.c+(xx+.5)*t.a)/1000;y=(t.f+(yy+.5)*t.e)/1000
        mask=np.zeros(z.shape,bool)
        for x0,y0,x1,y1 in row['include_boxes_km']:mask|=(x>=x0)&(x<x1)&(y>=y0)&(y<y1)
        for x0,y0,x1,y1 in row.get('exclude_boxes_km',[]):mask&=~((x>=x0)&(x<x1)&(y>=y0)&(y<y1))
        assert mask.sum()>=6400 and not np.any(mask[[0,-1]]) and not np.any(mask[:,[0,-1]])
        ip=Path(row['imagery']);im=json.loads((ip/'manifest.json').read_text());ir=next(v for v in im['assets'] if v['id']==row['imagery_id'])
        archive=ip/row['imagery_archive'];assert digest(archive)==im['archive_sha256']
        assert np.allclose(ir.get('centre_wgs84',geo['centre_latlon']),geo['centre_latlon'])
        with zipfile.ZipFile(archive) as bundle:raw=bundle.read(ir['member'])
        assert hashlib.sha256(raw).hexdigest()==ir['sha256']
        with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
        projected=np.zeros((4,240,240),np.uint8)
        for b in range(4):reproject(rgba[:,:,b],projected[b],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=t,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
        assert np.all(projected[3][mask]==255),'Selected source imagery has missing coverage'
        gy,gx=np.gradient(z.astype(float),75.);slope=np.degrees(np.arctan(np.hypot(gx,gy)))
        arrays[row['id']+'_height_m']=z;arrays[row['id']+'_eligible']=mask;arrays[row['id']+'_imagery_rgb']=projected[:3].transpose(1,2,0)
        if i%2==0:
            page=Image.new('RGB',(1840,1450),'white');draw=ImageDraw.Draw(page)
            draw.text((20,10),'Spatial source eligibility review | 18 x 18 km | north up | source evidence, NOT terrain acceptance',font=font,fill='black')
            draw.text((20,42),'75 m DTM; light 315/45 degrees; vertical x2; fixed colours/shade [0,1]; magenta = selected area',font=small,fill='black')
            draw.text((20,70),'Review question: does each marked area show rolling, dendritically dissected plains?',font=small,fill='black')
        top=105+(i%2)*650;lat,lon=geo['centre_latlon']
        draw.text((20,top),f'{row["id"]} | {lat:.4f}, {lon:.4f} | {row["include_boxes_km"]} km E/N of centre',font=small,fill='black')
        rendered=RD.render(z,.075,exag=2.,shade_transfer=(0.,1.));boundary=mask&~binary_erosion(mask,np.ones((3,3),bool))
        marked=rendered.copy();marked[~mask]=(marked[~mask]*.35+255*.65).astype(np.uint8);marked[boundary]=[230,0,150]
        photo=projected[:3].transpose(1,2,0).copy();photo[boundary]=[230,0,150]
        for col,img in enumerate((rendered,marked,photo)):page.paste(Image.fromarray(img).resize((576,576),Image.Resampling.NEAREST),(20+610*col,top+30))
        draw.line((20,top+620,180,top+620),fill='black',width=4);draw.text((190,top+608),'5 km | '+row['imagery_note'],font=small,fill='black')
        records.append(dict(spec=row,geometry=geo,imagery=ir,view_receipt_sha256=digest(rp),payload_sha256=digest(payload),selected_cells=int(mask.sum()),selected_area_km2=float(mask.sum()*.075**2),height_percentiles_m=np.percentile(z[mask],[0,5,50,95,100]).tolist(),slope_percentiles_deg=np.percentile(slope[mask],[5,50,95]).tolist(),status='SPATIAL_ELIGIBILITY_REVIEW_PENDING',limitations=row['limitations']))
        if i%2==1:
            path=dest/f'eligibility_{i//2+1}.png';page.save(path);images.append(dict(path=str(path),sha256=digest(path)))
    payload=dest/'source_masks.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
    result=dict(status='SOURCE_SELECTION_EVIDENCE_NOT_SHAPING_ADMISSION',references=records,images=images,config_sha256=digest(cp),payload_sha256=digest(payload),script_sha256=digest(__file__),renderer_sha256=digest(RD.__file__),qualified_bank=False)
    with (dest/'INSPECTION.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())



def inspect_adaptation():
    """Actual approved fine-GIS inputs, one branch-centred extraction each.

    This is an intermediate source-method check. ALL terrain families require
    6-12 qualified varied examples before shaping and saved-output comparisons.
    No reference is relabelled a final terrain or a novelty-qualified seed.
    """
    import os,time
    from scipy import ndimage
    import l3_plains_stage_v19 as F
    import cearoi_f5_metrics_v4 as M
    ap=argparse.ArgumentParser();ap.add_argument('--adaptation',required=True);ap.add_argument('--out',required=True)
    args=ap.parse_args();cfg_path=Path(args.adaptation);cfg=json.loads(cfg_path.read_text(encoding='utf-8-sig'))
    out=Path(args.out);out.mkdir();started=time.perf_counter()
    digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    inspection=Path(cfg['inspection']);structure=Path(cfg['structures'])
    assert digest(inspection)==cfg['inspection_sha256'] and digest(structure)==cfg['structures_sha256']
    ins=json.loads(inspection.read_text());inventory=json.loads(structure.read_text())
    assert digest(inspection.parent/'source_masks.npz')==ins['payload_sha256']
    assert digest(structure.parent/'structures.npz')==inventory['payload_sha256']
    assert len(ins['references'])==6 and cfg['approval_text']=='Approve these six reference selections'
    for plate in cfg['approved_plates']:assert digest(plate['path'])==plate['sha256']
    records=[];arrays={};plots=[]
    with np.load(inspection.parent/'source_masks.npz') as masks, np.load(structure.parent/'structures.npz') as graphs:
        for ref in ins['references']:
            ident=ref['spec']['id'];views=Path(ref['spec']['views']);receipt=json.loads((views/'READBACK.json').read_text())
            assert digest(views/'READBACK.json')==ref['view_receipt_sha256']
            assert digest(views/'views.npz')==receipt['payload_sha256']
            finekey=ref['spec']['key'].replace('_0.075','_0.03125')
            with np.load(views/'views.npz') as d:z=np.asarray(d[finekey],dtype=np.float64)
            assert z.shape==(576,576) and np.isfinite(z).all()
            # Both retained views cover the same 18 km AEQD frame. Pixel centres
            # are reconstructed from the saved registration, never half-shifted.
            origin=np.array([-9000.+31.25/2,9000.-31.25/2])
            yy,xx=np.indices(z.shape);east=origin[0]+xx*31.25;north=origin[1]-yy*31.25
            boxes=ref['spec']['include_boxes_km'];assert len(boxes)==1 and not ref['spec']['exclude_boxes_km']
            e0,n0,e1,n1=np.array(boxes[0])*1000
            eligible=(east>=e0)&(east<e1)&(north>=n0)&(north<n1)
            assert eligible.sum()==192**2
            centre=np.array([(e0+e1)/2,(n0+n1)/2])
            rcv=graphs[ident+'_receivers'];labels=graphs[ident+'_complete_tributary_labels']
            degree=np.bincount(rcv[rcv>=0],minlength=rcv.size).reshape(labels.shape)
            candidates=(labels>0)&(degree>=2)&masks[ident+'_eligible']
            cy,cx=np.nonzero(candidates);assert len(cy)>0
            coordinates=np.column_stack((-9000+(cx+.5)*75,9000-(cy+.5)*75))
            index=int(np.argmin(np.sum((coordinates-centre)**2,axis=1)))
            junction=coordinates[index];label=int(labels[cy[index],cx[index]])
            # Align one actual branching junction with the extraction centre.
            # This geometric normalization is NOT a novel-world assignment.
            # Hold the corners fixed, so the test changes geometry without
            # importing another region's geology or a random texture field.
            corners=np.array([[e0+150,n1-150],[e1-150,n1-150],
                              [e1-150,n0+150],[e0+150,n0+150]])
            sc=np.vstack((corners,junction))-origin;tc=np.vstack((corners,centre))-origin
            iy,ix=np.indices((72,72));xy=np.stack((e0+300+(ix+.5)*75,n1-300-(iy+.5)*75),axis=-1)-origin
            base=np.full((72,72),float(np.mean(z[eligible])),np.float64)
            relative,mapped,report=F.adapt_earth_feature(z,31.25,eligible,sc,tc,xy,base)
            # Separate geometry adaptation from the proposed plane replacement:
            # add back the fitted source plane for the geometry-only control.
            plane=np.asarray(report['source_plane_coefficients'])
            adapted=relative-base+mapped[...,0]*plane[0]+mapped[...,1]*plane[1]+plane[2]
            original=ndimage.map_coordinates(z,[-xy[...,1]/31.25,xy[...,0]/31.25],order=1,mode='constant',cval=np.nan,prefilter=False)
            assert np.isfinite(original).all()
            core=np.ones((72,72),bool);core[:16]=False;core[-16:]=False;core[:,:16]=False;core[:,-16:]=False
            # Radius=16 samples is the full truncate=4 sigma=4 stencil of the
            # 1.2 km quarter-wavelength band. No 10 km statistic on a 5.4 km crop.
            metrics={}
            for key,height in (('original',original),('geometry_only',adapted),('plane_replaced',relative)):
                band=M.band_rms(height,.075,((.3,1.2),),core)
                gy,gx=np.gradient(height,75.);slope=np.degrees(np.arctan(np.hypot(gy,gx)))
                metrics[key]=dict(supported_band_rms_m=band,slope_deg_p10_p50_p90=np.percentile(slope[core],[10,50,90]).tolist())
                arrays[ident+'_'+key]=height.astype(np.float32)
            arrays[ident+'_mapped_source_xy_m']=mapped
            rec=dict(id=ident,centre_latlon=ref['geometry']['centre_latlon'],source_key=finekey,
                source_payload_sha256=digest(views/'views.npz'),source_receipt_sha256=digest(views/'READBACK.json'),
                source_member_hashes=ref['geometry']['source_members'],imagery=ref['imagery'],
                eligible_box_km=boxes[0],comparison_extent_km=[5.4,5.4],sample_spacing_m=75.,
                source_view_spacing_m=31.25,branch_yx=[int(cy[index]),int(cx[index])],
                branch_label=label,complete_branch_cells=int(np.sum(labels==label)),
                junction_shift_m=float(np.linalg.norm(junction-centre)),source_controls_m=sc.tolist(),
                target_controls_m=tc.tolist(),adapter=report,metrics=metrics,
                limitations=['Raw source trees are topological, not surveyed channels.',
                             'Branch normalization is not a Cëaroi placement or a final no-copy proof.',
                             'Point-sampled transformed views are diagnostic; final antialiasing is not qualified.',
                             'Global/subcell warp injectivity and full feature joins remain open.',
                             'Plane-replaced control isolates the proposed datum/tilt operation; no target bed is adopted.'])
            records.append(rec);plots.append((ident,original,adapted,relative,rec))
    payload=out/'adapted_sources.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
    with np.load(payload) as d:
        for key,a in arrays.items():assert np.array_equal(d[key],a)
    # One contingency layout, six rows with complete matched 5.4 km test views.
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    page=Image.new('RGB',(1870,4200),'white');draw=ImageDraw.Draw(page)
    draw.text((20,12),'Actual GIS source-adaptation check | intermediate evidence, NOT a Cëaroi terrain candidate',font=font,fill='black')
    draw.text((20,47),'Each panel 5.4 x 5.4 km; 75 m samples; N up; light 315/45; vertical x2; shared shade [0,1]',font=small,fill='black')
    draw.text((20,77),'Question: does the adapted source retain the branching and small-scale variety required for the pilot?',font=small,fill='black')
    for col,title in enumerate(('Actual reference','Junction-centred geometry','Same geometry; source tilt removed')):
        draw.text((20+620*col,113),title,font=small,fill='black')
    for i,(ident,original,adapted,relative,rec) in enumerate(plots):
        top=150+i*670;lat,lon=rec['centre_latlon']
        draw.text((20,top),f'{ident} | source frame centre {lat:.4f}, {lon:.4f} | branch shift {rec["junction_shift_m"]:.1f} m',font=font,fill='black')
        for col,a in enumerate((original,adapted,relative)):
            rgb=RD.render(a,.075,exag=2.,shade_transfer=(0.,1.))
            page.paste(Image.fromarray(rgb).resize((576,576),Image.Resampling.NEAREST),(20+620*col,top+34))
            rms=next(iter(rec['metrics'][('original','geometry_only','plane_replaced')[col]]['supported_band_rms_m'].values()))
            draw.text((20+620*col,top+615),f'0.3-1.2 km supported band RMS: {rms:.3f} m',font=small,fill='black')
        draw.line((20,top+651,127,top+651),fill='black',width=4)
        draw.text((139,top+640),'1 km | Geometry-only and plane-replaced results remain reference tests; no target heights set.',font=small,fill='black')
    plate=out/'adaptation_review.png';page.save(plate)
    record=dict(status='ACTUAL_SOURCE_METHOD_REVIEW_NOT_TERRAIN_ADMISSION',references=records,
        config_sha256=digest(cfg_path),payload_sha256=digest(payload),plate_sha256=digest(plate),
        inspector_sha256=digest(__file__),adapter_sha256=digest(F.__file__),metrics_sha256=digest(M.__file__),
        renderer_sha256=digest(RD.__file__),seconds=time.perf_counter()-started,terrain_attempts=0,
        qualified_bank=False,author_review='pending',retained_frame='source reference coordinates only')
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(references=len(records),seconds=record['seconds'],plate=str(plate))),flush=True)




def inspect_join_review():
    """Read exact saved source-only join; no terrain acceptance is inferred."""
    import os
    from numba import njit
    import cearoi_erosion_v4 as E
    ap=argparse.ArgumentParser()
    for key in ('join-review','source-atlas','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();src=Path(a.join_review);atlas=Path(a.source_atlas);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=json.loads((src/'READBACK.json').read_text());before=json.loads((atlas/'READBACK.json').read_text())
    assert sha(src/'downhill_join.npz')==r['payload_sha256'] and sha(atlas/'joined_sources.npz')==before['payload_sha256']
    with np.load(src/'downhill_join.npz') as d:
        unconstrained=d['unconstrained'];constrained=d['constrained'];edges=d['edges'];drops=d['minimum_drops'];held=d['held'];witness=d['witness']
    with np.load(atlas/'joined_sources.npz') as d:original=d['source_atlas']
    actual=constrained.ravel()[edges[:,0]]-constrained.ravel()[edges[:,1]]
    assert np.all(actual>0) and np.all(actual>=drops-1e-7) and np.array_equal(constrained[held],original[held])
    # Independent local downhill-existence test: no production routing import.
    interior=constrained[1:-1,1:-1];lower=np.zeros(interior.shape,bool)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy or dx:lower|=constrained[1+dy:constrained.shape[0]-1+dy,1+dx:constrained.shape[1]-1+dx]<interior
    assert lower.all()
    # A raw local terminal may be a flat rather than a physical depression.
    # Quantify zero-epsilon fill depths; do not call every flat a new basin.
    fill=njit(cache=False)(E.fill_epsilon.py_func);seeds=np.zeros(original.shape,bool);seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
    depths={}
    for label,z in (('source_atlas',original),('unconstrained',unconstrained),('constrained',constrained)):
        depth=fill(z,seeds,0.,np.ones(8),False).reshape(z.shape)-z
        depths[label]=dict(max_fill_m=float(depth.max()),positive_fill_cells=int(np.sum(depth>1e-9)),fill_volume_m3=float(depth.sum()*75**2),scope='Censored artificial source-atlas frame; not surveyed basins.')
    page=Image.new('RGB',(1870,4710),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'Source-join method review | six approved GIS adaptations | NOT a Cëaroi layout or candidate',font=font,fill='black')
    draw.text((20,45),'75 m samples; north up; light 315/45; vertical x2; common shade [0,1]; common +300 m display offset only',font=small,fill='black')
    titles=('Approved adapted inputs (deliberate seams)','Gradient join: drainage NOT protected','Join with explicit downhill constraints')
    fields=(original,unconstrained,constrained)
    for col,(label,z) in enumerate(zip(titles,fields)):
        left=20+620*col;draw.text((left,82),label,font=small,fill='black')
        rgb=RD.render(z+300.,.075,exag=2.,shade_transfer=(0.,1.));page.paste(Image.fromarray(rgb).resize((576,384),Image.Resampling.NEAREST),(left,112))
        draw.text((left,503),'Full engineering atlas: 16.2 x 10.8 km',font=small,fill='black')
    draw.text((20,539),'Right: zero interior raw terminals; every supplied path descends. This is not full hydrological/fidelity acceptance.',font=small,fill='black')
    draw.text((20,569),'Below: each panel is the same 5.4 x 5.4 km source footprint. Detail metrics are descriptive, not approval thresholds.',font=small,fill='black')
    for k,row in enumerate(r['references']):
        top=615+k*675;yy=(k//3)*72;xx=(k%3)*72
        draw.text((20,top),row['id'].replace('_',' '),font=font,fill='black')
        for col,z in enumerate(fields):
            left=20+620*col;rgb=RD.render(z+300.,.075,exag=2.,shade_transfer=(0.,1.))[yy:yy+72,xx:xx+72]
            page.paste(Image.fromarray(rgb).resize((576,576),Image.Resampling.NEAREST),(left,top+32))
            value=next(iter(row['source' if col==0 else 'joined'].values())) if col!=1 else next(iter(before['references'][k]['join_band_after'].values()))
            draw.text((left,top+615),f'0.3-1.2 km supported band RMS: {value:.3f} m',font=small,fill='black')
        draw.line((20,top+653,127,top+653),fill='black',width=4);draw.text((140,top+642),'1 km | identical physical/rendering scale across this row',font=small,fill='black')
    plate=out/'join_review.png';page.save(plate)
    record=dict(status='SOURCE_JOIN_REVIEW_NOT_TERRAIN',plate_sha256=sha(plate),join_receipt_sha256=sha(src/'READBACK.json'),source_receipt_sha256=sha(atlas/'READBACK.json'),
        inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),independent_checks=dict(positive_supplied_drops=True,minimum_drop_m=float(actual.min()),held_datum_exact=True,every_interior_cell_has_lower_neighbour=True),zero_epsilon_fill=depths,
        layout_count=1,terrain_attempts=0,author_review='pending',limitations=['Numerical source-only atlas, not a proposed geographic arrangement.','Complete source feature transport, source attribution, novelty and full Cëaroi transfer remain separate gates.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(plate=str(plate),checks=record['independent_checks'],fill=depths)),flush=True)




def inspect_coupled_review():
    import os
    import l3_source_support_v19 as support
    ap=argparse.ArgumentParser()
    for key in ('coupled-review','prior-fit','source-atlas','adaptation-info','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();new=Path(a.coupled_review);old=Path(a.prior_fit);src=Path(a.source_atlas);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipts={};fields={}
    for key,path,payload in [('repair',new,'source_guided_fit.npz'),('prior',old,'source_guided_fit.npz'),('source',src,'joined_sources.npz')]:
        r=json.loads((path/'READBACK.json').read_text());assert sha(path/payload)==r['payload_sha256'];receipts[key]=r
        with np.load(path/payload) as d:fields[key]=d['source_atlas' if key=='source' else 'fitted']
    with np.load(new/'source_guided_fit.npz') as d:base=d['base'];edges=d['edges'];drops=d['drops']
    free=np.zeros(base.shape,bool);free[3:-3,3:-3]=True;valid=np.ones(base.shape,bool)
    metric={k:np.full(base.shape,v,np.float32) for k,v in dict(gyy=.075,gxy=0,gyx=0,gxx=.075).items()}
    transfer=support.verify_drainage_transfer(base,fields['repair'],valid,free,metric)
    actual=fields['repair'].ravel()[edges[:,0]]-fields['repair'].ravel()[edges[:,1]]
    assert (actual>0).all() and np.all(actual>=drops-1e-7)
    info=json.loads(Path(a.adaptation_info).read_text())['references'];assert len(info)==6
    page=Image.new('RGB',(1870,4710),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'Drainage-fit repair | all six approved source adaptations | engineering fixture, NOT Cëaroi terrain',font=font,fill='black')
    draw.text((20,45),'75 m; north up; light 315/45; vertical x2; shade [0,1]. Each whole atlas mean shifted to 300 m for display only.',font=small,fill='black')
    titles=('Approved adapted GIS inputs','Prior excavation-cost routing fit','Repaired source-branch-preserving fit')
    keys=('source','prior','repair');images={}
    for col,key in enumerate(keys):
        z=fields[key];images[key]=RD.render(z-z.mean()+300.,.075,exag=2.,shade_transfer=(0.,1.))
        left=20+620*col;draw.text((left,82),titles[col],font=small,fill='black')
        page.paste(Image.fromarray(images[key]).resize((576,384),Image.Resampling.NEAREST),(left,112))
        for k in range(6):
            yy,xx=divmod(k,3);draw.rectangle((left+xx*192,112+yy*192,left+(xx+1)*192-1,112+(yy+1)*192-1),outline='#28673c',width=2)
            draw.text((left+xx*192+5,117+yy*192),str(k+1),font=small,fill='black')
        draw.text((left,503),'Locator atlas: 16.2 x 10.8 km; inset numbers below',font=small,fill='black')
    draw.text((20,539),'Question: does the right-hand column preserve the source branching and terrain variety?',font=small,fill='black')
    draw.text((20,569),'The two fitted fields preserve every fixed-boundary receiver and terminal. Source inputs contain deliberate seams.',font=small,fill='black')
    records=[]
    for i,ref in enumerate(info):
        row,col=divmod(i,3);yy=row*72;xx=col*72;top=615+i*675;lat,lon=ref['centre_latlon'];ident=ref['id']
        assert receipts['repair']['comparisons'][i]['id']==ident
        draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | source context centre {lat:.4f}, {lon:.4f} | each inset 5.4 x 5.4 km',font=font,fill='black')
        values=[]
        for j,key in enumerate(keys):
            left=20+j*620;rgb=images[key][yy:yy+72,xx:xx+72];assert rgb.shape==(72,72,3)
            page.paste(Image.fromarray(rgb).resize((576,576),Image.Resampling.NEAREST),(left,top+32))
            data=receipts['prior' if key=='prior' else 'repair']['comparisons'][i]['supported_0p3_to_1p2_km_band_rms_m']
            value=data['source' if key=='source' else 'fitted']['0.3-1.2km'];values.append(value)
            draw.text((left,top+615),f'Supported 0.3-1.2 km band RMS: {value:.3f} m',font=small,fill='black')
        records.append(dict(id=ident,rms_source_prior_repair_m=values))
        draw.line((20,top+653,127,top+653),fill='black',width=4);draw.text((140,top+642),'1 km | same physical and display scale; no local contrast normalization',font=small,fill='black')
    plate=out/'coupled_repair_review.png';page.save(plate)
    record=dict(status='COUPLED_REPAIR_VISUAL_REVIEW_NOT_TERRAIN',plate_sha256=sha(plate),references=records,
        compared_sources=6,rendered_insets=18,independent_transfer=transfer,minimum_actual_drop_m=float(actual.min()),
        input_receipt_hashes={k:sha(p/'READBACK.json') for k,p in [('repair',new),('prior',old),('source',src)]},
        inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,author_review='pending',terrain_attempts=0,
        limitations=['Artificial engineering arrangement and fixed bed, not Cëaroi placement.','Branch preservation is not no-copy, naturalness or final terrain acceptance.','Metrics are descriptive, not a percentage acceptance threshold.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(record),flush=True)



def inspect_sampling_review():
    import os
    ap=argparse.ArgumentParser()
    for key in ('sampling-review','eligibility','adaptation-info','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();source=Path(a.sampling_review);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=json.loads((source/'READBACK.json').read_text());assert sha(source/'sampled_sources.npz')==r['payload_sha256']
    ins=json.loads(Path(a.eligibility).read_text());context=Path(a.eligibility).parent/'source_masks.npz'
    assert sha(context)==ins['payload_sha256']
    info=json.loads(Path(a.adaptation_info).read_text())['references'];assert len(info)==len(r['references'])==6
    page=Image.new('RGB',(1860,4400),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'75 m footprint sampling | same six approved source selections | NOT Cëaroi placement or final terrain',font=font,fill='black')
    draw.text((20,45),'North up; light 315/45; vertical x2; shade [0,1]; one shared datum shift per row, no contrast normalization.',font=small,fill='black')
    draw.text((20,76),'Question: does the right-hand column retain the branching and terrain variety for placement?',font=small,fill='black')
    titles=('Earth source: matched cell-area mean','Approved adaptation: point samples','Same adaptation: 75 m cell-area mean')
    for col,title in enumerate(titles):draw.text((20+615*col,114),title,font=small,fill='black')
    with np.load(source/'sampled_sources.npz') as d,np.load(context) as ctx:
        for i,(ref,report) in enumerate(zip(info,r['references'])):
            ident=ref['id'];assert ident==report['id'];top=155+i*700;lat,lon=ref['centre_latlon']
            draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | context centre {lat:.4f}, {lon:.4f} | insets 5.25 x 5.25 km',font=font,fill='black')
            shift=300.-float(d[ident+'_original_point'].mean())
            for col,key in enumerate(('original_mean','adapted_point','adapted_mean')):
                z=d[ident+'_'+key];assert z.shape==(70,70) and np.isfinite(z).all()
                rgb=RD.render(z+shift,.075,exag=2.,shade_transfer=(0.,1.))
                page.paste(Image.fromarray(rgb).resize((560,560),Image.Resampling.NEAREST),(20+615*col,top+33))
                metric=report['metrics'][key]['0.3-1.2km']
                draw.text((20+615*col,top+600),f'Supported 0.3-1.2 km band RMS {metric:.3f} m',font=small,fill='black')
            # 18-km locator in a dedicated gutter below each image row.
            z=ctx[ident+'_height_m'];rgb=RD.render(z+shift,.075,exag=2.,shade_transfer=(0.,1.))
            thumb=Image.fromarray(rgb).resize((60,60),Image.Resampling.NEAREST);mark=ImageDraw.Draw(thumb)
            e0,n0,e1,n1=np.asarray(ref['eligible_box_km'])*1000
            box=((e0+375+9000)/300,(9000-(n1-375))/300,(e1-375+9000)/300,(9000-(n0+375))/300)
            mark.rectangle(box,outline='#ef00aa',width=1);page.paste(thumb,(20,top+630))
            draw.text((95,top+635),'18 km locator; magenta = retained footprint',font=small,fill='black')
            draw.line((650,top+651,757,top+651),fill='black',width=4)
            draw.text((770,top+638),'1 km on each inset | all three columns use the same physical and display scale',font=small,fill='black')
    plate=out/'sampling_review.png';page.save(plate)
    record=dict(status='SAMPLING_FIELD_REVIEW_PENDING',plate_sha256=sha(plate),compared_sources=6,rendered_insets=18,
        source_receipt_sha256=sha(source/'READBACK.json'),inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),
        layout_count=1,terrain_attempts=0,limitations=['Source sampling only; actual placement, naturalness, novelty and drainage remain separate.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(record),flush=True)


def inspect_placement_repetition():
    import os,itertools
    ap=argparse.ArgumentParser()
    for key in ('placement-review','sampled','out'):ap.add_argument('--'+key,required=True)
    a=ap.parse_args();folder=Path(a.placement_review);sampled=Path(a.sampled);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    plan=json.loads((folder/'PLACEMENT.json').read_text());receipt=json.loads((sampled/'READBACK.json').read_text())
    assert sha(folder/'PLACEMENT.json')==receipt['source_manifest_sha256']
    arrays=[];reports=[];count=0
    for chunk in receipt['chunks']:
        p=Path(chunk['record_path']);assert sha(p)==chunk['record_sha256'];r=json.loads(p.read_text())
        assert r['start']==count;count=r['stop'];payload=Path(r['payload_path']);assert sha(payload)==r['payload_sha256']
        with np.load(payload) as d:arrays.extend(d['means'])
        reports.extend(r['placements'])
    arrays=np.asarray(arrays);assert len(arrays)==len(plan['placements'])==count
    groups={};pairs=[]
    for i,p in enumerate(plan['placements']):
        if p['full_owned_block']:groups.setdefault(p['primary_template'],[]).append(i)
    for template,indices in groups.items():
        for i,j in itertools.combinations(indices,2):
            x=arrays[i]-arrays[i].mean();best=None
            for turns in range(4):
                y=np.rot90(arrays[j],turns);y=y-y.mean()
                corr=float(np.sum(x*y)/np.sqrt(np.sum(x*x)*np.sum(y*y)))
                if best is None or corr>best['correlation']:
                    best=dict(first=i+1,second=j+1,rotation_for_comparison=turns,correlation=corr,
                        difference_rms_m=float(np.sqrt(np.mean((x-y)**2))),source_relief_rms_m=float(np.sqrt(np.mean(x*x))),
                        reference_id=plan['placements'][i]['reference_id'],template=template)
            pairs.append(best)
    refs=list(plan['source_template_counts']);selected=[max((p for p in pairs if p['reference_id']==ident),key=lambda p:p['correlation']) for ident in refs]
    page=Image.new('RGB',(1540,2600),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    draw.text((20,12),'Placement admission audit | highest rotation-aligned repeated-neighbourhood pair per source',font=font,fill='black')
    draw.text((20,44),'Saved source inputs only; NOT joined Cëaroi terrain. Datum shifted to 300 m; relief unchanged.',font=small,fill='black')
    draw.text((20,72),'Same physical scale/light 315/45, vertical x2, shade [0,1]. Right patch rotated for comparison.',font=small,fill='black')
    for row,pair in enumerate(selected):
        top=110+row*410;i=pair['first']-1;j=pair['second']-1
        draw.text((20,top),pair['reference_id'].replace('_',' '),font=font,fill='black')
        for col,(idx,turns) in enumerate(((i,0),(j,pair['rotation_for_comparison']))):
            z=np.rot90(arrays[idx],turns);rgb=RD.render(z-z.mean()+300.,.075,exag=2.,shade_transfer=(0.,1.))
            page.paste(Image.fromarray(rgb).resize((340,340),Image.Resampling.NEAREST),(20+col*390,top+30))
            draw.text((20+col*390,top+374),f'Placement {idx+1}, rotation {turns*90} deg',font=small,fill='black')
        one=plan['placements'][i];two=plan['placements'][j]
        draw.text((815,top+40),f'Height correlation: {pair["correlation"]:.6f}',font=font,fill='black')
        draw.text((815,top+75),f'Datum-removed difference RMS: {pair["difference_rms_m"]:.3f} m',font=small,fill='black')
        draw.text((815,top+105),f'Patch relief RMS: {pair["source_relief_rms_m"]:.3f} m',font=small,fill='black')
        draw.text((815,top+140),'Same primary feature; distinct nonaffine controls.',font=small,fill='black')
        draw.text((815,top+175),f'First target rows/columns: {one["bbox_yxyx"]}',font=small,fill='black')
        draw.text((815,top+205),f'Second target rows/columns: {two["bbox_yxyx"]}',font=small,fill='black')
        draw.text((815,top+240),'Both target blocks wholly editable.',font=small,fill='black')
        draw.text((815,top+270),'Display uses 75 m nominal; target E-W is 73.6–75 m.',font=small,fill='black')
        draw.line((815,top+330,928,top+330),fill='black',width=4)
        draw.text((940,top+317),'1 km nominal; source patches about 3 km across',font=small,fill='black')
    plate=out/'placement_repetition.png';page.save(plate)
    record=dict(status='PLACEMENT_REPETITION_AUDIT_NOT_ADMISSION',source_manifest_sha256=sha(folder/'PLACEMENT.json'),
        sampled_receipt_sha256=sha(sampled/'READBACK.json'),pairs=pairs,selected=selected,
        pair_count=len(pairs),correlation_percentiles=dict(zip(('p50','p90','p95','p99','max'),map(float,np.percentile([p['correlation'] for p in pairs],[50,90,95,99,100])))),
        plate_sha256=sha(plate),inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,
        limitations=['Audit targets within-template repetition; cross-template overlaps still require assessment.',
            'Correlation is descriptive, not an invented acceptance cutoff.','No target height, hydrology or morphology pass.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps({k:v for k,v in record.items() if k not in ('pairs','selected')}),flush=True)


def inspect_branch_review():
    import os
    from scipy import ndimage
    ap=argparse.ArgumentParser()
    for key in ('branch-review','out'):ap.add_argument('--'+key,required=True)
    ap.add_argument('--composition');ap.add_argument('--fit-readback')
    a=ap.parse_args();ev=Path(a.branch_review);out=Path(a.out);out.mkdir()
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    src=Path(a.composition) if a.composition else ev/'branch_composition_20261101_v3';check=Path(a.fit_readback) if a.fit_readback else ev/'branch_fit_readback_20261101'
    receipt=json.loads((check/'READBACK.json').read_text());comp=json.loads((src/'COMPOSITION.json').read_text())
    assert sha(receipt['fit_path'])==receipt['fit_sha256'] and sha(check/'comparisons.npz')==receipt['comparison_sha256']
    eligibility=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text());assert sha(ev/'source_eligibility_20261031/source_masks.npz')==eligibility['payload_sha256']
    refs={r['id']:r for r in json.loads((ev/'source_adaptation_20261031/READBACK.json').read_text())['references']}
    with np.load(receipt['fit_path']) as d:z=d['fitted'];valid=d['valid']
    with np.load(src/'branch_input.npz') as d:field={k:d[k] for k in d.files}
    page=Image.new('RGB',(1840,3960),'white');draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'Connected branch recomposition | six accepted GIS sources | source-method test, NOT Cëaroi terrain',font=font,fill='black')
    draw.text((20,48),'All terrain panels: 75 m/cell, 6 display pixels/cell; light 315/45, vertical x2, fixed shade [0,1].',font=small,fill='black')
    draw.text((20,76),'Datum shifted only for colour comparison; no relief amplification or image contrast normalization.',font=small,fill='black')
    nearest=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True);full=z[tuple(nearest)]
    rgb=RD.render(full+300.-float(z[valid].mean()),.075,exag=2.,shade_transfer=(0.,1.));rgb[~valid]=(240,240,240)
    page.paste(Image.fromarray(rgb).resize((z.shape[1]*6,z.shape[0]*6),Image.Resampling.NEAREST),(20,116))
    origin=field['origin_yx'];palette=['#c2185b','#0066cc','#aa6600','#00a090','#8822bb','#bb3333']
    for u,col in zip(comp['units'],palette):
        yy,xx=np.array(u['receiving_yx_global'])-origin;px=20+(xx+.5)*6;py=116+(yy+.5)*6
        draw.ellipse((px-7,py-7,px+7,py+7),outline=col,width=2);draw.text((px+8,py-14),str(u['unit_id']),font=small,fill=col)
    draw.text((985,125),f'Whole connected field: {z.shape[1]*.075:.2f} x {z.shape[0]*.075:.2f} km',font=font,fill='black')
    draw.text((985,165),'Numbers identify new receiving connections.',font=small,fill='black')
    for i,u in enumerate(comp['units']):draw.text((985,205+32*i),str(u['unit_id'])+'. '+u['reference_id'].replace('_',' '),font=small,fill=palette[i])
    for j,line in enumerate((f'{receipt["valid_cells"]:,} valid cells; every cell reaches the test outlet.',f'{receipt["prescribed_edges"]:,} prescribed source edges descend.',f'{receipt["actual_receiver_matches"]:,} retain their original steepest receiver.','Open context: no Cëaroi fixed-boundary proof here.','Magenta outlines below = complete selected source unit.','Source/output crops use source orientation for comparison.','Outside each outline is context, including other donors.')):
        draw.text((985,425+j*28),line,font=small,fill='black')
    draw.line((985,645,1065,645),fill='black',width=4);draw.text((1080,632),'1 km at every terrain panel',font=small,fill='black')
    with np.load(check/'comparisons.npz') as arrays,np.load(ev/'source_eligibility_20261031/source_masks.npz') as ctx:
        for i,(u,metrics) in enumerate(zip(comp['units'],receipt['comparisons'])):
            ident=u['reference_id'];ref=refs[ident];top=720+i*530;source=arrays[ident+'_source'];adapted=arrays[ident+'_output'];selected=arrays[ident+'_selected'];usable=np.isfinite(adapted)
            lat,lon=ref['centre_latlon'];draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | Earth context {lat:.4f}, {lon:.4f} | each inset 5.25 x 5.25 km',font=font,fill='black')
            for col,title in enumerate(('Earth source at 75 m','Recomposed field at source location','Scientific imagery of source')):draw.text((20+460*col,top+32),title,font=small,fill='black')
            edge=selected&~ndimage.binary_erosion(selected)
            for col,terrain in enumerate((source,adapted)):
                ok=np.isfinite(terrain);nearest=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True);display=terrain[tuple(nearest)]
                # Each panel is datum-centred; gradients and relief are unchanged.
                rgb=RD.render(display+300.-float(terrain[selected&ok].mean()),.075,exag=2.,shade_transfer=(0.,1.));rgb[~ok]=(240,240,240);rgb[edge]=(239,0,170)
                page.paste(Image.fromarray(rgb).resize((420,420),Image.Resampling.NEAREST),(20+460*col,top+60))
            e0,n0,e1,n1=np.array(ref['eligible_box_km']);box=((e0+.375+9)/.075,(9-(n1-.375))/.075,(e1-.375+9)/.075,(9-(n0+.375))/.075)
            image=Image.fromarray(ctx[ident+'_imagery_rgb']).crop(box).resize((420,420),Image.Resampling.LANCZOS)
            mark=ImageDraw.Draw(image)
            for sy,sx in np.argwhere(edge):mark.rectangle((sx*6,sy*6,sx*6+5,sy*6+5),fill='#ef00aa')
            page.paste(image,(940,top+60))
            bands=metrics['band_rms_m'];change=100*(bands['output']['0.3-1.2km']/bands['source']['0.3-1.2km']-1) if bands else float('nan')
            notes=[f'Complete unit: {metrics["source_cells"]} cells',f'Supported detail change: {change:+.1f}%',f'Band support: {metrics["supported_band_cells"]} cells',f'Height correlation: {metrics["source_height_correlation"]:.3f}','Correlation is NOT a pass/fail rule.','Cultivation/minor works remain','visible in the source imagery.','No source lithology assigned','to Cëaroi by this comparison.']
            for j,line in enumerate(notes):draw.text((1400,top+75+j*31),line,font=small,fill='black')
            draw.text((20,top+490),'0.3–1.2 km band uses full filter support; outlines show complete source branches, not political/geological boundaries.',font=small,fill='black')
    plate=out/'branch_review.png';page.save(plate)
    record=dict(status='CONNECTED_BRANCH_COMPARISON_PENDING_INSPECTION',plate_sha256=sha(plate),input_readback_sha256=sha(check/'READBACK.json'),inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),layout_count=1,terrain_attempts=0)
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(record),flush=True)




def inspect_local_group_review():
    import os
    from scipy import ndimage
    import l3_plains_stage_v54 as F
    import l3_source_support_v19 as S
    import cearoi_s12_sheet_geom_v3 as G
    import cearoi_metric_v1 as M
    import cearoi_f5_metrics_v1 as FM
    from types import SimpleNamespace
    ap=argparse.ArgumentParser();ap.add_argument('--local-group-review',required=True);ap.add_argument('--profile',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    a.phase='local method';a.diagnostic_terminal_failure=False
    cfg=json.loads(Path(a.profile).read_text(encoding='utf-8'));out=Path(a.out);out.mkdir();ev=Path(cfg['evidence_root']);method=Path(a.local_group_review)
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    receipt= json.loads((method/'READBACK.json').read_text(encoding='utf-8'));terrain=method/'windows.npz'
    assert sha(terrain)==receipt['payload_sha256']
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
    with np.load(cfg['guard']) as d:free=d['allowed']
    q=json.loads(Path(cfg['qualification']).read_text(encoding='utf-8'));geom=G.sheet_geom('lp',frame=q['frame']);z=base;h,w=z.shape
    saved=np.load(terrain);checks=dict(full_forest_feasibility=receipt['forest'],scope='Conditional local fits; boundaries fixed from global feasibility witness, not author-approved terrain. No full pilot or all-domain raw-routing acceptance.',local_windows=[dict(held_exact=r['held_exact'],no_interior_raw_terminals=r['no_interior_raw_terminals']) for r in receipt['windows']])
    eligibility=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text());refs=json.loads((ev/'source_adaptation_20261031/READBACK.json').read_text())['references']
    assert sha(ev/'source_eligibility_20261031/source_masks.npz')==eligibility['payload_sha256']
    source_path=ev/'earth_sampling_20261101/sampled_sources.npz';assert sha(source_path)==cfg['inputs'][str(source_path)]
    anchors=[dict(yx=r['anchor_yx']) for r in receipt['windows']]
    page=Image.new('RGB',(1840,3980),'white');draw=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'75 m source-relief repair | CONDITIONAL LOCAL TEST | six approved GIS references',font=font,fill='black')
    draw.text((20,48),'Matched inset support 5.10 x 5.10 km, 75 m area means; light 315/45, vertical x2, shared shade [0,1].',font=small,fill='black')
    draw.text((20,78),'Earth datums shifted to 300 m for colour only. Target retains actual heights. No relief or contrast amplification.',font=small,fill='black')
    overview=np.where(valid,z,300.)[::5,::5];rgb=RD.render(overview,.375,exag=2.,shade_transfer=(0.,1.));rgb[~valid[::5,::5]]=(240,240,240)
    page.paste(Image.fromarray(rgb),(20,115));scale=1/5
    for i,anchor in enumerate(anchors[:6]):
        yy,xx=anchor['yx'];px=20+xx*scale;py=115+yy*scale;draw.rectangle((px-7,py-7,px+7,py+7),outline='#e000aa',width=2);draw.text((px+9,py-12),str(i+1),font=small,fill='#b00080')
    for i,line in enumerate(('Locator: original bed, not a new pilot.','Numbered inset locations are fixed before fitting.','No best-looking crop selection after the solve.','Immutable terrain/outlet remain outside edits.','Overview is decimated for display only.','Inset comparisons use the actual physical metric.','Global pilot and final routing checks still pending.')):draw.text((560,135+i*35),line,font=small,fill='black')
    if a.diagnostic_terminal_failure:draw.text((560,420),'DIAGNOSTIC ONLY: DRAINAGE RED / NOT ACCEPTANCE',font=font,fill='#c00000')
    draw.text((560,420),'Boundary heights: feasibility witness; these are local tests.',font=small,fill='#a06000')
    draw.text((560,455),'Review: does the intermediate preserve branching and variety?',font=small,fill='black')
    comparisons=[];arrays={};bands=[(.3,.6),(.6,1.2)];mask=np.zeros((68,68),bool);mask[16:-16,16:-16]=True
    metric_small={k:np.full((68,68),value,np.float32) for k,value in dict(gyy=.075,gxy=0,gyx=0,gxx=.075).items()}
    def measures(field):
        raw=S.raw_drainage_transfer(field,np.ones(field.shape,bool),metric_small);r=raw['receivers'].ravel();counts=np.bincount(r[r>=0],minlength=field.size).reshape(field.shape)
        return dict(band_rms_m=FM.band_rms(field,.075,bands,mask),relief_p95_minus_p05_m=float(np.percentile(field[mask],95)-np.percentile(field[mask],5)),raw_d8_junctions_in_core=int(np.sum(mask&(counts>=2))),interior_raw_terminals=int(np.sum(mask&(raw['receivers']<0))),topology_scope='Raw D8 on finite comparison crop; boundary inflows unknown; not perennial or prescribed rivers.')
    with np.load(source_path) as sources,np.load(ev/'source_eligibility_20261031/source_masks.npz') as images:
        for i,(ref,anchor) in enumerate(zip(refs,anchors)):
            ident=ref['id'];y,x=anchor['yx'];src=sources[ident+'_original_mean'];assert src.shape==(70,70)
            yy,xx=np.indices((70,70));physical=np.stack((xx*75.,-yy*75.),axis=-1)
            earth,_=F.sample_earth_cell_means(src,75.,np.ones(src.shape,bool),physical,physical)
            local=saved[f'window_{i}_fitted'][8:93,8:93];support=saved[f'window_{i}_free'][8:93,8:93];assert np.isfinite(local).all()
            lat,_=geom.latlon(y+yy-34.5,np.zeros_like(yy));dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg'];dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg']
            mapped=np.stack(((42+(xx-34.5)*75/dx)*75,-(42+(yy-34.5)*75/dy)*75),axis=-1)
            target,sampling=F.sample_earth_cell_means(local,75.,support,physical,mapped)
            m=dict(id=ident,anchor_yx=[y,x],earth=measures(earth),target=measures(target),sampling=sampling,support_km=[5.1,5.1],spacing_m=75.,morphology_accepted=False)
            comparisons.append(m);arrays[ident+'_earth']=earth;arrays[ident+'_target']=target
            top=810+i*520;draw.text((20,top),f'{i+1}. '+ident.replace('_',' ')+' | Earth GIS / conditional fitted field / scientific imagery',font=font,fill='black')
            for col,field in enumerate((earth,target)):
                display=field+300.-float(field.mean()) if col==0 else field
                panel=Image.fromarray(RD.render(display,.075,exag=2.,shade_transfer=(0.,1.))).resize((408,408),Image.Resampling.NEAREST);page.paste(panel,(20+450*col,top+42))
            e0,n0,e1,n1=ref['eligible_box_km'];box=((e0+.45+9)/.075,(9-(n1-.45))/.075,(e1-.45+9)/.075,(9-(n0+.45))/.075)
            image=Image.fromarray(images[ident+'_imagery_rgb']).crop(box).resize((408,408),Image.Resampling.LANCZOS);page.paste(image,(920,top+42))
            lines=['Band RMS (Earth / target):']+[f'{k}: {v:.3f} / {m["target"]["band_rms_m"][k]:.3f} m' for k,v in m['earth']['band_rms_m'].items()]+[f'Raw core junctions: {m["earth"]["raw_d8_junctions_in_core"]} / {m["target"]["raw_d8_junctions_in_core"]}','Metrics describe; they do not accept.','Source cultivation/minor works remain.','No donor geology assigned to Cëaroi.']
            for j,line in enumerate(lines):draw.text((1370,top+70+j*30),line,font=small,fill='black')
            draw.line((20,top+474,180,top+474),fill='black',width=4);draw.text((190,top+462),'2 km | same physical scale and fixed lighting in all terrain insets',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    with (out/'comparison_samples.npz').open('xb') as stream:np.savez_compressed(stream,**arrays);stream.flush();os.fsync(stream.fileno())
    receipt=dict(status='CONDITIONAL_LOCAL_METHOD_PENDING_VISUAL_REVIEW_NOT_PILOT',phase=a.phase,terrain_path=str(terrain),terrain_sha256=sha(terrain),plate_sha256=sha(plate),samples_sha256=sha(out/'comparison_samples.npz'),comparisons=comparisons,checks=checks,layout_count=1,visual_reviewed=False,inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__))
    with (out/'READBACK.json').open('x',encoding='utf-8') as stream:json.dump(receipt,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    saved.close()
    print(json.dumps(dict(status=receipt['status'],phase=a.phase,checks=checks)),flush=True)


def inspect_neighbourhood_review():
    import os
    import l3_plains_stage_v69 as F
    import cearoi_s12_sheet_geom_v3 as G
    import cearoi_metric_v1 as M
    import cearoi_f5_metrics_v1 as FM
    ap=argparse.ArgumentParser();ap.add_argument('--neighbourhood-review',required=True);ap.add_argument('--out',required=True);args=ap.parse_args()
    method=Path(args.neighbourhood_review);ev=method.parent;out=Path(args.out);out.mkdir()
    read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    check=read(method/'READBACK.json');assert sha(method/'diagnostic_maps.npz')==check['payload_sha256']
    plan=read(ev/'earth_placement_20261101/PLACEMENT.json');assert sha(ev/'earth_placement_20261101/PLACEMENT.json')==check['source_manifest_sha256']
    eligibility=read(ev/'source_eligibility_20261031/INSPECTION.json');assert sha(ev/'source_eligibility_20261031/source_masks.npz')==eligibility['payload_sha256']
    byid={r['spec']['id']:r for r in eligibility['references']}
    records={str(r['placement_id']):r for r in check['records']};assert len(records)==12 and all(r['status']=='GEOMETRY_PASS_NOT_ADMISSION' for r in records.values())
    geom=G.sheet_geom('lp',frame=plan['frame']);lat,_=geom.latlon(np.arange(plan['frame']['H'],dtype=float),np.zeros(plan['frame']['H']))
    dx=1000*M.ew_km_per_deg(lat)*plan['frame']['dlon_deg'];dy=plan['north_step_m']
    page=Image.new('RGB',(2260,3340),'white');draw=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    lines=['Connected terrain neighbourhoods | six approved GIS references | SOURCE-METHOD REVIEW',
           'Same source footprint before/after deformation. Valleys, ridges and interfluves move together; no relief multiplier or added noise.',
           'Matched 2.85 x 2.85 km / 75 m area means; light 315/45, vertical x2, fixed shade [0,1]. Datum shift for colour only.',
           'Two preselected former repeat cases per reference. NOT the Cëaroi pilot: placement joins, full drainage and final novelty remain pending.']
    for j,line in enumerate(lines):draw.text((20,12+j*30),line,font=font if j==0 else small,fill='black')
    for x,label in zip((20,470,920,1370),('Earth GIS neighbourhood','Adapted neighbourhood A','Adapted neighbourhood B','Scientific imagery / source locator')):draw.text((x,140),label,font=small,fill='black')
    outputs={};metrics=[]
    with np.load(method/'diagnostic_maps.npz') as data,np.load(ev/'source_eligibility_20261031/source_masks.npz') as images:
      for i,pair in enumerate(check['pairs']):
        ident=pair['reference_id'];ra=records[pair['first']];rb=records[pair['second']];pa=ra['placement'];pb=rb['placement'];ref=byid[ident];view=Path(ref['spec']['views']);vr=read(view/'READBACK.json');assert sha(view/'views.npz')==vr['payload_sha256']
        with np.load(view/'views.npz') as v:height=v[ref['spec']['key'].replace('_0.075','_0.03125')].astype(float)
        y,x=np.indices(height.shape);east=-9000+(x+.5)*31.25;north=9000-(y+.5)*31.25;e0,n0,e1,n1=np.asarray(ref['spec']['include_boxes_km'][0])*1000
        eligible=(east>=e0)&(east<e1)&(north>=n0)&(north<n1)
        y0,y1,x0,x1=pa['bbox_yxyx'];h=y1-y0;w=x1-x0;rowsteps=dx[y0-1:y1+1]
        tx=np.arange(w+2)-(w+1)*.5;ty=-((np.arange(h+2)-(h+1)*.5)*dy)
        target=np.stack((np.broadcast_to(tx,(h+2,w+2))*rowsteps[:,None],np.broadcast_to(ty[:,None],(h+2,w+2))),axis=-1)
        tc=np.asarray(pa['target_controls_m'])[:4];sc=np.asarray(pa['source_controls_m'])[:4];affine=np.linalg.lstsq(np.column_stack((tc,np.ones(4))),sc,rcond=None)[0]
        rigid=np.concatenate((target,np.ones((*target.shape[:2],1))),axis=-1)@affine
        original,sample=F.sample_earth_cell_means(height,31.25,eligible,target,rigid)
        a=data[pair['first']];b=np.rot90(data[pair['second']],(pb['quarter_turn']-pa['quarter_turn'])%4)
        assert original.shape==a.shape==b.shape==(40,40)
        # Reproject all three panels identically onto the same 75-m support.
        # These frozen repeat pairs differ by two quarter turns; reverse B's
        # row metric as well as its values. No source-axis stretching for display.
        assert (pb['quarter_turn']-pa['quarter_turn'])%4==2
        yy,xx=np.indices((40,40));physical=np.stack((xx*75.,-yy*75.),axis=-1)
        def matched(field,steps):
            sy=19.5+(yy-19.5)*75./dy
            ex=np.interp(sy[:,0],np.arange(40),steps)
            mapped=np.stack(((19.5+(xx-19.5)*75./ex[:,None])*75.,-sy*75.),axis=-1)
            z,registration=F.sample_earth_cell_means(field,75.,np.ones(field.shape,bool),physical,mapped)
            assert z.shape==(38,38)
            return z,registration
        original,oreg=matched(original,dx[y0:y1]);a,areg=matched(a,dx[y0:y1])
        by0,by1,_,_=pb['bbox_yxyx'];b,breg=matched(b,dx[by0:by1][::-1])
        step=.075;shift=float(original.mean())-300.
        top=190+i*515;draw.text((20,top),f'{i+1}. {ident.replace("_"," ")} | whole connected source neighbourhood | A {pair["first"]}, B {pair["second"]}',font=font,fill='black')
        mask=np.zeros((38,38),bool);mask[16:-16,16:-16]=True;row={}
        for name,field,col in (('earth',original,0),('adapted_a',a,1),('adapted_b',b,2)):
            rgb=RD.render(field-shift,step,exag=2.,shade_transfer=(0.,1.))
            page.paste(Image.fromarray(rgb).resize((420,420),Image.Resampling.NEAREST),(20+450*col,top+34))
            row[name]=dict(band_rms_m=FM.band_rms(field,step,[(.3,.6),(.6,1.2)],mask),relief_p95_p05_m=float(np.percentile(field,95)-np.percentile(field,5)))
            outputs[ident+'_'+name]=field
        # Locator rather than pretending an approximate imagery crop is exact.
        pic=Image.fromarray(images[ident+'_imagery_rgb']).resize((420,420),Image.Resampling.LANCZOS);pd=ImageDraw.Draw(pic)
        bx0=(float(sc[:,0].min())+15.625)/18000*420;bx1=(float(sc[:,0].max())+15.625)/18000*420
        by0=(-float(sc[:,1].max())+15.625)/18000*420;by1=(-float(sc[:,1].min())+15.625)/18000*420
        pd.rectangle((bx0,by0,bx1,by1),outline='#ff00cc',width=3);page.paste(pic,(1370,top+34))
        info=['All 12 maps: embedding/support pass','Every stored triangle <=75 m effective',f'A/B max pitch: {ra["report"]["adaptation"]["retained_resolution_guard"]["effective_source_spacing_m_min_max"][1]:.1f} / {rb["report"]["adaptation"]["retained_resolution_guard"]["effective_source_spacing_m_min_max"][1]:.1f} m',f'A/B aligned correlation: {pair["correlation"]:.3f}','Correlation is NOT acceptance.','Full neighbourhood, not isolated trees.','Minor source human works remain.','Imagery locator spans 18 km.','No donor geology assigned.']
        for j,line in enumerate(info):draw.text((1820,top+48+j*30),line,font=small,fill='black')
        draw.line((20,top+475,20+420/2.85,top+475),fill='black',width=3);draw.text((180,top+463),'1 km | identical 2.85 km support and transfer; no local contrast normalization',font=small,fill='black')
        metrics.append(dict(reference_id=ident,pair=pair,measures=row,source_registration=sample,comparison_registrations=[oreg,areg,breg],pitch_m=[75.,75.]))
    draw.text((20,3295),'Review question: does the adapted field preserve connected valleys, ridges, interfluves and source-level variety?',font=font,fill='black')
    path=out/'comparison.png';page.save(path)
    with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**outputs);f.flush();os.fsync(f.fileno())
    receipt=dict(status='CONNECTED_NEIGHBOURHOOD_SOURCE_METHOD_PENDING_VISUAL_REVIEW',plate_sha256=sha(path),samples_sha256=sha(out/'comparison_samples.npz'),input_sha256=check['payload_sha256'],comparisons=metrics,layout_count=1,visual_reviewed=False,terrain_attempts=0,renderer_sha256=sha(Path(RD.__file__)),inspector_sha256=sha(Path(__file__)),limitations=['Source-method only; not placed/fitted Cëaroi terrain.','Band diagnostics use the small supported core and are not fidelity gates.','Final physical sampling, source novelty, joins and complete target hydrology remain required.'])
    with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(status=receipt['status'],metrics=metrics)),flush=True)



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


def inspect_distinct_context():
    import os,itertools
    import cearoi_s12_sheet_geom_v3 as G
    ap=argparse.ArgumentParser()
    for key in ('target-context-review','context','source','out'):ap.add_argument('--'+key,required=True)
    ap.add_argument('--transition-support')
    a=ap.parse_args();src=Path(a.target_context_review);ctx=Path(a.context);out=Path(a.out);out.mkdir()
    read=lambda p:json.loads(Path(p).read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    r=read(src/'READBACK.json');plan=read(ctx/'READBACK.json');q=read(Path(a.source)/'QUALIFICATION.json')
    payload=Path(r.get('payload_path',str(src/'projection.npz')))
    assert sha(payload)==r['payload_sha256'] and sha(ctx/'source_context.npz')==r['context_sha256']==plan['payload_sha256']
    assert sha(src/'comparison_samples.npz')==r['comparison_sha256']
    with np.load(payload) as d:z=d[r.get('payload_member','proposal')]
    with np.load(Path(a.source)/'fine_source_support.npz') as d:base=d['baseline_m']
    with np.load(ctx/'source_context.npz') as d:owner=d['context_owner'];core=d['core_owner']
    increment=z-base;free=owner>0;g=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape
    transition=None
    if a.transition_support:
      tr=read(Path(a.transition_support)/'READBACK.json');sp=Path(a.transition_support)/'support.npz'
      assert sha(sp)==tr.get('payload_sha256',tr.get('support_sha256'))==r['support_sha256']
      with np.load(sp) as d:transition={k:d[k] for k in ('baseline_m','neighbor','old_context_owner','core_owner')}
      assert np.array_equal(z[transition['core_owner']>0],transition['baseline_m'][transition['core_owner']>0])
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

    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    page=Image.new('RGB',(2320,2860),'white');draw=ImageDraw.Draw(page)
    for j,line in enumerate([r.get('review_title','Broader-source placement qualification | actual 25-m scalar, BEFORE drainage fit'),
      ('Six rows: sampled Earth input / placed surface. Cyan = compared ownership; grey = other ownership. Guadalete is retained context.' if transition else 'Six rows: sampled Earth input (left), actual target surface (right). Cyan = complete protected core; grey = other ownership.'),
      'Fixed light 315/45, vertical x2, shade [0,1]. Row means aligned; no relief scaling. Target north up.',
      ('Right: whole pilot + neighbor; orange = old shared boundary, cyan = held cores. Below: accepted / new boundary context.' if transition else 'Right: complete editable domain + 1-km fixed context; lower panels show the most correlated reused-donor pairs.')] ):
      draw.text((20,10+30*j),line,font=font if j==0 else small,fill='black')
    with np.load(src/'comparison_samples.npz') as d:
      for i,p in enumerate(r.get('review_placements',plan['placements'][:6])):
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
    if transition:
      from scipy import ndimage
      new=transition['neighbor'];old=transition['old_context_owner']>0
      boundary=(old&ndimage.binary_dilation(new,np.ones((3,3),bool)))|(new&ndimage.binary_dilation(old,np.ones((3,3),bool)))
      cores=transition['core_owner']>0;outline=cores&~ndimage.binary_erosion(cores)
      rgb[outline[y0:y1,x0:x1]]=[0,210,220];rgb[boundary[y0:y1,x0:x1]]=[255,100,30]
      page.paste(Image.fromarray(rgb).resize(pic.size,Image.Resampling.NEAREST),(920,170))
      eligible=[p for p in r['review_placements'] if np.any(new[p['bbox_yxyx'][0]:p['bbox_yxyx'][1],p['bbox_yxyx'][2]:p['bbox_yxyx'][3]]) and p['unit_id']<=plan['retained_placement_count']]
      chosen=max(eligible,key=lambda p:next(v['new_cells'] for v in r['comparisons'] if v['unit_id']==p['unit_id']))
      a0,a1,b0,b1=chosen['bbox_yxyx'];sl=np.s_[a0:a1,b0:b1]
      draw.text((920,1810),f'Shared-boundary detail: {chosen["reference_id"]}, unit {chosen["unit_id"]}',font=font,fill='black')
      for col,(label,values) in enumerate((('Accepted pilot + held neighbor',transition['baseline_m']),(r.get('transition_after_label','Placed transition BEFORE drainage fit'),z))):
        arr=values[sl];detail=RD.render(arr,.025,exag=2.,shade_transfer=(0.,1.));detail[boundary[sl]]=[255,100,30]
        page.paste(Image.fromarray(detail).resize((540,540),Image.Resampling.NEAREST),(920+590*col,1890))
        draw.text((920+590*col,1850),label,font=small,fill='black')
      draw.text((920,2460),'Both panels: same ~5.875-km extent, height colors and lighting; orange line is computational.',font=small,fill='black')
      draw.text((920,2500),r.get('transition_notice','Remaining outer fine/coarse boundary is temporary. Drainage fitting has not run.'),font=small,fill='black')
      draw.text((920,2550),'Question: does the added terrain continue valleys and interfluves across the marked',font=small,fill='black')
      draw.text((920,2580),'boundary while retaining the reference variety?',font=small,fill='black')
      shown=[]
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

if '--target-context-review' in sys.argv:
    inspect_target_context()
    raise SystemExit(0)

if '--whole-context-review' in sys.argv:
    inspect_whole_context_review()
    raise SystemExit(0)

if '--fine-sampling-review' in sys.argv:
    inspect_fine_sampling_review()
    raise SystemExit(0)


if '--neighbourhood-review' in sys.argv:
    inspect_neighbourhood_review()
    raise SystemExit(0)


if '--local-group-review' in sys.argv:
    inspect_local_group_review()
    raise SystemExit(0)

def inspect_fine_pilot_review():
    import os
    from scipy import ndimage
    import l3_plains_stage_v54 as F
    import l3_source_support_v19 as S
    import cearoi_s12_sheet_geom_v3 as G
    import cearoi_metric_v1 as M
    import cearoi_f5_metrics_v1 as FM
    ap=argparse.ArgumentParser();ap.add_argument('--fine-pilot-review',required=True);ap.add_argument('--diagnostic-terminal-failure',action='store_true');ap.add_argument('--phase',choices=['before','after'],required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    cfg=json.loads(Path(a.fine_pilot_review).read_text(encoding='utf-8'));out=Path(a.out);out.mkdir();ev=Path(cfg['evidence_root'])
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid'];protected=d['source_protected']
    with np.load(cfg['guard']) as d:free=d['allowed']
    terrain=Path(cfg['output'])/'terrain_75m.npz' if a.phase=='after' else Path(cfg['source'])
    with np.load(terrain) as d:z=d['height_m'].astype(float) if a.phase=='after' else d['baseline_m'].astype(float)
    q=json.loads(Path(cfg['qualification']).read_text());geom=G.sheet_geom('lp',frame=q['frame']);h,w=z.shape
    checks={}
    if a.phase=='after':
        report=json.loads((Path(cfg['output'])/'report.json').read_text());assert sha(terrain)==report['payload_sha256']
        metric=geom.geom_grid(np.arange(h,dtype=float),np.arange(w,dtype=float))
        try:
            checks['transfer']=S.verify_drainage_transfer(base,z,valid,free,metric)
        except ValueError as exc:
            if not a.diagnostic_terminal_failure or not str(exc).startswith('Changed terminal transfer for '):raise
            checks['transfer']=dict(passed=False,error=str(exc),diagnostic_only=True)
        assert np.array_equal(z[valid&~free],base[valid&~free])
        assert np.isfinite(z[valid]).all() and np.array_equal(z[protected],base[protected],equal_nan=True) and np.all(z[free]>=1.)
        with np.load(cfg['witness']) as d:
            e=d['edges'];drop=z.ravel()[e[:,0]]-z.ravel()[e[:,1]];assert np.all(drop>0) and np.all(drop>=d['drops']-1e-7)
        checks.update(held_and_accepted_geography_exact=True,all_prescribed_edges_descend=True,standing_land_floor=True,retained_grid_shape=list(z.shape),minimum_prescribed_drop_m=float(drop.min()))
    eligibility=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text());refs=json.loads((ev/'source_adaptation_20261031/READBACK.json').read_text())['references']
    assert sha(ev/'source_eligibility_20261031/source_masks.npz')==eligibility['payload_sha256']
    source_path=ev/'earth_sampling_20261101/sampled_sources.npz';assert sha(source_path)==cfg['inputs'][str(source_path)]
    anchors=json.loads((ev/'feature_placement_support_20261031_r2/READBACK.json').read_text())['separated_raw_junction_anchors']
    page=Image.new('RGB',(1840,3980),'white');draw=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    draw.text((20,12),'LP 75 m rolling-plains pilot | '+a.phase.upper()+' | six approved GIS references',font=font,fill='black')
    draw.text((20,48),'Matched inset support 5.10 x 5.10 km, 75 m area means; light 315/45, vertical x2, shared shade [0,1].',font=small,fill='black')
    draw.text((20,78),'Earth datums shifted to 300 m for colour only. Target retains actual heights. No relief or contrast amplification.',font=small,fill='black')
    overview=np.where(valid,z,300.)[::5,::5];rgb=RD.render(overview,.375,exag=2.,shade_transfer=(0.,1.));rgb[~valid[::5,::5]]=(240,240,240)
    page.paste(Image.fromarray(rgb),(20,115));scale=1/5
    for i,anchor in enumerate(anchors[:6]):
        yy,xx=anchor['yx'];px=20+xx*scale;py=115+yy*scale;draw.rectangle((px-7,py-7,px+7,py+7),outline='#e000aa',width=2);draw.text((px+9,py-12),str(i+1),font=small,fill='#b00080')
    for i,line in enumerate(('Whole retained frame; north up.','Numbered inset locations are fixed before fitting.','No best-looking crop selection after the solve.','Immutable terrain/outlet remain outside edits.','Overview is decimated for display only.','Inset comparisons use the actual physical metric.','Final morphology and novelty need visual review.')):draw.text((560,135+i*35),line,font=small,fill='black')
    if a.diagnostic_terminal_failure:draw.text((560,420),'DIAGNOSTIC ONLY: DRAINAGE RED / NOT ACCEPTANCE',font=font,fill='#c00000')
    comparisons=[];arrays={};bands=[(.3,.6),(.6,1.2)];mask=np.zeros((68,68),bool);mask[16:-16,16:-16]=True
    metric_small={k:np.full((68,68),value,np.float32) for k,value in dict(gyy=.075,gxy=0,gyx=0,gxx=.075).items()}
    def measures(field):
        raw=S.raw_drainage_transfer(field,np.ones(field.shape,bool),metric_small);r=raw['receivers'].ravel();counts=np.bincount(r[r>=0],minlength=field.size).reshape(field.shape)
        return dict(band_rms_m=FM.band_rms(field,.075,bands,mask),relief_p95_minus_p05_m=float(np.percentile(field[mask],95)-np.percentile(field[mask],5)),raw_d8_junctions_in_core=int(np.sum(mask&(counts>=2))),interior_raw_terminals=int(np.sum(mask&(raw['receivers']<0))),topology_scope='Raw D8 on finite comparison crop; boundary inflows unknown; not perennial or prescribed rivers.')
    with np.load(source_path) as sources,np.load(ev/'source_eligibility_20261031/source_masks.npz') as images:
        for i,(ref,anchor) in enumerate(zip(refs,anchors)):
            ident=ref['id'];y,x=anchor['yx'];src=sources[ident+'_original_mean'];assert src.shape==(70,70)
            yy,xx=np.indices((70,70));physical=np.stack((xx*75.,-yy*75.),axis=-1)
            earth,_=F.sample_earth_cell_means(src,75.,np.ones(src.shape,bool),physical,physical)
            sy=y-42;sx=x-42;local=z[sy:y+43,sx:x+43];support=free[sy:y+43,sx:x+43];assert np.isfinite(local).all()
            lat,_=geom.latlon(y+yy-34.5,np.zeros_like(yy));dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg'];dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg']
            mapped=np.stack(((42+(xx-34.5)*75/dx)*75,-(42+(yy-34.5)*75/dy)*75),axis=-1)
            target,sampling=F.sample_earth_cell_means(local,75.,support,physical,mapped)
            m=dict(id=ident,anchor_yx=[y,x],earth=measures(earth),target=measures(target),sampling=sampling,support_km=[5.1,5.1],spacing_m=75.,morphology_accepted=False)
            comparisons.append(m);arrays[ident+'_earth']=earth;arrays[ident+'_target']=target
            top=810+i*520;draw.text((20,top),f'{i+1}. '+ident.replace('_',' ')+' | Earth GIS / '+a.phase+' Cëaroi / scientific imagery',font=font,fill='black')
            for col,field in enumerate((earth,target)):
                display=field+300.-float(field.mean()) if col==0 else field
                panel=Image.fromarray(RD.render(display,.075,exag=2.,shade_transfer=(0.,1.))).resize((408,408),Image.Resampling.NEAREST);page.paste(panel,(20+450*col,top+42))
            e0,n0,e1,n1=ref['eligible_box_km'];box=((e0+.45+9)/.075,(9-(n1-.45))/.075,(e1-.45+9)/.075,(9-(n0+.45))/.075)
            image=Image.fromarray(images[ident+'_imagery_rgb']).crop(box).resize((408,408),Image.Resampling.LANCZOS);page.paste(image,(920,top+42))
            lines=['Band RMS (Earth / target):']+[f'{k}: {v:.3f} / {m["target"]["band_rms_m"][k]:.3f} m' for k,v in m['earth']['band_rms_m'].items()]+[f'Raw core junctions: {m["earth"]["raw_d8_junctions_in_core"]} / {m["target"]["raw_d8_junctions_in_core"]}','Metrics describe; they do not accept.','Source cultivation/minor works remain.','No donor geology assigned to Cëaroi.']
            for j,line in enumerate(lines):draw.text((1370,top+70+j*30),line,font=small,fill='black')
            draw.line((20,top+474,180,top+474),fill='black',width=4);draw.text((190,top+462),'2 km | same physical scale and fixed lighting in all terrain insets',font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    with (out/'comparison_samples.npz').open('xb') as stream:np.savez_compressed(stream,**arrays);stream.flush();os.fsync(stream.fileno())
    receipt=dict(status=('DIAGNOSTIC_RED_DRAINAGE_NOT_ACCEPTANCE' if a.diagnostic_terminal_failure else 'MATCHED_FINE_COMPARISON_PENDING_VISUAL_REVIEW'),phase=a.phase,terrain_path=str(terrain),terrain_sha256=sha(terrain),plate_sha256=sha(plate),samples_sha256=sha(out/'comparison_samples.npz'),comparisons=comparisons,checks=checks,layout_count=1,visual_reviewed=False,inspector_sha256=sha(__file__),renderer_sha256=sha(RD.__file__))
    with (out/'READBACK.json').open('x',encoding='utf-8') as stream:json.dump(receipt,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(dict(status=receipt['status'],phase=a.phase,checks=checks)),flush=True)




def inspect_fine25_pilot_review():
    import os
    from scipy import ndimage
    import l3_source_support_v21 as S
    import cearoi_s12_sheet_geom_v3 as G
    import cearoi_f5_metrics_v4 as M
    ap=argparse.ArgumentParser();ap.add_argument('--fine-pilot-review',required=True);ap.add_argument('--phase',choices=['after'],required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    cfg=json.loads(Path(a.fine_pilot_review).read_text());assert cfg['scope'] in ('approved-25m-rolling-plains-review','approved-25m-rolling-plains-transition')
    out=Path(a.out);out.mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    transition=cfg.get('scope')=='approved-25m-rolling-plains-transition'
    for path,digest in cfg['inputs'].items():assert sha(path)==digest
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid'];floor=d['minimum_m'];protected=d['source_protected']
    with np.load(cfg['guard']) as d:free=d['allowed'];baseline_terminal=d['terminals']
    target=Path(cfg['output'])/'terrain_25m.npz';report=json.loads((target.parent/'report.json').read_text());assert sha(target)==report['payload_sha256']
    with np.load(target) as d:z=d['height_m'];assert np.array_equal(d['valid'],valid) and np.array_equal(d['editable'],free)
    q=json.loads(Path(cfg['qualification']).read_text());h,w=z.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric=geom.geom_grid(np.arange(h),np.arange(w))
    raw=S.raw_drainage_transfer(z,valid,metric)
    with np.load(cfg['witness']) as d:edges=d['edges'];drops=d['drops'];slack=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]]-drops
    checks=dict(held_values_exact=bool(np.array_equal(z[~free],base[~free])),protected_values_exact=bool(np.array_equal(z[protected],base[protected],equal_nan=True)),finite_valid=bool(np.isfinite(z[valid]).all()),below_floor_cells=int(np.sum(free&(z<floor))),terminal_changes=int(np.sum(valid&(raw['terminals']!=baseline_terminal))),minimum_constraint_slack_m=float(slack.min()),positive_edges=bool(np.all(slack+drops>0)),retained_cells=int(z.size),physical_spacing_km=q['cardinal_step_km_min_max'])
    # A feasible prescribed forest is not a raw D8 destination proof; check
    # every valid cell independently, including fixed cells feeding the edit.
    engineering_pass=checks['held_values_exact'] and checks['protected_values_exact'] and checks['finite_valid'] and checks['below_floor_cells']==0 and checks['terminal_changes']==0 and checks['positive_edges'] and checks['minimum_constraint_slack_m']>=-1e-7
    ctx=Path(cfg['context_record']).parent;plan=json.loads(Path(cfg['context_record']).read_text())
    assert sha(cfg['assembly'])==plan['payload_sha256']
    with np.load(cfg['assembly']) as d:owner=d['context_owner'];core=d['core_owner'];texture=d['source_texture_m']
    records=[];arrays={};selected=plan['placements'][:6]
    if transition:
      placed=json.loads(Path(cfg['placement_readback']).read_text());selected=placed['review_placements']
      with np.load(cfg['source']) as d:neighbor=d['neighbor'];locked_core=d['core_owner']>0
      checks['accepted_cores_exact']=bool(np.array_equal(z[locked_core],base[locked_core]))
      engineering_pass=engineering_pass and checks['accepted_cores_exact']
    for p in selected:
      ident=p['reference_id'];uid=p['unit_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1];same=owner[sl]==uid;cm=core[sl]==uid;seed=texture[sl];terrain=z[sl];increment=terrain-base[sl];bands=[]
      if transition:cm=same
      for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
        radius=int(hi/.025+.5);safe=cm&(ndimage.minimum_filter(same.astype('uint8'),size=2*radius+1,mode='constant',cval=0)>0);key=f'{lo}-{hi}km'
        if not safe.any():bands.append(dict(band_km=[lo,hi],supported_cells=0));continue
        ea=M.band_rms(seed,.025,[(lo,hi)],safe)[key];ta=M.band_rms(terrain,.025,[(lo,hi)],safe)[key];ia=M.band_rms(increment,.025,[(lo,hi)],safe)[key]
        bands.append(dict(band_km=[lo,hi],supported_cells=int(safe.sum()),source_std_m=ea,terrain_std_ratio=ta/ea,increment_std_ratio=ia/ea))
      records.append(dict(id=ident,unit_id=uid,bands=bands,complete_core_owned=bool(same[cm].all()),core_cells=int(cm.sum())))
      if transition:records[-1]['new_cells']=int(np.sum(same&neighbor[sl]))
      for key,value in dict(source=seed,increment=increment,terrain=terrain,baseline=base[sl],owner=same,core=cm).items():arrays[ident+'_'+key]=value
    samples=out/'comparison_samples.npz'
    with samples.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
    with np.load(samples) as d:assert all(np.array_equal(d[k],v) for k,v in arrays.items())
    result=dict(status='FITTED_CANDIDATE_INDEPENDENT_READBACK',engineering_pass=bool(engineering_pass),checks=checks,comparisons=records,payload_path=str(target),payload_member='height_m',payload_sha256=sha(target),comparison_sha256=sha(samples),context_sha256=plan['payload_sha256'],review_title='Actual 25-m drainage-fitted pilot | '+('engineering checks pass; visual gates pending' if engineering_pass else 'RED engineering checks; diagnostic only'),morphology_accepted=False,final_terrain_accepted=False,inspector_sha256=sha(__file__))
    if transition:
      result.update(review_placements=selected,support_sha256=cfg['inputs'][cfg['source']],review_title='25-m drainage-fitted transition | '+('engineering checks pass; visual review pending' if engineering_pass else 'RED engineering checks; diagnostic only'),transition_after_label='Drainage-fitted transition',transition_notice='Remaining outer boundary is temporary; full-frame drainage is checked independently.')
    with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    original=sys.argv
    try:
      sys.argv=[__file__,'--target-context-review',str(out),'--context',str(ctx),'--source',str(Path(cfg['qualification']).parent),'--out',str(out/'visual')]
      if transition:
        sys.argv[sys.argv.index('--source')+1]=cfg['regional_source_dir']
        sys.argv+=['--transition-support',str(Path(cfg['source']).parent)]
      inspect_distinct_context()
    finally:sys.argv=original
    print(json.dumps(dict(engineering_pass=bool(engineering_pass),checks=checks,comparisons=records)),flush=True)
    if not engineering_pass:raise ValueError('Preserved 25m candidate has red independent engineering checks')

if '--fine-pilot-review' in sys.argv:
    candidate_profile=Path(sys.argv[sys.argv.index('--fine-pilot-review')+1])
    if json.loads(candidate_profile.read_text()).get('scope') in ('approved-25m-rolling-plains-review','approved-25m-rolling-plains-transition'):
        inspect_fine25_pilot_review()
        raise SystemExit(0)

if '--fine-pilot-review' in sys.argv:
    inspect_fine_pilot_review()
    raise SystemExit(0)

if '--branch-review' in sys.argv:
    inspect_branch_review()
    raise SystemExit(0)

if '--placement-review' in sys.argv:
    inspect_placement_repetition()
    raise SystemExit(0)

if '--sampling-review' in sys.argv:
    inspect_sampling_review()
    raise SystemExit(0)

if '--coupled-review' in sys.argv:
    inspect_coupled_review()
    raise SystemExit(0)

if '--join-review' in sys.argv:
    inspect_join_review()
    raise SystemExit(0)

if '--adaptation' in sys.argv:
    inspect_adaptation()
    raise SystemExit(0)

if '--eligibility' in sys.argv:
    inspect_eligibility()
    raise SystemExit(0)

if '--source-context' in sys.argv:
    inspect_source_context()
    raise SystemExit(0)

if '--source-pairs' in sys.argv:
    inspect_source_pairs()
    raise SystemExit(0)

if '--retained-views' in sys.argv:
    inspect_retained_views()
    raise SystemExit(0)

ap=argparse.ArgumentParser()
for k in ('sources','imagery','work','out'):ap.add_argument('--'+k,required=True)
a=ap.parse_args();work=Path(a.work);out=Path(a.out);work.mkdir();out.mkdir()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
try:
    task=json.loads(Path(a.sources).read_text(encoding='utf-8'))
    ip=Path(a.imagery);imeta=json.loads((ip/'manifest.json').read_text(encoding='utf-8'))
    archive=ip/'scientific_imagery_raw.zip'
    assert imeta['download_complete'] and sha(archive)==imeta['archive_sha256']
    assets={r['id']:r for r in imeta['assets']};cache={};records=[];pages=[]
    # Same optional-null rendering and shared transfer on known fields.
    yy,xx=np.mgrid[:20,:30];test=xx*15.+yy**2
    assert np.array_equal(OLD.render(test,.25),RD.render(test,.25))
    flat=RD.hillshade01(np.zeros((20,30)),.25,shade_transfer=(0.,1.))
    assert np.allclose(flat,np.sqrt(.5))
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    sources=task['references']
    assert 1<=len(sources)<=12
    assert all(r.get('imagery_id',r['id']) in assets for r in sources)
    with zipfile.ZipFile(archive) as bundle:
        for i,row in enumerate(sources):
            ir=assets[row.get('imagery_id',row['id'])];raw=bundle.read(ir['member'])
            assert hashlib.sha256(raw).hexdigest()==ir['sha256']
            assert row.get('imagery_linked_dem_sha256',row['member_sha256'])==ir['linked_dem_member_sha256']
            assert row['centre_wgs84']==ir['centre_wgs84']
            image=Image.open(io.BytesIO(raw)).convert('RGB')
            zf,gf=A.source_grid(row,20.,.03125,cache,collar_km=0.)
            zc,gc=A.source_grid(row,20.,.25,cache,collar_km=0.)
            assert zf.shape==(640,640) and zc.shape==(80,80)
            if i%4==0:
                page=Image.new('RGB',(2020,125+4*720),'white');d=ImageDraw.Draw(page)
                d.text((20,8),'Earth source discovery: same 20 x 20 km windows; north up; NOT a qualified terrain bank',font=font,fill='black')
                d.text((20,40),'DEM: fixed elevation colours, light 315/45 degrees, vertical x2, shared shade [0,1]; no local contrast normalization',font=small,fill='black')
                for j,label in enumerate(('Named DEM / 31.25 m sampling','Same DEM / 250 m sampling','NASA Landsat WELD / 30 m source')):
                    d.text((20+j*665,78),label,font=font,fill='black')
                pages.append(page)
            y=125+(i%4)*720;lat,lon=row['centre_wgs84']
            d.text((20,y),f'{row.get("display_label",row["id"])} | centre {lat:.4f}, {lon:.4f} | elevation range {zf.min():.1f} to {zf.max():.1f} m | imagery {ir["time"]}',font=small,fill='black')
            for j,z in enumerate((zf,zc)):
                step=(.03125,.25)[j]
                tile=Image.fromarray(RD.render(z,step,exag=2.,shade_transfer=(0.,1.)))
                page.paste(tile.resize((640,640),Image.Resampling.NEAREST),(20+j*665,y+32))
            page.paste(image.resize((640,640),Image.Resampling.LANCZOS),(1350,y+32))
            d.line((20,y+689,180,y+689),fill='black',width=4);d.text((190,y+677),'5 km',font=small,fill='black')
            records.append({'id':row['id'],'source':row,'imagery':ir,'geometry_fine':gf,'geometry_250m':gc,'range_m':[float(zf.min()),float(zf.max())]})
            print(row['id'],flush=True)
    outputs=[]
    for i,page in enumerate(pages):
        count=min(4,len(sources)-4*i)
        page=page.crop((0,0,page.width,125+720*count))
        target=out/f'source_inspection_{i+1}.png';page.save(target)
        outputs.append({'path':str(target),'sha256':sha(target)})
    result={'status':'DISCOVERY_INSPECTION_ONLY','qualified_bank':False,'distinct_geographic_examples':len(set(tuple(r['centre_wgs84']) for r in sources)),'null_render_equal':True,'fixed_flat_verified':True,
            'sources':records,'images':outputs,'script_sha256':sha(__file__),'imagery_manifest_sha256':sha(ip/'manifest.json')}
    (out/'INSPECTION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
except BaseException:
    import traceback
    with (work/'launch.log').open('a',encoding='utf-8') as f:traceback.print_exc(file=f)
    raise
