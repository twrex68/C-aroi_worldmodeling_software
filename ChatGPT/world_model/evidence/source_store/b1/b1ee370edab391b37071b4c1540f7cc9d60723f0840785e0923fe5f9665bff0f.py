"""Serial compiled form of v1's incision and conservative face-volume limiter.

No disk JIT cache, fastmath, parallel reduction, terrain clamp or material input.
No-floor delegation is still the original engine's responsibility.
"""
import numpy as np
from numba import njit


@njit(cache=False)
def _incise(order,recv,z,acc,dist,protect,k,m,dt,crit,floor,area):
    withheld=0.;count=0
    for c in order:
        r=recv[c]
        if r<0 or protect[c] or acc[c]<crit[c] or z[r]>=z[c]:continue
        a=k[c]*acc[c]**m*dt/dist[c]
        wanted=(z[c]+a*z[r])/(1+a);limited=max(wanted,floor[c])
        if limited>wanted:count+=1;withheld+=(limited-wanted)*area[c]
        z[c]=limited
    return count,withheld


def incise(order,recv,z,acc,dist,protect,k,m,dt,crit,floor,area):
    count,withheld=_incise(order,recv,z,acc,dist,protect,k,m,dt,crit,floor,area)
    return dict(incision_limited_cells=count,incision_withheld_m_km2=float(withheld))


@njit(cache=False)
def _diffuse(z,protect,gyy,gxy,gyx,gxx,area,D,sc,dt,n_sub,floor):
    H,W=z.shape;N=H*W;zz=z.ravel()
    ly=np.hypot(gyy,gxy)*1000;lx=np.hypot(gyx,gxx)*1000
    outgoing=np.zeros(N);delta=np.zeros(N);factor=np.ones(N)
    vy=np.zeros(N);vx=np.zeros(N);count=0;withheld=0.
    before=np.sum(zz*area)
    for step in range(n_sub):
        outgoing[:]=0.;delta[:]=0.;factor[:]=1.;vy[:]=0.;vx[:]=0.
        # Match v1's axis order and face orientation; one flux per face.
        for axis in range(2):
            for y in range(H-(1 if axis==0 else 0)):
                for x in range(W-(1 if axis==1 else 0)):
                    c=y*W+x;r=c+(W if axis==0 else 1)
                    if protect[c] or protect[r] or D[c]<=0 or D[r]<=0:continue
                    length=ly if axis==0 else lx;width=lx if axis==0 else ly
                    dist=.5*(length[c]+length[r]);face=.5*(width[c]+width[r]);df=2*D[c]*D[r]/(D[c]+D[r])
                    s=max(-.9*sc,min(.9*sc,(zz[c]-zz[r])/dist))
                    v=df*s/(1-(s/sc)**2)*face*(dt/n_sub)/1e6
                    if axis==0:vy[c]=v
                    else:vx[c]=v
                    if v>=0:outgoing[c]+=v
                    else:outgoing[r]-=v
        for c in range(N):
            if outgoing[c]>0:factor[c]=min(1.,max(zz[c]-floor[c],0.)*area[c]/outgoing[c])
        for axis in range(2):
            for y in range(H-(1 if axis==0 else 0)):
                for x in range(W-(1 if axis==1 else 0)):
                    c=y*W+x;r=c+(W if axis==0 else 1);v=vy[c] if axis==0 else vx[c]
                    adjusted=v*(factor[c] if v>=0 else factor[r])
                    if adjusted!=v:count+=1
                    withheld+=abs(v)-abs(adjusted);delta[c]-=adjusted;delta[r]+=adjusted
        for c in range(N):zz[c]+=delta[c]/area[c]
    return count,withheld,np.sum(zz*area)-before


def diffuse(z,protect,gyy,gxy,gyx,gxx,area,D,sc,dt,n_sub,floor):
    vectors=[np.ascontiguousarray(np.asarray(v).ravel(),dtype=(np.bool_ if i==0 else np.float64)) for i,v in enumerate((protect,gyy,gxy,gyx,gxx,area,D,floor))]
    p,yy,xy,yx,xx,a,d,f=vectors
    count,withheld,residual=_diffuse(z,p,yy,xy,yx,xx,a,d,sc,dt,n_sub,f)
    return dict(diffusion_limited_faces=count,diffusion_withheld_m_km2=float(withheld),diffusion_volume_residual_m_km2=float(residual))
