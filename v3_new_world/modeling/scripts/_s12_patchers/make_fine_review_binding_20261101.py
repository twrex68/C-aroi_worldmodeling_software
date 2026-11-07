"""Bind the existing F solver to the same chain/tracker for fine review.
REUSE CHECK: F53 owns sources/gradient QP, chain48 owns reference admission,
tracker4 owns provenance; completion10 owns real before/after contracts.
No second terrain pipeline, new physical equation, or unconditional release.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1]
def publish(name,body):
 ast.parse(body);dest=p/name
 if dest.exists():assert dest.read_text(encoding='utf-8')==body
 else:dest.write_text(body,encoding='utf-8')
 print(name,hashlib.sha256(dest.read_bytes()).hexdigest())
old=(p/'l3_plains_stage_v53.py').read_text(encoding='utf-8')
dispatch='if __name__ == "__main__":\n    main()';assert old.count(dispatch)==1
body=old.replace(dispatch,'# CLI dispatch follows all optional fine-review definitions.')+r'''


def fine_review_main():
    """Approved 75-m review candidate; no downstream or final release.

    ALL terrain families require 6-12 qualified fine GIS/imagery examples,
    measured seed consumption, preserved authored geography, and final matched
    fidelity/repetition comparisons. A solver certificate is not acceptance.
    """
    import os,sys,time
    from pathlib import Path
    import s13_complete_v10 as completion
    import cearoi_s12_sheet_geom_v3 as geometry
    import cearoi_metric_v1 as metric
    import cearoi_provenance_v1 as provenance
    ap=argparse.ArgumentParser();ap.add_argument('--fine-review',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    profile=Path(a.fine_review).resolve();cfg=json.loads(profile.read_text(encoding='utf-8'));out=Path(a.out).resolve()
    if cfg.get('scope')!='approved-75m-rolling-plains-review' or cfg.get('approved') is not True or out!=Path(cfg['output']):raise ValueError('Fine review scope/output')
    if out.exists():raise ValueError('Preserve existing review generation')
    for group in ('inputs','code'):
        for path,digest in cfg[group].items():
            if provenance.sha256(Path(path))!=digest:raise ValueError('Changed frozen '+group+': '+path)
    command=[Path(__file__).name,'--fine-review',str(profile),'--out',str(out)]
    completion.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=provenance.PROJECT)
    out.mkdir();started=time.perf_counter()
    def save(name,value):
        with (out/name).open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    save('STARTED.json',dict(status='ACTUAL_CEAROI_CANDIDATE_STARTED',command=command,profile_sha256=provenance.sha256(profile),attempt=cfg['attempt'],inputs=cfg['inputs'],code=cfg['code']))
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
    with np.load(cfg['guard']) as d:free=d['allowed']
    with np.load(cfg['assembly']) as d:gx=d['east_difference_m'];gy=d['south_difference_m']
    with np.load(cfg['witness']) as d:witness=d['witness'];edges=d['edges'];drops=d['drops']
    q=json.loads(Path(cfg['qualification']).read_text(encoding='utf-8'));h,w=base.shape
    if base.size>10000000 or q['cardinal_step_km_min_max'][1]>.075*(1+1e-9):raise ValueError('Fine retained grid contract')
    geom=geometry.sheet_geom('lp',frame=q['frame']);lat,_=geom.latlon(np.arange(h,dtype=float),np.zeros(h))
    dy=1000*metric.KM_PER_DEG*q['frame']['dlat_deg'];dx=1000*metric.ew_km_per_deg(lat)*q['frame']['dlon_deg']
    wx=np.broadcast_to((dy/dx)[:,None],(h,w-1));wy=np.broadcast_to(((dx[:-1]+dx[1:])/(2*dy))[:,None],(h-1,w))
    history=[]
    def observe(event):
        info=event.get('info');print(json.dumps(info if info is not None else event),flush=True)
        if info is not None:history.append(info)
        # Failed numerical returns are durable; successful internal iterations
        # are solver history, not additional terrain generations.
        if event.get('phase')=='returned' and info and str(info.get('status','')).lower() not in ('solved','almostsolved'):
            target=out/('solver_return_%02d.npz'%len(history))
            with target.open('xb') as stream:np.savez_compressed(stream,correction=event['correction'],multipliers=event['multipliers']);stream.flush();os.fsync(stream.fileno())
    try:
        fitted,fit=join_earth_gradients(base,valid,~free,gx,gy,wx,wy,drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,
            constraint_tol_m=min(1e-7,float(drops.min())/4),constraint_quadratic_solver='clarabel',constraint_generation=True,
            constraint_solver_time_limit_s=cfg['solver_seconds'],constraint_observer=observe)
        target=out/'terrain_75m.npz'
        with target.open('xb') as stream:np.savez_compressed(stream,height_m=fitted,valid=valid,editable=free);stream.flush();os.fsync(stream.fileno())
        save('report.json',dict(status='PRODUCED_REQUIRES_INDEPENDENT_COMPARISON',payload_sha256=provenance.sha256(target),fit=fit,solver_history=history,seconds=time.perf_counter()-started,frame=q['frame'],source=cfg['source'],reference_contract=cfg['contract'],final_terrain_accepted=False))
    except BaseException as err:
        save('FAILURE.json',dict(status='PRESERVED_CANDIDATE_FAILURE',error=repr(err),solver_history=history,seconds=time.perf_counter()-started));raise


if __name__ == '__main__':
    import sys
    if '--fine-review' in sys.argv:fine_review_main()
    else:main()
'''
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items());publish('l3_plains_stage_v54.py',body)
old=(p/'c1_s12_medium_chain_v48.py').read_text(encoding='utf-8')
body=old.replace('if __name__ == "__main__" and "--compare-saved" not in sys.argv:', 'if __name__ == "__main__" and "--compare-saved" not in sys.argv and "--fine-review" not in sys.argv:')
pos=body.rfind('if __name__ == "__main__":');assert pos>0
addition=r'''

def _fine_plains_review():
    """Same tracked chain; fine review still requires actual Earth evidence."""
    ap=argparse.ArgumentParser();ap.add_argument('--fine-review',required=True);a=ap.parse_args()
    profile=Path(a.fine_review).resolve();cfg=json.loads(profile.read_text(encoding='utf-8'))
    if cfg.get('scope')!='approved-75m-rolling-plains-review' or cfg.get('approved') is not True:raise SystemExit('HOLD: fine scope')
    out=Path(cfg['output']).resolve()
    if out.exists() or not out.is_relative_to((HERE/RF).resolve()):raise SystemExit('HOLD: fresh tracked generation required')
    for group in ('inputs','code'):
        for path,digest in cfg[group].items():
            if PV.sha256(Path(path))!=digest:raise SystemExit('HOLD: changed '+path)
    command=['l3_plains_stage_v54.py','--fine-review',str(profile),'--out',str(out)]
    before=COMPLETE.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=PV.PROJECT)
    full=[sys.executable,'-B','c1_tracked_run_v4.py','--declared-output',str(out),'--retries','0','--authority',cfg['authority'],'--why','Approved retained 75m rolling-plains GIS-seeded pilot','--',*command]
    result=subprocess.run(full,cwd=HERE)
    if result.returncode:raise SystemExit('STOPPED: preserved fine candidate failure')
    if COMPLETE.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=PV.PROJECT)!=before:raise SystemExit('HOLD: changed pre-comparison')
    # Comparison output is prepared in the same existing inspector line; it
    # cannot assert visual acceptance before actual image inspection.
    result=subprocess.run([sys.executable,'-B',cfg['inspector'],'--fine-pilot-review',str(profile),'--phase','after','--out',cfg['after_review']],cwd=HERE)
    if result.returncode:raise SystemExit('STOPPED: fine independent comparison failed')
    print('Fine candidate and independent comparison saved; visual/final acceptance pending. No COMPLETE or downstream release.',flush=True)

'''
body=body[:pos]+addition+body[pos:]
body=body.replace('    elif "--downstream-review" in sys.argv: _downstream_review()','    elif "--fine-review" in sys.argv: _fine_plains_review()\n    elif "--downstream-review" in sys.argv: _downstream_review()')
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items());publish('c1_s12_medium_chain_v49.py',body)
