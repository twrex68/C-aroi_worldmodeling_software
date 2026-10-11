"""Fresh region summit envelopes and unblended Stage C height/erosion targets."""
import ast
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_regional_targets_v1.json'


def merge_support(box,bounds,manifests):
    shape=(box[1]-box[0],box[3]-box[2])
    out=dict(m=np.zeros(shape,np.float32),id=np.zeros(shape,np.int16),fm=np.zeros(shape,np.float32),
             fp=np.zeros(shape,np.float32),tf=np.ones(shape,np.float32))
    for b in bounds:
        bb=b['native_bbox'];ix=[max(bb[0],box[0]),min(bb[1],box[1]),max(bb[2],box[2]),min(bb[3],box[3])]
        if ix[0]>=ix[1] or ix[2]>=ix[3]:continue
        if b['id'] not in manifests:raise ValueError('Missing halo-region support: '+b['id'])
        p=ROOT/manifests[b['id']]['payload']['path'];crop=[ix[0]-bb[0],ix[1]-bb[0],ix[2]-bb[2],ix[3]-bb[2]]
        sb=(slice(ix[0]-box[0],ix[1]-box[0]),slice(ix[2]-box[2],ix[3]-box[2]))
        values=reader.member_crops(p,'m',[crop])[0];better=values>out['m'][sb]
        out['m'][sb][better]=values[better];out['id'][sb][better]=b['source_index']
        for key in ('fm','fp','tf'):
            values=reader.member_crops(p,key,[crop])[0];out[key][sb][better]=values[better]
    return out


def envelope(top,reference,m,px):
    size=max(3,int(round(60./px))|1)
    env=ndi.gaussian_filter(ndi.maximum_filter(top,size=size),20./px).astype(np.float32)
    env=np.maximum(env,reference);supp=m>.01
    num=ndi.gaussian_filter(np.where(supp,env,0).astype(np.float32),60./px)
    den=ndi.gaussian_filter(supp.astype(np.float32),60./px)
    return np.where(supp&(den>1e-3),np.maximum(env,num/np.maximum(den,1e-3)),env).astype(np.float32)


