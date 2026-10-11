"""Bounded full-region execution of the existing rough-country membership.

Use complete province/region extents and original global noise keys. Replace
only global-array access and temporary allocation lifetime; no cropped region
renormalization, shortened geodesic search or new region geometry is allowed.
"""
import ast
import inspect
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage
import carrand_source_noise_v1 as noise
import inspect_carrand_source_support_v1 as reader
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json


def region_api(path, adapted):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    nodes=[n for n in tree.body if isinstance(n,ast.Assign) or
           (isinstance(n,ast.FunctionDef) and n.name in ('load_bindings','geodesic_km','_unit','membership','constants'))]
    scope=dict(np=np,ndimage=ndimage,Path=Path)
    import json
    scope['json']=json
    if adapted:
        def value_noise(shape,scale,*keys,octaves=1,persistence=.5):
            out,_=noise.value_windows(shape,scale,keys,[[0,shape[0],0,shape[1]]],octaves,persistence)
            return out[0]
        scope['NZ']=SimpleNamespace(value_noise=value_noise)
    else:
        import cearoi_noise_v1
        scope['NZ']=cearoi_noise_v1
    exec(compile(ast.Module(nodes,[]),str(path),'exec'),scope)
    if adapted:
        node=next(n for n in nodes if isinstance(n,ast.FunctionDef) and n.name=='membership')
        source=ast.get_source_segment(path.read_text(encoding='utf-8'),node)
        a=source.index('    Q, dy, dx = ')
        b=source.index('    # the geodesic distance PER PROVINCE')
        header='''    if return_parts:
        raise ValueError('This bounded full-region adapter exports the aggregate only')
    Q, dy, dx = PV['Q'], PV['dy'], PV['dx']
    H, W = PV['native_shape']
    qy0, qy1, qx0, qx1 = PV['bbox_q']
    y0, y1, x0, x1 = qy0*Q, qy1*Q, qx0*Q, qx1*Q
    labq, coreq = PV['labq'], PV['coreq']
    labels = [int(PV['patches'][pid]['label']) for pid in reg['provinces']]
    srcq = coreq & np.isin(labq, labels)
    if not srcq.any():
        raise ValueError('Bound region has no complete source core')
    my, mx = int(np.ceil(REACH_MAX_KM/(dy*Q)))+3, int(np.ceil(REACH_MAX_KM/(dx*Q)))+3
    hN, wN = y1-y0, x1-x0
    if water_n.shape != (hN,wN) or lake_n.shape != (hN,wN):
        raise ValueError('Native region input shape mismatch')
    wat = water_n
    wq = wat.reshape(hN//Q,Q,wN//Q,Q).any(axis=(1,3))
    passq = ~wq
    yq = (np.arange(hN)+.5)/Q-.5
    xq = (np.arange(wN)+.5)/Q-.5
    lab_n = np.repeat(np.repeat(labq,Q,axis=0),Q,axis=1)
    lab_n[wat] = 0
    core_all = np.repeat(np.repeat(coreq,Q,axis=0),Q,axis=1) & ~wat
    core_n = core_all & np.isin(lab_n,labels)
'''
        source=source[:a]+header+source[b:]
        source=source.replace('labq[qy0:qy1, qx0:qx1]','labq')
        source=source.replace('lk = lake_n[y0:y1, x0:x1]','lk = lake_n')
        source=source.replace('L = FADE_KM * np.clip(1.0 + FADE_VAR * nl, 0.75, 1.25)',
            'L = FADE_KM * np.clip(1.0 + FADE_VAR * nl, 0.75, 1.25)\n    del nw, nl')
        source=source.replace('tap = tl * tl * (3.0 - 2.0 * tl)',
            'tap = tl * tl * (3.0 - 2.0 * tl)\n        del dl, tl')
        source=source.replace('    m = mfun(dn)',
            '    m = np.empty(dn.shape, np.float64)\n    for row0 in range(0, hN, 64):\n        sb = (slice(row0,min(hN,row0+64)),slice(None))\n        m[sb] = mfun(dn[sb],sb)')
        source=source.replace('    # kind fractions:', '    del dw, L, tap\n    # kind fractions:')
        before = """    YY, XX = np.meshgrid(yq, xq, indexing="ij")
    fm = ndimage.map_coordinates(fmq, [YY, XX], order=1, mode="nearest")
    fp = ndimage.map_coordinates(fpq, [YY, XX], order=1, mode="nearest")
    del YY, XX"""
        after = """    fm = np.empty((hN,wN),np.float32); fp = np.empty_like(fm)
    for row0 in range(0,hN,64):
        row1 = min(hN,row0+64)
        YY,XX = np.meshgrid(yq[row0:row1],xq,indexing='ij')
        fm[row0:row1] = ndimage.map_coordinates(fmq,[YY,XX],order=1,mode='nearest',output=np.float32)
        fp[row0:row1] = ndimage.map_coordinates(fpq,[YY,XX],order=1,mode='nearest',output=np.float32)
    del YY,XX,fmq,fpq"""
        if before not in source:
            raise ValueError('Region fraction source structure changed')
        source = source.replace(before,after)
        source = source.replace('    del dw, L, tap', '    del dw, L, tap, lab_n, core_all')
        source = source.replace('    ar = dy * dx', '    if reg.get("tilt"):\n        del pr_, tt_\n    ar = dy * dx')
        source = source.replace('    return dict(bbox=(y0, y1, x0, x1),',
            '    distance_out = np.empty(dn.shape,np.float32)\n    for row0 in range(0,hN,64):\n        row1 = min(hN,row0+64)\n        distance_out[row0:row1] = np.where(np.isfinite(dn[row0:row1]),dn[row0:row1],-1.0)\n    del dn\n    return dict(bbox=(y0, y1, x0, x1),')
        source = source.replace('dist_km=np.where(np.isfinite(dn), dn, -1.0).astype(np.float32)', 'dist_km=distance_out')
        exec(compile(source,str(path)+'[bounded-region]','exec'),scope)
    return SimpleNamespace(**{k:v for k,v in scope.items() if not k.startswith('__')})


