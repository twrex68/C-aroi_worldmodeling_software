"""Exact local SPACE cover ODE with conservative integrated sediment supply.

For fixed incoming mean solid flux and Q,S within one short step:
H' = beta + gamma exp(-H/Hstar). This removes the thin-cover explicit
stiffness without depositing a fictitious dry fill. Upstream mean outflux
supplies the next cell. External step convergence remains required.
"""
import numpy as np
from numba import njit

@njit(cache=True)
def evolve(order,receiver,area,q,slope,b,h,kbr,ksed,phi,settling,hstar,dt,threshold=0.):
    nn=len(b);incoming=np.zeros(nn);outgoing=np.zeros(nn)
    bb=b.copy();hh=h.copy();eroded=0.;exported=0.
    for index in range(len(order)-1,-1,-1):
        n=order[index];r=receiver[n];a=area[n]
        if a==0:
            exported+=incoming[n]
            continue
        if r==n or q[n]<=0:
            hh[n]+=incoming[n]/((1-phi)*a)
            continue
        power=max(0.,np.sqrt(q[n])*max(0.,slope[n])-threshold)
        es=ksed[n]*power;er=kbr[n]*power
        f=settling*a/(q[n]+settling*a)
        dep=settling*incoming[n]/(dt*(q[n]+settling*a))
        beta=(dep-(1-f)*es)/(1-phi)
        gamma=((1-f)*es+f*er)/(1-phi)
        # y=exp(H/Hstar); use log-domain expm1 identities for thick deposits.
        if abs(beta*dt/hstar)<1e-9:
            new_h=hstar*np.logaddexp(h[n]/hstar,np.log(max(1e-300,gamma*dt/hstar)))
        elif beta>0:
            u=beta*dt/hstar
            term=gamma/beta*(-np.expm1(-u))
            new_h=hstar*(u+np.logaddexp(h[n]/hstar,np.log(max(1e-300,term))))
        else:
            u=beta*dt/hstar
            equilibrium=-gamma/beta
            # For u<=0 both terms nonnegative; no cancellation at bare rock.
            new_h=hstar*np.logaddexp(h[n]/hstar+u,np.log(max(1e-300,equilibrium*(-np.expm1(u)))))
        if gamma>1e-30:
            exposure=(new_h-h[n]-beta*dt)/gamma
        else:exposure=dt*np.exp(-h[n]/hstar)
        cut=er*exposure
        hh[n]=new_h;bb[n]-=cut
        solid=incoming[n]+a*(cut-(1-phi)*(new_h-h[n]))
        if solid< -max(1e-6,incoming[n]*1e-10):raise ValueError('Negative sediment export')
        outgoing[n]=max(0.,solid)
        incoming[r]+=outgoing[n]
        eroded+=a*cut
    return bb,hh,incoming,outgoing,exported,eroded
