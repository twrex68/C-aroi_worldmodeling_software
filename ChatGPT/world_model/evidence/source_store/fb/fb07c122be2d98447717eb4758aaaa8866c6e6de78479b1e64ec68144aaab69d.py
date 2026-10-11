"""Independently verify tributary reties and measure actual paired confluences."""
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_width_revision_reader_v1 as main_reader
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
import saral_confluence_reader_v2 as confluence
PROFILE=PKG/'profiles/saral_confluence_study_v2.json'


def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    main=main_reader.SaralWidthRevision(ROOT/p['inputs']['main']['path']);tc=load_json(ROOT/p['inputs']['tributaries']['path'])
    ap=load_json(ROOT/p['inputs']['tributary_approval']['path']);oldc=load_json(ROOT/ap['control']['path'])
    def payload(c):
        r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}
    arrays=payload(tc);old=payload(oldc);checks={};graph={'saral.main':main.data};models={'saral.main':main};all_exact=interior_exact=ties=positive=True;changed=[]
    for r in tc['branches']:
        prefix=r['payload_prefix']+'_';a={k[len(prefix):]:v for k,v in arrays.items() if k.startswith(prefix)};par=graph[r['parent']];j=r['parent_vertex'];s=a['chainage_km'];inside=s<=s[-1]*.86
        all_exact &= all(np.array_equal(v,old[prefix+k]) for k,v in a.items() if k not in ['depth_m','bed_m'])
        interior_exact &= all(np.array_equal(a[k][inside],old[prefix+k][inside]) for k in ['depth_m','bed_m'])
        ties &= a['bed_m'][-1]==par['bed_m'][j] and a['water_m'][-1]==par['water_m'][j] and np.array_equal(a['native_yx'][-1],par['native_yx'][j])
        positive &= bool(np.all(a['depth_m']>0) and np.all(np.diff(a['water_m'])<0))
        if not np.array_equal(a['depth_m'],old[prefix+'depth_m']):changed.append(r['id'])
        graph[r['id']]=a;models[r['id']]=confluence.SaralBranchTerrain(a,main)
    checks.update(all_77_course_width_water_bank_fields_exact=bool(all_exact),all_upstream_86percent_depths_exact=bool(interior_exact),all_77_parent_centre_ties_exact=bool(ties),all_reference_water_descends_depths_positive=bool(positive),only_eleven_primary_branches_changed=len(changed)==11 and all('.' not in i[6:] for i in changed))
    rows=[];saved={};axis=np.arange(-p['patch_half_extent_km'],p['patch_half_extent_km']+p['grid_spacing_km']/2,p['grid_spacing_km'])
    for r in tc['branches']:
        if r['parent']!='saral.main':continue
        ident=r['id'];b=models[ident];t=confluence.SaralConfluence(main,b);j=r['parent_vertex'];centre=main.xyz(*b.data['native_yx'][-1]);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(centre,east)
        xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);direction=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0)
        pts=np.cos(rho/main.radius)[...,None]*centre+np.sin(rho/main.radius)[...,None]*direction;flat=pts.reshape(-1,3);parts=[];exclusive_error=centre_error=0.
        for st in range(0,len(flat),8192):
            pp=flat[st:st+8192];z=t.sample_xyz(pp);a=main.sample_xyz(pp);bb=b.sample_xyz(pp)
            for use,raw in [(z['parent_wet']&~z['branch_wet'],a),(z['branch_wet']&~z['parent_wet'],bb)]:
                for field,reference in [('water_m',raw['water_m']),('bed_m',raw['bed_m'])]:exclusive_error=max(exclusive_error,float(np.max(abs(z[field][use]-reference[use]),initial=0)))
            parts.append(z)
        out={k:np.concatenate([x[k] for x in parts]).reshape(xx.shape) for k in parts[0]};lab,num=label(out['wet'],np.ones((3,3),bool));mid=len(axis)//2;component=int(lab[mid,mid]);touch=int(np.count_nonzero(out['overlap']))
        checks[ident+'_positive_finite_wet_beds']=bool(np.all(out['depth_m'][out['wet']]>0) and np.isfinite(out['bed_m'][out['wet']]).all())
        checks[ident+'_exclusive_channel_regions_exact']=exclusive_error<1e-9
        checks[ident+'_junction_wet_and_overlap_exists']=component>0 and touch>0
        # Parent centre is an exact retained spine through the merged surface.
        ids=np.arange(max(0,j-20),min(len(main.data['chainage_km']),j+21));pp=main.xyz(*main.data['native_yx'][ids].T);z=t.sample_xyz(pp);aa=main.sample_xyz(pp)
        centre_error=float(np.max(abs(z['bed_m']-aa['bed_m'])))
        root=t.sample_xyz(centre[None,:]);checks[ident+'_junction_centre_preserved']=abs(float(root['bed_m'][0])-float(main.data['bed_m'][j]))<1e-8
        checks[ident+'_parent_centre_never_raised']=bool(np.all(z['bed_m']<=aa['bed_m']+1e-8))
        # Locate the real main-shore crossing on the tributary centre course,
        # then approach it from both sides. This does not assume a drawn normal.
        s=b.data['chainage_km'];ss=np.linspace(max(0,s[-1]-30),s[-1],1001)
        def on_branch(v):
            k=np.clip(np.searchsorted(s,v,side='right')-1,0,len(s)-2);f=(v-s[k])/(s[k+1]-s[k]);theta=f*b.theta[k]
            return np.cos(theta)[...,None]*b.a[k]+np.sin(theta)[...,None]*b.tangent[k]
        q=main.sample_xyz(on_branch(ss));wet=q['kind']==1;cross=np.flatnonzero(~wet[:-1]&wet[1:]);face_water=face_bed=None;cross_s=None
        if len(cross):
            k=cross[-1];lo,hi=ss[k:k+2]
            for _ in range(35):
                mid_s=(lo+hi)/2;v=main.sample_xyz(on_branch(np.array([mid_s])))['kind'][0]
                if v==1:hi=mid_s
                else:lo=mid_s
            cross_s=(lo+hi)/2;near=t.sample_xyz(on_branch(np.array([cross_s-1e-6,cross_s+1e-6])));face_water=float(abs(np.diff(near['water_m'])[0]));face_bed=float(abs(np.diff(near['bed_m'])[0]))
        checks[ident+'_sampled_main_shore_transition_continuous']=face_water is not None and face_water<1e-4 and face_bed<1e-4
        longitudinal=t.sample_xyz(on_branch(ss));raw=b.sample_xyz(on_branch(ss));allwet=longitudinal['wet'];checks[ident+'_last_30km_centreline_open']=bool(allwet.all())
        checks[ident+'_approach_bed_not_raised_above_tributary']=bool(np.all(longitudinal['bed_m']<=raw['bed_m']+1e-8))
        change=np.abs(longitudinal['bed_m']-raw['bed_m']);rise=np.diff(longitudinal['water_m'])
        rows.append(dict(id=ident,parent_chainage_km=float(main.data['chainage_km'][j]),main_width_km=float(main.data['width_km'][j]),tributary_mouth_width_km=float(b.data['width_km'][-1]),main_centre_depth_m=float(main.data['depth_m'][j]),grid_spacing_m=p['grid_spacing_km']*1000,wet_components_in_crop=int(num),junction_component_cells=int(np.count_nonzero(lab==component)),wet_cells=int(out['wet'].sum()),overlap_cells=touch,parent_centre_bed_error_m=centre_error,exclusive_regions_maximum_error_m=exclusive_error,shore_crossing_from_tributary_head_km=cross_s,one_millimetre_either_side_water_difference_m=face_water,one_millimetre_either_side_bed_difference_m=face_bed,maximum_overlap_bed_adjustment_m=float(change.max()),maximum_approach_bed_raise_m=float(np.max(longitudinal['bed_m']-raw['bed_m'])),maximum_30m_approach_bed_rise_m=float(np.max(np.diff(longitudinal['bed_m']))),maximum_reference_water_increase_per_30m_step_m=float(max(0,rise.max())),reference_water_increasing_steps=int(np.count_nonzero(rise>1e-8))))
        if ident in p['review_ids']:
            key=ident.replace('.','_')
            for field in ['wet','overlap','water_m','depth_m','branch_fraction']:saved[key+'_'+field]=out[field]
            saved[key+'_profile_distance_to_junction_km']=s[-1]-ss;saved[key+'_profile_water_m']=longitudinal['water_m'];saved[key+'_profile_bed_m']=longitudinal['bed_m'];saved[key+'_unmerged_bed_m']=raw['bed_m']
    dest=report.parent/'SARAL_CONFLUENCE_STUDY_v2.npz'
    with dest.open('xb') as f:np.savez_compressed(f,axis_km=axis,**saved)
    out=report.parent/'SARAL_CONFLUENCE_STUDY_v2.json';rec=dict(schema='saral-confluence-study-v2',inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks={k:bool(v) for k,v in checks.items()},check_count=len(checks),passed=bool(all(checks.values())),junctions=rows,review_ids=p['review_ids'],blend=p['blend'],approved=False,terrain_adopted=False,hydrology_computed=False,scope='Eleven paired wet confluence patches and independent retie preservation checks. 50 m midpoint maps and one-millimetre shore-crossing probes are local evidence; all-bank geometry, whole-network intersections and hydraulic feasibility remain pending.')
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=rec['checks'],check_count=len(checks),control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [main_reader,banks,original,inv,confluence]]))
