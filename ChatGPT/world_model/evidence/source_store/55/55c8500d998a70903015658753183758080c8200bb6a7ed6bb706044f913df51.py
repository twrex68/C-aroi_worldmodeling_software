"""Inventory physical controls and complete held background of the actual tile."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain


def worker(report, profile):
    cfg=load_json(profile)
    for key,ref in cfg['inputs'].items(): assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'],key
    geometry=read(cfg['inputs']['geometry']); b=geometry['bbox']; group=read(cfg['inputs']['group']); a=arrays(group['payload']); gb=group['native_bbox']
    mask=np.unpackbits(a['packed_target_growth_domain'],axis=1,bitorder='little')[:,:gb[3]-gb[2]].astype(bool); del a
    own=mask[b[0]-gb[0]:b[1]-gb[0],b[2]-gb[2]:b[3]-gb[2]].copy();del mask
    terrain=SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path'])
    keys=('kind','feature_id','solid_m','water_m','depth_m','minimum_land_m','bank_contributors','valley_grade_applied')
    retained={k:[] for k in ('native_index',*keys)};counts=dict(water=0,island=0,bank=0,valley=0,finite_minimum=0);queried=0;own_intersections=0
    for y in range(b[0],b[1],8):
        yy,xx=np.mgrid[y:min(y+8,b[1]),b[2]:b[3]];yy=yy.ravel();xx=xx.ravel()
        for start in range(0,len(yy),1024):
            sy,sx=yy[start:start+1024],xx[start:start+1024];v=terrain.sample_native(sy,sx);queried+=len(sy)
            use=(v['kind']!=0)|np.isfinite(v['minimum_land_m'])|(v['bank_contributors']>0)|v['valley_grade_applied']
            counts['water']+=int((v['kind']==1).sum());counts['island']+=int((v['kind']==2).sum());counts['bank']+=int((v['bank_contributors']>0).sum())
            counts['valley']+=int(v['valley_grade_applied'].sum());counts['finite_minimum']+=int(np.isfinite(v['minimum_land_m']).sum())
            own_intersections+=int((use&own[sy-b[0],sx-b[2]]).sum())
            if use.any():
                retained['native_index'].append(sy[use].astype(np.int64)*8192+sx[use])
                for k in keys:retained[k].append(v[k][use].copy())
    saved={k:np.concatenate(v) if v else np.empty(0,np.int64 if k=='native_index' else np.float64) for k,v in retained.items()}
    tiles=[]
    for y in range(b[0],b[1],128):
        for x in range(b[2],b[3],384):
            box=[y,min(y+128,b[1]),x,min(x+384,b[3])];size=(box[1]-box[0])*(box[3]-box[2]);n=int(own[y-b[0]:box[1]-b[0],x-b[2]:box[3]-b[2]].sum())
            if size>n:tiles.append(dict(id='background_%03d'%len(tiles),bbox=box,cells=size-n,owned_cells_excluded=n))
    parts=[dict(part=i//4+1,tiles=tiles[i:i+4],cells=sum(t['cells'] for t in tiles[i:i+4])) for i in range(0,len(tiles),4)]
    # Preserve inherited fine-mode prescription and report its actual model size.
    args=read(cfg['inputs']['args'])['sheets']['lp']['driver']['args'];mode=args[args.index('--iso-mode')+1]
    assert mode=='fine';fiso=geometry['fiso'];h,w=own.shape;mh=max(8,int(round(h*fiso))) if fiso>=1.25 else h
    checks=dict(complete_tile_sampled=queried==7746264,own_source_reused=int(own.sum())==2383909,
        background_count_exact=sum(t['cells'] for t in tiles)==queried-int(own.sum()),
        sparse_controls_sorted=bool(np.all(np.diff(saved['native_index'])>0)),movable_source_still_excludes_physical_controls=own_intersections==0,
        no_unimplemented_island_in_background=counts['island']==0,no_saral_bank_overlap=counts['bank']==0,no_saral_valley_overlap=counts['valley']==0)
    dest=report.parent/'CARRAND_NORTHERN_BACKGROUND_CONTROLS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**saved)
    out=report.parent/'CARRAND_NORTHERN_BACKGROUND_PLAN_v1.json'
    write_new_json(out,dict(passed=all(checks.values()),inputs=cfg['inputs'],checks=checks,native_bbox=b,cells=queried,
        movable_source_cells=int(own.sum()),background_cells=queried-int(own.sum()),physical_controls=counts,retained_control_cells=len(saved['native_index']),
        tiles=tiles,parts=parts,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        driver_iso_mode=mode,native_fiso=fiso,native_shape=[h,w],model_shape=[mh,w],model_cells=mh*w,
        full_driver_prepared=False,terrain_grown=False,
        scope='Complete actual tile background inventory and physical-control sampling; source fields still require bounded exports. Uses inherited fine mode, with actual registered cell aspect. Movable source is reused from v75.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
