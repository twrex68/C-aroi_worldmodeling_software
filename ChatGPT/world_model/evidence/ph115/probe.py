"""Runtime witnesses for the installed SPACE implementation, not terrain approval."""
import inspect,json
import numpy as np
from landlab import RasterModelGrid,HexModelGrid,NodeStatus
from landlab.components import FlowAccumulator,Space,DepressionFinderAndRouter
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity

def case(kind,bowl,phi):
    g=RasterModelGrid((11,13),xy_spacing=50.) if kind=='raster' else HexModelGrid((11,13),spacing=50.,node_layout='rect')
    x,y=g.x_of_node,g.y_of_node
    g.status_at_node[g.boundary_nodes]=NodeStatus.CLOSED
    if not bowl:
        port=g.boundary_nodes[np.argmin(x[g.boundary_nodes]**2+(y[g.boundary_nodes]-250)**2)]
        g.status_at_node[port]=NodeStatus.FIXED_VALUE
        bed=np.hypot(x,y-250)*.15
    else:bed=.001*((x-300)**2+(y-250)**2)
    z=g.add_field('topographic__elevation',bed+1.,at='node')
    b=g.add_field('bedrock__elevation',bed.copy(),at='node')
    h=g.add_ones('soil__depth',at='node')
    fa=FlowAccumulator(g,flow_director='D8' if kind=='raster' else 'Steepest',runoff_rate=1.)
    fa.run_one_step()
    sp=Space(g,K_sed=1e-4,K_br=1e-5,F_f=0,phi=phi,H_star=.5,v_s=.001,
             m_sp=.5,n_sp=1,solver='adaptive',sp_crit_sed=0,sp_crit_br=0)
    area=g.cell_area_at_node.copy();core=g.core_nodes.copy()
    initial=float(np.sum(area*(b+(1-phi)*h)))
    export=0.;max_residual=0.;max_surface_identity=0.;max_negative=0.
    for step in range(100):
        fa.run_one_step();before=b.copy();hs=h.copy();dt=.1
        sp.run_one_step(dt)
        ports=g.boundary_nodes[g.status_at_node[g.boundary_nodes]==NodeStatus.FIXED_VALUE]
        exported=float(g.at_node['sediment__influx'][ports].sum()*dt)
        export+=exported
        change=float(np.sum(area*(b-before+(1-phi)*(h-hs))))
        max_residual=max(max_residual,abs(change+exported))
        max_surface_identity=max(max_surface_identity,float(np.abs(z-b-h).max()))
        max_negative=max(max_negative,float(max(0,-h.min())))
    final=float(np.sum(area*(b+(1-phi)*h)))
    assert abs(initial-final-export)<1e-5,(kind,bowl,phi,initial-final-export)
    assert max_negative==0 and max_surface_identity<1e-10
    assert max_residual<1e-5
    if bowl:assert export==0 and h[core].max()>1.
    return dict(kind=kind,bowl=bowl,phi=phi,steps=100,dt_years=.1,
        solid_residual_m3=initial-final-export,max_step_residual_m3=max_residual,
        exported_solid_m3=export,max_soil_m=float(h.max()),max_identity_error_m=max_surface_identity,
        area_m2=float(area[core[0]]),flow_director='D8' if kind=='raster' else 'Steepest')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    results=[case(k,b,p) for k in ('raster','hex') for b in (False,True) for p in (0.,.3)]
    # Geometry calculation has no authority to fill dry ground.
    g=RasterModelGrid((9,9),xy_spacing=50.)
    z=g.add_field('topographic__elevation',((g.x_of_node-200)**2+(g.y_of_node-200)**2)/10000,at='node')
    original=z.copy();fa=FlowAccumulator(g,flow_director='D8');fa.run_one_step()
    mapper=DepressionFinderAndRouter(g,routing='D8',reroute_flow=False);mapper.map_depressions()
    assert np.array_equal(original,z)
    from world_model.obligations.epoch import bridge
    record=dict(cases=results,depression_geometry_left_ground_bit_exact=True,
        registry_epoch=bridge()['current_registry_sha256'],
        installed_space_source=file_identity(inspect.getfile(Space)),space_signature=str(inspect.signature(Space)))
    (a.out/'PROOFS.json').write_text(json.dumps(record,indent=2)+'\n')
    print('8 SPACE mass witnesses and unchanged-ground depression witness passed.',flush=True)

if __name__=='__main__':dispatch(main)
