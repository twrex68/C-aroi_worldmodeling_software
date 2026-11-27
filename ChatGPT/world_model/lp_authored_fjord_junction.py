"""Carve an authored red trunk and a physically attached orange branch on a local 50 m chart."""
from pathlib import Path
import numpy as np
from scipy import ndimage
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from .contracts import ContractError
from .lp_district_window import INPUTS
from .lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from .lp_terrain_bindings import MODEL,checked_sha
from .obligations import declared
from .safe_io import load_json

CANDIDATES=MODEL/'evidence/fb28/plan_r5/out/JUNCTIONS.json'
CANDIDATES_SHA='2a7567e4efeeb576b88eb945c54e4021ac8ca1cdf3a95a026406aa0aad81e47f'
PITCH=.05
R=planet.RADIUS_KM

def require(ok,reason):
    if not ok:raise ContractError(reason)


def project(phi0,lam0,lat,lon):
    p=np.radians(lat);d=np.radians(lon)-lam0
    return np.stack([R*np.cos(p)*np.sin(d),R*(np.cos(phi0)*np.sin(p)-np.sin(phi0)*np.cos(p)*np.cos(d))],axis=-1)


def inverse(phi0,lam0,east,north):
    e=east/R;n=north/R;cos=np.sqrt(1-e**2-n**2)
    return np.degrees(np.arcsin(cos*np.sin(phi0)+n*np.cos(phi0))),np.degrees(lam0+np.arctan2(e,cos*np.cos(phi0)-n*np.sin(phi0)))


def on_line(x,y,coords):
    closest=np.full(np.broadcast_shapes(np.shape(x),np.shape(y)),np.inf);station=np.zeros_like(closest)
    start=0.
    for a,b in zip(coords[:-1],coords[1:]):
        ab=b-a;seg=np.linalg.norm(ab)
        if seg<=1e-10:continue
        u=np.clip(((x-a[0])*ab[0]+(y-a[1])*ab[1])/(seg*seg),0,1)
        d=(x-a[0]-u*ab[0])**2+(y-a[1]-u*ab[1])**2
        use=d<closest
        station=np.where(use,start+u*seg,station);closest=np.minimum(closest,d)
        start+=seg
    return np.sqrt(closest),station,start


def positions_on(coords,station):
    chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(coords,axis=0),axis=1))]
    return np.array([np.interp(station,chain,coords[:,i]) for i in range(2)])


def features(root):
    root=Path(root)
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    checked_sha(CANDIDATES,CANDIDATES_SHA)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    p=root/INPUTS['partition'][0];checked_sha(p,INPUTS['partition'][1])
    with np.load(p,allow_pickle=False) as a:cls=a['cls']
    start=np.zeros(cls.shape,bool);start[2336,7136]=True
    sea=ndimage.binary_propagation(start,structure=ndimage.generate_binary_structure(2,1),mask=(cls==0)|(cls==1))
    return load_json(CANDIDATES),NativeTransform.from_json(root/TRANSFORM),cls,sea


