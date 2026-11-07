"""Optional rigid vertical datum binding for a holistic seed.
REUSE CHECK: existing whole-bed receiving alignment contains this constant
translation. No slope, clipping, morphological deformation or erosion added.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];new=(p/'l3_plains_stage_v100.py').read_text(encoding='utf-8')
new+='''

def translate_earth_seed_to_anchor(seed_m, authored_fixed, anchor_yx, anchor_height_m, reference_ids):
    """Bind the physical datum without changing relative landform geometry.

    ALL terrain subclasses require 6-12 varied fine GIS/imagery references
    before shaping and saved-output comparisons afterward; no exact copies.
    This is the constant-offset part of existing whole-bed alignment. It may
    not affect another authored feature. It does not certify drainage, floor,
    bank coverage, morphology or final terrain. Numerical edges move with the
    bed; they are not implicitly authored elevations.
    """
    z=np.asarray(seed_m,dtype=np.float64);fixed=np.asarray(authored_fixed)
    if z.ndim!=2 or fixed.shape!=z.shape or fixed.dtype.kind!='b' or fixed.any():
        raise ValueError('Whole-bed translation requires no unresolved authored-feature overlap')
    if not np.isfinite(z).all() or not np.isfinite(anchor_height_m) or not 6<=len(set(reference_ids))<=12:
        raise ValueError('Finite seed/anchor and qualified reference identities required')
    ay,ax=map(int,anchor_yx)
    if not (0<=ay<z.shape[0] and 0<=ax<z.shape[1]):raise ValueError('Registered physical anchor required')
    offset=float(anchor_height_m-z[ay,ax]);result=z+offset
    roundoff=float(anchor_height_m-result[ay,ax])
    scale=max(1.,float(np.max(abs(z))),abs(float(anchor_height_m)),abs(offset))
    if abs(roundoff)>8*np.finfo(float).eps*scale:raise ValueError('Anchor reconstruction loses precision')
    result[ay,ax]=anchor_height_m
    return result,dict(method='existing_whole_bed_constant_datum_translation',offset_m=offset,
        anchor_yx=[ay,ax],anchor_height_m=float(anchor_height_m),anchor_roundoff_m=roundoff,
        reference_ids=list(reference_ids),other_authored_overlap=False,numerical_edges_translated=True,
        added_slope=0.,clipping=False,erosion_steps=0,drainage_admitted=False,
        limitation='Preserves relative geometry up to floating-point roundoff; full target bank/floor/flow/fidelity checks remain required.')
'''
ast.parse(new);target=p/'l3_plains_stage_v101.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
