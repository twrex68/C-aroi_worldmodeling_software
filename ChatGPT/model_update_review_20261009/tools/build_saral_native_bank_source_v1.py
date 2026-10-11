"""Deliver the complete native bank-source controls through the combined reader."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_saral_terrain_reader_v8 as reader
import carrand_saral_terrain_reader_v7 as wet_prior
import saral_bank_join_reader_v1 as joined
import saral_branch_banks_v1 as branch
import carrand_saral_terrain_reader_v6 as previous
import carrand_saral_terrain_reader_v5 as inherited
import carrand_saral_terrain_reader_v3 as older
import carrand_saral_terrain_reader_v1 as original
import saral_wet_network_v2 as network
import saral_confluence_reader_v2 as confluence
import saral_width_revision_reader_v1 as widths
import saral_bank_preview_v2 as bank
import saral_continuous_terrain_v2 as continuous
import carrand_water_terrain_reader_v1 as water
import carrand_falls_terrain_reader_v1 as falls
import carrand_lake_reconstruction_v1 as reconstruction
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_native_bank_source_v1.json'
MODULES=[reader,wet_prior,joined,branch,previous,inherited,older,original,network,confluence,widths,bank,continuous,water,falls,reconstruction,inv]
def worker(report):
    p=load_json(PROFILE);r=p['control'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];t=reader.SaralSystemTerrain(ROOT/r['path']);box=t.bank_source_bbox;shape=t.bank_source_code.shape;possible=np.zeros(shape,bool);scanned=0;outside=0
    for k,m in enumerate(t.bank_join.models):
        par=t.bank_join.parameters
        if k==0:reach=max(np.max(m.banks[x+'_distance_from_shore_km'][:,-1]+m.data['width_km']/2) for x in ['left','right'])+par['main_outer_join_km']
        else:
            rise=max(m.data[x+'_rim_above_water_m'].max() for x in ['left','right']);angle=min(m.data[x+'_angle_deg'].min() for x in ['left','right']);reach=m.data['width_km'].max()/2+m.data['terrace_km'].max()+rise/np.tan(np.radians(angle))/1000+float(np.max(m.data.get('outer_join_km',par['branch_outer_join_km'][str(t.network.rows[k]['rank'])])))
        line=m.data['native_yx'];delta=(reach+float(m.theta.max()*m.radius)/2)/m.radius;tr=m.transform;maxlat=float(np.max(abs(tr[3]+tr[5]*line[:,0])));dlat=np.degrees(delta);dlon=np.degrees(np.arcsin(np.sin(delta)/np.cos(np.radians(maxlat))));pad=np.array([dlat/abs(tr[5]),dlon/abs(tr[1])])+2;lo=np.floor(line.min(axis=0)-pad).astype(int);hi=np.ceil(line.max(axis=0)+pad).astype(int)+1
        for y0 in range(lo[0],hi[0],4):
            yy,xx=np.meshgrid(np.arange(y0,min(y0+4,hi[0])),np.arange(lo[1],hi[1]),indexing='ij');yy=yy.ravel();xx=xx.ravel()
            for start in range(0,len(yy),512):
                y=yy[start:start+512];x=xx[start:start+512];raw=m.sample_native(y,x);i=raw['segment'];f=raw['fraction'];rim=raw['rim_distance_km'];scanned+=len(y)
                if k==0:
                    def val(key):
                        a=m.banks[key];return a[i]*(1-f[:,None])+a[i+1]*f[:,None]
                    edge=np.where(raw['signed_distance_km']>=0,val('left_distance_from_shore_km')[:,-1],val('right_distance_from_shore_km')[:,-1]);rim=np.where(raw['bank_changed'],raw['width_km']/2+edge,rim);join=par['main_outer_join_km']
                else:
                    a=m.data.get('outer_join_km');join=par['branch_outer_join_km'][str(t.network.rows[k]['rank'])] if a is None else a[i]*(1-f)+a[i+1]*f
                use=(raw['distance_km']>=raw['width_km']/2)&(raw['distance_km']<rim+join);iy=y-box[0];ix=x-box[2];inside=(iy>=0)&(ix>=0)&(iy<shape[0])&(ix<shape[1]);outside+=int((use&~inside).sum());use&=inside;possible[iy[use],ix[use]]=True
    yy,xx=np.nonzero(possible);yy+=box[0];xx+=box[2];saved=[];wetexcluded=0;checks={};maximum_influence=0
    keys=['bank_shape_target_m','bank_target_m','bank_influence','bank_core','bank_contributors','bank_source_kind','bank_source_protected','bank_mean_held','bank_requires_feature_fit','bank_requires_mean_fit','bank_source_unclassified','regional_support_m']
    for start in range(0,len(yy),1024):
        y=yy[start:start+1024];x=xx[start:start+1024];z=t.sample_native(y,x);use=z['bank_contributors']>0;wetexcluded+=int((z['kind']>0).sum());entry={key:z[key][use] for key in keys};entry['native_yx']=np.c_[y[use],x[use]];saved.append(entry)
    a={key:np.concatenate([q[key] for q in saved]) for key in [*keys,'native_yx']};code=a['bank_source_kind'];checks['all_support_within_source_extent']=outside==0;checks['every_bank_target_finite']=bool(np.isfinite(a['bank_shape_target_m']).all());checks['all_ownership_classified']=not bool(a['bank_source_unclassified'].any());checks['influence_bounded']=bool(((a['bank_influence']>=0)&(a['bank_influence']<=1+1e-12)).all());checks['mapped_features_never_direct_plain_targets']=bool(np.isnan(a['bank_target_m'][code==2]).all());checks['held_means_never_direct_plain_targets']=bool(np.isnan(a['bank_target_m'][a['bank_mean_held']]).all());checks['direct_plain_targets_exact']=bool(np.array_equal(a['bank_target_m'][np.isfinite(a['bank_target_m'])],a['bank_shape_target_m'][np.isfinite(a['bank_target_m'])]));checks['unique_source_keys']=len(np.unique(a['native_yx'],axis=0))==len(code)
    stats=dict(scanned_envelope_centres_with_repeats=scanned,possible_unique_centres=len(yy),delivered_dry_bank_centres=len(code),water_or_island_priority_exclusions=wetexcluded,outside_support_centres=outside,source_kind_counts={str(int(v)):int(n) for v,n in zip(*np.unique(code,return_counts=True))},protected_centres=int(a['bank_source_protected'].sum()),held_plain_controls=int(a['bank_mean_held'].sum()),maximum_bank_contributors=int(a['bank_contributors'].max()),influence_min_max=[float(a['bank_influence'].min()),float(a['bank_influence'].max())])
    dest=report.parent/'SARAL_NATIVE_BANK_SOURCE_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**a)
    out=report.parent/'SARAL_NATIVE_BANK_SOURCE_v1.json';rec=dict(control=p['control'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),measurements=stats,scope='Complete native centre bank-source control extraction for main and all tributaries through combined reader v8. Water/island priority retained. Local feature fitting and held means are explicit gates, not flattened terrain. Subcell continuity and production-stage execution remain separate.',terrain_adopted=False);write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,measurements=stats,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in MODULES]))
