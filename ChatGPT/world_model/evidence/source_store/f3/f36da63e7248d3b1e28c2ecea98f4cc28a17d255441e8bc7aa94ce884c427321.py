"""Four plains openings and varied main canyon banks, held for review."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import saral_continuous_terrain_v2 as prior
import inventory_carrand_v4 as inv

PROFILE=PKG/'profiles/saral_bank_variation_design_v4.json'


def ramp(s,core_lo,core_hi,taper):
    u=np.minimum((s-(core_lo-taper))/taper,((core_hi+taper)-s)/taper)
    u=np.clip(u,0,1)
    return u*u*(3-2*u)


def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    t=prior.SaralMainTerrain(ROOT/p['inputs']['main_approval']['path']);a=t.data;s=a['chainage_km'];n=len(s)
    def payload(record):
        row=record['payload'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
        return np.load(ROOT/row['path'],allow_pickle=False)
    ownership=load_json(ROOT/p['inputs']['ownership']['path'])
    with payload(ownership) as f:plain=f['class12_plain_candidate'];feature=f['generated_feature_except_pass_cols']
    comp=load_json(ROOT/ownership['inputs']['components']['path'])
    with payload(comp) as f:protect=f['source_protect']
    bbox=ownership['bbox']
    with np.load(ROOT/p['inputs']['regional_support']['path'],allow_pickle=False) as f:coarse=f['coarse_plain_datum_m'];origin=f['native_origin_yx']
    step=load_json(ROOT/p['inputs']['scaffold']['path'])['parameters']['coarse_step_native_cells']
    def context(indices,offsets):
        ids,off=np.broadcast_arrays(np.asarray(indices),np.asarray(offsets));points=t.offset_points(ids.ravel(),off.ravel());y,x=t.native(points)
        iy=np.rint(y).astype(int)-bbox[0];ix=np.rint(x).astype(int)-bbox[2]
        assert np.all((iy>=0)&(iy<plain.shape[0])&(ix>=0)&(ix<plain.shape[1]))
        z=map_coordinates(coarse,[(y-origin[0])/step,(x-origin[1])/step],order=1,mode='nearest')
        return dict(plain=plain[iy,ix],feature=feature[iy,ix],protected=protect[iy,ix],support_above_water_m=z-a['water_m'][ids.ravel()])
    openings=[];searches=[]
    for spec in p['openings']:
        trials=[]
        for side,centre in [(side,centre) for side in ['left','right'] for centre in np.arange(*spec['search_centres_km'])]:
            sign=1 if side=='left' else -1
            ii=np.array([np.argmin(abs(s-v)) for v in np.linspace(centre-spec['core_length_km']/2,centre+spec['core_length_km']/2,13)])
            off=sign*(a['width_km'][ii,None]/2+np.array([4.,8.,12.]))
            ctx=context(ii[:,None],off)
            rec=dict(side=side,centre_km=float(centre),plain_share=float(ctx['plain'].mean()),feature_share=float(ctx['feature'].mean()),protected_share=float(ctx['protected'].mean()),support_above_water_min_mean_max_m=[float(ctx['support_above_water_m'].min()),float(ctx['support_above_water_m'].mean()),float(ctx['support_above_water_m'].max())])
            rec['score']=5*(1-rec['plain_share'])+2*rec['feature_share']+100*rec['protected_share']+abs(rec['support_above_water_min_mean_max_m'][1]-35)/200+abs(centre-spec['preferred_centre_km'])/1000+.01*(side!=spec['side'])
            trials.append(rec)
        best=min(trials,key=lambda q:q['score']);centre=best['centre_km'];side=best['side'];half=spec['core_length_km']/2
        openings.append(dict(id=spec['id'],side=side,centre_km=centre,core_km=[centre-half,centre+half],transition_km=spec['transition_km'],context_samples=best,selection='Best sampled source-plain fit inside the explicitly bounded search interval; not a protected-feature clearance certificate.'))
        searches.append(dict(id=spec['id'],trials=trials))
    banks={};open_weight={};shallow=ramp(s,350,430,35)+ramp(s,1140,1220,35);shallow=np.clip(shallow,0,1)
    steep=ramp(s,785,850,30)+ramp(s,1600,1655,25);steep=np.clip(steep,0,1)
    for side in ['left','right']:
        phase=0 if side=='left' else 1.2
        rise=a[side+'_rim_above_water_m'].copy();angle=a[side+'_angle_deg'].copy();terrace=a['terrace_km']*(1 if side=='left' else .8);dry=np.full(n,18.)
        shallow_rise=42+12*np.sin(s/38+phase);rise=rise*(1-shallow)+shallow_rise*shallow
        angle=angle*(1-shallow)+(12+3*np.sin(s/45+phase))*shallow
        dry=dry*(1-shallow)+(7+1.2*np.sin(s/30+phase))*shallow
        terrace=terrace*(1-shallow)+(1.6+.4*np.sin(s/50+phase))*shallow
        rise=rise*(1-steep)+(190+30*np.sin(s/31+phase))*steep
        angle=angle*(1-steep)+(55+8*np.sin(s/29+phase))*steep
        terrace=terrace*(1-steep)+(.42+.09*np.sin(s/42+phase))*steep
        end=terrace+(rise-dry)/np.tan(np.radians(angle))/1000
        w=np.zeros(n)
        for row in openings:
            if row['side']==side:w=np.maximum(w,ramp(s,*row['core_km'],row['transition_km']))
        # Open banks have a low near-water bank followed by an uninterrupted,
        # gentle rise into broad plains. No far-side enclosing wall is added.
        flat_terrace=.8+.13*np.sin(s/24+phase);flat_dry=2.8+.5*np.sin(s/35+phase)
        flat_end=14+1.8*np.sin(s/41+phase);flat_rise=28+4*np.sin(s/33+phase)
        terrace=terrace*(1-w)+flat_terrace*w;dry=dry*(1-w)+flat_dry*w
        end=end*(1-w)+flat_end*w;rise=rise*(1-w)+flat_rise*w
        banks[side+'_distance_from_shore_km']=np.c_[np.zeros(n),terrace,end]
        banks[side+'_height_above_water_m']=np.c_[np.zeros(n),dry,rise]
        open_weight[side]=w
    outer_diagnostics=[]
    for side in ['left','right']:
        sign=1 if side=='left' else -1;ids=np.arange(n)
        distances=banks[side+'_distance_from_shore_km'];heights=banks[side+'_height_above_water_m'];w=open_weight[side]
        span=np.full(n,15.);target=heights[:,-1].copy()
        # Monotonically enlarge the transition until its smoothstep grade
        # can reach the receiving coarse plain without recreating a steep wall.
        for iteration in range(16):
            ctx=context(ids,sign*(a['width_km']/2+distances[:,-1]+span))
            coarse_target=ctx['support_above_water_m']
            target=np.maximum(coarse_target,2.)
            target=np.where(w>0,np.maximum(target,heights[:,-1]),target)
            needed=1.5*np.abs(target-heights[:,-1])/8.
            updated=np.maximum(span,np.where(w>0,needed,15.))
            if float(np.max(updated-span))<1e-8:break
            span=updated
        if np.max(span)>120:raise ValueError('Unbounded outer plain join; redesign needed')
        banks[side+'_distance_from_shore_km']=np.c_[distances,distances[:,-1]+span]
        banks[side+'_height_above_water_m']=np.c_[heights,target]
        core=w>=1-1e-12
        outer_diagnostics.append(dict(side=side,maximum_outer_span_km=float(span[core].max()),maximum_smooth_outer_grade_m_per_km=float(np.max(1.5*np.abs(target[core]-heights[core,-1])/span[core])),maximum_plain_target_raise_above_coarse_m=float(np.max(target[core]-coarse_target[core])),outer_protected_sample_count=int(np.count_nonzero(ctx['protected'][core])),scope='Source target only; protected contacts and whole plain-mean reconciliation remain unresolved.'))
    arrays=dict(native_yx=a['native_yx'],chainage_km=s,**banks,left_open_weight=open_weight['left'],right_open_weight=open_weight['right'],shallow_weight=shallow,steep_weight=steep)
    for key in ['water_m','bed_m','depth_m','width_km']:arrays[key]=a[key]
    # Physical section samples drawn from exactly the same proposed controls.
    samples=[]
    for label,chainage in [(q['id'],q['centre_km']) for q in openings]+[('S',390.),('D',818.)]:
        i=int(np.argmin(abs(s-chainage)));half=a['width_km'][i]/2;dep=a['depth_m'][i]
        ld=banks['left_distance_from_shore_km'][i];lh=banks['left_height_above_water_m'][i];rd=banks['right_distance_from_shore_km'][i];rh=banks['right_height_above_water_m'][i]
        xx=np.r_[-half-ld[::-1],-.38*half,.38*half,half+rd];zz=np.r_[lh[::-1],-dep,-dep,rh]
        samples.append(dict(id=label,vertex=i,chainage_km=float(s[i]),native_yx=a['native_yx'][i].tolist(),offset_km=xx.tolist(),height_above_water_m=zz.tolist(),water_width_km=float(a['width_km'][i]),water_m=float(a['water_m'][i]),depth_m=float(dep)))
    # Lengths integrate station weights; full-open/core lengths are a separate count.
    ds=np.diff(s);full=(open_weight['left']>=1-1e-12)|(open_weight['right']>=1-1e-12);any_open=(open_weight['left']>0)|(open_weight['right']>0)
    core_length=float(np.sum(ds*(full[:-1]&full[1:])));affected=float(np.sum(ds*(any_open[:-1]|any_open[1:])))
    checks=dict(four_separate_openings=len(openings)==4,both_bank_sides_used={q['side'] for q in openings}=={'left','right'},mostly_two_sided_canyon=(s[-1]-affected)/s[-1]>.5,no_negative_bank_runs=all(np.all(np.diff(banks[k],axis=1)>0) for k in banks if 'distance' in k),inner_bank_heights_rise_outward=all(np.all(np.diff(banks[k][:,:3],axis=1)>0) for k in banks if 'height' in k),open_outer_grade_at_most_8=all(q['maximum_smooth_outer_grade_m_per_km']<=8.000001 for q in outer_diagnostics),wet_controls_unchanged=all(np.array_equal(arrays[k],a[k]) for k in ['native_yx','chainage_km','water_m','bed_m','depth_m','width_km']))
    checks={key:bool(value) for key,value in checks.items()}
    path=report.parent/'SARAL_BANK_VARIATION_v4.npz'
    with path.open('xb') as f:np.savez_compressed(f,**arrays)
    control=report.parent/'SARAL_BANK_VARIATION_v4.json'
    rec=dict(schema='saral-bank-variation-proposal-v4',inputs=p['inputs'],payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)),openings=openings,search_diagnostics=searches,outer_join_diagnostics=outer_diagnostics,sections=samples,length_km=float(s[-1]),fully_open_core_length_km=core_length,opening_and_transition_length_km=affected,two_sided_canyon_length_share=float((s[-1]-affected)/s[-1]),shallow_reaches_core_km=[[350,430],[1140,1220]],steep_reaches_core_km=[[785,850],[1600,1655]],side_convention='Left/right looking downstream from Saral toward Carrand; not image left/right.',open_bank_character='Near-water bank about 3 m high, then an unbroken gentle rise to roughly 24-32 m above water over 12-16 km; then a broad smooth source-plain join with maximum designed outer grade 8 m/km. No enclosing far wall in the opening.',checks=checks,approved=False,terrain_adopted=False,hydrology_computed=False,scope='Exact bank-opening placement, reach lengths and varied dry-bank profiles only. Accepted main wet profile, all courses and approved tributaries are unchanged. Source-land/held-plain-mean fit, protected contacts, nonlocal overlapping bank controls and hydrology remain to be resolved.')
    write_new_json(control,rec);write_new_json(report,dict(passed=bool(all(checks.values())),checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(prior.__file__),Path(inv.__file__)]))
