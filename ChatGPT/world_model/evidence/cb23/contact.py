"""Bounded 50 m reconstruction at the two verified D15/D01 coastal ports."""
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
sys.path.insert(0,str(EVIDENCE/'fm22'))
from mouth import ROOT, checked, geom, inventoried, metric, output, save, tiles


def inputs():
    info = inventoried(EVIDENCE/'mp22','map_r6/out/CONTACT.json')
    src = {key:checked(ROOT/rec['path'],rec['sha256']) for key,rec in info['sources'].items()}
    ocean = [row for row in info['paths'] if row['terminal_kind']=='ocean']
    assert len(ocean)==2 and all(p['from_district']==41 and p['terminal_district']==1 for p in ocean)
    return info,src,ocean


def lookup(grid,yx):
    return map_coordinates(grid.astype(float,copy=False),np.moveaxis(yx,-1,0),
                           order=1,prefilter=False,mode='nearest')


class Coast:
    def __init__(self):
        self.info,src,self.ports = inputs()
        port = self.ports[0]
        self.center = np.mean([port['start_yx'],port['terminal_yx']],axis=0)
        self.center[1] = np.mean([p['start_yx'][1] for p in self.ports])
        parent = np.load(src['parent'],mmap_mode='r')
        frame = geom.sheet_geom('lp',*parent.shape)
        lat,lon = frame.latlon(*self.center)
        self.latlon = [float(lat),float(lon)]
        def local(p):
            la,lo = frame.latlon(*p)
            return np.array([(la-lat),metric.wrap_dlon(lo-lon)*np.cos(np.radians(lat))])*metric.KM_PER_DEG*1000
        self.matrix = np.array([local(self.center+unit) for unit in np.eye(2)])
        self.inv = np.linalg.inv(self.matrix)
        # Common metric support for both extents, including the full grading collar.
        hull = np.array([[a,b] for a in (-18000,18000) for b in (-18000,18000)]) @ self.inv + self.center
        self.origin = np.floor(hull.min(axis=0)).astype(int)-3
        hi = np.ceil(hull.max(axis=0)).astype(int)+4
        assert (self.origin>=0).all() and (hi<=parent.shape).all()
        box = tuple(slice(a,b) for a,b in zip(self.origin,hi))
        self.z = np.array(parent[box],dtype=float)
        with np.load(src['partition']) as pack:
            self.cls,self.lake = pack['cls'][box],pack['lake_id'][box]
        with np.load(src['blocks']) as pack:
            blocks=pack['instance']
        y,x = np.indices(self.z.shape)+self.origin[:,None,None]
        self.owner = blocks[y//96,x//96]
        self.edit = (self.cls==12)&(self.lake==0)&np.isin(self.owner,(1,41))
        # Refine the C2 control lattice by half a native cell. Shared dry/ocean
        # edge midpoints and mixed corners meet stage exactly; original posts stay exact.
        fine_shape=tuple(2*n-1 for n in self.z.shape)
        half=np.indices(fine_shape).transpose(1,2,0)*.5
        self.refined = lookup(self.z,half)
        wet = self.cls==0
        y0,x0=np.floor(half).astype(int).transpose(2,0,1)
        y1,x1=np.ceil(half).astype(int).transpose(2,0,1)
        corners=np.stack([wet[i,j] for i,j in ((y0,x0),(y0,x1),(y1,x0),(y1,x1))])
        mixed=corners.any(axis=0)&~corners.all(axis=0)
        self.refined[mixed]=0.
        self.shore=cKDTree((half[mixed]+self.origin-self.center)@self.matrix)
        np.testing.assert_array_equal(self.refined[::2,::2],self.z)

    def sample(self,xy,band):
        raw = xy@self.inv+self.center-self.origin
        assert (raw>=0).all() and (raw<=np.array(self.z.shape)-1).all()
        y,x = np.floor(raw+.5).astype(int).transpose(2,0,1)
        cls,owner=self.cls[y,x],self.owner[y,x]
        stage=np.where(cls==0,0.,np.nan)
        edit=self.edit[y,x]
        base=np.where(edit,lookup(self.z,raw),self.z[y,x])
        base=np.where(cls==0,0.,base)
        result=base.copy()
        if band:
            dist=self.shore.query(xy[edit])[0]
            blend=np.clip(1-dist/(1000*band),0,1)
            result[edit]+=blend*(lookup(self.refined,2*raw)[edit]-base[edit])
        return dict(height_m=result,stage_m=stage,owner=owner.astype('int16'),native_class=cls,
                    editable=edit),base

    def chart(self,n):
        # North and east in the Cëaroi tangent frame. Cell centers nest at 50 m.
        axis=(np.arange(n)-n/2+.5)*50
        return np.stack(np.meshgrid(axis,axis,indexing='ij'),axis=-1)


def run(out):
    coast=Coast()
    records=[]
    for extent in (8,16):
        n=extent*20
        xy=coast.chart(n)
        for band in (0,*coast.info['landward_band_km']):
            fields,base=coast.sample(xy,band)
            wet=np.isfinite(fields['stage_m'])
            counts=wet.reshape(n//5,5,n//5,5).sum(axis=(1,3)).astype('uint8')
            fields.update(wet_count_250=counts,stage_250_m=np.where(counts>0,0.,np.nan),
                          bed_250_m=np.full(counts.shape,np.nan))
            meta=dict(center_native_yx=coast.center.tolist(),center_latlon=coast.latlon,
                native_to_north_east_m=coast.matrix.tolist(),extent_km=extent,landward_band_km=band,
                grid='50 m cell centers increasing north and east; 250 m faces cover 5 by 5 land samples',
                datum='Cëaroi sea level',contract=coast.info['contract'],grade='bounded C2 reconstruction')
            row=tiles.write_tile(out,f'lp_d15_d01_{extent}_{int(band)}',fields,meta,sorted(fields))
            diff=fields['height_m']-base
            records.append(dict(tile=row,extent_km=extent,band_km=band,changed=int(np.count_nonzero(diff)),
                                largest_change_m=float(abs(diff).max())))
    save(out/'TILES.json',dict(ports=coast.ports,tiles=records,inputs=coast.info['sources']))


if __name__=='__main__':
    run(output())
