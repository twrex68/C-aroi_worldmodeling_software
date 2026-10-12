"""Actual C29 enclosed-hole and funnel arithmetic with certified 64px support."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read
from carrand_hole_fields_v1 import load_context,crop
PROFILE=PKG/'profiles/carrand_hole_fields_v1.json'

def equations(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    margin=next(n for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='marg.any() and rng_c.any()')
    block=next(n for n in margin.body if isinstance(n,ast.If) and ast.unparse(n.test)=='enc.any()')
    class Donors(ast.NodeTransformer):
        count=0
        def visit_Subscript(self,node):
            if isinstance(node.value,ast.Name) and node.value.id in ('u','k','acc','dm') and ast.unparse(node.slice)=='(ry, rx)':
                self.count+=1;return ast.copy_location(ast.Name(id='donor_'+node.value.id,ctx=ast.Load()),node)
            return self.generic_visit(node)
    hook=Donors();module=hook.visit(ast.Module(block.body,[]));ast.fix_missing_locations(module)
    assert hook.count==4,'Unexpected source donor structure'
    return compile(module,str(path)+'[original-hole-equations-global-donors]','exec')

def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    assert read(cfg['inputs']['margin_verified'])['passed']
    shape,ranges,holes,donors=load_context(cfg['inputs']);h,w=shape;ry,rx=np.divmod(ranges['native_index'],w);hy,hx=np.divmod(holes['native_index'],w)
    tree=cKDTree(np.column_stack((hy,hx)));distance,_=tree.query(np.column_stack((ry,rx)),workers=1)
    target=np.flatnonzero(distance<=24);patch_index=ranges['native_index'][target];patch_u=ranges['u_shape'][target].copy()
    hole_fields={k:np.full(len(hy),np.nan,np.float32) for k in ('u_shape','k_mult','acc_crit_km2','d_mult','ceiling')}
    columns=(w+127)//128;rtiles=(ry[target]//128)*columns+rx[target]//128;htiles=(hy//128)*columns+hx//128
    tiles=np.union1d(rtiles,htiles);code=equations(ROOT/cfg['inputs']['source']['path']);halo=64;proofs=[]
    for tile in tiles:
        ty,tx=divmod(int(tile),columns);core=[ty*128,min(h,(ty+1)*128),tx*128,min(w,(tx+1)*128)]
        b=[max(0,core[0]-halo),min(h,core[1]+halo),max(0,core[2]-halo),min(w,core[3]+halo)];sh=(b[1]-b[0],b[3]-b[2])
        rp,y,x=crop(ranges,b,w);hp,ey,ex=crop(holes,b,w);assert len(hp)>0
        rm=np.zeros(sh,bool);rm[y,x]=True;hm=np.zeros(sh,bool);hm[ey,ex]=True
        u=np.zeros(sh,np.float32);u[y,x]=ranges['u_shape'][rp];u[ey,ex]=holes['u_shape'][hp]
        k=np.zeros(sh,np.float32);k[y,x]=ranges['k_mult'][rp];k[ey,ex]=holes['k_mult'][hp]
        ceil=np.zeros(sh,np.float32);ceil[ey,ex]=holes['ceiling'][hp]
        env=dict(np=np,ndimage=ndi,u=u,k=k,acc=np.zeros(sh,np.float32),dm=np.zeros(sh,np.float32),ceiling=ceil,
            rng_c=rm,hole_enc=hm,my=ey,mx=ex,ny=np.zeros(len(hp),np.int32),nx=np.zeros(len(hp),np.int32),enc=np.ones(len(hp),bool),
            n_ceil=donors['ceiling'][hp].astype(np.float64),donor_u=donors['u_shape'][hp],donor_k=donors['k_mult'][hp],
            donor_acc=donors['acc_crit_km2'][hp],donor_dm=donors['d_mult'][hp],smoothstep=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)))
        exec(code,env)
        rsel=np.flatnonzero(rtiles==tile);ids=target[rsel];patch_u[rsel]=u[ry[ids]-b[0],rx[ids]-b[2]]
        hsel=np.flatnonzero(htiles==tile)
        for key,field in [('u_shape','u'),('k_mult','k'),('acc_crit_km2','acc'),('d_mult','dm'),('ceiling','ceiling')]:hole_fields[key][hsel]=env[field][hy[hsel]-b[0],hx[hsel]-b[2]]
        proofs.append(dict(tile=int(tile),core=core,source_bbox=b,range_cells=len(rsel),hole_cells=len(hsel)))
    checks=dict(all_11756_holes_finite=all(np.isfinite(v).all() for v in hole_fields.values()),
        all_hole_u_positive=bool((hole_fields['u_shape']>0).all()),range_u_only_raised=bool((patch_u>=ranges['u_shape'][target]).all()),
        range_domain_not_expanded=bool((ranges['u_shape'][target]>0).all()),
        every_target_once=sum(p['range_cells'] for p in proofs)==len(target) and sum(p['hole_cells'] for p in proofs)==11756,
        complete_finite_support=halo>=40+24 and halo>=16)
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_HOLE_FIELDS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,range_native_index=patch_index,range_u_shape=patch_u,hole_native_index=holes['native_index'],**{'hole_'+k:v for k,v in hole_fields.items()})
    assert dest.stat().st_size<7*1024*1024
    out=report.parent/'CARRAND_HOLE_FIELDS_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=shape,tiles=proofs,source_halo=halo,
        first_gaussian_radius=16,funnel_gaussian_radius=40,funnel_zone_radius=24,range_zone_cells=len(target),
        changed_range_u_cells=int((patch_u!=ranges['u_shape'][target]).sum()),maximum_range_u_raise=float(np.max(patch_u-ranges['u_shape'][target])),
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Original C29 hole and funnel equations; only four nearest-donor array expressions bind certified global donor values. Halo 64 closes 40px smoothing plus 24px hole-distance support. Sparse range uplift and all five changed hole terms are retained; all other prefix fields carry unchanged. Later upland/final source passes remain.'))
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
