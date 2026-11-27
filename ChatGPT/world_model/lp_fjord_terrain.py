"""Rasterize directed fjord profiles into a seamless metre-based grid on the Cëaroi sphere."""
import math
import numpy as np
from numba import njit

# Tangent Lambert conformal conic. Ground spacing across the marked northern plates is
# at most 50 m. Radius and scale factors below are for the Cëaroi sphere, not Earth.
PITCH = 50.
RADIUS = 10512070.
PARALLEL = 70.
MERIDIAN = 68.
N = math.sin(math.radians(PARALLEL))
T0 = math.tan(math.pi / 4 + math.radians(PARALLEL) / 2)
F = math.cos(math.radians(PARALLEL)) * T0 ** N / N
RHO0 = RADIUS * F / T0 ** N
CRS = f'+proj=lcc +lat_0={PARALLEL} +lat_1={PARALLEL} +lon_0={MERIDIAN} +R={RADIUS} +units=m +no_defs'
BLOCK = 512
GROUP = 8
NODATA = -9999.

def project(lat, lon):
    phi = np.deg2rad(lat)
    rho = RADIUS * F / np.tan(math.pi/4 + phi/2)**N
    angle = N*np.deg2rad(lon-MERIDIAN)
    scale = N*rho / (RADIUS*np.cos(phi))
    return (rho*np.cos(angle)-RHO0)/PITCH, rho*np.sin(angle)/PITCH, scale

def inverse(row, col):
    east = col*PITCH
    offset = row*PITCH + RHO0
    rho = np.hypot(east,offset)
    lat = np.rad2deg(2*np.arctan((RADIUS*F/rho)**(1/N))-math.pi/2)
    lon = MERIDIAN + np.rad2deg(np.arctan2(east,offset)/N)
    return lat,lon

