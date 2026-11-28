"""Canyon terrace deposits, exposed rims and local surface drainage on a continuous physical grid."""
import heapq
import sys
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage

# The hill district's rotated, scale-aware gradient primitive is shared by both surfaces.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'hm33'))
from realism import gradnoise

MOVES=np.array([(0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])


def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2*t)


def deposits(n,e,q,terrace,rim,outer,rise,terrace_rise=18.):
    # Structural grain uses chart positions in kilometres. Rock outcrops and colluvial fans
    # are modulated by local concavity, with exact zero amplitudes on the three ruled breaks.
    a=n+1.75*gradnoise(n,e,9.7,.81,83)+.26*gradnoise(n,e,2.8,-.6,137)
    b=e+2.48*gradnoise(n,e,12.1,-.59,241)+.47*gradnoise(n,e,3.7,.42,179)
    ridges=gradnoise(a,b,4.2,-.64,991,1.31)
    mids=gradnoise(a+.22*ridges,b,1.18,.84,433,1.53)
    chips=gradnoise(a+.11*mids,b,.41,-.85,251,1.35)
    fines=gradnoise(a,b,.155,.27,337)
    fault=np.abs(gradnoise(a,b,1.94,.48,719,1.63)+.18*mids)
    incision=np.exp(-(fault/.095)**2)
    rock=np.clip(.44+.48*ridges+.42*mids+.23*chips+.13*fines,.045,.97)
    rock*=1.-.66*incision
    t=np.clip(q/np.maximum(terrace,.001),0.,1.)
    w=np.clip((q-terrace)/np.maximum(rim-terrace,.001),0.,1.)
    back=np.clip((q-rim)/np.maximum(outer-rim,.001),0.,1.)
    # The signed controls fix the shore, terrace break, rim and end of the back slope.
    # Resolve rock spurs, talus at their toes and notches in the intervening material.
    # A lateral rock joint can cross all three zones; its sides never repeat along chainage.
    strata=gradnoise(a+.31*mids,b-.27*chips,.62,.29,827,1.8)
    spur=smooth((.38+1.15*ridges+.76*mids+.56*strata+.35*chips)/.94)
    joint=np.abs(gradnoise(a+.27*mids,b,.92,-.77,311,1.65)+.27*strata+.11*fines)
    gullies=.24+.76*smooth(joint/.23)
    spur*=gullies
    talus=(4*t*(1.-t))*(4.5*rock+np.minimum(.24*rise,45.)*spur)
    wall=(4*w*(1.-w))*np.minimum(.40*rise,82.)*(.14*rock+.86*spur)
    # Differential erosion sets back some outcrops immediately behind the brow.
    behind=np.maximum(q-rim,0.)
    front=smooth(behind/.20)*np.exp(-behind/(1.15+1.10*spur))*smooth((outer-q)/.38)
    brow=front*np.minimum(.49*rise,99.)*(.07*rock+.93*spur)
    interfluves=4*back*(1.-back)*(16.+31.*np.maximum(ridges+.32,0))*rock
    # A sharp convex-up foot is required by the continuous minimum and the fixed terrace
    # height. At the convex-down brow, both faces can instead meet with one tangent at
    # the exact crest. Relict faces persist in resistant rock; debris mantles eroded spurs.
    mantle=smooth((.27+.97*ridges+.68*mids+.29*strata)/.48)
    divide=np.clip(.58+.35*ridges+.30*joint,.30,.84)
    relief=np.maximum(rise-terrace_rise,0.)
    climb=np.maximum(rim-terrace,.001)
    wall_fan=relief*divide*(w**(1.2+1.5*spur))*(1.-w)
    foot_slope=relief/climb
    spread=np.minimum(.44,.13+.19*spur+.07*rock)
    talus_cap=(1.-divide)*foot_slope*behind*np.exp(-behind/spread)*smooth((outer-q)/.40)
    # Ramp down at the exact outer control. A very short taper also matches the
    # derivative of the original smooth backslope to the far side of the new brow.
    interfluves*=smooth(behind/.14)
    return talus+(1.-mantle)*(wall+brow)+mantle*(wall_fan+talus_cap)+interfluves


@njit
def flood(z,wet,ns,ew):
    """Raise local pits to their lowest available spill; let the unfinished outside drain outward."""
    h,w=z.shape
    traced=np.zeros(z.shape,np.uint8)
    out=z.copy()
    heap=[(0.,-1)]
    heap.pop()
    for y in range(h):
        for x in range(w):
            if not np.isfinite(z[y,x]):continue
            boundary=y==0 or x==0 or y==h-1 or x==w-1
            if not boundary:
                for k in range(1,5):
                    yy=y+MOVES[k,0];xx=x+MOVES[k,1]
                    if not np.isfinite(z[yy,xx]):boundary=True;break
            if wet[y,x] or boundary:
                traced[y,x]=1
                heapq.heappush(heap,(z[y,x],y*w+x))
    while heap:
        elev,i=heapq.heappop(heap)
        y=i//w;x=i%w
        for k in range(1,9):
            dy,dx=MOVES[k];a=y+dy;b=x+dx
            if a<0 or b<0 or a>=h or b>=w or traced[a,b] or not np.isfinite(z[a,b]):continue
            if dy and dx and (not np.isfinite(z[y,b]) or not np.isfinite(z[a,x])):continue
            # 0.0004 m per 50 m gives the filled tail a representable descending receiver.
            out[a,b]=max(z[a,b],elev+8.e-6*np.hypot(dy*ns,dx*ew[a]))
            traced[a,b]=1
            heapq.heappush(heap,(out[a,b],a*w+b))
    return out


@njit
def routes(z,wet,ns,ew):
    """Trace the steepest physical descent and label land that reaches the real water."""
    h,w=z.shape
    d=np.zeros(z.shape,np.uint8)
    sea=wet.copy()
    for y in range(h):
        for x in range(w):
            if not np.isfinite(z[y,x]) or wet[y,x]:continue
            best=0.
            for k in range(1,9):
                dy,dx=MOVES[k];a=y+dy;b=x+dx
                if a<0 or b<0 or a>=h or b>=w or not np.isfinite(z[a,b]):continue
                if dy and dx and (not np.isfinite(z[y,b]) or not np.isfinite(z[a,x])):continue
                slope=(z[y,x]-z[a,b])/np.hypot(dy*ns,dx*ew[y])
                if slope>best:
                    d[y,x]=k;best=slope
    # Follow the forest once per cell. Every stored edge was required to descend.
    visited=np.zeros(z.shape,np.bool_)
    for y in range(h):
        for x in range(w):
            if visited[y,x] or not d[y,x]:continue
            a=y;b=x
            while d[a,b] and not visited[a,b]:
                visited[a,b]=True
                dy,dx=MOVES[d[a,b]]
                a+=dy;b+=dx
            terminal=sea[a,b]
            a=y;b=x
            while d[a,b] and visited[a,b] and sea[a,b]!=terminal:
                sea[a,b]=terminal
                dy,dx=MOVES[d[a,b]]
                a+=dy;b+=dx
    return d,sea
