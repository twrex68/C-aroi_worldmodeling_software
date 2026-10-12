"""Full source fjord membership and water context, packed without local edges."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
from export_carrand_global_pass_release_v1 import writer
from build_carrand_contact_fjord_geometry_v3 import source_signature
PROFILE=PKG/'profiles/carrand_fjord_source_support_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    old=read(cfg['inputs']['geometry']);assert old['passed']
    checks=dict(original_fjord_branch_and_targets_exact=source_signature(paths['source'])==source_signature(paths['previous_source']))
    for key in ('partition','districts','transform','erosion_metric','fjord_producer'):
        assert old['inputs'][key]['sha256']==cfg['inputs'][key]['sha256'],key
    source=Members(dict(cls=(paths['partition'],'cls'),lake=(paths['partition'],'lake_id'),district=(paths['districts'],'lp'),bits=(paths['aux'],'protect')))
    h,w=source.shape;packed_width=(w+7)//8;fields=('water','nonregion_land','region','eligible_fjord');counts={key:0 for key in fields}
    payload=report.parent/'CARRAND_FJORD_SOURCE_MASKS_v1.npz';edge_parts=[];buf=None;origin=consumed=0;box=[h,0,w,0];eligible_cls={}
    with ExitStack() as stack:
        streams={key:writer(stack,report.parent/('CARRAND_FJORD_'+key.upper()+'_v1.npz'),'packed_'+key,(h,packed_width),'uint8') for key in fields}
        for y in range(0,h,64):
            end=min(h,y+64);need=min(h,end+1)
            if consumed<need:
                more=source.rows(need-consumed);buf=more if buf is None else {k:np.concatenate((buf[k],more[k])) for k in buf};consumed=need
            allwater=np.isin(buf['cls'],(0,1,2))|(buf['lake']>0)
            border=allwater&~ndi.binary_erosion(allwater,structure=np.ones((3,3),bool),border_value=1)
            sl=slice(y-origin,end-origin);cls=buf['cls'][sl];lake=buf['lake'][sl];district=buf['district'][sl];water=allwater[sl]
            assert np.isin(district,(0,1)).all()
            held=((buf['bits'][sl]&np.uint8(0xbf))>0)|np.isin(cls,(0,1,2,3))|(lake>0)
            region=(district>0)&~water;eligible=region&~held&np.isin(cls,(6,8,9,11,12))
            values=dict(water=water,nonregion_land=~water&(district==0),region=region,eligible_fjord=eligible)
            for key,value in values.items():streams[key].write(np.packbits(value,axis=1,bitorder='little').tobytes());counts[key]+=int(value.sum())
            edge_parts.append(np.flatnonzero(border[sl]).astype(np.int32)+y*w)
            yy,xx=np.nonzero(eligible)
            if len(yy):box=[min(box[0],int(yy.min()+y)),max(box[1],int(yy.max()+y+1)),min(box[2],int(xx.min())),max(box[3],int(xx.max()+1))]
            for key,n in zip(*np.unique(cls[eligible],return_counts=True)):eligible_cls[str(int(key))]=eligible_cls.get(str(int(key)),0)+int(n)
            keep=max(0,end-1);buf={k:v[keep-origin:].copy() for k,v in buf.items()};origin=keep
    source.close();edge=np.concatenate(edge_parts);dest=report.parent/'CARRAND_SOURCE_WATER_BOUNDARY_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_index=edge)
    payloads={key:dict(path=(report.parent/('CARRAND_FJORD_'+key.upper()+'_v1.npz')).relative_to(ROOT).as_posix(),**file_identity(report.parent/('CARRAND_FJORD_'+key.upper()+'_v1.npz'))) for key in fields}
    payloads['water_boundary']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    checks['whole_original_district_axis_count_exact']=counts['region']==old['axis']['cells']==4565277
    checks['source_water_boundary_sorted_unique']=bool((np.diff(edge)>0).all())
    checks['all_source_eligible_classes_allowed']=set(eligible_cls).issubset({'6','8','9','11','12'})
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_FJORD_SOURCE_SUPPORT_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],counts=counts,eligible_bbox=box,eligible_classes=eligible_cls,
        source_water_boundary_cells=len(edge),axis=old['axis'],stamp_density_global_max=old['stamp_density_global_max'],stamp_density_sigma_px=old['stamp_density_sigma_px'],payloads=payloads,
        scope='Original full-native water, outside-district land, full district and initial fjord eligibility. Water boundaries use actual neighbours across every streaming seam; original sheet edges are not invented coastlines. Initial fjord cells remain available even where later islands override them.'))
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
