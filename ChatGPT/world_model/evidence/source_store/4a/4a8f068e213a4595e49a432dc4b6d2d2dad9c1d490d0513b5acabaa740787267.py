"""Independent plateau geometry, selection and numeric-field reconstruction."""
import ast
import sys
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays
from verify_carrand_fjord_numeric_v1 import direct_noise
from carrand_fjord_source_v1 import metric_rows
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_native_geom_v1 as NG
import cearoi_noise_v1 as NZ
import cearoi_seeds_v1 as SS


def smooth(x):
    t=np.clip(x,0.,1.);return t*t*(3.-2.*t)


def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    doc=read(cfg['inputs']['candidate']);got=arrays(doc['payload']);support=read(cfg['inputs']['support']);data=arrays(support['payload'])
    take=np.isin(data['inventory_body'],doc['bodies']);data={k:v[take] for k,v in data.items()};del take
    records={r['label']:r for r in support['contract_bodies']};inventory={r['body']:r for r in read(cfg['inputs']['inventory'])['islands'] if r.get('sheet')=='lp' and r.get('body') is not None}
    h,w=support['native_shape'];reference=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    gy,gx=metric_rows(ROOT/cfg['inputs']['transform']['path'],ROOT/cfg['inputs']['erosion_metric']['path'],[h,w])
    transform=NG.NativeTransform.from_json(ROOT/cfg['inputs']['transform']['path']);lat,_=transform.latlon(np.arange(h,dtype=float),np.full(h,w/2.));area=transform.cell_area_km2(lat)
    # Only immutable source constants are shared; no producer loop or geometry helper is reused.
    tree=ast.parse((ROOT/cfg['inputs']['source']['path']).read_text(encoding='utf-8'));decl=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and (t.id.startswith('ISL18_') or t.id=='SEED') for a in n.targets for t in ast.walk(a))]
    c={};exec(compile(ast.Module(decl,[]),'[original-plateau-constants]','exec'),c)
    idx=got['native_index'];seed=direct_noise([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],False) if len(idx) else np.array([],np.float32)
    errors={k:0. for k in got if k!='native_index'};tolerances=dict(u_shape=1e-6,k_mult=2e-6,acc_crit_km2=2e-6,d_mult=0.,z_start=2e-4,upl_mean=2e-4,upl_peak=2e-4,upl_group=0.)
    checked=0;built=0;skipped=[];centre_ok=membership_ok=level_ok=taper_ok=True;reports={r['body']:r for r in doc['islands']};taper_rows={r['body']:r for r in doc['tapers']}
    for body in doc['bodies']:
        rec=records[body];r=inventory[body];sel=data['inventory_body']==body;native=data['native_index'][sel];y,x=np.divmod(native,w)
        bb=[int(y.min()),int(y.max())+1,int(x.min()),int(x.max())+1];assert bb==rec['bbox'];b=[max(0,bb[0]-1),min(h,bb[1]+1),max(0,bb[2]-1),min(w,bb[3]+1)];shape=(b[1]-b[0],b[3]-b[2]);iy,ix=y-b[0],x-b[2]
        m=np.zeros(shape,bool);m[iy,ix]=True;region=np.zeros(shape,bool);region[iy,ix]=(data['final_type'][sel]==2)&(data['final_group'][sel]>=40000)
        cells=np.zeros(shape,bool);cells[iy,ix]=data['source_free'][sel]&(data['final_type'][sel]!=1);cells&=~region
        owned_native=native[cells[iy,ix]];pos=np.searchsorted(idx,owned_native);membership_ok &= np.array_equal(idx[pos],owned_native)
        if cells.sum()<3:
            assert not len(owned_native);skipped.append(body);continue
        built+=1;checked+=len(pos);row=reports[body];cy0=int(round(rec['centroid_yx'][0]));dy,dx=float(gy[cy0]),float(gx[cy0]);px=(dy+dx)/2
        ar=np.repeat(area[b[0]:b[1],None],shape[1],axis=1);A=float(ar[m].sum());keys=[str(k) for k in (r.get('seed_key') or ['body',body])]
        rng=SS.rng(c['SEED'],'lp','uplift_field_v18','island_contract',*keys);level=float(r['plateau_top_proposed_m'])*(1.+float(rng.uniform(-c['ISL18_JIT'],c['ISL18_JIT'])))
        cap=float(r['plateau_class_m']);level=2.*cap-level if level>cap else level;level=min(level,c['ISL18_MAX_M']);tex=r.get('feature_category') or 'medium';tx=c['ISL18_TEX'][tex];nb=max(1,int(r.get('plateau_blocks') or 1));cover=float(r['plateau_cover_target'])
        dco=ndi.distance_transform_edt(np.pad(m,1),sampling=(dy,dx))[1:-1,1:-1];dmax=max(float(dco[m].max()),1e-3);radius=float(np.sqrt(A/np.pi));shoulder=float(np.clip(c['ISL18_SH_FRAC']*radius,*c['ISL18_SH_KM']));offset=min(.5*shoulder,.3*dmax)
        yy,xx=np.nonzero(m);eig,vec=np.linalg.eigh(np.cov(np.vstack(((yy-yy.mean())*dy,(xx-xx.mean())*dx))));major=np.argmax(eig);phi=float(np.arctan2(vec[0,major],vec[1,major]))
        candidates=cells&(dco>=max(offset,float(np.percentile(dco[cells],60))));candidates=candidates if candidates.any() else cells
        points=np.argwhere(candidates);depths=dco[candidates].astype(np.float64);weights=depths**2+1e-9;centres=[points[int(rng.choice(len(points),p=weights/weights.sum()))]]
        for _ in range(1,nb):
            dist=np.min([np.hypot((points[:,0]-p[0])*dy,(points[:,1]-p[1])*dx) for p in centres],axis=0);rank=dist*(depths/dmax);best=np.argsort(-rank,kind='stable')[:max(1,len(rank)//10)];centres.append(points[int(best[int(rng.integers(len(best)))])])
        weights=rng.uniform(.6,1.4,nb);weights=np.sort(weights/weights.sum())[::-1];aspect=rng.uniform(1.,2.2,nb);angles=phi+np.radians(rng.normal(0.,25.,nb));levels=np.ones(nb);levels[1:]=rng.uniform(*c['ISL18_HB'],nb-1)
        core_area=float(np.clip(cover/tx['surv'],cover,c['ISL18_DESIGN_MAX']))*A
        def noise(scales,key):
            total=np.zeros(shape,np.float64);variance=0.
            for i,scale in enumerate(scales):
                f=NZ.value_noise(shape,max(2.,scale/px),'lp','uplift_field_v18',key,*keys,i,octaves=2);f=(f-f.mean())/max(float(f.std()),1e-9);weight=.5**i;total+=weight*f;variance+=weight*weight
            return np.clip(total/np.sqrt(variance),-2.5,2.5)
        warp=noise((max(8.,.3*radius),),'warp');yg=np.arange(shape[0],dtype=float)[:,None];xg=np.arange(shape[1],dtype=float)[None,:];dist2=np.zeros((nb,)+shape,np.float64)
        for j in range(nb):
            rb=float(np.sqrt(weights[j]*core_area*1.3/np.pi));yk=(yg-centres[j][0])*dy;xk=(xg-centres[j][1])*dx;ey,ex=np.sin(angles[j]),np.cos(angles[j]);along=yk*ey+xk*ex;across=-yk*ex+xk*ey
            dist2[j]=(np.hypot(along/(rb*np.sqrt(aspect[j])),across*np.sqrt(aspect[j])/rb)*np.maximum(1.+tx['warp']*warp,.3))**2
        nearest=dist2.min(0);score=np.exp(-.5*nearest)*smooth(dco/max(2.*offset,1e-3));dreg=ndi.distance_transform_edt(~region,sampling=(dy,dx)) if region.any() else None
        if dreg is not None:score*=smooth(dreg/max(2.*offset,1e-3))
        blend=np.exp(-c['ISL18_BLEND']*(dist2-nearest[None]));hcell=(blend*levels[:,None,None]).sum(0)/blend.sum(0);del dist2,nearest,blend,warp,along,across,yk,xk
        wanted=min(core_area,c['ISL18_CORE_MAX']*float(ar[cells].sum()))
        if dreg is not None:wanted=min(wanted,float(ar[cells&(dreg>=offset)].sum()))
        values=score[cells];a_values=ar[cells];order=np.argsort(-values,kind='stable');cumulative=np.cumsum(a_values[order]);threshold=values[order[min(int(np.searchsorted(cumulative,wanted)),len(order)-1)]];core=cells&(score>=threshold)
        labels,count=ndi.label(core,np.ones((3,3),bool));dropped=0
        if count>1:
            shares=np.bincount(labels[core],weights=ar[core],minlength=count+1);keep=shares>=c['ISL18_CORE_MIN']*max(float(shares.sum()),1e-9);keep[0]=False;keep[int(np.argmax(shares[1:]))+1]=True;dropped=int(count-keep.sum())
            if dropped:
                core&=keep[labels]
                for _ in range(400):
                    need=wanted-float(ar[core].sum())
                    if need<=0:break
                    rim=ndi.maximum_filter(core,size=3,mode='constant')&cells&~core
                    if not rim.any():break
                    ry,rx=np.nonzero(rim);order2=np.argsort(-score[ry,rx],kind='stable');cumulative2=np.cumsum(ar[ry,rx][order2]);n=min(int(np.searchsorted(cumulative2,need))+1,len(order2));core[ry[order2[:n]],rx[order2[:n]]]=True
        half=float(np.median(ndi.distance_transform_edt(core,sampling=(dy,dx))[core])) if core.any() else 0.;effective=min(8.,.4*half)
        if effective>0:
            inside=ndi.distance_transform_edt(core,sampling=(dy,dx));outside=ndi.distance_transform_edt(~core,sampling=(dy,dx));new_core=(ndi.gaussian_filter(inside-outside,effective/px)>0)&cells;changed=int((new_core!=core).sum());core=new_core;del inside,outside,new_core
        else:changed=0
        dt=ndi.distance_transform_edt(~core,sampling=(dy,dx));rimnoise=noise((max(10.,.4*radius),),'rim');width=shoulder*(1.-.5*tx['rimv']+tx['rimv']*np.clip(.5+rimnoise/5.,0.,1.));S=1.-smooth(dt/np.maximum(width,1e-3))
        if dreg is not None:S*=smooth(dreg/max(offset,1e-3))
        lowfrac=float(rng.uniform(*c['ISL18_LOW']));low=lowfrac*smooth(dco/max(2.*px,.5*shoulder))*(.8+.2*noise((12.,),'lowland'));coastwidth=max(c['ISL18_COAST_PX']*px,.35*shoulder);base=np.maximum(hcell*S,low)*smooth(dco/coastwidth)
        expected_u=np.clip(base*(1.+tx['u_amp']*np.minimum(noise((24.,10.,4.),'undulation'),.5)*S),1e-3,None)
        klevel=float(np.clip((c['ISL18_LREF']/max(level,1.))**c['ISL18_LBETA'],*c['ISL18_LCLIP']));expected_k=klevel*(tx['k_edge']+(tx['k_core']-tx['k_edge'])*S)*np.exp(tx['k_amp']*noise((16.,8.,4.),'lithology'))
        local_level=level*hcell;ref=reference[b[0]:b[1],b[2]:b[3]].astype(np.float64);membership=np.clip(base/np.maximum(hcell,1e-6),0.,1.)
        expected=dict(u_shape=expected_u[cells].astype(np.float32),k_mult=expected_k[cells].astype(np.float32),acc_crit_km2=(tx['acc_edge']+(tx['acc_core']-tx['acc_edge'])*S)[cells].astype(np.float32),d_mult=np.full(len(pos),tx['dm'],np.float32),
            z_start=reference.ravel()[owned_native]+5.*seed[pos],upl_mean=(ref+np.maximum(local_level-ref,0.)*membership)[cells].astype(np.float32),upl_peak=np.maximum(local_level,ref+5.)[cells].astype(np.float32),upl_group=np.full(len(pos),25000+body,np.int32))
        for key,value in expected.items():errors[key]=max(errors[key],float(np.max(np.abs(value.astype(np.float64)-got[key][pos].astype(np.float64)))))
        centre_ok &= row['centres_yx']==[[int(p[0]+b[0]),int(p[1]+b[2])] for p in centres]
        level_ok &= row['level_m']==round(level,1) and row['block_levels_m']==[round(level*float(v),1) for v in levels] and row['core_specks_dropped']==dropped
        taper_ok &= taper_rows[body]['changed_px']==changed and taper_rows[body]['eff_km']==round(effective,3)
        del expected,expected_u,expected_k,labels,core,S,base,score,ref,local_level,membership,hcell,ar,dco,dt,rimnoise,width,low
    checks={key+'_matches_independent_formula':value<=tolerances[key] for key,value in errors.items()}
    checks.update(every_expected_cell_once=checked==len(idx)==doc['cells'],all_body_memberships_exact=membership_ok,seeded_centres_exact=centre_ok,levels_and_removed_specks_exact=level_ok,support_taper_exact=taper_ok,
        skipped_bodies_exact=skipped==[r['body'] for r in doc['skipped']],constants_and_alias_exact=doc['constants']==dict(family=1,upl_type=3) and doc['aliases']==dict(ceiling='upl_peak'))
    assert all(checks.values()),dict(checks=checks,errors=errors)
    out=report.parent/'CARRAND_CONTRACT_ISLAND_NUMERIC_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,bodies=doc['bodies'],cells=checked,built=built,skipped=skipped,maximum_absolute_errors=errors,tolerances=tolerances,
        scope='Separately written whole-body source equations: native metric/area, RNG/centres, core selection/speck restoration, guarded signed-distance taper, variable shoulders/lowland/coast and every saved field. Original noise/RNG primitives and source constants remain shared pinned dependencies; producer AST numerical loop is not reused.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
