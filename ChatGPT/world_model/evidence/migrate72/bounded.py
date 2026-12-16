"""Lateral bank migration on the current drainage graph, followed by incision."""
import numpy as np
from scipy import ndimage as nd
from world_model.evidence.erosion71.incision import network,condition,incision,count,fabric

def bend(line,valid,h,strata,flow):
    w=h.shape[1]
    pts=np.array(np.divmod(line,w),float)
    dist=np.r_[0.,np.cumsum(np.hypot(*np.diff(pts,axis=1)))]
    s=np.linspace(0,dist[-1],int(4*dist[-1])+1)
    base=np.array([np.interp(s,dist,c) for c in pts])
    tangent=nd.gaussian_filter1d(base,7,order=1,axis=1,mode='nearest')
    normal=tangent[::-1]*np.array([[-1.],[1.]])/np.maximum(.001,np.hypot(*tangent))
    def bank(sign,width):
        samples=base+sign*normal*width
        return nd.map_coordinates(h,samples,order=1)+3*nd.map_coordinates(strata,samples,order=1)
    asymmetry=sum(nd.gaussian_filter1d(bank(-1,d)-bank(1,d),2*d) for d in (2.,4.,7.))/3
    curvature=np.sum(normal*np.gradient(tangent,axis=1),axis=0)
    force=np.tanh(asymmetry/4-22*nd.gaussian_filter1d(curvature,6))
    mobility=1.+2.5*np.sqrt(flow/(flow+400.))
    taper=np.minimum(1.,np.minimum(s,s[-1]-s)/4.)
    for weight in (1.,.65,.4,.25):
        y,x=np.rint(base+normal*force*mobility*taper*weight).astype(int)
        if y.min()<0 or x.min()<0 or y.max()>=h.shape[0] or x.max()>=w:continue
        if not valid[y,x].all():continue
        cells=y*w+x
        cells=cells[np.r_[True,np.diff(cells)!=0]]
        if len(np.unique(cells))!=len(cells):continue
        if np.max(abs(np.diff(np.array(np.divmod(cells,w)),axis=1)))!=1:continue
        # Thin oversampled corners to the same diagonal step taken by actual flow.
        chain=[]
        for cell in cells:
            if len(chain)>1:
                j=chain[-2]
                if max(abs(j//w-cell//w),abs(j%w-cell%w))==1:
                    chain.pop()
            chain.append(cell)
        if len(chain)>=3 and not np.array_equal(chain,line):return np.asarray(chain)
    return None

def relocate(old,q,spine,nodes,terrain,strata,area):
    h,w=old.shape
    bed=np.where(spine,old,np.nan)
    valid=np.zeros_like(spine)
    moved=attempted=0
    for first in np.flatnonzero(nodes):
        line=[first,int(q[first])]
        while not nodes.flat[line[-1]]:
            line.append(int(q[line[-1]]))
        if len(line)<11:continue
        attempted+=1
        line=np.array(line[2:-2])
        a,b=line[0],line[-1]
        y,x=np.divmod(line,w)
        top=max(1,y.min()-10);bottom=min(h-1,y.max()+11)
        left=max(1,x.min()-10);right=min(w-1,x.max()+11)
        if not (top<=y.min() and y.max()<bottom and left<=x.min() and x.max()<right):continue
        crop=np.s_[top:bottom,left:right]
        bed.flat[line]=np.nan
        valid[crop]=~nd.maximum_filter(np.isfinite(bed[top-1:bottom+1,left-1:right+1]),3)[1:-1,1:-1]
        valid.flat[[a,b]]=True
        alt=bend(line,valid,old,strata,area[a])
        valid[crop]=False
        if alt is None or len(alt)<3 or np.array_equal(alt,line):
            bed.flat[line]=old.flat[line]
            continue
        # Smoothly apportion the available head according to local relief.
        pts=np.array(np.divmod(alt,w))
        run=np.hypot(*np.diff(pts,axis=1))
        fall=-np.diff(nd.gaussian_filter1d(terrain.flat[alt],2.))
        station=np.r_[0.,np.cumsum(run*(1+.55*np.tanh(fall)))]
        grade=old.flat[a]+(old.flat[b]-old.flat[a])*station/station[-1]
        grade[-1]=old.flat[b]
        assert np.all(np.diff(grade)<0)
        bed.flat[alt]=grade
        moved+=1
    return bed,dict(attempted=attempted,changed=moved)


def evolve(h,q,labels,entry,exits,centers,route,seed):
    rng=np.random.default_rng(seed)
    strata=fabric(h.shape,50.,rng,[(570.,.8),(175.,.45),(75.,.18)])
    resistance=.14*np.exp(.6*np.clip(strata,-2,2))
    dry=exits.ravel()<0
    report=[]
    for iteration in range(3):
        spine,nodes,guard=network(q,labels,entry,exits,centers)
        area,n=count(q,np.ones(h.size,bool),~dry)
        assert n==h.size
        bed,info=relocate(h,q,spine,nodes,h,strata,area)
        fixed=np.isfinite(bed)
        abandoned=spine&~fixed
        filled=np.where(abandoned,nd.gaussian_filter(h,2.),h)
        # Distribute bank erosion across the toe of each active valley.
        wet=fixed&(nd.maximum_filter(area.reshape(h.shape),5)>=400)&~guard
        support=nd.gaussian_filter(wet.astype(float),2.5)
        mean=nd.gaussian_filter(np.where(wet,bed,0.),2.5)/np.maximum(support,.001)
        filled-=np.minimum(.27,1.6*support)*np.maximum(filled-mean,0.)*(support>.001)
        surface=condition(filled,bed,resistance)
        links=route(surface)
        area,n=count(links,np.ones(h.size,bool),~dry)
        assert n==h.size and np.all(surface.ravel()[dry]>surface.flat[links[dry]])
        length=np.hypot(*(np.array(np.divmod(links,h.shape[1]))-np.indices(h.shape).reshape(2,-1))).reshape(h.shape)
        k=5.*np.sqrt(area.reshape(h.shape)*.0025)/np.maximum(1.,length)
        k*=np.exp(-.35*np.clip(strata,-2.,2.))
        uplift=.95*np.minimum(1.,nd.distance_transform_edt(~guard)/15.)
        target=incision(surface,links,k.ravel(),uplift.ravel(),fixed.ravel())
        new=condition(target+.28*(nd.gaussian_filter(surface,1.25)-surface),bed,resistance)
        newq=route(new)
        info.update(abandoned=int(abandoned.sum()),new_bed=int((fixed&~spine).sum()),changed_links=int((q!=newq).sum()),net_loss_m=float((h-new).mean()))
        report.append(info)
        h,q=new,newq
    return h,bed,report
