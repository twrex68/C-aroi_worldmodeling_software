"""Saved full-result extension of bed_prefix_core_audit and h7_saved_depression_trace.
REUSE CHECK: inspected those scratch audits, the v62 summit gate, source contract
and existing plate compositor. Reuse component IDs, fill helper and geometry;
only read saved surfaces, never modify terrain or reinterpret the raw gates.
"""
import json,os,time,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_mountain_lem_v62 as D
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';t=time.perf_counter()
carve='--carve-review' in sys.argv
if '--carve-delta-review' in sys.argv:
    # Extend the saved-array contact screen to quantify the observed collateral changes.
    p=rf/'mountain_lem_20261030_lone225_carve_v63_lp';old=rf/'mountain_lem_20261029_bed_review_v62_lp'
    receipt=ev/'lone225_v63_delta_20261030.json';assert not receipt.exists()
    proof=json.loads((ev/'lone225_v63_full_readback_20261030.json').read_text(encoding='utf-8'));assert proof['passed']
    z=np.load(p/'lp_lem.npy',mmap_mode='r');base=np.load(old/'lp_lem.npy',mmap_mode='r');delta=z-base
    dom=np.load(p/'lp_lem_domain.npy',mmap_mode='r');groups,which,tiles=D.make_tiles(dom,*dom.shape)
    allowed=np.zeros(dom.shape,bool)
    for i in (24,107):
        y0,y1,x0,x1=tiles[i]['bbox'];ss=np.s_[y0:y1,x0:x1];allowed[ss]|=(which[groups[ss]]==i)&(groups[ss]>0)
    with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:cls=f['source_cls']
    lab,_=nd.label(cls==5,D.S8_);subject=lab==225;changed=delta!=0
    def stats(m):
        yy,xx=np.where(m&changed);v=delta[yy,xx];a=np.abs(v);result=dict(changed=int(len(v)))
        if len(v):
            k=int(np.argmax(a));y,x=int(yy[k]),int(xx[k])
            result.update(abs_quantiles_m=np.percentile(a,[0,50,90,99,100]).tolist(),range_m=[float(v.min()),float(v.max())],
                over_m={str(q):int((a>q).sum()) for q in (.001,.1,1,10,100,1000)},
                max_yx=[y,x],max_before_after_m=[float(base[y,x]),float(z[y,x])],max_class=int(cls[y,x]),max_lone=int(lab[y,x]),
                bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)])
        return result
    scopes={'subject':stats(subject),'outside_subject':stats(~subject),'outside_grown_tiles':stats(~allowed)}
    by_class={str(int(k)):stats((cls==k)&~subject) for k in np.unique(cls[changed&~subject])}
    lone_rows=[]
    for ident in np.unique(lab[changed&~subject]):
        if ident: lone_rows.append(dict(lone=int(ident),**stats(lab==ident)))
    raw=np.load(p/'lp_lem_raw.npy',mmap_mode='r')-np.load(old/'lp_lem_raw.npy',mmap_mode='r')
    raw_out=raw[~subject];raw_abs=np.abs(raw_out[raw_out!=0])
    result=dict(seconds=time.perf_counter()-t,scopes=scopes,classes_outside_subject=by_class,lones_outside_subject=lone_rows,
        raw_outside_subject=dict(changed=int(len(raw_abs)),over100m=int((raw_abs>100).sum()),max_abs_m=float(raw_abs.max())),
        limitation='Saved-array differences and local screens, not a catchment or artificiality proof; no terrain mutation.')
    with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    raise SystemExit(0)
p=rf/('mountain_lem_20261030_lone225_carve_v63_lp' if carve else 'mountain_lem_20261029_bed_review_v62_lp');receipt=ev/('lone225_v63_contacts_20261030.json' if carve else 'bed_full_contacts_20261030.json');assert not receipt.exists()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
assert read(ev/('lone225_v63_full_readback_20261030.json' if carve else 'lp_bed_review_v62_full_readback.json'))['passed']
report=read(p/'report.json');prior=read(ev/'bed_prefix_core_audit_20261029.json')
with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
    cls=f['source_cls'];lake=f['source_lake_id'];target=f['lone_target'];prot=f['protect'];source=f['z_start']
    masks={k:f[k] for k in ('source_selected_water','source_fixed_bank','source_valley_active','outlets')}