class Segments:
    """Feature-contiguous segment index. Per-block lists preserve that same order."""
    def __init__(self, profile, transform, block=BLOCK):
        self.block = block
        coords = profile['native_yx']
        lat,lon = transform.latlon(*coords.T)
        yy,xx,k = project(lat,lon)
        self.vertices = np.column_stack((yy,xx,profile['width_m']*k/(2*PITCH),profile['floor_m'],k))
        self.stage = profile['stage_m'].astype(np.float64)
        self.offset = profile['feature_offsets'].astype(np.int64)
        if self.offset[0]!=0 or self.offset[-1]!=len(coords) or np.any(np.diff(self.offset)<1):
            raise ValueError('Invalid ragged profile structure')
        sizes=np.diff(self.offset)
        all_features=np.repeat(np.arange(len(sizes),dtype=np.int32),sizes)
        active=np.isfinite(self.stage)&(profile['status']==0)
        take=active[all_features]
        take[self.offset[1:]-1]=False
        self.start=np.flatnonzero(take).astype(np.int32)
        self.owner=all_features[self.start]
        if not len(self.start):raise ValueError('No usable physical profiles')
        if not np.isfinite(self.vertices[self.start]).all() or not np.isfinite(self.vertices[self.start+1]).all():
            raise ValueError('Active segment without a finite width, location or floor')
        self.first=self.start==self.offset[self.owner]
        self.parent=profile['parent_index'].astype(np.int32)
        self.bounds,self.row0,self.col0,self.ncols,self.bins,self.refs=self.index()

    def index(self):
        a,b=self.vertices[self.start],self.vertices[self.start+1]
        radius=np.maximum(a[:,2],b[:,2])+1.
        if (radius<=1).any():raise ValueError('Nonpositive channel width')
        lo=np.floor((np.minimum(a[:,:2],b[:,:2])-radius[:,None])/self.block).astype(np.int32)
        hi=np.floor((np.maximum(a[:,:2],b[:,:2])+radius[:,None])/self.block).astype(np.int32)
        raw=np.column_stack((lo,hi))
        r0,c0=lo.min(axis=0)
        nr,nc=hi.max(axis=0)-[r0,c0]+1
        bins,refs=make_bins(raw,r0,c0,nr,nc)
        return raw,int(r0),int(c0),int(nc),bins,refs

    def regions(self):
        cells=np.flatnonzero(np.diff(self.bins))
        rows,cols=np.divmod(cells,self.ncols)
        groups=np.unique(np.column_stack(((rows+self.row0)//GROUP,(cols+self.col0)//GROUP)),axis=0)
        return [tuple(map(int,row)) for row in groups]

    def members(self,by,bx):
        y,x=by-self.row0,bx-self.col0
        if y<0 or x<0 or x>=self.ncols or y*self.ncols+x>=len(self.bins)-1:
            return self.refs[:0]
        j=y*self.ncols+x
        return self.refs[self.bins[j]:self.bins[j+1]]

    def render(self,by,bx):
        ids=self.members(by,bx)
        return carve_window(by*self.block,bx*self.block,self.block,ids,self.start,self.owner,
                            self.first,self.parent,self.vertices,self.stage)

@njit(cache=True)
def make_bins(bounds,r0,c0,nr,nc):
    counts=np.zeros(nr*nc,np.int64)
    for a,b,c,d in bounds:
        for y in range(a,c+1):
            for x in range(b,d+1):
                counts[(y-r0)*nc+x-c0]+=1
    offsets=np.empty(len(counts)+1,np.int64)
    offsets[0]=0
    offsets[1:]=np.cumsum(counts)
    nextpos=offsets[:-1].copy()
    refs=np.empty(offsets[-1],np.int32)
    for i in range(len(bounds)):
        a,b,c,d=bounds[i]
        for y in range(a,c+1):
            for x in range(b,d+1):
                k=(y-r0)*nc+x-c0
                refs[nextpos[k]]=i
                nextpos[k]+=1
    return offsets,refs

@njit(cache=True)
def carve_window(row0,col0,size,segment_ids,starts,owners,first,parents,vertices,stages):
    """Evaluate the closest station of each individual guide before combining its wet cuts.

    elevation and stage contain real raster samples. A conflicting pair is recorded as
    two feature slots. Geographic controls decide which candidates can be installed.
    """
    count=size*size
    bed=np.full(count,np.inf,np.float32)
    winner=np.full(count,-1,np.int32)
    other=np.full(count,-1,np.int32)
    # Retain the competing surface with its own centre bed; never merge unequal datums.
    altbed=np.full(count,np.inf,np.float32)
    nearest=np.full(count,np.inf,np.float64)
    candidate=np.empty(count,np.float64)
    touched=np.empty(count,np.int32)
    wet_hits=np.zeros(len(segment_ids),np.int64)
    pos=0
    while pos<len(segment_ids):
        slot=owners[segment_ids[pos]]
        level=stages[slot]
        begin=pos
        used=0
        while pos<len(segment_ids) and owners[segment_ids[pos]]==slot:
            seg=segment_ids[pos]
            v=starts[seg]
            a=vertices[v]
            b=vertices[v+1]
            ry=a[0]-row0
            cx=a[1]-col0
            dy=b[0]-a[0]
            dx=b[1]-a[1]
            denom=dx*dx+dy*dy
            radius=max(a[2],b[2])
            pos+=1
            if denom<1.e-18 or min(a[3],b[3])>=level:
                continue
            ylo=max(0,math.ceil(min(ry,ry+dy)-radius-.5))
            yhi=min(size-1,math.floor(max(ry,ry+dy)+radius-.5))
            for iy in range(ylo,yhi+1):
                y=iy+.5-ry
                if abs(dy)>1.e-12:
                    left=(y-radius)/dy
                    right=(y+radius)/dy
                    l=max(0.,min(left,right))
                    h=min(1.,max(left,right))
                else:
                    l,h=0.,1.
                xlo=max(0,math.ceil(cx+min(l*dx,h*dx)-radius-.5))
                xhi=min(size-1,math.floor(cx+max(l*dx,h*dx)+radius-.5))
                for ix in range(xlo,xhi+1):
                    x=ix+.5-cx
                    dot=(y*dy+x*dx)/denom
                    if first[seg] and parents[slot]<0 and dot<0:
                        continue
                    t=min(1.,max(0.,dot))
                    dist2=(y-t*dy)**2+(x-t*dx)**2
                    k=iy*size+ix
                    rad=a[2]+t*(b[2]-a[2])
                    if dist2>=rad*rad or dist2>=nearest[k]:
                        continue
                    floor=a[3]+t*(b[3]-a[3])
                    if floor>=level:
                        continue
                    if not np.isfinite(nearest[k]):
                        touched[used]=k;used+=1
                    nearest[k]=dist2
                    bank_m=(rad-math.sqrt(dist2))*PITCH/(a[4]+t*(b[4]-a[4]))
                    candidate[k]=level-(level-floor)*min(1.,bank_m/100.)
        wet_hits[begin]=used
        for j in range(used):
            k=touched[j]
            z=np.float32(candidate[k])
            nearest[k]=np.inf
            if winner[k]<0:
                winner[k]=slot;bed[k]=z
            elif abs(level-stages[winner[k]])<.00001:
                if z<bed[k] or (z==bed[k] and slot<winner[k]):
                    bed[k]=z;winner[k]=slot
            elif other[k]==-1:
                other[k]=slot;altbed[k]=z
            elif other[k]>=0 and abs(level-stages[other[k]])<.00001 and z<altbed[k]:
                other[k]=slot;altbed[k]=z
            elif other[k]>=0 and abs(level-stages[other[k]])>=.00001:
                other[k]=-2
    return bed.reshape(size,size),winner.reshape(size,size),other.reshape(size,size),altbed.reshape(size,size),wet_hits
