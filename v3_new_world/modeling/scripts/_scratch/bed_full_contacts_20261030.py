"""Saved full-result extension of bed_prefix_core_audit and h7_saved_depression_trace.
REUSE CHECK: inspected those scratch audits, the v62 summit gate, source contract
and existing plate compositor. Reuse component IDs, fill helper and geometry;
only read saved surfaces, never modify terrain or reinterpret the raw gates.
"""
import json,os,time,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_mountain_lem_v62 as D
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';t=time.perf_counter()
carve='--carve-review' in sys.argv
if '--seam-regression' in sys.argv:
    # Read-only diagnosis using the installed seam basin and descent functions.
    import l3_seam_grade_v9 as S
    out=ev/'seam_regression_20261030';out.mkdir(exist_ok=False)
    before=np.load(rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy',mmap_mode='r')
    after=np.load(rf/'seam_grade_20261030_native_downstream_v9_lp/lp_lem.npy',mmap_mode='r')
    report=json.loads((rf/'seam_grade_20261030_native_downstream_v9_lp/seam_grade_report.json').read_text())
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        cls=f['source_cls'];wet=np.isin(cls,(0,1,2))|(f['source_lake_id']>0)|f['source_selected_water']
        controls={k:f[k] for k in ('protect','outlets','source_fixed_bank','source_valley_active','source_selected_water')}
    geo=SG.sheet_geom('lp',*cls.shape);rows=[]
    for label,box in [('complete_subject_context',[3586,3563,3914,3913]),('reported_zone',report['fill_test']['zones_with_new'][0]['bbox'])]:
        y0,x0,y1,x1=box;ss=np.s_[y0:y1,x0:x1];zi=np.asarray(before[ss],float);zo=np.asarray(after[ss],float)
        seeds=wet[ss].copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
        labs,new,filled,dep_in=S._new_basins(zi,zo,seeds);p=(3754-y0,3724-x0)
        basin_id=int(labs[p]);basin=(labs==basin_id) if basin_id else np.zeros(labs.shape,bool)
        basins=[]
        for j in new:
            m=labs==j
            if m.sum()<S.FILL_MIN_CELLS:continue
            yy,xx=np.where(m);iy,ix=np.unravel_index(np.argmax(np.where(m,filled-zo,-1)),m.shape)
            basins.append(dict(cells=int(m.sum()),bbox=[int(yy.min()+y0),int(xx.min()+x0),int(yy.max()+y0+1),int(xx.max()+x0+1)],max_depth_m=float((filled-zo)[iy,ix]),low_yx=[int(iy+y0),int(ix+x0)]))
        dy,dx=geo.step_at(3754,3724);fi=S.E5.fill_epsilon(zi,seeds,1e-4,np.ones(8),False).reshape(zi.shape)
        rec=S.d8_receivers(fi,dy,dx).ravel();cur=np.ravel_multi_index(p,zi.shape);path=[];seen=set()
        for _ in range(20000):
            if cur in seen:break
            seen.add(cur);yy,xx=np.unravel_index(cur,zi.shape);path.append(dict(y=int(yy+y0),x=int(xx+x0),before_m=float(zi[yy,xx]),after_m=float(zo[yy,xx]),class_id=int(cls[yy+y0,xx+x0]),**{k:bool(v[yy+y0,xx+x0]) for k,v in controls.items()}))
            nxt=int(rec[cur])
            if nxt<0 or seeds[yy,xx]:break
            cur=nxt
        lifted=[r for r in path if r['after_m']>r['before_m']+.01]
        rows.append(dict(context=label,bbox=box,target_height_before_after=[float(zi[p]),float(zo[p])],target_closure_m=float(filled[p]-zo[p]),target_basin_cells=int(basin.sum()),target_basin_overlaps_old=int((basin&dep_in).sum()),target_is_new_basin=basin_id in new,new_basins=basins,
            target_basin_contacts={k:int((basin&v[ss]).sum()) for k,v in controls.items()},input_descent_path=path,raised_input_path=lifted))
    result=dict(rows=rows,source_floor_change=report['native_floor_constraints'],shape_screens={k:{q:v[q] for q in ('extreme_share_before','extreme_share_after')} for k,v in report['per_class'].items() if k in ('range + margin','island plateau')},seconds=time.perf_counter()-t,
        limitation='Saved-output diagnosis, no terrain changes. Input descent is a filled D8 diagnostic, not final network certification.')
    with (out/'DIAGNOSIS.json').open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps({**result,'rows':[{k:v for k,v in r.items() if k not in ('input_descent_path','raised_input_path')} for r in rows]}));raise SystemExit(0)
