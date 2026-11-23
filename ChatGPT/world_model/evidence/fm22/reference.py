"""Compare opposite banks at common physical support in the retained D15 Norway window and LP."""
import numpy as np
from scipy import ndimage
from mouth import D,RF,checked,geom,metric,output,read,save,sources


def grid(xs,ys,sample):
    x,y=np.meshgrid(xs,ys)
    land=np.zeros(x.shape,int)
    wet=np.zeros_like(land)
    channel=np.zeros_like(land)
    heights=np.zeros(x.shape,float)
    for dy in (-1.,-.5,0,.5,1.):
        for dx in (-1.,-.5,0,.5,1.):
            value,iswet,isnew,valid=sample(x+dx,y+dy)
            dry=~iswet & valid
            land+=dry
            wet+=iswet & valid
            channel+=isnew & valid
            heights+=np.where(dry,value,0.)
    return np.divide(heights,land,out=np.full(x.shape,np.nan),where=land>0),wet>=13,land>=13,channel>0


def sections(fields,local=False):
    z,w,dry,new=fields
    if not local:
        seeds=np.zeros(w.shape,bool)
        seeds[:,0]=w[:,0]
        # The projected rectangle extends beyond the geographic window.
        # Seed water touching its western valid edge, separately on each row.
        valid=w|dry
        for r,row in enumerate(valid):
            if row.any():
                c=int(np.flatnonzero(row)[0])
                seeds[r,c]=w[r,c]
        w=ndimage.binary_propagation(seeds,mask=w)
    rows=[]
    for axis in (0,1):
        water,land,zz,nn=(a.T if axis else a for a in (w,dry,z,new))
        for r,row in enumerate(water):
            edges=np.flatnonzero(np.diff(row.astype(int),prepend=0,append=0))
            for a,b in zip(edges[::2],edges[1::2]):
                width=2.5*(b-a)
                if not 6.4<=width<=15.1 or a<2 or b+1>=len(row):
                    continue
                if not land[r,a-2:a].all() or not land[r,b:b+2].all():
                    continue
                if local and not nn[r,a:b].any():
                    continue
                rows.append([float(zz[r,a-1]),float(zz[r,b]),float(zz[r,a-2]),float(zz[r,b+1]),width])
    if not rows:
        return dict(sections=0)
    a=np.array(rows)
    return dict(sections=len(a),widths_km=sorted(set(a[:,4])),
        first_bank_p10_p50_p90_m=np.percentile(a[:,:2],[10,50,90]).tolist(),
        second_bank_p10_p50_p90_m=np.percentile(a[:,2:4],[10,50,90]).tolist())


def run(out):
    path=checked(RF/'etopo2022_windows_20260924_v1/norway_fjords.npz',
        '65f16461dd830804e59f6c8677749c40fd51ad4be729022daaad20522a9fb3d2')
    with np.load(path) as f:
        z,lat,lon=f['z'],f['lat'],f['lon']
    assert lat[0]>lat[-1] and lon[-1]>lon[0]
    # Spherical azimuthal-equidistant for this Earth window only. The LP
    # coordinates below use the project's separately registered planet.
    phi=np.radians(61.75)
    def norway(x,y):
        rho=np.hypot(x,y)
        arc=rho/6371.0088
        sinc=np.sinc(arc/np.pi)/6371.0088
        cosc=np.cos(arc)
        la=np.degrees(np.arcsin(cosc*np.sin(phi)+y*sinc*np.cos(phi)))
        lo=7.5+np.degrees(np.arctan2(x*sinc,cosc*np.cos(phi)-y*sinc*np.sin(phi)))
        r=np.rint((la-lat[0])/(lat[1]-lat[0])).astype(int)
        c=np.rint((lo-lon[0])/(lon[1]-lon[0])).astype(int)
        valid=(r>=0)&(c>=0)&(r<z.shape[0])&(c<z.shape[1])
        h=z[np.clip(r,0,len(lat)-1),np.clip(c,0,len(lon)-1)]
        return h,h<=0,np.zeros(h.shape,bool),valid & np.isfinite(h)
    nor=sections(grid(np.arange(-180,181,2.5),np.arange(-260,261,2.5),norway))
    g=read(D/'build_r3/out/WALLS.json')
    center=np.array(g['chart_center_yx'])
    frame=geom.sheet_geom('lp')
    clat,clon=frame.latlon(*center)
    with np.load(D/'build_r1/out/mouth_96_on.npz') as f:
        origin=f['origin_yx']
        height,wet,new=f['terrain_m'],np.isfinite(f['marine_stage_m']),f['new_channel']
    def lp(x,y):
        yx=frame.inverse(clat+y/metric.KM_PER_DEG,clon+x/(metric.KM_PER_DEG*np.cos(np.radians(clat))))
        r,c=np.floor(np.array(yx)+.5).astype(int)-origin[:,None,None]
        valid=(r>=0)&(c>=0)&(r<96)&(c<96)
        r,c=np.clip(r,0,95),np.clip(c,0,95)
        return height[r,c],wet[r,c],new[r,c],valid
    lp_result=sections(grid(np.arange(-50,51,2.5),np.arange(-50,51,2.5),lp),local=True)
    save(out/'BANKS.json',dict(norway=nor,lp=lp_result,pitch_km=2.5,samples_per_cell=25,
        width_selection_km=[6.4,15.1],qualification='Screen only. Overlapping sections, coast-connected Norway controls, no site-specific calibration.'))


if __name__=='__main__':
    run(output())
