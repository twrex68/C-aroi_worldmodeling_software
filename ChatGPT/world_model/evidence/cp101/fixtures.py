"""Distinct physical guide problems for joint native landform construction.

All heights, channels and outlets here are analytical test definitions. They
do not bind LP geography or replace any author's height or routing control.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt,binary_dilation
from world_model.coupled_landform import Controls,MaterialPotential,solve


def _line_mask(x,y,ys,xs,half_width):
    centre=PchipInterpolator(ys,xs)
    inside=(y>=ys[0])&(y<=ys[-1])
    distance=np.abs(x-centre(np.clip(y,ys[0],ys[-1])))
    return inside&(distance<=half_width),centre


def build(family,half_m=4000.,*,ordered=False):
    physical_half=half_m+2000.
    n=int(round(2*physical_half/50.))+1
    axis=(np.arange(n)-(n-1)/2)*50.;x,y=np.meshgrid(axis,axis);domain=np.ones(x.shape,bool)
    h=float(half_m)
    if family=='canyon_mesa':
        root_x=[0.,.20,-.09,.04];join=.02;left=[.04,-.14,-.46,-.70];right=[.04,.22,.43,.65]
        width=150.;head_heights=(170.,215.);join_height=70.
        material=MaterialPotential((0.,240.,390.,435.,625.,675.,810.,1000.),
                                   (0.,240.,270.,470.,490.,735.,755.,1030.))
    elif family=='sharp_alpine':
        root_x=[0.,-.10,.12,.02];join=.06;left=[.02,-.16,-.34,-.50];right=[.02,.11,.33,.58]
        width=120.;head_heights=(185.,245.);join_height=65.
        material=MaterialPotential((0.,350.,800.,1400.),(0.,350.,800.,1400.))
    elif family=='hill_plain':
        root_x=[0.,.11,-.13,-.04];join=-.02;left=[-.04,-.21,-.42,-.61];right=[-.04,.20,.40,.53]
        width=80.;head_heights=(30.,42.);join_height=8.
        material=MaterialPotential((0.,100.,200.,300.,400.,500.),(0.,60.,110.,140.,155.,160.))
    else:raise ValueError('Unknown landform family')
    trunk_ys=np.array([-physical_half,-.66*h,-.27*h,join*h]);trunk_xs=h*np.array(root_x)
    left_ys=h*np.array([join,.32,.61,.88]);left_xs=h*np.array(left)
    right_ys=h*np.array([join,.30,.65,.96]);right_xs=h*np.array(right)
    trunk,trunk_curve=_line_mask(x,y,trunk_ys,trunk_xs,width*1.5)
    leftmask,left_curve=_line_mask(x,y,left_ys,left_xs,width)
    rightmask,right_curve=_line_mask(x,y,right_ys,right_xs,width*.90)
    floor=trunk|leftmask|rightmask
    # The corridor is solved as one connected native object. A designed curve
    # stage is not substituted for this field's measured saved-terrain grade.
    stages=Controls(domain.shape)
    outlet=floor&(y==-physical_half)
    bank=np.square(x/(width*1.5))*.03
    stages.add(outlet,bank,role='floor-stage',owner='joint-network')
    for mask,curve,ys,height in ((leftmask,left_curve,left_ys,head_heights[0]),
                                  (rightmask,right_curve,right_ys,head_heights[1])):
        head_row=axis[axis<=ys[-1]][-1]
        head=mask&(y==head_row)
        off=np.square((x-curve(head_row))/width)*.03
        stages.add(head,height+off,role='floor-stage',owner='joint-network')
    join_row=axis[np.argmin(np.abs(axis-join*h))]
    at_join=trunk&(y==join_row)
    stages.add(at_join,join_height+.03*np.square((x-trunk_curve(join_row))/(1.5*width)),
               role='floor-stage',owner='joint-network')
    floor_solution=solve(floor,stages)
    controls=Controls(domain.shape)
    controls.add(floor,floor_solution['height_m'],role='floor',owner='joint-network')
    distance=distance_transform_edt(~floor,sampling=50.)
    if family=='canyon_mesa':
        cap=(distance>=700.)
        heights=875.+36.*np.log1p(distance/700.)
        controls.add(cap,heights,role='cap',owner='common-resistant-cap')
    elif family=='sharp_alpine':
        guides=[
            ([-1.,-.55,.05,.50,1.],[-.67,-.73,-.66,-.80,-.77],[500.,930.,760.,1210.,940.]),
            ([-1.,-.45,.15,.60,1.],[.68,.62,.78,.77,.87],[390.,770.,610.,980.,690.]),
            ([.24,.46,.67,.85,1.],[.02,.07,.00,.08,.04],[210.,610.,1000.,810.,1110.])]
        for index,(gy,gx,gz) in enumerate(guides):
            mask,curve=_line_mask(x,y,h*np.array(gy),h*np.array(gx),28.)
            mask &= distance>=150.
            height=PchipInterpolator(h*np.array(gy),np.array(gz))(np.clip(y,h*gy[0],h*gy[-1]))
            controls.add(mask,height,role='ridge',owner='ridge-'+str(index))
    else:
        # Short unequal crests and an explicit quiet receiving region. The
        # material coordinate softens upper crests without rounding mountains.
        guides=[
            ([-.55,-.22,.12,.44,.82],[-.65,-.72,-.59,-.75,-.74],[45.,88.,116.,81.,130.]),
            ([-.40,-.12,.24,.61,.93],[.65,.72,.70,.81,.86],[50.,81.,104.,88.,117.]),
            ([.26,.49,.72,.98],[.01,.02,-.02,-.02],[45.,98.,117.,85.])]
        for index,(gy,gx,gz) in enumerate(guides):
            mask,_=_line_mask(x,y,h*np.array(gy),h*np.array(gx),28.)
            mask &= distance>=100.
            height=PchipInterpolator(h*np.array(gy),np.array(gz))(np.clip(y,h*gy[0],h*gy[-1]))
            controls.add(mask,height,role='crest',owner='hill-crest-'+str(index))
        plain=(y<-.62*h)&~floor
        # Receiving land meets the actual native bank, not a separate lower
        # analytical plane which could leave a false levee and edge pockets.
        row_bank=np.nanmax(floor_solution['height_m'],axis=1)
        row_bank=np.where(np.isfinite(row_bank),row_bank,0.)
        plane=row_bank[:,None]+1.2+.0004*distance
        controls.add(plain,plane,role='receiving',owner='analytical-plain')
    relationship_proof={}
    if ordered:
        from world_model.evidence.cp101.relationships import compile_relations
        matrix,upper,relation=compile_relations(domain,controls,floor,material)
        result=solve(domain,controls,material=material,relation_matrix=matrix,relation_upper_potential=upper)
        relationship_proof=dict(auxiliary_potential=relation['auxiliary_potential'],wall_edges=relation['wall_edges'],
            relation_data=matrix.data,relation_indices=matrix.indices,relation_indptr=matrix.indptr,relation_upper=upper)
        result['relationship_counts']=relation['counts']
        result['joint_relationships']['minimum_numerical_drop_m']=relation['minimum_numerical_drop_m']
    else:
        result=solve(domain,controls,material=material)
    return dict(**result,**relationship_proof,axis_m=axis,floor=floor,role=controls.role,owner=controls.owner,
        floor_stage_m=floor_solution['height_m'],domain=domain,declared_outlet=np.array([0,n//2]),
        family=family,half_m=h,physical_half_m=physical_half,floor_iterations=floor_solution['iterations'],
        source_use='Analytical hypotheses only; no Earth geometry or fitted metrics.',
        stage_guides=dict(trunk_ys=trunk_ys,trunk_xs=trunk_xs,left_ys=left_ys,left_xs=left_xs,
                          right_ys=right_ys,right_xs=right_xs))
