"""Construct the D-111 plains-side relief blend from the reviewed native contacts."""
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve

from .contracts import ContractError
from .lp_ruled_terrain import BLOCK_WIDTH
from .lp_terrain_bindings import source_mask, checked_sha
from .safe_io import load_json, resolve_asset


BLOCK = (35, 55)
SCALE = 10000
OUTSIDE = 65535
STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))
REFERENCE = dict(path='ChatGPT/world_model/evidence/wy27/landform_r1/out/RIFT_EDGE.json',
                 sha256='e096955c35b69c6e8377355930d12f3f4798140f5bdc74cd5a956e654742f20b')


def harmonic_plain_share(footprint, rift, plain, dy_km, dx_km):
    """Return plain shares on an orthogonal native grid with a one-cell context halo.

    Fix share 0 at rift faces and 1 at plain faces. Each connection is weighted
    by physical face length over centre spacing. A boundary face is half a
    centre spacing away. Other exterior faces are insulated.
    """
    if (footprint.ndim != 2 or any(a.shape != footprint.shape or a.dtype != bool
                                  for a in (footprint, rift, plain))
            or not footprint.any() or (rift & plain).any() or (footprint & (rift | plain)).any()
            or footprint[[0,-1],:].any() or footprint[:,[0,-1]].any()):
        raise ContractError('Rift edge requires distinct contacts and a complete context halo')
    h, w = footprint.shape
    dy, dx = (np.broadcast_to(np.asarray(a, np.float64), (h, w)) for a in (dy_km, dx_km))
    if any(not np.isfinite(a).all() or (a <= 0).any() for a in (dy, dx)):
        raise ContractError('Positive finite native cell spacing required')
    y, x = np.nonzero(footprint)
    cells = len(y)
    ids = np.full((h,w), -1, np.int32)
    ids[y,x] = np.arange(cells)
    components, count = ndimage.label(footprint)
    contacts = np.zeros((count+1,2),bool)
    diagonal = np.zeros(cells)
    rhs = np.zeros(cells)
    rows, columns, terms = [], [], []
    for sy, sx in STEPS:
        yy, xx = y+sy, x+sx
        run, face = (dy, dx) if sy else (dx, dy)
        conductance = (face[y,x] + face[yy,xx]) / (run[y,x] + run[yy,xx])
        interior = footprint[yy,xx]
        rows.append(ids[y[interior],x[interior]])
        columns.append(ids[yy[interior],xx[interior]])
        terms.append(-conductance[interior])
        diagonal[interior] += conductance[interior]
        for name, side in enumerate((rift[yy,xx], plain[yy,xx])):
            contacts[components[y[side],x[side]],name] = True
            boundary = (face[y[side],x[side]] + face[yy[side],xx[side]]) / run[y[side],x[side]]
            diagonal[side] += boundary
            if name:
                rhs[side] += boundary
    if not contacts[1:].all():
        raise ContractError('Every separate rift transition requires both rift and plain contacts')
    rows.append(np.arange(cells))
    columns.append(np.arange(cells))
    terms.append(diagonal)
    system = sparse.coo_matrix((np.concatenate(terms), (np.concatenate(rows),np.concatenate(columns))),
                               shape=(cells,cells)).tocsr()
    share = spsolve(system,rhs)
    if not np.isfinite(share).all() or (share < -1e-10).any() or (share > 1+1e-10).any():
        raise ContractError('Rift transition failed the harmonic maximum principle')
    return np.rint(share.clip(0,1)*SCALE).astype(np.uint16)


def window(root, reference, patch, box, forms):
    """Crop the full native solution without solving against artificial tile edges."""
    path = resolve_asset(root,reference['path'])
    checked_sha(path,reference['sha256'])
    control = load_json(path)
    if (control.get('schema') != 'lp-rift-edge-plain-share-v1' or control.get('block') != list(BLOCK)
            or control.get('weight_scale') != SCALE or control.get('authority') != 'D-111'):
        raise ContractError('Invalid LP rift edge control')
    mask = source_mask(control['rows'], (BLOCK_WIDTH,BLOCK_WIDTH))
    if patch[0] != 4 or not np.array_equal(mask,patch[1]):
        raise ContractError('Rift transition disagrees with the reviewed D-111 footprint')
    weights = np.asarray(control['plain_share'])
    if (weights.shape != (int(mask.sum()),) or weights.dtype.kind not in 'iu'
            or (weights < 0).any() or (weights > SCALE).any()):
        raise ContractError('Invalid LP rift transition weights')
    full = np.full(mask.shape, OUTSIDE, np.uint16)
    full[mask] = weights
    top,left = (b*BLOCK_WIDTH for b in BLOCK)
    y0,x0,y1,x1 = box
    result = np.full(forms.shape, OUTSIDE, np.uint16)
    a,b,c,d = max(y0,top),max(x0,left),min(y1,top+BLOCK_WIDTH),min(x1,left+BLOCK_WIDTH)
    if a < c and b < d:
        result[a-y0:c-y0,b-x0:d-x0] = full[a-top:c-top,b-left:d-left]
    if not np.array_equal(result != OUTSIDE, forms == 4):
        raise ContractError('Rift edge share must cover exactly the approved native terrain')
    return result
