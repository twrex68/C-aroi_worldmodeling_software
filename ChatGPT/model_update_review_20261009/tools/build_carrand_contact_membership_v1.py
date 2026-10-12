"""Replay full-sheet lone-cluster membership for complete contact source domains."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import carrand_source_context_v1 as context
import carrand_lone_membership_v1 as membership

PROFILE = PKG/'profiles/carrand_contact_membership_v1.json'


def branch(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    return ast.dump(next(n for n in main.body if isinstance(n,ast.If) and
                        ast.unparse(n.test)=='a.lone_uplands and n_l'),include_attributes=False)


def worker(report):
    cfg=load_json(PROFILE); paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items(): assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']); old=read(cfg['inputs']['previous_membership'])
    geom=read(cfg['inputs']['provinces']); px=(geom['dy_km']+geom['dx_km'])/2
    checks={'current_source_lone_branch_identical':branch(paths['source'])==branch(paths['previous_source'])}
    assert checks['current_source_lone_branch_identical']
    source=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id'),
                            'protect':(paths['aux'],'protect'),'district':(paths['districts'],'lp')})
    stats, mem, labels, accepted=membership.scan(source,[r['bbox'] for r in support['domains']],px)
    checks['all_global_cluster_statistics_replayed']=all(old[k]==v for k,v in stats.items())
    records=[]
    for r,m,lab,ok in zip(support['domains'],mem,labels,accepted):
        raw=arrays(r['payload']); cls=raw['cls']; bits=raw['raw_protect']; lid=raw['lake_id']
        prot=((bits & np.uint8(0xbf))>0)|np.isin(cls,(0,1,2,3))|(lid>0)
        eligible=ok & ~prot & np.isin(cls,(6,8,9,12)) & (raw['fjord_district']==0)
        groups=[]
        for row in stats['components']:
            if not np.any(lab==row['label']): continue
            count=int(np.count_nonzero(lab==row['label']))
            groups.append(dict(row,retained_cells=count,complete=count==row['cells']))
        for gid in r['accepted_cluster_ids']:
            g=next(g for g in groups if g['label']==gid)
            checks[r['id']+'_complete_accepted_cluster_'+str(gid)]=g['complete'] and g['accepted']
        target_groups={}
        for cid in r['target_components']:
            ids=np.unique(lab[raw['lone_stamp_label']==cid]); ids=ids[ids>0]
            target_groups[str(cid)]=ids.tolist()
        records.append(dict(id=r['id'],bbox=r['bbox'],candidate_groups=groups,target_groups=target_groups,
                            accepted_cells=int(ok.sum()),eligible_lone_upland_cells=int(eligible.sum())))
    assert all(checks.values()),checks
    for r,m,lab,ok,out in zip(support['domains'],mem,labels,accepted,records):
        raw=arrays(r['payload']); cls=raw['cls']; bits=raw['raw_protect']; lid=raw['lake_id']
        prot=((bits & np.uint8(0xbf))>0)|np.isin(cls,(0,1,2,3))|(lid>0)
        eligible=ok & ~prot & np.isin(cls,(6,8,9,12)) & (raw['fjord_district']==0)
        dest=report.parent/(r['id']+'_lone_membership_v1.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f,membership=m,candidate_component=lab,accepted_cluster=ok,
                                eligible_lone_upland=eligible,native_bbox=np.asarray(r['bbox'],np.int32))
        out['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    out=report.parent/'CARRAND_CONTACT_MEMBERSHIP_v1.json'
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],domains=records,**stats,
        scope='Full-native membership replay with unchanged current-source equations, complete accepted cluster identity, and actual eligible source cells. No fresh upland elevation, driver terrain or clearance result yet.'))
    write_new_json(report,dict(passed=True,checks=checks,domains=[{k:r[k] for k in
        ('id','target_groups','accepted_cells','eligible_lone_upland_cells')} for r in records],
        control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
