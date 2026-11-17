"""ri16: independent readback of the saved real inland fields. Does not import network_first or the producer.

From the committed blob only: field schema and custody (baseline, masks, anchor), fixed heights exact, complete
strict D8 descent to the registered ports, heights inside the saved limits and the saved limits inside the
approved ones, the saved forest descending, and what share of ground did what (on the coarse surface, on the
raise limit, below the coarse surface), for the whole measured area and for the plain and the high block apart.
The referee is rerun to confirm the adapter's reported numbers. Plain like-for-like shape numbers (the routine of
nf15/variant.py) are reported for the plain part. Writes a small drainage mask for the review layout.
"""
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
    C=D/'candidate_r2/out';state=read(C/'REPORT.json');entry=read(C/'journal/commit-000001.json');blob=C/'journal'/entry['blob']['path']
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
    m=generated_metric_summary(z,mask,frame,execution_scope=scope);metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)}
    gate=assess_generated_morphology(m['metrics'],state['mixture']['comparison_ranges'],complete_support=m['complete_contributor_support'])
    reported={k:v for k,v in state['measurements']['final'].items() if not isinstance(v,dict)}
    checks.update(referee_matches_report=metrics==reported,referee_verdict_matches_report=bool(gate['passed'])==state['all_reference_ranges_met'])
    plain=mask&(base<340.);block=mask&(base>=340.)
    def shares(sel):
        d=dz[sel];free=sel&~root
        return dict(cells=int(sel.sum()),share_of_measured=float(sel.sum()/mask.sum()),mean_above_coarse_m=float(d.mean()),median_above_coarse_m=float(np.median(d)),p95_above_coarse_m=float(np.quantile(d,.95)),
            highest_above_coarse_m=float(d.max()),on_coarse_surface_share=float((d<.5).mean()),on_raise_limit_share=float(F['capped'][sel].mean()),
            below_coarse_not_root_cells=int((dz[free]<0).sum()),roots_below_coarse_cells=int((root&sel&(dz<0)).sum()),deepest_below_coarse_m=float(-d.min()),channel_share=float(F['channel'][sel].mean()))
    regions=dict(measured=shares(mask),plain_below_340m=shares(plain),high_block_340m_and_above=shares(block)) if block.any() else dict(measured=shares(mask),plain_below_340m=shares(plain))
    def steps(sel):
        out={}
        for axis in (0,1):
            d=np.abs(np.diff(zz,axis=axis));ok=(sel[1:]&sel[:-1]) if axis==0 else (sel[:,1:]&sel[:,:-1])
            out[str(axis)]=dict(p99_m=float(np.quantile(d[ok],.99)),p999_m=float(np.quantile(d[ok],.999)),max_m=float(d[ok].max()),over_5m_share=float((d[ok]>5.).mean()),over_10m_share=float((d[ok]>10.).mean()))
        return out
    step_stats=dict(plain_below_340m=steps(plain))
    if block.any():step_stats['high_block_340m_and_above']=steps(block)
    # Plain like-for-like numbers on the largest fully measured square of plain, 1024 cells a side, nominal 50 m cells as on the fixture.
    cell=50.
    def above_floor(q):
        k=int(round(3000./cell));floor=ndimage.gaussian_filter(ndimage.minimum_filter(q,size=k,mode='nearest'),k/2.,mode='nearest');return q-np.minimum(floor,q)
    def numbers(q):
        gy,gx=np.gradient(q,cell,cell);slope=np.degrees(np.arctan(np.hypot(gy,gx)));k=int(round(1000./cell))
        rel=(ndimage.maximum_filter(q,size=k)-ndimage.minimum_filter(q,size=k))[k:-k:k//2,k:-k:k//2];rr=above_floor(q);low=rr<2.;away=ndimage.distance_transform_edt(~low)*cell
        return dict(slope_p50_deg=float(np.median(slope)),slope_p90_deg=float(np.quantile(slope,.9)),relief_1km_median_m=float(np.median(rel)),height_above_floor_p50_m=float(np.median(rr)),
            height_above_floor_p95_m=float(np.quantile(rr,.95)),valley_floor_share=float(low.mean()),distance_to_valley_floor_p90_m=float(np.quantile(away[~low],.9)) if (~low).any() else 0.)
    side=1024;ii=np.pad(np.cumsum(np.cumsum(plain,0),1),((1,0),(1,0)));count=ii[side:,side:]-ii[:-side,side:]-ii[side:,:-side]+ii[:-side,:-side]
    r0,c0=np.unravel_index(int(np.argmax(count)),count.shape);window=dict(row=int(r0),col=int(c0),side=side,plain_share=float(count[r0,c0]/side**2))
    like=numbers(zz[r0:r0+side,c0:c0+side]);earth=read(a.root/'ChatGPT/world_model/evidence/nf15/probe_r49/out/REPORT.json')['earth']
    passed=all(v for k,v in checks.items() if isinstance(v,bool))
    big=F['drainage_area_m2']>=2.5e7                                       # channels draining 25 km2 or more, from the saved field, display only
    np.savez_compressed(a.out/'DRAINAGE.npz',major_channels=big,sinks=sinks.reshape(h,w))
    (a.out/'VERIFY.json').write_text(json.dumps(dict(passed=bool(passed),checks=checks,pointer_jumps=jumps,candidate_blob_sha256=entry['blob']['sha256'],candidate_report_sha256=sha(C/'REPORT.json'),
        status=state['status'],referee=metrics,referee_passed=bool(gate['passed']),failed_ranges=[k for k,v in gate['comparisons'].items() if not v['inside']],ranges=state['mixture']['comparison_ranges'],
        raise_limit_m=limit,lower_limit_m=lower_limit,regions=regions,construction_forest=forest_report,steps=step_stats,plain_window=window,plain_like_for_like=like,earth_same_routine=earth,
        constructor=state['generation'].get('constructor'),drainage_sha256=sha(a.out/'DRAINAGE.npz'),scientific_acceptance=False,production_adoption=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    if not passed:raise SystemExit(1)
except SystemExit:raise
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
