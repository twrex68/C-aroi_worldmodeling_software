"""Match the faster accumulation to installed Landlab on three mesh sizes."""
import json,time
import numpy as np
from landlab import HexModelGrid
from world_model.evidence.ph115.process import EvolvingTerrain
from world_model.evidence.ph115.routing import route_mfd
from world_model.evidence.ph115.source import freeze
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def main(a):
    assert declared.record()['declaration']['no_world_region'];freeze(a)
    reports=[]
    for size in (25,41,129):
        g=HexModelGrid((size,size+24),spacing=50.,node_layout='rect');x,y=g.x_of_node,g.y_of_node
        bed=.03*x+25*np.exp(-((x-600)/500)**2)*(1+.3*np.sin(y/270))
        ports=g.boundary_nodes[x[g.boundary_nodes]<50.]
        m=EvolvingTerrain((size,size+24),50.,bed,.4,ports,routing='split')
        t=time.perf_counter();m.fa.run_one_step();native=time.perf_counter()-t
        ar=m.g.at_node['drainage_area'].copy();q=m.g.at_node['surface_water__discharge'].copy()
        native_order=m.g.at_node['flow__upstream_node_order'].copy()
        r=m.g.at_node['flow__receiver_node'].copy();p=m.g.at_node['flow__receiver_proportions'].copy()
        route_mfd(m) # warm compilation separately
        t=time.perf_counter();route_mfd(m);fast=time.perf_counter()-t
        assert np.array_equal(r,m.g.at_node['flow__receiver_node'])
        assert np.array_equal(p,m.g.at_node['flow__receiver_proportions'])
        aa=m.g.at_node['drainage_area'];qq=m.g.at_node['surface_water__discharge']
        # Installed cfuncs.pyx uses C float for proportion and discharge accum,
        # despite double fields. Compare its quantized result separately, and
        # require strict agreement with float64 accumulation on its independent
        # donor-stack order. Do not introduce those float32 losses here.
        independent=m.area.copy()
        for node in native_order[::-1]:
            for target,fraction in zip(r[node],p[node]):
                if target>=0 and target!=node and fraction>0:independent[target]+=independent[node]*fraction
        assert np.allclose(aa,independent,rtol=1e-12,atol=1e-8)
        assert np.allclose(aa,ar,rtol=1e-5,atol=.01)
        assert np.allclose(qq,q,rtol=1e-5,atol=.01)
        terminal=np.all((r==np.arange(len(r))[:,None])|(r<0)|(p==0),axis=1)
        residual=float(qq[terminal].sum()-m.area.sum())
        assert abs(residual)<m.area.sum()*1e-12
        reports.append(dict(size=size,native_seconds=native,fast_seconds=fast,
            speedup=native/fast,max_installed_float32_area_difference_m2=float(abs(aa-ar).max()),
            max_independent_float64_area_difference_m2=float(abs(aa-independent).max()),terminal_water_residual_m3yr=residual))
    (a.out/'ROUTING-PROOF.json').write_text(json.dumps(reports,indent=2)+'\n')
    print('Installed receiver fractions exact; drainage/discharge matched on three native sizes.')

if __name__=='__main__':dispatch(main)
