"""Independent source-bound and path certificates for the frozen conflict test.

REUSE CHECK: bf14/verify_fields_v2.py established complete physical control
distances and retained input identity. Reuse its perimeter/haversine oracle,
then use direct Python path transport, with no drainage_contracts import, to
verify this new diagnostic. No height selection or morphology repair is run.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from cearoi_metric_v1 import RADIUS_KM
    source=D/'diagnose_r1/out';report=read(source/'REPORT.json');chains=read(source/'CHAINS.json')
    assert report['passed'] and sha(source/'ARRAYS.npz')==report['arrays_sha256'] and sha(source/'CHAINS.json')==report['chains_sha256']
    with np.load(source/'ARRAYS.npz',allow_pickle=False) as archive:fields={k:archive[k] for k in archive.files}
    B=D.parent/'bf14';config=read(B/'baseline_r1/out/CONFIG.json')
    assert sha(B/'baseline_r1/out/CONFIG.json')==report['config_sha256']
    assert sha(B/'baseline_r1/out/FIELDS.npz')==report['source_fields_sha256']
    assert sha(B/'compare_r1/out/REPORT.json')==report['source_v146_report_sha256']
    for rel,digest in report['code'].items():assert sha(a.root/rel)==digest,rel
    with np.load(B/'baseline_r1/out/FIELDS.npz',allow_pickle=False) as archive:
        for key,old in [('base','baseline_m'),('authored','authored_fixed'),('context','context_fixed'),('ports','outlets'),
                        ('baseline_initial','initial_m'),('baseline_receiver','initial_witness_receiver'),
                        ('baseline_drop','initial_witness_drop_m'),('baseline_closed_lower','initial_lower_m'),('baseline_closed_upper','initial_upper_m')]:
            assert np.array_equal(fields[key].reshape(archive[old].shape),archive[old]),key
        expected=(archive['baseline_m'].astype(float)+archive['requested_initial_delta_m']).astype(np.float32)
        expected[fields['fixed']]=archive['baseline_m'][fields['fixed']]
        assert np.array_equal(expected,fields['wish'])
    z=fields['base'];h,w=z.shape;n=z.size;frame=config['frame'];yy,xx=np.indices(z.shape)
    fixed=fields['fixed'].ravel();ports=fields['ports'].ravel();assert np.array_equal(fixed,(fields['authored']|fields['context']).ravel())
    radius=RADIUS_KM*1000.;lat=np.radians(frame['lat_n']-(yy+.5)*frame['dlat_deg']);lon=np.radians(frame['lon_w']+(xx+.5)*frame['dlon_deg'])
    north=2*math.pi*radius/360.*frame['dlat_deg'];east=2*math.pi*radius/360.*frame['dlon_deg']*np.cos(lat)
    c=config['collar_cells'];perimeter=(((yy==c-1)|(yy==h-c))&(xx>=c-1)&(xx<=w-c))
    perimeter|=(((xx==c-1)|(xx==w-c))&(yy>=c-1)&(yy<=h-c));perimeter|=fields['authored']
    la,lo=lat[perimeter],lon[perimeter];distance=np.zeros(n);free=np.flatnonzero(~fixed)
    for start in range(0,len(free),256):
        ids=free[start:start+256];qla=lat.ravel()[ids,None];qlo=lon.ravel()[ids,None]
        hav=np.sin((qla-la)/2)**2+np.cos(qla)*np.cos(la)*np.sin((qlo-lo)/2)**2
        distance[ids]=2*radius*np.arcsin(np.sqrt(np.clip(hav,0,1))).min(axis=1)
    taper=np.clip(distance/config['taper_m'],0,1);taper=taper*taper*(3-2*taper)
    budget=config['construction']['max_initial_adjustment_m']*taper
    np.testing.assert_allclose(fields['budget'].ravel(),budget,rtol=0,atol=1e-8)
    def rounded_box(lo,hi):
        lower=lo.astype(np.float32);upper=hi.astype(np.float32)
        lower=np.where(lower.astype(float)<lo,np.nextafter(lower,np.float32(np.inf)),lower)
        upper=np.where(upper.astype(float)>hi,np.nextafter(upper,np.float32(-np.inf)),upper)
        return lower,upper
    lower,upper=rounded_box(z.ravel().astype(float)-fields['budget'].ravel(),z.ravel().astype(float)+fields['budget'].ravel())
    lower[fixed]=upper[fixed]=z.ravel()[fixed]
    assert np.array_equal(lower,fields['physical_lower']) and np.array_equal(upper,fields['physical_upper'])
    wish=fields['wish'].ravel();error=report['minimax_error_bracket_m'][1]
    openlo,openhi=rounded_box(np.maximum(lower.astype(float),wish.astype(float)-error),np.minimum(upper.astype(float),wish.astype(float)+error))
    assert np.array_equal(openlo,fields['open_lower']) and np.array_equal(openhi,fields['open_upper'])
    def shift(value,drop,up):
        exact=float(value)+float(drop) if up else float(value)-float(drop)
        result=np.float32(exact)
        if (up and float(result)<exact) or (not up and float(result)>exact):
            result=np.nextafter(result,np.float32(np.inf if up else -np.inf))
        if (up and result<=value) or (not up and result>=value):
            result=np.nextafter(value,np.float32(np.inf if up else -np.inf))
        return result
    def close_box(lo,hi,receiver,order,drops):
        lo=lo.copy();hi=hi.copy()
        for node in order:
            parent=receiver[node]
            if parent>=0:hi[parent]=min(hi[parent],shift(hi[node],drops[node],False))
        for node in order[::-1]:
            parent=receiver[node]
            if parent>=0:lo[node]=max(lo[node],shift(lo[parent],drops[node],True))
        return lo,hi
    def check_forest(prefix,levels):
        r=fields[prefix+'_receiver'];order=fields[prefix+'_order'];drop=fields[prefix+'_drop']
        assert sorted(order.tolist())==list(range(n)) and np.array_equal(r<0,ports)
        position=np.empty(n,np.int64);position[order]=np.arange(n)
        ids=np.flatnonzero(r>=0);parents=r[ids];dy=parents//w-ids//w;dx=parents%w-ids%w
        assert np.all(np.maximum(abs(dy),abs(dx))==1) and np.all(position[ids]<position[parents])
        length=np.hypot(dy*north,dx*east.ravel()[ids]);fall=z.ravel()[ids].astype(float)-z.ravel()[parents]
        expected=np.where(fall>0,np.minimum(config['construction']['minimum_grade']*length,.5*fall),config['construction']['minimum_grade']*length)
        np.testing.assert_allclose(drop[ids],expected,rtol=2*np.finfo(np.float32).eps,atol=1e-11)
        assert np.all(drop[ids]>0) and np.all(drop[ports]==0)
        if levels is not None:assert np.all(levels[ids].astype(float)-levels[parents]>=drop[ids])
        reached=ports.copy()
        for node in order[::-1]:
            if r[node]>=0:reached[node]=reached[r[node]]
        assert reached.all();return r,order,drop,len(ids)
    br,bo,bd,be=check_forest('baseline',fields['baseline_initial'].ravel())
    blo,bhi=close_box(openlo,openhi,br,bo,bd)
    assert np.array_equal(blo,fields['baseline_closed_lower']) and np.array_equal(bhi,fields['baseline_closed_upper'])
    assert np.all(blo<=bhi) and np.all(fields['baseline_initial'].ravel()>=openlo) and np.all(fields['baseline_initial'].ravel()<=openhi)
    pr,po,pd,pe=check_forest('proposal',fields['proposal_levels'])
    checks={}
    for box,lo,hi in [('minimax',openlo,openhi),('physical',lower,upper)]:
        cl,ch=close_box(lo,hi,pr,po,pd)
        assert np.array_equal(cl,fields[box+'_closed_lower']) and np.array_equal(ch,fields[box+'_closed_upper'])
        conflicts=np.flatnonzero(cl>ch);rows=chains[box]
        assert conflicts.tolist()==[v['cell'] for v in rows]
        for row in rows:
            path=row['path'];node=row['cell'];us,ds=path[0],path[-1]
            assert us==row['upper_source']==int(fields[box+'_upper_source'][node])
            assert ds==row['lower_source']==int(fields[box+'_lower_source'][node]) and node in path
            assert len(set(path))==len(path)
            for child,parent in zip(path,path[1:]):assert pr[child]==parent
            value=lo[ds]
            for child in path[-2::-1]:value=shift(value,pd[child],True)
            assert value>hi[us]
            continuous=float(lo[ds])+math.fsum(float(pd[child]) for child in path[:-1])-float(hi[us])
            assert abs(continuous-row['continuous_endpoint_excess_m'])<1e-10
            assert row['conflict_gap_m']==float(cl[node])-float(ch[node])
            assert fields['context'].ravel()[ds] and not fixed[us] and openhi[us]<upper[us]
            assert row['upper_bound_kind']=='request_error' and row['lower_bound_kind']=='fixed_collar'
        assert len(conflicts)==report['intervals'][box]['conflicting_cells']
        checks[box]=dict(conflicts=len(conflicts),unique_pairs=len(set((v['upper_source'],v['lower_source']) for v in rows)),
            direct_path_certificates=len(rows),continuous_contradictions=sum(v['continuous_endpoint_excess_m']>0 for v in rows))
    assert checks['minimax']['conflicts']==127 and checks['physical']['conflicts']==0
    cr,co,cd,ce=check_forest('counterfactual',fields['counterfactual_levels'])
    cflo,cfhi=close_box(openlo,openhi,cr,co,cd)
    assert np.isfinite(fields['counterfactual_levels']).all() and np.all(fields['counterfactual_levels'][fixed]<=z.ravel()[fixed])
    assert int(np.sum(cflo>cfhi))==report['counterfactual']['closed_conflicts']==127
    # Derived sensitivity certificate, not a changed control or adopted recipe.
    # Only this proposed forest and one algorithmic upper cap are considered.
    cap_sources=set(v['upper_source'] for v in chains['minimax']);assert len(cap_sources)==1
    cell=cap_sources.pop();threshold=fields['minimax_closed_lower'][cell]
    assert not fixed[cell] and openhi[cell]<threshold<=upper[cell]
    changed=openhi.copy();changed[cell]=threshold
    sl,sh=close_box(openlo,changed,pr,po,pd);assert np.all(sl<=sh)
    below=changed.copy();below[cell]=np.nextafter(threshold,np.float32(-np.inf))
    tl,th=close_box(openlo,below,pr,po,pd);assert tl[cell]>th[cell]
    np.savez_compressed(a.out/'SENSITIVITY.npz',single_cap_upper=changed,closed_lower=sl,closed_upper=sh,
        predecessor_cap_upper=below,predecessor_closed_lower=tl,predecessor_closed_upper=th)
    sensitivity=dict(cell=cell,yx=[cell//w,cell%w],original_cap_m=float(openhi[cell]),minimum_fixed_forest_cap_m=float(threshold),
        cap_increase_m=float(threshold)-float(openhi[cell]),physical_upper_m=float(upper[cell]),
        physical_headroom_above_threshold_m=float(upper[cell])-float(threshold),request_m=float(wish[cell]),
        fixed_forest_error_at_this_cell_m=float(threshold)-float(wish[cell]),
        resolved_conflicts=int(np.sum(sl>sh)),predecessor_conflicts=int(np.sum(tl>th)),
        bound_change_is_diagnostic_only=True,uniform_minimax_optimum_claimed=False,selected_terrain_generated=False)
    save(a.out/'VERIFY.json',dict(passed=True,source_report_sha256=sha(source/'REPORT.json'),
        source_arrays_sha256=sha(source/'ARRAYS.npz'),source_chains_sha256=sha(source/'CHAINS.json'),
        independent_budget_cells=n,complete_old_forest_feasible_in_original_minimax=True,
        baseline_edges=be,proposal_edges=pe,counterfactual_edges=ce,conflict_checks=checks,sensitivity=sensitivity,
        sensitivity_sha256=sha(a.out/'SENSITIVITY.npz'),
        proposal_fixed_level_above_controls=int(np.sum(fields['proposal_levels'][fixed]>z.ravel()[fixed])),
        counterfactual_proposal_identical=bool(np.array_equal(pr,cr) and np.array_equal(pd,cd)),
        scientific_acceptance=False,morphology_repair_proved=False,real_terrain_attempt=False,
        limitation='A necessary/sufficient single-cap threshold for this fixed forest only, not a uniform minimax optimum, new selected terrain or morphology success.'))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
