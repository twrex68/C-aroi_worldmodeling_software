"""A common geographic water surface across northern LP channels, joins and lake mouths."""
from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from .lp_waterway import require


SUPPORT_M = 8500.
LEVEL_RADIUS_M = 125.
BLEND_END_M = 400.
NODE_NAMES = ('carrand','carrand_main_confluence','osul','wuran','wuran_osul_confluence')


def unit_xyz(affine,y,x):
    t = affine
    lat = np.radians(t[3]+t[4]*x+t[5]*y)
    lon = np.radians(t[0]+t[1]*x+t[2]*y)
    return np.stack((np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)),axis=-1)


class TangentPlane:
    """Gnomonic coordinates. Each accepted great-circle segment projects to a straight line."""
    def __init__(self,affine,radius,native_yx):
        self.affine = affine
        self.radius = radius
        self.origin = unit_xyz(affine,*native_yx)
        self.east = np.cross([0.,0.,1.],self.origin)
        self.east /= np.linalg.norm(self.east)
        self.north = np.cross(self.origin,self.east)

    def project(self,y,x):
        p = unit_xyz(self.affine,y,x)
        factor = np.sum(p*self.origin,axis=-1)
        require((factor>0.9).all(),'Outside the northern fairway tangent frame')
        xy = np.stack((np.sum(p*self.east,axis=-1),np.sum(p*self.north,axis=-1)),axis=-1)
        return xy*(self.radius/factor)[...,None],factor

    def native(self,east,north):
        p = self.origin + east[...,None]*self.east/self.radius + north[...,None]*self.north/self.radius
        lat = np.degrees(np.arctan2(p[...,2],np.hypot(p[...,0],p[...,1])))
        lon = np.degrees(np.arctan2(p[...,1],p[...,0]))
        t = self.affine
        lon = t[0]+(lon-t[0]+180.)%360.-180.
        det = t[1]*t[5]-t[2]*t[4]
        return ((t[1]*(lat-t[3])-t[4]*(lon-t[0]))/det,
                (t[5]*(lon-t[0])-t[2]*(lat-t[3]))/det)


@dataclass
class Node:
    name: str
    native_yx: np.ndarray
    level_m: float
    shore_yx: np.ndarray


class NorthernStage:
    """Continuous inverse-distance blending on the measured guide arcs, exact on each arc.

    At the two junctions the level maneuvering core extends over the two-ship turn.
    At the three shore ports the same treatment extends along the signed face crossing.
    Both transverse and longitudinal callers sample this single geographic function.
    """
    def __init__(self,courses,shores):
        self.nodes = []
        for c in courses:
            key = c.name[0]
            point = c.native_yx[0]
            end = shores[key].native_yx[-1] if key in shores else point
            self.nodes.append(Node(key,point,c.stages_m[0],end))
        require(tuple(n.name for n in self.nodes)==NODE_NAMES,'Invalid northern junction order')
        original = courses[0]
        origin = np.mean([p.native_yx for p in self.nodes],axis=0)
        self.plane = TangentPlane(original.affine,original.radius_m,origin)
        self.local_planes = [TangentPlane(original.affine,original.radius_m,n.native_yx) for n in self.nodes]
        starts,stops,v0,v1,c0,c1,arcs = [],[],[],[],[],[],[]
        for c in [*courses,*shores.values()]:
            xy, factors = self.plane.project(*c.native_yx.T)
            starts.append(xy[:-1]); stops.append(xy[1:])
            v0.append(c.stages_m[:-1]); v1.append(c.stages_m[1:])
            c0.append(factors[:-1]); c1.append(factors[1:])
            arcs.append(np.diff(c.chainage_m)/original.radius_m)
        self.start = np.vstack(starts)
        self.vector = np.vstack(stops)-self.start
        self.length2 = np.sum(self.vector*self.vector,axis=1)
        self.z0 = np.concatenate(v0)
        self.dz = np.concatenate(v1)-self.z0
        self.c0, self.c1 = np.concatenate(c0),np.concatenate(c1)
        self.arc = np.concatenate(arcs)
        self.midpoint = self.start+.5*self.vector
        self.tree = cKDTree(self.midpoint)
        self.longest_half = .5*np.sqrt(self.length2.max())
        self.node_links = []
        for node,local in zip(self.nodes,self.local_planes):
            end,_ = local.project(*node.shore_yx)
            self.node_links.append(end)

    def _blend(self,xy):
        centre = (xy.max(axis=0)+xy.min(axis=0))/2
        radius = np.max(np.linalg.norm(xy-centre,axis=1))+SUPPORT_M+self.longest_half
        candidates = self.tree.query_ball_point(centre,radius)
        weights,levels = np.zeros(len(xy)),np.zeros(len(xy))
        exact = np.full(len(xy),np.nan)
        for i in sorted(candidates):
            delta = xy-self.start[i]
            t = np.clip((delta[:,0]*self.vector[i,0]+delta[:,1]*self.vector[i,1])/self.length2[i],0.,1.)
            dx = delta[:,0]-t*self.vector[i,0]
            dy = delta[:,1]-t*self.vector[i,1]
            d2 = dx*dx+dy*dy
            take = d2 < SUPPORT_M**2
            if not take.any():
                continue
            fraction = t[take]
            # The foot lies on a gnomonic line. Its linear chart fraction must
            # be converted back to distance along the great circle.
            a,b = (1-fraction)/self.c0[i],fraction/self.c1[i]
            along = np.arctan2(b*np.sin(self.arc[i]),a+b*np.cos(self.arc[i]))/self.arc[i]
            z = self.z0[i]+self.dz[i]*along
            d = d2[take]
            coeff = np.square((1-d/SUPPORT_M**2)/np.maximum(d,1.e-8))
            weights[take] += coeff
            levels[take] += coeff*z
            exact[d2<1.e-10] = z[d<1.e-10]
        require((weights>0).all(),'Water sample lacks a nearby northern guide')
        return np.where(np.isfinite(exact),exact,levels/weights)

    def evaluate(self,y,x):
        """Stage in metres at arbitrary native LP positions within the measured fairways."""
        y,x = np.broadcast_arrays(np.asarray(y,dtype=float),np.asarray(x,dtype=float))
        xy,_ = self.plane.project(y,x)
        flat = xy.reshape(-1,2)
        levels = np.empty(len(flat))
        for start in range(0,len(flat),20000):
            levels[start:start+20000] = self._blend(flat[start:start+20000])
        levels = levels.reshape(y.shape)
        for node,local,link in zip(self.nodes,self.local_planes,self.node_links):
            # Skip distant patches before projecting all of a section's samples.
            if (np.abs(y-node.native_yx[0]).min()>8 or np.abs(x-node.native_yx[1]).min()>8):
                continue
            p,_ = local.project(y,x)
            length2 = np.dot(link,link)
            if length2>1.:
                t = np.clip((p[...,0]*link[0]+p[...,1]*link[1])/length2,0.,1.)
                p -= t[...,None]*link
            r = np.hypot(p[...,0],p[...,1])
            u = np.clip((r-LEVEL_RADIUS_M)/(BLEND_END_M-LEVEL_RADIUS_M),0.,1.)
            smooth = u*u*(3-2*u)
            levels = np.where(r<BLEND_END_M,node.level_m+(levels-node.level_m)*smooth,levels)
        return levels
