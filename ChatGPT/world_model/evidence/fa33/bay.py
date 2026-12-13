"""Continue signed fjord floors through their connected, nearshore bay at the same marine stage."""
import numpy as np
import rasterio
from rasterio.warp import reproject, transform_bounds
from rasterio.transform import array_bounds
from scipy import ndimage as nd
from scipy.spatial import cKDTree

def touches_outer_shelf(store,aff,shape,crs):
    y0,x0,y1,x1=array_bounds(*shape,aff)
    for n,path in ((1,'northern-shelf-blend-250m.tif'),(2,'southeastern-trough-and-shelf-edge-250m.tif')):
        with rasterio.open(store/f'terrain/fjords/r13-{n}'/path) as src:
            left,bottom,right,top=transform_bounds(src.crs,crs,*src.bounds)
            if y0>right or y1<left or x0>top or x1<bottom:continue
            out=np.full(shape,-9999.,np.float32)
            reproject(rasterio.band(src,1),out,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,
                dst_transform=aff,dst_crs=crs,dst_nodata=-9999.)
            if np.any(out!=-9999.):return True
    return False

def fit_local_bay(x,y,wet,bed,paths,features,axis,oldwet):
    """Estimate local shelf depth from neighbouring drawn axes on the same connected water."""
    pts=np.column_stack([x.ravel(),y.ravel()])
    weight=np.zeros(x.shape);weighted=np.zeros(x.shape)
    distance=np.full(x.shape,np.inf)
    names=[]
    for rec in features:
        if rec['role']>4:continue
        p=paths[str(rec['i'])]
        # Only genuine submerged stations from a signed profile supply the local depth.
        retained=np.unique(np.r_[np.arange(0,len(p),16),len(p)-1])
        src=p[retained]
        d,j=cKDTree(src[:,1:3]).query(pts)
        d=d.reshape(x.shape);j=j.reshape(x.shape)
        distance=np.minimum(distance,d)
        w=np.exp(-.5*(d/7500.)**2)*(1. if rec['role']==1 else .35)
        weight+=w;weighted+=w*np.maximum(1.,-src[j,3])
        names.append(rec['i'])
    if not names:return bed,np.zeros(x.shape,bool),distance,np.full(x.shape,np.nan)
    depth=weighted/np.maximum(weight,1.e-12)
    # The reviewed 26 km chart bounds the local continuation. Beyond this the
    # regional shelf needs its own controls. Store only the connected marine basin.
    groups,_=nd.label(wet)
    labelled=np.unique(groups[wet & ((axis<275.)|oldwet)])
    join=wet & np.isin(groups,labelled[labelled>0]) & (distance<26000.) & (weight>1.e-4)
    offshore=nd.distance_transform_edt(wet)*50.
    ss=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
    share=ss(distance/3600.)*ss(offshore/1700.)
    # The review form used a 94 m open-bay reference. Replace that local datum
    # by the stations connected to this bay; retain its rock highs, shoals and bed.
    # Signed inland grades rise 5 m in about 11.5 km; use the same gentle outward
    # deepening until the independent shelf meets the local reach.
    correction=share*(depth-94.+.000435*np.minimum(distance,26000.))
    result=np.where(join,np.minimum(-.002,bed-correction),bed)
    return result,join,distance,depth
