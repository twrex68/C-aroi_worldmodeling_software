"""Inventory the original native lake namespace and approved split footprints."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read
from carrand_source_context_v1 import Members

PROFILE=PKG/'profiles/carrand_lake_ids_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    contract=read(cfg['inputs']['contract']);bounds=contract['fresh_area_plain_calibration']['native_bbox'];oy,ey,ox,ex=bounds
    with np.load(paths['mask'],allow_pickle=False) as f:water=f['water_feature_id']
    assert water.shape==(ey-oy,ex-ox)
    source=Members({'lake_id':(paths['partition'],'lake_id'),'cls':(paths['partition'],'cls')});h,w=source.shape
    stats={};pairs={};total=0;count_by_cls={}
    for y in range(0,h,64):
        values=source.rows(min(64,h-y));lid=values['lake_id'];cls=values['cls'];assert np.issubdtype(lid.dtype,np.integer) and lid.min()>=0
        for ident in np.unique(lid[lid>0]):
            m=lid==ident;yy,xx=np.nonzero(m);ident=int(ident);n=len(yy);total+=n
            b=[int(yy.min()+y),int(yy.max()+y+1),int(xx.min()),int(xx.max()+1)]
            if ident not in stats:stats[ident]=dict(legacy_lake_id=ident,cells=0,bbox=b)
            r=stats[ident];r['cells']+=n;r['bbox']=[min(r['bbox'][0],b[0]),max(r['bbox'][1],b[1]),min(r['bbox'][2],b[2]),max(r['bbox'][3],b[3])]
            for c,nc in zip(*np.unique(cls[m],return_counts=True)):count_by_cls[(ident,int(c))]=count_by_cls.get((ident,int(c)),0)+int(nc)
        a,b=max(y,oy),min(y+len(lid),ey)
        if a<b:
            old=lid[a-y:b-y,ox:ex];current=water[a-oy:b-oy]
            for code in np.unique(current[current>0]):
                for ident,n in zip(*np.unique(old[current==code],return_counts=True)):
                    key=(int(code),int(ident));pairs[key]=pairs.get(key,0)+int(n)
    source.close()
    maximum=max(stats,default=0);rows=[]
    for code in (1,2,3,4):
        links=[dict(legacy_lake_id=i,cells=n) for (c,i),n in sorted(pairs.items()) if c==code]
        assert sum(r['cells'] for r in links)==int((water==code).sum())
        lake=next(r for r in contract['fresh_area_plain_calibration']['lakes'] if r['code']==code)
        rows.append(dict(feature_code=code,lake=lake['lake'],surface_m=lake['lake_surface_m'],source_legacy_ids=links,
            reserved_production_lake_id=maximum+code))
    for ident,r in stats.items():r['classes']={str(c):n for (i,c),n in count_by_cls.items() if i==ident}
    checks={'original_namespace_fully_inventoried':total==sum(r['cells'] for r in stats.values()),
        'four_distinct_reserved_ids_outside_original_namespace':len({r['reserved_production_lake_id'] for r in rows})==4 and min(r['reserved_production_lake_id'] for r in rows)>maximum,
        'intermediate_basins_remain_distinct_from_flowing_C4':contract['intermediate_basins']['basin_codes']==[11,12,13,15] and contract['intermediate_basins']['flowing_expansion_code']==14}
    out=report.parent/'CARRAND_LAKE_ID_NAMESPACE_v1.json'
    write_new_json(out,dict(passed=all(checks.values()),inputs=cfg['inputs'],checks=checks,native_shape=[h,w],legacy_max_id=maximum,
        legacy_lakes=[stats[k] for k in sorted(stats)],named_lakes=rows,
        connecting_mask_codes=[dict(feature_code=c,legacy_lake_id=i,cells=n) for (c,i),n in sorted(pairs.items()) if c not in (1,2,3,4)],
        intermediate_basin_reservations=[dict(basin_code=c,reserved_production_lake_id=maximum+5+i) for i,c in enumerate((11,12,13,15))],
        scope='Whole original namespace and exact approved named-lake footprint crosswalk. New IDs are reserved above all legacy IDs; no production raster or consumer has yet been migrated. Connecting reaches retain graph identity, not a shared flat lake.'))
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
