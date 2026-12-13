"""Sculpt an inherited 50 m surface from a mouth and linked valley axes.

Sketch points are pixel centers on the north-up local window. Elevations and
distances inside the operator are metres. No Earth heights enter the carve.
"""
import numpy as np
from scipy.ndimage import gaussian_filter
from .terrain_inherited import _sample_course


def carve(parent, sketch):
    if parent.shape != (201, 201) or not np.isfinite(parent).all():
        raise ValueError("Expected a finite 10 km by 10 km native window")
    row, col = np.indices(parent.shape)
    # Terminate each head against the local plateau. Connected child floors
    # inherit the height of their attachment to the parent incision.
    terrain = parent.astype(float).copy()
    softened = gaussian_filter(terrain, 2.8)
    floors = []
    influence = np.zeros_like(terrain)
    # Add short, unequal reentrants to either flank of each major arm.
    # Their local frames rotate with the sketch on a new bend.
    axes = list(sketch)
    for number, axis in enumerate(sketch[:3]):
        curve, length = _sample_course(np.asarray(axis["path"])*50.)
        curve, length = curve[length>=0], length[length>=0]
        for j, fraction in enumerate((.27,.44,.61,.79)):
            k = np.searchsorted(length, fraction*length[-1])
            direction = curve[k+1]-curve[k-1]
            direction /= np.linalg.norm(direction)
            normal = np.array([-direction[1],direction[0]]) * (-1 if (j+number)%2 else 1)
            start = curve[k]
            run = 430 + 135*((j+2*number)%4)
            elbow = start + run*(.42*normal+.26*direction)
            end = start + run*(normal+.42*direction)
            path = np.clip(np.rint(np.array([start,elbow,end])/50.),1,199).astype(int)
            axes.append(dict(path=path,parent=number,head=True,width=16,grade=.65,rise=.13))
    for axis in axes:
        path = np.asarray(axis["path"])
        xy, chain = _sample_course(path * 50.)
        keep = chain >= 0
        xy, chain = xy[keep], chain[keep]
        if axis["parent"] is None:
            mouth = parent[path[0, 1], path[0, 0]]
        else:
            trunk_xy, trunk_z = floors[axis["parent"]]
            attach = np.argmin(np.linalg.norm(trunk_xy - xy[0], axis=1))
            mouth = trunk_z[attach]
        t = chain / chain[-1]
        end = parent[path[-1, 1], path[-1, 0]] + 35
        floor = mouth + axis["rise"] * chain
        if axis["head"]:
            floor += max(0., end - floor[-1]) * t**1.8
        floors.append((xy, floor))
        # Minimum uphill envelope of the entire graded axis avoids the
        # discontinuities of assigning each wall pixel to its nearest vertex.
        section = np.full_like(terrain,np.inf)
        for k in range(0,len(chain),4):
            dx,dy=col*50.-xy[k,0],row*50.-xy[k,1]
            dist=np.hypot(dx,dy)
            width=axis["width"]*(1-.65*t[k])
            bank=np.maximum(0.,dist-width)
            section=np.minimum(section,floor[k]+axis["grade"]*bank+.04*np.minimum(dist,width))
        # Thin, dipping outcrops are exposed only within the carved walls.
        # Low blocky ribs separated by gullies give the spur a tapering nose.
        contact=mouth+175+.046*(col-path[0,0])*50.-.020*(row-path[0,1])*50.
        rock=section-contact
        outcrop=np.clip((np.sin(col/17.+row/24.)+.6)/1.5,0,1)
        face=outcrop*(28*np.tanh(rock/14.)+15*np.tanh((rock-128)/12.))
        section+=face*np.clip((section-mouth-60)/120,0,1)
        terrain=np.minimum(terrain,section)
        influence=np.maximum(influence,np.clip((parent-section+120.)/220.,0,1))
    # Remove inherited fine terracing immediately along newly exposed shoulders.
    terrain = np.minimum(terrain, parent + influence * (softened-parent))
    edge = np.minimum.reduce([row,col,200-row,200-col])
    fade = np.clip(edge/12.,0,1)
    return parent + fade*fade*(3.-2.*fade)*(terrain-parent)
