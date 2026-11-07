"""Wire saved-step profile reconciliation into the existing fine-review stage.
REUSE CHECK: F93 owns accepted-field/profile provenance and physical review;
integrity11 owns the qualified connection correction; completion10 owns actual
six-reference admission. No new engine, launcher or implicit erosion retry.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v93.py').read_text(encoding='utf-8')
fn=r'''def reconcile_physical_fine_review(profile,cfg,out):
    """Reconcile an author-reviewed saved step without advancing process time.

    ALL terrain families require 6-12 qualified fine GIS/imagery examples before
    and after shaping; the same production comparison contract remains active.
    Drainage success is never automatic visual/final acceptance or a licence to
    alter authored features. Pure physical output and separate cut accounting
    are preserved. Independent actual-bed/profile readback follows this stage.
    """
    import os,time
    from pathlib import Path
    import l3_drainage_integrity_v11 as integrity
    import cearoi_s12_sheet_geom_v3 as geometry
    import cearoi_provenance_v1 as provenance
    import s13_complete_v10 as completion
    if cfg.get('approved') is not True or cfg.get('steps')!=0 or cfg.get('fine_spacing_m')!=25:
        raise ValueError('Only approved saved-field reconciliation; no erosion step')
    if out!=Path(cfg['output']) or out.exists():raise ValueError('Fresh output required')
    for group in ('inputs','code'):
        for name,digest in cfg[group].items():
            if provenance.sha256(Path(name))!=digest:raise ValueError('Changed frozen '+name)
    for key in ('surface','reference_surface','floor_support','review_record'):
        if cfg[key] not in cfg['inputs']:raise ValueError('Unbound input '+key)
    for path in (__file__,integrity.__file__,geometry.__file__,completion.__file__):
        if str(Path(path).resolve()) not in cfg['code']:raise ValueError('Unbound code '+str(path))
    review=json.loads(Path(cfg['review_record']).read_text(encoding='utf-8-sig'))
    for key,pathkey in (('surface_review_key','surface'),('reference_review_key','reference_surface')):
        item=review[cfg[key]]
        if not item['status'].startswith('AUTHOR_ACCEPTED') or item['surface_sha256']!=cfg['inputs'][cfg[pathkey]]:
            raise ValueError('Exact input field lacks recorded author detail acceptance')
    command=[Path(__file__).name,'--fine-review',str(profile),'--out',str(out)]
    completion.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=provenance.PROJECT)
    with np.load(cfg['surface']) as d:z=d['height_m'];required=d[cfg['required_member']];held=d[cfg['protected_member']]
    with np.load(cfg['reference_surface']) as d:reference=d['height_m']
    with np.load(cfg['floor_support']) as d:floor=d[cfg['floor_member']]
    if z.size>cfg['cell_cap']:raise ValueError('Frame cell cap')
    if cfg.get('destination_field'):
        path=cfg['destination_field']
        if path not in cfg['inputs']:raise ValueError('Unbound prescribed destinations')
        with np.load(path) as d:destinations=d[cfg['destination_member']]
    else:
        destinations=np.full(z.shape,np.ravel_multi_index(tuple(cfg['terminal_yx']),z.shape),np.int32)
    h,w=z.shape;metric=geometry.sheet_geom(cfg['slug'],frame=cfg['frame']).geom_grid(np.arange(h),np.arange(w))
    out.mkdir();start=time.perf_counter()
    def record(name,value):
        with (out/name).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
    record('STARTED.json',dict(status='SAVED_STEP_RECONCILIATION_STARTED',inputs=cfg['inputs'],code=cfg['code'],profile_sha256=provenance.sha256(profile),physical_steps=0))
    try:
        result,report=integrity.repair_required_profiles(reference,z,required,destinations,held,floor,metric,cfg['reference_ids'],max_rounds=cfg['connection_round_limit'])
        target=out/'diagnostic_surface.npz'
        with target.open('xb') as f:np.savez_compressed(f,height_m=result,analysis=required,protected=held);f.flush();os.fsync(f.fileno())
        report.update(payload_sha256=provenance.sha256(target),source_sha256=cfg['inputs'][cfg['surface']],reference_sha256=cfg['inputs'][cfg['reference_surface']],seconds=time.perf_counter()-start,physical_steps=0,final_terrain_accepted=False)
        record('report.json',report)
        if not report['required_connections_pass']:raise ValueError('Unresolved connections; saved diagnostic is not terrain acceptance')
    except BaseException as e:
        record('FAILURE.json',dict(error=repr(e),seconds=time.perf_counter()-start));raise


'''
pos=old.index('def fine_review_main(');new=old[:pos]+fn+old[pos:]
line="    if cfg.get('scope')=='approved-25m-holistic-physical-first-step':return physical_fine_review(profile,cfg,out)"
assert new.count(line)==1
new=new.replace(line,line+"\n    if cfg.get('scope')=='approved-25m-physical-drainage-repair':return reconcile_physical_fine_review(profile,cfg,out)")
target=p/'l3_plains_stage_v94.py';assert not target.exists();target.write_text(new,encoding='utf-8')
functions=lambda s:{n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
a,b=functions(old),functions(new);assert all(b[k]==v for k,v in a.items() if k!='fine_review_main')
print(target)
