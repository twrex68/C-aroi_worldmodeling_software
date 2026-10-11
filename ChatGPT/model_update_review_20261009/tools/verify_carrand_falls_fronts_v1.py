"""Independent front geometry, scalar support and authority checks."""
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import ndimage as ndi
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_front_review_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()};checks={}
    checks['input_hashes']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    r=load_json(paths['fronts']);falls=load_json(paths['falls']);box=falls['falls']['registered_bbox'];p=ROOT/r['payload']['path'];checks['payload_hash']=file_identity(p)['sha256']==r['payload']['sha256']
    with np.load(p,allow_pickle=False) as a:pack={k:a[k] for k in a.files}
    wet=pack['wet'];z=pack['potential'];up=pack['incoming_port'];down=pack['outgoing_port'];cy,cx=pack['fine_origin_native_yx'];dy,dx=pack['fine_step_native_yx'];oy,ox=falls['patch']['native_origin_yx']
    with np.load(paths['patch'],allow_pickle=False) as a:original=a['wet_after']
    yy=cy+np.arange(wet.shape[0])*dy;xx=cx+np.arange(wet.shape[1])*dx;expected=original[np.floor(yy[:,None]+.5).astype(int)-oy,np.floor(xx[None,:]+.5).astype(int)-ox]
    checks['unchanged_native_water']=np.array_equal(wet,expected)
    checks['connected_open_domain']=ndi.label(wet,ndi.generate_binary_structure(2,1))[1]==1 and np.all(wet[up|down]) and not np.any(up&down)
    checks['opposed_openings_exact']=np.all(z[up]==0) and np.all(z[down]==1) and np.isfinite(z[wet]).all() and z[wet].min()>=-1e-8 and z[wet].max()<=1+1e-8
    world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform;R=world.planet.radius_m
    def length(a,b):
        la=np.radians(t[3]+t[4]*a[...,1]+t[5]*a[...,0]);lb=np.radians(t[3]+t[4]*b[...,1]+t[5]*b[...,0]);dl=np.radians(t[1]*(b[...,1]-a[...,1])+t[2]*(b[...,0]-a[...,0]));v=np.sin((lb-la)/2)**2+np.cos(la)*np.cos(lb)*np.sin(dl/2)**2
        return 2*R*np.arctan2(np.sqrt(v),np.sqrt(np.maximum(0,1-v)))/1000
    fronts=[];previous=0.
    for row,old in zip(r['fronts'],falls['falls']['steps']):
        fid=row['id'];s=pack[fid+'_segments_native_yx'];ends=Counter(tuple(p) for p in np.round(s.reshape(-1,2),8));endpoints=np.array([p for p,n in ends.items() if n==1]);curve_length=float(length(s[:,0],s[:,1]).sum());span=float(length(endpoints[0],endpoints[1])) if len(endpoints)==2 else None
        checks[fid+'_exact_centre_station_and_nominal_drop']=all(row[k]==old[k] for k in old)
        checks[fid+'_ordered']=previous<row['layout_scalar']<1;previous=row['layout_scalar']
        checks[fid+'_single_two_ended_curve']=len(endpoints)==2 and max(ends.values())==2
        checks[fid+'_independent_length']=abs(curve_length-row['total_wet_front_length_km'])<1e-7
        checks[fid+'_inside_box']=np.all((s[:,:,0]>=box['y0'])&(s[:,:,0]<=box['y1'])&(s[:,:,1]>=box['x0'])&(s[:,:,1]<=box['x1']))
        # All segment midpoints lie on the retained native wet footprint.
        mid=s.mean(axis=1);mi=np.floor(mid+.5).astype(int);checks[fid+'_entire_curve_over_open_water']=np.all(original[mi[:,0]-oy,mi[:,1]-ox])
        # At each end the curve should approach a dry bank within one fine cell.
        distances=[]
        for p in endpoints:
            iy=int(round((p[0]-cy)/dy));ix=int(round((p[1]-cx)/dx));near=wet[max(0,iy-2):iy+3,max(0,ix-2):ix+3];distances.append(bool(np.any(~near)))
        checks[fid+'_ends_meet_banks_at_grid_resolution']=all(distances)
        fronts.append(dict(id=fid,curved_front_length_km=curve_length,straight_endpoint_span_km=span,endpoints_native_yx=endpoints.tolist()))
    checks['old_width_not_silently_superseded']=not r['physical_width_approved'] and not r['terrain_adopted']
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},fronts=fronts,scope='Geometric candidate and complete wet-front support. Not physical width approval, falls hydraulics, bed or terrain acceptance.'))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
