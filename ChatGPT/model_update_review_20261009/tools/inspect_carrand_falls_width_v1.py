"""Measure actual wet transects and bypasses around the accepted Falls layout."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_falls_width_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    falls=load_json(paths['falls']);box=falls['falls']['registered_bbox'];origin=falls['patch']['native_origin_yx'];oy,ox=origin
    with np.load(paths['patch'],allow_pickle=False) as a:wet=a['wet_after']
    world,frame=inv.geometry(load_json(paths['geometry']));dy=world.planet.radius_m*abs(np.deg2rad(frame.transform[5]))/1000
    head=np.rint(falls['falls']['course_native_yx'][0]).astype(int)-origin;tail=np.rint(falls['falls']['course_native_yx'][-1]).astype(int)-origin
    rows=[]
    for step in falls['falls']['steps']:
        y,x=np.rint(step['native_yx']).astype(int)-origin;lo=int(y);hi=int(y)
        while lo>0 and wet[lo-1,x]:lo-=1
        while hi+1<wet.shape[0] and wet[hi+1,x]:hi+=1
        cut=np.zeros(wet.shape,bool);a=max(lo,int(np.ceil(box['y0']))-oy);b=min(hi,int(np.floor(box['y1']))-oy);cut[a:b+1,x]=True
        remaining=wet&~cut;labels,_=ndi.label(remaining,ndi.generate_binary_structure(2,1));target=tail.copy()
        if np.array_equal(target,[y,x]):target[1]+=1
        bypass=labels[tuple(head)]>0 and labels[tuple(head)]==labels[tuple(target)]
        rows.append(dict(id=step['id'],station_native_yx=step['native_yx'],transect_native_x=int(x+ox),wet_north_edge_y=float(lo+oy-.5),wet_south_edge_y=float(hi+oy+.5),sampled_width_km=(hi-lo+1)*dy,wet_span_touches_crop_edge=lo==0 or hi==wet.shape[0]-1,north_beyond_box_km=max(0,(box['y0']-(lo+oy-.5))*dy),south_beyond_box_km=max(0,(hi+oy+.5-box['y1'])*dy),within_box_transect_has_water_bypass=bool(bypass)))
    # A design-envelope test: can water reach beyond the Falls through no cell
    # inside the author-box? This is topology only, not an assumed water level.
    outside=wet.copy();ya,yb=int(np.ceil(box['y0']))-oy,int(np.floor(box['y1']))+1-oy;xa,xb=int(np.ceil(box['x0']))-ox,int(np.floor(box['x1']))+1-ox;outside[ya:yb,xa:xb]=False
    labels,_=ndi.label(outside,ndi.generate_binary_structure(2,1));up=head.copy();up[1]=xa-1;down=tail.copy();down[1]=xb
    entire_bypass=labels[tuple(up)]>0 and labels[tuple(up)]==labels[tuple(down)]
    write_new_json(report,dict(passed=True,inputs=cfg['inputs'],transects=rows,entire_box_has_wet_bypass=bool(entire_bypass),envelope_test_upstream_native=(up+origin).tolist(),envelope_test_downstream_native=(down+origin).tolist(),scope='Actual-bank width and cardinal connectivity diagnostic. Straight N-S transects are a test, not proposed fall fronts, physical flow or finalized widths.'))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
