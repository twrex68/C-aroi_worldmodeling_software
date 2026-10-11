"""Measure 2D broad-patch area-average depth on spherical sample grids."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as reader
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_broad_patch_verify_v1.json'


def worker(report):
    p=load_json(PROFILE);r=p['control'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    t=reader.SaralWidthRevision(ROOT/r['path']);a=t.data;s=a['chainage_km'];rows=[];checks={}
    for patch in t.revision['broad_patches']:
        lo,hi=patch['core_km'];i=patch['sample_vertex'];origin=t.xyz(*a['native_yx'][i]);east=t.tangent[min(i,len(t.a)-1)];north=t.normal[min(i,len(t.a)-1)]
        ids=np.flatnonzero((s>=lo)&(s<=hi));points=t.xyz(*a['native_yx'][ids].T);dot=np.clip(points@origin,-1,1);angle=np.arccos(dot);factor=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)*t.radius
        xx=(points@east)*factor;yy=(points@north)*factor;bounds=[np.floor(xx.min()-5),np.ceil(xx.max()+5),np.floor(yy.min()-5),np.ceil(yy.max()+5)];measures=[]
        for step in p['grid_steps_km']:
            x,y=np.meshgrid(np.arange(bounds[0]+step/2,bounds[1],step),np.arange(bounds[2]+step/2,bounds[3],step));x=x.ravel();y=y.ravel();rho=np.hypot(x,y);area=volume=0.;wet_count=0;minimum=np.inf;maximum=0.
            for start in range(0,len(x),8192):
                sl=slice(start,start+8192);q=rho[sl];direction=np.divide(x[sl,None]*east+y[sl,None]*north,q[:,None],out=np.zeros((len(q),3)),where=q[:,None]>0)
                xyz=np.cos(q/t.radius)[:,None]*origin+np.sin(q/t.radius)[:,None]*direction;out=t.sample_xyz(xyz);j=out['segment'];f=out['fraction'];along=s[j]*(1-f)+s[j+1]*f;use=(out['kind']==1)&(along>=lo)&(along<=hi)
                weight=step*step*1e6*np.sinc(q/(np.pi*t.radius));dep=out['water_m'][use]-out['bed_m'][use]
                area+=float(weight[use].sum());volume+=float(np.sum(weight[use]*dep));wet_count+=int(use.sum())
                if len(dep):minimum=min(minimum,float(dep.min()));maximum=max(maximum,float(dep.max()))
            measures.append(dict(grid_step_m=step*1000,wet_centres=wet_count,sampled_area_km2=area/1e6,geometric_water_volume_km3=volume/1e9,area_average_depth_m=volume/area,depth_min_max_m=[minimum,maximum]))
        fine=measures[-1];coarse=measures[0];mean_change=abs(fine['area_average_depth_m']-coarse['area_average_depth_m']);area_change=abs(fine['sampled_area_km2']/coarse['sampled_area_km2']-1)*100
        checks[patch['id']+'_2d_mean_15_to_20']=bool(all(15<=m['area_average_depth_m']<=20 for m in measures))
        checks[patch['id']+'_central_depth_40_to_50']=bool(40<=fine['depth_min_max_m'][1]<=50)
        checks[patch['id']+'_refinement_mean_change_below_0_5m']=mean_change<.5
        checks[patch['id']+'_refinement_area_change_below_2percent']=area_change<2
        rows.append(dict(id=patch['id'],core_km=patch['core_km'],measurements=measures,refinement_mean_difference_m=mean_change,refinement_area_change_percent=area_change))
    write_new_json(report,dict(passed=bool(all(checks.values())),checks=checks,check_count=len(checks),patches=rows,method='250 m and 125 m midpoint sampling in a local spherical azimuthal-equidistant frame; area weights include sin(r/R)/(r/R). Core membership uses actual reader nearest-arc chainage and positive-depth water. Boundary pixels are not fractionally clipped.',threshold_standing='Mean/central-depth limits are author direction. 0.5 m depth and 2% area refinement screens are implementation diagnostics, not author rulings.',scope='Area-average depth and geometric water volume of candidate broad cores. Not discharge, hydraulic storage validation, exact clipped footprint area or completed river/bank topology.'))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,banks,original,inv]]))
