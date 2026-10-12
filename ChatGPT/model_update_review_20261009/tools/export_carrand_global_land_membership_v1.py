"""Retain exact native nonmainland ownership for source-domain closure."""
import ast
import zipfile
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
from carrand_lone_membership_v1 import ReturningComponents,final_map

PROFILE=PKG/'profiles/carrand_global_land_membership_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    prior=read(cfg['inputs']['support']);old=prior['components']['inventory_land']
    source=Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'],'cls'),lake_id=(ROOT/cfg['inputs']['partition']['path'],'lake_id')))
    h,w=source.shape;builder=ReturningComponents(w,[])
    provisional=report.parent/'CARRAND_GLOBAL_LAND_PROVISIONAL_v1.npz'
    with zipfile.ZipFile(provisional,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        with archive.open('provisional_land_component.npy','w',force_zip64=True) as stream:
            np.lib.format.write_array_header_1_0(stream,dict(descr=np.dtype('int32').str,fortran_order=False,shape=(h,w)))
            for y in range(0,h,64):
                values=source.rows(min(64,h-y));land=~np.isin(values['cls'],(0,1,2,3))&(values['lake_id']==0)
                zero=np.zeros(land.shape,np.float32);labels=builder.add(land,y,zero,zero);stream.write(labels.tobytes())
    source.close();stats,_=builder.finish([0,h,0,w]);mapping=final_map(builder,stats)
    geometry=('label','first','px','sum_y','sum_x','bbox','centroid_yx')
    checks=dict(whole_component_counts_exact=stats['n_components']==old['n_components'] and stats['pixels']==old['pixels'],
        all_whole_native_component_geometry_exact=all(all(a[k]==b[k] for k in geometry) for a,b in zip(stats['records'],old['records'])))
    main=max(stats['records'],key=lambda r:r['px']);assert main['label']==8
    keep=np.ones(stats['n_components']+1,bool);keep[[0,main['label']]]=False
    final=report.parent/'CARRAND_GLOBAL_NONMAIN_LAND_v1.npz';source=Members(dict(labels=(provisional,'provisional_land_component')))
    wins=prior['domains'];crops=[np.zeros((r['bbox'][1]-r['bbox'][0],r['bbox'][3]-r['bbox'][2]),bool) for r in wins];count=0
    with zipfile.ZipFile(final,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        with archive.open('packed_nonmain_land.npy','w',force_zip64=True) as stream:
            np.lib.format.write_array_header_1_0(stream,dict(descr=np.dtype('uint8').str,fortran_order=False,shape=(h,w//8)))
            for y in range(0,h,64):
                n=min(64,h-y);labels=source.rows(n)['labels'];mask=keep[mapping[labels]];count+=int(mask.sum())
                stream.write(np.packbits(mask,axis=1,bitorder='little').tobytes())
                for r,crop in zip(wins,crops):
                    b=r['bbox'];a,z=max(y,b[0]),min(y+n,b[1])
                    if a<z:crop[a-b[0]:z-b[0]]=mask[a-y:z-y,b[2]:b[3]]
        with archive.open('provisional_to_final.npy','w') as stream:np.lib.format.write_array(stream,mapping,allow_pickle=False)
    source.close()
    checks['nonmain_count_equals_whole_component_sum']=count==stats['pixels']-main['px']
    for r,crop in zip(wins,crops):
        raw=arrays(r['payload']);expected=(raw['inventory_land_label']>0)&(raw['inventory_land_label']!=main['label'])
        checks[r['id']+'_saved_nonmain_ownership_exact']=np.array_equal(crop,expected)
    assert all(checks.values()),checks
    payloads={k:dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p)) for k,p in (('provisional_labels',provisional),('nonmain_land',final))}
    dest=report.parent/'CARRAND_GLOBAL_LAND_MEMBERSHIP_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],mainland_component=main['label'],mainland_cells=main['px'],nonmain_land_cells=count,
        components=[{k:r[k] for k in geometry} for r in stats['records']],payloads=payloads,
        array_schema=dict(nonmain_member='packed_nonmain_land',packed_shape=[h,w//8],bitorder='little'),
        scope='Exact whole-native inventory land components; original geometry and both saved source crops match. The nonmain mask bounds possible island source assignments but does not claim every island is eligible for the plateau recipe. No heights or driver state changed.'))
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
