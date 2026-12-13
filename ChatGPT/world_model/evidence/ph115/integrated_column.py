"""Integrated SPACE-cover equations, with explicit split-flow flux dispatch.

The local ODE is analytic for constant incoming mean solid flux, Q and S.
This adapter is independently tested; it is not unmodified Landlab SPACE.
"""
import numpy as np
from numba import njit

@njit(cache=True)
def cover(h,es,er,solid_in,a,q,phi,settling,hstar,dt):
    f=settling*a/(q+settling*a)
    dep=settling*solid_in/(dt*(q+settling*a))
    beta=(dep-(1-f)*es)/(1-phi)
    gamma=((1-f)*es+f*er)/(1-phi)
    u=beta*dt/hstar
    if gamma<=1e-300:
        exposure=dt*np.exp(-h/hstar)
    else:
        if abs(u)<1e-6:
            ratio=1-u/2+u*u/6-u*u*u/24
            logx=np.log(gamma)+np.log(dt/hstar)+np.log(ratio)-h/hstar
        elif beta>0:
            logx=np.log(gamma)-np.log(beta)+np.log(-np.expm1(-u))-h/hstar
        else:
            log_expm1=-u+np.log1p(-np.exp(u)) if -u>50 else np.log(np.expm1(-u))
            logx=np.log(gamma)-np.log(-beta)+log_expm1-h/hstar
        if logx < -40:exposure=np.exp(np.log(hstar)-np.log(gamma)+logx)
        else:exposure=hstar/gamma*np.logaddexp(0.,logx)
    if exposure < -1e-12 or exposure>dt*(1+1e-9):raise ValueError('Invalid bedrock exposure integral')
    if abs(u)<1e-6:new_h=h+beta*dt+gamma*exposure
    elif beta>0:
        term=gamma/beta*(-np.expm1(-u))
        new_h=hstar*(u+np.logaddexp(h/hstar,np.log(max(1e-300,term))))
    else:
        equilibrium=-gamma/beta
        new_h=hstar*np.logaddexp(h/hstar+u,np.log(max(1e-300,equilibrium*(-np.expm1(u)))))
    if new_h < -1e-10:raise ValueError('Negative cover')
    return max(0.,new_h),er*exposure

@njit(cache=True)
def evolve_split(order,receivers,proportions,area,q,slope,b,h,kbr,ksed,phi,settling,hstar,dt,threshold,feed):
    nn=len(b);incoming=feed.copy();outgoing=np.zeros(nn)
    bb=b.copy();hh=h.copy();eroded=0.;exported=0.
    for index in range(len(order)-1,-1,-1):
        n=order[index];a=area[n]
        if a==0:exported+=incoming[n];continue
        ispit=True
        for branch in range(receivers.shape[1]):
            r=receivers[n,branch]
            if r>=0 and r!=n and proportions[n,branch]>0:ispit=False
        if ispit or q[n]<=0:
            hh[n]+=incoming[n]/((1-phi)*a);continue
        power=max(0.,np.sqrt(q[n])*max(0.,slope[n])-threshold)
        new_h,cut=cover(h[n],ksed[n]*power,kbr[n]*power,incoming[n],a,q[n],phi,settling,hstar,dt)
        hh[n]=new_h;bb[n]-=cut
        solid=incoming[n]+a*(cut-(1-phi)*(new_h-h[n]))
        if solid< -max(1e-6,incoming[n]*1e-10):raise ValueError('Negative sediment export')
        outgoing[n]=max(0.,solid)
        for branch in range(receivers.shape[1]):
            r=receivers[n,branch]
            if r>=0 and r!=n and proportions[n,branch]>0:incoming[r]+=outgoing[n]*proportions[n,branch]
        eroded+=a*cut
    return bb,hh,incoming,outgoing,exported,eroded

@njit(cache=True)
def evolve(order,receiver,area,q,slope,b,h,kbr,ksed,phi,settling,hstar,dt,threshold=0.):
    return evolve_split(order,receiver.reshape((-1,1)),np.ones((len(receiver),1)),area,q,slope,b,h,
        kbr,ksed,phi,settling,hstar,dt,threshold,np.zeros(len(b)))
