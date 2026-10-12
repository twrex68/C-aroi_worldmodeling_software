"""Independent fine-grid geometry replay and limiting-surface return proof."""
import hashlib
import sys
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    start=load_json(bound(cfg['inputs']['fine_start']));assert start['passed']
    checks={};params={};failed=load_json(bound(cfg['inputs']['oversized_bundle']))
    checks['oversized_attempt_wrote_no_payload']=failed['payload'] is None and all(v for k,v in failed['checks'].items() if k!='payload_below_output_ceiling')
    for pair in cfg['parameters']:
        doc=load_json(bound(pair['control']));receipt=load_json(bound(pair['receipt']));assert doc['passed'] and receipt['passed'] and receipt['accounting']['active_processes']==0
        key=doc['field'];params[key]=dict(control=pair['control'],receipt=pair['receipt'],payload=doc['payload'])
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            v=f[key];digest=hashlib.sha256(memoryview(v).cast('B')).hexdigest()
            checks['full_array_hash_'+key]=digest==doc['fields'][key]['sha256']==failed['fields'][key]['sha256']
    with np.load(bound(start['payload']),allow_pickle=False) as p:
        z=p['z_start'].astype(np.float64);idx=p['floor_index'];z.ravel()[idx]=p['floor_m']
        q0=p['q0'];q1=p['q1'];vq=p['vq'];yy=p['native_floor_y'];xx=p['native_floor_x'];target=p['native_floor_m'];fy=start['fy']
        own=np.unpackbits(p['packed_owned'],axis=1,count=4764,bitorder='little').astype(bool)
        checks['all_floors_on_owned_cells']=bool(own.ravel()[idx].all())
    # Simultaneously lower every constrained model cell to its exact bound.
    # Any valid evolved state is >= these values; all return weights are >=0.
    filtered=ndimage.gaussian_filter1d(z,.5*fy,axis=0,mode='nearest');del z
    returned=(filtered[q0[yy],xx]*(1-vq[yy])+filtered[q1[yy],xx]*vq[yy]).astype(np.float32);del filtered
    margin=returned.astype(np.float64)-target
    checks['actual_scipy_return_at_every_floor']=bool((margin>=0).all())
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v4 as E
    geo=load_json(bound(cfg['inputs']['native_geometry']));H,W=start['model_shape'];dy,dx=geo['ns_km'],geo['ew_km_equator'];c0,cy,cx=geo['lat_affine'];J=np.array(geo['jacobian'])
    hashers={k:hashlib.sha256() for k in start['geometry']}
    for y0 in range(0,H,96):
        yc=(np.arange(y0,min(y0+96,H))+.5)/fy-.5
        lat=c0+np.add.outer(cy*(yc+104),cx*np.arange(64,4828,dtype=np.float64))
        g=E.geom_from_affine(J,dy,dx,lat)
        for k in hashers:
            v=np.ascontiguousarray(g[k]/fy if k in ('gyy','gxy','area_km2') else g[k]);hashers[k].update(memoryview(v).cast('B'))
    for k,h in hashers.items():checks['independent_strip_geometry_'+k]=h.hexdigest()==start['geometry'][k]['sha256']
    dest=report.parent/'CARRAND_FINE_GRID_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parameters=params,start_payload=start['payload'],geometry=start['geometry'],
        model_shape=start['model_shape'],model_cells=start['model_cells'],model_owned_cells=start['model_owned_cells'],native_floor_cells=len(target),model_floor_cells=len(idx),
        limiting_native_float32_floor_margin_min_m=float(margin.min()),full_resampling_verified=all(checks.values()),terrain_grown=False,
        scope='Every saved parameter byte matches independently checked original interpolation; complete geometry replayed by original E4 in strips. Actual SciPy return at simultaneous floor limits preserves every native shoreline bound including float32 conversion. Must still enforce those bounds inside erosion and verify full-state recovery.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