def source_terms(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    wanted={'rel16','g16','n216','nsec16','tm16','tp16','u16','k16'}
    nodes=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in wanted:
            name=n.targets[0].id
            if name not in {x.targets[0].id for x in nodes}:nodes.append(n)
    nodes.sort(key=lambda n:n.lineno)
    if len(nodes)!=len(wanted):raise ValueError('Regional source equations changed')
    return compile(ast.Module(nodes,[]),str(path)+'[regional-terms]','exec')


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    support=load_json(paths['support']);original=load_json(paths['context']);prov=load_json(paths['provinces']);noise=load_json(paths['noise'])
    if not all(c['passed'] for c in support['checks']+noise['checks']):raise ValueError('Unverified prerequisites')
    manifests={}
    for name in cfg['region_inputs']:
        r=load_json(paths[name]);p=ROOT/r['payload']['path']
        if file_identity(p)['sha256']!=r['payload']['sha256']:raise ValueError('Changed regional raster')
        manifests[r['region']['id']]=r
    px=(prov['dy_km']+prov['dx_km'])/2
    minimum_halo=(max(3,int(round(60/px))|1)//2)+int(4*(20/px)+.5)+int(4*(60/px)+.5)
    halo=minimum_halo+16;wins=original['windows'];h,w=original['native_shape']
    boxes=[[b['bbox'][0]-halo,b['bbox'][1]+halo,b['bbox'][2]-halo,b['bbox'][3]+halo] for b in wins]
    if any(b[0]<0 or b[1]>h or b[2]<0 or b[3]>w for b in boxes):raise ValueError('Pilot halo outside native sheet')
    builders={k:context.Components(w,boxes) for k in ('lone_stamp','hill_stamp')}
    raw=[dict(cls=np.empty((b[1]-b[0],b[3]-b[2]),np.uint8),water=np.empty((b[1]-b[0],b[3]-b[2]),bool),
              reference=np.empty((b[1]-b[0],b[3]-b[2]),np.float32)) for b in boxes]
    z13=np.load(paths['z13'],mmap_mode='r',allow_pickle=False);ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    source=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id')})
    for y in range(0,h,64):
        n=min(64,h-y);a=source.rows(n);zz=z13[y:y+n];rr=ref[y:y+n]
        for kind,code in (('lone_stamp',5),('hill_stamp',6)):builders[kind].add(a['cls']==code,y,zz,rr)
        water=np.isin(a['cls'],(0,1,2,3))|(a['lake_id']>0)
        for b,d in zip(boxes,raw):
            ya,yb=max(y,b[0]),min(y+n,b[1])
            if ya<yb:
                for k,v in (('cls',a['cls']),('water',water),('reference',rr)):
                    d[k][ya-b[0]:yb-b[0]]=v[ya-y:yb-y,b[2]:b[3]]
    source.close();stats={}
    for kind,builder in builders.items():
        stats[kind],labels=builder.finish([0,h,0,w])
        for d,lab in zip(raw,labels):d[kind]=lab
    del builders,labels
    aux=reader.member_crops(paths['aux'],'protect',[win['bbox'] for win in wins])
    equations=source_terms(paths['source']);rows=[];checks=[]
    def check(name,value,**metrics):checks.append(dict(check=name,passed=bool(value),**metrics))
    for kind in stats:
        old={r['label']:r for r in original['components'][kind]['records']}
        check(kind+'_global_ids_and_peaks',all(r==old[r['label']] for r in stats[kind]['records'] if r['label'] in old))
    for win,b,d,protect_bits in zip(wins,boxes,raw,aux):
        top=np.zeros(d['cls'].shape,np.float32)
        for kind,code in (('lone_stamp',5),('hill_stamp',6)):
            peaks=np.zeros(stats[kind]['n_components']+1,np.float32)
            for r in stats[kind]['records']:peaks[r['label']]=r['reference_max']
            sel=d['cls']==code;top[sel]=peaks[d[kind][sel]]
        region=merge_support(b,support['all_region_bounds'],manifests)
        env=envelope(top,d['reference'],region['m'],px)
        inner=(slice(halo,halo+128),slice(halo,halo+128))
        smaller=envelope(top[16:-16,16:-16],d['reference'][16:-16,16:-16],region['m'][16:-16,16:-16],px)
        alternate=smaller[minimum_halo:minimum_halo+128,minimum_halo:minimum_halo+128]
        difference=float(np.max(np.abs(env[inner]-alternate)))
        check(win['id']+'_complete_halo',difference<=1e-5,max_abs_m=difference)
        r={k:v[inner].copy() for k,v in region.items()};reference=d['reference'][inner].copy();cls=d['cls'][inner]
        nw=next(x for x in noise['windows'] if x['id']==win['id']);p=ROOT/nw['payload']['path']
        if file_identity(p)['sha256']!=nw['payload']['sha256']:raise ValueError('Changed regional noise')
        with np.load(p,allow_pickle=False) as f:ns={k:f[k] for k in ('region_lobes','region_k','region_sector')}
        scope=dict(np=np,env16=env[inner],z_rec=reference,region_m=r['m'],fm16=r['fm'],fp16=r['fp'],tf16=r['tf'],
            REGION_LOBE_AMP=.2,REGION_K_SECTOR=.2,a=SimpleNamespace(lc_k=3.),unit_noise=lambda scale,key:ns[key])
        exec(equations,scope)
        protect=((protect_bits&np.uint8(0xBF))>0)|d['water'][inner]
        potential=(r['m']>.01)&~protect&np.isin(cls,(6,8,9,12))
        check(win['id']+'_envelope_preserves_reference',np.all(env[inner]>=reference))
        check(win['id']+'_water_not_eligible',not np.any(potential&d['water'][inner]))
        check(win['id']+'_source_targets_above_reference',np.all(scope['tm16']>=reference)&np.all(scope['tp16']>=reference))
        check(win['id']+'_positive_erodibility',np.all(scope['k16']>0))
        target=report.with_name(win['id']+'_regional_targets.npz')
        with target.open('xb') as f:np.savez_compressed(f,native_bbox=np.array(win['bbox'],np.int32),
            regional_summit_envelope_m=env[inner],reference_m=reference,region_m=r['m'],region_id=r['id'],
            potential_region=potential,unblended_mean_m=scope['tm16'],unblended_peak_m=scope['tp16'],
            unblended_u_shape=scope['u16'],unblended_k_mult=scope['k16'])
        rows.append(dict(id=win['id'],bbox=win['bbox'],context_bbox=b,potential_region_cells=int(potential.sum()),
            region_support_cells=int((r['m']>.01).sum()),
            unblended_mean_rise_m_p10_p50_p90=np.percentile((scope['tm16']-reference)[potential],[10,50,90]).tolist() if potential.any() else None,
            payload=dict(path=target.relative_to(ROOT).as_posix(),**file_identity(target))))
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    out=report.with_name('CARRAND_REGIONAL_TARGETS_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=rows,checks=checks,minimum_halo_native_cells=minimum_halo,
        evaluated_halo_native_cells=halo,runnable_uplift_field=False,fresh_stage_c_complete=False,
        scope='Fresh exact C26 regional equations before existing lone-cluster blending and fjord/island/canyon precedence. Potential eligibility is not final ownership. Individual source datum carry, shore floors and terrain remain downstream.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,
        targets=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),fresh_stage_c_complete=False))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(context.__file__),Path(reader.__file__),Path(inventory.__file__))))
