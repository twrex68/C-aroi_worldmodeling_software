"""Full-native lone-cluster membership and normalization without full rasters."""
import ast
import inspect
import textwrap
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context


class ReturningComponents(context.Components):
    pass


# Preserve the verified seam-union implementation. Expose its provisional
# labels solely to join complete candidate and lone components after the scan.
_node=ast.parse(textwrap.dedent(inspect.getsource(context.Components.add))).body[0]
_node.body.append(ast.Return(ast.Name('lab',ast.Load())))
_module=ast.fix_missing_locations(ast.Module([_node],[]));_scope=dict(np=np,ndi=ndi)
exec(compile(_module,__file__+'[return-labels]','exec'),_scope)
ReturningComponents.add=_scope['add']


def final_map(builder,summary):
    by_first={r['first']:r['label'] for r in summary['records']}
    first={}
    for i in range(1,len(builder.parent)):
        root=builder.root(i);first[root]=min(first.get(root,builder.parts[i]['first']),builder.parts[i]['first'])
    return np.array([0]+[by_first[first[builder.root(i)]] for i in range(1,len(builder.parent))],np.int32)


def scan(source,boxes,px,sigma_km=45.,rows=192):
    h,w=source.shape;sigma=sigma_km/px;gauss_radius=int(4*sigma+.5);reach=int(np.ceil(80./px));halo=gauss_radius+reach+1
    cb=ReturningComponents(w,boxes);lb=ReturningComponents(w,[]);pairs=set()
    buf=None;origin=consumed=0;windows=[np.empty((b[1]-b[0],b[3]-b[2]),np.float32) for b in boxes]
    for start in range(0,h,rows):
        end=min(h,start+rows);need=min(h,end+halo)
        if consumed<need:
            more=source.rows(need-consumed)
            buf=more if buf is None else {k:np.concatenate((buf[k],more[k])) for k in buf}
            consumed=need
        cls=buf['cls'];lone=cls==5;ranges=cls==4
        if lone.any():
            d=ndi.distance_transform_edt(~lone)
            seed=lone | (ranges & (d*px<=80.));del d
        else:seed=lone.copy()
        mem=ndi.gaussian_filter(seed.astype(np.float32),sigma)[start-origin:end-origin].copy();del seed
        if ranges.any():
            dr=ndi.distance_transform_edt(~ranges)
            near=(dr[start-origin:end-origin]*px<=80.);del dr
        else:near=np.zeros(mem.shape,bool)
        sl=slice(start-origin,end-origin);cl=cls[sl];lake=buf['lake_id'][sl];bits=buf['protect'][sl];district=buf['district'][sl]
        land=~np.isin(cl,(0,1,2)) & (lake==0);protect=((bits & np.uint8(0xBF))>0)|np.isin(cl,(0,1,2,3))|(lake>0)
        free=land & ~protect & ~np.isin(cl,(4,5));eligible=free & np.isin(cl,(6,8,9,12)) & (district==0)
        candidate=(mem>.06)&land
        zero=np.zeros(mem.shape,np.float32)
        labs_l=lb.add(cl==5,start,zero,zero)
        labs_c=cb.add(candidate,start,near.astype(np.float32),np.where(eligible,mem,0.).astype(np.float32))
        take=(cl==5)&(labs_c>0)
        if take.any():pairs.update(map(tuple,np.unique(np.stack((labs_c[take],labs_l[take]),axis=1),axis=0).tolist()))
        for b,out in zip(boxes,windows):
            ya,yb=max(start,b[0]),min(end,b[1])
            if ya<yb:out[ya-b[0]:yb-b[0]]=mem[ya-start:yb-start,b[2]:b[3]]
        keep=max(0,end-halo);buf={k:v[keep-origin:].copy() for k,v in buf.items()};origin=keep
        del cls,lone,ranges,mem,near,cl,lake,bits,district,land,protect,free,eligible,candidate,zero,labs_l,labs_c,take
    source.close()
    cs,labels=cb.finish([0,h,0,w]);ls,_=lb.finish([0,h,0,w]);cm=final_map(cb,cs);lm=final_map(lb,ls)
    joined=set((int(cm[c]),int(lm[l])) for c,l in pairs if cm[c]>0 and lm[l]>0)
    nl=np.zeros(cs['n_components']+1,np.int32)
    for c,l in joined:nl[c]+=1
    records=[];accepted=np.zeros(len(nl),bool);global_max=0.
    for r in cs['records']:
        c=r['label'];near_range=r['z13_max']>0;ok=nl[c]>=2 or (nl[c]>=1 and near_range);accepted[c]=ok
        if ok:global_max=max(global_max,r['reference_max'])
        records.append(dict(label=c,cells=r['px'],bbox=r['bbox'],first_native_index=r['first'],
            distinct_lones=int(nl[c]),range_within_80km=bool(near_range),eligible_membership_max=r['reference_max'],accepted=bool(ok)))
    return dict(candidate_components=cs['n_components'],lone_components=ls['n_components'],
        accepted_components=int(accepted.sum()),eligible_membership_global_max=global_max,components=records,
        source_sigma_km=sigma_km,source_px_km=px,halo_native_pixels=halo),windows,labels,[accepted[a] for a in labels]
