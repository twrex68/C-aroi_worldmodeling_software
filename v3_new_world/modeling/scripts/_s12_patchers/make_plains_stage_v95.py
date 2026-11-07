"""Production-only receiving admission, preserving legacy fine-review paths.
REUSE CHECK: F94 frozen input/review bindings, integrity12 numerical coverage,
completion10 GIS admission. No replacement producer, solver, or runner.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v94.py').read_text(encoding='utf-8')
fn=r'''def admit_production_receiving(cfg, reference, surface, required, destinations, metric):
    """Bind actual reviewed reference-profile/bank coverage before production.

    ALL terrain families require 6-12 varied qualified GIS/imagery references;
    coverage is separate from morphology and final no-copy/source comparisons.
    An accepted pilot file does not approve every receiving pixel in that file.
    """
    from pathlib import Path
    import cearoi_provenance_v1 as provenance
    import l3_drainage_integrity_v12 as integrity
    keys=('receiving_qualification','receiving_coverage')
    for key in keys:
        path=cfg.get(key)
        if not path or path not in cfg['inputs'] or provenance.sha256(Path(path))!=cfg['inputs'][path]:
            raise ValueError('Missing or changed receiving evidence: '+key)
    if str(Path(integrity.__file__).resolve()) not in cfg['code']:
        raise ValueError('Unbound receiving admission code')
    evidence=json.loads(Path(cfg['receiving_qualification']).read_text(encoding='utf-8-sig'))
    review=json.loads(Path(cfg['review_record']).read_text(encoding='utf-8-sig'))[cfg['receiving_review_key']]
    bindings=dict(reference_sha256=cfg['inputs'][cfg['reference_surface']],
                  coverage_sha256=cfg['inputs'][cfg['receiving_coverage']])
    if not review['status'].startswith('AUTHOR_ACCEPTED') or any(review.get(k)!=v or evidence.get(k)!=v for k,v in bindings.items()):
        raise ValueError('Exact receiving profile/bank coverage lacks bound author review')
    if evidence.get('terrain_subclass')!=cfg['terrain_subclass'] or set(evidence.get('reference_ids',[]))!=set(cfg['reference_ids']):
        raise ValueError('Receiving evidence does not cover the actual subclass/reference bank')
    with np.load(cfg['receiving_coverage']) as d:
        report,_=integrity.receiving_reference_coverage(reference,surface,required,destinations,
            d['profile_coverage'],d['bank_coverage'],d['rejected_profile'],metric)
    if not report['passed']:raise ValueError('Production receiving admission refused: '+json.dumps(report))
    return report


'''
pos=old.index('def reconcile_physical_fine_review(');new=old[:pos]+fn+old[pos:]
needle="    h,w=z.shape;metric=geometry.sheet_geom(cfg['slug'],frame=cfg['frame']).geom_grid(np.arange(h),np.arange(w))\n    out.mkdir();start=time.perf_counter()"
replace="    h,w=z.shape;metric=geometry.sheet_geom(cfg['slug'],frame=cfg['frame']).geom_grid(np.arange(h),np.arange(w))\n    if cfg.get('scope')=='approved-25m-production-profile-repair':\n        admit_production_receiving(cfg,reference,z,required,destinations,metric)\n    out.mkdir();start=time.perf_counter()"
assert new.count(needle)==1;new=new.replace(needle,replace)
line="    if cfg.get('scope')=='approved-25m-physical-drainage-repair':return reconcile_physical_fine_review(profile,cfg,out)";assert new.count(line)==1
new=new.replace(line,line+"\n    if cfg.get('scope')=='approved-25m-production-profile-repair':return reconcile_physical_fine_review(profile,cfg,out)")
target=p/'l3_plains_stage_v95.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
