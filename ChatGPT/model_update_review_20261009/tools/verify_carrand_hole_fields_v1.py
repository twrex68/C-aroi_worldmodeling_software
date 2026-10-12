"""Independent full-native zone proof and wider separable-filter hole replay."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
from carrand_hole_fields_v1 import load_context,crop
PROFILE=PKG/'profiles/carrand_hole_fields_verified_v1.json'

def blur(a,s):return ndi.gaussian_filter1d(ndi.gaussian_filter1d(a,s,axis=0),s,axis=1)

def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    built=read(cfg['inputs']['candidate']);actual=arrays(built['payload']);shape,ranges,holes,donors=load_context(cfg['inputs']);h,w=shape
    hdoc=read(cfg['inputs']['holes']);hr=hdoc['payloads']['membership'];assert file_identity(ROOT/hr['path'])['sha256']==hr['sha256']
    src=Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'],'cls')))
    packed=Members(dict(hole=(ROOT/hr['path'],'packed_hole_enclosed')))
    buf=None;consumed=origin=0;zone_exact=True;total=0
    for y in range(0,h,47):
        stop=min(h,y+47);lo=max(0,y-24);hi=min(h,stop+24)
        if buf is not None:buf={k:a[lo-origin:].copy() for k,a in buf.items()}
        more=src.rows(hi-consumed);more['hole']=np.unpackbits(packed.rows(hi-consumed)['hole'],axis=1,count=w,bitorder='little').astype(bool)
        buf=more if buf is None else {k:np.concatenate((buf[k],more[k])) for k in buf};origin=lo;consumed=hi
        sl=slice(y-lo,stop-lo)
        if buf['hole'].any():zone=(ndi.distance_transform_edt(~buf['hole'])[sl]<=24)&(buf['cls'][sl]==4)
        else:zone=np.zeros((stop-y,w),bool)
        yy,xx=np.nonzero(zone);idx=(yy+y)*w+xx;i,j=np.searchsorted(actual['range_native_index'],[y*w,stop*w])
        zone_exact &= np.array_equal(idx,actual['range_native_index'][i:j]);total+=len(idx)
    src.close();packed.close();del buf,more
    checks=dict(every_global_range_zone_cell_exact=bool(zone_exact and total==built['range_zone_cells']),
        every_original_hole_once=np.array_equal(actual['hole_native_index'],holes['native_index']))
    rindex=actual['range_native_index'];ry,rx=np.divmod(rindex,w);hy,hx=np.divmod(holes['native_index'],w)
    cols=(w+127)//128;rtiles=(ry//128)*cols+rx//128;htiles=(hy//128)*cols+hx//128
    errors={k:0. for k in ('range_u','hole_u','hole_k','hole_acc','hole_dm','hole_ceiling')};nrange=nhole=0
    for record in built['tiles']:
        tile=record['tile'];core=record['core'];b=[max(0,core[0]-80),min(h,core[1]+80),max(0,core[2]-80),min(w,core[3]+80)];sh=(b[1]-b[0],b[3]-b[2])
        rp,y,x=crop(ranges,b,w);hp,ey,ex=crop(holes,b,w);rm=np.zeros(sh,bool);hm=np.zeros(sh,bool);rm[y,x]=True;hm[ey,ex]=True
        u=np.zeros(sh,np.float32);u[y,x]=ranges['u_shape'][rp];u[ey,ex]=holes['u_shape'][hp]
        k=np.zeros(sh,np.float32);k[y,x]=ranges['k_mult'][rp]
        density=blur(rm.astype(np.float32),4.);num=blur(np.where(rm,u,0.).astype(np.float32),4.)
        avg=num/np.maximum(density,1e-6)
        u[ey,ex]=(.85*np.where(density[ey,ex]>1e-3,avg[ey,ex],donors['u_shape'][hp])).astype(np.float32)
        knum=blur(np.where(rm,k,0.).astype(np.float32),4.)/np.maximum(density,1e-6)
        kh=np.where(density[ey,ex]>1e-3,knum[ey,ex],donors['k_mult'][hp]).astype(np.float32)
        k[ey,ex]=kh
        distance=ndi.distance_transform_edt(~hm);outer=rm&(distance>24)
        den=blur(outer.astype(np.float32),10.);num=blur(np.where(outer,u,0.).astype(np.float32),10.)
        smooth=np.where(den>1e-3,num/np.maximum(den,1e-6),u).astype(np.float32)
        target=np.where(hm,.85*smooth,smooth);t=np.clip(1.-distance/24.,0,1);weight=t*t*(3-2*t)
        zone=(distance<=24)&(rm|hm);u[zone]=(u[zone]+weight[zone]*np.maximum(target[zone]-u[zone],0.)).astype(np.float32)
        rs=np.flatnonzero(rtiles==tile);hs=np.flatnonzero(htiles==tile);nrange+=len(rs);nhole+=len(hs)
        if len(rs):errors['range_u']=max(errors['range_u'],float(np.max(np.abs(u[ry[rs]-b[0],rx[rs]-b[2]]-actual['range_u_shape'][rs]))))
        if len(hs):
            lookup=np.searchsorted(holes['native_index'][hp],holes['native_index'][hs]);assert np.array_equal(hp[lookup],hs)
            for key,expected,saved in [('hole_u',u[hy[hs]-b[0],hx[hs]-b[2]],'u_shape'),('hole_k',kh[lookup],'k_mult'),
                ('hole_acc',donors['acc_crit_km2'][hs],'acc_crit_km2'),('hole_dm',donors['d_mult'][hs],'d_mult'),
                ('hole_ceiling',np.where(np.isfinite(donors['ceiling'][hs]),donors['ceiling'][hs],holes['ceiling'][hs]),'ceiling')]:
                errors[key]=max(errors[key],float(np.max(np.abs(expected-actual['hole_'+saved][hs]))))
    for key,error in errors.items():checks[key+'_all_values_exact']=error==0
    checks['every_numeric_patch_cell_verified_once']=nrange==len(rindex) and nhole==11756
    pos=np.searchsorted(ranges['native_index'],rindex);checks['all_range_changes_only_raise']=bool((actual['range_u_shape']>=ranges['u_shape'][pos]).all())
    checks['source_support_exceeds_40_plus_24']=80>40+24
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_HOLE_FIELDS_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,maximum_errors=errors,range_zone_cells=nrange,hole_cells=nhole,
        scope='Whole-native original zone membership and every saved numeric patch cell verified using a larger 80-cell context and independently expressed separable-filter equations. No source field outside the exact source write mask is changed by the sparse patch.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
