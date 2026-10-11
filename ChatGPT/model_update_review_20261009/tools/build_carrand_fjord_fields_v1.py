"""Evaluate original fjord assignments with complete external source context."""
import ast
from pathlib import Path
import numpy as np
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE=PKG/'profiles/carrand_fjord_fields_v1.json'


def equations(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    branch=next(n for n in main.body if isinstance(n,ast.If) and isinstance(n.test,ast.Attribute) and n.test.attr=='fjord_regions')
    def assign(n,name):return isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)
    first=next(i for i,n in enumerate(branch.body) if assign(n,'fj'))
    last=next(i for i,n in enumerate(branch.body) if assign(n,'raised'))
    # The original whole-sheet stamp density is supplied from its exact streamed
    # Gaussian and global maximum. Only those two allocations are replaced.
    nodes=[n for n in branch.body[first:last] if not assign(n,'st_')]
    return compile(ast.Module(nodes,[]),str(path)+'[fjord-assignments]','exec')


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(p) for k,p in paths.items() if k!='source'}
    for k in ('fields','support','geometry','noise','starts'):
        if not all(c['passed'] for c in docs[k]['checks']):raise ValueError('Unverified prerequisite '+k)
    api=families.source_api(paths['source']);code=equations(paths['source']);records=[];checks=[]
    for win in docs['fields']['windows']:
        before=families.payload(win);raw=families.payload(next(r for r in docs['context']['windows'] if r['id']==win['id']))
        support=families.payload(next(r for r in docs['support']['windows'] if r['id']==win['id']))
        out={k.replace('_before_uplands','_before_lone_clusters'):v.copy() for k,v in before.items()};shape=raw['cls'].shape
        for k,dtype in [('upl_type',np.uint8),('upl_group',np.int32),('upl_mean',np.float32),('upl_peak',np.float32)]:out[k+'_before_lone_clusters']=np.zeros(shape,dtype)
        out['lone_target_before_lone_clusters']=np.where(raw['cls']==5,before['ceiling_before_uplands'],0.).astype(np.float32)
        fj=support['eligible_fjord'];source_names={'u':'u','k':'k','acc':'acc_crit_km2','dm':'d_mult','family':'family','zs':'z_start','ceiling':'ceiling','upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak'}
        if fj.any():
            geometry=families.payload(next(r for r in docs['geometry']['windows'] if r['id']==win['id']))
            noise=families.payload(next(r for r in docs['noise']['windows'] if r['id']==win['id']))
            starts=families.payload(next(r for r in docs['starts']['windows'] if r['id']==win['id']))
            def unit_noise(km,key):
                if (km,key) not in [(25.,'fjord'),(20.,'fjord_k')]:raise ValueError('Unknown fjord noise')
                return noise[key]
            scope=dict(np=np,reg9=geometry['region'],tt9=geometry['t'],ww9=geometry['w'],cls=raw['cls'],
                free_=~before['source_protect'] & ~np.isin(raw['cls'],(0,1,2,4,5)) & (raw['lake_id']==0),
                FJ_MEAN=(2000.,1500.,700.),FJ_PEAK=(2500.,2000.,1000.),dwat=geometry['water_distance_km'],
                st_=geometry['stamp_density_normalized'],unit_noise=unit_noise,CARVE=api['CARVE'],
                z_rec=raw['reference'],noise5=5.*starts['seed_noise'])
            scope.update({k:out[v+'_before_lone_clusters'] for k,v in source_names.items()})
            exec(code,scope)
            if not np.array_equal(scope['fj'],fj):raise ValueError('Fjord eligibility changed')
        checks.append(dict(check=win['id']+'_outside_fjord_exact',passed=all(np.array_equal(v[~fj],out[k.replace('_before_uplands','_before_lone_clusters')][~fj]) for k,v in before.items() if k!='native_bbox')))
        checks.append(dict(check=win['id']+'_lone_summits_preserved',passed=np.array_equal(out['lone_target_before_lone_clusters'][raw['cls']==5],before['ceiling_before_uplands'][raw['cls']==5])))
        dest=report.with_name(win['id']+'_before_lone_clusters.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**out)
        records.append(dict(id=win['id'],bbox=win['bbox'],fjord_cells=int(fj.sum()),
            mean_target_min_max_m=[float(out['upl_mean_before_lone_clusters'][fj].min()),float(out['upl_mean_before_lone_clusters'][fj].max())] if fj.any() else None,
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_BEFORE_LONE_CLUSTERS_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,fjord_branch_complete_for_windows=True,
        lone_cluster_pass_complete=False,fresh_stage_c_complete=False,runnable_uplift_field=False,terrain_adopted=False,
        scope='Fresh source through Osul fjord uplift; four other windows and complete selected lone summits stay unchanged. Targets are before accepted individual datum carry and final fits.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,fields=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
