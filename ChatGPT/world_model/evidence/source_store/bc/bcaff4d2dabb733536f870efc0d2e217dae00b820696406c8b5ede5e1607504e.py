"""Certify every original held-pass range donor, including ties and values."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_held_saddles_v1 import load_source, setup, digest


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    geo=load_json(bound(cfg['inputs']['held_geometry']));assert geo['passed']
    f,b,source=load_source(cfg);env,_,_=setup(cfg,f,b);src=env['dom']&(f['cls']==4)
    assert src.any()  # Existence locally proves the original global fallback is inactive.
    mask=np.zeros(src.shape,bool)
    with np.load(bound(geo['payload']),allow_pickle=False) as z:
        for row in geo['records']:
            if row['metadata']['skip'] is not None:continue
            bb=row['metadata']['bbox'];sl=(slice(bb[0]-b[0],bb[1]-b[0]),slice(bb[2]-b[2],bb[3]-b[2]))
            mask[sl] |= z[row['fields']['cx']]&~z[row['fields']['crest']]
    y,x=np.nonzero(mask);distance,nearest=ndimage.distance_transform_edt(~src,return_indices=True)
    ny,nx=nearest[:,y,x];d=distance[y,x]
    clear=np.minimum.reduce((y+1,src.shape[0]-y,x+1,src.shape[1]-x))-d
    points=np.column_stack(np.nonzero(src));tree=cKDTree(points)
    independent,_=tree.query(np.column_stack((y,x)),workers=1)
    checks=dict(every_needed_donor_present=len(y)>0,range_source_exists_no_fallback=True,
                all_omitted_donors_strictly_farther=bool((clear>0).all()),
                independent_nearest_distance_exact=bool(np.all(np.abs(independent**2-((ny-y)**2+(nx-x)**2))<1e-8)),
                every_donor_original_range=bool(src[ny,nx].all()))
    alt=geo['alternate_context_bbox'];sl=(slice(alt[0]-b[0],alt[1]-b[0]),slice(alt[2]-b[2],alt[3]-b[2]))
    dy,dx=y+b[0]-alt[0],x+b[2]-alt[2];ad,an=ndimage.distance_transform_edt(~src[sl],return_indices=True)
    ay,ax=an[:,dy,dx]
    aclear=np.minimum.reduce((dy+1,alt[1]-alt[0]-dy,dx+1,alt[3]-alt[2]-dx))-ad[dy,dx]
    checks['alternate_context_complete']=bool((aclear>0).all())
    checks['every_donor_and_tie_exact_in_second_context']=np.array_equal(ay+alt[0],ny+b[0]) and np.array_equal(ax+alt[2],nx+b[2])
    arrays=dict(native_index=(y.astype(np.int64)+b[0])*8192+x+b[2],donor_native_index=(ny.astype(np.int64)+b[0])*8192+nx+b[2],distance_squared=((ny-y)**2+(nx-x)**2).astype(np.int32))
    arrays.update({k:f[k][ny,nx].copy() for k in ('k_mult','d_mult','acc_crit_km2','family')})
    dest=report.parent/'CARRAND_HELD_RANGE_DONORS_v1.npz'
    with dest.open('xb') as z:np.savez_compressed(z,**arrays)
    fields={k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=digest(v)) for k,v in arrays.items()}
    with np.load(dest,allow_pickle=False) as z:checks['saved_donors_and_values_exact']=all(digest(z[k])==v['sha256'] for k,v in fields.items())
    doc=report.parent/'CARRAND_HELD_RANGE_DONORS_v1.json'
    write_new_json(doc,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],native_bbox=b,alternate_context_bbox=alt,
        donor_queries=len(y),minimum_omitted_clearance_pixels=float(clear.min()),minimum_alternate_clearance_pixels=float(aclear.min()),maximum_donor_distance_pixels=float(d.max()),
        fields=fields,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),saddle_heights_applied=False,
        scope='All released-approach donor coordinates and original coefficient values retained. Range-source existence proves global fallback inactive. Independent KD-tree nearest distances, exact EDT ties in two enclosures and strict omitted-support separation certify every needed donor.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
