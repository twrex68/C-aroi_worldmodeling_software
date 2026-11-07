"""Opt-in retained first physical step in the existing Stage F review path.
Reuse F92 preparation, E7 process equations and tracker/chain; defaults unchanged.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v92.py').read_text(encoding='utf-8')
newfn='''def physical_fine_review(profile,cfg,out):
    """Evolve an accepted Earth-seeded field once; retain actual float64 bed.
    ALL families require 6-12 qualified GIS/imagery examples before and after;
    source comparisons, morphology and novelty remain distinct acceptance gates.
    Reuse E7 incision/sediment/nonlinear diffusion, not a parallel engine.
    """
    import os,time
    from pathlib import Path
    import cearoi_erosion_v7 as engine
    import cearoi_s12_sheet_geom_v3 as geometry
    import cearoi_provenance_v1 as provenance
    import s13_complete_v10 as completion
    if cfg.get('approved') is not True or cfg['fine_spacing_m']!=25 or cfg['steps']!=1:raise ValueError('Only qualified first step admitted')
    if out!=Path(cfg['output']) or out.exists():raise ValueError('Fresh physical generation required')
    for group in ('inputs','code'):
        for name,digest in cfg[group].items():
            if provenance.sha256(Path(name))!=digest:raise ValueError('Changed frozen '+name)
    proof=json.loads(Path(cfg['process_context']).read_text(encoding='utf-8'))
    if not proof['qualification_pass'] or proof['surface_sha256']!=cfg['inputs'][cfg['surface']]:raise ValueError('Unqualified one-step context')
    command=[Path(__file__).name,'--fine-review',str(profile),'--out',str(out)]
    completion.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=provenance.PROJECT)
    with np.load(cfg['surface']) as d:z=d['height_m']
    with np.load(cfg['support']) as d:analysis=d[cfg['analysis_member']]
    h,w=z.shape
    if z.size>cfg['cell_cap'] or analysis.shape!=z.shape or not np.isfinite(z).all():raise ValueError('Physical frame')
    geom=geometry.sheet_geom(cfg['slug'],frame=cfg['frame']).geom_grid(np.arange(h),np.arange(w))
    protect=np.zeros(z.shape,bool);protect[[0,-1]]=True;protect[:,[0,-1]]=True
    outlets=np.zeros(z.shape,bool);outlets[tuple(cfg['anchor_yx'])]=True
    if (protect&analysis).any():raise ValueError('Pilot touches held numerical frame')
    out.mkdir();start=time.perf_counter();saved=[]
    def record(name,value):
        with (out/name).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
    record('STARTED.json',dict(status='PHYSICAL_CANDIDATE_STARTED',profile_sha256=provenance.sha256(profile),inputs=cfg['inputs'],code=cfg['code'],attempt=cfg['attempt'],command=command))
    def checkpoint(step,bed,rec):
        target=out/('step_%03d.npz'%step)
        with target.open('xb') as f:np.savez_compressed(f,height_m=bed,analysis=analysis,protected=protect);f.flush();os.fsync(f.fileno())
        saved.append(dict(step=step,path=str(target),sha256=provenance.sha256(target),dtype=str(bed.dtype)))
        record('step_%03d.json'%step,dict(checkpoint=saved[-1],record=rec,elapsed_seconds=time.perf_counter()-start))
        return True
    try:
        _,report=engine.erode(z,geom=geom,protect=protect,outlets=outlets,params=cfg['params'],routing='dinf',fill_mode='drain',track_mask=analysis,stop=checkpoint)
        if len(saved)!=1:raise ValueError('Missing retained physical step')
        record('report.json',dict(status='PHYSICAL_STEP_REQUIRES_INDEPENDENT_READBACK',engine=report,checkpoints=saved,frame=cfg['frame'],profile=str(profile),seconds=time.perf_counter()-start,final_terrain_accepted=False))
    except BaseException as e:
        record('FAILURE.json',dict(error=repr(e),saved_checkpoints=saved,seconds=time.perf_counter()-start));raise


'''
pos=old.index('def fine_review_main(');new=old[:pos]+newfn+old[pos:]
line="    profile=Path(a.fine_review).resolve();cfg=json.loads(profile.read_text(encoding='utf-8'));out=Path(a.out).resolve()"
assert new.count(line)==1
new=new.replace(line,line+"\n    if cfg.get('scope')=='approved-25m-holistic-physical-first-step':return physical_fine_review(profile,cfg,out)")
target=p/'l3_plains_stage_v93.py';assert not target.exists();target.write_text(new,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
assert all(b[k]==v for k,v in a.items() if k!='fine_review_main');print(target)
