"""Reconstruct rolling divides and swales on a bounded drainage panel."""
import numpy as np
from scipy.ndimage import (gaussian_filter, distance_transform_edt, map_coordinates,
                           maximum_filter, minimum_filter)
from .channel_network import connected_surface, forest, breach, distribute_fall
from .valley_landscape import fabric
from .floodplain import ease


def sculpt(z,wet,receivers,groups,region,free,pitch,seed,*,noise_field=fabric):
    """Return terrain and new D8 links. z holds water levels on wet samples.

    Two untouched rings around group boundaries keep every divide donor
    and all its receiver choices fixed. Work on heights before extraction
    so channel geometry comes from the new slopes.
    """
    h=z[region]
    channel=wet[region]
    y,x=np.indices(h.shape)
    edge=np.minimum.reduce((y,x,h.shape[0]-1-y,h.shape[1]-1-x))
    zones=groups[region]
    same=maximum_filter(zones,5)==minimum_filter(zones,5)
    sinks=receivers==np.arange(z.size).reshape(z.shape)
    seeds=sinks|wet
    dist=distance_transform_edt(~channel)*pitch
    eligible=free[region]&same&~seeds[region]&(edge>1)&(dist>150.)
    clearance=distance_transform_edt(eligible)*pitch
    fade=ease(clearance/680.)*ease((dist-150.)/430.)
    upland=ease((dist-650.)/1750.)
    mobile=np.zeros_like(wet)
    mobile[region]=eligible
    rng=np.random.default_rng(seed)
    def field(*layers):
        return noise_field(h.shape,pitch,rng,layers)
    def blur(a,m):
        return gaussian_filter(a,m/pitch,mode='reflect')

    # Distort the structural grain before computing runoff, never warp
    # the painted pixels or displace an assigned inlet.
    coords=np.array([y,x],float)
    for c in coords:
        c+=field((1340,210.),(490,64.),(180,15.))/pitch
    def warp(a):
        return map_coordinates(a,coords,order=1,mode='reflect')
    structure=warp(field((1450,.95),(670,.82),(310,.36)))
    spurs=warp(field((350,.88),(165,.50),(78,.19)))
    grain=field((210,.9),(90,.35))
    weather=warp(field((135,.72),(65,.31)))
    # Preserve regional tilt. Replace straight cut edges and develop
    # irregular spurs over broad undissected shoulders.
    regional=blur(h,340)
    lines=h-blur(h,85)
    background=regional+.48*(blur(h,105)-regional)+.17*lines
    amplitude=.32+.68*upland
    target=background+amplitude*(21*np.tanh(structure*.82)+
             (11+4*np.tanh(grain))*np.tanh(spurs)+3.7*weather)
    proposal=z.copy()
    proposal[region]=h+fade*(target-h)
    inside=np.ones_like(wet)
    order=np.argsort(z.ravel())

    impedance=np.exp(np.clip(field((240,.88),(105,.73),(48,.41)),-2.4,1.2))
    def project(proposed,finishing=False):
        # The flood grows from all original exits and the river together.
        # Repair only incoming paths whose level would otherwise rise.
        step=np.full_like(z,1.e-10)
        step[region]+=fade*pitch*((.008 if finishing else .017)*impedance)
        routed=connected_surface(proposed,inside,seeds,step)
        blocked=~mobile&(routed>z)
        if blocked.any():
            cap=proposed.copy()
            touched=breach(cap,z,receivers.ravel(),order,blocked,seeds,mobile)
            # Spread the cut into both shoulders instead of imprinting
            # the line of a single file of protected receivers.
            cut=(proposed-cap)[region]
            trough=np.maximum(cut,blur(maximum_filter(cut,5),85))
            adjusted=proposed.copy()
            adjusted[region]-=np.maximum(cut,fade*trough)
            adjusted[touched]=np.minimum(adjusted[touched],z[touched])
            step[touched]=1.e-10
            routed=connected_surface(adjusted,inside,seeds,step)
        if not np.array_equal(routed[~mobile],z[~mobile]):
            raise ValueError('A protected donor cannot descend')
        return routed

    graded=project(proposal)
    links,area,_=forest(graded,inside,seeds)
    # Tributary shape follows upstream area across the whole panel.
    # Banks spread over a physical width instead of a one-cell incision.
    drainage=area.reshape(z.shape)[region]*(pitch**2/1.e6)
    # Displace continuous valley distance fields rather than discrete
    # receivers. The two scales share a smooth, locally varying deflection
    # so a tributary meets its trunk even when the guide ran on a grid ray.
    bent=np.array([y,x],float)
    for c in bent:
        c+=fade*field((640,118.),(230,56.),(95,14.))/pitch
    def hills(threshold,width):
        near=distance_transform_edt(~((drainage>=threshold)|channel))*pitch
        distance=map_coordinates(blur(near,48),bent,order=1,mode='reflect')
        return 1-np.exp(-np.maximum(0.,distance-22)/width)
    minor=hills(.16,205.)
    major=hills(1.4,390.)
    valley=minor*(14.+5.*np.tanh(grain))+major*(28.+8.*np.tanh(spurs))
    # Local shoulder heights vary with available relief. Broad divides
    # survive the final flood even in a shallow inherited depression.
    rise=valley+.52*(spurs*7.+weather*5.)
    second=graded.copy()
    second[region]+=fade*(amplitude*(rise-16.)+.75*(blur(graded[region],110)-graded[region]))
    graded=project(second)
    # The drainage tree changes after spill grading. Use its active
    # branches as continuous floor guides, with short wandering confined
    # to the shoulders. Keep junctions shared by both upstream branches.
    _,area,_=forest(graded,inside,seeds)
    current=area.reshape(z.shape)[region]*(pitch**2/1.e6)
    deflection=np.array([y,x],float)
    for c in deflection:
        c+=fade*field((480,78.),(175,47.),(75,15.))/pitch
    def bend(a):
        return map_coordinates(a,deflection,order=1,mode='reflect')
    def hollow(k,r):
        dt=distance_transform_edt(~((current>=k)|channel))*pitch
        offset=bend(blur(dt,30))
        return np.exp(-offset/r)
    floors=hollow(.32,130.)
    branches=hollow(1.6,245.)
    drift=bend(graded[region])-graded[region]
    detail=field((165,2.8),(85,1.6),(42,.64))
    # Preserve the fall of the actual bed while tilting the shoulders.
    # Use a smaller cost on the last flood to avoid straight, planar fans.
    final=graded.copy()
    final[region]+=fade*(np.clip(drift,-11.,11.)+
                          amplitude*(3.5-12.*floors-10.*branches+detail))
    graded=project(final,finishing=True)
    links,area,seq=forest(graded,inside,seeds)
    result=distribute_fall(graded,inside,seeds,mobile,links,seq,.001)
    return result,mobile,dict(dissection=int(((drainage>=.12)&eligible).sum()),
                              protected_inflow=int(np.sum(graded!=second)))
