import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    import numpy as np
    from scipy import ndimage
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology,NETWORK_FIELD_DTYPES
    C=D/'candidate_r1/out';state=read(C/'REPORT.json');entry=read(C/'journal/commit-000001.json');blob=C/'journal'/entry['blob']['path']
    assert sha(blob)==entry['blob']['sha256'] and entry['state']==state
    profile=state['profile'];request=read(a.root/profile['authority']['request']['path']);frame=profile['metric_frame'];scope=state['real_unit_scope']['execution_scope']
    with np.load(blob,allow_pickle=False) as f:
        assert {k:str(f[k].dtype) for k in f.files}==NETWORK_FIELD_DTYPES
        F={k:f[k] for k in ('height_m','baseline_m','authored_fixed','context_fixed','outlets','measurement_mask','upper_m','lower_m','forest_receiver','root','channel','capped','drainage_area_m2')}
    z=F['height_m'];base=F['baseline_m'];h,w=z.shape;n=z.size;assert (h,w)==(4179,2839) and np.isfinite(z).all()
    with np.load(a.root/request['support']['path'],allow_pickle=False) as f:assert np.array_equal(base,f['baseline_m'])
    with np.load(a.root/request['controls']['path'],allow_pickle=False) as f:
        for k in ('authored_fixed','context_fixed','outlets'):assert np.array_equal(F[k],f[k]),k
    fixed=F['authored_fixed']|F['context_fixed'];ports=F['outlets'];mask=F['measurement_mask'];root=F['root']
    relief=state['generation']['targets']['relief_1km_mw_m'];limit=profile['connectivity']['raise_relief_factor']*relief;lower_limit=profile['connectivity']['max_lower_m']
    zz=z.astype(np.float64);dz=zz-base
    checks=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),anchor_exact=bool(float(z[1573,1156])==308.0863342285156),
        within_saved_limits=bool(np.all(z<=F['upper_m']) and np.all(z>=F['lower_m'])),
        saved_limits_within_approved=bool(np.all(F['upper_m'].astype(float)-base<=limit+1e-3) and np.all(F['lower_m'].astype(float)-base>=-lower_limit-1e-3)),
        limits_closed_on_fixed=bool(np.array_equal(F['upper_m'][fixed],base[fixed]) and np.array_equal(F['lower_m'][fixed],base[fixed])),
        fixed_count=int(fixed.sum())==292993,port_count=int(ports.sum())==4436)
    # Independent strict D8 descent on the saved heights.
    index=np.arange(n).reshape(h,w);pad=np.pad(zz,1,constant_values=np.inf);best=np.full((h,w),np.inf);rec=index.copy()
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy==0 and dx==0:continue
            nb=pad[1+dy:1+dy+h,1+dx:1+dx+w];take=(nb<zz)&(nb<best);best[take]=nb[take];yy,xx=np.nonzero(take);rec[yy,xx]=(yy+dy)*w+(xx+dx)
    del pad,best
    rec[ports]=index[ports];r=rec.ravel().copy();sinks=(r==np.arange(n))&~ports.ravel();jumps=0
    while True:
        nxt=r[r];jumps+=1
        if np.array_equal(nxt,r) or jumps>40:break
        r=nxt
    reached=ports.ravel()[r];checks.update(interior_sinks=int(sinks.sum()),cells_not_reaching_a_port=int((~reached).sum()),complete_drainage=bool(not sinks.any() and reached.all()))
    forest=F['forest_receiver'].ravel();linked=forest>=0
    # Reported, not gated (verify_r2 gated both and was wrong to): the constructor claims descent on the raw D8 surface, checked above,
    # not along its construction forest, where cells on the raise limit and lifted pits may tie; forest terminals are all fixed cells, not only ports.
    flat=z.ravel()[linked]<=z.ravel()[forest[linked]]
    forest_report=dict(edges=int(linked.sum()),edges_not_descending=int(flat.sum()),share=float(flat.mean()),terminals=int((~linked).sum()),terminals_all_fixed=bool(fixed.ravel()[~linked].all()))
    del index,rec,r,nxt,reached,zz,yy,xx,take,nb
    m=generated_metric_summary(z,mask,frame,execution_scope=scope);metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)}
    gate=assess_generated_morphology(m['metrics'],state['mixture']['comparison_ranges'],complete_support=m['complete_contributor_support'])
    reported={k:v for k,v in state['measurements']['final'].items() if not isinstance(v,dict)}
    checks.update(referee_matches_report=metrics==reported,referee_verdict_matches_report=bool(gate['passed'])==state['all_reference_ranges_met'])
    plain=mask&(base<340.);block=mask&(base>=340.)
    def shares(sel):
        d=dz[sel];free=sel&~root
        return dict(cells=int(sel.sum()),share_of_measured=float(sel.sum()/mask.sum()),mean_above_coarse_m=float(d.mean()),median_above_coarse_m=float(np.median(d)),p95_above_coarse_m=float(np.quantile(d,.95)),
            highest_above_coarse_m=float(d.max()),within_half_metre_of_coarse_share=float((np.abs(d)<.5).mean()),on_raise_limit_share=float(F['capped'][sel].mean()),
            below_coarse_not_root_cells=int((dz[free]<0).sum()),roots_below_coarse_cells=int((root&sel&(dz<0)).sum()),deepest_below_coarse_m=float(-d.min()),channel_share=float(F['channel'][sel].mean()))
    regions=dict(measured=shares(mask),plain_below_340m=shares(plain),high_block_340m_and_above=shares(block)) if block.any() else dict(measured=shares(mask),plain_below_340m=shares(plain))
    def steps(sel):
        out={}
        for axis in (0,1):
            d=np.abs(np.diff(z.astype(float),axis=axis));ok=(sel[1:]&sel[:-1]) if axis==0 else (sel[:,1:]&sel[:,:-1])
            out[str(axis)]=dict(p99_m=float(np.quantile(d[ok],.99)),p999_m=float(np.quantile(d[ok],.999)),max_m=float(d[ok].max()),over_5m_share=float((d[ok]>5.).mean()),over_10m_share=float((d[ok]>10.).mean()))
        return out
    step_stats=dict(plain_below_340m=steps(plain))
    if block.any():step_stats['high_block_340m_and_above']=steps(block)
    # Keep raw-surface connectivity separate from distributional shape diagnostics.
    from world_model.district_descriptors import hypsometric_comparison
    import l3_plains_stage_v141 as plains
    import runpy
    _, geometry=plains.district_latlon_geometry(frame,z.shape)
    dy=float(np.hypot(geometry['gyy'][0,0],geometry['gxy'][0,0]))*1000.
    dx=np.hypot(geometry['gyx'][:,0],geometry['gxx'][:,0])*1000.;del geometry
    whole=hypsometric_comparison(z,mask,(dy,dx),role='generated_measurement_support')
    checks['hypsometry_matches_report']=whole==state['shape_comparison']
    olddir=D.parent/'ri16/candidate_r2/out';oldstate=read(olddir/'REPORT.json')
    oldentry=read(olddir/'journal/commit-000001.json');oldblob=olddir/'journal'/oldentry['blob']['path']
    assert sha(oldblob)==oldentry['blob']['sha256']
    with np.load(oldblob,allow_pickle=False) as f:
        oldz=f['height_m'];checks['measurement_mask_unchanged']=np.array_equal(mask,f['measurement_mask'])
        checks['baseline_unchanged']=np.array_equal(base,f['baseline_m'])
    checks['registered_ranges_unchanged']=state['mixture']['comparison_ranges']==oldstate['mixture']['comparison_ranges']
    region_metrics={};hypsometry={};deltas={}
    for name,sel in (('plain_below_340m',plain),('high_block_340m_and_above',block)):
        region_metrics[name]=generated_metric_summary(z,sel,frame,execution_scope=scope)
        d=(z-oldz)[sel];deltas[name]=dict(mean_m=float(d.mean()),median_m=float(np.median(d)),p10_p90_m=np.quantile(d,[.1,.9]).tolist(),min_m=float(d.min()),max_m=float(d.max()))
    role='existing_measurement_mask_and_baseline_below_340m'
    for scale in (500,1000,2000):
        for origin in (0,500):
            key=f'{scale}_{origin}'
            hypsometry[key]=hypsometric_comparison(z,plain,(dy,dx),window_m=scale,origin_m=(origin,origin),role=role)
    oracle=runpy.run_path(str(D.parent/'hy17/measure.py'))['independent_window_check'](z,plain,(dy,dx))
    poisoned=z.copy();poisoned[~plain]=np.nan
    checks['excluded_poison_invariant']=hypsometric_comparison(poisoned,plain,(dy,dx),role=role)==hypsometry['1000_0'];del poisoned
    sources=read(D.parent/'hy17/CONFIG.json')['sources'];distances={};reference_summaries={}
    oldshape=read(D.parent/'hy17/probe_r1/out/attempt22_plain.json')['series']
    for name in sources:
        source=read(D.parent/f'hy17/probe_r1/out/{name}.json')['series']
        reference_summaries[name]=source['1000_0']
        distances[name]={}
        for key,new in hypsometry.items():
            assert new['complete_windows']==oldshape[key]['complete_windows']
            distances[name][key]={}
            for mode in ('raw','plane_removed'):
                curve=np.array(source[key]['summaries'][mode]['all']['mean_fraction_at_or_above'])
                distances[name][key][mode]={}
                for label,series in (('attempt22',oldshape),('attempt23',hypsometry)):
                    target=np.array(series[key]['summaries'][mode]['all']['mean_fraction_at_or_above'])
                    distances[name][key][mode][label]=float(np.mean(np.abs(curve-target)))
    channel_above_coarse={}
    for name,sel in (('plain',plain),('high_block',block)):
        values=dz[sel&F['channel']]
        channel_above_coarse[name]=dict(cells=len(values),p10_p50_p90_m=np.quantile(values,[.1,.5,.9]).tolist())
    oldverify=read(D.parent/'ri16/verify_r3/out/VERIFY.json')
    passed=all(v for k,v in checks.items() if isinstance(v,(bool,np.bool_)))
    np.savez_compressed(a.out/'DRAINAGE.npz',major_channels=F['drainage_area_m2']>=2.5e7,sinks=sinks.reshape(h,w))
    report=dict(passed=bool(passed),checks=checks,pointer_jumps=jumps,candidate_blob_sha256=entry['blob']['sha256'],candidate_report_sha256=sha(C/'REPORT.json'),
        status=state['status'],referee=metrics,referee_passed=bool(gate['passed']),failed_ranges=[k for k,v in gate['comparisons'].items() if not v['inside']],ranges=state['mixture']['comparison_ranges'],
        raise_limit_m=limit,lower_limit_m=lower_limit,regions=regions,region_metrics=region_metrics,construction_forest=forest_report,steps=step_stats,plain_window=oldverify['plain_window'],
        channel_above_coarse=channel_above_coarse,change_from_attempt22=deltas,attempt22_referee=oldverify['referee'],hypsometry=hypsometry,
        reference_primary_hypsometry=reference_summaries,mean_curve_absolute_distances=distances,independent_oracle=oracle,
        constructor=state['generation'].get('constructor'),drainage_sha256=sha(a.out/'DRAINAGE.npz'),
        shape_is_acceptance_gate=False,scientific_acceptance=False,production_adoption=False,
        limitations=['Local hypsometry does not measure valley spacing or spatial arrangement','High block still uses a plains module','Regional fall mismatch and fixed collar remain','Historical floor-derived shape ranges remain unvalidated'])
    (a.out/'VERIFY.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    if not passed:raise SystemExit(1)
except SystemExit:raise
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
