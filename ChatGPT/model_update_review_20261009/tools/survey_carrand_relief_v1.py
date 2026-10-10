"""Read-only topographic support for the four-lake Carrand design."""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
import inventory_carrand_v4 as inv
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json

PROFILE=PKG/'profiles/carrand_relief_survey_v1.json'


def read_crop(path,bbox):
    y0,y1,x0,x1=bbox
    with path.open('rb') as stream:
        shape,dtype=inv.npy_header(stream,np); offset=stream.tell()
        z=np.empty((y1-y0,x1-x0),np.float32)
        for row in range(y1-y0):
            stream.seek(offset+((row+y0)*shape[1]+x0)*dtype.itemsize)
            z[row]=np.frombuffer(stream.read((x1-x0)*dtype.itemsize),dtype=dtype)
    if not np.isfinite(z).all(): raise ValueError('Nonfinite terrain')
    return z


def stats(values):
    if not len(values): return {'count':0}
    return dict(count=int(len(values)),minimum_m=float(values.min()),mean_m=float(np.mean(values,dtype=np.float64)),
                p10_p25_p50_p75_p90_p95_m=np.percentile(values,[10,25,50,75,90,95]).tolist(),maximum_m=float(values.max()))


def worker(report):
    cfg=load_json(PROFILE); paths={k:ROOT/cfg[k] for k in ('mask','crop','terrain','raise_mask','approval','control_receipt','geometry_profile')}
    identities={k:{'path':str(p),**file_identity(p)} for k,p in paths.items()}
    for k in ('mask','crop','terrain','raise_mask'):
        if identities[k]['sha256']!=cfg[k+'_sha256']: raise ValueError('Input identity '+k)
    approval=load_json(paths['approval'])
    for k in ('plate','control'):
        p=ROOT/approval[k]['path']
        if file_identity(p)['sha256']!=approval[k]['sha256']: raise ValueError('Approved layout identity')
        identities['approved_'+k]={'path':str(p),**file_identity(p)}
    if not approval['approved']: raise ValueError('Approval absent')
    bbox=cfg['crop_bbox_y0_y1_x0_x1']; y0,y1,x0,x1=bbox
    with np.load(paths['mask'],allow_pickle=False) as a: mask=a['water_feature_id']
    with np.load(paths['crop'],allow_pickle=False) as a: cls=a['cls']; land=a['land_final']
    z=read_crop(paths['terrain'],bbox)
    raised=np.zeros(mask.shape,bool)
    r=np.load(paths['raise_mask'],allow_pickle=False)
    raised[1150-y0:3424-y0,:]=r[:,x0-2088:x1-2088]; del r
    dry=(land>0)&~np.isin(cls,(0,1,2,3))&(mask==0)
    records=[]; structure=np.ones((3,3),bool)
    for code,name in ((1,'Carrand'),(2,'Wuran'),(3,'Osul'),(4,'Saral')):
        body=mask==code
        ring=ndi.binary_dilation(body,structure,iterations=cfg['ring_native_cells'])&dry
        edge=ndi.binary_dilation(body,structure,iterations=1)&dry
        raw=z[ring]; corrected=np.where(raised[ring],np.maximum(raw,cfg['proposed_plain_floor_m']),raw)
        candidate=max(cfg['minimum_lake_m'],float(corrected.mean(dtype=np.float64))-cfg['lake_below_ring_mean_m'])
        edge_z=z[edge]; edge_post=np.where(raised[edge],np.maximum(edge_z,cfg['proposed_plain_floor_m']),edge_z)
        plains=ring&(cls==12)
        records.append(dict(code=code,name=name,old_surface=stats(z[body]),ring=stats(raw),
            ring_class_counts={str(int(k)):int(n) for k,n in zip(*np.unique(cls[ring],return_counts=True))},
            plain_class12_ring=stats(z[plains]),shore=stats(edge_z),ring_inside_raise_cells=int((ring&raised).sum()),
            ring_after_floor_only=stats(corrected),diagnostic_R12_surface_m=candidate,
            shore_after_floor_only=stats(edge_post),shore_below_diagnostic_surface_cells=int((edge_post<candidate).sum()),
            maximum_shore_deficit_m=float(np.maximum(0,candidate-edge_post).max()),
            diagnostic_note='Not a selected surface: R12 mean minus 35 with R139 floor; shoreline reconciliation and connection grades not applied.'))
    world,frame=inv.geometry(load_json(paths['geometry_profile']))
    control=load_json(paths['control_receipt'])['result']['control']['metadata']['r138_falls_create']
    def point(y,x):
        iy,ix=int(round(y))-y0,int(round(x))-x0
        t=frame.transform
        return dict(native_yx=[float(y),float(x)],class_id=int(cls[iy,ix]),land=bool(land[iy,ix]),
                    feature_code=int(mask[iy,ix]),baseline_m=float(z[iy,ix]),in_raise=bool(raised[iy,ix]),
                    lat_lon=[t[3]+t[4]*x+t[5]*y,t[0]+t[1]*x+t[2]*y])
    old_course=[[p['y'],p['x']] for p in control['course_native']]
    falls_points=[point(*p) for p in old_course]
    box=control['registration']['native_bbox']
    ys=slice(math.floor(box['y0'])-y0,math.ceil(box['y1'])-y0+1); xs=slice(math.floor(box['x0'])-x0,math.ceil(box['x1'])-x0+1)
    bcls=cls[ys,xs]; bm=mask[ys,xs]
    northern=mask==5; yn,xn=np.nonzero(northern)
    gaps=[]
    for p in old_course:
        # Metric nearest northern-network cell, using the actual latitude of the site.
        dy=inv.length_km([p,[p[0]+1,p[1]]],world,frame); dx=inv.length_km([p,[p[0],p[1]+1]],world,frame)
        idx=np.argmin(((yn+y0-p[0])*dy)**2+((xn+x0-p[1])*dx)**2)
        q=[int(yn[idx]+y0),int(xn[idx]+x0)]
        gaps.append(dict(site=point(*p),nearest_network=point(*q),separation_km=inv.length_km([p,q],world,frame)))
    layout=load_json(ROOT/approval['control']['path'])
    main=next(f for f in layout['features'] if f['id']=='saral.main')
    # Report the key name explicitly instead of guessing its coordinate convention.
    coord_key=next(k for k in main if k.startswith('course'))
    line=np.array(main[coord_key],float)
    samples=[]
    for idx in np.linspace(0,len(line)-1,65).round().astype(int):
        p=point(*line[idx]); p['chainage_km']=inv.length_km(line[:idx+1],world,frame); samples.append(p)
    # Save a small northern source-view crop for a subsequent proposal, unchanged terrain.
    out=report.with_name('northern_source_view.npz'); sy=slice(1180-y0,2160-y0); sx=slice(3400-x0,4680-x0)
    with out.open('xb') as stream:
        np.savez_compressed(stream,water_feature_id=mask[sy,sx],cls=cls[sy,sx],land_final=land[sy,sx],baseline_z=z[sy,sx],
                            _meta=np.array('F80 source context only, native origin [1180,3400]; no terrain modification.'))
    for k,p in paths.items():
        if file_identity(p)['sha256']!=identities[k]['sha256']: raise ValueError('Input changed '+k)
    write_new_json(report,dict(schema='carrand-relief-survey-v1',passed=True,solve_ready=False,
        _meta='Read-only F80 ring/shore survey; proposed floor diagnostic only. Approved Saral geometry unchanged.',identities=identities,
        lakes=records,falls=dict(registered_bbox=box,old_course_points=falls_points,old_course_length_km=inv.length_km(old_course,world,frame),
            bbox_class_counts={str(int(k)):int(n) for k,n in zip(*np.unique(bcls,return_counts=True))},
            bbox_feature_counts={str(int(k)):int(n) for k,n in zip(*np.unique(bm,return_counts=True))},nearest_network=gaps),
        saral_main_samples=samples,artifacts={out.name:file_identity(out)},
        scope='No new elevations, beds, widths, flow directions or source producer changes are adopted by this measurement.'))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
