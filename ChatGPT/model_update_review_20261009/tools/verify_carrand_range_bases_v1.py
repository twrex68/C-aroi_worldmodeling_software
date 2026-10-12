"""Independent complete component and sparse base assignment proof."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from inspect_carrand_source_support_v1 import member_crops
PROFILE=PKG/'profiles/carrand_range_bases_verified_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    bases=read(cfg['inputs']['bases']);registry=read(cfg['inputs']['registry']);h,w=registry['native_shape']
    z=np.load(ROOT/cfg['inputs']['z13']['path'],mmap_mode='r',allow_pickle=False)
    ref=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    points={};checks={};records={r['label']:r for r in bases['components']['records']}
    for label,rec in records.items():
        b=rec['bbox'];box=[max(0,b[0]-1),min(h,b[1]+1),max(0,b[2]-1),min(w,b[3]+1)]
        cls=member_crops(ROOT/cfg['inputs']['partition']['path'],'cls',[box])[0]
        labs,n=ndi.label(cls==4,np.ones((3,3),bool));fy,fx=divmod(rec['first'],w)
        own=labs==labs[fy-box[0],fx-box[2]];yy,xx=np.nonzero(own);gy,gx=yy+box[0],xx+box[2]
        values=np.asarray(z[gy,gx]);rf=np.asarray(ref[gy,gx]);points[label]=(gy*w+gx).astype(np.int32)
        checks[f'component_{label}_complete_geometry_and_reductions']=bool(len(yy)==rec['px'] and
            float(values.min())==rec['z13_min'] and float(values.max())==rec['z13_max'] and float(rf.max())==rec['reference_max'] and
            int(gy.sum())==rec['sum_y'] and int(gx.sum())==rec['sum_x'])
        del cls,labs,own,yy,xx,gy,gx,values,rf
    count=0
    for row in bases['ranges']:
        a=arrays(row['payload']);ok=True
        for label in np.unique(a['range_stamp_label']):
            sel=a['range_stamp_label']==label;idx=a['native_index'][sel];whole=points[int(label)];pos=np.searchsorted(whole,idx)
            ok &= bool((pos<len(whole)).all() and np.array_equal(whole[pos],idx) and
                (a['stamp_base_m'][sel]==np.float32(records[int(label)]['z13_min'])).all())
        checks[f'range_{row["range_id"]}_all_base_assignments']=ok;count+=len(a['native_index'])
    checks['complete_11_range_21_component_coverage']=len(records)==21 and len(bases['ranges'])==11 and count==2075984
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_RANGE_BASES_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=count,components=len(records),
        scope='Independent monolithic class-4 component geometry/reductions and every saved range-cell base assignment.'))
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
