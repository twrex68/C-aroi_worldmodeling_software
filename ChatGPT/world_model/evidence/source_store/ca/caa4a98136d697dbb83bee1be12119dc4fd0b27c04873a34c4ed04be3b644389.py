"""Independent full-component summit reductions with rectangular taper geometry."""
import faulthandler
faulthandler.enable(all_threads=True)
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from build_carrand_contact_fjord_fields_v1 import constants
import carrand_fjord_sparse_v1 as sparse
import carrand_fjord_source_v1 as geometry
PROFILE=PKG/'profiles/carrand_fjord_lone_targets_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);doc=read(cfg['inputs']['candidate']);actual=arrays(doc['payload']);raw=read(cfg['inputs']['raw_stamps']);rows=raw['stamps']['lone']['components']['records'];a=arrays(raw['stamps']['lone']['payload'])
    h,w=support['native_shape'];idx=a['native_index'];lab=a['stamp_label'];yy,xx=np.divmod(idx,w);ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    nonreg=sparse.packed(support,'nonregion_land');region=sparse.packed(support,'region');gy,gx=geometry.metric_rows(paths['transform'],paths['erosion_metric'],[h,w]);g=read(cfg['inputs']['provinces']);dy,dx=g['dy_km'],g['dx_km']
    hy=int(np.ceil(150/dy))+3;hx=int(np.ceil(150/dx))+3;curve=PchipInterpolator([0.,1./3.,1.],constants(paths['source'])['FJ_PEAK'])
    target=[];peaks=[];local=[];contacts=[]
    for r in rows:
        own=lab==r['label'];y,x=yy[own],xx[own];inside=((region[y,x//8]>>(x%8))&1).astype(bool);peak=float(ref[y,x].max());v=0.
        if inside.any():
            b=r['bbox'];context=[max(0,b[0]-hy),min(h,b[1]+hy),max(0,b[2]-hx),min(w,b[3]+hx)]
            mask=sparse.crop(nonreg,context,w);ly,lx=y[inside]-context[0],x[inside]-context[2]
            if mask.any():
                d=ndi.distance_transform_edt(~mask,sampling=(dy,dx));s=np.clip(d[ly,lx]/150,0.,1.);weight=(s*s*(3.-2.*s)).astype(np.float32)
            else:weight=np.ones(int(inside.sum()),np.float32)
            t=geometry.coordinate_t(support['axis'],gy,gx,b)[y[inside]-b[0],x[inside]-b[2]]
            v=float(np.max(weight*curve(np.abs(t)).astype(np.float32)))
        peaks.append(peak);local.append(v);target.append(max(peak,v));contacts.append(int(inside.sum()))
    target=np.asarray(target,np.float32);peaks=np.asarray(peaks,np.float32);local=np.asarray(local,np.float32);contacts=np.asarray(contacts,np.int32)
    checks=dict(all_component_ids_exact=np.array_equal(actual['component_id'],np.arange(1,253)),
        all_original_full_component_peaks_exact=np.array_equal(actual['reference_peak_m'],peaks),
        all_original_district_contacts_exact=np.array_equal(actual['region_contact_cells'],contacts),
        all_rectangular_local_fjord_peaks_exact=np.array_equal(actual['maximum_local_fjord_peak_m'],local),
        all_full_component_targets_exact=np.array_equal(actual['target_peak_m'],target),
        all_noncontact_summits_unchanged=np.array_equal(target[contacts==0],peaks[contacts==0]),
        source_no_lowering_exact=bool((target>=peaks).all()),
        actual_source_raised_count_exact=int((target>peaks+1.).sum())==doc['raised_over_one_metre_components'])
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_FJORD_LONE_TARGETS_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,components=252,region_contact_cells=int(contacts.sum()),changed_component_table_rows=np.flatnonzero(target>peaks).astype(int).tolist(),
        changed_component_ids=(np.flatnonzero(target>peaks)+1).tolist(),maximum_increment_m=float((target-peaks).max()),
        scope='Every original lone component independently reduced from the source reference array; physical taper and axis evaluated in complete component rectangles with certified 150 km context. Targets apply to complete components, never a clipped district subset.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    cfg=load_json(PROFILE);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    manifest=load_json(ROOT/r['path']);extra=[]
    for row in manifest['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(extra)))
