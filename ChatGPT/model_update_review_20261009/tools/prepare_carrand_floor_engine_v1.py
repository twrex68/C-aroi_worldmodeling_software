"""Versioned optional floor path from the exact inherited D8 erosion loop."""
from pathlib import Path
import ast
import hashlib
import json

ROOT=Path(__file__).resolve().parents[3]
DEST=ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v3'


def replace(text,old,new):
    if text.count(old)!=1:raise ValueError('Source site changed: '+old)
    return text.replace(old,new)


def main():
    source=ROOT/'v3_new_world/modeling/scripts/cearoi_erosion_v6.py'
    old=source.read_text(encoding='utf-8')
    tree=ast.parse(old)
    function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='erode')
    code='\n'.join(old.splitlines()[function.lineno-1:function.end_lineno])+'\n'
    code=replace(code,'def erode(','def _erode_floor(')
    code=replace(code,'stop=None, track_mask=None):','stop=None, track_mask=None, bed_floor=None):')
    code=replace(code,'    z64 = z.astype(np.float64).copy()',
        '    z64 = z.astype(np.float64).copy()\n    floor = np.asarray(bed_floor, np.float64)\n    if floor.shape != z.shape or np.isnan(floor).any() or np.isposinf(floor).any(): raise ValueError("Invalid bed floor")\n    if np.any(z64 < floor): raise ValueError("Initial terrain already below bed floor")\n    floor = floor.ravel()')
    code=replace(code,'                    incise_implicit, route_sediment, diffuse_volume]',
        '                    route_sediment]  # Optional kernels below are explicit Python/NumPy; no false JIT claim.')
    start=code.index('    if acc_field is not None:\n        used_kernels[')
    end=code.index('    lem_rec = []',start)
    code=code[:start]+code[end:]
    start=code.index('        if acc_field is not None:\n            incise_implicit_critf')
    end=code.index('        eroded_vol = ',start)
    code=code[:start]+'''        crit = acc_field if acc_field is not None else np.full(H*W, float(acc_crit_km2))
        _floor_step = FLOOR.incise(order, recv, z64.ravel(), acc, dist_m, prot, k_f,
                                   p["m_exp"], p["dt"], crit, floor, cell_area)
'''+code[end:]
    code=replace(code,'        diffuse_volume(z64, prot, gyy, gxy, gyx, gxx, cell_area, d_f, p["Sc"], p["dt"], n_sub, wrap_x)',
        '        _floor_step.update(FLOOR.diffuse(z64, prot, gyy, gxy, gyx, gxx, cell_area, d_f, p["Sc"], p["dt"], n_sub, floor))')
    code=replace(code,'                          seconds=round(te, 3)))','                          seconds=round(te, 3), **_floor_step))')
    prelude='''"""Optional dry-shore lower bounds inside incision and conservative diffusion.
No-floor path delegates bit-for-bit to the installed v7 engine. Active bounds
currently support D8, drain, unwrapped grids and zero final denudation only.
Generated from v6's complete erosion loop; no final-raster height repair.
"""
import sys
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
sys.path.insert(0,str(ROOT/'ChatGPT/model_update_review_20261009/tools'))
import cearoi_erosion_v7 as LEGACY
from cearoi_erosion_v6 import *
from cearoi_erosion_v6 import _as_field
import carrand_erosion_floor_v1 as FLOOR

def erode(z, *, bed_floor=None, routing='d8', **kwargs):
    if bed_floor is None:
        return LEGACY.erode(z, routing=routing, **kwargs)
    floor=np.asarray(bed_floor,float)
    if floor.shape!=z.shape or np.isnan(floor).any() or np.isposinf(floor).any():
        raise ValueError('Invalid registered lower bound')
    if not np.isfinite(floor).any():
        return LEGACY.erode(z, routing=routing, **kwargs)
    if routing!='d8' or kwargs.get('wrap_x',False) or kwargs.get('fill_mode','drain')!='drain':
        raise ValueError('Floor path currently supports unwrapped D8 drain only')
    if kwargs.get('params',{}).get('denude_sigma_px',0)!=0:
        raise ValueError('Final denudation has no floor contract')
    if kwargs.get('ceiling') is not None and np.any(np.asarray(kwargs['ceiling'])<floor):
        raise ValueError('Ceiling conflicts with lower bound')
    return _erode_floor(z, bed_floor=floor, **kwargs)

'''
    result=prelude+code
    ast.parse(result);DEST.mkdir(exist_ok=False)
    out=DEST/'cearoi_erosion_v8_carrand.py'
    with out.open('x',encoding='utf-8',newline='\n') as f:f.write(result)
    manifest=dict(schema='carrand-floor-engine-candidate-v1',source=dict(path=source.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(source.read_bytes()).hexdigest()),candidate=dict(path=out.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(out.read_bytes()).hexdigest()),production_installed=False)
    with (DEST/'CARRAND_FLOOR_ENGINE_v1.json').open('x',encoding='utf-8') as f:json.dump(manifest,f,indent=2);f.write('\n')
    print('Created optional floor engine; installed producers unchanged.')

if __name__=='__main__':main()
