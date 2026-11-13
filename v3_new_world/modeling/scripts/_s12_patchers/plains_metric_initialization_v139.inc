

def district_metric_chart(frame):
    """Local orthographic metre coordinates with an explicit distortion bound.

    Tangential scale is one; radial scale is cos(angular distance). Refuse
    a frame outside one degree from its centre rather than silently stretching
    the nominal initialization wavelengths. This is a noise chart, not DEM data.
    """
    import cearoi_metric_v1 as M
    g,metric=district_latlon_geometry(frame,(frame['H'],frame['W']))
    lat,lon=g.latlon(np.arange(frame['H'])[:,None],np.arange(frame['W'])[None,:])
    phi=np.radians(lat);phi0=np.radians(frame['lat_n']-frame['H']*frame['dlat_deg']/2.)
    dl=np.radians(lon-(frame['lon_w']+frame['W']*frame['dlon_deg']/2.))
    cosine=np.sin(phi0)*np.sin(phi)+np.cos(phi0)*np.cos(phi)*np.cos(dl)
    minimum=float(cosine.min())
    if minimum < np.cos(np.radians(1.)):
        raise ValueError('Initialization chart exceeds one-degree angular radius')
    radius=M.KM_PER_DEG*180./np.pi*1000.
    east=radius*np.cos(phi)*np.sin(dl)
    north=radius*(np.cos(phi0)*np.sin(phi)-np.sin(phi0)*np.cos(phi)*np.cos(dl))
    return east,north,dict(projection='local orthographic',minimum_radial_scale=minimum,
        maximum_linear_distortion_fraction=1.-minimum,nominal_wavelength_units='chart metres')


def district_metric_noise(frame,seed,hurst):
    """Sample the existing seeded lattice through a bounded physical chart."""
    shape=(frame['H'],frame['W'])
    if frame['H']*frame['W']>262144:
        raise ValueError('Component generation cap remains 262144 cells')
    east,north,record=district_metric_chart(frame)
    _,metric=district_latlon_geometry(frame,shape)
    pitch=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    xx=(east-east.min())/pitch+2.;yy=(north.max()-north)/pitch+2.
    chart_shape=(int(np.ceil(yy.max()))+3,int(np.ceil(xx.max()))+3)
    if np.prod(chart_shape)>1048576:
        raise ValueError('Physical initialization chart exceeds bounded auxiliary grid')
    lattice=NZ.value_noise(chart_shape,4000./pitch,seed,'district-initialization',
        octaves=6,persistence=2.**(-hurst))
    noise=ndimage.map_coordinates(lattice.astype(float),[yy,xx],order=3,mode='nearest',prefilter=True)
    sd=float(noise.std())
    if not np.isfinite(sd) or sd<=0:raise ValueError('Degenerate initialization chart')
    noise=(noise-noise.mean())/sd
    record.update(chart_pitch_m=pitch,chart_shape=list(chart_shape),nominal_largest_lattice_m=4000.,
        native_source_patch=False,normalization='whole component zero mean and unit variance')
    return noise,record


def district_control_distance(authored,context,frame):
    """Spherical distance to fixed centres; fast rectangle plus sparse controls.

    The common numerical context is a rectangular collar. Its nearest cell to
    an interior query is on the first fixed ring. Generic small masks retain
    the existing spherical nearest-centre implementation.
    """
    import cearoi_metric_v1 as M
    shape=(frame['H'],frame['W']);g,_=district_latlon_geometry(frame,shape)
    authored=np.asarray(authored);context=np.asarray(context)
    if any(x.shape!=shape or x.dtype!=bool for x in (authored,context)):
        raise ValueError('Registered boolean distance controls required')
    fixed=authored|context
    if not fixed.any():raise ValueError('At least one fixed distance control required')
    y,x=np.nonzero(~context)
    if not len(y):return np.zeros(shape,float)
    y0,y1,x0,x1=map(int,(y.min(),y.max(),x.min(),x.max()))
    rectangle=np.zeros(shape,bool);rectangle[y0:y1+1,x0:x1+1]=True
    if (y0>0 and x0>0 and y1<shape[0]-1 and x1<shape[1]-1
            and np.array_equal(rectangle,~context) and np.count_nonzero(authored&~context)<=64):
        sub=dict(frame,H=y1-y0+3,W=x1-x0+3,lat_n=frame['lat_n']-(y0-1)*frame['dlat_deg'],lon_w=frame['lon_w']+(x0-1)*frame['dlon_deg'])
        distance=np.zeros(shape,float)
        distance[y0:y1+1,x0:x1+1]=district_boundary_distance(sub)[1:-1,1:-1]
        ay,ax=np.nonzero(authored&~context)
        for start in range(0,shape[0],64):
            ys=np.arange(start,min(start+64,shape[0]))[:,None]
            lat,lon=g.latlon(ys,np.arange(shape[1])[None,:])
            for cy,cx in zip(ay,ax):
                la,lo=g.latlon(cy,cx)
                distance[start:start+len(ys)]=np.minimum(distance[start:start+len(ys)],M.gc_km(lat,lon,la,lo)*1000.)
        return distance
    if np.prod(shape)>262144:raise ValueError('Large irregular context needs a measured distance bound')
    return district_nearest_metric(fixed,g)[0]


