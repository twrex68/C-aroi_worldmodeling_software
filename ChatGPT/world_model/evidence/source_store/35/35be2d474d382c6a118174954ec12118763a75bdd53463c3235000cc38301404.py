"""Original lone-cluster fields, with complete group and summit context."""
import ast
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import build_carrand_families_v1 as families
import build_carrand_lone_context_v1 as context
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_lone_fields_v1.json'


def equations(path):
    tree=ast.parse(path.read_text(encoding='utf-8'));main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    # Keep the original final source assignments. Only the global arrays and
    # source normalizations are supplied through previously verified products.
    branch=next(n for n in main.body if isinstance(n,ast.If) and isinstance(n.test,ast.BoolOp) and any(isinstance(t,ast.Attribute) and t.attr=='lone_uplands' for t in n.test.values))
    inside=next(n for n in branch.body if isinstance(n,ast.If) and isinstance(n.test,ast.Name) and n.test.id=='nc')
    def assigned(n,name):return isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)
    first=next(i for i,n in enumerate(inside.body) if assigned(n,'wq'))
    last=next(i for i,n in enumerate(inside.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='upl_rep' for t in n.targets))
    nodes=[]
    for n in inside.body[first:last]:
        if assigned(n,'memn') or (isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Tuple)) or isinstance(n,ast.Delete):continue
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.targets[0].value,ast.Name) and n.targets[0].value.id=='family':continue
        nodes.append(n)
    return compile(ast.Module(nodes,[]),str(path)+'[lone-cluster-source]','exec')


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(p) for k,p in paths.items() if k!='source'};code=equations(paths['source']);records=[];checks=[]
    if not all(c['passed'] for k in ('fields','membership','lone_context','noise','starts') for c in docs[k]['checks']):raise ValueError('Unverified source prerequisite')
    for win in docs['fields']['windows']:
        name=win['id'];before=families.payload(win);raw=families.payload(next(r for r in docs['context']['windows'] if r['id']==name));m=families.payload(next(r for r in docs['membership']['windows'] if r['id']==name));lc=context.eligible(raw,before,m)
        out={k.replace('_before_lone_clusters','_before_islands_regions'):v.copy() for k,v in before.items()}
        if lc.any():
            c=families.payload(next(r for r in docs['lone_context']['windows'] if r['id']==name));n=families.payload(next(r for r in docs['noise']['windows'] if r['id']==name));seed=families.payload(next(r for r in docs['starts']['windows'] if r['id']==name))['seed_noise']
            if not np.array_equal(lc,c['eligible_lone_cluster']):raise ValueError('Lone eligibility changed')
            def smoothstep(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
            scope=dict(np=np,lc=lc,mem=m['membership'],memn=m['membership']/max(docs['membership']['eligible_membership_global_max'],1e-6),
                labc=m['candidate_component'],envs=c['lone_summit_envelope_m'],z_rec=raw['reference'],noise5=5.*seed,
                LC_THR=.06,LC_THR_HI=.20,LC_ACC=12.,LC_MEAN_FRAC=.25,LC_PEAK_FRAC=.45,a=SimpleNamespace(lc_k=3.),smoothstep=smoothstep,unit_noise=lambda km,key:n['lonecluster'])
            mapping={'u':'u','k':'k','acc':'acc_crit_km2','dm':'d_mult','zs':'z_start','ceiling':'ceiling','upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak'}
            scope.update({k:out[v+'_before_islands_regions'] for k,v in mapping.items()});exec(code,scope)
            out['family_before_islands_regions'][lc]=c['nearest_lone_family'][lc]
        checks.append(dict(check=name+'_outside_lone_cluster_exact',passed=all(np.array_equal(v[~lc],out[k.replace('_before_lone_clusters','_before_islands_regions')][~lc]) for k,v in before.items() if k!='native_bbox')))
        dest=report.with_name(name+'_before_islands_regions.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**out)
        records.append(dict(id=name,bbox=win['bbox'],lone_cluster_cells=int(lc.sum()),
            mean_target_min_max_m=[float(out['upl_mean_before_islands_regions'][lc].min()),float(out['upl_mean_before_islands_regions'][lc].max())] if lc.any() else None,
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_BEFORE_ISLANDS_REGIONS_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,
        fjord_pass_complete_for_windows=True,lone_cluster_pass_complete_for_windows=True,
        island_region_passes_complete=False,fresh_stage_c_complete=False,runnable_uplift_field=False,terrain_adopted=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,fields=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),Path(context.__file__))))