if '--downstream-check' in sys.argv:
    # Same saved-array checker, parameterized for a downstream predecessor pair.
    import argparse,hashlib
    ap=argparse.ArgumentParser();ap.add_argument('--downstream-check',action='store_true')
    for name in ('slug','heights','before','field','lem','receipt','contract'):ap.add_argument('--'+name,required=True)
    ap.add_argument('--subject-bbox',nargs=4,type=int,required=True);ap.add_argument('--subject-point',nargs=2,type=int,required=True)
    a=ap.parse_args();receipt=Path(a.receipt);assert not receipt.exists()
    def sha(path):
        h=hashlib.sha256()
        with Path(path).open('rb') as stream:
            for chunk in iter(lambda:stream.read(8*1024*1024),b''):h.update(chunk)
        return h.hexdigest()
    contract=json.loads(Path(a.contract).read_text(encoding='utf8'));changed_bindings=[]
    import c1_s12_medium_chain_v36 as CHAIN
    parent_command=contract['producer_command'].copy()
    if Path(parent_command[0]).stem.startswith('l3_seam_grade_'):
        parent_command[0]='l3_seam_grade_v7.py';parent_command.remove('--native-source')
        if '--input-descent' in parent_command:parent_command.remove('--input-descent')
        i=parent_command.index('--input-heights');del parent_command[i:i+2]
    for key,digest in CHAIN._base_input_signatures(parent_command).items():
        if contract['inputs'].get(key)!=digest:changed_bindings.append(key)
    for group in ('inputs','code'):
        for name,digest in contract[group].items():
            p=root/name
            if p.is_file() and sha(p)!=digest:changed_bindings.append(name)
    z=np.load(a.heights,mmap_mode='r');before=np.load(a.before,mmap_mode='r');assert z.shape==before.shape and z.dtype==before.dtype==np.float32
    with np.load(Path(a.field)/f'{a.slug}_uplift_field.npz') as f:
        cls=f['source_cls'];minimum=f['source_minimum_land_height_m'];wet=f['source_selected_water'];start=f['z_start']
        masks={k:f[k] for k in ('protect','outlets','source_fixed_bank','source_valley_active','source_water_island')}
    gates=dict(inputs_code_unchanged=not changed_bindings,finite=bool(np.isfinite(z).all()),planetary_cap=bool(np.max(z)<=8424.001),
        dry_minimum=bool(not np.any(z<minimum)),selected_water_exact=bool(np.array_equal(z[wet],start[wet])))
    controls={k:dict(cells=int(m.sum()),changed=int(np.count_nonzero(z[m]!=before[m]))) for k,m in masks.items()}
    gates['held_controls_exact']=all(v['changed']==0 for v in controls.values())
    routes=json.loads((Path(a.lem)/'pass_routes_v19.json').read_text(encoding='utf8'))
    altered_routes=[r['id'] for r in routes if not np.array_equal(z[r['y'],r['x']],before[r['y'],r['x']])]
    gates['saved_pass_routes_exact']=not altered_routes
    local=[]
    y0,x0,y1,x1=a.subject_bbox;sy,sx=a.subject_point
    for pad in (48,96,128):
        assert y0-pad>=0 and x0-pad>=0 and y1+pad<=z.shape[0] and x1+pad<=z.shape[1]
        ss=np.s_[y0-pad:y1+pad,x0-pad:x1+pad];q=np.asarray(z[ss],float);old=np.asarray(before[ss],float)
        dep=D._fill_from_edge(q,np.ones(q.shape,bool))-q;olddep=D._fill_from_edge(old,np.ones(old.shape,bool))-old
        y,x=sy-(y0-pad),sx-(x0-pad)
        local.append(dict(pad_cells=pad,closure_m=float(dep[y,x]),max_new_deepening_m=float(np.max(dep-olddep))))
    gates['local_repair_survives']=all(r['closure_m']<.01 for r in local)
    p=Path(a.heights).parent/'PROVENANCE.json';provenance=json.loads(p.read_text(encoding='utf8'))
    gates['tracked_zero_exit']=provenance['run']['return_code']==0
    gates['provenance_outputs_exact']=all(sha(root/r['path'])==r['sha256'] for r in provenance['outputs'])
    result=dict(passed=all(gates.values()),gates=gates,controls=controls,changed_bindings=changed_bindings,altered_routes=altered_routes,
        contexts=local,output_sha256=sha(a.heights),before_sha256=sha(a.before),seconds=time.perf_counter()-t,
        limitation='Independent stage-boundary/source and repaired-local-outlet readback. This is not full prescribed-network certification or final visual acceptance.')
    receipt.parent.mkdir(parents=True,exist_ok=True)
    with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(result));raise SystemExit(0 if result['passed'] else 1)
