"""Complete class-5/6 components and raw membership, before all source overrides."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read
from carrand_source_context_v1 import Members
from carrand_lone_membership_v1 import ReturningComponents, final_map

PROFILE=PKG/'profiles/carrand_raw_stamps_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    prior=read(cfg['inputs']['context'])
    stream=Members(dict(cls=(paths['partition'],'cls'),lake=(paths['partition'],'lake_id'),bits=(paths['aux'],'protect')))
    h,w=stream.shape;z=np.load(paths['z13'],mmap_mode='r',allow_pickle=False);ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    assert z.shape==ref.shape==(h,w)
    builders={k:ReturningComponents(w,[]) for k in ('lone','hill')}
    pieces={k:dict(native_index=[],stamp_label=[],source_protect=[]) for k in builders}
    for y in range(0,h,64):
        n=min(64,h-y);raw=stream.rows(n)
        for key,code in (('lone',5),('hill',6)):
            mask=raw['cls']==code;lab=builders[key].add(mask,y,z[y:y+n],ref[y:y+n])
            local=np.flatnonzero(mask).astype(np.int32)
            pieces[key]['native_index'].append(local+y*w)
            pieces[key]['stamp_label'].append(lab.ravel()[local])
            pieces[key]['source_protect'].append(((raw['bits'].ravel()[local]&np.uint8(0xbf))>0)|(raw['lake'].ravel()[local]>0))
    stream.close();checks={};outputs={}
    for key in builders:
        summary,_=builders[key].finish([0,h,0,w]);mapping=final_map(builders[key],summary)
        fields={name:np.concatenate(parts) for name,parts in pieces[key].items()}
        fields['stamp_label']=mapping[fields['stamp_label']]
        old=prior['components'][key+'_stamp'];byid={r['label']:r for r in summary['records']}
        checks[key+'_counts_match_whole_source']=summary['n_components']==old['n_components'] and summary['pixels']==old['pixels']
        checks[key+'_all_prior_filtered_records_exact']=all(byid[r['label']]==r for r in old['records'])
        checks[key+'_complete_sorted_membership']=bool(len(fields['native_index'])==summary['pixels'] and (np.diff(fields['native_index'])>0).all())
        checks[key+'_all_components_serialized']=len(summary['records'])==summary['n_components'] and len(np.unique(fields['stamp_label']))==summary['n_components']
        assert all(checks.values()),checks
        dest=report.parent/('CARRAND_RAW_'+key.upper()+'_STAMPS_v1.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**fields)
        outputs[key]=dict(components=summary,protected_cells=int(fields['source_protect'].sum()),
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)))
    dest=report.parent/'CARRAND_RAW_STAMPS_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],stamps=outputs,
        scope='Full raw class-5/6 membership and component extrema, retaining protected cells and original global labels. No regional/upland override or terrain adoption.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