def region_boxes(provinces,bindings,ledger,api):
    pmap={r['label']:r for r in provinces['records']}
    patches={r['patch']:r for r in ledger['sheets']['lp']['patches']}
    q=provinces['q'];dy=provinces['dy_km'];dx=provinces['dx_km'];h,w=provinces['native_shape']
    my=int(np.ceil(api.REACH_MAX_KM/(dy*q)))+3;mx=int(np.ceil(api.REACH_MAX_KM/(dx*q)))+3
    rows=[]
    for index,reg in enumerate(bindings['regions'],1):
        boxes=[pmap[patches[pid]['label']]['core_bbox_q'] for pid in reg['provinces']]
        if any(b is None for b in boxes):raise ValueError('Bound province without core')
        box=[max(0,min(b[0] for b in boxes)-my),min(h//q,max(b[1] for b in boxes)+my),
             max(0,min(b[2] for b in boxes)-mx),min(w//q,max(b[3] for b in boxes)+mx)]
        rows.append(dict(id=reg['id'],source_index=index,upl_group=40000+index,bbox_q=box,
                         native_bbox=[v*q for v in box],reg=reg))
    return rows,patches


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    provinces=load_json(paths['provinces'])
    if not all(c['passed'] for c in provinces['ledger_checks']):raise ValueError('Unverified province bindings')
    payload=ROOT/provinces['payload']['path']
    if file_identity(payload)['sha256']!=provinces['payload']['sha256']:raise ValueError('Province raster identity')
    api=region_api(paths['region_source'],True)
    bindings=api.load_bindings(paths['bindings'],'lp',paths['ledger'])
    regions,patches=region_boxes(provinces,bindings,load_json(paths['ledger']),api)
    selected=next(r for r in regions if r['id']==cfg['region'])
    qbox=selected['bbox_q'];box=selected['native_bbox']
    labq=reader.member_crops(payload,'labq',[qbox])[0]
    coreq=reader.member_crops(payload,'coreq',[qbox])[0]
    cls=reader.member_crops(paths['partition'],'cls',[box])[0]
    lake=reader.member_crops(paths['partition'],'lake_id',[box])[0]>0
    water=np.isin(cls,(0,1,2,3))|lake
    pv=dict(Q=provinces['q'],dy=provinces['dy_km'],dx=provinces['dx_km'],native_shape=provinces['native_shape'],
            bbox_q=qbox,labq=labq,coreq=coreq,patches=patches)
    result=api.membership('lp',pv,selected['reg'],water,lake,bindings['kinds'])
    if list(result['bbox'])!=box:raise ValueError('Region origin changed')
    m=result['m']
    checks=[dict(check='finite_membership',passed=bool(np.isfinite(m).all())),
            dict(check='bounded_membership',passed=bool(((m>=0)&(m<=1)).all())),
            dict(check='water_excluded',passed=bool(np.all(m[water]==0))),
            dict(check='no_unreachable_support',passed=bool(np.all(m[result['dist_km']<0]==0)))]
    dest=report.with_name('REGION_'+cfg['region']+'_v2.npz')
    with dest.open('xb') as f:
        np.savez_compressed(f,**{k:result[k] for k in ('m','core','fm','fp','tf','dist_km')},native_bbox=np.array(box,np.int32))
    out=report.with_name('CARRAND_REGION_'+cfg['region']+'_v2.json')
    write_new_json(out,dict(inputs=cfg['inputs'],region=selected,all_region_bounds=[{k:v for k,v in r.items() if k!='reg'} for r in regions],
        stats=result['stats'],checks=checks,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Fresh complete original region membership, with original global bbox/noise/labels. Bounded allocation and numerical-noise adapter; no final feature ownership or height fit.'))
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Source changed '+k)
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,
        region=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),fresh_stage_c_complete=False))
