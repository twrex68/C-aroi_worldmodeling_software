"""Build analytical structural hypotheses; no real LP heights or review request."""
import json
from pathlib import Path
import time
import numpy as np
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
from world_model.evidence.qr91.structural import Frame
from world_model.evidence.qr91.structural_mesh import evolve_mesh
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    rows=[]
    for family in ('canyon_mesa','sharp_alpine','hill_plain'):
        for n in (257,513):
            start=time.monotonic()
            half=(n-1)*25.
            frame=Frame(n,origin_x_m=-half,origin_y_m=-half)
            result=evolve_mesh(family,frame,193,steps=120)
            path=a.out/(family+'-'+str(n)+'.npz')
            np.savez_compressed(path,height=result['height'],initial=result['initial'],
                                pre_overprint=result['pre_overprint'],area_m2=result['area_m2'])
            rows.append(dict(family=family,n=n,spacing_m=50.,extent_km=2*half/1000.,
                elapsed_seconds=time.monotonic()-start,file=dict(path=str(path),**file_identity(path)),
                range_m=[float(result['height'].min()),float(result['height'].max())],
                quality=result['quality'],world_cells=0,mesh_nodes=result['mesh_nodes'],
                original_material_spacing_m=result['mesh_spacing_m'],
                terminal_area_m2=result['terminal_area_m2'],domain_area_m2=result['domain_area_m2']))
            print(family,n,round(time.monotonic()-start,2),'seconds',flush=True)
    (a.out/'SPECIMENS.json').write_text(json.dumps(dict(status='ANALYTICAL_STRUCTURAL_HYPOTHESES',
        source_use='No Earth height, fine measurement or new source permission consumed.',
        all_parameters_provisional=True,author_review_requested=False,F3_qualified=False,
        world_cells_generated=0,rows=rows),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':dispatch(main)
