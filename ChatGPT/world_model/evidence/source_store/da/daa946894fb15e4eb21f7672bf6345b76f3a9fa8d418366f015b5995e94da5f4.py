"""Rebuild the original LP province morphology with bounded native input reads."""
import ast
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_native_geom_v1 as geometry
import cearoi_metric_v1 as metric
PROFILE=PKG/'profiles/carrand_provinces_v2.json'


def helpers(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ellipse','pool_any')]
    if len(nodes)!=2:raise ValueError('Locator helper structure changed')
    scope={'np':np};exec(compile(ast.Module(nodes,[]),str(path),'exec'),scope)
    return scope['ellipse'],scope['pool_any']


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    ellipse,pool=helpers(paths['locator'])
    ledger=load_json(paths['ledger']);method=ledger['method'];q=method['morphology_q']
    if (q,method['join_km'],method['fringe_km'])!=(2,50.,20.):raise ValueError('Unreviewed morphology')
    nt=geometry.NativeTransform.from_json(paths['transform']);dy,dx=nt.mean_step_km()
    members={'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id')}
    source=context.Members(members);h,w=source.shape
    if h%q or w%q:raise ValueError('Partial morphology blocks outside this LP scope')
    sq=np.empty((h//q,w//q),bool);lq=np.empty_like(sq)
    for y0 in range(0,h,64):
        n=min(64,h-y0);a=source.rows(n)
        land=~np.isin(a['cls'],(0,1,2,3)) & (a['lake_id']==0)
        sq[y0//q:(y0+n)//q]=pool(np.isin(a['cls'],(5,6)),q)
        lq[y0//q:(y0+n)//q]=pool(land,q)
    source.close()
    core=ndi.binary_closing(sq,ellipse(50./2/(dy*q),50./2/(dx*q)))
    core|=sq;core&=lq;del sq
    province=ndi.binary_dilation(core,ellipse(20./(dy*q),20./(dx*q)))
    province&=lq;del lq
    labels,n=ndi.label(province,np.ones((3,3),bool));del province
    objects=ndi.find_objects(labels)
    records=[]
    for label,sl in enumerate(objects,1):
        m=(labels[sl]==label)&core[sl]
        yy,xx=np.nonzero(m)
        # Dilation may reach a separate land fragment without a core. Keep
        # its label so all subsequent global province IDs remain unchanged.
        if not len(yy):
            records.append(dict(label=label,core_bbox_q=None,province_bbox_q=[sl[0].start,sl[0].stop,sl[1].start,sl[1].stop],core_q_cells=0))
            continue
        records.append(dict(label=label,core_bbox_q=[int(yy.min()+sl[0].start),int(yy.max()+sl[0].start+1),
            int(xx.min()+sl[1].start),int(xx.max()+sl[1].start+1)],
            province_bbox_q=[sl[0].start,sl[0].stop,sl[1].start,sl[1].stop],core_q_cells=int(m.sum())))
    # Recompute the ledger's actual native land area using its original
    # float32 row-centre areas, not a new geometric convention.
    area=np.zeros(n+1,np.float64);counts=np.zeros(n+1,np.int64)
    lat,_=nt.latlon(np.arange(h),np.full(h,w/2.))
    area_rows=np.asarray(nt.cell_area_km2(lat),np.float32)
    source=context.Members(members)
    for y0 in range(0,h,64):
        rows=min(64,h-y0);a=source.rows(rows)
        land=~np.isin(a['cls'],(0,1,2,3))&(a['lake_id']==0)
        lab=np.repeat(np.repeat(labels[y0//q:(y0+rows)//q],q,axis=0),q,axis=1)
        lab[~land]=0
        weights=np.broadcast_to(area_rows[y0:y0+rows,None],lab.shape)
        area+=np.bincount(lab.ravel(),weights=weights.ravel(),minlength=n+1)
        counts+=np.bincount(lab.ravel(),minlength=n+1)
    source.close()
    checks=[]
    for row in ledger['sheets']['lp']['patches']:
        label=row['label'];actual=float(area[label]);error=abs(actual-row['province_km2'])/max(1.,row['province_km2'])
        checks.append(dict(province=row['patch'],label=label,ledger_km2=row['province_km2'],native_km2=actual,
            relative_error=error,passed=error<=.005))
    for row in records:row.update(native_land_cells=int(counts[row['label']]),native_km2=float(area[row['label']]))
    dest=report.with_name('LP_PROVINCES_q2_v2.npz')
    with dest.open('xb') as f:np.savez_compressed(f,labq=labels,coreq=core)
    result=report.with_name('CARRAND_PROVINCES_v2.json')
    write_new_json(result,dict(inputs=cfg['inputs'],native_shape=[h,w],q=q,dy_km=float(dy),dx_km=float(dx),
        n_labels=int(n),records=records,ledger_checks=checks,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Fresh full-LP original province morphology. Global IDs, complete core extents and legacy native area convention retained. Not terrain or final region ownership.'))
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed source '+k)
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),province_checks=len(checks),
        max_relative_area_error=max(c['relative_error'] for c in checks),
        provinces=dict(path=result.relative_to(ROOT).as_posix(),**file_identity(result)),fresh_stage_c_complete=False))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,
        extra_sources=(Path(context.__file__),Path(inventory.__file__),Path(geometry.__file__),Path(metric.__file__))))
