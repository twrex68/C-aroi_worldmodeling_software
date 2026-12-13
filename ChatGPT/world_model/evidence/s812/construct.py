"""Provisional R13 apron and basin on the existing northern projection."""
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree

def construct(xy,arc,guide,t,n,tr,bands,nodata,sample,water,out,save):
    # Add a lateral bank on previously empty shelf, preserving every existing cell.
    br=float(guide['outer_break_axis_station_m'])
    occupied=bands[0]!=nodata
    dist,near=distance_transform_edt(~occupied,return_indices=True)
    r,c=np.nonzero((dist>0)&(dist<=48))
    pts=np.stack([tr.c+250*(c+.5),tr.f-250*(r+.5)],axis=1)
    radius,j=cKDTree(xy).query(pts)
    delta=arc[j]-br
    keep=(delta>=-68000)&(delta<=-24000)&(radius>=61500)&water(pts)
    r,c,pts,delta=r[keep],c[keep],pts[keep],delta[keep]
    i,k=near[:,r,c]
    # Only extend quiet flanks away from glacial incision.
    assert r.size>100 and np.max(abs(bands[0,i,k]-bands[2,i,k]))<.01
    u=dist[r,c]*250
    bank=12*np.sin(np.pi*(delta+68000)/44000)**2*np.exp(-((u-6400-900*np.sin(delta/5000))/2700)**2)
    bank*=np.sin(np.pi*u/12250)**2
    shoulder=bands[0,i,k]+bank
    np.savez_compressed(out/'SHELF.npz',row=r,col=c,xy=pts,bed=shoulder,reference=bands[0,i,k],stage=np.zeros_like(bank),bank=bank)
    # Extend in the original terminal bearing. Save the full common overlap.
    results={}
    for name,pitch,start,stop in [('apron',250,-8000,40000),('basin',1000,32000,256000)]:
        along=np.arange(start,stop+1,pitch)
        cross=np.arange(-32000,32001,pitch)
        s,crossgrid=np.meshgrid(along,cross)
        p=xy[-1]+s[...,None]*t+crossgrid[...,None]*n
        ok=water(p)
        observed=sample(p)[0]
        assert ok.all() and np.all(observed[:,s[0]>=1000]==nodata)
        # Nearest installed landward sample on each line supplies the level.
        query=xy[-1]+cross[:,None]*n
        offsets=np.arange(-1500,751,250)
        zz=sample(query[:,None]+offsets[None,:,None]*t)[0]
        last=np.max(np.where(zz!=nodata,offsets,-99999),axis=1)
        assert (last>=-1500).all()
        anchor=zz[np.arange(len(cross)),np.searchsorted(offsets,last)]
        # Extrapolate to the common face at the measured regional dip.
        face=anchor+.012*last
        L=215000.
        h=np.clip(s/L,0,1)
        blend=h*h*(3-2*h)
        plain=-3820.-.00012*(s-L)+4*np.sin(crossgrid/11000+s/22000)+1.6*np.cos(crossgrid/3100-s/8100)
        bed=(1-blend)*face[:,None]-L*.012*h*(1-h)**2+blend*plain
        # Modest oblique spurs taper into a quiet basin, clear of the seam.
        texture=16*np.sin(np.pi*h)**2*np.sin(crossgrid/5600+2*np.sin(s/51000))
        bed+=texture
        bed=np.where(observed!=nodata,observed,bed)
        assert np.all((s>=0)|(observed!=nodata))
        assert np.isfinite(bed).all() and bed.max()<0
        results[name]=dict(along=along,across=cross,xy=p,bed=bed,stage=np.zeros_like(bed),
            inherited=observed!=nodata,face=face,roughness=texture,origin=xy[-1],direction=t,normal=n)
        np.savez_compressed(out/(name.upper()+'.npz'),**results[name])
    a,b=results.values()
    np.testing.assert_array_equal(a['bed'][::4,-33::4],b['bed'][:,:9])
    save('BUILD.json',dict(shelf_cells=len(r),bank_max_m=float(bank.max()),apron_shape=list(a['bed'].shape),
        basin_shape=list(b['bed'].shape),terminal_m=float(b['bed'][32,-1]),break_station_m=br,
        axis_end_m=float(arc[-1]),shared=585))
