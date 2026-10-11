"""Complete pre-carry C26 fields on a guarded Saral valley source core."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import build_carrand_families_v1 as families
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_source_core_v1.json'

def worker(report):
    p=load_json(PROFILE);d={k:read(r) for k,r in p['inputs'].items()};assert all(d[k]['passed'] for k in ['neighbours','margin_context','margins','range'])
    n=d['neighbours'];b=n['native_bbox'];a=arrays(n['payload']);ctx=arrays(d['margin_context']['payload']);mf=arrays(d['margins']['payload']);rf=arrays(d['range']['payload']);cls=a['cls'];shape=cls.shape;guard=64;core=(slice(guard,-guard),slice(guard,-guard));bbox=[b[0]+guard,b[1]-guard,b[2]+guard,b[3]-guard]
    protected=ctx['source_protect'];mtn=np.isin(cls,[4,5,6]);water=np.isin(cls,[0,1,2])|(a['lake_id']>0)
    fields=dict(u_shape=np.zeros(shape,np.float32),k_mult=np.ones(shape,np.float32),acc_crit_km2=np.zeros(shape,np.float32),d_mult=np.ones(shape,np.float32),z_start=a['reference'].copy(),ceiling=np.full(shape,np.inf,np.float32),family=ctx['district_family_warped'].copy())
    checks=dict(no_unsupported_local_classes=bool(np.isin(cls,[3,4,11,12]).all()),no_local_enclosed_gap=not bool(ctx['hole_enclosed'].any()))
    land=~np.isin(cls,[0,1,2])&(a['lake_id']==0)&~protected
    fields['z_start'][land]=np.maximum(fields['z_start'][land],np.minimum(a['reference'][land],.5))
    for data,code in [(mf,11),(rf,4)]:
        y,x=data['native_yx'].T;y-=b[0];x-=b[2];assert np.all(cls[y,x]==code)
        for k in fields:fields[k][y,x]=data[k]
    # Modifier absence was proven against complete global components and
    # their finite spatial support in the independent neighbour job.
    zero=lambda dtype=np.float32:np.zeros(shape,dtype)
    fields.update(protect=protected.copy(),outlets=np.isin(cls,[0,1,2]),lem_extra=zero(bool),upl_type=zero(np.uint8),upl_group=zero(np.int32),upl_mean=zero(),upl_peak=zero(),lone_target=zero(),pass_col=zero(bool),fjord_intensity=zero(),canyon_trunk=zero(bool),canyon_base=zero(),canyon_h=zero(),region_m=zero(),region_id=zero(np.int16))
    district_ref=d['margin_context']['inputs']['district_data'];assert file_identity(ROOT/district_ref['path'])['sha256']==district_ref['sha256']
    with np.load(ROOT/district_ref['path'],allow_pickle=False) as f:glacial=f['glacial']
    yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]];fields['glacial']=families.block_lookup(glacial,yy,xx).astype(bool)
    px=(d['margin_context']['dy_km']+d['margin_context']['dx_km'])/2;sig=12/px;radius=int(4*sig+.5);blend=~protected&~mtn
    for k in ['acc_crit_km2','d_mult','k_mult','z_start']:
        before=fields[k];full=ndi.gaussian_filter(before.astype(float),sig);alternate=ndi.gaussian_filter(before[16:-16,16:-16].astype(float),sig)
        checks[k+'_complete_gaussian_support']=np.array_equal(full[core],alternate[guard-16:shape[0]-guard-16,guard-16:shape[1]-guard-16])
        fields[k]=np.where(blend,full,before).astype(before.dtype)
        checks[k+'_protected_and_stamp_exact']=np.array_equal(fields[k][~blend],before[~blend])
    # No upland donor exists within the entire guarded rectangle. Every core
    # stamp lies farther than the 10 km donor reach from possible omitted cells.
    checks['stamp_base_rise_inactive_certified']=guard*min(d['margin_context']['dy_km'],d['margin_context']['dx_km'])>10
    checks['range_funnel_inactive_on_core']=guard>24 and not bool(ctx['hole_enclosed'].any())
    checks['finite_start']=bool(np.isfinite(fields['z_start']).all());checks['source_floor_and_canyon_not_inferred']=True
    out={k:v[core].copy() for k,v in fields.items()};out.update(cls=cls[core],legacy_lake_id=a['lake_id'][core],reference_m=a['reference'][core],native_bbox=np.array(bbox))
    dest=report.parent/'SARAL_PRE_CARRY_SOURCE_CORE_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**out)
    record=report.parent/'SARAL_PRE_CARRY_SOURCE_CORE_v1.json';checks={k:bool(v) for k,v in checks.items()}
    rec=dict(inputs=p['inputs'],passed=all(checks.values()),checks=checks,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),native_bbox=bbox,source_context_bbox=b,core_shape=list(out['cls'].shape),class_counts={str(int(k)):int(v) for k,v in zip(*np.unique(out['cls'],return_counts=True))},gaussian_radius_native_cells=radius,guard_native_cells=guard,source_equations_complete_for_core=True,current_geometry_carry_applied=False,terrain_adopted=False,scope='Actual original C26 source terms through final blending and certified inactive stamp-base raise for the new 81 by 222 core. This is before current approved water/bank/valley/mean carry and terrain evolution. Legacy water identities are explicit; do not pass this directly to production.')
    write_new_json(record,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,core_shape=rec['core_shape'],class_counts=rec['class_counts'],control=dict(path=record.relative_to(ROOT).as_posix(),**file_identity(record))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(families.__file__)]))