def construct(root,record,tf,cls,sea):
    parent,child=record['trunk'],record['branch'];pr,br=parent['r136_2c'],child['r136_2c']
    require(parent['tier']==child['tier']=='authored_stroke' and child['joins']==parent['id'],'Unrelated or generated controls')
    get=lambda f:np.array([[p['y'],p['x']] for p in f['centreline_native']],float)
    pn=get(parent);bn=get(child)[::-1]
    y0,x0=pn[0]
    origin=np.array(tf.latlon(y0,x0));phi,lam=np.radians(origin)
    pm=project(phi,lam,*tf.latlon(*pn.T))
    bm=project(phi,lam,*tf.latlon(*bn.T))
    inward=pm[1]-pm[0];inward/=np.linalg.norm(inward);across=np.array([inward[1],-inward[0]])
    axes=np.array([across,inward])
    pc=pm@axes.T;bc=bm@axes.T
    separation,junction,plen=on_line(*bc[0],pc);junction=float(junction);separation=float(separation)
    join=positions_on(pc,junction)
    initial=pr['mouth_abs_elevation_m'];inherited=br['mouth_abs_elevation_m']
    rate=(initial-inherited)/junction
    require(5/15.-.002<=rate<=5/8.+.002,'Staged parent/child depths incompatible with physical junction chainage')
    psta=parent['stations'];bst=child['stations']
    w=lambda st,frac:np.interp(frac,[s['frac'] for s in st],[s['width_km'] for s in st])
    require(separation<=.5*w(psta,junction/plen),'Registered orange ends beyond its red parent valley')
    if separation>1e-8:bc=np.vstack([join,bc])
    # Terrain support ends a short way beyond the confluence. Datum and continuation inland
    # are preserved by saving chainage and source geometry for the next owned cut.
    halfcols=int(np.ceil(max(7.,pr['mouth_width_km']+1.)/PITCH))
    extent=int(np.ceil(max(12.,join[1]+5.0)/PITCH))
    normal=np.arange(-halfcols,halfcols+1)*PITCH
    longitudinal=np.arange(-40,min(extent,590)+1)*PITCH
    x,y=np.meshgrid(normal,longitudinal)
    en=x[...,None]*across+y[...,None]*inward
    lat,lon=inverse(phi,lam,en[...,0],en[...,1])
    matrix=np.column_stack([np.asarray(tf.latlon(y0+1,x0))-origin,np.asarray(tf.latlon(y0,x0+1))-origin])
    native=np.linalg.solve(matrix,np.stack([(lat-origin[0]).ravel(),(lon-origin[1]).ravel()]))
    iy,ix=np.floor(native+np.array([y0,x0])[:,None]+.5).astype(np.int16).reshape(2,*x.shape)
    box=[int(iy.min()),int(ix.min()),int(iy.max())+1,int(ix.max())+1]
    declared.require_inside('lp',box,root=root)
    original=cls[iy,ix];marine=sea[iy,ix]
    dp,sp,_=on_line(x,y,pc);db,sb,blen=on_line(x,y,bc)
    radius=w(psta,sp/plen)/2;rb=w(bst,1-sb/blen)/2
    dz=np.minimum(sp,junction)*rate+np.maximum(sp-junction,0)*pr['backgrade_rate_m_per_km']
    bedp=initial-dz
    bedb=inherited-sb*br['backgrade_rate_m_per_km']
    # A short exact mouth transect joins the curved interior guide without modifying
    # the original port width, its centre depth or either side of the opening.
    taper=np.clip(y/max(.05,min(.8,junction/3)),0,1)
    taper=taper*taper*(3-2*taper)
    rp=(1-taper)*abs(x)/(.5*pr['mouth_width_km'])+taper*dp/radius
    zp=bedp*(1-rp**2.25)
    zb=bedb*(1-(db/rb)**2.25)
    zb=np.where(taper<1.,np.inf,zb)
    inside=(y>=0)
    wetp=(rp<=1)&inside
    wetb=(db<=rb)&(taper==1)&inside
    carved=wetp|wetb
    require(np.all((original[carved]!=2)&(original[carved]!=3)),'A freshwater cell needs its own receiving-stage join')
    require((carved&marine).any() and (carved&~marine).any(),'Neither original marine connection nor newly cut ground proven')
    # Preserve open marine water outside the two excavation footprints. Never infer an offshore bed.
    wet=carved|marine
    bed=np.where(carved,np.minimum(zp,zb),np.nan)
    # Construct only the first kilometre of the flanks; their continuing upland is R94/R125 terrain.
    # A 35% wall gradient outside the ruled shoreline is an engineering interpolation.
    d_wall=np.minimum((rp-1)*radius,np.where(taper==1,db-rb,np.inf))
    land=(~wet)&inside&(d_wall>=0)&(d_wall<=1)&~np.isin(original,[2,3,4,5])
    terrain=np.where(land,350*d_wall,np.nan)
    stage=np.where(wet,0.,np.nan)
    require(land.any() and (wetb&~wetp&~marine).any(),'Missing nonmarine orange excavation or dry flank')
    connected=ndimage.binary_propagation(marine&carved,structure=ndimage.generate_binary_structure(2,1),mask=carved)
    require(np.all(connected[carved]),'Disconnected fine wet carve')
    # Native source records specify width along the waterline and deepest floor below the receiving datum.
    mouth_row=40;middle=halfcols
    require(abs(bed[mouth_row,middle]-initial)<.001,'Disturbed signed central mouth depth')
    mouth_width=wetp[mouth_row].sum()*PITCH
    require(abs(mouth_width-pr['mouth_width_km'])<=PITCH+1e-9,'Mouth width differs by more than a grid cell')
    ji=int(np.argmin(abs(longitudinal-join[1])));jj=int(np.argmin(abs(normal-join[0])))
    require(abs(bed[ji,jj]-inherited)<.4,'Joined raster bed departs from signed orange receiving floor')
    fields=dict(land_height_m=terrain.astype(np.float32),water_surface_m=stage.astype(np.float32),seabed_m=bed.astype(np.float32),
                red_trunk_wet=wetp,orange_branch_wet=wetb,prior_connected_marine=marine,native_y=iy,native_x=ix,
                cross_km=normal,along_km=longitudinal,trunk_xy_km=pc,branch_xy_km=bc)
    report=dict(plate=record['plate'],trunk=parent['id'],branch=child['id'],native_bbox=box,shape=list(x.shape),
          projection='local orthographic on the Cearoi sphere',planet_radius_m=R*1000,origin_latlon=list(map(float,origin)),
          axes_across_inward_east_north=axes.tolist(),nominal_pitch_m=50.,mouth_cell=[mouth_row,middle],
          signed_mouth_width_km=pr['mouth_width_km'],measured_mouth_width_km=float(mouth_width),
          signed_mouth_floor_m=initial,parent_controlled_grade_m_per_km=rate,inland_parent_grade_m_per_km=pr['backgrade_rate_m_per_km'],
          branch_grade_m_per_km=br['backgrade_rate_m_per_km'],synthetic_connection_inside_parent_km=separation,
          junction_station_km=junction,junction_xy_km=join.tolist(),junction_cell=[ji,jj],signed_junction_floor_m=inherited,
          measured_junction_cell_m=float(bed[ji,jj]),inherited_surface_m=0.,carved_bed_cells=int(carved.sum()),
          channel_cells_former_dry=int((carved&~marine).sum()),orange_cells_former_dry_outside_red=int((wetb&~wetp&~marine).sum()),
          dry_flank_samples=int(land.sum()),postcarve_sea_connected=True,
          limits='Two authored reaches. Other authored and generated terrain is not composed in the component DEM. Original ocean outside these cuts has water but no supplied bed. One kilometre of dry walls; upper R94 slopes need an outer terrain join.')
    return fields,report
