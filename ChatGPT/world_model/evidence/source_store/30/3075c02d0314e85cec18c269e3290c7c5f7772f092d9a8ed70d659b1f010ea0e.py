"""Apply the actual C29 lone-upland source assignments after fresh fjord fields."""
import ast
import io
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import build_carrand_lone_fields_v1 as original

PROFILE=PKG/'profiles/carrand_contact_lone_fields_v1.json'


def constants(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    names={'LC_THR','LC_THR_HI','LC_ACC','LC_MEAN_FRAC','LC_PEAK_FRAC'}
    nodes=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for
        target in n.targets for t in ast.walk(target))]
    scope={};exec(compile(ast.Module(nodes,[]),str(path)+'[lone-constants]','exec'),scope)
    assert names.issubset(scope)
    return {k:scope[k] for k in names}


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','membership','lone_context','stamp_textures','upland_textures')}
    assert all(d['passed'] for d in docs.values())
    args=read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args'];lc_k=float(args[args.index('--lc-k')+1])
    code=original.equations(paths['source']);values=constants(paths['source']);checks={};outputs=[];rows=[]
    for win in docs['fields']['domains']:
        name=win['id'];before=arrays(win['payload']);raw=arrays(next(r for r in docs['support']['domains'] if r['id']==name)['payload'])
        m=arrays(next(r for r in docs['membership']['domains'] if r['id']==name)['payload']);out={k:v.copy() for k,v in before.items()}
        lc=m['accepted_cluster']&(raw['lake_id']==0)&~before['source_protect']&np.isin(raw['cls'],(6,8,9,12))&(before['upl_type']==0)
        checks[name+'_eligibility_matches_native_membership']=np.array_equal(lc,m['eligible_lone_upland'])
        if lc.any():
            c=arrays(next(r for r in docs['lone_context']['domains'] if r['id']==name)['payload'])
            tex=arrays(next(r for r in docs['upland_textures']['domains'] if r['id']==name)['payload'])
            seed=arrays(next(r for r in docs['stamp_textures']['domains'] if r['id']==name)['payload'])['seed']
            checks[name+'_exact_lone_context_eligibility']=np.array_equal(lc,c['eligible_lone_cluster'])
            def smoothstep(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
            def unit_noise(km,key):
                assert km==18. and key=='lonecluster'
                return tex[key]
            scope=dict(np=np,lc=lc,mem=m['membership'],memn=m['membership']/max(docs['membership']['eligible_membership_global_max'],1e-6),
                labc=m['candidate_component'],envs=c['lone_summit_envelope_m'],z_rec=raw['reference'],noise5=5.*seed,
                a=SimpleNamespace(lc_k=lc_k),smoothstep=smoothstep,unit_noise=unit_noise,**values)
            mapping={'u':'u','k':'k','acc':'acc_crit_km2','dm':'d_mult','zs':'z_start','ceiling':'ceiling','upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak'}
            scope.update({k:out[v] for k,v in mapping.items()});exec(code,scope)
            out['family'][lc]=c['nearest_lone_family'][lc]
        checks[name+'_outside_lone_uplands_exact']=all(np.array_equal(v[~lc],out[k][~lc]) for k,v in before.items() if k!='native_bbox')
        checks[name+'_protected_cells_exact']=all(np.array_equal(v[before['source_protect']],out[k][before['source_protect']]) for k,v in before.items() if k!='native_bbox')
        checks[name+'_lone_targets_exact']=np.array_equal(out['lone_target'],before['lone_target'])
        checks[name+'_active_target_order']=bool(np.all(out['upl_peak'][lc]>=out['upl_mean'][lc]))
        outputs.append(out);rows.append(dict(id=name,bbox=win['bbox'],lone_upland_cells=int(lc.sum()),
            mean_target_m=[float(out['upl_mean'][lc].min()),float(out['upl_mean'][lc].max())] if lc.any() else None,
            peak_target_m=[float(out['upl_peak'][lc].min()),float(out['upl_peak'][lc].max())] if lc.any() else None))
    assert all(checks.values()),checks
    encoded=[]
    for out in outputs:
        buf=io.BytesIO();np.savez_compressed(buf,**out);encoded.append(buf.getvalue())
    assert sum(map(len,encoded))<7*1024*1024,'Lone source output exceeds bounded allowance'
    for row,data in zip(rows,encoded):
        dest=report.parent/(row['id']+'_before_islands_fields_v1.npz')
        with dest.open('xb') as f:f.write(data)
        row['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    out=report.parent/'CARRAND_CONTACT_BEFORE_ISLAND_FIELDS_v1.json'
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],domains=rows,current_source_complete=False,
        scope='Actual C29 source through full-component stamps, seeded fabric, fjord and lone-upland equations. Island/pass rules, final blending/base-rise, lake identity migration and current datum carry remain; no terrain-driver or summit-clearance claim.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(original.families.districts.__file__))
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
