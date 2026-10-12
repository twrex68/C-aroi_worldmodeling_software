"""Independent whole-source mask and manual-neighbour water-boundary check."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
import carrand_fjord_sparse_v1 as sparse
PROFILE=PKG/'profiles/carrand_fjord_source_support_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    doc=read(cfg['inputs']['candidate']);h,w=doc['native_shape'];keys=('water','nonregion_land','region','eligible_fjord');saved={k:sparse.packed(doc,k) for k in keys}
    edge=arrays(doc['payloads']['water_boundary'])['native_index'];source=Members(dict(cls=(paths['partition'],'cls'),lake=(paths['partition'],'lake_id'),district=(paths['districts'],'lp'),bits=(paths['aux'],'protect')))
    counts={k:0 for k in keys};buf=None;origin=consumed=0;checked_edge=0
    for start in range(0,h,91):
        end=min(h,start+91);need=min(h,end+1)
        if consumed<need:
            more=source.rows(need-consumed);buf=more if buf is None else {k:np.concatenate((buf[k],more[k])) for k in buf};consumed=need
        wet=(buf['cls']<=2)|(buf['lake']!=0);sl=slice(start-origin,end-origin);cls=buf['cls'][sl];lake=buf['lake'][sl];district=buf['district'][sl]
        held=(buf['bits'][sl]&0xbf)!=0;held|=(cls<=3)|(lake!=0)
        region=(district>0)&~wet[sl];eligible=region&~held&((cls==6)|(cls==8)|(cls==9)|(cls==11)|(cls==12))
        values=dict(water=wet[sl],nonregion_land=~wet[sl]&(district==0),region=region,eligible_fjord=eligible)
        for k,v in values.items():assert np.array_equal(np.packbits(v,axis=1,bitorder='little'),saved[k][start:end]),(k,start);counts[k]+=int(v.sum())
        # No morphology helper is reused: explicitly inspect all eight neighbours.
        pad=np.pad(wet,1,constant_values=True);interior=np.ones_like(wet)
        for oy in (-1,0,1):
            for ox in (-1,0,1):
                if oy or ox:interior&=pad[1+oy:1+oy+len(wet),1+ox:1+ox+w]
        expected=np.flatnonzero((wet&~interior)[sl]).astype(np.int32)+start*w;i,j=np.searchsorted(edge,[start*w,end*w])
        assert np.array_equal(expected,edge[i:j]),('boundary',start);checked_edge+=len(expected)
        keep=max(0,end-1);buf={k:v[keep-origin:].copy() for k,v in buf.items()};origin=keep
    source.close();checks={k+'_every_native_predicate_exact':counts[k]==doc['counts'][k] for k in keys}
    checks.update(every_original_water_boundary_and_stream_seam_exact=checked_edge==len(edge),whole_axis_membership_exact=counts['region']==doc['axis']['cells']==4565277,
        full_initial_fjord_cells_exact=counts['eligible_fjord']==4167292,sorted_unique_water_boundary=bool((np.diff(edge)>0).all()))
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_FJORD_SOURCE_SUPPORT_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,counts=counts,water_boundary_cells=checked_edge,
        scope='Every bit compared against a separate original source scan with different strip boundaries; all eight water-neighbour directions checked manually including source and stream edges.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
