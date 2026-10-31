"""Four approved full-result plates; extension of lp_candidate_review_plates_20261028.
REUSE CHECK: inspected that compositor, bed_prefix_plate_20261029, the catalogue,
plates_review_v2 and sheet_geom. Reuse tint/shade, geometry and ETOPO resampling;
replace obsolete red labels and ten-plate layout with the approved four plates.
Scratch compositor only; no terrain writes, new renderer or scientific gate.
"""
import hashlib,json,os,time,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
import plates_review_v2 as R
import cearoi_s12_sheet_geom_v1 as SG
import c1_dem_anchors_v1 as DA
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';t=time.perf_counter()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
breach='--breach-review' in sys.argv
seam='--seam-review' in sys.argv
seam_final='--seam-final-review' in sys.argv
pilot='--detail-pilot' in sys.argv
downstream='--downstream-final-review' in sys.argv or pilot
repair=False;repair_phase='';repair_labels=[]
if downstream:
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--downstream-final-review',action='store_true');ap.add_argument('--contract',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--repair-evidence');ap.add_argument('--detail-pilot',action='store_true');ap.add_argument('--skip-detail',action='store_true');ap.add_argument('--baseline-contract')
    args=ap.parse_args();repair=bool(args.repair_evidence)
    if repair:
        repair_proof=read(Path(args.repair_evidence));assert repair_proof['passed']
        old_routes=read(ev/'downstream_saved_route_trace_20261030/DIAGNOSIS.json')