if '--verify-breach' in sys.argv:
    # Independent full-array readback of the selected integrity result; no terrain edits.
    import hashlib
    def sha(path):
        h=hashlib.sha256()
        with Path(path).open('rb') as f:
            for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
        return h.hexdigest()
    out=rf/'drainage_integrity_20261030_lone225_local_v7_lp';receipt=out/'READBACK.json';assert not receipt.exists()
    previous=rf/'mountain_lem_20261030_lone225_carve_v63_lp';before=np.load(previous/'lp_lem.npy',mmap_mode='r');after=np.load(out/'lp_elev_integrity.npy',mmap_mode='r')
    report=json.loads((out/'integrity.json').read_text(encoding='utf-8'));provenance=json.loads((out/'PROVENANCE.json').read_text(encoding='utf-8'))
    assert sha(previous/'lp_lem.npy')=='8e1ee8e457bdf93e22bfff609799660148e954734bac26a0803d2b580017bbd0'
    assert sha(previous/'lp_lem_raw.npy')=='446148792f45f3d45c09c7f2faadaa16cbdd9ef8d0268598e167b1fc8c4721e0'
    assert before.shape==after.shape==(7572,8192) and after.dtype==np.float32 and np.isfinite(after).all()
    for row in provenance['outputs']:
        assert sha(root/row['path'])==row['sha256']
    changed=after!=before;yy,xx=np.where(changed);assert len(yy)==report['changed_cells'] and list(zip(yy.tolist(),xx.tolist()))==[tuple(p) for p in report['runs'][0]['points']]
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        cls=f['source_cls'];controls=f['protect']|f['source_fixed_bank']|f['source_selected_water']|f['source_valley_active']|f['outlets']|np.isin(cls,(0,1,2,3))|(f['source_lake_id']>0)
        minimum=f['source_minimum_land_height_m'];ceil=f['ceiling'];assert not (controls&changed).any()
        finite=changed&np.isfinite(minimum);assert (after[finite]>=minimum[finite]).all()
        finite=changed&np.isfinite(ceil);assert (after[finite]<=np.maximum(before[finite],ceil[finite])+1e-3).all()
    dom=np.load(previous/'lp_lem_domain.npy',mmap_mode='r');assert not (changed&~dom).any()
    delta=after[changed].astype(float)-before[changed];cap=np.where(np.isin(cls[changed],(4,5,6,11)),800,150)
    assert (delta<=200.001).all() and (delta>=-cap-.001).all()
    local=[]
    for pad in (48,96,128):
        ss=np.s_[3714-pad:3786+pad,3691-pad:3785+pad];q=np.asarray(after[ss],float);old=np.asarray(before[ss],float)
        dep=D._fill_from_edge(q,np.ones(q.shape,bool))-q;olddep=D._fill_from_edge(old,np.ones(old.shape,bool))-old
        sy,sx=3754-(3714-pad),3724-(3691-pad);assert dep[sy,sx]<.01
        local.append(dict(pad_cells=pad,closure_m=float(dep[sy,sx]),max_new_deepening_m=float(np.max(dep-olddep))))
    previous_proof=json.loads((ev/'lone225_v63_full_readback_20261030.json').read_text(encoding='utf-8'))
    work=rf/'_work_mountain_lem_20261030_lone225_carve_v63_lp'
    for row in previous_proof['tile_checks']:assert sha(work/f"tile_{row['tile']:04d}.npz")==row['sha256']
    # All saved pass-route cells remain exactly as on the verified v63 surface.
    routes=json.loads((previous/'pass_routes_v19.json').read_text(encoding='utf-8'))
    for route in routes:assert np.array_equal(after[route['y'],route['x']],before[route['y'],route['x']])
    result=dict(passed=True,status='LOCAL_REPAIR_VERIFIED_REVIEW_PENDING',terrain_accepted=False,output_sha256=sha(out/'lp_elev_integrity.npy'),
        changed_cells=len(yy),changed_bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)],max_cut_m=float(-delta.min()),max_fill_m=float(delta.max()),
        fills_over150m=int((delta>150).sum()),target_before_after_m=[float(before[3754,3724]),float(after[3754,3724])],
        all_153_growth_checkpoints_unchanged=True,protected_and_prescribed_controls_unchanged=True,all_saved_pass_routes_unchanged=True,contexts=local,
        limits='Local closure removed on three complete-feature contexts; not final whole-sheet or catchment acceptance.',seconds=time.perf_counter()-t)
    with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
