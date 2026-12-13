"""Direct F3 continuous-bank terrain, with shared graded dry valley floors.

Coordinate-defined complete drainage neighborhoods precede raster sampling.
No growth-model geometry, rejected target heights or Earth terrain is reused.
"""
import numpy as np
from scipy.ndimage import gaussian_filter,label,distance_transform_edt
from scipy.spatial import cKDTree
from world_model.evidence.fv31.form import noise,fabric,network_surface,ease
from world_model.evidence.fv32.relief import shore_distance,contributing_area
from world_model.evidence.tf111.terrain import forest
from world_model.district_descriptors import _d8_receivers
from numba import njit


def drainage_network():
    paths={};features=[];records=[]
    def add(start,end,width,role,phase,bend=.16):
        start=np.array(start,float);end=np.array(end,float)
        length=np.linalg.norm(end-start);n=max(8,int(length/25.)+1);t=np.linspace(0.,1.,n)
        xy=start[None]+t[:,None]*(end-start)[None]
        # Longitudinal x stays monotone; each child joins an actual parent
        # point. Unequal bends move sideways, not back uphill through x.
        field=noise(t*2.4,np.full_like(t,phase),53)
        xy[:,1]+=np.sin(np.pi*t)**2*length*bend*field
        s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
        w=width*(1.-.38*ease(t))*(1.+.13*noise(s/2100.,np.full_like(t,phase),31))
        path=np.column_stack((s,xy,np.zeros(n),w))
        key=len(paths);paths[str(key)]=path;features.append(dict(i=key,role=role))
        records.append(dict(i=key,role=role,start_xy=start.tolist(),end_xy=end.tolist(),width_m=width))
        return path
    for basin,centre in enumerate((-7300.,300.,7600.)):
        trunk=add((9000.,centre),(-15100.,centre+450.*np.sin(basin+1.)),850.,1,basin+.3,.055)
        for branch,t in enumerate((.19,.32,.45,.59,.72,.85)):
            p=trunk[int(t*(len(trunk)-1)),1:3]
            side=(-1.)**(branch+basin);length=2400.+1400.*(.5+.5*np.sin(branch*2.3+basin))
            head=(p[0]-length,p[1]+side*(1700.+550.*np.cos(branch+basin)))
            arm=add(p,head,490.-branch*21.,3,basin*10.+branch+.7,.19)
            for twig,u in enumerate((.47,.76)):
                q=arm[int(u*(len(arm)-1)),1:3]
                end=(q[0]-900.-350.*np.sin(branch+twig+1.),q[1]-side*(650.+220.*np.cos(branch+twig)))
                add(q,end,245.,5,basin*20.+branch*2.+twig+.2,.18)
    return paths,features,records


@njit
def grade_hollows(z,roots,parent,order):
    out=z.ravel().copy();fixed=roots.ravel()
    for p in order:
        if not fixed[p]:out[p]=max(out[p],np.nextafter(out[parent[p]]+.00001,np.inf))
    return out.reshape(z.shape)


