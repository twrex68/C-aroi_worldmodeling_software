"""Extend inspector39 with saved profile-repair review; old functions exact.
REUSE CHECK: inspector39's six-window layout and render2 fixed transfer remain.
Source23 supplies the existing raw course for the strongest-cut profile; no
source re-extraction, terrain shaping, contrast rescale or new review framework.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1]
old=(p/'_scratch/earth_source_inspection_20261031_v39.py').read_text(encoding='utf-8')
fn=r'''def inspect_profile_repair():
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
        value=lo+(hi-lo)*tick/4;yp=bottom-(bottom-top)*tick/4;draw.line((left,yp,right,yp),fill='#dddddd');draw.text((left+4,yp-22),f'{value:.2f}',font=small,fill='#555555')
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

'''
pos=old.index('def inspect_physical_step(');new=old[:pos]+fn+old[pos:]
target=p/'_scratch/earth_source_inspection_20261031_v40.py';assert not target.exists();target.write_text(new,encoding='utf-8')
funcs=lambda s:{n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
a,b=funcs(old),funcs(new);assert all(b[k]==v for k,v in a.items());print(target)
