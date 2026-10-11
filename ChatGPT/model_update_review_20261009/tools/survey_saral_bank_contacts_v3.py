"""Native-cell survey of actual changed bank targets and source ownership."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_saral_terrain_reader_v6 as reader
import carrand_saral_terrain_reader_v5 as inherited
import saral_width_revision_reader_v1 as width_reader
import carrand_saral_terrain_reader_v3 as previous
import carrand_saral_terrain_reader_v1 as original
import saral_bank_preview_v2 as bank
import saral_continuous_terrain_v2 as continuous
import carrand_water_terrain_reader_v1 as water
import carrand_falls_terrain_reader_v1 as falls
import carrand_lake_reconstruction_v1 as reconstruction
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_bank_contacts_v3.json'


def worker(report):
    p=load_json(PROFILE)
    for row in p['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    t=reader.SaralSystemTerrain(ROOT/p['inputs']['composed']['path']);bm=t.bank_model;s=bm.banks['chainage_km']
    own=load_json(ROOT/p['inputs']['ownership']['path']);comp=load_json(ROOT/own['inputs']['components']['path']);bbox=own['bbox']
    def payload(c,keys):
        r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
        with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in keys}
    with np.load(ROOT/p['inputs']['historical_locator_mask']['path'],allow_pickle=False) as f:historical=f['water_feature_id']
    fields=payload(own,['class12_plain_candidate','generated_feature_except_pass_cols']);fields.update(payload(comp,['cls','source_protect']))
    groups=[dict(id=o['id'],code=i+1,side=o['side'],core_km=o['core_km'],support_km=[o['core_km'][0]-40,o['core_km'][1]+40]) for i,o in enumerate(bm.bank_record['openings'])]
    groups += [dict(id='S1',code=5,side='both',core_km=[350,430],support_km=[315,465]),dict(id='S2',code=6,side='both',core_km=[1140,1220],support_km=[1105,1255]),dict(id='D1',code=7,side='both',core_km=[785,920],support_km=[755,950]),dict(id='D2',code=8,side='both',core_km=[1600,1655],support_km=[1575,1680])]
    chunks=[];scanned=0;excluded=0;outside=0
    lo=np.floor(t.bank_lo).astype(int);hi=np.ceil(t.bank_hi).astype(int)+1
    for y0 in range(lo[0],hi[0],4):
        y,x=np.meshgrid(np.arange(y0,min(y0+4,hi[0])),np.arange(lo[1],hi[1]),indexing='ij');y=y.ravel();x=x.ravel();scanned+=len(y)
        raw=bm.sample_native(y,x);use=raw['bank_changed']&np.isfinite(raw['minimum_land_m']);ii=np.flatnonzero(use)
        if not len(ii):continue
        existing=t.base.sample_native(y[ii],x[ii]);keep=existing['kind']==0;excluded+=int((~keep).sum());ii=ii[keep]
        iy=y[ii]-bbox[0];ix=x[ii]-bbox[2];inside=(iy>=0)&(iy<bbox[1]-bbox[0])&(ix>=0)&(ix<bbox[3]-bbox[2]);outside+=int((~inside).sum());ii=ii[inside];iy=iy[inside];ix=ix[inside]
        seg=raw['segment'][ii];f=raw['fraction'][ii];along=s[seg]*(1-f)+s[seg+1]*f;left=raw['signed_distance_km'][ii]>=0;zone=np.zeros(len(ii),np.uint8);core=np.zeros(len(ii),bool)
        for g in groups:
            sel=(along>g['support_km'][0])&(along<g['support_km'][1]);sel &= (left if g['side']=='left' else ~left) if g['side']!='both' else True
            zone[sel]=g['code'];core[sel]=(along[sel]>=g['core_km'][0])&(along[sel]<=g['core_km'][1])
        # Station interpolation spreads a ramp edge by at most one station interval.
        for g in groups:
            distance=np.maximum.reduce([g['support_km'][0]-along,along-g['support_km'][1],np.zeros(len(along))]);side_ok=(left if g['side']=='left' else ~left) if g['side']!='both' else np.ones(len(left),bool)
            edge=(zone==0)&side_ok&(distance<=np.max(np.diff(s)));zone[edge]=g['code']
        inner=raw['distance_km'][ii]<=raw['inner_plain_distance_km'][ii]
        z=raw['minimum_land_m'][ii];coarse=map_coordinates(t.coarse,[(y[ii]-t.origin[0])/t.step,(x[ii]-t.origin[1])/t.step],order=1,mode='nearest')
        chunks.append(dict(native_yx=np.c_[y[ii],x[ii]].astype(np.int32),zone=zone,core=core,inner=inner,cls=fields['cls'][iy,ix],protected=fields['source_protect'][iy,ix],historical_locator=historical[iy,ix],plain=fields['class12_plain_candidate'][iy,ix],feature=fields['generated_feature_except_pass_cols'][iy,ix],target_m=z,coarse_m=coarse,chainage_km=along))
    a={k:np.concatenate([c[k] for c in chunks]) for k in chunks[0]};rows=[]
    for g in groups:
        metrics=[]
        for name,sel in [('full',(a['zone']==g['code'])),('inner_core',(a['zone']==g['code'])&a['core']&a['inner'])]:
            n=int(sel.sum());classes,counts=np.unique(a['cls'][sel],return_counts=True);delta=a['target_m'][sel]-a['coarse_m'][sel]
            metrics.append(dict(part=name,cells=n,plain_cells=int((sel&a['plain']).sum()),feature_cells=int((sel&a['feature']).sum()),protected_cells=int((sel&a['protected']).sum()),protected_nonplain_cells=int((sel&a['protected']&~a['plain']).sum()),class3_inside_old_saral_locator=int((sel&(a['cls']==3)&(a['historical_locator']==6)).sum()),class3_outside_old_saral_locator=int((sel&(a['cls']==3)&(a['historical_locator']!=6)).sum()),classes={str(int(k)):int(v) for k,v in zip(classes,counts)},target_minus_coarse_min_max_m=[float(delta.min()),float(delta.max())] if n else []))
        rows.append(dict(**g,metrics=metrics))
    path=report.parent/'SARAL_BANK_CONTACTS_v3.npz'
    with path.open('xb') as f:np.savez_compressed(f,**a)
    checks=dict(all_finite_targets=bool(np.isfinite(a['target_m']).all()),survey_nonempty=len(a['zone'])>0,all_contacts_within_owned_context=outside==0,all_actual_transition_cells_classified=bool(np.all(a['zone']>0)))
    rec=dict(inputs=p['inputs'],payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)),checks=checks,scanned_native_cells=scanned,bank_target_cells=len(a['zone']),excluded_existing_water_or_island_cells=excluded,outside_ownership_target_cells=outside,unlabelled_transition_cells=int((a['zone']==0).sum()),groups=rows,scope='Every native cell centre in the conservative changed-bank envelope, excluding accepted wet/island geometry. Historical source ownership and target-to-coarse-datum differences, not a source-terrain cut/fill, subcell clearance or permission to remove features.',terrain_adopted=False)
    out=report.parent/'SARAL_BANK_CONTACTS_v3.json';write_new_json(out,rec);write_new_json(report,dict(passed=bool(all(checks.values())),checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,inherited,width_reader,previous,original,bank,continuous,water,falls,reconstruction,inv]]))
