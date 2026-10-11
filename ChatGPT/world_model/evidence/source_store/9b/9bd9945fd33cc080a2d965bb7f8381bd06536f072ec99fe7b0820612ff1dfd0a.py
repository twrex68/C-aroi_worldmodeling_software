"""Verify all actual parent/child wet joins and sample the full accepted network."""
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_wet_network_v2 as network
import saral_width_revision_reader_v1 as mr
import saral_confluence_reader_v2 as cr
import saral_continuous_terrain_v2 as original
import saral_bank_preview_v2 as banks
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_network_composition_v2.json'

def on_course(m,s):
    old=m.data['chainage_km'];i=np.clip(np.searchsorted(old,s,side='right')-1,0,len(old)-2);f=(s-old[i])/(old[i+1]-old[i]);a=f*m.theta[i]
    return np.cos(a)[:,None]*m.a[i]+np.sin(a)[:,None]*m.tangent[i]

def batched(model,pts):
    parts=[model.sample_xyz(pts[i:i+512]) for i in range(0,len(pts),512)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    assert load_json(ROOT/p['inputs']['approval']['path'])['approved']
    main=mr.SaralWidthRevision(ROOT/p['inputs']['main']['path']);net=network.SaralWetNetwork(main,ROOT/p['inputs']['tributaries']['path']);checks={};rows=[];total=0;max_overlap=0;wet_pairs=set();problems=[]
    for k,b in enumerate(net.models[1:],1):
        row=net.rows[k];par=net.models[net.parents[k]];ident=row['id'];j=row['parent_vertex'];centre=b.xyz(*b.data['native_yx'][-1]);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(centre,east)
        half=max(.5,float(par.data['width_km'][j])*1.5);axis=np.linspace(-half,half,p['patch_pixels']);xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);direction=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);points=np.cos(rho/main.radius)[...,None]*centre+np.sin(rho/main.radius)[...,None]*direction;pts=points.reshape(-1,3)
        z=net.sample_xyz(pts);a=batched(par,pts);bb=batched(b,pts);pair=batched(cr.SaralConfluence(par,b),pts)
        count=z['wet_count'];max_overlap=max(max_overlap,int(count.max()));total+=len(pts);bad=z['unexpected_overlap']|z['multiway_overlap'];selected=(a['kind']==1)|(bb['kind']==1)
        # Only compare where this pair completely owns the sample.
        valid=selected&~bad&((z['owner']==net.parents[k])|(z['owner']==k))&((z['secondary_owner']==-1)|(z['secondary_owner']==k))
        err=max(float(np.max(abs(z[key][valid]-pair[key][valid]),initial=0)) for key in ['water_m','bed_m'])
        checks[ident+'_paired_method_exact']=err<1e-9
        checks[ident+'_caps_keep_pair_water']=bool(np.all(z['wet'][selected]))
        checks[ident+'_no_ambiguous_overlap']=not bool(bad.any())
        checks[ident+'_wet_positive_finite']=bool(np.isfinite(z['bed_m'][z['wet']]).all() and np.all(z['depth_m'][z['wet']]>0))
        end=float(b.data['chainage_km'][-1]);ss=np.linspace(0,end,int(np.ceil(end/p['along_sample_km']))+1);along=net.sample_xyz(on_course(b,ss));checks[ident+'_whole_centreline_wet']=bool(along['wet'].all() and np.isfinite(along['bed_m']).all())
        mouth=net.sample_xyz(centre[None]);checks[ident+'_parent_mouth_exact']=bool(abs(float(mouth['bed_m'][0])-float(par.data['bed_m'][j]))<1e-8 and abs(float(mouth['water_m'][0])-float(par.data['water_m'][j]))<1e-8)
        total+=len(ss);localpairs={(int(o),int(t)) for o,t in zip(z['owner'][count==2],z['secondary_owner'][count==2])};wet_pairs.update(localpairs)
        if bad.any():problems.append(dict(id=ident,ambiguous_cells=int(bad.sum())))
        water_rise=np.diff(along['water_m']);rows.append(dict(id=ident,rank=row['rank'],half_extent_km=half,spacing_m=float(axis[1]-axis[0])*1000,patch_wet_cells=int(z['wet'].sum()),pair_max_error_m=err,maximum_reference_water_rise_per_sample_m=float(max(0,water_rise.max())),reference_water_rising_samples=int((water_rise>1e-8).sum()),centreline_samples=len(ss),pair_contacts=[list(v) for v in sorted(localpairs)]))
    checks['all_77_expected_actual_pairs_sampled']=len(wet_pairs)==77 and all(net.parents[c]==a for a,c in wet_pairs)
    checks['all_78_courses_present']=len(net.models)==78
    out=report.parent/'SARAL_NETWORK_COMPOSITION_v2.json';rec=dict(inputs=p['inputs'],reader=dict(path=Path(network.__file__).relative_to(ROOT).as_posix(),**file_identity(Path(network.__file__))),checks=checks,check_count=len(checks),total_query_points=total,maximum_sampled_simultaneous_wet_courses=max_overlap,observed_pairs=[dict(parent=net.ids[a],child=net.ids[c]) for a,c in sorted(wet_pairs)],junctions=rows,problems=problems,passed=all(checks.values()),scope='Actual saved B course and all 77 joins evaluated by one wet-network consumer. Adaptive 121-square mouth windows and <=100 m centreline samples. Paired oracle comparison, cap coverage and actual overlap checks are numerical geometry evidence, not a hydraulic solve or proof between every sample. Dry banks, lake/island priority and final source terrain remain separate.',terrain_adopted=False,hydrology_computed=False)
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],check_count=len(checks),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),problems=problems))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [network,mr,cr,original,banks,inv]]))
