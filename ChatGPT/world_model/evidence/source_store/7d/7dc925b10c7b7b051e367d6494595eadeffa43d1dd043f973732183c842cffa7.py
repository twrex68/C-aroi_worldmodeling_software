"""Native water openings and terrain context for physical basin integration."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import build_carrand_families_v1 as families

PROFILE=PKG/'profiles/carrand_basin_context_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed '+k)
    partition=load_json(paths['partition']);a=families.payload(partition);feature=a['feature_code'];domain=feature>0;oy,ox=a['native_origin_yx']
    with np.load(paths['source_view'],allow_pickle=False) as a:water=a['water_feature_id'];z=a['baseline_z'];cls=a['cls']
    with np.load(paths['outlet_patch'],allow_pickle=False) as a:wet=a['wet_after']
    outside,n=ndi.label(wet&~domain,np.ones((3,3),bool));adjacent=ndi.binary_dilation(domain,np.ones((3,3),bool))&~domain&wet
    parts=[]
    for label in np.unique(outside[adjacent]):
        if label==0:continue
        part=outside==label;contact=part&adjacent;yy,xx=np.nonzero(contact);codes,counts=np.unique(water[part],return_counts=True)
        parts.append(dict(component=int(label),cells=int(part.sum()),contact_cells=int(contact.sum()),contact_bbox=[int(yy.min()+oy),int(yy.max()+oy+1),int(xx.min()+ox),int(xx.max()+ox+1)],
                          water_codes={str(int(c)):int(n) for c,n in zip(codes,counts)},touches_crop_edge=bool(part[0].any() or part[-1].any() or part[:,0].any() or part[:,-1].any())))
    falls=load_json(paths['falls']);points=np.array(falls['falls']['course_native_yx']);iy=np.rint(points[:,0]).astype(int)-oy;ix=np.rint(points[:,1]).astype(int)-ox
    course=[]
    for j in (0,len(points)//4,len(points)//2,3*len(points)//4,len(points)-1):
        course.append(dict(index=j,native_yx=points[j].tolist(),in_domain=bool(domain[iy[j],ix[j]]),wet=bool(wet[iy[j],ix[j]]),outside_component=int(outside[iy[j],ix[j]])))
    contexts=[]
    for row in partition['features']:
        if row['kind']!='lake basin':continue
        mask=feature==row['code'];shore=ndi.binary_dilation(mask,np.ones((3,3),bool))&~wet
        ring=ndi.binary_dilation(mask,np.ones((3,3),bool),iterations=12)&~wet
        zz=z[ring].astype(float);ss=z[shore].astype(float)
        cs,ns=np.unique(cls[ring],return_counts=True)
        contexts.append(dict(id=row['id'],code=row['code'],shore_cells=int(shore.sum()),land_ring_cells=int(ring.sum()),
                             baseline_shore_m_p10_p50_p90=np.percentile(ss,(10,50,90)).tolist(),
                             baseline_ring_m_p10_p50_p90=np.percentile(zz,(10,50,90)).tolist(),
                             baseline_ring_relief_p90_p10_m=float(np.percentile(zz,90)-np.percentile(zz,10)),
                             source_class_counts={str(int(c)):int(n) for c,n in zip(cs,ns)},
                             scope='Inherited F80 terrain context only, not finished raised C26 banks or a measured bed. Twelve native cells supply context, not an adopted approach-width rule.'))
    write_new_json(report,dict(passed=True,inputs=cfg['inputs'],water_openings=parts,falls_course_samples=course,basin_land_context=contexts,
                              scope='Read-only topology and baseline terrain context. No physical bed or receiving surface assigned.'))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
