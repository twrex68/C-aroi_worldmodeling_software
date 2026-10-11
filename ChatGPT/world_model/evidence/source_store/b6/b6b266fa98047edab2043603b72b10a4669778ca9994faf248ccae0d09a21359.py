"""Check regional allocation changes against original source and merge pilot support."""
from pathlib import Path
import numpy as np
import carrand_regions_v2 as regions
import carrand_source_noise_v1 as noise
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import cearoi_noise_v1 as legacy_noise
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_regions_verification_v1.json'


class NativeProxy:
    def __init__(self,shape,box,array):self.shape=shape;self.box=box;self.array=array
    def __getitem__(self,key):
        a,b=key;got=[a.start,a.stop,b.start,b.stop]
        if got!=self.box:raise ValueError('Unexpected original-source native access: '+str(got))
        return self.array


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    checks=[]
    def check(name,value,**metrics):checks.append(dict(check=name,passed=bool(value),**metrics))
    old=regions.region_api(paths['region_source'],False);new=regions.region_api(paths['region_source'],True)
    # Complete synthetic region: narrow water barrier, two province kinds,
    # lake taper and a regional tilt. Both run their entire region extent.
    shape=(64,80);q=2;box=[0,64,0,80]
    labq=np.zeros((32,40),np.int32);labq[8:12,6:10]=1;labq[18:22,30:34]=2;coreq=labq>0
    water=np.zeros(shape,bool);water[:,39]=True;water[30:33,39]=False
    lake=np.zeros(shape,bool);lake[40:51,10:18]=True;water|=lake
    lab=np.repeat(np.repeat(labq,2,0),2,1);core=np.repeat(np.repeat(coreq,2,0),2,1)&~water;lab[water]=0
    patches={'A':{'label':1,'province_km2':1},'B':{'label':2,'province_km2':1}}
    reg=dict(id='carrand-fixture',provinces=['A','B'],kind='a',province_kinds={'B':'b'},tilt={'toward_deg':270.,'drop':.3})
    kinds={'a':(.18,.35),'b':(.35,.55)}
    pv=dict(Q=2,dy=4.,dx=3.,lab=lab,core=core,labq=labq,coreq=coreq,patches=patches)
    expected=old.membership('lp',pv,reg,water,lake,kinds)
    actual=new.membership('lp',dict(pv,native_shape=shape,bbox_q=[0,32,0,40]),reg,water,lake,kinds)
    for key in ('m','core','fm','fp','tf','dist_km'):
        error=float(np.max(np.abs(expected[key].astype(float)-actual[key].astype(float))))
        check('full_fixture_original_'+key,error<=2e-6,max_abs_error=error)
    # Unmodified original membership on the full native LP-3 region. Native
    # array proxies retain full-sheet coordinates and only serve its exact box;
    # the original helper still sees complete global q2 province rasters.
    prov=load_json(paths['provinces']);ledger=load_json(paths['ledger'])
    bindings=old.load_bindings(paths['bindings'],'lp',paths['ledger'])
    bounds,patches=regions.region_boxes(prov,bindings,ledger,old)
    target=next(r for r in bounds if r['id']=='LP-3');box=target['native_bbox'];shape=prov['native_shape']
    cls=reader.member_crops(paths['partition'],'cls',[box])[0]
    lake=reader.member_crops(paths['partition'],'lake_id',[box])[0]>0;water=np.isin(cls,(0,1,2,3))|lake
    p=ROOT/prov['payload']['path'];check('province_payload_identity',file_identity(p)['sha256']==prov['payload']['sha256'])
    with np.load(p,allow_pickle=False) as f:labq=f['labq'];coreq=f['coreq']
    y0,y1,x0,x1=target['bbox_q']
    lab=np.repeat(np.repeat(labq[y0:y1,x0:x1],2,0),2,1);lab[water]=0
    core=np.repeat(np.repeat(coreq[y0:y1,x0:x1],2,0),2,1)&~water
    pv=dict(Q=2,dy=prov['dy_km'],dx=prov['dx_km'],lab=NativeProxy(shape,box,lab),
        core=NativeProxy(shape,box,core),labq=labq,coreq=coreq,patches=patches)
    expected=old.membership('lp',pv,target['reg'],NativeProxy(shape,box,water),NativeProxy(shape,box,lake),bindings['kinds'])
    del pv,labq,coreq,lab,core
    manifests={}
    for name in cfg['region_inputs']:
        r=load_json(paths[name]);manifests[r['region']['id']]=r
        p=ROOT/r['payload']['path'];check(name+'_payload_identity',file_identity(p)['sha256']==r['payload']['sha256'])
        check(name+'_producer_checks',all(c['passed'] for c in r['checks']))
    with np.load(ROOT/manifests['LP-3']['payload']['path'],allow_pickle=False) as f:
        for key in ('m','core','fm','fp','tf','dist_km'):
            error=float(np.max(np.abs(expected[key].astype(float)-f[key].astype(float))))
            check('native_LP3_original_'+key,error<=2e-6,max_abs_error=error)
    check('native_LP3_original_statistics',expected['stats']==manifests['LP-3']['stats'])
    del expected,actual,water,lake,cls
    # Assemble exactly the Stage C max-membership/first-winner rule and prove
    # every omitted region is outside every requested window's support bbox.
    context=load_json(paths['source_context']);wins=context['windows'];rows=[]
    for w in wins:
        box=w['bbox'];shape=(box[1]-box[0],box[3]-box[2])
        arrays=dict(region_m=np.zeros(shape,np.float32),region_id=np.zeros(shape,np.int16),
            mean_fraction=np.zeros(shape,np.float32),peak_fraction=np.zeros(shape,np.float32),tilt=np.ones(shape,np.float32))
        for bound in bounds:
            b=bound['native_bbox'];intersection=[max(b[0],box[0]),min(b[1],box[1]),max(b[2],box[2]),min(b[3],box[3])]
            if intersection[0]>=intersection[1] or intersection[2]>=intersection[3]:continue
            if bound['id'] not in manifests:raise ValueError('Missing contributing complete region '+bound['id'])
            m=manifests[bound['id']];p=ROOT/m['payload']['path']
            crop=[intersection[0]-b[0],intersection[1]-b[0],intersection[2]-b[2],intersection[3]-b[2]]
            sb=(slice(intersection[0]-box[0],intersection[1]-box[0]),slice(intersection[2]-box[2],intersection[3]-box[2]))
            values=reader.member_crops(p,'m',[crop])[0];better=values>arrays['region_m'][sb]
            arrays['region_m'][sb][better]=values[better];arrays['region_id'][sb][better]=bound['source_index']
            for src,dst in (('fm','mean_fraction'),('fp','peak_fraction'),('tf','tilt')):
                a=reader.member_crops(p,src,[crop])[0];arrays[dst][sb][better]=a[better]
        raw=ROOT/w['payload']['path']
        with np.load(raw,allow_pickle=False) as f:water=np.isin(f['cls'],(0,1,2,3))|(f['lake_id']>0)
        check(w['id']+'_water_excluded',np.all(arrays['region_m'][water]==0))
        check(w['id']+'_ids_have_support',np.array_equal(arrays['region_id']>0,arrays['region_m']>0))
        dest=report.with_name(w['id']+'_regional_support.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**arrays,native_bbox=np.array(box,np.int32))
        rows.append(dict(id=w['id'],bbox=box,region_cells=int((arrays['region_m']>.01).sum()),
            region_codes=np.unique(arrays['region_id'][arrays['region_m']>.01]).tolist(),
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    out=report.with_name('CARRAND_REGIONAL_SUPPORT_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=rows,all_region_bounds=bounds,checks=checks,
        fresh_stage_c_complete=False,scope='Fresh complete regional support in five pilot windows. Original whole LP-3 and full synthetic region oracle; no final source height or ownership acceptance.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,
        support=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),fresh_stage_c_complete=False))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(regions.__file__),Path(noise.__file__),
        Path(reader.__file__),Path(inventory.__file__),Path(legacy_noise.__file__),Path(seeds.__file__))))
