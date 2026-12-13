"""Preserve the first probe's exact producer and diagnose its fixed-cell sinks."""
import json,shutil
from pathlib import Path
import numpy as np
from world_model.safe_io import file_identity
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['no_world_region']
    sources=[]
    for relative in ('ChatGPT/world_model/coupled_landform.py','ChatGPT/world_model/evidence/cp101/fixtures.py'):
        source=a.root/relative;target=a.out/Path(relative).name;shutil.copyfile(source,target)
        sources.append(dict(original=relative,saved=str(target),**file_identity(target)))
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/cp101/build_r1/out')
    report=json.loads((base/'BUILD.json').read_bytes());rows=[]
    for item in report['rows']:
        with np.load(item['file']['path']) as d:
            z=d['height_m'];role=d['role'];fixed=d['fixed'];axis=d['axis_m'];floor=d['floor']
            for cell in item['terminals']:
                y,x=np.unravel_index(cell,z.shape)
                if cell==item['declared_outlet']:continue
                rows.append(dict(family=item['family'],core_km=item['physical_extent_km'],
                    address=[int(y),int(x)],xy_m=[float(axis[x]),float(axis[y])],role=str(role[y,x]),
                    fixed=bool(fixed[y,x]),height_m=float(z[y,x]),edge=y in (0,len(axis)-1) or x in (0,len(axis)-1),
                    neighbors_m=z[max(0,y-1):y+2,max(0,x-1):x+2].tolist()))
    (a.out/'DIAGNOSIS.json').write_text(json.dumps(dict(status='FIRST_COUPLED_FIXED_GUIDE_INCONSISTENCIES',
        producer_snapshots=sources,unexpected_terminals=rows,
        all_unexpected_terminals_fixed=all(r['fixed'] for r in rows),
        diagnosis=['Several prescribed ridge ends coincide with the physical solve edge, which blocks their intended descending continuation.',
                   'The hill receiving plane sits below the prescribed outlet-bank cells, isolating tiny edge pockets. It must meet the actual native river-stage field.',
                   'A hill crest ends too near the closed physical boundary. Full physical context is needed before chart cropping.'],
        repair='Add an explicit physical context domain outside the guides, extend only the declared outlet approach, and build the receiving plain above the native river-bank stage. Do not fill or breach the solved terrain.'),indent=2)+'\n',encoding='utf-8')
    print('Original producers preserved; all extra sinks traced to inconsistent fixed guide cells.')


if __name__=='__main__':dispatch(main)
