"""Width and depth revision on the accepted main course; held for review."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_width_revision_design_v3.json'


def smooth(v):
    v=np.clip(v,0,1);return v*v*(3-2*v)


def ramp(s,lo,hi,taper):return smooth(np.minimum((s-lo+taper)/taper,(hi+taper-s)/taper))


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    main=original.SaralMainTerrain(ROOT/p['inputs']['main_approval']['path']);a=main.data;s=a['chainage_km'];length=float(s[-1])
    wmin,wmax=p['width_min_max_km']
    width=np.clip(3.6+.75*np.sin(s/89)+.30*np.sin(s/31)+.16*np.sin(s/13),2.2,5.0)
    broad=np.zeros(len(s));narrow=np.zeros(len(s))
    for q in p['broad_patches']:broad=np.maximum(broad,ramp(s,*q['core_km'],q['taper_km']))
    for q in p['narrows']:narrow=np.maximum(narrow,ramp(s,*q['core_km'],q['taper_km']))
    width=width*(1-broad)+wmax*broad;width=width*(1-narrow)+wmin*narrow
    support=load_json(ROOT/main.record['inputs']['support']['path']);runs={q['code']:q for q in support['lake_runs']};start=runs[4]['last'];end=runs[1]['first']
    blend=smooth(np.minimum(np.maximum(s-s[start],0),np.maximum(s[end]-s,0))/p['mouth_blend_km'])
    width=a['width_km']*(1-blend)+width*blend
    previous=load_json(ROOT/p['inputs']['previous_candidate']['path'])
    row=previous['payload'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    with np.load(ROOT/row['path'],allow_pickle=False) as f: prior={k:f[k] for k in f.files}
    assert np.array_equal(width,prior['width_km'])
    # Local amendment: preserve every old section outside broad-patch tapers.
    amendment=p['depth_amendment']
    wide_mean=amendment['core_mean_midpoint_m']+amendment['core_mean_variation_m']*np.sin(s/72+.35)
    wide_central=amendment['core_central_midpoint_m']+amendment['core_central_variation_m']*np.sin(s/83+.8)
    mean=prior['mean_depth_m'].copy();depth=prior['depth_m'].copy();use=broad>0
    mean[use]=mean[use]*(1-broad[use])+wide_mean[use]*broad[use]
    depth[use]=depth[use]*(1-broad[use])+wide_central[use]*broad[use]
    bed=a['water_m']-depth;flat=p['central_flat_halfwidth_fraction']
    exponent=(1-flat)/(mean/depth-flat)-1
    arrays=dict(native_yx=a['native_yx'],chainage_km=s,water_m=a['water_m'],bed_m=bed,depth_m=depth,width_km=width,mean_depth_m=mean,section_area_m2=width*1000*mean,flank_exponent=exponent,broad_weight=broad,narrow_weight=narrow,mouth_blend_weight=blend)
    for k in ['left_rim_above_water_m','right_rim_above_water_m','terrace_km','left_angle_deg','right_angle_deg']:arrays[k]=a[k]
    def reach(q):
        lo,hi=q['core_km'];sel=(s>=lo)&(s<=hi);i=int(np.argmin(abs(s-(lo+hi)/2)))
        return dict(**q,station_count=int(sel.sum()),sample_vertex=i,sample_chainage_km=float(s[i]),mean_depth_min_max_m=[float(mean[sel].min()),float(mean[sel].max())],central_depth_min_max_m=[float(depth[sel].min()),float(depth[sel].max())],section_area_min_max_m2=[float(arrays['section_area_m2'][sel].min()),float(arrays['section_area_m2'][sel].max())])
    patches=[reach(q) for q in p['broad_patches']];narrows=[reach(q) for q in p['narrows']]
    # Screen nonlocal shortcut risks using dense original stations. Exact
    # swept water topology is a separate verification requirement.
    xyz=main.xyz(*a['native_yx'].T);pairs=cKDTree(xyz).query_pairs(2*np.sin(wmax/(2*main.radius)),output_type='ndarray')
    distance=2*main.radius*np.arcsin(np.clip(np.linalg.norm(xyz[pairs[:,0]]-xyz[pairs[:,1]],axis=1)/2,0,1));gap=distance-(width[pairs[:,0]]+width[pairs[:,1]])/2
    nonlocal_pair=(abs(s[pairs[:,0]]-s[pairs[:,1]])>24)&(gap<0);hits=pairs[nonlocal_pair]
    ap=load_json(ROOT/p['inputs']['tributary_approval']['path']);tc=load_json(ROOT/ap['control']['path']);junctions=[]
    for row in tc['branches']:
        if row['parent']!='saral.main':continue
        j=row['parent_vertex'];junctions.append(dict(id=row['id'],parent_vertex=j,chainage_km=float(s[j]),previous_centre_bed_m=float(a['bed_m'][j]),candidate_centre_bed_m=float(bed[j]),centre_bed_change_m=float(bed[j]-a['bed_m'][j]),previous_main_width_km=float(a['width_km'][j]),candidate_main_width_km=float(width[j]),status='Main water level unchanged; physical mouth/confluence bed must be re-tied after candidate acceptance.'))
    checks=dict(accepted_course_exact=np.array_equal(arrays['native_yx'],a['native_yx']),water_levels_exact=np.array_equal(arrays['water_m'],a['water_m']),width_range_1_6_to_6=bool(width.min()>=wmin and width.max()<=wmax and np.any(width==wmin) and np.any(width==wmax)),broad_mean_10_to_15=bool(np.all((mean[broad==1]>=10)&(mean[broad==1]<=15))),broad_central_35_to_40=bool(np.all((depth[broad==1]>=35)&(depth[broad==1]<=40))),positive_cross_section=bool(np.all((mean>0)&(mean<depth)&(exponent>0))),lake_endpoint_centre_depths_exact=bool(depth[0]==a['depth_m'][0] and depth[-1]==a['depth_m'][-1]),narrow_areas_below_broad_areas=bool(arrays['section_area_m2'][narrow==1].max()<arrays['section_area_m2'][broad==1].min()),no_nonlocal_station_wet_overlap=len(hits)==0)
    checks.update(widths_exact_to_v2=np.array_equal(width,prior['width_km']),outside_broad_tapers_exact=all(np.array_equal(arrays[k][~use],prior[k][~use]) for k in arrays),narrows_exact=all(np.array_equal(arrays[k][narrow>0],prior[k][narrow>0]) for k in arrays))
    checks={k:bool(v) for k,v in checks.items()}
    dest=report.parent/'SARAL_WIDTH_REVISION_v3.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**arrays)
    out=report.parent/'SARAL_WIDTH_REVISION_v3.json'
    rec=dict(schema='saral-width-depth-candidate-v3',inputs=p['inputs'],basis_inputs=main.record['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),broad_patches=patches,narrows=narrows,central_flat_halfwidth_fraction=flat,mouth_blend_km=p['mouth_blend_km'],cross_section_formula='depth(r)=D for |r|/half_width <= f; otherwise D*((1-|r|/half_width)/(1-f))**p. p=(1-f)/(mean_depth/D-f)-1. Exact transverse mean D*(f+(1-f)/(p+1)).',water_width_min_max_km=[float(width.min()),float(width.max())],mean_depth_min_max_m=[float(mean.min()),float(mean.max())],central_depth_min_max_m=[float(depth.min()),float(depth.max())],maximum_shore_shift_km=float(np.max(abs(width-a['width_km'])/2)),nonlocal_station_overlaps=hits.tolist(),junction_reties=junctions,bed_rising_segment_count=int(np.count_nonzero(np.diff(bed)>0)),checks=checks,approved=False,terrain_adopted=False,hydrology_computed=False,discharge_m3_s=None,velocity_m_s=None,scope='Candidate width/depth distribution on the exact accepted course and lake water levels; approved dry-bank shapes move laterally with the new shore. Displayed broad/narrow locations and narrow depths retained under continuation with the broad-depth amendment. The successor has not separately been visually reviewed. Existing mouth/tributary, source ownership and bank-continuity proofs must be renewed.',bed_note='Pools and shallower broad sections permit locally rising bed reaches beneath a continuously descending reference water surface; the old monotonically descending-bed gate is superseded for this candidate, not claimed to pass.',hydraulic_note='At the same discharge, mean speed is Q divided by cross-sectional area. No discharge or speed is solved; tributary inflows and final water-surface adjustment remain hydrology work.')
    write_new_json(out,rec);write_new_json(report,dict(passed=bool(all(checks.values())),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(original.__file__),Path(inv.__file__)]))
