"""Retain whole-native accepted lone membership from the verified strip kernel."""
import ast
import inspect
import textwrap
import zipfile
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
import carrand_lone_membership_v1 as adapter

PROFILE=PKG/'profiles/carrand_global_lone_membership_v1.json'


def instrumented_scan():
    node=ast.parse(textwrap.dedent(inspect.getsource(adapter.scan))).body[0]
    node.args.kwonlyargs.append(ast.arg(arg='on_labels'));node.args.kw_defaults.append(None)
    loop=next(n for n in node.body if isinstance(n,ast.For) and ast.unparse(n.target)=='start')
    index=next(i for i,n in enumerate(loop.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='labs_c' for t in n.targets))
    loop.body.insert(index+1,ast.Expr(ast.Call(ast.Name('on_labels',ast.Load()),[ast.Name('start',ast.Load()),ast.Name('labs_c',ast.Load())],[])))
    ret=node.body[-1];assert isinstance(ret,ast.Return) and isinstance(ret.value,ast.Tuple)
    ret.value.elts.extend([ast.Name('cm',ast.Load()),ast.Name('accepted',ast.Load())])
    scope=dict(adapter.__dict__);exec(compile(ast.fix_missing_locations(ast.Module([node],[])),__file__+'[retention-hook]','exec'),scope)
    return scope['scan']


def worker(report):
    cfg=load_json(PROFILE)
    for key,ref in cfg['inputs'].items():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'],key
    old=read(cfg['inputs']['membership']);contacts=read(cfg['inputs']['contacts']);geo=read(cfg['inputs']['provinces'])
    paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()};px=(geo['dy_km']+geo['dx_km'])/2
    source=Members(dict(cls=(paths['partition'],'cls'),lake_id=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect'),district=(paths['districts'],'lp')))
    h,w=source.shape;assert w%8==0
    provisional=report.parent/'CARRAND_GLOBAL_LONE_PROVISIONAL_v1.npz';written=0
    with zipfile.ZipFile(provisional,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        with archive.open('provisional_candidate_component.npy','w',force_zip64=True) as stream:
            np.lib.format.write_array_header_1_0(stream,dict(descr=np.dtype('int32').str,fortran_order=False,shape=(h,w)))
            def retain(y,labels):
                nonlocal written
                assert y==written and labels.dtype==np.int32 and labels.shape[1]==w
                stream.write(labels.tobytes(order='C'));written+=len(labels)
            result=instrumented_scan()(source,[],px,on_labels=retain)
    stats,_,_,_,mapping,accepted=result
    checks=dict(whole_native_metadata_exact=all(old[k]==v for k,v in stats.items()),every_provisional_row_retained=written==h)
    src=Members(dict(labels=(provisional,'provisional_candidate_component')))
    final=report.parent/'CARRAND_GLOBAL_LONE_ACCEPTED_v1.npz';written=0;cells=0
    wins=contacts['domains'];crops=[np.zeros((b['bbox'][1]-b['bbox'][0],b['bbox'][3]-b['bbox'][2]),bool) for b in wins]
    with zipfile.ZipFile(final,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        with archive.open('packed_accepted_cluster.npy','w',force_zip64=True) as stream:
            np.lib.format.write_array_header_1_0(stream,dict(descr=np.dtype('uint8').str,fortran_order=False,shape=(h,w//8)))
            for y in range(0,h,64):
                n=min(64,h-y);labels=src.rows(n)['labels'];keep=accepted[mapping[labels]]
                stream.write(np.packbits(keep,axis=1,bitorder='little').tobytes());written+=n;cells+=int(keep.sum())
                for win,out in zip(wins,crops):
                    b=win['bbox'];a,z=max(y,b[0]),min(y+n,b[1])
                    if a<z:out[a-b[0]:z-b[0]]=keep[a-y:z-y,b[2]:b[3]]
        for name,value in (('provisional_to_final',mapping),('accepted_final_id',accepted)):
            with archive.open(name+'.npy','w') as stream:np.lib.format.write_array(stream,value,allow_pickle=False)
    src.close()
    checks['accepted_cell_total_matches_complete_components']=cells==sum(r['cells'] for r in stats['components'] if r['accepted'])
    checks['every_final_row_retained']=written==h
    for win,now in zip(wins,crops):
        before=arrays(win['payload']);checks[win['id']+'_earlier_membership_exact']=np.array_equal(now,before['accepted_cluster'])
    assert all(checks.values()),checks
    controls={k:dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p)) for k,p in (('provisional_labels',provisional),('accepted_membership',final))}
    assert sum(v['bytes'] for v in controls.values())<7*1024*1024
    out=report.parent/'CARRAND_GLOBAL_LONE_MEMBERSHIP_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],accepted_cells=cells,**stats,payloads=controls,
        schema=dict(provisional_member='provisional_candidate_component',accepted_member='packed_accepted_cluster',packed_shape=[h,w//8],bitorder='little'),
        scope='Exact whole-native accepted lone-cluster support and global component reductions from the existing verified strip kernel. The retention hook only exposes its provisional labels and final remap. Original raw labels and final packed mask are both preserved. No elevation, driver execution or hydraulic clearance is claimed.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
