"""Survey actual tributary wet/bank sample contacts against source ownership."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_branch_banks_v1 as branch
import saral_wet_network_v2 as network
import saral_confluence_reader_v2 as cr
import saral_width_revision_reader_v1 as mr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_tributary_bank_survey_v1.json'

def payload(c,keys=None):
    r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in (keys or f.files)}

def batch(model,pts):
    parts=[model.sample_xyz(pts[i:i+512]) for i in range(0,len(pts),512)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    main=mr.SaralWidthRevision(ROOT/p['inputs']['main']['path']);net=network.SaralWetNetwork(main,ROOT/p['inputs']['tributaries']['path']);own=load_json(ROOT/p['inputs']['ownership']['path']);box=own['bbox'];fields=payload(own,['generated_feature_except_pass_cols','class12_plain_candidate']);comp=load_json(ROOT/own['inputs']['components']['path']);fields.update(payload(comp,['cls','source_protect']))
    with np.load(ROOT/p['inputs']['regional_support']['path'],allow_pickle=False) as f:coarse=f['coarse_plain_datum_m'];origin=f['native_origin_yx']
    step=load_json(ROOT/p['inputs']['scaffold']['path'])['parameters']['coarse_step_native_cells'];results=[];checks={};saved=[]
    for k,m in enumerate(net.models[1:],1):
        row=net.rows[k];b=branch.SaralBranchBanks(m.data,main,row);s=m.data['chainage_km'];ss=np.linspace(0,s[-1],int(np.ceil(s[-1]/p['sample_spacing_km']))+1);i=np.clip(np.searchsorted(s,ss,side='right')-1,0,len(s)-2);f=(ss-s[i])/(s[i+1]-s[i]);angle=f*m.theta[i];centre=np.cos(angle)[:,None]*m.a[i]+np.sin(angle)[:,None]*m.tangent[i]
        def value(key):return m.data[key][i]*(1-f)+m.data[key][i+1]*f
        half=value('width_km')/2;points=[];expect=[];stypes=[]
        for side,sign in [('left',1),('right',-1)]:
            terrace=value('terrace_km')*(1 if side=='left' else .8);rise=value(side+'_rim_above_water_m');wall=(rise-b.terrace_height)/np.tan(np.radians(value(side+'_angle_deg')))/1000
            for tag,offset,height in [('shore',half+1e-5,None),('terrace',half+terrace,np.full(len(ss),b.terrace_height)),('wall',half+terrace+wall*.5,None),('rim',half+terrace+wall,rise)]:
                off=sign*offset;pts=np.cos(off/main.radius)[:,None]*centre+np.sin(off/main.radius)[:,None]*m.normal[i];points.append(pts);expect.append(np.full(len(ss),np.nan) if height is None else value('water_m')+height);stypes.extend([side+'_'+tag]*len(ss))
        pts=np.concatenate(points);expected=np.concatenate(expect);raw=batch(b,pts);wet=net.sample_xyz(pts) if len(pts)<=32768 else batch(net,pts);target=raw['minimum_land_m'];ny,nx=main.native(pts);iy=np.rint(ny).astype(int)-box[0];ix=np.rint(nx).astype(int)-box[2];inside=(iy>=0)&(iy<fields['cls'].shape[0])&(ix>=0)&(ix<fields['cls'].shape[1]);dry=np.isfinite(target)&~wet['wet'];use=dry&inside
        feat=np.zeros(len(pts),bool);plain=feat.copy();protect=feat.copy();cl=np.zeros(len(pts),np.uint8)
        for name,dest in [('generated_feature_except_pass_cols',feat),('class12_plain_candidate',plain),('source_protect',protect),('cls',cl)]:dest[inside]=fields[name][iy[inside],ix[inside]]
        source=map_coordinates(coarse,[(ny-origin[0])/step,(nx-origin[1])/step],order=1,mode='nearest');delta=target-source
        # Directly compare rank-specific heights only when the intended segment
        # remains nearest; curved rays may be owned by a competing arc.
        intended=np.tile(i,8);unambiguous=(raw['segment']==intended)&np.isfinite(expected)&np.isfinite(target);error=float(np.max(abs(target[unambiguous]-expected[unambiguous]),initial=0))
        checks[row['id']+'_accepted_terrace_and_rim_heights']=error<1e-6
        checks[row['id']+'_finite_dry_samples']=bool(dry.any() and np.isfinite(source[dry]).all())
        checks[row['id']+'_ownership_coverage']=not bool((dry&~inside).any())
        entry=dict(id=row['id'],rank=row['rank'],dry_terrace_height_m=b.terrace_height,query_samples=len(pts),finite_dry_samples=int(dry.sum()),water_priority_exclusions=int((np.isfinite(target)&wet['wet']).sum()),competing_nearest_arc_samples=int((raw['segment']!=intended).sum()),maximum_unambiguous_profile_error_m=error,missing_ownership_samples=int((dry&~inside).sum()),plain_samples=int((use&plain).sum()),generated_feature_samples=int((use&feat).sum()),protected_samples=int((use&protect).sum()),target_minus_source_min_max_m=[float(delta[use].min()),float(delta[use].max())],source_above_target_samples=int((use&(delta<0)).sum()))
        results.append(entry)
        # Keep contact examples and the selected moved head for the next join study.
        choose=use&feat
        if row['id']=='saral.11.1.1':choose=use
        if choose.any():saved.append(dict(branch_index=np.full(int(choose.sum()),k,np.int16),native_yx=np.c_[ny[choose],nx[choose]],target_m=target[choose],source_m=source[choose],feature=feat[choose],plain=plain[choose],protected=protect[choose]))
    allsaved={key:np.concatenate([v[key] for v in saved]) for key in saved[0]} if saved else {};dest=report.parent/'SARAL_TRIBUTARY_BANK_SURVEY_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**allsaved)
    out=report.parent/'SARAL_TRIBUTARY_BANK_SURVEY_v1.json';rec=dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,branches=results,totals={key:sum(r[key] for r in results) for key in ['query_samples','finite_dry_samples','water_priority_exclusions','competing_nearest_arc_samples','missing_ownership_samples','plain_samples','generated_feature_samples','protected_samples']},scope='Eight bank rays per <=250 m station, with actual nearest-arc ownership, full-network wet exclusions and nearest-native source membership. Rank-specific 12/8/4 m terraces now respected. This is sampled footprint evidence, not full native/swept area clearance, production terrain, a dry-bank union or hydrology.',terrain_adopted=False)
    write_new_json(out,rec);write_new_json(report,dict(passed=all(checks.values()),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),totals=rec['totals']))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [branch,network,cr,mr,banks,original,inv]]))
