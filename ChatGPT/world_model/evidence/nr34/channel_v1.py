"""Geographic distances, continuous cross sections and drainage for the north divergent arm."""
import heapq
import numpy as np
from numba import njit
from scipy import ndimage
from scipy.spatial import cKDTree

MOVES=((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1))


class Curve:
    def __init__(self,yx,s,water,bed,width,scale):
        self.yx=yx;self.s=s;self.wa=water;self.be=bed;self.w=width;self.scale=scale
        self.p=yx*scale;self.tree=cKDTree(self.p)
        v=np.gradient(self.p,axis=0);angle=np.unwrap(np.arctan2(v[:,0],v[:,1]))
        self.bend=np.tanh(5300.*ndimage.gaussian_filter1d(np.gradient(angle,s),18.))
        self.sinuous=np.sin(s/2450.+.75*np.sin(s/14400.+.3))*np.cos(s/8700.)

    def project(self,yx):
        p=yx*self.scale;nearest=self.tree.query(p)[1]
        candidates=np.stack((np.maximum(0,nearest-1),np.minimum(len(self.s)-2,nearest)),axis=1)
        pp=self.p[candidates];delta=self.p[candidates+1]-pp
        along=np.sum((p[:,None,:]-pp)*delta,axis=2)/np.maximum(1.e-12,np.sum(delta**2,axis=2))
        along=np.clip(along,0.,1.);rel=p[:,None,:]-pp-along[:,:,None]*delta
        choose=np.argmin(np.sum(rel**2,axis=2),axis=1);rows=np.arange(len(p))
        j=candidates[rows,choose];t=along[rows,choose];v=delta[rows,choose];r=rel[rows,choose]
        # Euclidean endpoint distance makes the ends rounded, without extending
        # a flat infinite corridor from each witness.
        side=np.sign(v[:,0]*r[:,1]-v[:,1]*r[:,0])*np.hypot(r[:,0],r[:,1])
        return j,t,side

    def fields(self,yx,ground,land,lake,sea):
        j,t,side=self.project(yx)
        def mix(f):return f[j]+t*(f[j+1]-f[j])
        wa=mix(self.wa);be=mix(self.be);bend=mix(self.bend);s=mix(self.s)
        w=mix(self.w)*(1.+.085*np.sign(side)*bend)
        wave=mix(self.sinuous)
        a=np.abs(side)/w
        z=np.full(len(yx),np.nan);stage=np.full(len(yx),np.nan)
        wet=(a<=1.)&(land|lake|sea)
        stage[wet]=wa[wet];stage[wet&lake]=self.wa[0];stage[wet&sea]=0.
        a_core=.095+.022*wave
        cross=np.clip((a-a_core)/(1.-a_core),0.,1.)
        power=np.clip(1.53-.28*np.sign(side)*bend+.12*wave,1.1,2.1)
        depth=np.maximum(.018,(wa-be)*np.power(np.maximum(0.,1.-cross**power),.90))
        z[wet]=stage[wet]-depth[wet]
        bank_distance=np.abs(side)-w
        rise=np.maximum(ground-wa,.12)
        extent=np.clip(1460.+16.5*rise+400.*wave+220.*np.sign(side)*bend,850.,5100.)
        bank=land&(bank_distance>0.)&(bank_distance<extent)&np.isfinite(ground)&(ground>wa+.18)
        v=np.clip(bank_distance/extent,0.,1.)
        # Concave cutbanks, inner point bars and irregular low terraces share
        # the same continuous channel geometry. The regional plain takes over
        # with matching height and zero cross-channel derivative at its crest.
        shape=1.-(1.-v)**(1.65+.32*np.sign(side)*bend+.18*wave)
        bars=np.sin(s/920.+1.8*np.sin(s/6700.)+.6*np.sin(s/2440.))
        shape+=.10*bars*v*(1.-v)**2+.075*np.tanh((v-.49)/.105)*v*(1.-v)**2
        bankz=wa+rise*np.clip(shape,0.,1.)
        bankz=np.where(v>=.982,ground,bankz)
        z[bank]=bankz[bank]
        return z,stage,bank,wet,s,extent,v


@njit
def neighbor(k,r,c,dy,dx,adj,h,w):
    y=r+dy;x=c+dx
    n=adj[k,(-1 if y<0 else (1 if y>=h else 0))+1,(-1 if x<0 else (1 if x>=w else 0))+1]
    return n,y%h,x%w


@njit
def grade(raw,locks,adj,epsilon):
    """Reach fixed water through contiguous valid neighbors with strict fallback grades."""
    n,h,w=raw.shape;z=np.full_like(raw,np.inf)
    q=[(0.,0)];q.pop()
    for i in range(n):
        for r in range(h):
            for c in range(w):
                if locks[i,r,c]:
                    z[i,r,c]=raw[i,r,c];heapq.heappush(q,(z[i,r,c],(i*h+r)*w+c))
    while q:
        u,p=heapq.heappop(q);i,r,c=p//(h*w),(p//w)%h,p%w
        if u!=z[i,r,c]:continue
        for dy,dx in MOVES:
            j,y,x=neighbor(i,r,c,dy,dx,adj,h,w)
            if j<0 or locks[j,y,x] or not np.isfinite(raw[j,y,x]):continue
            if dy and dx:
                a,b,d=neighbor(i,r,c,dy,0,adj,h,w);e,f,g=neighbor(i,r,c,0,dx,adj,h,w)
                if a<0 or e<0 or not np.isfinite(raw[a,b,d]) or not np.isfinite(raw[e,f,g]):continue
            v=max(raw[j,y,x],u+epsilon)
            if v<z[j,y,x]:
                z[j,y,x]=v;heapq.heappush(q,(v,(j*h+y)*w+x))
    return z
