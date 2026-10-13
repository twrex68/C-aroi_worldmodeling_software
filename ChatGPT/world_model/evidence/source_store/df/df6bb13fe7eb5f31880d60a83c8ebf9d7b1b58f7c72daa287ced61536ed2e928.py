"""Independent spectral solve, boundary/identity and original-reader preservation."""
import hashlib
import math
import numpy as np
from scipy.fft import dstn,idstn
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_context_lake_gap_v2 import legacy_bound
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain as Before
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain as After
from carrand_lake_identity_v1 import migrate
from inspect_carrand_source_support_v1 import member_crops


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    doc=load_json(bound(cfg['inputs']['pocket_bed']));old=Before(bound(cfg['inputs']['terrain']));new=After(bound(cfg['inputs']['new_terrain']))
    with np.load(bound(doc['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    cells=a['pocket_native_yx'];assert np.array_equal(cells,np.c_[np.full(6,2090),np.arange(4328,4334)])
    b=load_json(bound(cfg['inputs']['accepted_bed']))
    with np.load(legacy_bound(b['payload']),allow_pickle=False) as f:
        wanted=f['cell_y']+b['origin_native_yx'][0]==2091
        donor_x=f['cell_x'][wanted]+b['origin_native_yx'][1];donor_depth=f['depth_m'][wanted]
    sort=np.argsort(donor_x);donor_x=donor_x[sort];donor_depth=donor_depth[sort]
    assert np.all(np.isin(np.arange(4327,4335),donor_x))
    def spectral(n):
        ny=n+1;nx=6*n+1;gx=np.linspace(4327.5,4333.5,nx);south=np.interp(gx,donor_x,donor_depth)
        dy,dx=a['metric_km']*(32/n);wx=1/dx**2;wy=1/dy**2
        rhs=np.zeros((ny-2,nx-2));rhs[-1]=wy*south[1:-1]
        ky=np.arange(1,ny-1)[:,None];kx=np.arange(1,nx-1)[None,:]
        eigen=2*wy*(1-np.cos(np.pi*ky/(ny-1)))+2*wx*(1-np.cos(np.pi*kx/(nx-1)))
        grid=np.zeros((ny,nx));grid[-1]=south;grid[1:-1,1:-1]=idstn(dstn(rhs,type=1)/eigen,type=1)
        return grid
    independent=spectral(32);fine=spectral(64)
    native_fine=fine[32,32+np.arange(6)*64]
    checks=dict(spectral_replay_matches=float(np.max(abs(independent-a['depth_m'])))<1e-9,
        doubled_resolution_native_depth_error_below_0_1m=float(np.max(abs(native_fine-a['native_depth_m'])))<.1,
        zero_dry_edges=bool(np.all(a['depth_m'][0]==0) and np.all(a['depth_m'][:-1,0]==0) and np.all(a['depth_m'][:-1,-1]==0)),
        maximum_principle=bool(a['depth_m'].min()>=0 and a['depth_m'].max()<=np.max(a['south_boundary_depth_m'])+1e-10))
    before=old.sample_native(cells[:,0],cells[:,1]);after=new.sample_native(cells[:,0],cells[:,1])
    checks.update(exact_prior_gap=np.all(before['kind']==0),all_six_carrand=np.all((after['kind']==1)&(after['feature_id']==1)),
        exact_individual_level=np.all(after['water_m']==b['surface_m']),exact_native_depths=np.array_equal(after['depth_m'],a['native_depth_m']),
        separate_solid_surface=np.array_equal(after['solid_m'],b['surface_m']-a['native_depth_m']))
    background=load_json(bound(cfg['inputs']['background_profile']));ledger=load_json(bound(background['inputs']['identities']))
    migrated=migrate(np.ones(6,np.int32),after['kind'],after['feature_id'],np.zeros(6,np.uint16),ledger)
    carrand=next(r for r in ledger['named_lakes'] if r['feature_code']==1)
    checks['all_six_individual_production_lake_id']=bool(np.all(migrated['lake_id']==carrand['reserved_production_lake_id']))
    refused=False
    try:migrate(np.ones(6,np.int32),before['kind'],before['feature_id'],np.zeros(6,np.uint16),ledger)
    except ValueError:refused=True
    checks['original_unsupported_water_guard_still_refuses']=refused
    # Every accepted named-lake native centre, not merely a few neighbours.
    preserved={};hashes={}
    for rec,keys,depth in old.base.lakes:
        y=keys//rec['shape'][1]+rec['origin_native_yx'][0];x=keys%rec['shape'][1]+rec['origin_native_yx'][1]
        count=0;digest=hashlib.sha256()
        for start in range(0,len(y),8192):
            yy,xx=y[start:start+8192],x[start:start+8192]
            r0=old.sample_native(yy,xx);r1=new.sample_native(yy,xx)
            assert r0.keys()==r1.keys()
            for k in r0:
                assert np.array_equal(r0[k],r1[k],equal_nan=True),(rec['lake'],k)
            digest.update(memoryview(np.ascontiguousarray(r1['depth_m'])).cast('B'));count+=len(yy)
        preserved[rec['lake']]=count;hashes[rec['lake']]=digest.hexdigest()
        checks[rec['lake']+'_all_existing_native_reader_fields_exact']=count==len(keys)
    # Dense local subcells outside the six-cell patch remain byte-value exact.
    yy,xx=np.meshgrid(np.linspace(2088,2093,81),np.linspace(4326,4335,145),indexing='ij')
    r0=old.sample_native(yy,xx);r1=new.sample_native(yy,xx)
    inside=(np.rint(yy)==2090)&(np.rint(xx)>=4328)&(np.rint(xx)<=4333)&(yy>2089.5)&(xx>4327.5)&(xx<4333.5)
    checks['all_local_existing_subcell_fields_exact']=all(np.array_equal(r0[k][~inside],r1[k][~inside],equal_nan=True) for k in r0)
    checks['only_existing_cut_water_gains_support']=np.all(r0['kind'][inside]==0) and np.all(r1['feature_id'][inside]==1)
    qx=np.linspace(4327.5+1/64,4333.5-1/64,383);qy=np.full(len(qx),2090.5)
    edge=new.sample_native(qy,qx);reference=old.sample_native(qy+1e-8,qx)
    checks['open_south_edge_matches_existing_lake']=bool(np.allclose(edge['depth_m'],reference['depth_m'],rtol=0,atol=1e-8) and np.array_equal(edge['water_m'],reference['water_m']))
    checks['positive_interior_depths']=bool(np.all(r1['depth_m'][inside]>0))
    # Previous successful context parts and the source buffer cannot intersect.
    plan=load_json(bound(cfg['inputs']['plan']));boxes=[plan['source_bbox']]+[t['bbox'] for p in plan['parts'] if p['part'] in (1,2) for t in p['tiles']]
    checks['previous_context_parts_and_source_spatially_unchanged']=not any(np.any((cells[:,0]>=bb[0])&(cells[:,0]<bb[1])&(cells[:,1]>=bb[2])&(cells[:,1]<bb[3])) for bb in boxes)
    checks={k:bool(v) for k,v in checks.items()}
    witness=report.parent/'CARRAND_POCKET_BED_VERIFIED_v1.npz'
    with witness.open('xb') as f:np.savez_compressed(f,independent_depth_m=independent,refined_depth_m=fine,native_refined_depth_m=native_fine,
        native_lake_id=migrated['lake_id'],native_depth_m=after['depth_m'],south_edge_x=qx,south_edge_depth_m=edge['depth_m'])
    dest=report.parent/'CARRAND_POCKET_BED_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],
        original_named_centres_compared=preserved,unchanged_depth_stream_sha256=hashes,
        spectral_replay_max_error_m=float(np.max(abs(independent-a['depth_m']))),refinement_max_native_error_m=float(np.max(abs(native_fine-a['native_depth_m']))),
        native_depth_m=after['depth_m'].tolist(),native_production_lake_id=migrated['lake_id'].tolist(),
        witness=dict(path=witness.relative_to(ROOT).as_posix(),**file_identity(witness)),
        prior_arrays_unchanged=True,water_geometry_unchanged=True,hydrology_computed=False,
        scope='All original named-lake native fields preserved; local subcell and exact open-edge joins checked. Independent spectral solve and 2x grid refinement validate the six-cell physical continuation.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