with np.load(p/'pass_frame_v19.npz') as f:released=f['released'];crest=f['crest']
effective=(prot&~released)|crest;lab,n=nd.label(cls==5,D.S8_);obj=nd.find_objects(lab);geo=SG.sheet_geom('lp',*cls.shape)
surfaces={k:np.load(p/v,mmap_mode='r') for k,v in [('prepared','lp_lem_start.npy'),('raw','lp_lem_raw.npy'),('fit','lp_lem.npy')]}
surfaces['source']=source
surfaces['old_full']=np.load(rf/('mountain_lem_20261029_bed_review_v62_lp/lp_lem.npy' if carve else 'mountain_lem_20261027_candidatefirst_full_v61_lp/lp_lem.npy'),mmap_mode='r')
surfaces['F80']=np.load(rf/'drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy',mmap_mode='r')
controls=[];z=surfaces['fit'];prep=surfaces['prepared'];dom=np.load(p/'lp_lem_domain.npy',mmap_mode='r')
for name,m in masks.items():
    changed=m&(z!=prep);yy,xx=np.where(changed);delta=z[changed]-prep[changed]
    controls.append(dict(mask=name,cells=int(m.sum()),changed=int(changed.sum()),released=int((changed&released).sum()),effective_protected=int((changed&effective).sum()),
        classes={int(c):int(np.count_nonzero(cls[changed]==c)) for c in np.unique(cls[changed])},max_abs_m=float(np.max(np.abs(delta))) if len(delta) else 0,
        range_m=[float(delta.min()),float(delta.max())] if len(delta) else [0,0],bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)] if len(yy) else None,
        changed_vs_old_full=int(np.count_nonzero(z[m]!=surfaces['old_full'][m]))))
rows=[]
for ident in (18,34,70,52,102,225):
    s=obj[ident-1];full=lab[s]==ident;m=full&~effective[s];base=next(r for r in prior['rows'] if r['lone']==ident);sy,sx=base['source_yx'];dy,dx=geo.step_at(sy,sx)
    top=float(z[s][m].max());near=m&(z[s]>=top-.5);errors=z[s][near].astype(float)-target[s][near];stages=[]
    for name,a in surfaces.items():
        q=np.asarray(a[s]);iy,ix=np.unravel_index(np.argmax(np.where(m,q,-np.inf)),q.shape)
        inner=nd.binary_erosion(m,iterations=3);residual=q.astype(float)-nd.gaussian_filter(q.astype(float),2)
        stages.append(dict(stage=name,core_m=float(a[sy,sx]),top_m=float(q[iy,ix]),top_yx=[int(s[0].start+iy),int(s[1].start+ix)],residual_sigma2_std_m=float(residual[inner].std())))
    depressions=[]
    for collar in (12.,24.):
        py,px=int(np.ceil(collar/dy))+2,int(np.ceil(collar/dx))+2;y0,y1=max(0,s[0].start-py),min(cls.shape[0],s[0].stop+py);x0,x1=max(0,s[1].start-px),min(cls.shape[1],s[1].stop+px)
        ss=np.s_[y0:y1,x0:x1];mm=(lab[ss]==ident)&dom[ss];assert int((lab[ss]==ident).sum())==int(full.sum())
        for name in ('source','prepared','raw','fit','old_full','F80'):
            q=np.asarray(surfaces[name][ss],float);dep=D._fill_from_edge(q,np.ones(q.shape,bool))-q;closed=mm&(dep>5)
            depressions.append(dict(collar_km=collar,stage=name,max_depth_m=float(dep[mm].max()),cells_over5m=int(closed.sum()),
                water_contacts=int((closed&(np.isin(cls[ss],(0,1,2))|(lake[ss]>0))).sum()),valley_contacts=int((closed&masks['source_valley_active'][ss]).sum())))
    rows.append(dict(lone=ident,bbox=[s[0].start,s[1].start,s[0].stop,s[1].stop],full_footprint_cells=int(full.sum()),source_yx=[sy,sx],stages=stages,
        tied_cells=int(near.sum()),tied_height_min_m=float(z[s][near].min()),tied_target_error_range_m=[float(errors.min()),float(errors.max())],depressions=depressions))
route=next(r for r in read(p/'pass_routes_v19.json') if r['id']==16)
result=dict(seconds=time.perf_counter()-t,controls=controls,rows=rows,pass16=route,raw_summit_findings=report['lone_summit_list'],terrain_accepted=False,
    limitation='Local depression and tie measurements are screens; no complete catchment or artificiality certification. R151 disposition remains separate.')
with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