if '--carve-hydro-reference' in sys.argv:
    # REUSE CHECK: extend saved H7 fill/contact screens, E4 receivers and DA ETOPO metrics.
    # No growth or terrain writes. D8 is an unconditioned descent screen, not D-infinity certification.
    import hashlib
    import cearoi_erosion_v4 as E4
    import c1_dem_anchors_v1 as DA
    receipt=ev/'lone225_hydro_etopo_20261030.json';assert not receipt.exists()
    p=rf/'mountain_lem_20261030_lone225_carve_v63_lp';old=rf/'mountain_lem_20261029_bed_review_v62_lp'
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        cls=f['source_cls'];lake=f['source_lake_id'];valley=f['source_valley_active'];bank=f['source_fixed_bank'];source=f['z_start'];outlet=f['outlets'];selected=f['source_selected_water']
    lab,_=nd.label(cls==5,D.S8_);geo=SG.sheet_geom('lp',*cls.shape);subject=lab==225
    arrays={'source':source,'prepared':np.load(p/'lp_lem_start.npy',mmap_mode='r'),'raw':np.load(p/'lp_lem_raw.npy',mmap_mode='r'),
        'v63':np.load(p/'lp_lem.npy',mmap_mode='r'),'v62':np.load(old/'lp_lem.npy',mmap_mode='r')}
    controls={'selected_water':selected,'water_class_or_lake':np.isin(cls,(0,1,2))|(lake>0),'fixed_bank':bank,'valley':valley,'outlets':outlet}
    local=[]
    for pad in (16,48):
        box=[3714-pad,3691-pad,3786+pad,3785+pad];y0,x0,y1,x1=box;ss=np.s_[y0:y1,x0:x1];m=subject[ss]
        for name,a in arrays.items():
            q=np.asarray(a[ss],float);fill=D._fill_from_edge(q,np.ones(q.shape,bool));dep=fill-q
            iy,ix=np.unravel_index(np.argmax(np.where(m,dep,-1)),q.shape);regions,_=nd.label(dep>.001,D.S8_);basin=regions==regions[iy,ix] if dep[iy,ix]>.001 else np.zeros(q.shape,bool)
            rim=nd.binary_dilation(basin,D.S8_)&~basin;low_rim=np.unravel_index(np.argmin(np.where(rim,q,np.inf)),q.shape) if rim.any() else (iy,ix)
            area=geo.geom_grid(np.arange(y0,y1),np.arange(x0,x1))['area_km2']
            local.append(dict(stage=name,pad_cells=pad,bbox=box,deepest_yx=[y0+int(iy),x0+int(ix)],height_m=float(q[iy,ix]),depth_m=float(dep[iy,ix]),
                spill_m=float(fill[iy,ix]),basin_cells=int(basin.sum()),basin_area_km2=float(area[basin].sum()),basin_edge=bool(basin[[0,-1]].any() or basin[:,[0,-1]].any()),
                rim_min_yx=[y0+int(low_rim[0]),x0+int(low_rim[1])],rim_min_m=float(q[low_rim]),source_class=int(cls[y0+iy,x0+ix]),
                basin_contacts={k:int((basin&v[ss]).sum()) for k,v in controls.items()},deepest_values={k:float(v[y0+iy,x0+ix]) for k,v in arrays.items()},
                source_boundary_distance_cells=float(nd.distance_transform_edt(m)[iy,ix])))
    # All changed cells fit inside this complete connected growth-tile rectangle.
    y0,y1,x0,x1=2609,5178,2871,4845;ss=np.s_[y0:y1,x0:x1];shape=(y1-y0,x1-x0);N=int(np.prod(shape))
    water=controls['water_class_or_lake'][ss];edge=np.zeros(shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True;seeds=water|edge
    geo_frame=geo.geom_grid(np.arange(y0,y1),np.arange(x0,x1));gm=[np.ascontiguousarray(geo_frame[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    terms={};descent=[];mask_control=(valley[ss]|outlet[ss])&~water;changed=np.abs(arrays['v63'][ss]-arrays['v62'][ss])>100
    for name in ('v62','v63'):
        q=np.asarray(arrays[name][ss],np.float64);recv,_=E4.steepest_receivers(q.ravel(),seeds,*gm,*shape,False)
        end=np.where(recv<0,np.arange(N,dtype=np.int32),recv)
        for iteration in range(24):
            nxt=end[end]
            if np.array_equal(nxt,end):break
            end=nxt
        else:raise AssertionError('Descent pointer closure did not converge')
        terms[name]=end
        summaries={}
        for label,mask in [('valley_or_outlet',mask_control),('changed_over100m',changed),('lone225',subject[ss])]:
            ends=end[mask.ravel()];w=water.ravel()[ends];e=edge.ravel()[ends]&~w
            summaries[label]=dict(cells=int(mask.sum()),water=int(w.sum()),edge_unknown=int(e.sum()),internal_flat_or_pit=int((~w&~e).sum()))
        descent.append(dict(stage=name,summary=summaries))
    a,b=terms['v62'],terms['v63'];changed_end=a!=b;wa,wb=water.ravel()[a],water.ravel()[b];ea,eb=edge.ravel()[a],edge.ravel()[b]
    routing=dict(bbox=[y0,x0,y1,x1],stages=descent,controls_changed_terminal_cell=int((changed_end&mask_control.ravel()).sum()),
        controls_water_to_internal=int((mask_control.ravel()&wa&~wb&~eb).sum()),controls_internal_to_water=int((mask_control.ravel()&~wa&~ea&wb).sum()),
        controls_changed_lake_id=int((mask_control.ravel()&wa&wb&(lake[ss].ravel()[a]!=lake[ss].ravel()[b])).sum()),
        limitation='Unconditioned metric-aware D8 descent screen; flats stop, boundary terminals unresolved; not a proof of all D-infinity catchments or final river routing.')
    # Equal 2 km sampling/extent, using the existing anti-aliased ETOPO resampler and metrics.
    box=[3698,3671,3802,3805];y0,x0,y1,x1=box;ss=np.s_[y0:y1,x0:x1];dy,dx=geo.step_at((y0+y1)/2,(x0+x1)/2);step=2.
    common_shape=tuple(int(round(v)) for v in ((y1-y0)*dy/step,(x1-x0)*dx/step));earthroot=rf/'etopo2022_windows_20260924_v1';manifest=json.loads((earthroot/'manifest.json').read_text())
    samples={k:nd.zoom(np.asarray(arrays[k][ss],float),(common_shape[0]/(y1-y0),common_shape[1]/(x1-x0)),order=1) for k in ('v62','v63')};bindings={}
    for name in ('himalaya_front','alps'):
        path=earthroot/(name+'.npz');digest=hashlib.sha256(path.read_bytes()).hexdigest();assert digest==manifest['windows'][name]['sha256']
        with np.load(path) as f:q=DA.resample(f['z'],float(np.mean(f['lat'])),step);center=[float(np.mean(f['lat'])),float(np.mean(f['lon']))]
        ny,nx=common_shape;cy,cx=np.array(q.shape)//2;assert q.shape[0]>=ny and q.shape[1]>=nx
        samples[name]=q[cy-ny//2:cy+(ny+1)//2,cx-nx//2:cx+(nx+1)//2];bindings[name]=dict(path=str(path.relative_to(root)),sha256=digest,center_lat_lon=center)
    metrics={}
    for name,q in samples.items():
        interior=np.zeros(q.shape,bool);interior[5:-5,5:-5]=True;seeds=np.zeros(q.shape,bool);seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
        result=DA.metrics(q,step,interior,np.ones(q.shape,bool),seeds);dep=D._fill_from_edge(q,np.ones(q.shape,bool))-q
        result.update(max_closed_depth_m=float(dep[interior].max()),closed_over5m_cells=int((interior&(dep>5)).sum()),height_p10_p50_p90_m=np.percentile(q[interior],[10,50,90]).tolist())
        metrics[name]=result
    result=dict(seconds=time.perf_counter()-t,local_depressions=local,routing=routing,reference_metrics=metrics,reference_inputs=bindings,reference_bbox=box,
        reference_step_km=step,reference_shape=common_shape,reference_extent_km=[common_shape[1]*step,common_shape[0]*step],source_manifest=str((earthroot/'manifest.json').relative_to(root)),
        comparison_limit='Equal physical extent and 2 km grid; central pre-existing reference windows, no height scaling. Approximate axis-aligned local sheet geometry. Reference landscapes are context, not whole-lone geological analogues or acceptance thresholds.',terrain_accepted=False)
    with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
if '--carve-delta-review' in sys.argv:
    # Extend the saved-array contact screen to quantify the observed collateral changes.
    p=rf/'mountain_lem_20261030_lone225_carve_v63_lp';old=rf/'mountain_lem_20261029_bed_review_v62_lp'
    receipt=ev/'lone225_v63_delta_20261030.json';assert not receipt.exists()
    proof=json.loads((ev/'lone225_v63_full_readback_20261030.json').read_text(encoding='utf-8'));assert proof['passed']
    z=np.load(p/'lp_lem.npy',mmap_mode='r');base=np.load(old/'lp_lem.npy',mmap_mode='r');delta=z-base
    dom=np.load(p/'lp_lem_domain.npy',mmap_mode='r');groups,which,tiles=D.make_tiles(dom,*dom.shape)
    allowed=np.zeros(dom.shape,bool)
    for i in (24,107):
        y0,y1,x0,x1=tiles[i]['bbox'];ss=np.s_[y0:y1,x0:x1];allowed[ss]|=(which[groups[ss]]==i)&(groups[ss]>0)
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:cls=f['source_cls']
    lab,_=nd.label(cls==5,D.S8_);subject=lab==225;changed=delta!=0
    def stats(m):
        yy,xx=np.where(m&changed);v=delta[yy,xx];a=np.abs(v);result=dict(changed=int(len(v)))
        if len(v):
            k=int(np.argmax(a));y,x=int(yy[k]),int(xx[k])
            result.update(abs_quantiles_m=np.percentile(a,[0,50,90,99,100]).tolist(),range_m=[float(v.min()),float(v.max())],
                over_m={str(q):int((a>q).sum()) for q in (.001,.1,1,10,100,1000)},
                max_yx=[y,x],max_before_after_m=[float(base[y,x]),float(z[y,x])],max_class=int(cls[y,x]),max_lone=int(lab[y,x]),
                bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)])
        return result
    scopes={'subject':stats(subject),'outside_subject':stats(~subject),'outside_grown_tiles':stats(~allowed)}
    by_class={str(int(k)):stats((cls==k)&~subject) for k in np.unique(cls[changed&~subject])}
    lone_rows=[]
    for ident in np.unique(lab[changed&~subject]):
        if ident: lone_rows.append(dict(lone=int(ident),**stats(lab==ident)))
    raw=np.load(p/'lp_lem_raw.npy',mmap_mode='r')-np.load(old/'lp_lem_raw.npy',mmap_mode='r')
    raw_out=raw[~subject];raw_abs=np.abs(raw_out[raw_out!=0])
    result=dict(seconds=time.perf_counter()-t,scopes=scopes,classes_outside_subject=by_class,lones_outside_subject=lone_rows,
        raw_outside_subject=dict(changed=int(len(raw_abs)),over100m=int((raw_abs>100).sum()),max_abs_m=float(raw_abs.max())),
        limitation='Saved-array differences and local screens, not a catchment or artificiality proof; no terrain mutation.')
    with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
p=rf/('mountain_lem_20261030_lone225_carve_v63_lp' if carve else 'mountain_lem_20261029_bed_review_v62_lp');receipt=ev/('lone225_v63_contacts_20261030.json' if carve else 'bed_full_contacts_20261030.json');assert not receipt.exists()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
assert read(ev/('lone225_v63_full_readback_20261030.json' if carve else 'lp_bed_review_v62_full_readback.json'))['passed']
report=read(p/'report.json');prior=read(ev/'bed_prefix_core_audit_20261029.json')
with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
    cls=f['source_cls'];lake=f['source_lake_id'];target=f['lone_target'];prot=f['protect'];source=f['z_start']
    masks={k:f[k] for k in ('source_selected_water','source_fixed_bank','source_valley_active','outlets')}
with np.load(p/'pass_frame_v19.npz') as f:released=f['released'];crest=f['crest']
effective=(prot&~released)|crest;lab,n=nd.label(cls==5,D.S8_);obj=nd.find_objects(lab);geo=SG.sheet_geom('lp',*cls.shape)
surfaces={k:np.load(p/v,mmap_mode='r') for k,v in [('prepared','lp_lem_start.npy'),('raw','lp_lem_raw.npy'),('fit','lp_lem.npy')]}
surfaces['source']=source
surfaces['old_full']=np.load(rf/('mountain_lem_20261029_bed_review_v62_lp/lp_lem.npy' if carve else 'mountain_lem_20261027_candidatefirst_full_v61_lp/lp_lem.npy'),mmap_mode='r')
surfaces['F80']=np.load(rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy',mmap_mode='r')
controls=[];z=surfaces['fit'];prep=surfaces['prepared'];dom=np.load(p/'lp_lem_domain.npy',mmap_mode='r')
for name,m in masks.items():
    changed=m&(z!=prep);yy,xx=np.where(changed);delta=z[changed]-prep[changed]
    controls.append(dict(mask=name,cells=int(m.sum()),changed=int(changed.sum()),released=int((changed&released).sum()),effective_protected=int((changed&effective).sum()),
        classes={int(c):int(np.count_nonzero(cls[changed]==c)) for c in np.unique(cls[changed])},max_abs_m=float(np.max(np.abs(delta))) if len(delta) else 0,
        range_m=[float(delta.min()),float(delta.max())] if len(delta) else [0,0],bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)] if len(yy) else None,
        changed_vs_old_full=int(np.count_nonzero(z[m]!=surfaces['old_full'][m]))))
rows=[]
for ident in (18,34,70,52,102,225):
    s=obj[ident-1];full=lab[s]==ident;m=full&~effective[s];base=next(r for r in prior['rows'] if r['lone']==ident);sy,sx=base['source_yx'];dy,dx=geo.step_at(sy,sx)
    top=float(z[s][m].max());near=m&(z[s]>=top-.5);errors=z[s][near].astype(float)-target[s][near];stages=[]
    for name,a in surfaces.items():
        q=np.asarray(a[s]);iy,ix=np.unravel_index(np.argmax(np.where(m,q,-np.inf)),q.shape)
        inner=nd.binary_erosion(m,iterations=3);residual=q.astype(float)-nd.gaussian_filter(q.astype(float),2)
        stages.append(dict(stage=name,core_m=float(a[sy,sx]),top_m=float(q[iy,ix]),top_yx=[int(s[0].start+iy),int(s[1].start+ix)],residual_sigma2_std_m=float(residual[inner].std())))
    depressions=[]
    for collar in (12.,24.):
        py,px=int(np.ceil(collar/dy))+2,int(np.ceil(collar/dx))+2;y0,y1=max(0,s[0].start-py),min(cls.shape[0],s[0].stop+py);x0,x1=max(0,s[1].start-px),min(cls.shape[1],s[1].stop+px)
        ss=np.s_[y0:y1,x0:x1];mm=(lab[ss]==ident)&dom[ss];assert int((lab[ss]==ident).sum())==int(full.sum())
        for name in ('source','prepared','raw','fit','old_full','F80'):
            q=np.asarray(surfaces[name][ss],float);dep=D._fill_from_edge(q,np.ones(q.shape,bool))-q;closed=mm&(dep>5)
            depressions.append(dict(collar_km=collar,stage=name,max_depth_m=float(dep[mm].max()),cells_over5m=int(closed.sum()),
                water_contacts=int((closed&(np.isin(cls[ss],(0,1,2))|(lake[ss]>0))).sum()),valley_contacts=int((closed&masks['source_valley_active'][ss]).sum())))
    rows.append(dict(lone=ident,bbox=[s[0].start,s[1].start,s[0].stop,s[1].stop],full_footprint_cells=int(full.sum()),source_yx=[sy,sx],stages=stages,
        tied_cells=int(near.sum()),tied_height_min_m=float(z[s][near].min()),tied_target_error_range_m=[float(errors.min()),float(errors.max())],depressions=depressions))
route=next(r for r in read(p/'pass_routes_v19.json') if r['id']==16)
result=dict(seconds=time.perf_counter()-t,controls=controls,rows=rows,pass16=route,raw_summit_findings=report['lone_summit_list'],terrain_accepted=False,
    limitation='Local depression and tie measurements are screens; no complete catchment or artificiality certification. R151 disposition remains separate.')
with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
