"""Physical-to-metric transform and source census along the signed lower divergent course."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from rasterio.transform import from_origin
from context import *

def reach(site,aff,bounds):
    radius=10512070.;mx=radius*np.pi/180*np.cos(np.radians(.5*(bounds[1]+bounds[3])));my=radius*np.pi/180
    with np.load(STORE/OUTLETS) as f:v=f['stations'][f['offsets'][1]:]
    assert v[-1,3]==0
    v=v[v[:,0]>=v[-1,0]-28000];s=v[:,0]-v[-1,0]
    p=np.column_stack(((v[:,2]-aff.c)*mx,(v[:,1]-aff.f)*my))
    # Anchor the face, entering the first marine native polygon due east.
    p=np.vstack((p,p[-1]+[600.,0.]));s=np.r_[s,600.];z=np.r_[v[:,3],0.]
    tick=np.unique(np.r_[np.arange(s[0],600.,25.),0.,600.]);q=np.column_stack([np.interp(tick,s,column) for column in p.T])
    left=np.floor(min(0.,q[:,0].min()-3200)/(aff.a*mx));top=np.floor(-max(0.,q[:,1].max()+3200)/(-aff.e*my))
    lastx=np.ceil(max((site['width']+site['source']['frame']['W']+1)*aff.a*mx,q[:,0].max()+3200)/(aff.a*mx))
    lasty=np.ceil(max(site['height']*(-aff.e)*my,-q[:,1].min()+3200)/(-aff.e*my))
    gap=(-int(top),-int(left));h,w=int(lasty-top),int(lastx-left);frame=from_origin(aff.c+left*aff.a,aff.f+top*aff.e,aff.a,-aff.e)
    yy,xx=np.mgrid[:h,:w];x=(left+xx+.5)*aff.a*mx;y=(top+yy+.5)*aff.e*my
    return dict(mx=mx,my=my,p=q,s=tick,z=np.interp(tick,s,z),xy=np.stack((x,y),axis=-1),gap=gap,shape=(h,w),frame=frame,area=bounds)

def previous(g):
    h,w=g['shape'];frame=g['frame'];known_dry=np.full((h,w),np.nan);known_stage=np.full((h,w),np.nan);owners=[]
    x0=frame.c;x1=x0+w*frame.a;y1=frame.f;y0=y1+h*frame.e
    for name in sorted((STORE/'terrain/24-74').rglob('*.tif')):
        with rasterio.open(name) as ds:
            l,b,r,t=ds.bounds
            if min(x1,r)<=max(x0,l) or min(y1,t)<=max(y0,b):continue
            v=aligned_cells(ds,frame,h,w);wet=np.isfinite(v[1]);dry=np.isfinite(v[0])&~wet
            known_dry[dry]=v[0,dry];known_stage[wet]=v[1,wet]
            owners.append(dict(name=name.relative_to(STORE).as_posix(),dry=int(dry.sum()),wet=int(wet.sum())))
    return known_dry,known_stage,owners

def geometry(site,fr,aff,area):
    g=reach(site,aff,area);known_dry,known_stage,files=previous(g);distance,nearest=cKDTree(g['p']).query(g['xy'])
    rawwet=distance<600.;rawfixed=rawwet&np.isfinite(known_dry)
    oncourse=cKDTree(g['xy'].reshape((-1,2))).query(g['p'])[1]
    return g,known_dry,known_stage,files,dict(area=area,shape=list(g['shape']),from_site_corner=list(g['gap']),existing=files,centerline_on_old_dry=int(np.isfinite(known_dry.ravel()[oncourse]).sum()),centerline_on_sea=int(np.isfinite(known_stage.ravel()[oncourse]).sum()),wet_600m_halfwidth_on_legacy_dry=int(rawfixed.sum()),first_conflict_chainage_m=float(g['s'][nearest[rawfixed]].min()) if rawfixed.any() else None,last_conflict_chainage_m=float(g['s'][nearest[rawfixed]].max()) if rawfixed.any() else None)
