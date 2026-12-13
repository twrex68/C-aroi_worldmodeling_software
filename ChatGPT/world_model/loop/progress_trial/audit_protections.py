"""Independently reopen the frozen trial arrays and apply the harness protection rules."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import verify

def audit(folder):
    data=verify.read(folder/'fixture-key.json')
    source=D.parent.parent/data['source']
    assert verify.digest(source)==data['source_sha256']
    ctrl=verify.read(D.parent/'shadow_replay/C-006/CONTROLS.json')
    rules={k:v for k,v in ctrl['protected_checks'].items() if k in ('named_branch_retention','inherited_bench')}
    assert set(rules)=={'named_branch_retention','inherited_bench'}
    with np.load(source) as f,np.load(D.parent.parent/'evidence/c00309/candidate_r1/out/JUNCTION.npz') as j:
        fixed=f['fixed']; ports=f['outlets'];rec=f['hydraulic_receiver'].ravel()
        ground=f['bedrock_m']+f['cover_m'];cor=j['corridor'].ravel()
    result={}
    for tag,v in data['pairs'].items():
        saved=folder/'evidence'/(tag+'.npz'); assert verify.digest(saved)==v['fixture_sha256']
        assert verify.digest(folder/'blind'/(tag+'.png'))==v['sheet_sha256']
        with np.load(saved) as f:
            a,b=f['parent_z'],f['candidate_z']; nr=rec.copy();nr[f['receiver_cells']]=f['receiver_values']
        assert np.array_equal(a[fixed],ground[fixed]) and np.array_equal(b[fixed],ground[fixed])
        lost=[];changed=[]; hits=[0,0]
        for h in ctrl['heads']:
            p,q=(verify.route(r,h,ports) for r in (rec,nr))
            first,last=cor[p].any(),cor[q].any()
            hits[0]+=int(first);hits[1]+=int(last)
            if first and not last:lost.append(h)
            if p[-1]!=q[-1]:changed.append(h)
        widths=[]
        for z in [a,b]:
            longest=run=0
            for dz in np.diff(z[515:561,384]):
                run=run+50 if abs(dz)<=10 else 0
                longest=max(longest,run)
            widths.append(longest)
        assert lost==v['lost'] and changed==v['changed_terminal_heads']
        assert widths==[v['bench_parent_m'],v['bench_candidate_m']]
        veto=verify.protection_failures(dict(lost_heads=lost,measures=dict(candidate=dict(longest_gentle_m=widths[1]))),dict(protected_checks=rules))
        result[tag]=dict(connected=hits,lost=lost,bench_m=widths,failed_protections=veto)
    return result
if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else D
    (folder/'verified-protections.json').write_text(json.dumps(audit(folder),indent=2)+'\n',encoding='utf8')

