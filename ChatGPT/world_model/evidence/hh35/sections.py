"""Inspect taper and actual GIS cross-sections from the heads to the main 19/63 hill valleys."""
import os
from pathlib import Path
import numpy as np
import rasterio
from scipy import ndimage
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.wa33.common import POLICY,dispatch,write

HERE=Path(__file__).resolve().parent


def percent(values):
    arr=np.asarray(values,dtype=float);arr=arr[np.isfinite(arr)]
    return None if not len(arr) else np.percentile(arr,[10,50,90]).tolist()


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    pub=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1]);store=Path(load_json(POLICY)['destination'])
    manifest=load_json(store/pub['release']['manifest'])
    get=lambda s:next(store/k for k in manifest['files'] if k.endswith(s))
    file=get('/curved-tributary-bed-grades.npz')
    with np.load(file) as f:
        A=f['start_native_yx'];B=f['end_native_yx'];at=f['start_hydrology'];end=f['end_hydrology']
    with np.load(get('/terrain-and-drainage.npz')) as f:
        p=f['coords'];signed=f['ruled'];h,w=f['subdivision'];lat,lon,dy,dx=map(float,(f['lat'],f['lon'],f['dy'],f['dx']))
    floor=p[signed].min(axis=0)-3;high=p[signed].max(axis=0)+4;low=p.min(axis=0);div=np.array([h,w])
    declared.require_inside('lp',[*floor.tolist(),*high.tolist()],root=Path(os.environ['CEAROI_ROOT']))
    top=(floor-low)*div;size=(high-floor)*div
    with rasterio.open(store/pub['vrt']) as ds:
        z=ds.read(1,window=Window(int(top[1]),int(top[0]),int(size[1]),int(size[0])))
    mask=np.zeros(high-floor,bool)
    mask[tuple((p[signed]-floor).T)]=True
    ns=10512.070*np.radians(dy*h);obs=[];offsets=np.arange(-1.1,1.1001,.025)
    center=(A+B)*.5;right=(at+end)*.5;direction=B-A
    signed_bounds=((center>floor)&(center<high-1)).all(axis=1)
    for k in np.flatnonzero(signed_bounds):
        c=center[k];cc=np.floor(c+.5).astype(int)-floor
        if not mask[tuple(cc)]:continue
        area,dist,developed,half,incision=right[k]
        ew=10512.070*np.cos(np.radians(lat-c[0]*h*dy))*np.radians(dx*w)
        tangent=direction[k]*[ns,ew];tangent/=np.linalg.norm(tangent)
        normal=tangent[::-1]*[1.,-1.]
        yx=c+offsets[:,None]*normal/[ns,ew]
        cells=np.floor(yx+.5).astype(int)-floor
        if not mask[tuple(cells.T)].all():continue
        fine=(yx-floor+.5)*div-.5
        section=ndimage.map_coordinates(z,fine.T,order=1,mode='constant',cval=np.nan)
        if not np.isfinite(section).all():continue
        left=np.mean(section[:9]);rightbank=np.mean(section[-9:])
        profile=section-np.interp(offsets,[-1.,1.],[left,rightbank],left=left,right=rightbank)
        middle=np.where(np.abs(offsets)<.075001)[0]
        ci=middle[np.argmin(profile[middle])]
        depth=max(0.,float(-profile[ci]))
        halfdepth=profile[ci]/2.
        left_high=np.where(profile[:ci]>=halfdepth)[0];right_high=np.where(profile[ci+1:]>=halfdepth)[0]
        width=np.nan
        # An identifiable central trough has both banks and a two-metre relief signal.
        if depth>=2.0 and len(left_high) and len(right_high):
            l=left_high[-1];r=ci+1+right_high[0]
            x0=offsets[l]+.025*(halfdepth-profile[l])/(profile[l+1]-profile[l]+1.e-12)
            x1=offsets[r-1]+.025*(halfdepth-profile[r-1])/(profile[r]-profile[r-1]+1.e-12)
            width=max(0.,(x1-x0)*1000.)
        obs.append([area,dist,developed,half*1000.,incision,depth,width])
    v=np.asarray(obs);head=(v[:,1]<.35);foot=(v[:,1]>=2.)&(v[:,1]<4.)
    small=(v[:,2]>.9)&(v[:,0]<15.);medium=(v[:,2]>.9)&(v[:,0]>=15.)&(v[:,0]<75.);large=(v[:,2]>.9)&(v[:,0]>=75.)
    methods={}
    for key,q in [('heads_first_350m',head),('two_to_four_km_from_head',foot),('developed_under_15_km2',small),
                  ('developed_15_to_75_km2',medium),('developed_over_75_km2',large)]:
        selected=v[q]
        assert len(selected)>20,(key,len(selected))
        methods[key]=dict(sections=len(selected),area_km2=percent(selected[:,0]),modeled_half_width_m=percent(selected[:,3]),
              modeled_incision_m=percent(selected[:,4]),actual_detrended_relief_m=percent(selected[:,5]),
              physical_sections_with_paired_banks=int(np.isfinite(selected[:,6]).sum()),actual_half_depth_width_m=percent(selected[:,6]))
    write(args.out/'SECTIONS.json',dict(status='PASS',published=pub['vrt'],control=file_identity(file),owned_hill_samples=pub['signed_fine_samples'],
        method='25 m spacing on 2.2 km cross-sections of the actual 50 m GIS. Remove cross-slope from 200 m shoulders on each side. Use the lowest ground within 75 m of the guide. Width needs two measurable banks and at least 2 m of relief. Ranges are P10, median and P90. Neighbouring fine cross-sections share land.',
        measured=methods,sections=len(v)))
if __name__=='__main__':dispatch(main)