def district_metric_relief(height,mask,frame,window_m=1000.,stride_m=250.):
    """Complete physical windows without rounding a kilometre to cell counts.

    Meridian extent and centre-parallel extent are exactly window_m. The
    angular rectangle's east-west span varies with latitude; this definition
    follows the registered row metric. Evaluate extrema at interior grid knots
    and bilinear clipped boundaries. Every interpolation contributor must be
    eligible; excluded cells never contribute. Returns values and centre yx.
    """
    from numba import njit
    h=np.asarray(height);m=np.asarray(mask);shape=(frame['H'],frame['W'])
    _,metric=district_latlon_geometry(frame,shape)
    if h.shape!=shape or m.shape!=shape or m.dtype!=bool or not np.isfinite(h[m]).all():
        raise ValueError('Finite registered relief support required')
    if not np.isfinite([window_m,stride_m]).all() or min(window_m,stride_m)<=0:
        raise ValueError('Positive physical window and stride required')
    dy=float(np.hypot(metric['gyy'][0,0],metric['gxy'][0,0]))*1000.
    dx=np.hypot(metric['gyx'][:,0],metric['gxx'][:,0])*1000.
    @njit(cache=False)
    def measure(z,eligible,dy,dx,span,stride):
        values=[];ys=[];xs=[]
        for y in range(0,z.shape[0],max(1,int(round(stride/dy)))):
            ya=y-span/(2*dy);yb=y+span/(2*dy)
            if ya<0 or yb>z.shape[0]-1:continue
            iy0=int(np.floor(ya));iy1=int(np.ceil(yb))
            for x in range(0,z.shape[1],max(1,int(round(stride/dx[y])))):
                xa=x-span/(2*dx[y]);xb=x+span/(2*dx[y])
                if xa<0 or xb>z.shape[1]-1:continue
                ix0=int(np.floor(xa));ix1=int(np.ceil(xb));valid=True
                for iy in range(iy0,iy1+1):
                    for ix in range(ix0,ix1+1):
                        if not eligible[iy,ix]:valid=False
                if not valid:continue
                low=np.inf;high=-np.inf
                for iy in range(iy0,iy1+1):
                    qy=max(ya,min(yb,float(iy)));jy=int(np.floor(qy));fy=qy-jy;ky=min(jy+1,z.shape[0]-1)
                    for ix in range(ix0,ix1+1):
                        qx=max(xa,min(xb,float(ix)));jx=int(np.floor(qx));fx=qx-jx;kx=min(jx+1,z.shape[1]-1)
                        v=(1-fy)*((1-fx)*z[jy,jx]+fx*z[jy,kx])+fy*((1-fx)*z[ky,jx]+fx*z[ky,kx])
                        low=min(low,v);high=max(high,v)
                values.append(high-low);ys.append(y);xs.append(x)
        return values,ys,xs
    values,ys,xs=measure(np.where(m,h,0.).astype(float),m,dy,dx,float(window_m),float(stride_m))
    return np.asarray(values,float),np.column_stack((ys,xs)).astype(np.int64)
