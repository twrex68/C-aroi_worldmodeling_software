"""v127: the typed receiving-join profile slice as the one supported CLI route.
REUSE CHECK: generalizes the proven r5 scratch assembly
(_scratch/receiving_join_fit_20261108_r5.py) into the producer line through
the UNCHANGED v126 join_earth_gradients equations; audit task 2 (TA-016).
Case choices move to an identity-checked JSON profile; outputs publish
atomically with saved readback; every other route keeps the Earth-reference
hold, whose stale 250 m wording is corrected to the retained 25 m standard.
Null path: no function other than main changes; the kernel is bit-identical.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v126.py').read_text(encoding='utf-8')
HOLD_OLD="def main():\n    raise RuntimeError('EARTH REFERENCE HOLD: qualified subclass banks, source-conditioned 250 m shaping and production lifecycle remain pending')\n"
assert old.count(HOLD_OLD)==1
NEW_CODE='''RECEIVING_JOIN_PROFILE_SCHEMA='receiving-join-slice-profile-v1'


def _rjp_require(mapping,required,optional=(),where='profile'):
    if not isinstance(mapping,dict):raise ValueError('%s must be an object'%where)
    unknown=set(mapping)-set(required)-set(optional)
    if unknown:raise ValueError('%s has unknown keys: %s'%(where,sorted(unknown)))
    missing=[k for k in required if k not in mapping]
    if missing:raise ValueError('%s missing keys: %s'%(where,missing))


def _rjp_file(root,spec,where):
    import hashlib
    _rjp_require(spec,('path','sha256'),(),where)
    q=(Path(root)/spec['path'])
    if not q.is_file():raise ValueError('%s input missing: %s'%(where,spec['path']))
    with q.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    if digest!=spec['sha256']:raise ValueError('%s identity differs from the profile: %s'%(where,spec['path']))
    return q


def run_receiving_join_profile(profile_path,root,out_dir,work_dir=None,resume=False):
    """Typed, identity-checked receiving-join slice through the existing
    qualified join equations (the attempt-7 r5 assembly as a supported route).

    Authored and case choices live in the JSON profile; this route neither
    admits a bank nor accepts terrain, drainage or morphology, and the
    general Earth-reference hold stays on every other producer route. Stale,
    missing or unknown inputs refuse loudly; outputs publish atomically
    (temp, fsync, rename; READBACK.json last) and are verified by reopening
    the saved payload. A second instance on a non-empty output refuses
    unless resume is explicit, which also releases a stale lock.
    """
    import hashlib
    root=Path(root);out=Path(out_dir);work=Path(work_dir) if work_dir else out/'_work'
    prof=json.loads(Path(profile_path).read_text(encoding='utf-8-sig'))
    _rjp_require(prof,('schema','world','inputs','window_yxyx','anchor_yx','anchor_height_m','fit'),('expected','notes'))
    if prof['schema']!=RECEIVING_JOIN_PROFILE_SCHEMA:raise ValueError('Unknown profile schema: %r'%(prof.get('schema'),))
    _rjp_require(prof['inputs'],('guidance','constraints'),('soft_profile',),'inputs')
    fit=dict(prof['fit'])
    _rjp_require(fit,('profile_weight','constraint_tol_m','quadratic_solver','constraint_generation','solver_time_limit_s'),(),'fit')
    if fit['quadratic_solver']!='clarabel' or fit['constraint_generation'] is not True:
        raise ValueError('The supported slice is the qualified generated-Clarabel route')
    window=[int(v) for v in prof['window_yxyx']];anchor=tuple(int(v) for v in prof['anchor_yx'])
    anchor_height=float(prof['anchor_height_m'])
    done=out/'READBACK.json';lock=out/'.receiving_join_lock'
    if out.exists() and any(out.iterdir()):
        if done.is_file():
            raise SystemExit('REFUSED: output already complete: %s'%done)
        if not resume:
            raise SystemExit('REFUSED: output directory not empty; pass resume to take over a partial run (releases a stale lock)')
        if lock.is_file():lock.unlink()
        for tmp in out.glob('*.tmp'):tmp.unlink()
    out.mkdir(parents=True,exist_ok=True);work.mkdir(parents=True,exist_ok=True)
    if lock.exists():raise SystemExit('REFUSED: another instance owns this output: %s'%lock)
    lock.write_text(json.dumps(dict(pid=os.getpid(),profile=str(profile_path))),encoding='utf-8')
    try:
        gp=_rjp_file(root,prof['inputs']['guidance'],'guidance')
        cp=_rjp_file(root,prof['inputs']['constraints'],'constraints')
        with np.load(gp) as f:
            need={'valid','authored_fixed','baseline_m','seed','east_difference_m','south_difference_m','owner'}
            if not need<=set(f.files):raise ValueError('guidance payload missing %s'%sorted(need-set(f.files)))
            valid=f['valid'];fixedg=f['authored_fixed'];base=f['baseline_m'].astype(float)
            seed=f['seed'];gx=f['east_difference_m'];gy=f['south_difference_m'];ownr=f['owner']
        if valid.dtype.kind!='b' or fixedg.dtype.kind!='b':raise ValueError('guidance mask types')
        if valid.shape!=(window[1]-window[0],window[3]-window[2]):raise ValueError('guidance registration differs from the profile window')
        if not (0<=anchor[0]<valid.shape[0] and 0<=anchor[1]<valid.shape[1]) or not valid[anchor]:raise ValueError('anchor outside valid support')
        if int(fixedg.sum())!=1 or not fixedg[anchor]:raise ValueError('exactly the declared authored anchor must be fixed')
        base[valid]=seed[valid];base[anchor]=anchor_height;held=fixedg|~valid
        with np.load(cp) as f:
            needc={'edges','minimum_drop_m','witness_m','selected'}
            if not needc<=set(f.files):raise ValueError('constraint payload missing %s'%sorted(needc-set(f.files)))
            edges=f['edges'];drops=f['minimum_drop_m'];witness=f['witness_m']
        if edges.ndim!=2 or edges.shape[1]!=2 or len(drops)!=len(edges):raise ValueError('constraint registration')
        PG=None;PW=None;soft_meta=None
        if 'soft_profile' in prof['inputs']:
            sp=dict(prof['inputs']['soft_profile'])
            _rjp_require(sp,('path','sha256','course_path','course_sha256'),(),'soft_profile')
            pp=_rjp_file(root,dict(path=sp['path'],sha256=sp['sha256']),'soft_profile')
            cc=_rjp_file(root,dict(path=sp['course_path'],sha256=sp['course_sha256']),'soft_profile course')
            with np.load(pp) as f:soft=f['receiving_soft_m'];pwin=f['window_yxyx']
            if [int(v) for v in pwin]!=window:raise ValueError('soft-profile window differs from the profile')
            with np.load(cc) as f:course_yx=np.rint(f['target_local_yx']).astype(int)
            if len(course_yx)!=len(soft):raise ValueError('soft-profile course registration')
            if not valid[course_yx[:,0],course_yx[:,1]].all():raise ValueError('course outside valid support')
            wgt=float(fit['profile_weight'])
            if not (np.isfinite(wgt) and wgt>=0):raise ValueError('profile weight must be finite and nonnegative')
            PG=np.zeros_like(base);PW=np.zeros_like(base)
            PG[course_yx[:,0],course_yx[:,1]]=soft;PW[course_yx[:,0],course_yx[:,1]]=wgt
            soft_meta=dict(cells=int((PW>0).sum()),weight=wgt)
        tol=fit['constraint_tol_m']
        if tol=='derived_quarter_min_drop':tol=min(1e-7,float(drops[drops>0].min())/4 if (drops>0).any() else 1e-7)
        tol=float(tol)
        if not (np.isfinite(tol) and tol>0):raise ValueError('constraint tolerance')
        counter=[0]
        def checkpoint(state):
            counter[0]+=1
            arrays={k:v for k,v in state.items() if isinstance(v,np.ndarray)}
            tmp=work/('constraint_state_%03d.npz.tmp'%counter[0])
            with tmp.open('wb') as f:np.savez(f,**arrays);f.flush();os.fsync(f.fileno())
            os.replace(tmp,work/('constraint_state_%03d.npz'%counter[0]))
        started=time.perf_counter()
        z,report=join_earth_gradients(base,valid,held,gx,gy,np.ones_like(gx),np.ones_like(gy),
            drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,
            constraint_tol_m=tol,constraint_quadratic_solver='clarabel',constraint_generation=True,
            constraint_checkpoint=checkpoint,constraint_solver_time_limit_s=float(fit['solver_time_limit_s']),
            profile_guide_m=PG,profile_weight=PW)
        seconds=time.perf_counter()-started
        if not np.array_equal(z[held],base[held]) or z[anchor]!=anchor_height:raise RuntimeError('held heights not preserved by the fit')
        flat=z.ravel()
        if not np.all(flat[edges[:,0]]>flat[edges[:,1]]):raise RuntimeError('course constraint violated in the fitted result')
        def publish(name,writer):
            tmp=out/(name+'.tmp')
            with tmp.open('wb') as f:writer(f);f.flush();os.fsync(f.fileno())
            os.replace(tmp,out/name)
            with (out/name).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
        def pubjson(name,objd):
            return publish(name,lambda f:f.write((json.dumps(objd,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\\n').encode('utf-8')))
        payload=dict(height_m=z,valid=valid,authored_fixed=fixedg,source_owner=ownr)
        fitted_sha=publish('fitted.npz',lambda f:np.savez_compressed(f,**payload))
        with np.load(out/'fitted.npz') as f:saved={k:f[k] for k in f.files}
        if set(saved)!=set(payload) or not all(np.array_equal(saved[k],v,equal_nan=True) for k,v in payload.items()):
            raise RuntimeError('saved payload readback differs from the computed result')
        sflat=saved['height_m'].ravel()
        if not np.all(sflat[edges[:,0]]>sflat[edges[:,1]]):raise RuntimeError('saved payload violates a course constraint')
        expected=(prof.get('expected') or {}).get('fitted_sha256')
        regression=None if expected is None else bool(fitted_sha==expected)
        pubjson('INPUTS.json',dict(schema=RECEIVING_JOIN_PROFILE_SCHEMA,profile=str(profile_path),producer=Path(__file__).name,window_yxyx=window,anchor_yx=list(anchor),anchor_height_m=anchor_height,valid_cells=int(valid.sum()),constraint_edges=int(len(edges)),constraint_tol_m=tol,soft_profile=soft_meta,resolved_inputs=prof['inputs']))
        pubjson('FIT.json',dict(report,fit_seconds=seconds,payload_sha256=fitted_sha))
        readback=dict(status='RECEIVING_JOIN_SLICE_SAVED_NOT_ACCEPTANCE',payload_sha256=fitted_sha,fit_seconds=seconds,valid_cells=int(valid.sum()),constraint_edges=int(len(edges)),anchor_height_preserved=True,expected_fitted_sha256=expected,regression_match=regression,
            limitations=['Saved-slice evidence through the typed profile route; no bank admission, drainage, morphology or terrain acceptance.','The general Earth-reference hold stays on every other producer route.'])
        pubjson('READBACK.json',readback)
        if regression is False:
            raise SystemExit('REGRESSION: fitted identity %s differs from the profile expectation %s'%(fitted_sha,expected))
        return readback
    finally:
        if lock.exists():lock.unlink()


def run_receiving_join_profile_cli(argv=None):
    ap=argparse.ArgumentParser(description='Typed identity-checked receiving-join slice; every other route stays held.')
    ap.add_argument('--receiving-join-profile',required=True)
    ap.add_argument('--root',required=True,help='root that profile input paths resolve against')
    ap.add_argument('--out',required=True)
    ap.add_argument('--work',default=None)
    ap.add_argument('--resume',action='store_true')
    a=ap.parse_args(argv)
    r=run_receiving_join_profile(a.receiving_join_profile,a.root,a.out,a.work,a.resume)
    print(json.dumps(dict(status=r['status'],payload_sha256=r['payload_sha256'],fit_seconds=r['fit_seconds'],regression_match=r['regression_match'])))
    return r


def main():
    import sys
    if any(a=='--receiving-join-profile' or a.startswith('--receiving-join-profile=') for a in sys.argv[1:]):
        return run_receiving_join_profile_cli()
    raise RuntimeError('EARTH REFERENCE HOLD: qualified subclass banks, source-conditioned retained-25 m shaping and the production lifecycle remain pending; the typed identity-checked receiving-join slice (--receiving-join-profile) is the one supported route')
'''
text=old.replace(HOLD_OLD,NEW_CODE,1)
ast.parse(text)
fn=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
aa,bb=fn(old),fn(text)
assert all(v==bb[k] for k,v in aa.items() if k!='main'),'an existing function changed'
assert set(bb)-set(aa)=={'_rjp_require','_rjp_file','run_receiving_join_profile','run_receiving_join_profile_cli'}
assert bb['main']!=aa['main']
dest=p/'l3_plains_stage_v127.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
