"""Independent island mean, registration, shore and open-channel checks."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/carrand_break_island_review_v2.json'

def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    design=load_json(paths['islands']);registration=load_json(paths['registration']);record=load_json(paths['map_record']);world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    p=ROOT/design['payload']['path']
    if file_identity(p)['sha256']!=design['payload']['sha256']:raise ValueError('Payload')
    with np.load(p,allow_pickle=False) as a:pack={k:a[k] for k in a.files}
    with np.load(paths['patch'],allow_pickle=False) as a:wet=a['wet_after']
    source_origin=np.array([1180,3400]);lat0,lon0=np.radians(record['projection']['origin_lat_lon_deg']);R=record['projection']['planet_radius_km'];sl,cl=np.sin(lat0),np.cos(lat0)
    def original_water(e,n):
        rho=np.hypot(e,n);c=rho/R;nr=np.divide(n,rho,out=np.zeros_like(rho),where=rho>0);er=np.divide(e,rho,out=np.zeros_like(rho),where=rho>0)
        lat=np.arcsin(np.cos(c)*sl+nr*np.sin(c)*cl);lon=lon0+np.arctan2(er*np.sin(c),cl*np.cos(c)-nr*sl*np.sin(c))
        # LP transform is axis-aligned; refuse silent use on a rotated frame.
        if t[2]!=0 or t[4]!=0:raise ValueError('Unexpected rotated source')
        y=np.rint((np.degrees(lat)-t[3])/t[5]).astype(int)-source_origin[0];x=np.rint((np.degrees(lon)-t[0])/t[1]).astype(int)-source_origin[1]
        return wet[y,x]
    checks={};measurements=[]
    for r,source in zip(design['islands'],registration['islands']):
        ident=r['id'];m=pack[ident+'_land'];z=pack[ident+'_terrain_m'];d=r['grid_step_km'];lo=np.array(r['native_grid_origin_east_north_km']);E,N=np.meshgrid(lo[0]+(np.arange(m.shape[1])+.5)*d,lo[1]+(np.arange(m.shape[0])+.5)*d)
        weights=d*d*np.sinc(np.hypot(E,N)/(R*np.pi));area=weights[m].sum();mean=np.average(z[m]-r['upstream_water_datum_m'],weights=weights[m]);allowed=original_water(E,N);edge=ndi.binary_dilation(m)&~m
        checks[ident+'_height_mean_recomputed']=abs(mean-r['target_mean_above_upstream_m'])<1e-8
        checks[ident+'_area_within_4_percent_of_sketch']=abs(area/source['general_area_km2']-1)<.04
        checks[ident+'_one_island_no_lake_holes']=ndi.label(m)[1]==1 and np.array_equal(ndi.binary_fill_holes(m),m)
        checks[ident+'_not_attached_to_existing_land']=bool(np.all(allowed[m|edge]))
        checks[ident+'_dry_over_local_water']=bool(np.all(z[m]>=pack[ident+'_water_before_island_m'][m]-1e-4))
        checks[ident+'_grid_is_not_clipped']=not (m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any())
        kind=np.array(r['coast_kind']);coasttop=np.array(r['coast_top_m']);water=np.array(r['coast_receiving_water_m']);bed=np.array(r['coast_toe_bed_m'])
        checks[ident+'_beach_water_exact']=np.array_equal(coasttop[kind==1],water[kind==1]) and np.any(kind==1)
        checks[ident+'_cliffs_terminate_at_lower_bed']=np.all(coasttop[kind==3]>water[kind==3]) and np.all(coasttop[kind==3]>bed[kind==3]) and np.any(kind==3)
        beaches=r['shore_beach_length_fraction'];checks[ident+'_beaches_favour_upstream']=beaches['upstream']>beaches['flanks'] and beaches['upstream']>beaches['downstream']
        measurements.append(dict(id=ident,area_km2=float(area),mean_m=float(mean),bank_contact_cells=int((edge&~allowed).sum()),shore_beach_fractions=beaches))
    # Global topology at the finest island grid (25 m), processed in strips.
    # The retained 100 m diagnostic aliased a narrow bay into an isolated cell;
    # coarse consumers need fractional treatment, not that point-sampled mask.
    res=.025;east=np.arange(-15+res/2,55,res);north=np.arange(-65+res/2,65,res)
    old=np.empty((len(north),len(east)),bool)
    for start in range(0,len(north),32):
        E,N=np.meshgrid(east,north[start:start+32]);old[start:start+32]=original_water(E,N)
    oldlabels,on=ndi.label(old);del oldlabels
    new=old.copy();ids=np.zeros(old.shape,np.uint8)
    for number,r in enumerate(design['islands'],1):
        lo=r['native_grid_origin_east_north_km'];d=r['grid_step_km'];mask=pack[r['id']+'_land'];high=np.array(lo)+np.array(mask.shape[::-1])*d
        x0=max(0,int(np.floor((lo[0]+15)/res)));x1=min(len(east),int(np.ceil((high[0]+15)/res)));y0=max(0,int(np.floor((lo[1]+65)/res)));y1=min(len(north),int(np.ceil((high[1]+65)/res)))
        E,N=np.meshgrid(east[x0:x1],north[y0:y1]);x=np.floor((E-lo[0])/d).astype(int);y=np.floor((N-lo[1])/d).astype(int);valid=(x>=0)&(y>=0)&(x<mask.shape[1])&(y<mask.shape[0]);hit=np.zeros(E.shape,bool);hit[valid]=mask[y[valid],x[valid]]
        view=ids[y0:y1,x0:x1];checks[r['id']+'_does_not_overlap_another_island']=not np.any(view[hit]>0);view[hit]=number;new[y0:y1,x0:x1][hit]=False
    labels,n=ndi.label(new);water_after=n
    checks['open_water_component_count_unchanged']=n==on==1
    checks['all_water_inlet_to_estuary_connected']=set(labels[new[:,0],0])==set(labels[-1,new[-1,:]]) and len(set(labels[new[:,0],0]))==1 and 0 not in set(labels[new[:,0],0])
    checks['all_ten_islands_visible_at_25m']=set(np.unique(ids))==set(range(11))
    largest=design['islands'][0];m=pack[largest['id']+'_land'];z=pack[largest['id']+'_terrain_m']-largest['upstream_water_datum_m'];threshold=.72*min(p['above_upstream_water_m'] for p in largest['mountains']);peakmask=m&(z>threshold);lab,n=ndi.label(peakmask);counts=np.bincount(lab.ravel());peaks=sum(counts[1:]*largest['grid_step_km']**2>.15)
    checks['largest_has_two_separate_mountain_masses']=len(largest['mountains'])==2 and peaks==2
    checks['base_files_unchanged']=all(file_identity(p)['sha256']==cfg['inputs'][k]['sha256'] for k,p in paths.items())
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},independent_check_count=len(checks),islands=measurements,water_components_before=on,water_components_after=int(water_after),largest_separate_mountain_masses=int(peaks),topology_check_resolution_km=.025,scope='Independent candidate verification only. No currents, discharge or final terrain adoption.'))

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
