"""Saved-input survey extending bed_full_contacts_20261030, no terrain execution.
REUSE CHECK: inspected installed seam7/glacial10/F11, runner35 contracts,
CODE_INTEGRATION_RECORD_2026-10-19 and bed_full_contacts. Reuse installed
component/geometry/ice-source definitions; pilot seam8/glacial15 are uninstalled
reference candidates and cannot be imported as a second pipeline.
"""
import hashlib,json,os,time,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_glacial_v10 as G
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';start=time.perf_counter()
receipt=ev/('input_descent_qualification_20261030/READBACK.json' if '--qualify-input-descent' in sys.argv else 'native_floor_qualification_20261030/READBACK.json' if '--qualify-native-floor' in sys.argv else 'native_downstream_qualification_20261030/READBACK.json' if '--qualify-native-seam' in sys.argv else 'downstream_native_interfaces_20261030.json' if '--native-interfaces' in sys.argv else 'stage_d_downstream_survey_20261030.json');assert not receipt.exists()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
if '--qualify-input-descent' in sys.argv:
    if '--receipt-dir' in sys.argv:receipt=Path(sys.argv[sys.argv.index('--receipt-dir')+1])/'READBACK.json'
    receipt.parent.mkdir(exist_ok=False)
    sys.stderr=(receipt.parent/'diagnostic.log').open('x',encoding='utf8',buffering=1)
    import l3_seam_grade_v9 as P
    import l3_seam_grade_v10 as N
    if '--repair-producer' in sys.argv:
        import importlib
        N=importlib.import_module(sys.argv[sys.argv.index('--repair-producer')+1])
    import l3_mountain_lem_v62 as D
    tests=[]
    for level,nxt in ((548.636962890625,548.635131835938),(100.,100.),(100.,101.),(100.,99.),(100.,99.99999)):
        legacy=N.input_descent_level(level,nxt,False);active=N.input_descent_level(level,nxt,True)
        assert legacy==level-.01
        assert active<level and (active>=nxt if nxt<level else active<nxt)
        tests.append(dict(level=level,input_next=nxt,legacy=legacy,active=active))
    box=[3535,3209,5082,4032];y0,x0,y1,x1=box;sw=np.s_[y0:y1,x0:x1]
    lem=rf/'mountain_lem_20261030_lone225_carve_v63_lp';seam=rf/'seam_grade_20261030_native_downstream_v9_lp'
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        cls=f['source_cls'][sw];water=np.isin(cls,(0,1,2,3))|(f['source_lake_id'][sw]>0)|f['source_selected_water'][sw]
        frozen=water|np.isin(cls,(5,7,9))
        for key in ('protect','outlets','canyon_trunk','source_water_island','source_fixed_bank','source_valley_active'):frozen|=f[key][sw]
        dom=np.load(lem/'lp_lem_domain.npy',mmap_mode='r')[sw]
        frozen|=(f['u_shape'][sw]>0)&(np.isin(cls,(4,5,6,11))|f['lem_extra'][sw])&~dom
        minimum=f['source_minimum_land_height_m'][sw];ceil=f['ceiling'][sw]
    with np.load(lem/'pass_frame_v19.npz') as f:frozen|=f['crest'][sw]|f['released'][sw]
    with np.load(lem/'pass_ramp_v24.npz') as f:q=f['fill'][sw];frozen|=np.isfinite(q)&(q!=0)
    zi=np.array(np.load(rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy',mmap_mode='r')[sw])
    zo=np.array(np.load(seam/'lp_lem.npy',mmap_mode='r')[sw]);changed=zo!=zi
    # The output surface is the effective upper bound of this read-only repair test.
    # No accepted height may be newly raised by this qualification.
    ceil=np.maximum(ceil,zo);dy,dx=SG.sheet_geom('lp').mean_step_km()
    a=zo.copy();b=zo.copy();args=(zi,changed,water,frozen,ceil,dy,dx)
    ra=P.repair_drainage(a,*args,minimum=minimum);rb=N.repair_drainage(b,*args,minimum=minimum)
    assert np.array_equal(a,b) and ra==rb
    q=zo.copy();rows=[]
    for k in range(8):
        current=N.repair_drainage(q,zi,q!=zi,water,frozen,ceil,dy,dx,pass_no=k+1,minimum=minimum,input_descent=True)
        for row in current:row['pass']=k+1
        rows+=current
        if sum(row['new_basins'] for row in current)==0:break
    seeds=water.copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
    labs,new,filled,_=N._new_basins(zi,q,seeds)
    blocked=[]
    fi=N.E5.fill_epsilon(zi.astype(float),seeds,1e-4,np.ones(8),False).reshape(zi.shape)
    rec=N.d8_receivers(fi,dy,dx).ravel()
    for j in new:
        cells=np.flatnonzero(labs.ravel()==j);cur=int(cells[np.argmin(q.ravel()[cells])]);lev=float(q.flat[cur]);initial=cur
        for counter in range(20000):
            nxt=int(rec[cur])
            if nxt<0:break
            lev=N.input_descent_level(lev,float(zi.flat[nxt]),True)
            if q.flat[nxt]>lev:
                if q.flat[nxt]!=zi.flat[nxt] and not frozen.flat[nxt] and zi.flat[nxt]<=lev:pass
                else:
                    blocked.append(dict(basin=int(j),cells=len(cells),start_yx=[int(initial//q.shape[1]+y0),int(initial%q.shape[1]+x0)],at_yx=[int(nxt//q.shape[1]+y0),int(nxt%q.shape[1]+x0)],steps=counter,level=lev,input_m=float(zi.flat[nxt]),output_m=float(q.flat[nxt]),frozen=bool(frozen.flat[nxt])));break
            else:lev=float(q.flat[nxt])
            cur=nxt
    depth=D._fill_from_edge(q.astype(float),np.ones(q.shape,bool))-q
    closure=float(depth[3754-y0,3724-x0])
    assert np.array_equal(q[frozen],zo[frozen]) and not np.any(q<minimum) and np.isfinite(q).all()
    result=dict(passed=closure<.01,seconds=time.perf_counter()-start,bbox=box,unit_cases=tests,null_kernel_byte_exact=True,held_exact=True,minimum_preserved=True,
        accepted_outlet_closure_m=closure,new_basins_after=len(new),changed_cells=int((q!=zo).sum()),repair_rows=rows,blockers=blocked,code_sha256=sha(Path(N.__file__)),producer=Path(N.__file__).name,
        limitation='In-memory qualification on complete reported seam zone, no terrain published. Full producer and independent readback still required.')
    with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(result));raise SystemExit(0 if result['passed'] else 1)
if '--qualify-native-floor' in sys.argv:
    import ast
    import l3_seam_grade_v8 as P
    import l3_seam_grade_v9 as N
    scripts=root/'v3_new_world/modeling/scripts'
    functions=lambda path:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text(encoding='utf8')).body if isinstance(n,ast.FunctionDef)}
    old=functions(scripts/'l3_seam_grade_v8.py');new=functions(scripts/'l3_seam_grade_v9.py')
    assert old.keys()==new.keys() and all(old[k]==new[k] for k in old if k not in ('main','repair_drainage'))
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
        minimum=f['source_minimum_land_height_m'];held=f['protect']|f['outlets']|f['source_fixed_bank']|f['source_valley_active'];cls=f['source_cls'];wet=f['source_selected_water']|(f['source_lake_id']>0)|np.isin(cls,(0,1,2,3));ceil=f['ceiling']
    candidates=np.isfinite(minimum)&~held&~wet;y,x=map(int,np.argwhere(candidates)[0]);pad=48
    ss=np.s_[max(0,y-pad):y+pad+1,max(0,x-pad):x+pad+1];base=np.array(np.load(rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy',mmap_mode='r')[ss]);floor=minimum[ss];frozen=held[ss];water=wet[ss]
    cy,cx=y-ss[0].start,x-ss[1].start;changed=np.zeros(base.shape,bool);changed[max(0,cy-3):cy+4,max(0,cx-3):cx+4]=True;changed&=~frozen&~water
    trial=base.copy();trial[changed]+=20;assert changed.any()
    args=(base,changed,water,frozen,ceil[ss],2.246,1.843)
    a=trial.copy();b=trial.copy();ra=P.repair_drainage(a,*args);rb=N.repair_drainage(b,*args)
    assert ra==rb and np.array_equal(a,b)
    trial[cy,cx]=floor[cy,cx]-10;assert trial[cy,cx]<floor[cy,cx]
    constrained=np.maximum(trial,floor).astype(np.float32);N.repair_drainage(constrained,*args,minimum=floor)
    assert not np.any(constrained<floor) and np.array_equal(constrained[frozen],base[frozen])
    result=dict(passed=True,seconds=time.perf_counter()-start,real_source_center_yx=[y,x],context_shape=list(base.shape),
        disabled_floor_kernel_byte_exact=True,active_lower_bound_and_held_checks=True,fixture_perturbations_m=[20,-10],
        other_scientific_functions_ast_exact=True,code_sha256=sha(scripts/'l3_seam_grade_v9.py'),
        limitation='Perturbed actual shore context exercises the existing kernel; no terrain publication or catchment/morphology claim.')
    receipt.parent.mkdir()
    with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(result));raise SystemExit(0)
if '--qualify-native-seam' in sys.argv:
    import ast
    import l3_source_support_v15 as S
    import l3_seam_grade_v7 as P
    import l3_seam_grade_v8 as N
    scripts=root/'v3_new_world/modeling/scripts'
    functions=lambda path:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text(encoding='utf8')).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    old=functions(scripts/'l3_seam_grade_v7.py');new=functions(scripts/'l3_seam_grade_v8.py')
    assert old.keys()==new.keys() and all(old[k]==new[k] for k in old if k not in ('main','build_units'))
    oldsource=functions(scripts/'l3_source_support_v14.py');newsource=functions(scripts/'l3_source_support_v15.py')
    assert all(oldsource[k]==newsource[k] for k in oldsource)
    field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz';terrain=rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'
    f=np.load(field);z=np.load(terrain,mmap_mode='r');native=S.native_downstream_field(f,np.s_[:,:],z)
    assert S.check_native_downstream(native,z,z)['held_bit_exact'];cases=[]
    points=[(3754,3724),tuple(np.argwhere(native['wet']&~(np.isin(native['cls'],(0,1,2,3))|(native['lake']>0)))[0]),tuple(np.argwhere(native['island'])[0])]
    class Fields(dict):
        @property
        def files(self):return list(self)
    for y,x in points:
        sl=np.s_[max(0,y-16):y+17,max(0,x-16):x+17];window=Fields({k:f[k][sl] for k in ('upl_type','upl_group','region_id','upl_mean','upl_peak','lem_extra')})
        c=native['cls'][sl];l=native['lake'][sl];ref=native['reference'][sl];args=(c,l,window,np.s_[:,:],ref,{},lambda _:None)
        a=P.build_units(*args);b=N.build_units(*args)
        assert all(np.array_equal(v,w) for v,w in zip(a,b))
        active=N.build_units(*args,explicit_water=native['water'][sl]);assert not (active[-2]&native['wet'][sl]).any()
        assert not (active[-1]&native['island'][sl]).any()
        cases.append(dict(center_yx=[int(y),int(x)],shape=list(c.shape),null_arrays_exact=True,explicit_wet_and_island_ownership=True))
    # Negative checks must reject changed held pixels and a lowered dry minimum.
    y,x=np.argwhere(native['wet'])[0];small={k:(v[y:y+1,x:x+1] if isinstance(v,np.ndarray) else v) for k,v in native.items()};before=np.array(z[y:y+1,x:x+1]);after=before+1
    try:S.check_native_downstream(small,before,after)
    except ValueError:pass
    else:raise AssertionError('Changed water accepted')
    result=dict(passed=True,seconds=time.perf_counter()-start,source_sha256=sha(field),terrain_sha256=sha(terrain),summary=native['summary'],cases=cases,
        all_inherited_source_functions_ast_exact=True,all_seam_scientific_functions_ast_exact_except_optional_unit_mask=True,changed_water_rejected=True,
        code={k:sha(scripts/k) for k in ('l3_source_support_v15.py','l3_seam_grade_v8.py')},
        limitation='Real source-interface and unit-kernel qualification, not full seam execution or catchment proof. Full-sheet seam retains complete global unit/calibration context.')
    receipt.parent.mkdir()
    with receipt.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    print(json.dumps(result));raise SystemExit(0)
if '--native-interfaces' in sys.argv:
    field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
    terrain=rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'
    partition=rf/'partition_20260924_v17d_lp/lp_partition.npz'
    with np.load(field) as f:
        cls=f['source_cls'];lake=f['source_lake_id'];wet=f['source_selected_water'];minimum=f['source_minimum_land_height_m']
        prot=f['protect'];outlets=f['outlets'];island=f['source_water_island'];body=f['source_water_body_code'];zs=f['z_start']
    with np.load(partition) as p:oldcls=p['cls'];oldlake=p['lake_id']
    legacy_predicate=np.isin(cls,(0,1,2))|(lake>0);missing=wet&~legacy_predicate;physical=legacy_predicate|wet
    z=np.load(terrain,mmap_mode='r')
    hist=lambda a:{str(k):int(n) for k,n in zip(*np.unique(a,return_counts=True))}
    checks=dict(selected_water_exact=bool(np.array_equal(z[wet],zs[wet])),minimum_violations=int((z<minimum).sum()),
        physical_water_minimum_overlap=int((physical&np.isfinite(minimum)).sum()),physical_water_island_overlap=int((physical&island).sum()),
        unmatched_selected_held=bool(prot[missing].all()),unmatched_selected_outlets=int(outlets[missing].sum()))
    assert checks['selected_water_exact'] and checks['minimum_violations']==0 and checks['physical_water_minimum_overlap']==0 and checks['physical_water_island_overlap']==0
    costs=[]
    for name in ('seam_grade_20260929_r1_lp','glacial_20260929_r1_lp','heights_v17_20260929_r1_lp','drainage_integrity_20260929_r1_lp','routing_qa_20261001_c2_lp','interiors_a_20261003_m2_ela_tarem','interiors_b_20261003_m2_ela_tarem','interiors_b2_20261003_m2_ela_tarem'):
        d=rf/name;pv=read(d/'PROVENANCE.json');files=[p for p in d.iterdir() if p.is_file()]
        costs.append(dict(generation=name,seconds=pv['run']['seconds'],files=len(files),bytes=sum(p.stat().st_size for p in files)))
    result=dict(status='INTERFACE_AUDIT_ONLY_NOT_ROUTING',source_sha256=sha(field),terrain_sha256=sha(terrain),partition_sha256=sha(partition),
        class_changes=int((cls!=oldcls).sum()),lake_id_changes=int((lake!=oldlake).sum()),lake_membership_changes=int(((lake>0)!=(oldlake>0)).sum()),
        selected_water_cells=int(wet.sum()),selected_water_missing_from_old_predicate=int(missing.sum()),unmatched_classes=hist(cls[missing]),unmatched_body_codes=hist(body[missing]),
        checks=checks,measured_prior_costs=costs,seconds=time.perf_counter()-start,
        limitations='Read-only source interface and prior-cost audit. Explicit selected water includes flowing water; lake IDs alone are not a wet mask. No downstream generation, route proof, or new terrain approval.')
    with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(result));raise SystemExit(0)
out=rf/'mountain_lem_20261029_bed_review_v62_lp';report=read(out/'report.json');audit=read(ev/'bed_full_contacts_20261030.json');row=next(r for r in audit['rows'] if r['lone']==225)
field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
with np.load(field) as f:cls=f['source_cls'];fam=f['family'];prot=f['protect'];minimum=f['source_minimum_land_height_m'];lake=f['source_lake_id']
H,W=cls.shape;geo=SG.sheet_geom('lp',H,W);a,b,c,d=row['bbox'];dy,dx=geo.step_at((a+c)/2,(b+d)/2)
with np.load(rf/report['partition']/'lp_partition.npz') as f:legacy=f['cls'];legacy_lake=f['lake_id']
class_diff=int(np.count_nonzero(cls!=legacy));lake_diff=int(np.count_nonzero(lake!=legacy_lake))
labels,n=nd.label(cls==5,np.ones((3,3),bool));m=labels[a:c,b:d]==225;assert int(m.sum())==row['full_footprint_cells']
z=np.load(out/'lp_lem.npy',mmap_mode='r');dom=np.load(out/'lp_lem_domain.npy',mmap_mode='r')
overlay=rf/'glacial_overlay_20260920_v1/lp_glacial.npz';l8=rf/'l8_routing_20260924_v16_p2d_lp/lp_l8.npz'
with np.load(overlay) as f:gflag=G.blocks_to_px(f['glacial'].astype('uint8'),H,W).astype(bool)
with np.load(l8) as f:swe=np.nan_to_num(np.asarray(f['swe_peak_mm'],np.float32),nan=0.)
assert swe.shape==(H,W)
rows=[]
for collar in (0,35,100):
    py,px=int(np.ceil(collar/dy)),int(np.ceil(collar/dx));y0,x0,y1,x1=max(0,a-py),max(0,b-px),min(H,c+py),min(W,d+px);ss=np.s_[y0:y1,x0:x1]
    subject=labels[ss]==225;active=dom[ss]&~prot[ss];top=subject&(z[ss]>=float(z[a:c,b:d][m].max())-.5)
    # Source predicates copied from installed G.main; no routing or carving is run.
    ice_flag=gflag[ss]&active&~top;ice_family=np.isin(fam[ss],(8,17))&active&~top;ice_swe=(swe[ss]>=G.SWE_G)&dom[ss];ice=ice_flag|ice_family|ice_swe
    rows.append(dict(collar_km=collar,bbox=[y0,x0,y1,x1],complete_lone_cells=int(subject.sum()),class_differences=int(np.count_nonzero(cls[ss]!=legacy[ss])),
        lake_differences=int(np.count_nonzero(lake[ss]!=legacy_lake[ss])),lone_protected=int((subject&prot[ss]).sum()),summit_top_cells=int(top.sum()),
        source_ice_cells=int(ice.sum()),source_ice_on_lone=int((ice&subject).sum()),ice_flag_on_lone=int((ice_flag&subject).sum()),ice_family_on_lone=int((ice_family&subject).sum()),
        ice_swe_on_lone=int((ice_swe&subject).sum()),swe_lone_min_max=[float(swe[ss][subject].min()),float(swe[ss][subject].max())],
        families_on_lone={int(v):int(np.count_nonzero(fam[ss][subject]==v)) for v in np.unique(fam[ss][subject])},
        active_domain_edge_cells=int(active[0].sum()+active[-1].sum()+active[1:-1,0].sum()+active[1:-1,-1].sum()),
        finite_minimum_on_lone=int((subject&np.isfinite(minimum[ss])).sum())))
result=dict(status='SAVED_INPUT_SURVEY_ONLY',seconds=time.perf_counter()-start,subject=dict(generation=out.name,lone=225,bbox=row['bbox']),
    source_sha256=sha(field),report_sha256=sha(out/'report.json'),ice_overlay_sha256=sha(overlay),l8_sha256=sha(l8),sheet_class_differences=class_diff,sheet_lake_differences=lake_diff,
    inspected_producers={name:sha(root/'v3_new_world/modeling/scripts'/name) for name in ('l3_seam_grade_v7.py','l3_glacial_v10.py','l3_plains_stage_v11.py')},rows=rows,
    limitations='No downstream stage, drainage network, complete catchment proof or morphology prediction. L8 ice proxy is historical. Local class equality cannot qualify whole-sheet source binding.')
with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