hydro='--carve-hydro-reference' in sys.argv or breach or seam
carve='--carve-review' in sys.argv or hydro or seam_final or downstream
proof=read(ev/('lone225_v63_full_readback_20261030.json' if carve else 'lp_bed_review_v62_full_readback.json'));audit=read(ev/'bed_full_contacts_20261030.json');assert proof['passed']
out=Path(args.out).resolve() if downstream else root/'Review/overlays and ai output'/('LP_downstream_seam_v12_20261030' if seam_final else 'LP_downstream_seam_stop_20261030' if seam else 'LP_R151_lone225_repaired_20261030' if breach else 'LP_R151_lone225_etopo_20261030' if hydro else 'LP_R151_lone225_carve_20261030' if carve else 'LP_R151_full_review_20261030');assert not out.exists()
paths=[rf/'mountain_lem_20261029_bed_review_v62_lp/lp_lem.npy',rf/'mountain_lem_20261027_candidatefirst_full_v61_lp/lp_lem.npy',rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy']
if carve:paths[:2]=[rf/'mountain_lem_20261030_lone225_carve_v63_lp/lp_lem.npy',paths[0]]
if breach:
    proof=read(rf/'drainage_integrity_20261030_lone225_local_v7_lp/READBACK.json');assert proof['passed']
    paths[:2]=[rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy',paths[0]]
if seam:
    paths[:2]=[rf/'seam_grade_20261030_native_downstream_v9_lp/lp_lem.npy',rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy']
if seam_final:
    proof=read(ev/'seam_native_v12_readback_20261030/READBACK.json');assert proof['passed']
    paths[:2]=[rf/'seam_grade_20261030_native_downstream_v12_lp/lp_lem.npy',rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy']
if downstream and not pilot:
    cfg=read(Path(args.contract));bundle=Path(cfg['output_root'])
    final_row=next(r for r in cfg['stages'] if r['stage']=='final_integrity');final=Path(final_row['height_output']).parent
    qa_row=next(r for r in cfg['stages'] if r['stage']=='routingQA');qa=Path(qa_row['command'][qa_row['command'].index('--out')+1])
    proof=read(final/'READBACK.json');assert proof['passed']
    assert read(qa/'READBACK.json')['passed']
    residual=read(final/'integrity.json')['after']
    paths[:2]=[final/'lp_elev_integrity.npy',rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy']
if pilot:
    cfg=read(Path(args.contract));baseline_cfg=read(Path(args.baseline_contract))
    paths[:2]=[Path(next(r for r in c['stages'] if r['stage']=='stageF')['height_output']) for c in (cfg,baseline_cfg)]
    for p in paths[:2]:assert read(p.parent/'READBACK.json')['passed']
    pilot_samples=np.load(paths[0].parent/'detail_samples.npz');pilot_specs=read(paths[0].parent/'lp_heights_v17.json')['detail_samples']['spec']
if repair:
    paths[1]=rf/'downstream_review_20261030_carved_interiors_lp/drainage_integrity_20261030_native_continuation_lp/lp_elev_integrity.npy'
    paths[2]=rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'
out.mkdir()
surfaces=[np.load(p,mmap_mode='r') for p in paths]
with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:cls=f['source_cls'];lake=f['source_lake_id'];valley=f['source_valley_active'];source_wet=f['source_selected_water']
lab,n=nd.label(cls==5,np.ones((3,3),bool));H,W=cls.shape;geo=SG.sheet_geom('lp',H,W);records=[]
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17);bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',27)
thumb=Image.fromarray(np.where(np.isin(cls[::32,::32],(0,1,2))[...,None],np.array([180,210,229]),np.array([110,140,116])).astype('uint8'));thumb=thumb.resize((110,100))
def text(d,xy,s,f=font,color='#193447'):d.text(xy,s,font=f,fill=color)
def render(a,water,dy,dx,width,height):
    k=min(width/(a.shape[1]*dx),height/(a.shape[0]*dy));q=nd.zoom(np.asarray(a,float),(dy*k,dx*k),order=1);wet=nd.zoom(water.astype('uint8'),(dy*k,dx*k),order=0).astype(bool)
    return Image.fromarray(R.tint_shade(q,wet,1/k,1/k)),k
def plate(code,title,specs,question,notes):
    rh=470 if len(specs)>3 else 610;page=Image.new('RGB',(1900,190+rh*len(specs)+150),'#F5F8F9');d=ImageDraw.Draw(page);d.rectangle((0,0,1900,115),fill='#17394D')
    text(d,(24,18),title,bold,'white');text(d,(24,64),'Downstream land review | north up | fixed 315° / 45° light and height tint | final acceptance pending' if downstream else 'Seam stage only | north up | fixed 315° / 45° light and height tint | later stages not released' if seam_final else 'Stage D review only | north up | fixed 315° / 45° light and height tint | no terrain acceptance',font,'white');coverage=[]
    for i,(label,box,ident,ref) in enumerate(specs):
        top=125+i*rh;y0,x0,y1,x1=box;assert 0<=y0<y1<=H and 0<=x0<x1<=W;ss=np.s_[y0:y1,x0:x1];dy,dx=geo.step_at((y0+y1)/2,(x0+x1)/2)
        lat,lon=[float(np.asarray(v).ravel()[0]) for v in geo.latlon((y0+y1)/2,(x0+x1)/2)];span=((x1-x0)*dx,(y1-y0)*dy)
        text(d,(24,top),f'{label} | {lat:.2f}°N {lon:.2f}°E | {span[0]:.0f} × {span[1]:.0f} km | cell {dx:.2f} × {dy:.2f} km',bold)
        arrays=[np.asarray(a[ss]) for a in surfaces];labels=['C35 / v62 — full Stage D','C34 / v61 — prior full Stage D','F80 — complete chain'];wet=np.isin(cls[ss],(0,1,2))|(lake[ss]>0)|source_wet[ss];steps=[(dy,dx)]*3;waters=[wet]*3;earth_info=None
        if carve:labels=['C35 / v63 — carving preview','C35 / v62 — preserved baseline','F80 — complete-chain reference']
        if seam_final:labels=['Seam v12 — corrected drainage','Accepted carving + outlet repair','F80 — older complete-chain reference']
        if downstream:labels=['Completed downstream land','Accepted carving + outlet repair','F80 — older complete-chain reference']
        if repair:labels=list(repair_labels)
        if pilot:labels=['Single detail pilot','Same-input baseline F','F80 — older complete chain']
        if ref:
            with np.load(rf/'etopo2022_windows_20260924_v1'/f'{ref}.npz') as f:
                earth=DA.resample(f['z'].astype(float),float(np.mean(f['lat'])),2.)
                earth_center=[float(np.mean(f['lat'])),float(np.mean(f['lon']))]
            ny,nx=min(earth.shape[0],round(span[1]/2)),min(earth.shape[1],round(span[0]/2));ey,ex=np.array(earth.shape)//2;earth=earth[ey-ny//2:ey+(ny+1)//2,ex-nx//2:ex+(nx+1)//2]
            arrays=[arrays[0],arrays[2],np.maximum(earth,0)];labels=['C35 / v62 — full Stage D','F80 — complete chain',f'ETOPO 2022: {ref}'];waters=[wet,wet,earth<=0];steps=[(dy,dx),(dy,dx),(2.,2.)];earth_info=dict(reference=ref,span_km=[nx*2,ny*2],same_extent=bool(ny==round(span[1]/2) and nx==round(span[0]/2)))
            if seam_final or downstream:
                arrays[1]=np.asarray(surfaces[1][ss]);labels=['Seam v12 — after','Accepted input — before',f'ETOPO 2022: {ref}']
                if downstream:labels=['Completed downstream land','Accepted input — before',f'ETOPO 2022: {ref}']
                if repair:labels=[repair_labels[0],repair_labels[1],f'ETOPO 2022: {ref}']
                if pilot:labels=['Single detail pilot','Same-input baseline F',f'ETOPO 2022: {ref}']
                assert earth_info['same_extent']
                for jj in (0,1):
                    sigma=[.5*np.sqrt(max((2./v)**2-1,0)) for v in (dy,dx)]
                    filtered=nd.gaussian_filter(arrays[jj].astype(float),sigma)
                    arrays[jj]=nd.zoom(filtered,(ny/filtered.shape[0],nx/filtered.shape[1]),order=1)
                    waters[jj]=nd.zoom(wet.astype('uint8'),(ny/wet.shape[0],nx/wet.shape[1]),order=0).astype(bool)
                steps=[(2.,2.)]*3;earth_info['center_lat_lon']=earth_center;earth_info['comparison_grid_km']=2.
        row=next((r for r in audit['rows'] if r['lone']==ident),None);count=int((lab[ss]==ident).sum()) if row else None
        if row:assert count==row['full_footprint_cells']
        for j,(a,ww,(ddy,ddx),name) in enumerate(zip(arrays,waters,steps,labels)):
            xx=150+j*575;pw,ph=550,rh-135;im,k=render(a,ww,ddy,ddx,pw,ph);ox=xx+(pw-im.width)//2;oy=top+66+(ph-im.height)//2;text(d,(xx,top+38),name);page.paste(im,(ox,oy));d.rectangle((xx,top+66,xx+pw,top+66+ph),outline='#A1B0BA')
            if row:
                stage=next(s for s in row['stages'] if s['stage']==('fit','old_full','F80')[j]);points=[(*row['source_yx'],'#00E875'),(*stage['top_yx'],'#FFD94A')]
                if carve:
                    ty,tx=np.unravel_index(np.argmax(np.where(lab[ss]==ident,a,-np.inf)),a.shape);points=[(*row['source_yx'],'#00E875'),(y0+ty,x0+tx,'#FFD94A')]
                for cy,cx,col in points:xp,yp=ox+(cx-x0)*dx*k,oy+(cy-y0)*dy*k;d.ellipse((xp-5,yp-5,xp+5,yp+5),outline=col,width=3)
                boundary=(lab[ss]==ident)&~nd.binary_erosion(lab[ss]==ident);by,bx=np.where(boundary);pts=list(zip(ox+bx*dx*k,oy+by*dy*k));d.point(pts,fill='#FFB4F1')
            if pilot and j<2:
                sample_name=next(r['name'] for r in pilot_specs if r['bbox']==list(box))
                eligible=pilot_samples[sample_name+'__detail_eligible'];boundary=eligible&~nd.binary_erosion(eligible)
                by,bx=np.where(boundary);d.point(list(zip(ox+bx*dx*k,oy+by*dy*k)),fill='#D858B4')
            if repair and repair_phase=='seam':
                for sy,sx,col in [(3734,3768,'#F05228'),(3754,3724,'#00DFFF')]:
                    if y0<=sy<y1 and x0<=sx<x1:
                        xp,yp=ox+(sx-x0)*dx*k,oy+(sy-y0)*dy*k
                        d.ellipse((xp-6,yp-6,xp+6,yp+6),outline=col,width=3)
            if repair and repair_phase=='routes':
                trace_sets=[repair_proof['repair_traces']['final'],old_routes['stages'][-1]['traces'],old_routes['stages'][0]['traces']]
                selected=[r for r in trace_sets[j] if y0<=r['source_yx'][0]<y1 and x0<=r['source_yx'][1]<x1]
                for tr in selected:
                    pts=np.asarray(tr['path']);assert ((pts[:,0]>=y0)&(pts[:,0]<y1)&(pts[:,1]>=x0)&(pts[:,1]<x1)).all()
                    xy=list(zip(ox+(pts[:,1]-x0)*dx*k,oy+(pts[:,0]-y0)*dy*k))
                    d.line(xy,fill='#FFDA00',width=3);xp,yp=xy[-1]
                    d.ellipse((xp-4,yp-4,xp+4,yp+4),fill='#00DFFF' if tr['terminal_water'] else '#F05228')
                text(d,(xx+210,top+rh-55),f'{len(selected)} approaches; '+str(sum(r['terminal_water'] for r in selected))+' reach water',small)
            if ident==-16:
                ry=np.array(audit['pass16']['y']);rx=np.array(audit['pass16']['x']);assert ((ry>=y0)&(ry<y1)&(rx>=x0)&(rx<x1)).all();d.line(list(zip(ox+(rx-x0)*dx*k,oy+(ry-y0)*dy*k)),fill='#FFD94A',width=3)
            bar=1000 if span[0]>5000 else 100 if span[0]>350 else 25;d.line((xx,top+rh-55,xx+bar*k,top+rh-55),fill='#193447',width=4);text(d,(xx,top+rh-43),f'{bar} km | '+(f'{a.shape[1]*ddx:.0f} × {a.shape[0]*ddy:.0f} km' if j==2 and ref else 'same LP extent'),small)
            if (seam_final or downstream) and ref and j==2:text(d,(xx+190,top+rh-43),f'centre {earth_center[0]:.2f}N, {earth_center[1]:.2f}E',small)
        page.paste(thumb,(24,top+85));d.rectangle((24+x0/W*110,top+85+y0/H*100,24+x1/W*110,top+85+y1/H*100),outline='#D62A30',width=3);text(d,(24,top+192),'LP locator',small)
        coverage.append(dict(subject=label,bbox=box,subject_cells=count,full_footprint=bool(row),context_lones=int(np.unique(lab[ss][lab[ss]>0]).size),lake_ids=[int(v) for v in np.unique(lake[ss]) if v>0],route_points=len(audit['pass16']['y']) if ident==-16 else None,earth=earth_info))
        if pilot:
            sample_name=next(r['name'] for r in pilot_specs if r['bbox']==list(box));eligible=pilot_samples[sample_name+'__detail_eligible'];delta=surfaces[0][ss]!=surfaces[1][ss]
            coverage[-1].update(eligible_cells=int(eligible.sum()),held_cells=int(pilot_samples[sample_name+'__held'].sum()),changed_eligible=int((delta&eligible).sum()),changed_outside_eligible=int((delta&~eligible).sum()))
    yy=125+rh*len(specs);text(d,(24,yy),notes,small);text(d,(24,yy+30),'Legend: blue = source water; green/brown/white = elevation; magenta = eligible plains boundary. Protected terrain remains outside that boundary.' if pilot else 'Legend: blue = source water; green/brown/white = elevation; pink = lone footprint; green dot = original core; yellow = top or route.',small)
    text(d,(24,yy+72),'Question: '+question,bold);path=out/f'{code}.png';page.save(path);records.append(dict(path=str(path.relative_to(root)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),question=question,coverage=coverage))
if pilot:
    plate('07_downstream_detail_etopo','07  One detail pilot — unchanged total incision allocation',[
        ('Inland sample: changed plains and protected context',(3300,5300,3440,5440),None,None),
        ('Same inset: Allegheny Plateau comparison',(3310,5310,3430,5430),None,'allegheny_plateau'),
        ('Same inset: Appalachian Valley and Ridge',(3310,5310,3430,5430),None,'appalachian_vr')],
        'Is this plains carving sufficiently varied and naturally organized?',
        'Stage F pilot, not final terrain. Coarse/mid/fine shares 0.30/0.30/0.40; depth budget unchanged. Magenta: eligibility edge; matched 2 km ETOPO, no height scaling.')
    manifest=dict(status='DETAIL_PILOT_REVIEW_PENDING',terrain_accepted=False,plates=records,source_sha256={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        renderer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),contract_sha256=hashlib.sha256(Path(args.contract).read_bytes()).hexdigest(),seconds=time.perf_counter()-t)
    with (out/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
if repair:
    repair_phase='seam';repair_labels=['Repaired downstream','Earlier blocked downstream','Accepted carving + outlet']
    spill=repair_proof['spill_screens'][0]
    plate('05_seam_spill','05  Seam repair — original basin depth and accepted outlet',[
        ('Complete lone 225 and surrounding drainage',(3698,3671,3802,3805),225,None),
        ('Basin and outlet detail',(3710,3705,3775,3795),None,None)],
        'Does the restored basin exit blend naturally while retaining the accepted carving?',
        f"Orange: existing basin {spill['incoming_closure_m']:.1f} m original / {spill['final_closure_m']:.1f} m now (earlier 839.7 m). Cyan: accepted outlet, zero closure. No new erosion.")
    repair_phase='routes'
    plate('06_prescribed_routes','06  Prescribed approaches — raw downhill paths restored',[
        ('First receiving system: both flagged approaches',(2175,2745,2210,2790),None,None),
        ('Second receiving system: all eight flagged approaches',(2188,2645,2235,2700),None,None)],
        'Do these restored approaches fit the surrounding prescribed water geography?',
        'Yellow: complete raw downhill paths; cyan endpoint: source water; orange endpoint: blocked. All ten flagged approaches shown; water levels unchanged.')
    records[-1]['flagged_sources_shown']=10
    if not args.skip_detail:
        repair_phase='detail';repair_labels=['Repaired downstream','Earlier downstream baseline','F80 — older complete chain']
        paths[2]=rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy';surfaces[2]=np.load(paths[2],mmap_mode='r')
        plate('07_downstream_detail_etopo','07  Downstream detail — original, repaired and ETOPO',[
            ('Inland sample: full changed / held context',(3300,5300,3440,5440),None,None),
            ('Same inset: Allegheny Plateau comparison',(3310,5310,3430,5430),None,'allegheny_plateau'),
            ('Same inset: Appalachian Valley and Ridge',(3310,5310,3430,5430),None,'appalachian_vr')],
            'Is the eligible plains carving sufficiently varied and naturally organized?',
            'Matched physical extents and 2 km sampling, no height scaling. Protected Riftlands and accepted mountain carving retained. Earth relief is a comparator, not a target.')
    assert len(records)==(2 if args.skip_detail else 3)
    manifest=dict(source_sha256={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},status='REPAIR_REVIEW_PENDING',terrain_accepted=False,plates=records,hydrology_readback_sha256=hashlib.sha256(Path(args.repair_evidence).read_bytes()).hexdigest(),
        renderer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),contract_sha256=hashlib.sha256(Path(args.contract).read_bytes()).hexdigest(),seconds=time.perf_counter()-t,
        reference_sha256={n:hashlib.sha256((rf/'etopo2022_windows_20260924_v1'/f'{n}.npz').read_bytes()).hexdigest() for n in ('allegheny_plateau','appalachian_vr')})
    with (out/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
if downstream:
    r=next(r for r in audit['rows'] if r['lone']==225);a,b,c,e=r['bbox'];dy,dx=geo.step_at((a+c)/2,(b+e)/2);py,px=int(np.ceil(35/dy)),int(np.ceil(35/dx));box=(a-py,b-px,c+py,e+px)
    plate('04_downstream_etopo','04  Downstream land — retained carving and ETOPO context',[
        ('Entire LP',(0,0,H,W),None,None),('Complete lone 225: all 4,905 cells + 35 km context',box,225,None),
        ('Same lone context: matched Earth comparison',box,None,'alps'),
        ('Inland terrain: selected detail',(3300,5300,3440,5440),None,'basin_and_range'),
        ('Northern fjord upland: selected detail',(700,3550,840,3690),None,'norway_fjords')],
        'Does the downstream landscape retain the accepted carving and appropriate terrain variety?',
        f"Source/outlet preservation passes; {100*residual['unresolved_share_of_land']:.3f}% of land remains in unresolved basin screens. ETOPO: matched 2 km grid, no height scaling. P3 pending.")
    assert len(records)==1
    refs={name:hashlib.sha256((rf/'etopo2022_windows_20260924_v1'/f'{name}.npz').read_bytes()).hexdigest() for name in ('alps','basin_and_range','norway_fjords')}
    with (out/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(dict(status='DOWNSTREAM_REVIEW_PENDING',terrain_accepted=False,plates=records,reference_sha256=refs,
        source_paths=[str(p.relative_to(root)) for p in paths],source_sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths],renderer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),contract_sha256=hashlib.sha256(Path(args.contract).read_bytes()).hexdigest(),seconds=time.perf_counter()-t,readback=proof['gates']),f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
if seam_final:
    r=next(r for r in audit['rows'] if r['lone']==225);a,b,c,e=r['bbox'];dy,dx=geo.step_at((a+c)/2,(b+e)/2);py,px=int(np.ceil(35/dy)),int(np.ceil(35/dx))
    plate('01_saved_seam','01  Saved seam result — complete LP and accepted carving',[
        ('Entire LP',(0,0,H,W),None,None),('Complete lone 225 + 35 km context',(a-py,b-px,c+py,e+px),225,None)],
        'Does the corrected seam result retain the carving character you accepted?',
        'Independent readback: accepted low drains in all three contexts; water, banks and shaped passes exact. F80 is an older full-chain comparison.')
    plate('02_transition_screens','02  Remaining transition screens — matched ETOPO context',[
        ('Range unit 381: selected front detail',(4710,3443,4850,3583),None,'colorado_plateau'),
        ('Range unit 367: selected front detail',(3309,4327,3449,4467),None,'colorado_plateau'),
        ('Island unit 14: selected plateau-edge context',(2387,3983,2527,4123),None,'colorado_plateau')],
        'Should these residual transitions be repaired before the downstream stages?',
        'These are detail crops, not complete units. The whole-sheet class screen remains distinct from a physical diagnosis; no height scaling or gate waiver.')
    assert len(records)==2
    with (out/'MANIFEST.json').open('x',encoding='utf8') as f:json.dump(dict(status='SEAM_REVIEW_PENDING',terrain_accepted=False,plates=records,
        source_paths=[str(p.relative_to(root)) for p in paths],seconds=time.perf_counter()-t,readback=proof['gates']),f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
if hydro:
    # Extend the same saved-surface compositor for the author's ETOPO/hydrology follow-up.
    import l3_mountain_lem_v62 as D
    evidence=read(ev/'lone225_hydro_etopo_20261030.json');y0,x0,y1,x1=evidence['reference_bbox'];ss=np.s_[y0:y1,x0:x1]
    ny,nx=evidence['reference_shape'];panels=[]
    for name,a in [('v62',surfaces[1]),('v63',surfaces[0])]:panels.append((name,nd.zoom(np.asarray(a[ss],float),(ny/(y1-y0),nx/(x1-x0)),order=1)))
    for name in ('himalaya_front','alps'):
        with np.load(rf/'etopo2022_windows_20260924_v1'/f'{name}.npz') as f:q=DA.resample(f['z'],float(np.mean(f['lat'])),2.)
        cy,cx=np.array(q.shape)//2;panels.append((name,q[cy-ny//2:cy+(ny+1)//2,cx-nx//2:cx+(nx+1)//2]))
    page=Image.new('RGB',(2100,1510),'#F5F8F9');d=ImageDraw.Draw(page);d.rectangle((0,0,2100,108),fill='#17394D')
    text(d,(24,17),'Downstream stop — seam grading re-closes the accepted outlet' if seam else 'Lone 225 — local drainage repair and ETOPO comparison' if breach else 'Lone 225 — carving, ETOPO mountain references and the closed low',bold,'white')
    text(d,(24,59),'Saved surfaces only | north up | common height tint / 315° light | 2 km comparison sampling | review pending',font,'white')
    names=['Carving v63 before repair','Repaired drainage','ETOPO Himalayan front','ETOPO Alps'] if breach else ['Preserved v62','Carving preview v63','ETOPO Himalayan front','ETOPO Alps']
    if seam:names=['Accepted carving + outlet repair','Seam v9 — rejected continuation','ETOPO Himalayan front','ETOPO Alps']
    for j,((name,q),title) in enumerate(zip(panels,names)):
        xx=24+j*520;text(d,(xx,125),title,bold);im,k=render(q,q<=0,2.,2.,490,430);page.paste(im,(xx,169));metrics=evidence['reference_metrics'][name]
        if (breach or seam) and j<2:
            interior=np.zeros(q.shape,bool);interior[5:-5,5:-5]=True;seeds=np.zeros(q.shape,bool);seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
            metrics=DA.metrics(q,2.,interior,np.ones(q.shape,bool),seeds);evidence['reference_metrics'][name]=metrics
        text(d,(xx,610),f"6–15 km relief band: {metrics['band_rms_m']['6-15km']:.1f} m",small)
        text(d,(xx,637),f"15–40 km relief band: {metrics['band_rms_m']['15-40km']:.1f} m",small)
        text(d,(xx,664),f"Network spacing screen: {metrics['valley_spacing_km']:.2f} km",small)
        d.line((xx,590,xx+25*k,590),fill='#193447',width=4);text(d,(xx+25*k+8,578),'25 km',small)
        if name in evidence['reference_inputs']:
            la,lo=evidence['reference_inputs'][name]['center_lat_lon'];text(d,(xx,694),f'Centre {la:.2f}°N, {lo:.2f}°E',small)
        else:text(d,(xx,694),'LP 35.73°N, 63.30°E; whole lone + context',small)
    low=next(r for r in evidence['local_depressions'] if r['stage']=='v63' and r['pad_cells']==48);ly,lx=low['deepest_yx'];pad=15;crop=np.s_[ly-pad:ly+pad+1,lx-pad:lx+pad+1];dy,dx=geo.step_at(ly,lx)
    text(d,(24,742),'Same low — raw growth, seam output and accepted repair (detail crop; closure checked on wider contexts)' if seam else 'Reopened outlet — same location in raw erosion, repaired terrain and before repair (detail crop)' if breach else 'Deepest new closed low — same location through raw growth and fitting (detail crop, not the whole lone)',bold)
    raw=np.load(rf/'mountain_lem_20261030_lone225_carve_v63_lp/lp_lem_raw.npy',mmap_mode='r');detail=[]
    for j,(name,a) in enumerate([('Raw v63',raw),('Seam v9' if seam else 'Repaired' if breach else 'Fitted v63',surfaces[0]),('Accepted repair' if seam else 'Before repair' if breach else 'Preserved v62',surfaces[1])]):
        xx=24+j*520;q=np.asarray(a[crop],float);im,k=render(q,np.zeros(q.shape,bool),dy,dx,490,345);page.paste(im,(xx,820));xp,yp=xx+pad*dx*k,820+pad*dy*k
        d.ellipse((xp-6,yp-6,xp+6,yp+6),outline='#FF006E',width=3);text(d,(xx,790),name,font)
        dep=D._fill_from_edge(q,np.ones(q.shape,bool))-q;detail.append(dict(stage=name,at_yx=[ly,lx],height_m=float(q[pad,pad]),closed_depth_m=float(dep[pad,pad])))
        if seam and j in (1,2):
            context=np.asarray(a[3714-128:3786+128,3691-128:3785+128],float);wide=D._fill_from_edge(context,np.ones(context.shape,bool))-context
            detail[-1]['wide_context_closure_m']=float(wide[ly-(3714-128),lx-(3691-128)])
            dep[pad,pad]=detail[-1]['wide_context_closure_m']
        text(d,(xx,1180),f'At pink marker: {q[pad,pad]:.1f} m; closure {dep[pad,pad]:.1f} m',small)
        d.line((xx,1220,xx+10*k,1220),fill='#193447',width=4);text(d,(xx+10*k+8,1208),'10 km',small)
    page.paste(thumb,(1630,830));d.rectangle((1630+x0/W*110,830+y0/H*100,1630+x1/W*110,830+y1/H*100),outline='#D62A30',width=3)
    sidebar=['LP locator; red = comparison extent',f"Only {proof['changed_cells']} terrain cells changed",'Closure 334.4 m → 0 m; floor +8.4 m','Water, banks, passes and other terrain exact','Source point [3754, 3724]'] if breach else ['LP locator; red = comparison extent','Deepest basin: 4 cells / 16.48 km²','Floor 540 m; spill 875 m','No prescribed water/bank/valley contact','Source point [3754, 3724]']
    if seam:sidebar=['LP locator; red = comparison extent','91-cell new basin; outlet raised','Low unchanged at 548.64 m','Closure 0 → 89.15 m in wide contexts','No prescribed water/bank contact']
    for i,line in enumerate(sidebar):text(d,(1600,955+i*34),line,small)
    text(d,(24,1280),f'Every top panel: {nx*2} × {ny*2} km. Earth is resampled from the existing NOAA ETOPO 2022 crops; elevations are not scaled.',font)
    text(d,(24,1314),'Reference metrics describe the whole matched rectangle, not an isolated Earth massif. Filled-network connectivity is not a hydrology acceptance gate.',font)
    text(d,(24,1348),'Pink = the accepted low. All 4,905 lone cells shown above. Source water, banks and pass routes exact; outlet continuity fails. Later stages held.' if seam else 'Pink circle = repaired low. Carving and all 153 growth checkpoints retained. Local outlet continuity verified; full downstream hydrology still pending.' if breach else 'Pink circle = new deepest low at the same position in each lower panel. A fitting-induced closure is a mechanism finding, not a geological classification.',font)
    text(d,(24,1402),'Question: repair seam drainage to retain the accepted outlet before continuing?' if seam else 'Question: does the repaired valley preserve the carving character you approved?' if breach else 'Question: does the revised mountain have the branching and valley character you want beside these Earth references?',bold)
    target=out/'01_etopo_and_depression.png';page.save(target)
    with (out/'MANIFEST.json').open('x',encoding='utf-8') as f:json.dump(dict(plate=str(target.relative_to(root)),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        seconds=time.perf_counter()-t,whole_lone_cells=int((lab[ss]==225).sum()),reference_inputs=evidence['reference_inputs'],reference_shape=[ny,nx],reference_step_km=2.,
        detail=detail,metrics=evidence['reference_metrics'],status='STOP_OUTLET_REGRESSION' if seam else 'REVIEW_PENDING',terrain_accepted=False,source_paths=[str(p.relative_to(root)) for p in paths],notes=evidence['comparison_limit']),f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
if carve:
    r=next(r for r in audit['rows'] if r['lone']==225);a,b,c,e=r['bbox'];dy,dx=geo.step_at((a+c)/2,(b+e)/2);py,px=int(np.ceil(35/dy)),int(np.ceil(35/dx))
    plate('01_lone225','01  Lone 225 — one selective carving experiment',[('Complete lone and 35 km context',(a-py,b-px,c+py,e+px),225,None)],'Does the carving preview provide the variety you wanted?','Same raised bed, source ridges, family and height constraints. All 4,905 source cells shown. F80 is a complete-chain form reference.')
    plate('02_context','02  Carving preview — surrounding geography and complete sheet',[('Connected growth-group extent',(2609,2871,5178,4845),None,None),('Entire LP',(0,0,H,W),None,None)],'Are the neighboring terrain changes acceptable?','Only tiles 24 and 107 recomputed; 151 checkpoints reused exactly. These frames show context, not a new whole-sheet erosion run.')
    assert len(records)==2
    with (out/'MANIFEST.json').open('x',encoding='utf-8') as f:json.dump(dict(status='REVIEW_PENDING',terrain_accepted=False,plates=records,source_paths=[str(p.relative_to(root)) for p in paths],seconds=time.perf_counter()-t,checks=proof['carving_comparison']),f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
plate('01_whole_lp','01  Whole LP — raised-bed result versus retained baselines',[('Entire LP',(0,0,H,W),None,None)],'Which areas need closer visual review?','153/153 tiles verified. All 13 shaped routes proven. 25 height-only findings accepted; two small cluster ties; L225 remains 156.3 m below target.')
spec=[]
for ident in (18,34,70,52,102,225):
    r=next(r for r in audit['rows'] if r['lone']==ident);a,b,c,e=r['bbox'];dy,dx=geo.step_at((a+c)/2,(b+e)/2);py,px=int(np.ceil(35/dy)),int(np.ceil(35/dx));suffix='height gate clear' if ident in (18,34,70) else 'tie error ≤27.1 m' if ident==52 else 'tie error ≤12.5 m' if ident==102 else 'REVIEW: 156.3 m below target'
    spec.append((f'Lone {ident} — {suffix}',(a-py,b-px,c+py,e+px),ident,None))
plate('02_lones','02  Complete lone footprints — representative forms and remaining findings',spec,'Do these mountains show artificial forms requiring correction?','Each complete source footprint has at least 35 km context. Higher shoulders alone are allowed. Closed-depth screens do not classify natural versus artificial.')
plate('03_pass16','03  Pass 16 — route and prescribed water context',[('Broad pass and lake / valley context',(2100,1750,2800,2850),-16,None),('Complete crossing route',(2290,1810,2780,2536),-16,None)],'Does the proven route and its water context look geographically plausible?','Yellow samples the same complete current route on all surfaces. All 13 shaped passes pass; selected water and fixed banks unchanged. Catchment acceptance remains open.')
plate('04_detail','04  General terrain and fjords — Stage D versus the complete chain',[('Subdued inland terrain',(3300,5300,3500,5500),None,'basin_and_range'),('Northern fjord upland',(700,3550,900,3750),None,'norway_fjords')],'Is the terrain and fjord character suitable to carry into later stages?','Earth panels use the same physical extent when coverage permits, with actual spans shown. Basin-and-Range is texture context, not an imposed LP landform.')
delta=surfaces[0][valley]-surfaces[1][valley];controls=dict(valley_changed_vs_old_full=int(np.count_nonzero(delta)),valley_max_abs_vs_old_full_m=float(np.max(np.abs(delta))))
assert len(records)==4
with (out/'MANIFEST.json').open('x',encoding='utf-8') as f:json.dump(dict(status='REVIEW_PENDING',terrain_accepted=False,plates=records,source_paths=[str(p.relative_to(root)) for p in paths],seconds=time.perf_counter()-t,controls=controls),f,indent=2);f.flush();os.fsync(f.fileno())
