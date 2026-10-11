"""Check the adopted wider shoulder against the reviewed surface and source ownership."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_bank_join_candidate_v2 as candidate
import saral_branch_banks_v1 as branch
import saral_wet_network_v2 as network
import saral_confluence_reader_v2 as confluence
import saral_width_revision_reader_v1 as mr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_head_land_adopted_verify_v1.json'
def batch(model,pts):
    parts=[model.sample_xyz(pts[i:i+1024]) for i in range(0,len(pts),1024)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}
def arrays(r,keys=None):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in (keys or f.files)}
def worker(report):
    p=load_json(PROFILE);inp=p['inputs']
    for r in inp.values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    ap=load_json(ROOT/inp['head_land_approval']['path']);assert ap['approved'] and ap['selected_option']=='wide'
    opt=load_json(ROOT/inp['options']['path']);saved=arrays(opt['payload']);main=mr.SaralWidthRevision(ROOT/inp['main']['path']);net=network.SaralWetNetwork(main,ROOT/inp['tributaries']['path']);k=net.ids.index(ap['branch']);m=net.models[k]
    a=arrays(inp['regional_support']);coarse=a['coarse_plain_datum_m'];origin=a['native_origin_yx'];step=load_json(ROOT/inp['scaffold']['path'])['parameters']['coarse_step_native_cells'];model=candidate.SaralBankJoinCandidate(net,coarse,origin,step,p['parameters'])
    centre=m.xyz(*m.data['native_yx'][0]);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(centre,east);axis=saved['axis_km'];xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);direction=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);pts=(np.cos(rho/main.radius)[...,None]*centre+np.sin(rho/main.radius)[...,None]*direction).reshape(-1,3);out=batch(model,pts)
    checks={}
    for field in ['solid_m','wet','water_m','depth_m','regional_m']:checks['reviewed_wide_'+field+'_exact']=np.array_equal(out[field].reshape(xx.shape),saved['wide_'+field],equal_nan=True)
    # A conservative native bounding rectangle covers all altered segments,
    # including the endpoint beyond 8 km where interpolation finishes its taper.
    join=m.data['outer_join_km'];end=min(np.flatnonzero(join>1)[-1]+1,len(join)-1);line=m.data['native_yx'][:end+1];b=model.models[k];rise=max(m.data[x+'_rim_above_water_m'].max() for x in ['left','right']);angle=min(m.data[x+'_angle_deg'].min() for x in ['left','right']);reach=m.data['width_km'].max()/2+m.data['terrace_km'].max()+rise/np.tan(np.radians(angle))/1000+join.max();delta=(reach+float(m.theta[:end].max()*m.radius)/2)/m.radius;t=main.transform;maxlat=float(np.max(abs(t[3]+t[5]*line[:,0])));dlat=np.degrees(delta);dlon=np.degrees(np.arcsin(np.sin(delta)/np.cos(np.radians(maxlat))));pad=np.array([dlat/abs(t[5]),dlon/abs(t[1])])+2;lo=np.floor(line.min(axis=0)-pad).astype(int);hi=np.ceil(line.max(axis=0)+pad).astype(int);ny,nx=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1),indexing='ij');native=np.c_[ny.ravel(),nx.ravel()];npts=main.xyz(*native.T);raw=batch(b,npts);seg=raw['segment'];frac=raw['fraction'];j=join[seg]*(1-frac)+join[seg+1]*frac;footprint=(j>1)&(raw['distance_km']<=raw['rim_distance_km']+j);wet=batch(net,npts)['wet'];dry=footprint&~wet
    own=load_json(ROOT/inp['ownership']['path']);box=own['bbox'];fields=arrays(own['payload'],['generated_feature_except_pass_cols','class12_plain_candidate']);comp=load_json(ROOT/own['inputs']['components']['path']);fields.update(arrays(comp['payload'],['cls','source_protect']));iy=native[:,0]-box[0];ix=native[:,1]-box[2];inside=(iy>=0)&(ix>=0)&(iy<fields['cls'].shape[0])&(ix<fields['cls'].shape[1]);checks['whole_native_envelope_ownership_available']=bool(inside.all());counts={name:int(fields[name][iy[dry],ix[dry]].astype(bool).sum()) for name in ['generated_feature_except_pass_cols','class12_plain_candidate','source_protect']};checks['expanded_dry_native_footprint_is_plain']=counts['class12_plain_candidate']==int(dry.sum());checks['no_native_generated_feature_contact']=counts['generated_feature_except_pass_cols']==0;checks['no_native_protection_contact']=counts['source_protect']==0
    # Also audit the much denser displayed footprint, independently of native centres.
    sy,sx=main.native(pts);si=np.rint(sy).astype(int)-box[0];sj=np.rint(sx).astype(int)-box[2];dd=~out['wet'];dense={name:int(fields[name][si[dd],sj[dd]].astype(bool).sum()) for name in ['generated_feature_except_pass_cols','source_protect']};checks['review_grid_no_feature_or_protection_contact']=not any(dense.values())
    stats=dict(native_envelope_yx=[lo.tolist(),hi.tolist()],native_envelope_centres=len(native),expanded_dry_native_footprint_centres=int(dry.sum()),source_counts=counts,review_grid_queries=len(pts),dense_dry_contacts=dense,maximum_surface_difference_m=float(np.max(abs(out['solid_m']-saved['wide_solid_m'].ravel()))),interpolated_taper_end_current_km=float(m.data['chainage_km'][end]))
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),measurements=stats,scope='Exact replay of the selected displayed bank surface; expanded native shoulder footprint and dense review grid ownership checked. Full bank union, hydraulic divide, production terrain and regional mean reconciliation remain separate.'))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [candidate,branch,network,confluence,mr,banks,original,inv]]))
