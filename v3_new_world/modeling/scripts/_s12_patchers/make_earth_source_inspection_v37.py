"""Extend existing inspector with actual fine-catchment morphology views.
Reuse retained mapped GIS pixels, renderer2, accepted sections and readbacks.
All inherited rendering functions remain AST-identical.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];src=p/'_scratch/earth_source_inspection_20261031_v36.py';s=src.read_text(encoding='utf-8')
extra=r'''
def inspect_fine_grade():
    import os
    from scipy import ndimage
    import cearoi_f5_metrics_v4 as M
    ap=argparse.ArgumentParser();ap.add_argument('--fine-grade',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    ev=Path(a.fine_grade);out=Path(a.out);out.mkdir();read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    src=ev/'holistic_fine_grade_fit_20261103_r2';qr=read(ev/'holistic_fine_grade_readback_20261103/READBACK.json');pr=read(ev/'holistic_fine_profile_final_20261103/READBACK.json')
    assert sha(src/'diagnostic_surface.npz')==qr['payload_sha256']==pr['surface_sha256'] and qr['actual_draining_analysis_pass']
    with np.load(src/'diagnostic_surface.npz') as d:z=d['height_m']
    with np.load(ev/'holistic_fine_catchment_audit_20261102/support.npz') as d:analysis=d['candidate_2']
    with np.load(ev/'holistic_seed_20261102/source_context.npz') as d:owner=d['context_owner'];texture=d['source_texture_m']
    ctx=read(ev/'holistic_seed_20261102/CONTEXT.json');font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',25);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    page=Image.new('RGB',(2400,3000),'white');draw=ImageDraw.Draw(page)
    lines=['25 m connected catchment | INTERNAL morphology inspection; NOT terrain acceptance',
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
    with np.load(ev/'valley_section_review_20261102_r2/sections.npz') as bank,np.load(ev/'holistic_fine_profile_final_20261103/profiles.npz') as target:
      for i,ref in enumerate(refs):
        yy=1375+i*200;v=target[ref+'_section'];earth=bank[ref+'_height_m'];earth=earth-earth[:,earth.shape[1]//2,None];terrain=v[:,2]-v[len(v)//2,2]
        low=min(float(earth.min()),float(terrain.min()))-2.;high=max(float(earth.max()),float(terrain.max()))+2.
        draw.text((950,yy),ref,font=small,fill='black');left,right,top,bottom=1040,2300,yy+27,yy+165
        draw.rectangle((left,top,right,bottom),outline='#cccccc');draw.text((950,top),f'{high:.0f} m',font=small,fill='black');draw.text((950,bottom-20),f'{low:.0f} m',font=small,fill='black')
        def points(offset,height):return [(left+(float(x)+1000)/2000*(right-left),bottom-(float(y)-low)/(high-low)*(bottom-top)) for x,y in zip(offset,height)]
        for b in earth:draw.line(points(bank[ref+'_offset_m'],b),fill='#999999',width=2)
        draw.line(points(v[:,0],terrain),fill='#c93432',width=3)
        if i==5:draw.text((left,bottom+5),'-1000 m                             0                             +1000 m',font=small,fill='black')
    notices=['Measured full-pilot drainage/context passes; morphology is NOT certified by that result.',
      f'Remaining near-numerical-grade edges: {pr["flat_cells_in_analysis"]}; longest from analysis {pr["maximum_analysis_connected_near_flat_m"]:.0f} m.',
      'Downstream receiving-only flat reaches remain outside this pilot; no physical erosion launched.',
      'Regional placement changed substantially before this local correction; assess organization, banks and joins.',
      'This correction changes heights by at most 3.90 m. Fidelity, novelty and process gates remain required.']
    for i,line in enumerate(notices):draw.text((950,2670+i*40),line,font=small,fill='black')
    plate=out/'comparison.png';page.save(plate)
    report=dict(status='INTERNAL_FINE_MORPHOLOGY_INSPECTION_NOT_ACCEPTANCE',layout_count=1,plates=[dict(path=str(plate),sha256=sha(plate))],surface_sha256=qr['payload_sha256'],comparisons=rows,analysis_cells=int(analysis.sum()),terrain_accepted=False)
    with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

if '--fine-grade' in sys.argv:
    inspect_fine_grade();raise SystemExit(0)

'''
anchor='import cearoi_render_v2 as RD\n';assert s.count(anchor)==1;s=s.replace(anchor,anchor+extra)
target=p/'_scratch/earth_source_inspection_20261031_v37.py';assert not target.exists();target.write_text(s,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(src.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items());print(target)
