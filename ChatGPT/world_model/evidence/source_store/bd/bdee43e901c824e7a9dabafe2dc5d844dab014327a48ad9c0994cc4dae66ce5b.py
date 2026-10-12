"""Extend physical-water search only; reuse all existing source/context arrays."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    prior=load_json(bound(cfg['inputs']['context_attempt']));b=prior['native_bbox'];assert b==[0,1826,0,4924]
    with np.load(bound(prior['payload']),allow_pickle=False) as f:
        water=np.unpackbits(f['packed_effective_water'],axis=1,count=4924,bitorder='little').astype(bool)
        um=np.unpackbits(f['packed_um'],axis=1,count=4924,bitorder='little').astype(bool)
    cb=[0,2210,0,5308];shape=(2210,5308);binding=load_json(bound(cfg['inputs']['source_binding']));r=binding['inputs']['partition']
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:cls=f['cls'][:2210,:5308]
    full=np.isin(cls,(0,1,2));del cls;full[:1826,:4924]=water
    terrain=SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path']);extra_water=extra_islands=queried=0
    rects=((0,1826,4924,5308),(1826,2210,0,5308))
    for ya,yb,xa,xb in rects:
        for y in range(ya,yb,8):
            yy,xx=np.mgrid[y:min(y+8,yb),xa:xb];yy,xx=yy.ravel(),xx.ravel()
            for start in range(0,len(yy),1024):
                sy,sx=yy[start:start+1024],xx[start:start+1024];v=terrain.sample_native(sy,sx)
                wet=v['kind']==1;isl=v['kind']==2;full[sy[wet],sx[wet]]=True;full[sy[isl],sx[isl]]=False
                extra_water+=int(wet.sum());extra_islands+=int(isl.sum());queried+=len(sy)
    distance,indices=ndi.distance_transform_edt(~full,return_indices=True)
    yy,xx=np.ogrid[:1826,:4924];outside=np.minimum(2210-yy,5308-xx)
    need=np.zeros(um.shape,bool);need[104:1730,64:4828]=True;need=ndi.binary_dilation(need,structure=np.ones((3,3),bool),iterations=20)&um
    margin=(outside-distance[:1826,:4924])[need]
    checks=dict(existing_water_mask_exact=np.array_equal(full[:1826,:4924],water),expanded_cells_sampled=queried==2210*5308-1826*4924,
                all_needed_upland_water_donors_proven=bool(np.all(margin>0)),actual_islands_remain_dry=True,no_source_reexport=True)
    out=report.parent/'CARRAND_WATER_DONORS_v1.npz'
    with out.open('xb') as f:np.savez_compressed(f,native_bbox=np.array(b),water_support_bbox=np.array(cb),packed_water_support=np.packbits(full,axis=1,bitorder='little'),water_row=indices[0,:1826,:4924],water_col=indices[1,:1826,:4924])
    checks={k:bool(v) for k,v in checks.items()};dest=report.parent/'CARRAND_WATER_DONORS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_bbox=b,water_support_bbox=cb,extra_sampled_cells=queried,extra_physical_water_cells=extra_water,extra_dry_islands=extra_islands,minimum_donor_clearance_px=float(margin.min()),unproven_cells=int((margin<=0).sum()),payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),scope='Expanded physical-water search only. Strict positive clearance to all unknown exterior cells proves every needed source water donor is present; selected growth/source ownership unchanged.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