def build(family,core_half=6400.):
    half=core_half+3200.;axis=np.arange(-half,half+1.,50.);x,y=np.meshgrid(axis,axis)
    paths,features,records=drainage_network()
    points=np.concatenate([path[:,1:3] for path in paths.values()])
    axis_all=cKDTree(points).query(np.stack((x,y),axis=-1).reshape(-1,2),workers=1)[0].reshape(x.shape)
    # Dry catchments use narrower channels than the marine F3 case. Evaluate
    # the existing continuous component in a declared2:1 material frame:
    # its57.5m minimum radius and smaller blend are actually sampled at50m.
    # This is a physical shape coefficient, never a coarse DEM upsample.
    width_share={'sharp_alpine':.65,'canyon_mesa':.45,'hill_plain':.30}[family]
    drypaths={key:value.copy() for key,value in paths.items()}
    for path in drypaths.values():path[:,1:3]*=2.;path[:,4]*=2.*width_share
    bank,_,_,axis_distance,_=network_surface(2.*x,2.*y,drypaths,features)
    bank/=2.;axis_distance/=2.
    belt,ribs,slabs,edges=fabric(x,y)
    # Directly formed continuous footprint, as in F3, then one union-distance
    # field for every floor, wall, spur and divide in this neighborhood.
    bank=gaussian_filter(bank,1.5)
    # Every generated reach is necessary. The original marine helper exposes
    # only role<=4 axes; using that as the corridor silently blocked role5
    # twigs, producing240m false floor lifts in the independent audit.
    corridor=85.+15.*ribs-axis_all
    bank=np.logaddexp(bank/35.,corridor/35.)*35.
    valley=bank>0.
    groups,_=label(valley,structure=np.ones((3,3),int))
    attached=np.unique(groups[(axis_all<25.)&valley]);attached=attached[attached>0]
    orphan=valley&~np.isin(groups,attached)
    # As in F3, a disconnected implicit pocket is not an open channel. Keep
    # it as dry terrain instead of assigning an invented low river stage.
    if orphan.any():bank[orphan]=-np.maximum(1.,distance_transform_edt(orphan)[orphan]*50.)
    valley=bank>0.;signed=shore_distance(bank,valley);inland=np.maximum(0.,signed)
    datum=350.-.009*x+.00035*y
    front=3200.+550.*noise(y/6200.,np.full_like(y,.5),83)
    taper=.5+.5*np.tanh((front-x)/1800.)
    if family=='sharp_alpine':
        limit=2100.+420.*belt+220.*ribs
        slope=np.clip(.95+.27*belt+.22*ribs+.09*slabs,.46,1.55)
        rough=(235.*belt+102.*ribs+50.*slabs+17.*edges)
    elif family=='canyon_mesa':
        limit=1020.+160.*belt+70.*ribs
        slope=np.clip(.7+.22*belt+.16*ribs,.32,1.15)
        rough=(100.*belt+48.*ribs+22.*slabs+7.*edges)
    elif family=='hill_plain':
        limit=240.+40.*belt+25.*ribs
        slope=np.clip(.16+.045*belt+.03*ribs,.07,.25)
        rough=(19.*belt+9.*ribs+4.*slabs+1.7*edges)
    else:raise ValueError('Unknown terrain family')
    # Smaller rock discontinuities alter the constructed interfluves before
    # runoff/curvature is evaluated. They are not added as final noise texture.
    fracture=np.zeros(x.shape)
    amplitudes={'sharp_alpine':(200.,145.,95.,55.,30.,14.),
        'canyon_mesa':(85.,65.,45.,24.,12.,6.),'hill_plain':(22.,16.,10.,6.,3.,1.2)}[family]
    for index,(wavelength,amplitude) in enumerate(zip((2400.,1200.,600.,300.,150.,100.),amplitudes)):
        angle=.43+index*1.13;u=np.cos(angle)*x+np.sin(angle)*y+440.*belt+125.*ribs
        v=-np.sin(angle)*x+np.cos(angle)*y+310.*slabs+95.*edges
        rock=1.-np.abs(noise(u/wavelength,v/wavelength,91+index*7))
        fracture+=amplitude*(rock-.71)
    rough+=fracture
    # F3's grade is averaged over230m before extending inland, preventing
    # narrow rock bands from becoming kilometre-long wall rakes.
    broad=gaussian_filter(slope,4.6)
    slope=slope+.78*ease(inland/900.)*(broad-slope)
    wall=limit*(1.-np.exp(-inland*slope/limit))
    local=ease(inland/700.)
    wall*=1.+.8*np.tanh(local*rough/np.maximum(30.,.8*wall))
    wall*=taper
    if family=='canyon_mesa':
        from scipy.interpolate import PchipInterpolator
        # Shared rock packages across an already dissected neighborhood.
        # Saturating upper package preserves mesas; headcuts shape remnants.
        layer=PchipInterpolator([0.,90.,155.,205.,270.,360.,410.,540.,630.,820.,1600.],
            [0.,65.,180.,200.,255.,430.,455.,510.,680.,730.,900.],extrapolate=True)
        wall=layer(wall)
    bowl_coefficient={'sharp_alpine':.00012,'canyon_mesa':.000085,'hill_plain':.000025}[family]
    floor=datum+bowl_coefficient*np.minimum(axis_all,500.)**2*np.exp(-inland/450.)*taper
    geometry=floor+np.maximum(wall,0.)
    # Reuse F3's curvature focus and multiple-receiver runoff on the direct
    # surface. It is a bounded fine process, not the source of valley topology.
    area=contributing_area(geometry,valley)
    smooth=gaussian_filter(geometry,3.6)
    gy,gx=np.gradient(smooth,50.);s=np.maximum(.015,np.hypot(gx,gy));tx,ty=-gy/s,gx/s
    gxy,gxx=np.gradient(gx,50.);gyy,gyx=np.gradient(gy,50.)
    sag=(tx*tx*gxx+tx*ty*(gxy+gyx)+ty*ty*gyy)*200.**2
    focus=gaussian_filter(ease((sag+1.)/8.),2.1)
    incision=(11.*gaussian_filter(np.log1p(area/8.),1.7)+6.5*gaussian_filter(np.log1p(area/8.),5.1))
    scale=.85 if family=='sharp_alpine' else .55 if family=='canyon_mesa' else .16
    cut=scale*incision*(.19+.65*focus)*ease(inland/300.)*taper
    fine=geometry-gaussian_filter(geometry,3.3);fy,fx=np.gradient(fine)
    cross=gaussian_filter((fx*tx+fy*ty)**2,4.);down=gaussian_filter((fy*tx-fx*ty)**2,4.)
    rake=ease((cross/(cross+down+1e-6)-.49)/.38)
    adjustment=-cut-.78*(1.-.72*focus)*rake*fine*ease(inland/300.)
    adjustment=32.*np.tanh(adjustment/32.)
    formed=floor+np.maximum(0.,geometry-floor+adjustment)
    formed[valley]=floor[valley]
    roots=np.zeros(formed.shape,bool);roots[:,-1]=True
    parent,order=forest(formed,roots)
    z=grade_hollows(formed,roots,parent,order)
    change=z-formed
    rec,_=_d8_receivers(z,np.ones(z.shape,bool),50.)
    if np.any((rec<0)&~roots.ravel()):raise ValueError('Raw terrain has an unintended sink')
    # Synthetic centerline stages are controls. The broad implicit footprint
    # can include a raster-fringe hanging pocket; retain its measured stage
    # adjustment explicitly, rather than claiming every geometric bank pixel
    # was an authored lake-height control.
    stage_controls=(axis_all<25.)|roots
    controls=np.where(roots,formed,floor)
    np.testing.assert_array_equal(z[stage_controls],controls[stage_controls])
    raw_receiver=rec.copy();rec[roots.ravel()]=-1
    flow=np.full(z.size,2500.);receipt=np.zeros(z.size)
    for p in np.argsort(-z.ravel(),kind='stable'):
        if rec[p]>=0:flow[rec[p]]+=flow[p]
        else:receipt[p]+=flow[p]
    np.testing.assert_allclose(receipt.sum(),z.size*2500.,rtol=1e-12)
    return dict(height_m=z,initial_m=geometry,pre_material_m=geometry,pre_erosion_m=geometry,
        formed_m=formed,floor_stage_m=np.where(valley,z,np.nan),initial_floor_datum_m=floor,
        valley_stage_adjustment_m=np.where(valley,change,0.),valley=valley,bank=bank,inland_m=inland,
        fixed=stage_controls,fixed_height_m=np.where(stage_controls,controls,np.nan),roots=roots,
        area_m2=flow.reshape(z.shape),mfd_process_area_cells=area,receiver=rec.reshape(z.shape),
        raw_receiver=raw_receiver.reshape(z.shape),receiver_receipt_m2=receipt.reshape(z.shape),axis_m=axis,
        core_half_m=core_half,physical_half_m=half,family=family,native_spacing_m=50.,
        network_records=records,network_features=len(features),
        terrestrial_channel_width_share=width_share,material_coordinate_scale=2.,
        orphan_implicit_pixels=int(orphan.sum()),all_reach_stage_controls=True,
        final_grading=dict(raised_cells=int(np.count_nonzero(change>1e-9)),max_raise_m=float(change.max()),
            maximum_floor_change_m=float(np.max(change[valley])),cut_cells=0),
        stage_names=['continuous network and coherent rock','F3 focus and directional rake','bounded hollow drainage'],
        output_role='Actual continuous-bank terrain elevation, floors and raw receivers',
        morphology_state='development',no_world_cells=True,source_heights_used=False)
