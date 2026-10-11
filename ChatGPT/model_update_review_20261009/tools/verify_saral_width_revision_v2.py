"""Independently measure revised sections, actual reader samples and arc gaps."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as reader
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_width_revision_verify_v2.json'


def worker(report):
    p=load_json(PROFILE);row=p['control'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    t=reader.SaralWidthRevision(ROOT/row['path']);c=t.revision;a=t.data;s=a['chainage_km'];checks={}
    old=original.SaralMainTerrain(ROOT/c['inputs']['main_approval']['path'])
    prior_control=load_json(ROOT/c['inputs']['previous_candidate']['path']);pr=prior_control['payload'];assert file_identity(ROOT/pr['path'])['sha256']==pr['sha256']
    with np.load(ROOT/pr['path'],allow_pickle=False) as f: prior={k:f[k] for k in f.files}
    for key in ['native_yx','chainage_km','water_m','width_km','broad_weight','narrow_weight']:
        checks[key+'_exact_to_v2']=bool(np.array_equal(a[key],prior[key]))
    outside=a['broad_weight']==0;narrow=a['narrow_weight']>0
    checks['all_fields_outside_broad_tapers_bit_exact']=bool(all(np.array_equal(a[k][outside],prior[k][outside]) for k in prior))
    checks['all_fields_through_narrows_bit_exact']=bool(all(np.array_equal(a[k][narrow],prior[k][narrow]) for k in prior))

    for key in ['native_yx','chainage_km','water_m']:checks[key+'_retained_exact']=bool(np.array_equal(a[key],old.data[key]))
    checks['width_bounds_exact_1_6_and_6']=bool(np.min(a['width_km'])==1.6 and np.max(a['width_km'])==6)
    checks['water_profile_nonincreasing']=bool(np.all(np.diff(a['water_m'])<=0))
    checks['finite_positive_submerged_depths']=bool(np.isfinite(a['depth_m']).all() and np.all(a['depth_m']>0) and np.all(a['mean_depth_m']>0) and np.all(a['mean_depth_m']<a['depth_m']))
    checks['endpoint_centre_beds_preserved']=bool(np.array_equal(a['bed_m'][[0,-1]],old.data['bed_m'][[0,-1]]))
    approval=load_json(ROOT/c['inputs']['bank_approval']['path']);bc=load_json(ROOT/approval['control']['path'])
    with np.load(ROOT/bc['payload']['path'],allow_pickle=False) as f:
        checks['all_approved_dry_bank_knots_and_weights_exact']=bool(all(np.array_equal(t.banks[k],f[k]) for k in f.files if ('distance_from_shore' in k or 'height_above_water' in k or k.endswith('_weight'))))
    # Independent quadrature over every mathematical cross-section, without
    # importing any producer function. This is not a 2D footprint-volume proof.
    flat=c['central_flat_halfwidth_fraction'];r=np.linspace(0,1,4097);err=0.
    for start in range(0,len(s),64):
        D=a['depth_m'][start:start+64,None];M=a['mean_depth_m'][start:start+64,None];exponent=(1-flat)/(M/D-flat)-1
        d=D*np.where(r[None,:]<=flat,1,np.maximum((1-r[None,:])/(1-flat),0)**exponent)
        measured=np.trapezoid(d,r,axis=1);err=max(err,float(np.max(abs(measured-M[:,0]))))
    checks['all_section_means_numerically_confirmed_within_2mm']=err<.002
    checks['area_equals_width_times_mean']=bool(np.allclose(a['section_area_m2'],a['width_km']*1000*a['mean_depth_m'],atol=1e-7,rtol=0))
    sections=[]
    for reach in c['broad_patches']+c['narrows']:
        lo,hi=reach['core_km'];mask=(s>=lo)&(s<=hi);broad=reach['id'].startswith('B');ident=reach['id'];i=reach['sample_vertex'];half=a['width_km'][i]/2
        checks[ident+'_requested_width']=bool(np.all(a['width_km'][mask]==(6. if broad else 1.6)))
        if broad:
            checks[ident+'_mean_10_to_15']=bool(np.all((a['mean_depth_m'][mask]>=10)&(a['mean_depth_m'][mask]<=15)))
            checks[ident+'_central_35_to_40']=bool(np.all((a['depth_m'][mask]>=35)&(a['depth_m'][mask]<=40)))
        else:
            checks[ident+'_deeper_than_all_broad_cores']=bool(a['depth_m'][mask].min()>a['depth_m'][a['broad_weight']==1].max())
            checks[ident+'_smaller_area_than_all_broad_cores']=bool(a['section_area_m2'][mask].max()<a['section_area_m2'][a['broad_weight']==1].min())
        x=np.linspace(-half,half,1201);q=t.sample_xyz(t.offset_points(np.full(len(x),i),x));wet=q['kind']==1
        depth=np.where(wet,q['water_m']-q['bed_m'],0);actual_mean=float(np.trapezoid(depth,x)/(2*half));actual_max=float(depth.max())
        checks[ident+'_actual_normal_crossing_positive_inside']=bool(np.all(wet[1:-1]) and np.all(depth[1:-1]>0))
        if broad:checks[ident+'_actual_normal_mean_10_to_15']=10<=actual_mean<=15
        sample=dict(id=ident,vertex=i,chainage_km=float(s[i]),width_km=float(2*half),design_mean_depth_m=float(a['mean_depth_m'][i]),actual_normal_mean_depth_m=actual_mean,central_depth_m=float(a['depth_m'][i]),actual_normal_max_depth_m=actual_max,section_area_m2=float(a['section_area_m2'][i]),same_discharge_speed_ratio_to_6km_12_5m_reference=float(75000/a['section_area_m2'][i]),maximum_nearest_chainage_shift_km=float(np.max(abs(s[q['segment']]*(1-q['fraction'])+s[q['segment']+1]*q['fraction']-s[i]))))
        sections.append(sample)
    # Conservative exact great-circle arc-gap screen for non-neighbouring
    # segments: endpoint-to-arc projections plus both possible intersections.
    centres=(s[:-1]+s[1:])/2;cap=6+float(np.max(np.diff(s)));pairs=cKDTree(t.mid).query_pairs(2*np.sin(cap/(2*t.radius)),output_type='ndarray');pairs=pairs[abs(centres[pairs[:,0]]-centres[pairs[:,1]])>18]
    gaps=[]
    def point_arc(p,j):
        angle=np.clip(np.arctan2(np.sum(p*t.tangent[j],axis=1),np.sum(p*t.a[j],axis=1)),0,t.theta[j]);foot=np.cos(angle)[:,None]*t.a[j]+np.sin(angle)[:,None]*t.tangent[j]
        return 2*t.radius*np.arcsin(np.clip(np.linalg.norm(p-foot,axis=1)/2,0,1))
    if len(pairs):
        i,j=pairs.T;distance=np.minimum.reduce([point_arc(t.a[i],j),point_arc(t.b[i],j),point_arc(t.a[j],i),point_arc(t.b[j],i)])
        meet=np.cross(t.normal[i],t.normal[j]);norm=np.linalg.norm(meet,axis=1);crossing=np.zeros(len(i),bool);meet=np.divide(meet,norm[:,None],out=np.zeros_like(meet),where=norm[:,None]>1e-14)
        for sign in [-1,1]:
            pnt=sign*meet;ai=np.arctan2(np.sum(pnt*t.tangent[i],axis=1),np.sum(pnt*t.a[i],axis=1));aj=np.arctan2(np.sum(pnt*t.tangent[j],axis=1),np.sum(pnt*t.a[j],axis=1))
            crossing|=(norm>1e-14)&(ai>=0)&(ai<=t.theta[i])&(aj>=0)&(aj<=t.theta[j])
        distance[crossing]=0;wid=np.maximum(a['width_km'][:-1],a['width_km'][1:]);gaps=distance-(wid[i]+wid[j])/2
    checks['no_nonlocal_arc_overlap_at_18km_separation']=bool(len(gaps)==0 or np.all(np.asarray(gaps)>0))
    arc_screen=dict(candidate_pairs=len(pairs),excluded_neighbour_along_distance_km=18,minimum_conservative_gap_km=float(np.min(gaps)) if len(gaps) else None,scope='Exact arc distances with segment-maximum half widths; excludes neighbouring bends within 18 km, does not certify local swept shore topology or bed continuity.')
    # Native-centre source ownership of the new river, excluding accepted lakes.
    own=load_json(ROOT/c['inputs']['ownership']['path']);comp=load_json(ROOT/own['inputs']['components']['path']);box=own['bbox']
    def payload(rec,keys):
        r=rec['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in keys}
    fields=payload(own,['class12_plain_candidate','generated_feature_except_pass_cols']);fields.update(payload(comp,['cls','source_protect']))
    with np.load(ROOT/c['basis_inputs']['mask']['path'],allow_pickle=False) as f:mask=f['water_feature_id']
    line=a['native_yx'];lo=np.floor(line.min(axis=0)-8).astype(int);hi=np.ceil(line.max(axis=0)+8).astype(int);count=feature=protected=unknown=lake=0;classes={}
    for y0 in range(lo[0],hi[0],4):
        y,x=np.meshgrid(np.arange(y0,min(y0+4,hi[0])),np.arange(lo[1],hi[1]),indexing='ij');y=y.ravel();x=x.ravel();out=t.sample_native(y,x);use=out['kind']==1;iy=y[use]-box[0];ix=x[use]-box[2]
        inside=(iy>=0)&(iy<mask.shape[0])&(ix>=0)&(ix<mask.shape[1]);unknown+=int((~inside).sum());iy=iy[inside];ix=ix[inside];existing=np.isin(mask[iy,ix],[1,2,3,4,5]);lake+=int(existing.sum());iy=iy[~existing];ix=ix[~existing]
        count+=len(iy);feature+=int(fields['generated_feature_except_pass_cols'][iy,ix].sum());protected+=int(fields['source_protect'][iy,ix].sum())
        kk,nn=np.unique(fields['cls'][iy,ix],return_counts=True)
        for k,n in zip(kk,nn):classes[str(int(k))]=classes.get(str(int(k)),0)+int(n)
    checks['native_new_wet_cells_have_source_coverage']=unknown==0
    checks['native_new_wet_cells_no_mapped_feature_hits']=feature==0
    checks['eleven_primary_junction_reties_recorded']=len(c['junction_reties'])==11
    checks['no_invented_discharge_or_velocity']=c['discharge_m3_s'] is None and c['velocity_m_s'] is None and c['hydrology_computed'] is False
    checks['candidate_not_adopted']=c['approved'] is False and c['terrain_adopted'] is False
    write_new_json(report,dict(passed=bool(all(checks.values())),checks={k:bool(v) for k,v in checks.items()},check_count=len(checks),quadrature_maximum_mean_error_m=err,sections=sections,nonlocal_arc_screen=arc_screen,native_wet_ownership=dict(new_main_cells=count,existing_lake_or_northern_cells=lake,feature_hits=feature,protected_cells=protected,outside_context=unknown,classes=classes),maximum_shore_shift_km=c['maximum_shore_shift_km'],junction_reties=c['junction_reties'],scope='Mathematical and sampled actual sections, accepted-course/water retention, native ownership and a nonlocal arc-overlap screen. Author-directed geometry is not installed or adopted as completed terrain; mouths, confluences, full bank joins and hydrology remain pending.'))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,banks,original,inv]]))
